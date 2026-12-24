"""QC sheets for a 3D episode: two stills (15 % and 85 % of a 3 s beat) per beat, 8 beats per row.
Usage: python3 engine/qc3d.py episodes/ep<NN>/episode.json /tmp/qc3d   -> /tmp/qc3d/part<M>.jpg (Read them!)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np
import render3d

def check_collisions(page, scene, duration, fps, label):
    page.setup(scene)
    failure = page.pg.evaluate("""([dur,fps])=>{
      let counts=new Map();
      window.boundsOnly=true;
      try {
        for(let i=0;i<Math.ceil(dur*fps);i++){
          const next=new Map();
          for(const pair of window.renderAt(i/fps,dur)){
            const n=(counts.get(pair)||0)+1;
            if(n>2)return [i,pair];
            next.set(pair,n);
          }
          counts=next;
        }
      } finally {window.boundsOnly=false}
    }""",[duration,fps])
    if failure:
        raise SystemExit(f"{label} frame {failure[0]}: overlap {failure[1]} (3 consecutive frames)")



MOVING = ("walk", "run", "limp", "crawl", "sneak", "carry_rifle", "gallop", "trot", "bearer_front", "bearer_back")
def check_facing(scene, label):
    """Nobody walks backwards or sideways (Mo, 24/12/2026: the litter bearers of True Story #1 walked backwards)."""
    import math
    bad = []
    for c in scene.get("cast", []):
        if not c.get("to") or c.get("act") not in MOVING or c.get("backwards") or "face" not in c: continue
        dx, dz = c["to"][0] - c.get("at", [0, 0, 0])[0], c["to"][2] - c.get("at", [0, 0, 0])[2]
        if math.hypot(dx, dz) < .05: continue
        off = (math.degrees(math.atan2(dx, dz)) - c["face"] + 180) % 360 - 180
        if abs(off) > 50: bad.append(f"{label}: {c.get('id') or c.get('kind')} ({c['act']}) faces {c['face']} but moves towards {math.degrees(math.atan2(dx, dz)):.0f}")
    return bad

ep = json.load(open(sys.argv[1]));
_bad = [x for pi, part in enumerate(ep["parts"], 1) for i, b in enumerate(part["beats"]) if "s3d" in b for x in check_facing(b["s3d"], f"part {pi} beat {i}")]
if _bad: raise SystemExit("WALKING THE WRONG WAY — fix `face` (or drop it: it then follows `to`):\n  " + "\n  ".join(_bad))
ep = ep; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for pi, part in enumerate(ep["parts"], 1):
    beats = [b for b in part["beats"]]
    missing = [i for i, b in enumerate(beats) if "s3d" not in b]
    if missing: print(f"part {pi}: beats without s3d: {missing}")
    paths = render3d.stills([{"s3d": b["s3d"], "dur": 3} for b in beats if "s3d" in b], [.15, .85], os.path.join(out, f"p{pi}"))
    with render3d._Page(180,320) as page:
        for index,b in enumerate(beats):
            if "s3d" in b:
                check_collisions(page,b["s3d"],b.get("dur") or b["s3d"].get("dur") or 3,
                                 b.get("fps",ep.get("fps",30)),f"part {pi} beat {index}")
    # OpenCV image checks (Claude 21/12/2026): too dark, empty frames, camera inside an object (one flat colour fills the frame)
    warn = []
    for k, pth in enumerate(paths):
        im = cv2.imread(pth); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        if g.mean() < 14: warn.append(f"beat {k // 2} still {k % 2}: too dark (mean {g.mean():.0f})")
        if g.std() < 6: warn.append(f"beat {k // 2} still {k % 2}: almost uniform frame (std {g.std():.1f}) — empty or camera inside an object")
        hist = cv2.calcHist([g], [0], None, [32], [0, 256]).ravel(); 
        if hist.max() / hist.sum() > .82: warn.append(f"beat {k // 2} still {k % 2}: one tone fills {hist.max() / hist.sum():.0%} of the frame")
    for w in warn: print(f"part {pi} WARNING {w}")
    tiles = []
    for k in range(0, len(paths), 2):
        a, b = (cv2.resize(cv2.imread(p), (180, 320)) for p in paths[k:k + 2])
        t = np.hstack([a, b]); cv2.putText(t, str(k // 2), (6, 28), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 255, 255), 2); tiles.append(t)
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    sheet = np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)])
    cv2.imwrite(os.path.join(out, f"part{pi}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(os.path.join(out, f"part{pi}.jpg"))
