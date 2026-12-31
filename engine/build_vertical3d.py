"""3D vertical clip (1080x1920, full-bleed low-poly 3D) for TikTok / Instagram / Facebook.

Same text layout as build_vertical.py (hook, tag, captions, end card, watermark), but every beat is rendered
in 3D from its "s3d" spec (see engine/SCENES3D.md) instead of the 2D panel.

Usage: python3 engine/build_vertical3d.py <episode.json> <part> <out.mp4> [short|full]
  short = the part's "tt2" block (TikTok cut);  full = every beat (Instagram/Facebook), hook = tt_hook.
  A beat's 3D spec: beat["s3d"]; a tt2 item {"from": i, "text": ..., "s3d": {...}} may override it.
"""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_episode as be
import render3d
import cuts

FPS = 30


def plan_score(sfx, part, rb):
    """score.json next to sfx.json: which music starts at which word (engine/score.py). Without it: the old quiet bed."""
    p = os.path.join(os.path.dirname(sfx), "score.json")
    if not os.path.exists(p): return None
    import kits; kits.check(p)
    q = json.load(open(p)).get(str(part))
    if not q: return None
    out = []
    for b, at, cue in q["plan"]:
        x = rb[b]; s = at if not isinstance(at, str) else x["cut_sfx"]([["x", at]])[0][1]; out.append((x["t0"] + s, cue))
    return {**{k: v for k, v in q.items() if k != "plan"}, "plan": out}


