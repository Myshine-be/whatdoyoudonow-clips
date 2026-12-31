"""Sound of OPTION C: starts as the real shower thriller (dry, no joke), then a duel with a whistle, then slapstick. The narrator never laughs. Kit `optionc` belongs to this clip only."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
S = {1: dict(bpm=112, root=33, kit="optionc", plan=[[0, 0, "hold+hit"], [0, "@Somebody", "drop+hit"], [1, 0, "hold"], [2, 0, "none"], [2, "@C", "drop+rise+hit"], [3, 0, "drive+hit"], [3, "@shampoo", "none"], [4, 0, "pulse"], [4, "@loofah", "none"], [5, 0, "pulse+hit"], [5, "@Nobody", "none"], [6, 0, "none"], [7, 0, "none"], [7, "@slide", "chase+hit"], [7, "@bowling", "none"], [8, 0, "none"], [8, "@you", "drop"], [9, 0, "none"], [10, 0, "drive+hit"], [10, "@C", "drop+hit"]])}
B = lambda *L: {str(i): {"sfx": x} for i, x in enumerate(L) if x}
F = {"1": B([["heartbeat", "@Somebody", 0], ["board", "@house", 0, .7]], [["latch", "@window", 0, .4], ["softknock", "@Answer", 0, .8]], [["tap", 0, .7]],
  [["whoosh", 0, .3], ["doorburst", 0, .04, .8], ["whoosh", "@towel", 0, .2], ["duck", "@shampoo", .28, .5]], [["clang", "@crowbar", 0, .25], ["squeeze", "@loofah", .12, .7]], [["duelwind", 0, .35], ["duelwind", "@Nobody", 0, .5], ["duck", "@blinks", .42, .35]],
  [["screama", "@scream", .05, .5], ["screamb", "@louder", .10, .75]], [["slip", "@slip", 0, .7], ["skid", "@slide", 0, .55], ["strike", "@bowling", .02, 1.0], ["bodyfall", "@bowling", .30, .6], ["duck", "@pin", .30, .5]],
  [["wail", 0, .28], ["floorstep", "@arrive", 0, .5], ["duck", "@him", .25, .35], ["duck", "@you", .20, .5]], [["wail", 0, .10], ["duck", "@burglar", .55, .4]], [["boom", "@C", 0, .5]])}
json.dump(S, open(os.path.join(D, "score.json"), "w"), indent=1); json.dump(F, open(os.path.join(D, "sfx.json"), "w"))
e = json.load(open(os.path.join(D, "episode.json"))); tx = [b["text"].replace("*", "") for b in e["parts"][0]["beats"]]
for i, w in [(int(k), x[1]) for k, v in F["1"].items() for x in v["sfx"]] + [(x[0], x[1]) for x in S[1]["plan"]]:
    if isinstance(w, str) and w[1:] not in re.findall(r"[\w']+", tx[i]): print("MISSING WORD", i, w, "|", tx[i])
