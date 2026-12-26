"""Render 3D beats (engine/render3d/scene3d.html) to a 1080x1920 video or to stills.

render_beats([{"s3d": {...}, "dur": 3.2}, ...], out_mp4, fps=30, size=(1080, 1920))  # (1920, 1080) for YouTube
stills([{"s3d": {...}, "dur": 3}, ...], [t_frac, ...], out_dir) -> list of jpg paths (QC)
"""
import base64, functools, http.server, os, socketserver, subprocess, threading
from playwright.sync_api import sync_playwright

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render3d")


def _server():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE)
    h.log_message = lambda *a: None
    srv = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class _Page:
    def __init__(self, w=1080, h=1920, page="scene3d.html"):  # page="explode3d.html" for exploded-view explainers
        self.w, self.h, self.page = w, h, page

    def __enter__(self):
        self.srv = _server(); self.pw = sync_playwright().start()
        self.b = self.pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        self.pg = self.b.new_page(viewport={"width": self.w, "height": self.h})
        self.errors = []
        self.pg.on("pageerror", lambda e: self.errors.append(str(e)))
        self.pg.goto(f"http://127.0.0.1:{self.srv.server_address[1]}/{self.page}?w={self.w}&h={self.h}" + ("&v2=1" if os.environ.get("WDYDN_V2") == "1" else ""))  # WDYDN_V2=1: old kinds -> v2 kinds
        self.pg.wait_for_function("window.ready === true", timeout=60000)
        return self

    def setup(self, s3d):
        self.pg.evaluate("async s => { await window.ensure?.(s); window.setup(s); }", s3d)
        if self.errors: raise RuntimeError("scene3d error: " + "; ".join(self.errors))

    def frame(self, t, dur):
        d = self.pg.evaluate(f"window.renderAt({t:.4f}, {dur:.4f})")
        return base64.b64decode(d.split(",", 1)[1])

    def __exit__(self, *a):
        self.b.close(); self.pw.stop(); self.srv.shutdown()


def render_beats(beats, out_mp4, fps=30, crf=19, size=(1080, 1920), page="scene3d.html"):
    tmp = out_mp4 + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    total = 0
    with _Page(*size, page=page) as p:
        for b in beats:
            p.setup(b["s3d"]); n = max(1, round(b["dur"] * fps))
            for i in range(n):
                ff.stdin.write(p.frame(i / fps, b["dur"]))
            total += n
    ff.stdin.close()
    if ff.wait() != 0: raise RuntimeError("ffmpeg failed")
    os.replace(tmp, out_mp4)
    return total / fps


def stills(beats, fracs, out_dir, size=(1080, 1920), page="scene3d.html"):
    os.makedirs(out_dir, exist_ok=True); paths = []
    with _Page(*size, page=page) as p:
        for bi, b in enumerate(beats):
            p.setup(b["s3d"])
            for f in fracs:
                path = os.path.join(out_dir, f"b{bi:02d}_{int(f * 100):03d}.jpg")
                open(path, "wb").write(p.frame(b["dur"] * f, b["dur"])); paths.append(path)
    return paths