def build(epjson, part, out, mode="short"):
    ep = json.load(open(epjson)); pdata = ep["parts"][part - 1]
    spec = pdata["tt2"] if mode == "short" else {"hook": pdata.get("tt_hook") or "THE SILENT CITY", "beats": list(range(len(pdata["beats"])))}
    if mode == "full" and "tag" in pdata.get("tt2", {}): spec["tag"] = pdata["tt2"]["tag"]
    work = os.path.join(tempfile.gettempdir(), f"wdydn_3d_{ep.get('series', {}).get('file') or 'ep' + str(ep['episode'])}")
    os.makedirs(work, exist_ok=True)
    beats = []
    for it in spec["beats"]:
        if isinstance(it, int):
            b = dict(pdata["beats"][it])
        else:
            b = dict(pdata["beats"][it["from"]]); b["text"] = it["text"]
            if "s3d" in it: b["s3d"] = it["s3d"]
        cuts.movie_look(b)
        if "s3d" not in b: raise SystemExit(f"beat without s3d spec: {it}")
        beats.append(b)

    import pace; fast = pace.is_fast(ep); nw = 0; be.RATE = pace.RATE if fast else '+4%'; RATE0, NARR = be.RATE, be.VOICE
    t, caps, audio, rb = 0.0, [], [], []
    for bi, b in enumerate(beats):
        raw = b["text"].strip(); clean = raw.replace("*", "")
        marked = [m.lower() for m in re.findall(r"\*([^*]+)\*", raw)]
        mp3 = os.path.join(work, f"p{part}_{mode}{bi:02d}.mp3"); wj = mp3 + ".json"
        be.VOICE = b.get("voice") or ep.get("voice") or NARR; be.PITCH = b.get("pitch", "+0Hz"); be.RATE = b.get("rate") or ep.get("rate") or RATE0; who = [be.VOICE, be.PITCH]   # a beat may be spoken by somebody else (31/12/2026)
        if os.path.exists(wj) and json.load(open(wj)).get("text") == clean and json.load(open(wj)).get("rate", "+4%") == be.RATE and json.load(open(wj)).get("who", [NARR, "+0Hz"]) == who:
            words = json.load(open(wj))["words"]
        else:
            words = be.tts(clean, mp3); json.dump({"text": clean, "words": words, "rate": be.RATE, "who": who}, open(wj, "w"))
        words = be.attach_punct(words, clean)
        dur = be.duration(mp3) + 0.22; nw += len(words)
        if fast: words, dur = pace.tighten(mp3, words, clean, mp3[:-4] + '_t.wav'); mp3 = mp3[:-4] + '_t.wav'; dur += float(b.get('hold', 0))
        flat = set(w for m in marked for w in m.split())
        mi = {i for i, w in enumerate(words) if re.sub(r"[^\w']", "", w["w"]).lower() in flat}
        for ch in be.chunk_words(words, mi):
            txt = " ".join((f"{{\\c&H0042C8F5&}}{be.ass_escape(words[j]['w'])}{{\\c&H00FFFFFF&}}" if j in ch["hl"] else be.ass_escape(words[j]["w"])) for j in ch["idx"])
            caps.append({"s": t + words[ch["idx"][0]]["s"] - .05, "e": t + words[ch["idx"][-1]]["e"] + .1, "text": txt})
        audio.append((mp3, dur)); rb.append({"s3d": b["s3d"], "dur": dur, "t0": t, "sub": cuts.expand(b, words, dur), "cut_sfx": lambda l, b=b, words=words, dur=dur: cuts.sfx(l, b, words, dur)}); t += dur
    for i in range(len(caps) - 1):
        if caps[i + 1]["s"] - caps[i]["e"] < .5: caps[i]["e"] = caps[i + 1]["s"]
    END = 1.8; print(pace.report(nw, t, sum(len(q['sub'] or [1]) for q in rb)))
    rb.append({"s3d": rb[-1]["s3d"], "dur": END, "t0": t, "hold": True}); total = t + END

    wav = os.path.join(work, f"p{part}_{mode}.wav"); ins, fl = [], []
    for k, (m, d) in enumerate(audio):
        ins += ["-i", m]; fl.append(f"[{k}:a]aresample=48000,apad,atrim=0:{d:.3f}[a{k}]")
    fl.append("".join(f"[a{k}]" for k in range(len(audio))) + f"concat=n={len(audio)}:v=0:a=1,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-ac", "2", wav], check=True)

    sfx = os.path.join(os.path.dirname(os.path.abspath(epjson)), "sfx.json")   # {"<part>": {"<beat>": {"sfx": [["arrow", .75]], "amb": ["river"]}}} -> ambience, effects and music (engine/sound.py)
    if mode == "full" and os.path.exists(sfx):
        import sound
        fx = json.load(open(sfx)).get(str(part), {}); bed, mixed = wav[:-4] + "_bed.wav", wav[:-4] + "_mix.wav"
        sound.make_bed([{**b, **fx.get(str(i), {}), "sfx": b.get("cut_sfx", lambda l: l or [])(fx.get(str(i), {}).get("sfx"))} for i, b in enumerate(rb)], total, bed, score_=plan_score(sfx, part, rb)); sound.mix(wav, bed, mixed, total); wav = mixed

    if os.environ.get("WDYDN_SOUND_ONLY"): print(wav); return   # quick test of the sound
    vid = os.path.join(work, f"p{part}_{mode}_3d.mp4")
    sig = json.dumps([{"s3d": b.get("sub") or b["s3d"], "dur": round(b["dur"], 3)} for b in rb], sort_keys=True) + open(os.path.join(HERE, "render3d", "scene3d.html")).read()
    if os.environ.get("WDYDN_SHOTS") or not (os.path.exists(vid) and   # shots from the laptop: always join again (the sig does not see changed .js files)
            os.path.exists(vid + ".sig") and open(vid + ".sig").read() == sig):
        # the end-card hold continues the last beat's camera instead of restarting it
        rb_r = [dict(q) for b in rb[:-1] for q in b["sub"]]; rb_r[-1]["dur"] += END
        shots = os.environ.get("WDYDN_SHOTS")   # folder with 00.mp4, 01.mp4, ... from the Renderstudio (laptop GPU); without them: write job.json and stop
        if shots:
            files = [os.path.join(shots, f"{i:02d}.mp4") for i in range(len(rb_r))]
            import glob
            reels = sorted(glob.glob(os.path.join(shots, "reel_*.mp4")))
            if reels: files = reels
            if not all(os.path.exists(f) for f in files):
                os.makedirs(shots, exist_ok=True)
                json.dump({"name": os.path.basename(out), "n": 1, "kind": "reel", "fps": FPS, "w": 1080, "h": 1920, "state": "todo", "items": [{"s3d": b["s3d"], "dur": round(b["dur"], 4)} for b in rb_r]}, open(os.path.join(shots, "job.json"), "w"))
                print(json.dumps({"job": os.path.join(shots, "job.json"), "seconds": round(total, 1), "shots": len(rb_r)})); return
            # concat filter, not the demuxer: shots from the laptop (hevc) and from the cloud (h264) may be mixed
            subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-y", *[x for f in files for x in ("-threads", "1", "-i", f)], "-filter_complex",
                            "".join(f"[{i}:v]fps={FPS},setsar=1,format=yuv420p[s{i}];" for i in range(len(files))) + "".join(f"[s{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=0[v]",
                            "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", vid], check=True)
        else: render3d.render_beats([{"s3d": b["s3d"], "dur": b["dur"]} for b in rb_r], vid, fps=FPS)
        open(vid + ".sig", "w").write(sig)

    Y = "&H0042C8F5"
    end_text = f"FOLLOW FOR\\NPART {part + 1}" if part < len(ep["parts"]) else f"FOLLOW FOR\\NEPISODE {ep['episode'] + 1}"
    end_text = pdata.get("end_card") or end_text  # e.g. "THE END" (finale) or "FOLLOW FOR\\NTHE NEXT TRUE STORY"
    hook_end = rb[1]["t0"] if len(rb) > 2 else 3
    ass = os.path.join(work, f"p{part}_{mode}_3d.ass")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Anton,124,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,7,6,5,40,40,0,1
