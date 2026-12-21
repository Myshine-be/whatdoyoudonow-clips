"""TikTok v2 test format (18/12/2026): big square visual, hook on top, no "Episode/Part" header,
big captions, short standalone cut (~30-40 s) with a cold open + one context line.

  python3 engine/build_vertical.py episodes/ep08/episode.json 1 out.mp4

The part needs a "tt2" block in episode.json:
  "tt2": {"hook": "NO WAY DOWN.",
          "beats": [ {"from": 20, "text": "cold open line"}, {"from": 1, "text": "context line"}, 3, 8, 10, 17, 18, 20 ]}
An int = reuse that beat as is; {"from": i, "text": ...} = beat i's scene with new narration.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_episode as be  # noqa: E402
import panel_render  # noqa: E402

FPS = 30
SQ_Y = 250          # top of the 4:5 visual
CW = 864            # crop width from the 1920x1080 render (4:5), scaled to 1080x1350
VH = 1350


def focus_x(scene):
    cam = scene.get("camera", {})
    fx = (cam.get("focus") or [960, 540])[0]
    z = cam.get("zoom", [1, 1]); z = (z[0] + z[1]) / 2 if isinstance(z, list) else z
    hero = [e for e in scene.get("elements", []) if e.get("type") == "hero" and "x" in e]
    x = hero[0]["x"] if hero else fx
    x = fx + (x - fx) * z
    return int(min(1920 - CW, max(0, x - CW / 2)))


def build(epjson, part, out, mode="short"):
    """mode short: TikTok cut from the part's tt2 block. mode full: every beat (Instagram/Facebook), hook = tt_hook."""
    ep = json.load(open(epjson))
    pdata = ep["parts"][part - 1]
    spec = pdata["tt2"] if mode == "short" else {"hook": pdata.get("tt_hook") or "THE SILENT CITY", "beats": list(range(len(pdata["beats"])))}
    if mode == "full" and "tag" in pdata.get("tt2", {}): spec["tag"] = pdata["tt2"]["tag"]
    work = os.path.join(tempfile.gettempdir(), f"wdydn_v2_{ep['series']['file']}" if ep.get("series") else f"wdydn_v2_ep{ep['episode']}")  # stories have their own cache (episode numbers overlap)
    os.makedirs(work, exist_ok=True)
    beats = []
    for it in spec["beats"]:
        if isinstance(it, int):
            beats.append(pdata["beats"][it])
        else:
            b = dict(pdata["beats"][it["from"]]); b["text"] = it["text"]; beats.append(b)

    t, caps, audio, rb = 0.0, [], [], []
    for bi, b in enumerate(beats):
        raw = b["text"].strip(); clean = raw.replace("*", "")
        marked = [m.lower() for m in __import__("re").findall(r"\*([^*]+)\*", raw)]
        mp3 = os.path.join(work, f"p{part}_{mode}{bi:02d}.mp3"); wj = mp3 + ".json"
        if os.path.exists(wj) and json.load(open(wj)).get("text") == clean:
            words = json.load(open(wj))["words"]
        else:
            words = be.tts(clean, mp3); json.dump({"text": clean, "words": words}, open(wj, "w"))
        words = be.attach_punct(words, clean)
        dur = be.duration(mp3) + 0.22
        flat = set(w for m in marked for w in m.split())
        mi = {i for i, w in enumerate(words) if __import__("re").sub(r"[^\w']", "", w["w"]).lower() in flat}
        for ch in be.chunk_words(words, mi):
            txt = " ".join((f"{{\\c&H0042C8F5&}}{be.ass_escape(words[j]['w'])}{{\\c&H00FFFFFF&}}" if j in ch["hl"] else be.ass_escape(words[j]["w"])) for j in ch["idx"])
            caps.append({"s": t + words[ch["idx"][0]]["s"] - .05, "e": t + words[ch["idx"][-1]]["e"] + .1, "text": txt})
        audio.append((mp3, dur)); rb.append({"scene": b["scene"], "dur": dur, "t0": t}); t += dur
    for i in range(len(caps) - 1):
        if caps[i + 1]["s"] - caps[i]["e"] < .5: caps[i]["e"] = caps[i + 1]["s"]
    END = 1.8
    rb.append({"scene": rb[-1]["scene"], "dur": END, "t0": t}); total = t + END
    # in-panel overlay/label text that the 4:5 crop would cut in half is dropped (lesson 19/12: "HING." / "PM" visible)
    for b in rb:
        cx = focus_x(b["scene"]); sc = dict(b["scene"])
        if sc.get("label") and cx > 40: sc["label"] = None
        if sc.get("overlay") and not (396 <= cx <= 660): sc["overlay"] = None
        b["scene"] = sc

    wav = os.path.join(work, f"p{part}_{mode}.wav"); ins, fl = [], []
    for k, (m, d) in enumerate(audio):
        ins += ["-i", m]; fl.append(f"[{k}:a]aresample=48000,apad,atrim=0:{d:.3f}[a{k}]")
    fl.append("".join(f"[a{k}]" for k in range(len(audio))) + f"concat=n={len(audio)}:v=0:a=1,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-ac", "2", wav], check=True)

    land = os.path.join(work, f"p{part}_{mode}_land.mp4")
    sig = json.dumps([{"scene": b["scene"], "dur": b["dur"]} for b in rb], sort_keys=True)
    if not (os.path.exists(land) and os.path.exists(land + ".sig") and open(land + ".sig").read() == sig):
        panel_render.render_beats([{"scene": b["scene"], "dur": b["dur"]} for b in rb], land, fps=FPS, quality=90, landscape=True, hide_wm=True)
        open(land + ".sig", "w").write(sig)

    xs = [(b["t0"], focus_x(b["scene"])) for b in rb]
    e = str(xs[-1][1])
    for k in range(len(xs) - 2, -1, -1):
        e = f"if(lt(t,{xs[k + 1][0]:.3f}),{xs[k][1]},{e})"

    Y = "&H0042C8F5"
    end_text = f"FOLLOW FOR\\NPART {part + 1}" if part < len(ep["parts"]) else f"FOLLOW FOR\\NEPISODE {ep['episode'] + 1}"
    end_text = pdata.get("end_card") or end_text  # e.g. "THE END" (finale) or "FOLLOW FOR\\NTHE NEXT TRUE STORY"
    hook_end = rb[1]["t0"] if len(rb) > 1 else 3
    ass = os.path.join(work, f"p{part}_{mode}.ass")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Anton,124,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,6,6,5,40,40,0,1
