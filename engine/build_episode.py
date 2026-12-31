"""Build all clips of one episode from episodes/epNN/episode.json.

  python3 engine/build_episode.py episodes/ep06/episode.json [--parts 1,2] [--fast]

episode.json:
{
  "episode": 6,
  "title": "short internal title",
  "parts": [
    {"beats": [ {"text": "Narration with *keyword* marks.", "scene": {scene spec, see engine/SCENES.md}}, ... ]},
    ... (4 parts)
  ],
  "posts": { "instagram": ["caption part1", ...], "tiktok": [{"text": "...", "title": "..."}, ...] }
}
Output: clips/The_Silent_City_Ep{N}_Part{M}.mp4 (Instagram, full) and ..._Part{M}_TT.mp4 (TikTok cut)  (+ work files in /tmp)
"""
import asyncio, json, os, re, subprocess, sys, tempfile, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import panel_render  # noqa: E402

VOICE = "en-US-AndrewNeural"
PITCH = "+0Hz"
RATE = "+4%"
FPS = 30
PANEL_Y = 557
BEAT_GAP = 0.32        # silence after each beat
END_CARD = 2.0         # seconds of "FOLLOW FOR ..." card
STOP = set("a an the and or but of to in on at for with from by is are was were be been it its it's you your you're they them their there this that these those he she we i as so if then than not no yes do does did have has had will would can could just up down out into over all one two".split())


# ---------------- TTS ----------------
def _patch_certs():
    import certifi
    for c in ("/root/.ccr/ca-bundle.crt",):
        if os.path.exists(c):
            certifi.where = lambda c=c: c


async def _tts(text, mp3):
    import edge_tts
    words = []
    com = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=globals().get("PITCH", "+0Hz"), boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "s": ch["offset"] / 1e7, "e": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def tts(text, mp3, tries=4):
    _patch_certs()
    last = None
    for i in range(tries):
        try:
            return asyncio.run(_tts(text, mp3))
        except Exception as e:  # network hiccup: retry
            last = e
    raise RuntimeError(f"TTS failed: {last}")


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode().strip())


# ---------------- captions ----------------
def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_escape(s):
    return s.replace("{", "(").replace("}", ")")


def attach_punct(words, text):
    """edge-tts word boundaries carry no punctuation: copy it back from the script text."""
    out, pos = [], 0
    for w in words:
        w = dict(w); i = text.find(w["w"], pos)
        if i >= 0:
            j = i + len(w["w"])
            while j < len(text) and text[j] in ".,!?;:…\"'”’":
                j += 1
            w["w"] = text[i:j].rstrip("\"'”’") if text[i:j].count('"') % 2 else text[i:j]
            w["w"] = w["w"].lstrip('"')
            pos = j
        out.append(w)
    return out


def chunk_words(words, marked):
    """words: [{'w','s','e'}] with absolute times. marked: set of indexes that should be yellow."""
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        txt = " ".join(words[j]["w"] for j in cur)
        end_punct = re.search(r"[.,!?;:…]$", w["w"])
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["s"] - w["e"]) if nxt else 1
        if end_punct or len(cur) >= 4 or len(txt) >= 22 or gap > 0.35:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for c in chunks:
        hl = [j for j in c if j in marked]
        if not hl:  # auto-pick the strongest word
            cands = [j for j in c if re.sub(r"\W", "", words[j]["w"]).lower() not in STOP]
            if cands:
                hl = [max(cands, key=lambda j: len(re.sub(r"\W", "", words[j]["w"])))]
        out.append({"idx": c, "hl": set(hl)})
    return out


def build_ass(path, ep, part, n_parts, caps, total, end_text):
    Y = "&H0042C8F5"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Series,Poppins,52,{Y},&H000000FF,&H00101010,&H80000000,-1,0,0,0,100,100,1,0,1,0,3,5,0,0,0,1