Style: Tag,Anton,62,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,5,4,5,0,0,0,1
Style: Part,Anton,84,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,6,5,5,0,0,0,1
Style: Cap,Poppins ExtraBold,88,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,7,4,5,50,50,0,1
Style: End,Anton,110,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,7,5,5,0,0,0,1
Style: Tip,Poppins ExtraBold,40,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 4,{be.ass_time(0)},{be.ass_time(hook_end)},Hook,,0,0,0,,{{\\pos(540,300)\\fscx70\\fscy70\\t(0,180,\\fscx100\\fscy100)}}{spec['hook']}",
          f"Dialogue: 2,{be.ass_time(hook_end)},{be.ass_time(total - END)},Tag,,0,0,0,,{{\\pos(540,140)\\fad(200,0)}}{spec.get('tag', 'YOU ARE THE LAST ONE ALIVE')}"]
    # The title stands at 300 so the 3:4 profile grid (cuts off the top and bottom 240 px) shows it whole.
    # "PART 2" under the title from the very first frame, so it also shows in the profile grid (Mo, 25/12/2026). Off: "part_label": false
    if len(ep["parts"]) > 1 and pdata.get("part_label", True):
        ev += [f"Dialogue: 4,{be.ass_time(0)},{be.ass_time(hook_end)},Part,,0,0,0,,{{\\pos(540,{410 + 187 * spec['hook'].count(chr(92) + 'N') // 2 + (25 if chr(92) + 'N' in spec['hook'] else 0)})\\fs112}}PART {part}",
               f"Dialogue: 2,{be.ass_time(hook_end)},{be.ass_time(total - END)},Part,,0,0,0,,{{\\pos(540,215)}}PART {part}"]
    for c in caps:
        ev.append(f"Dialogue: 3,{be.ass_time(c['s'])},{be.ass_time(c['e'])},Cap,,0,0,0,,{{\\pos(540,1440)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{c['text']}")
    ev.append(f"Dialogue: 1,{be.ass_time(total - END)},{be.ass_time(total)},Tip,,0,0,0,,{{\\an7\\pos(0,0)\\bord0\\shad0\\1c&H000000&\\alpha&HC0&\\fad(150,0)\\p1}}m 0 0 l 1080 0 1080 1920 0 1920{{\\p0}}")
    ev.append(f"Dialogue: 5,{be.ass_time(total - END)},{be.ass_time(total)},End,,0,0,0,,{{\\pos(540,{pdata.get('end_y', 760)})\\fad(120,0)}}{end_text}")
    ev.append(f"Dialogue: 6,{be.ass_time(0)},{be.ass_time(total)},Tip,,0,0,0,,{{\\pos(540,1700)\\alpha&H30&}}WhatDoYouDoNow")
    open(ass, "w").write(head + "\n".join(ev) + "\n")
    fonts = os.path.join(HERE, "fonts")
    fc = (f"[0:v]ass={ass}:fontsdir={fonts},format=yuv420p[v]")
    tmp = out + ".part.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M", "-r", str(FPS),   # stays under GitHub's 100 MB per file
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", tmp], check=True)
    os.replace(tmp, out)
    print(json.dumps({"out": out, "seconds": round(total, 1)}))


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "short")
