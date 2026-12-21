"""Render scene specs to a 1080x612 panel video via headless Chromium.

Usage (library): render_beats(beats, out_mp4, fps=30)
  beats: list of {"scene": {...}, "dur": seconds}
CLI preview:  python3 panel_render.py preview scene.json out.png [t]
"""
import json, subprocess, sys, os, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parallel

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = "file://" + os.path.join(HERE, "render", "panel.html")


def _page(p, scale=1):
    b = p.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
    pg = b.new_page(viewport={"width": 1080, "height": 612}, device_scale_factor=scale)
    pg.goto(PANEL)
    pg.wait_for_function("window.draw !== undefined")
    pg.evaluate("document.fonts.ready")
    return b, pg


def render_beats(beats, out_mp4, fps=30, quality=88, log=print, landscape=False, hide_wm=False, S0=0.0):
    """landscape=True renders crisp 1920x1080 (YouTube) instead of the 1080x612 panel."""
    frames = [int(round(b["dur"] * fps)) for b in beats]; total = sum(frames); nw = parallel.workers(len(beats), total)
    if nw > 1:
        return parallel.render("panel_render", beats, frames, out_mp4, nw, fps, starts=True, quality=quality, landscape=landscape, hide_wm=hide_wm)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                           *(["-vf", "scale=1920:1080"] if landscape else []), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out_mp4], stdin=subprocess.PIPE)
    t0 = time.time(); done = 0; S = S0  # S0 = start time of this piece (parallel render)
    with sync_playwright() as p:
        b, pg = _page(p, 16 / 9 if landscape else 1)
        clip = {"x": 0, "y": 0, "width": 1080, "height": 607.5 if landscape else 612}
        if hide_wm:
            pg.evaluate("document.getElementById('wm').style.display='none'")
        for i, beat in enumerate(beats):
            pg.evaluate("s => setScene(s)", beat["scene"])
            n = int(round(beat["dur"] * fps))
            for f in range(n):
                pg.evaluate(f"draw({f / max(1, n - 1):.5f}, {S:.4f})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=quality, clip=clip))
                S += 1 / fps; done += 1
            if log and (i % 5 == 0 or i == len(beats) - 1):
                el = time.time() - t0
                log(f"  panel {done}/{total} frames, {el:.0f}s elapsed, ~{el / done * (total - done):.0f}s left")
        b.close()
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise RuntimeError("ffmpeg panel encode failed")


def preview(scene, out_png, t=0.5, S=1.0):
    with sync_playwright() as p:
        b, pg = _page(p)
        pg.evaluate("s => setScene(s)", scene)
        pg.evaluate(f"draw({t}, {S})")
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": 1080, "height": 612})
        b.close()


def preview_sheet(scenes, out_png, t=0.5):
    """Render many scenes into one contact sheet (for self-review)."""
    import tempfile
    tmp = tempfile.mkdtemp()
    with sync_playwright() as p:
        b, pg = _page(p)
        paths = []
        for i, sc in enumerate(scenes):
            pg.evaluate("s => setScene(s)", sc)
            pg.evaluate(f"draw({t}, 1.3)")
            fp = os.path.join(tmp, f"{i:03d}.png"); pg.screenshot(path=fp, clip={"x": 0, "y": 0, "width": 1080, "height": 612}); paths.append(fp)
        b.close()
    cols = 4
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"),
                    "-vf", f"scale=480:-1,tile={cols}x{(len(paths) + cols - 1) // cols}:padding=6:color=white", "-frames:v", "1", out_png], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(json.load(open(sys.argv[2])), sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.5)