Style: Tag,Anton,62,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,4,4,5,0,0,0,1
Style: Cap,Poppins ExtraBold,88,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,4,5,50,50,0,1
Style: End,Anton,110,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,6,5,5,0,0,0,1
Style: Tip,Poppins ExtraBold,40,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 4,{be.ass_time(0)},{be.ass_time(hook_end)},Hook,,0,0,0,,{{\\pos(540,128)\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)}}{spec['hook']}",
          f"Dialogue: 2,{be.ass_time(hook_end)},{be.ass_time(total - END)},Tag,,0,0,0,,{{\\pos(540,128)\\fad(200,0)}}{spec.get('tag', 'YOU ARE THE LAST ONE ALIVE')}"]
    for c in caps:
        ev.append(f"Dialogue: 3,{be.ass_time(c['s'])},{be.ass_time(c['e'])},Cap,,0,0,0,,{{\\pos(540,1745)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{c['text']}")
    ev.append(f"Dialogue: 5,{be.ass_time(total - END)},{be.ass_time(total)},End,,0,0,0,,{{\\pos(540,930)\\fad(120,0)}}{end_text}")
    ev.append(f"Dialogue: 6,{be.ass_time(0)},{be.ass_time(total)},Tip,,0,0,0,,{{\\pos(540,1878)\\alpha&H30&}}WhatDoYouDoNow")
    open(ass, "w").write(head + "\n".join(ev) + "\n")

    fonts = os.path.join(HERE, "fonts")
    fc = (f"color=c=0x0b0b10:s=1080x1920:r={FPS}:d={total:.3f}[bg];"
          f"[0:v]crop={CW}:1080:x='{e}':y=0,scale=1080:{VH}:flags=lanczos[sq];"
          f"[bg][sq]overlay=0:{SQ_Y}:shortest=1[v1];"
          f"[v1]drawbox=x=0:y=0:w=1080:h=1920:color=black@0.5:t=fill:enable='gte(t,{total - END:.2f})',ass={ass}:fontsdir={fonts}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", land, "-i", wav, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(json.dumps({"out": out, "seconds": round(total, 1)}))


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "short")
