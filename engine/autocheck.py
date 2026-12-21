"""Automatic checks of finished videos, so a run only has to look at one overview image.

  python3 engine/autocheck.py <overview.jpg> <video.mp4>[=min-max seconds] ...
Checks: length, 30 fps, resolution, size < 95 MB, sound present + loudness, black picture > 0.7 s, frozen picture > 6 s,
long silence. Prints one line per video (OK / CHECK + reason). Exit code 1 = something to look at.
The overview shows 6 frames per video (first second, 20/40/60/80 %, end card): one row per video.
"""
import json, os, re, subprocess, sys, tempfile


def sh(a): return subprocess.run(a, capture_output=True, text=True)


def check(path, lo=None, hi=None):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,avg_frame_rate", "-of", "json", path])
    if r.returncode: return None, ["unreadable file"]
    j = json.loads(r.stdout); dur = float(j["format"]["duration"]); mb = int(j["format"]["size"]) / 1e6; bad = []
    v = [s for s in j["streams"] if s["codec_type"] == "video"]; a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    if lo and not lo <= dur <= hi: bad.append(f"length {dur:.0f}s, expected {lo:.0f}-{hi:.0f}s")
    if mb > 95: bad.append(f"{mb:.0f} MB, limit 95")
    if not v or (v[0]["width"], v[0]["height"]) not in ((1080, 1920), (1920, 1080)): bad.append("wrong resolution")
    elif v[0]["avg_frame_rate"] != "30/1": bad.append("fps " + v[0]["avg_frame_rate"])
    if not a: return dict(sec=round(dur, 1), mb=round(mb, 1)), bad + ["no sound"]
    e = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "scale=270:-2,blackdetect=d=0.7:pix_th=0.06:pic_th=0.985,freezedetect=n=0.0005:d=6",
            "-af", "silencedetect=n=-45dB:d=3,ebur128", "-f", "null", "-"]).stderr
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", e): bad.append(f"black picture {float(m[1]):.1f}-{float(m[2]):.1f}s")
    for m in re.finditer(r"freeze_start: ([\d.]+)", e):
        if float(m[1]) < dur - 9: bad.append(f"frozen picture from {float(m[1]):.1f}s")
    for m in re.finditer(r"silence_start: ([\d.]+)", e):
        if float(m[1]) < dur - 9: bad.append(f"silence from {float(m[1]):.1f}s")
    l = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    if l and not -18 <= float(l[-1]) <= -11: bad.append(f"loudness {l[-1]} LUFS")
    return dict(sec=round(dur, 1), mb=round(mb, 1), lufs=float(l[-1]) if l else None), bad


def overview(paths, out):
    import cv2, numpy as np
    rows = []
    for p in paths:
        c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); row = []
        for f in (.0, .2, .4, .6, .8, 1.0):
            c.set(cv2.CAP_PROP_POS_FRAMES, min(max(int(n * f), 25), n - 12)); ok, im = c.read()
            if not ok: im = np.zeros((320, 180, 3), np.uint8)
            row.append(cv2.resize(im, (300, round(300 * im.shape[0] / im.shape[1]))))
        r = np.hstack(row); cv2.putText(r, os.path.basename(p), (8, 20), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1); rows.append(r)
    if len(rows) > 4:  # two videos per line keeps the image readable
        rows += [np.zeros_like(rows[-1])] if len(rows) % 2 else []
        if len({r.shape for r in rows}) == 1: rows = [np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]
    w = max(r.shape[1] for r in rows)
    cv2.imwrite(out, np.vstack([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0))) for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 85])


def run(items, out):
    """items = [(path, lo, hi)]. Returns True when everything is OK."""
    ok = True
    for p, lo, hi in items:
        info, bad = check(p, lo, hi); ok &= not bad
        print(("CHECK " if bad else "OK    ") + os.path.basename(p), json.dumps(info), "; ".join(bad), flush=True)
    good = [p for p, _, _ in items if os.path.exists(p)]
    if good: overview(good, out); print("overview:", out)
    return ok


if __name__ == "__main__":
    its = []
    for a in sys.argv[2:]:
        p, _, r = a.partition("="); lo, hi = map(float, r.split("-")) if r else (None, None); its.append((p, lo, hi))
    sys.exit(0 if run(its, sys.argv[1]) else 1)
