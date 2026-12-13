"""Self-review: contact sheet of every beat of an episode (one PNG per part).
   python3 engine/qc.py episodes/epNN/episode.json OUTDIR"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panel_render
ep = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for i, p in enumerate(ep["parts"]):
    f = os.path.join(out, f"ep{ep['episode']}_part{i + 1}_sheet.png")
    panel_render.preview_sheet([b["scene"] for b in p["beats"]], f, t=0.6)
    print(f)
