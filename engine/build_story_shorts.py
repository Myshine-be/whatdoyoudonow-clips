"""YouTube Shorts from a long story video (Mo, 21/12/2026: 1 long video + 2-3 Shorts per day on YouTube).

  python3 engine/build_story_shorts.py stories/002-the-night-chicago-burned [k ...]

Reads stories/<slug>/shorts.json and builds clips/shorts/<file>_Short<k>.mp4 with the TikTok-v2 vertical style
(engine/build_vertical.py): hook on top, big captions, Andrew voice, WhatDoYouDoNow watermark, end card.
shorts.json = {"shorts": [{"k": 1, "part": 1, "hook": "...", "tag": "...", "end_card": "FULL STORY\\NON THE CHANNEL",
                "beats": [int | {"from": i, "text": "..."}], "youtube": {"title": "...", "description": "...", "tags": [...]}}]}
Beat indexes refer to that part's beats in episode.json. The story's episode.json is never changed.
"""
import json, os, sys, tempfile, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_vertical  # noqa: E402

def main():
    d = sys.argv[1].rstrip("/")
    want = {int(x) for x in sys.argv[2:]}
    ep = json.load(open(os.path.join(d, "episode.json")))
    cfg = json.load(open(os.path.join(d, "shorts.json")))
    out_dir = os.path.join(os.path.dirname(HERE), "clips", "shorts"); os.makedirs(out_dir, exist_ok=True)
    res = []
    for s in cfg["shorts"]:
        if want and s["k"] not in want: continue
        e2 = json.loads(json.dumps(ep))
        p = e2["parts"][s["part"] - 1]
        p["tt2"] = {"hook": s["hook"], "tag": s.get("tag", ep["series"]["label"]), "beats": s["beats"]}
        p["end_card"] = s.get("end_card", "FULL STORY\\NON THE CHANNEL")
        tmp = os.path.join(tempfile.gettempdir(), f"short_{ep['series']['file']}_{s['k']}.json"); json.dump(e2, open(tmp, "w"))
        out = os.path.join(out_dir, f"{ep['series']['file']}_Short{s['k']}.mp4")
        build_vertical.build(tmp, s["part"], out, "short")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
        res.append({"k": s["k"], "out": out, "seconds": round(dur, 1), "mb": round(os.path.getsize(out) / 1e6, 1)})
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
