"""ONE command for the whole build: voice -> clips -> YouTube video + thumbnail -> automatic checks. No AI needed while it runs.

  python3 engine/build_all.py <episode.json> [--only clips|youtube] [--parts 1,3] [--force] [--dry]

- 3D episode with tt2 blocks: _V (Instagram/Facebook) + _TTV (TikTok) per part + the YouTube video. Story (no tt2): only YouTube.
- Finished files are skipped when nothing changed (run it again after a stop or a fix: it only builds what is missing).
- Full log: <work>/build.log. The terminal only shows one short line per step and the check result.
- Exit code 0 = all built and OK; 1 = something to look at (CHECK/FAILED lines); overview image: <work>/overview.jpg
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import autocheck


def sig(ep, what):
    h = hashlib.sha1(json.dumps([ep, what], sort_keys=True).encode())
    for f in ("render3d/scene3d.html", "render/renderer.js", "render/panel.html", "build_vertical3d.py", "build_youtube.py", "render3d.py", "panel_render.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser(); a.add_argument("episode"); a.add_argument("--only", choices=["clips", "youtube"])
    a.add_argument("--parts"); a.add_argument("--force", action="store_true"); a.add_argument("--dry", action="store_true"); a = a.parse_args()
    ep = json.load(open(a.episode)); sr = ep.get("series") or {}; n = ep["episode"]
    pre = sr.get("file") or f"The_Silent_City_Ep{n}"
    work = os.path.join(tempfile.gettempdir(), f"wdydn_build_{pre}"); os.makedirs(work, exist_ok=True)
    clips = os.path.join(ROOT, "clips"); jobs = []
    parts = [int(x) for x in a.parts.split(",")] if a.parts else range(1, len(ep["parts"]) + 1)
    if a.only != "youtube":
        for m in parts:
            p = ep["parts"][m - 1]
            if "tt2" not in p or not all("s3d" in b for b in p["beats"]): continue
            for mode, suf, lo, hi in (("full", "V", 75, 135), ("short", "TTV", 25, 50)):
                out = os.path.join(clips, f"{pre}_Part{m}_{suf}.mp4")
                jobs.append((out, [os.path.join(HERE, "build_vertical3d.py"), a.episode, str(m), out, mode], sig([p, sr, n, len(ep["parts"])], mode), lo, hi))
    if a.only != "clips" and "youtube" in ep:
        out = os.path.join(clips, "youtube", f"{pre}_Full.mp4")
        jobs.append((out, [os.path.join(HERE, "build_youtube.py"), a.episode], sig(ep, "yt"), *((480, 660) if pre.startswith("Story_") else (300, 540))))
    if not jobs: raise SystemExit("nothing to build: no tt2+s3d parts and no youtube block")
    if a.dry:
        for j in jobs: print(os.path.relpath(j[0], ROOT))
        return
    log = open(os.path.join(work, "build.log"), "a"); failed = []; t00 = time.time()

    def step(name, cmd):
        for k in (1, 2):
            t = time.time(); r = subprocess.run([sys.executable, *cmd], stdout=log, stderr=log, cwd=ROOT).returncode
            print(f"{'done  ' if r == 0 else 'FAILED'} {name} ({(time.time() - t) / 60:.1f} min)", flush=True)
            if r == 0: return True
        failed.append(name); return False

    if any(j[1][0].endswith("build_youtube.py") for j in jobs): step("voice", [os.path.join(HERE, "pretts.py"), a.episode])
    for out, cmd, s, lo, hi in jobs:
        sf = os.path.join(work, os.path.basename(out) + ".sig")
        if not a.force and os.path.exists(out) and os.path.exists(sf) and open(sf).read() == s:
            print("skip   " + os.path.basename(out) + " (unchanged)"); continue
        if step(os.path.basename(out), cmd): open(sf, "w").write(s)
    ok = autocheck.run([(j[0], j[3], j[4]) for j in jobs if os.path.exists(j[0])], os.path.join(work, "overview.jpg"))
    print(f"{'ALL OK' if ok and not failed else 'LOOK AT THIS'} - {(time.time() - t00) / 60:.0f} min total" + (f" - failed: {', '.join(failed)}, see {log.name}" if failed else ""))
    sys.exit(0 if ok and not failed else 1)


if __name__ == "__main__":
    main()