Style: Ep,Anton,132,&H00FFFFFF,&H000000FF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,5,7,5,0,0,0,1
Style: Cap,Poppins ExtraBold,50,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,4,3,5,40,40,0,1
Style: End,Anton,92,{Y},&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,5,4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    end0 = total - END_CARD
    title = f"EPISODE {ep}  ·  PART {part}"
    ev.append(f"Dialogue: 2,{ass_time(0)},{ass_time(end0)},Series,,0,0,0,,{{\\pos(540,300)}}THE SILENT CITY")
    ev.append(f"Dialogue: 2,{ass_time(0)},{ass_time(end0)},Ep,,0,0,0,,{{\\pos(540,398)}}{title}")
    ev.append(f"Dialogue: 2,{ass_time(end0)},{ass_time(total)},Series,,0,0,0,,{{\\pos(540,300)\\alpha&H90&}}THE SILENT CITY")
    ev.append(f"Dialogue: 2,{ass_time(end0)},{ass_time(total)},Ep,,0,0,0,,{{\\pos(540,398)\\alpha&H90&}}{title}")
    for c in caps:
        ev.append(f"Dialogue: 3,{ass_time(c['s'])},{ass_time(c['e'])},Cap,,0,0,0,,{{\\pos(540,1272)\\fad(40,0)}}{c['text']}")
    ev.append(f"Dialogue: 4,{ass_time(end0 + .15)},{ass_time(total)},End,,0,0,0,,{{\\pos(540,1310)\\fad(150,0)}}{end_text}")
    open(path, "w").write(head + "\n".join(ev) + "\n")


