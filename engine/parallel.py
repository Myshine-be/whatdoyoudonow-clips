"""Render beats in several processes at once (one per CPU core) and join the pieces without re-encoding.

Same frames and same encoder settings as a normal render: every piece starts at a beat (= a scene cut).
Used automatically by render3d.render_beats and panel_render.render_beats. Set WDYDN_WORKERS=1 to switch it off.
"""
import json, os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_FRAMES = 240  # below this, starting extra browsers costs more than it saves


def workers(n_beats, frames):
    if frames < MIN_FRAMES: return 1
    return max(1, min(int(os.environ.get("WDYDN_WORKERS") or os.cpu_count() or 1), n_beats))


def split(frames, n):
    """Contiguous (start, end) beat ranges with about the same number of frames."""
    total, out, start, acc = sum(frames), [], 0, 0
    for i, f in enumerate(frames):
        acc += f
        left = len(frames) - i - 1
        if len(out) < n - 1 and (acc >= total * (len(out) + 1) / n or left == n - 1 - len(out)):
            out.append((start, i + 1)); start = i + 1
    out.append((start, len(frames)))
    return out


def render(module, beats, frames, out_mp4, n, fps, starts=None, **kw):
    tmp = tempfile.mkdtemp(prefix="wdydn_par_"); procs = []
    try:
        for k, (a, b) in enumerate(split(frames, n)):
            job = os.path.join(tmp, f"{k}.json"); seg = os.path.join(tmp, f"{k}.mp4")
            extra = {"S0": sum(frames[:a]) / fps} if starts else {}
            json.dump({"module": module, "beats": beats[a:b], "out": seg, "kw": {**kw, **extra, "fps": fps}}, open(job, "w"))
            procs.append((seg, subprocess.Popen([sys.executable, os.path.abspath(__file__), job], env={**os.environ, "WDYDN_WORKERS": "1"})))
        bad = [seg for seg, p in procs if p.wait() != 0]
        if bad: raise RuntimeError(f"parallel render failed: {len(bad)} of {len(procs)} pieces")
        lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s, _ in procs))
        part = out_mp4 + ".join.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", part], check=True)
        got = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", part]).decode().strip().strip(","))
        if got != sum(frames): raise RuntimeError(f"joined video has {got} frames, expected {sum(frames)}")
        os.replace(part, out_mp4)
    finally:
        for _, p in procs:
            if p.poll() is None: p.terminate()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    j = json.load(open(sys.argv[1])); sys.path.insert(0, HERE)
    kw = j["kw"]
    if "size" in kw: kw["size"] = tuple(kw["size"])
    __import__(j["module"]).render_beats(j["beats"], j["out"], **kw)
