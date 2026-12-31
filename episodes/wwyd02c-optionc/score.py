"""Sound of OPTION C: starts as the real shower thriller (dry, no joke), then a duel with a whistle, then slapstick. The narrator never laughs. Kit `optionc` belongs to this clip only."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
S = {1: dict(bpm=112, root=33, kit="optionc", plan=[[0, 0, "chase+hit"], [0, "@Naked", "none"], [1, 0, "none"], [2, 0, "hold"], [2, "@Somebody", "drop+hit"], [3, 0, "hold"], [4, 0, "none"], [4, "@C", "drop+rise+hit"], [5, 0, "pulse+hit"], [5, "@Naked", "none"], [6, 0, "none"], [7, 0, "chase+hit"], [8, 0, "none"], [9, 0, "chase+hit"], [10, 0, "none"], [11, 0, "none"], [12, 0, "none"], [13, 0, "pulse+hit"], [13, "@steps", "none"], [14, 0, "none"], [14, "@out", "sad"], [15, 0, "lift+hit"], [15, "@Naked", "none"], [16, 0, "pulse"], [17, 0, "none"], [18, 0, "none"], [18, "@foam", "hold"], [19, 0, "none"], [20, 0, "drive+hit"], [20, "@C", "drop+hit"]])}
B = lambda *L: {str(i): {"sfx": x} for i, x in enumerate(L) if x}
F = {"1": B([["whoosh", 0, .55], ["duelwind", "@Naked", 0, .4], ["duck", "@Naked", .35, .45]], [["tick", 0, .6], ["tick", .5, .5]], [["heartbeat", "@Somebody", 0], ["board", "@house", 0, .7]], [["latch", "@window", 0, .4], ["softknock", "@Answer", 0, .8]], [["tap", 0, .7]],
  [["frontdoor", 0, .7], ["duelwind", "@Naked", .1, .5], ["duck", "@Naked", .55, .35]], [], [["whoosh", "@jump", 0, .55]], [["squeeze", 0, .8], ["thump", .05, .8], ["duck", "@that", .35, .4]], [["skid", 0, .4], ["thump", .15, .7], ["thump", .55, .7]],
  [["slip", 0, .6], ["bodyfall", .72, .9]], [["slip", 0, .5], ["bodyfall", .72, .9]], [["slip", 0, .65], ["bodyfall", .72, 1.0], ["duck", "@again", .55, .5]],
  [["floorstep", "@up", 0, .5], ["floorstep", "@steps", 0, .6], ["squeeze", "@soap", .15, .8]], [["slip", 0, .7], ["strike", .74, .5], ["bodyfall", .72, 1.0], ["duck", "@cold", .15, .5], ["duck", "@cold", .75, .4]],
  [["boom", 0, .4], ["duck", "@Naked", .30, .45]], [["wail", 0, .25], ["frontdoor", "@police", 0, .5]], [], [["whoosh", 0, .25], ["squeeze", "@foam", .25, .7], ["squeeze", "@slide", .10, .6], ["squeeze", "@slide", .52, .65]], [], [["duck", "@you", .1, .4], ["boom", "@C", 0, .5]])}
json.dump(S, open(os.path.join(D, "score.json"), "w"), indent=1); json.dump(F, open(os.path.join(D, "sfx.json"), "w"))
e = json.load(open(os.path.join(D, "episode.json"))); tx = [b["text"].replace("*", "") for b in e["parts"][0]["beats"]]
for i, w in [(int(k), x[1]) for k, v in F["1"].items() for x in v["sfx"]] + [(x[0], x[1]) for x in S[1]["plan"]]:
    if isinstance(w, str) and w[1:] not in re.findall(r"[\w']+", tx[i]): print("MISSING WORD", i, w, "|", tx[i])
