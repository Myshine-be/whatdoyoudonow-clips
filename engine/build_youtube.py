"""Build the long-form YouTube video (16:9, 1920x1080) + thumbnail of one episode.

  python3 engine/build_youtube.py episodes/epNN/episode.json [--fast]

Uses the same beats/voice as the Shorts. Beats marked "yt": false are skipped (e.g. a part opener that
only repeats the previous cliffhanger). No part titles / "follow for part" cards in between; a title on
the first beat and an end card ("EPISODE N+1 IS COMING / SUBSCRIBE") at the end.

episode.json needs a "youtube" block:
  "youtube": {"title": "...", "description": "...", "tags": [...],
              "thumb": {"part": 1, "beat": 23, "t": 0.6, "text": "IT KNOWS WHERE YOU LIVE"}}
Output: clips/youtube/The_Silent_City_Ep{N}_Full.mp4 (< 95 MB) and ..._Thumb.jpg
"""
import argparse, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_episode as be  # noqa: E402
import panel_render  # noqa: E402
import render3d  # noqa: E402
import cuts  # noqa: E402

PART_GAP = 0.45   # extra breath between parts
END_CARD = 7.0
MAX_MB = 95


def build_ass(path, ep, title, caps, total, has_next=True, series=None):
    sr = series or {}
    Y = "&H0042C8F5"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins ExtraBold,60,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,5,3,5,60,60,0,1
Style: Series,Poppins,56,{Y},&H000000FF,&H00101010,&H80000000,-1,0,0,0,100,100,2,0,1,4,3,5,0,0,0,1
Style: Ep,Anton,150,&H00FFFFFF,&H000000FF,&H00101010,&H90000000,0,0,0,0,100,100,2,0,1,7,8,5,0,0,0,1
Style: Sub,Anton,84,{Y},&H000000FF,&H00101010,&H90000000,0,0,0,0,100,100,2,0,1,5,5,5,0,0,0,1
Style: End,Anton,130,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,7,5,5,0,0,0,1
Style: End2,Poppins ExtraBold,54,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,5,3,5,0,0,0,1
Style: Mark,Poppins ExtraBold,30,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,2.5,1,9,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    T = be.ass_time; q = float(sr.get("title_at", 0.2))   # series.title_at: title after the opening action, not over it
    ev = [
        f"Dialogue: 2,{T(q)},{T(q + 4)},Series,,0,0,0,,{{\\pos(960,330)\\fad(250,400)}}{sr.get('name', 'THE SILENT CITY')}",
        f"Dialogue: 2,{T(q)},{T(q + 4)},Ep,,0,0,0,,{{\\pos(960,450)\\fad(250,400)}}{sr.get('label', f'EPISODE {ep}')}",
        f"Dialogue: 2,{T(q)},{T(q + 4)},Sub,,0,0,0,,{{\\pos(960,575)\\fad(250,400)}}{title.upper()}",
    ]
    ev.append(f"Dialogue: 6,{T(0)},{T(total)},Mark,,0,0,0,,{{\\pos(1885,32)\\alpha&H50&}}WhatDoYouDoNow")
    for c in caps:
        ev.append(f"Dialogue: 3,{T(c['s'])},{T(c['e'])},Cap,,0,0,0,,{{\\pos(960,985)\\fad(40,0)}}{c['text']}")
    e0 = total - END_CARD
    nxt = sr.get("end") or (f"EPISODE {ep + 1} IS COMING" if has_next else "THE END")
    ev.append(f"Dialogue: 4,{T(e0 + .2)},{T(total)},End,,0,0,0,,{{\\pos(960,470)\\fad(300,0)}}{nxt}")
    ev.append(f"Dialogue: 4,{T(e0 + .6)},{T(total)},End2,,0,0,0,,{{\\pos(960,610)\\fad(300,0)}}{sr.get('end2', "SUBSCRIBE SO YOU DON'T MISS IT")}")
    open(path, "w").write(head + "\n".join(ev) + "\n")


def make_thumb(ep, scene, text, out_jpg, t=0.6, badge=None, s3d=None):
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, "s.png")
    from playwright.sync_api import sync_playwright
    own = os.path.join(os.environ.get("WDYDN_SHOTS") or "/none", "thumb.png")   # still from the laptop (Mo: never render in the cloud)
    if os.environ.get("WDYDN_SHOTS") and not os.path.exists(own): print("thumb.png not in the shots folder: thumbnail skipped"); return
    if os.path.exists(own): png = own
    elif s3d:  # 3D episode: still from the beat's 3D spec
        png = render3d.stills([{"s3d": s3d, "dur": 3}], [t], tmp, size=(1920, 1080))[0]
    else:
      with sync_playwright() as p:
        b, pg = panel_render._page(p, 16 / 9)
        sc = json.loads(json.dumps(scene)); sc["overlay"] = None; sc["label"] = None
        pg.evaluate("s => setScene(s)", sc); pg.evaluate(f"draw({t}, 1.2)")
        pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": 1080, "height": 607.5}); b.close()
    words = text.upper().split()
    mid = (len(words) + 1) // 2
    lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 2 else [" ".join(words)]
    ass = os.path.join(tmp, "t.ass")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Anton,250,&H0042C8F5,&H000000FF,&H00000000,&HA0000000,0,0,0,0,100,100,3,0,1,12,10,1,0,0,0,1
