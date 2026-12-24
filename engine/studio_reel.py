"""Renderstudio reels -> one file per shot (no re-encoding). Usage: python3 -I studio_reel.py <reels.json> <job.json> <shots full> <shots short> <map.json> <read_asset files dir>
reels.json = [{"part":0,"from":0,"to":7,"frames":1045,"bytes":26188187,"sha":"..."}] (= the out/<job>-r<k> docs). Parts read with read_asset are matched by size and sha256."""
import glob, hashlib, json, os, shutil, subprocess, sys
R, J, full, short, mp, D = sys.argv[1:7]; reels = sorted(json.load(open(R)), key=lambda r: r["part"]); job = json.load(open(J)); fps = job.get("fps", 30)
F = sorted(glob.glob(D + "/**/mcp-claude-artifacts-blob-*.*", recursive=True), key=os.path.basename); M4 = 4194304
size = {f: os.path.getsize(f) for f in F}; h = lambda b: hashlib.sha256(b).hexdigest(); os.makedirs(full, exist_ok=True); os.makedirs(short, exist_ok=True)
def find(r):
    n, last = divmod(r["bytes"], M4)
    for i in range(len(F) - n):   # parts were read in order: n full parts, then the rest
        W = F[i:i + n + 1]
        if sorted(size[f] for f in W) == sorted([M4] * n + [last]):
            rest = [f for f in W if size[f] == last]; big = [f for f in W if size[f] == M4]; b = b"".join(open(f, "rb").read() for f in big + rest)
            if h(b) == r["sha"]: return b
    sys.exit(f"reel {r['part']}: parts missing")
for r in reels:
    p = f"{full}/r{r['part']}.mp4"; open(p, "wb").write(find(r)); t = 0
    for i in range(r["from"], r["to"]):
        n = max(1, round(job["items"][i]["dur"] * fps + 1e-9)); o = f"{full}/{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t / fps - .001):.5f}", "-i", p, "-frames:v", str(n), "-c", "copy", "-avoid_negative_ts", "make_zero", o], check=True)
        c = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", o], capture_output=True, text=True).stdout.strip().strip(",") or 0)
        if c != n: print("shot", i, "frames", c, "!=", n)
        t += n
    if t != r["frames"]: print("reel", r["part"], "frames", t, "!=", r["frames"])
    os.remove(p)
for i, k in enumerate(json.load(open(mp))): shutil.copy(f"{full}/{k:02d}.mp4", f"{short}/{i:02d}.mp4")
print("ok", len(glob.glob(full + "/[0-9]*.mp4")), "shots")
