"""QC sheets for a 3D episode: two stills (15 % and 85 % of a 3 s beat) per beat, 8 beats per row.
Usage: python3 engine/qc3d.py episodes/ep<NN>/episode.json /tmp/qc3d   -> /tmp/qc3d/part<M>.jpg (Read them!)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np
import render3d

ep = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for pi, part in enumerate(ep["parts"], 1):
    beats = [b for b in part["beats"]]
    missing = [i for i, b in enumerate(beats) if "s3d" not in b]
    if missing: print(f"part {pi}: beats without s3d: {missing}")
    paths = render3d.stills([{"s3d": b["s3d"], "dur": 3} for b in beats if "s3d" in b], [.15, .85], os.path.join(out, f"p{pi}"))
    tiles = []
    for k in range(0, len(paths), 2):
        a, b = (cv2.resize(cv2.imread(p), (180, 320)) for p in paths[k:k + 2])
        t = np.hstack([a, b]); cv2.putText(t, str(k // 2), (6, 28), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 255, 255), 2); tiles.append(t)
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    sheet = np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)])
    cv2.imwrite(os.path.join(out, f"part{pi}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(os.path.join(out, f"part{pi}.jpg"))