Style: W,Anton,250,&H00FFFFFF,&H000000FF,&H00000000,&HA0000000,0,0,0,0,100,100,3,0,1,12,10,1,0,0,0,1
Style: B,Anton,70,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,3,18,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 1,0:00:00.00,0:00:01.00,B,,0,0,0,,{{\\pos(70,60)\\3c&H1A1AC8&}}{badge or f'EPISODE {ep}'}"]
    y = 1020 - (len(lines) - 1) * 235
    for i, l in enumerate(lines):
        ev.append(f"Dialogue: 1,0:00:00.00,0:00:01.00,{'T' if i == len(lines) - 1 else 'W'},,0,0,0,,{{\\pos(70,{y + i * 235})}}{l}")
    open(ass, "w").write(head + "\n".join(ev) + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", "1",
                    "-vf", f"scale=1920:1080,eq=brightness=-0.06:saturation=1.15,vignette=PI/4.5,ass={ass}:fontsdir={os.path.join(HERE, 'fonts')},scale=1280:720",
                    "-frames:v", "1", "-q:v", "3", out_jpg], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_json")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "clips", "youtube"))
    ap.add_argument("--thumb-only", action="store_true")
    a = ap.parse_args()
    epd = json.load(open(a.episode_json)); ep = epd["episode"]; yt = epd["youtube"]
    work = os.path.join(tempfile.gettempdir(), f"wdydn_{epd['series']['file']}" if epd.get("series") else f"wdydn_ep{ep}"); os.makedirs(work, exist_ok=True); os.makedirs(a.out, exist_ok=True)
    sr = epd.get("series")  # optional: other series (stories/), see stories/STORIES.md
    pre = sr["file"] if sr else f"The_Silent_City_Ep{ep}"
    out_mp4 = os.path.join(a.out, f"{pre}_Full.mp4")
    out_jpg = os.path.join(a.out, f"{pre}_Thumb.jpg")
    th = yt["thumb"]
    tb = epd["parts"][th["part"] - 1]["beats"][th["beat"]]
    make_thumb(ep, th.get("scene") or tb.get("scene"), th["text"], out_jpg, th.get("t", 0.6), (sr or {}).get("badge"), None if th.get("scene") else tb.get("s3d"))  # thumb.scene = optional own 2D scene
    print(json.dumps({"thumb": out_jpg}), flush=True)
    if a.thumb_only:
        return

    audio, rbeats, caps, keys, cw, t = [], [], [], [], [], 0.0
    for pi, part in enumerate(epd["parts"]):
        beats = [(bi, b) for bi, b in enumerate(part["beats"]) if b.get("yt") is not False]
        for k, (bi, b) in enumerate(beats):
            raw = b["text"].strip(); clean = raw.replace("*", "")
            mp3 = os.path.join(work, f"p{pi + 1}_b{bi:02d}.mp3"); wj = mp3 + ".json"
            if os.path.exists(wj) and os.path.exists(mp3) and json.load(open(wj)).get("text") == clean:
                words = json.load(open(wj))["words"]
            else:
                words = be.tts(clean, mp3); json.dump({"text": clean, "words": words}, open(wj, "w"))
            words = be.attach_punct(words, clean)
            dur = be.duration(mp3) + be.BEAT_GAP + float(b.get("pause", 0)) + (PART_GAP if k == len(beats) - 1 else 0)
            marked = [m.lower() for m in re.findall(r"\*([^*]+)\*", raw)]
            flat = set(w for m in marked for w in (re.sub(r"[^\w']", "", x).lower() for x in m.split()))
            midx = {i for i, w in enumerate(words) if re.sub(r"[^\w']", "", w["w"]).lower() in flat}
            for ch in be.chunk_words(words, midx):
                txt = " ".join(f"{{\\c&H0042C8F5&}}{be.ass_escape(words[j]['w'])}{{\\c&H00FFFFFF&}}" if j in ch["hl"] else be.ass_escape(words[j]["w"]) for j in ch["idx"])
                caps.append({"s": t + words[ch["idx"][0]]["s"] - 0.05, "e": t + words[ch["idx"][-1]]["e"] + 0.12, "text": txt})
            scene = json.loads(json.dumps(b.get("scene") or {}))
            cuts.movie_look(b); keys.append((pi, bi)); cw.append((b, words, dur)); audio.append((mp3, dur)); rbeats.append({"scene": scene, "dur": dur, "s3d": b.get("s3d"), **({"sub": cuts.expand(b, words, dur)} if b.get("cuts") else {})}); t += dur
    for i in range(len(caps) - 1):
        if caps[i + 1]["s"] - caps[i]["e"] < 0.5:
            caps[i]["e"] = caps[i + 1]["s"]
    use3d = all(b.get("s3d") for b in rbeats)  # 3D episode (from Ep 9): every beat has an s3d spec
    end_scene = json.loads(json.dumps(rbeats[-1]["scene"])); end_scene["overlay"] = None
    end_scene["tint"] = ["#000000", 0.55]
    rbeats.append({"scene": end_scene, "dur": END_CARD, "s3d": rbeats[-1].get("s3d")})
    total = t + END_CARD

    wav = os.path.join(work, "yt.wav")
    inputs, filt = [], []
    for k, (mp3, dur) in enumerate(audio):
        inputs += ["-i", mp3]; filt.append(f"[{k}:a]aresample=48000,apad,atrim=0:{dur:.3f}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(audio))) + f"concat=n={len(audio)}:v=0:a=1,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
    lst = os.path.join(work, "yt_inputs.txt")  # many inputs: use a filter script file
    open(lst, "w").write(";".join(filt))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", lst, "-map", "[out]", "-ac", "2", wav], check=True)

    sfx = os.path.join(os.path.dirname(os.path.abspath(a.episode_json)), "sfx.json")   # ambience, effects, music (engine/sound.py)
    if use3d and os.path.exists(sfx):
        import sound
        fx, bb, tt = json.load(open(sfx)), [], 0.0
        for rb, (pi, bi), w3 in zip(rbeats, keys, cw): bb.append({"s3d": rb["s3d"], "dur": rb["dur"], "t0": tt, **fx.get(str(pi + 1), {}).get(str(bi), {}), **fx.get("yt", {}).get(f"{pi + 1}.{bi}", {})}); tt += rb["dur"]; bb[-1]["sfx"] = cuts.sfx(bb[-1].get("sfx"), *w3)
        sound.make_bed(bb, total, wav[:-4] + "_bed.wav"); sound.mix(wav, wav[:-4] + "_bed.wav", wav[:-4] + "_mix.wav", total); wav = wav[:-4] + "_mix.wav"

    panel = os.path.join(work, "yt_panel.mp4"); sigf = panel + ".sig"; sig = json.dumps(rbeats, sort_keys=True)
    print(f"YouTube Ep {ep}: {len(rbeats) - 1} beats, {total:.1f}s", flush=True)
    if os.environ.get("WDYDN_SHOTS") or not (os.path.exists(panel) and os.path.exists(sigf) and open(sigf).read() == sig):
        if use3d:  # the end card continues the last beat; it is darkened below
            r3 = [dict(q) for b in rbeats[:-1] for q in (b.get("sub") or [{"s3d": b["s3d"], "dur": b["dur"]}])]; r3[-1]["dur"] += END_CARD
            for q in r3:   # wide picture: a shot may bring its own wide camera
                if q["s3d"].get("yt_cam"): q["s3d"] = {**q["s3d"], "cam": q["s3d"]["yt_cam"]}
            shots = os.environ.get("WDYDN_SHOTS")   # 00.mp4, 01.mp4, ... from the Renderstudio; without them: write job.json and stop (same as build_vertical3d.py)
            if shots:
                files = [os.path.join(shots, f"{i:02d}.mp4") for i in range(len(r3))]
                if not all(os.path.exists(f) for f in files):
                    os.makedirs(shots, exist_ok=True)
                    json.dump({"name": pre + " lang", "n": 1, "kind": "reel", "fps": be.FPS, "w": 1920, "h": 1080, "state": "todo", "items": [{"s3d": b["s3d"], "dur": round(b["dur"], 4)} for b in r3]}, open(os.path.join(shots, "job.json"), "w"))
                    print(json.dumps({"job": os.path.join(shots, "job.json"), "shots": len(r3), "seconds": round(total, 1)})); return
                lst2 = os.path.join(work, "yt_shots.txt"); parts = []
                for i, f in enumerate(files):   # one intermediate per shot: hevc (laptop) and h264 (cloud) may be mixed
                    o = os.path.join(work, f"yt_{i:03d}.mp4"); parts.append(o)
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps={be.FPS},setsar=1,format=yuv420p", "-frames:v", str(max(1, round(r3[i]["dur"] * be.FPS))), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", o], check=True)
                open(lst2, "w").write("".join(f"file '{o}'\n" for o in parts))
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst2, "-c", "copy", panel], check=True)
            else:
                render3d.render_beats(r3, panel, fps=be.FPS, size=(1920, 1080))
        else:
            panel_render.render_beats([{k: v for k, v in b.items() if k != "s3d"} for b in rbeats], panel, fps=be.FPS, quality=85 if a.fast else 92, landscape=True)
        open(sigf, "w").write(sig)
    ass = os.path.join(work, "yt.ass")
    build_ass(ass, ep, epd.get("title", ""), caps, total, series=sr)
    # bitrate budget so the file stays under MAX_MB (GitHub 100 MB limit)
    vbr = int(min(6000, (MAX_MB * 8 * 1024 / total) - 160))
    vf = f"ass={ass}:fontsdir={os.path.join(HERE, 'fonts')}"
    if use3d: vf = f"drawbox=x=0:y=0:w=1920:h=1080:color=black@0.55:t=fill:enable='gte(t,{total - END_CARD:.2f})'," + vf
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", panel, "-i", wav, "-vf", vf, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast" if a.fast else "medium", "-crf", "21", "-maxrate", f"{vbr}k", "-bufsize", f"{vbr * 2}k",
                    "-pix_fmt", "yuv420p", "-r", str(be.FPS), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out_mp4], check=True)
    mb = os.path.getsize(out_mp4) / 1e6
    print(json.dumps({"file": out_mp4, "seconds": round(total, 1), "mb": round(mb, 1)}), flush=True)
    if mb > 99:
        raise SystemExit("video too large for GitHub")


if __name__ == "__main__":
    main()
