"""Music plan of the trunk: almost nothing, a pulse, then the whistle alone; it turns when the handle glows. Cues: engine/score.py"""
import json, os
S = {1: dict(bpm=92, root=33, style="heist", plan=[[0, 0, "hold+hit"], [0, "@car", "drive"], [1, 0, "pulse"], [2, 0, "hold"], [2, "@Listen", "drop"], [3, 0, "drop"], [3, "@stops", "drop+hit"], [4, 0, "hold"], [4, "@bumps", "drive+hit"], [4, "@bell", "pulse+rise"], [5, 0, "drop+rise"], [5, "@handle", "chase+hit"]])}
json.dump(S, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.json"), "w"), indent=1)
