"""Pre-generate all TTS for an episode in parallel (cache used by build_episode.py).
   python3 engine/pretts.py episodes/epNN/episode.json [parts e.g. 2,3,4]"""
import asyncio, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_episode as be

async def one(sem, text, mp3):
    async with sem:
        for i in range(4):
            try:
                words = await asyncio.wait_for(be._tts(text, mp3), 90)
                json.dump({"text": text, "words": words}, open(mp3 + ".json", "w")); return
            except Exception as e:
                err = e
        print("FAIL", mp3, err, flush=True)

async def main():
    be._patch_certs()
    ep = json.load(open(sys.argv[1])); work = os.path.join(tempfile.gettempdir(), f"wdydn_{ep['series']['file']}" if ep.get("series") else f"wdydn_ep{ep['episode']}")  # same cache as build_youtube.py; os.makedirs(work, exist_ok=True)
    parts = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, len(ep["parts"]) + 1)
    sem = asyncio.Semaphore(3); jobs = []
    for p in parts:
        for bi, b in enumerate(ep["parts"][p - 1]["beats"]):
            clean = b["text"].strip().replace("*", ""); mp3 = os.path.join(work, f"p{p}_b{bi:02d}.mp3")
            if os.path.exists(mp3 + ".json") and json.load(open(mp3 + ".json")).get("text") == clean: continue
            jobs.append(one(sem, clean, mp3))
    await asyncio.gather(*jobs); print("done", len(jobs))
asyncio.run(main())
