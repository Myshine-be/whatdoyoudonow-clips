"""Sound of THE DOG DOOR: two seconds of thriller, then a tiptoe comedy. Silence right before every joke. Kit `dogdoor` belongs to this clip only."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
S = {1: dict(bpm=104, root=36, kit="dogdoor", plan=[[0, 0, "hold+hit"], [0, "@dog", "none"], [1, 0, "hold"], [1, "@don't", "pulse"], [2, 0, "pulse"], [3, 0, "none"], [3, "@C", "drop+rise+hit"], [3, "@Pretend", "pulse"], [4, 0, "none"], [5, 0, "none"], [6, 0, "pulse"], [7, 0, "drive"], [8, 0, "none"], [9, 0, "pulse"], [9, "@pulls", "drive"], [10, 0, "chase+hit"], [11, 0, "none"], [12, 0, "none"], [13, 0, "hold"], [13, "@other", "none"], [14, 0, "none"], [15, 0, "drive+hit"], [15, "@C", "drop+hit"]])}
B = lambda *L: {str(i): {"sfx": x} for i, x in enumerate(L) if x}
F = {"1": B([["flapdoor", 0, .55], ["boom", .05, .45], ["flapdoor", "@dog", .1, .75]], [["board", 0, .35]], [["softknock", "@through", 0, .6], ["tick", "@phone", 0, .5]], [["tick", 0, .5], ["floorstep", "@Pretend", 0, .5]], [], [["floorstep", 0, .4]],
  [["growl", "@growl", 0, .75], ["flapdoor", "@slides", 0, .5], ["skitter", "@slides", .12, .7]], [["crunch", "@eat", .05, .9], ["flapdoor", "@another", -.15, .4], ["skitter", "@another", 0, .7]], [], [["thump", "@sit", .1, .8], ["skid", "@pulls", .2, .3], ["flapdoor", "@slipper", .1, .5]],
  [["squeeze", "@toe", 0, .7], ["skid", "@start", .1, .35], ["squeeze", "@tug-of-war", .1, .6]], [["flapdoor", "@head", -.05, .8]], [["thump", .35, .5]], [["flapdoor", 0, .7], ["bark", "@door", .35, .5]], [["bark", .75, .55]], [["tick", "@A", 0, .4], ["tick", "@B", 0, .4], ["bark", "@C", .25, .6]])}
json.dump(S, open(os.path.join(D, "score.json"), "w"), indent=1); json.dump(F, open(os.path.join(D, "sfx.json"), "w"))
e = json.load(open(os.path.join(D, "episode.json"))); tx = [b["text"].replace("*", "") for b in e["parts"][0]["beats"]]
for i, w in [(int(k), x[1]) for k, v in F["1"].items() for x in v["sfx"]] + [(x[0], x[1]) for x in S[1]["plan"]]:
    if isinstance(w, str) and w[1:] not in re.findall(r"[\w'-]+", tx[i]): print("MISSING WORD", i, w, "|", tx[i])