# ---------------- part build ----------------
def build_part(epdata, pi, work, out_mp4, fast=False, log=print, variant="ig"):
    """variant "ig": full part. variant "tt": TikTok cut — skips beats marked "tt": false and opens with
    the part's "tt_hook" as big shock text on the first beat."""
    ep = epdata["episode"]; part = pi + 1; n_parts = len(epdata["parts"])
    beats = epdata["parts"][pi]["beats"]
    hook = epdata["parts"][pi].get("tt_hook")
    sfx = "_tt" if variant == "tt" else ""
    first = True
    os.makedirs(work, exist_ok=True)
    audio_list, render_beats, caps = [], [], []
    t = 0.0
    for bi, b in enumerate(beats):
        if variant == "tt" and b.get("tt") is False:
            continue
        scene = b["scene"]
        if variant == "tt" and first and hook:
            scene = json.loads(json.dumps(scene)); scene.update({"overlay": hook, "overlayAt": 0, "hookBig": True})
        first = False
        raw = b["text"].strip()
        marked_words = [m.lower() for m in re.findall(r"\*([^*]+)\*", raw)]
        clean = raw.replace("*", "")
        mp3 = os.path.join(work, f"p{part}_b{bi:02d}.mp3")
        wjson = mp3 + ".json"
        if os.path.exists(wjson) and os.path.exists(mp3) and json.load(open(wjson)).get("text") == clean:
            words = json.load(open(wjson))["words"]
        else:
            words = tts(clean, mp3)
            json.dump({"text": clean, "words": words}, open(wjson, "w"))
        words = attach_punct(words, clean)
        d = duration(mp3)
        dur = d + BEAT_GAP + float(b.get("pause", 0))
        # captions
        marked_idx = set()
        mw = [set(re.sub(r"[^\w']", "", x).lower() for x in m.split()) for m in marked_words]
        flat = set().union(*mw) if mw else set()
        for i, w in enumerate(words):
            if re.sub(r"[^\w']", "", w["w"]).lower() in flat:
                marked_idx.add(i)
        for ch in chunk_words(words, marked_idx):
            parts_txt = []
            for j in ch["idx"]:
                wtxt = ass_escape(words[j]["w"])
                parts_txt.append(f"{{\\c&H0042C8F5&}}{wtxt}{{\\c&H00FFFFFF&}}" if j in ch["hl"] else wtxt)
            s = t + words[ch["idx"][0]]["s"] - 0.05
            e = t + words[ch["idx"][-1]]["e"] + 0.12
            caps.append({"s": s, "e": e, "text": " ".join(parts_txt)})
        # make each caption last until the next one (no flicker), within the beat
        audio_list.append((mp3, dur))
        render_beats.append({"scene": scene, "dur": dur})
        t += dur
    for i in range(len(caps) - 1):
        gap = caps[i + 1]["s"] - caps[i]["e"]
        if gap < 0.5:  # close small gaps and never overlap two captions
            caps[i]["e"] = caps[i + 1]["s"]
    # end card holds the last scene
    last = json.loads(json.dumps(render_beats[-1]["scene"])); last["overlay"] = None; last.pop("hookBig", None)
    render_beats.append({"scene": last, "dur": END_CARD})
    total = t + END_CARD
    end_text = f"FOLLOW FOR\\NPART {part + 1}" if part < n_parts else f"FOLLOW FOR\\NEPISODE {ep + 1}"

    # audio track
    wav = os.path.join(work, f"p{part}{sfx}.wav")
    inputs, filt = [], []
    for k, (mp3, dur) in enumerate(audio_list):
        inputs += ["-i", mp3]
        filt.append(f"[{k}:a]aresample=48000,apad,atrim=0:{dur:.3f}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(audio_list))) + f"concat=n={len(audio_list)}:v=0:a=1,apad,atrim=0:{total:.3f},loudnorm=I=-15:TP=-1.5:LRA=9[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ac", "2", wav], check=True)

    # panel video
    panel = os.path.join(work, f"p{part}{sfx}_panel.mp4")
    log(f"Part {part}{sfx}: {len(render_beats) - 1} beats, {total:.1f}s")
    sig = json.dumps(render_beats, sort_keys=True)
    sigf = panel + ".sig"
    if os.path.exists(panel) and os.path.exists(sigf) and open(sigf).read() == sig:
        log("  panel unchanged, reusing")
    else:
        panel_render.render_beats(render_beats, panel, fps=FPS, quality=80 if fast else 90, log=log)
        open(sigf, "w").write(sig)

    # compose 9:16
    ass = os.path.join(work, f"p{part}{sfx}.ass")
    build_ass(ass, ep, part, n_parts, caps, total, end_text)
    fonts = os.path.join(HERE, "fonts")
    end0 = total - END_CARD
    fc = (
        f"[0:v]split[a][b];"
        f"[a]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.32:saturation=0.85[bg];"
        f"[bg][b]overlay=0:{PANEL_Y}[v1];"
        f"[v1]drawbox=x=0:y={PANEL_Y - 2}:w=1080:h=616:color=0x5a5a5a@0.6:t=2,"
        f"drawbox=x=0:y=0:w=1080:h=1920:color=black@0.55:t=fill:enable='gte(t,{end0:.2f})',"
        f"ass={ass}:fontsdir={fonts}[v]"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", panel, "-i", wav, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast" if fast else "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out_mp4], check=True)
    return {"part": part, "variant": variant, "seconds": round(total, 1), "file": out_mp4}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_json")
    ap.add_argument("--parts", default="")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--variant", default="both", choices=["both", "ig", "tt"], help="ig = full parts (Instagram), tt = short TikTok cut (*_TT.mp4)")
    ap.add_argument("--out", default=os.path.join(ROOT, "clips"))
    a = ap.parse_args()
    ep = json.load(open(a.episode_json))
    work = os.path.join(tempfile.gettempdir(), f"wdydn_ep{ep['episode']}")
    sel = [int(x) for x in a.parts.split(",")] if a.parts else list(range(1, len(ep["parts"]) + 1))
    os.makedirs(a.out, exist_ok=True)
    res = []
    variants = ["ig", "tt"] if a.variant == "both" else [a.variant]
    for p in sel:
        for v in variants:
            name = f"The_Silent_City_Ep{ep['episode']}_Part{p}{'_TT' if v == 'tt' else ''}.mp4"
            res.append(build_part(ep, p - 1, work, os.path.join(a.out, name), fast=a.fast, variant=v))
            print(json.dumps(res[-1]), flush=True)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
