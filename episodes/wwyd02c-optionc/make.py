"""OPTION C (comedy, fiction; script approved by Mo 31/12/2026 09:28): You fight him. Naked. The narrator stays dead serious. Never show the body: soap foam always covers it."""
import os, json
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "..", "wwyd02-shower", "make.py")).read().split("# ---------------------------------------------------------------- part 1")[0]
exec(compile(src.replace("os.path.abspath(__file__)", "__file__"), "helpers", "exec"), globals())
FOAM = dict(tone="#f4e8e0", flush=.35, wet=1, cut=0, brow=.42, foam=2, cloth=dict(color="#f2f6f8", wet=0), trim="#f2f6f8", look=dict(art=None, trousers="#f2f6f8", skip=["trim", "boots"]))
H = os.path.dirname(os.path.abspath(__file__))
def FS(at, face=0, act="idle", **k): return SAM(at, face, act, st=k.pop("st", FOAM), **k)
def BAD(at, face=0, act="idle", foam=0, **k):
    c = HIM(at, face, act, **k)
    if foam: c["state"]["foam"] = 2
    return c
NC = dict(chain=False); HL = dict(hall=3.0, fill=.9, **NC); BLUE = dict(police=.0, policeI=2.4, hall=3.0, fill=.9, chain=False)
P_ = lambda t, at, rot=(0, 0, 0), **k: dict(type=t, at=list(at), rot=list(rot), solid=False, **k)
HZ = (.0, 0, -2.35); SZ = (.0, 0, -.35)      # the duel: him at the front door side, you at the bathroom side
BAR = lambda y=1.50: (dict(r=[-.10, y, -1.98], l=[.10, y + .03, -1.90], pose="grip"), P_("crowbar", (.0, y + .16, -1.62), (0, 90, 66)))
LF = lambda: (dict(r=[-.22, 1.72, -.80], pose="grip"), P_("loofah", (-.22, 1.80, -.86), scale=.75))
r1, bar = BAR(); r2, loof = LF()
B1 = [
 ("You're in the *shower*. *Somebody* is in your *house*.",
  SH([[0, "sleep"]], d=.66, side=.30, up=.05),
  "Somebody", B(C([.95, 1.75, 1.15], [-1.0, 1.65, -.7], to=[.80, 1.75, .95], fov=54), water=1, steam=.9, curtain=[-1.9, .60], ghost=.75, lamp=2.0),
  "house", O(C([.35, .85, 1.4], [0, 1.35, -3], to=[.30, .85, 1.1], fov=46), [HIM((.05, 0, -2.6), 0, "walk", to=[.05, 0, -1.7])], hall=.9, amb=.25, fill=.2, **NC)),
 ("Option A. The *window*. Option B. *Answer* him.",
  B(C([.75, 2.05, .35], [1.24, 2.15, -1.6], to=[.95, 2.10, -.35], fov=52), moon=3.5, lamp=1.6),
  "B", B(C([.45, .26, .92], [1.95, .12, .60], to=[.72, .20, .86], fov=38), shoes={}, lamp=1.5, hall=1.8)),
 ("You pick option *C*.",
  B(FA(TUB, 60, .56, .18, -.02, 42, dy=.04, shake=.12), [FS(TUB, 60, moods=[[0, "fear"], [.5, "determined"]])], water=0, steam=.8, curtain=[-1.9, -1.62], amb=.55, lamp=1.5, fill=.25)),
 ("You *kick* the door open. No *towel*. No *plan*. Just *shampoo*.",
  O(C([-.92, 1.15, 2.80], [.80, 1.45, 1.90], to=[-.88, 1.15, 2.74], fov=62, shake=1.6, calm=3), [FS((1.55, .42, 1.95), -90, mood="scream", kick=0, kickTo=[-1.15, 1.2, -1.35, .15], to=[.45, .12, 1.95])], bdoor=[-.06, .13, 1.5], bathlight=5, **HL),
  "towel", O(C([-.95, .55, 1.35], [.60, 1.30, 1.95], to=[-.90, .50, 1.42], fov=66), [FS((.45, 0, 1.95), -90, mood="determined", reach=dict(r=[.42, 1.42, 2.36], l=[.42, 1.42, 1.54], pose="fist"))], bdoor=[-1, .1, 1.5], bathlight=5, **HL),
  "plan", O(FA((.10, 0, 1.95), -90, .60, .14, -.03, 44, shake=.1), [FS((.10, 0, 1.95), -90, mood="determined")], bdoor=[-1, .1, 1.5], bathlight=4, **HL),
  "shampoo", O(C([-.86, 1.62, 1.70], [-.36, 1.64, 2.05], to=[-.83, 1.62, 1.74], fov=50), [FS((.10, 0, 1.95), -90, mood="determined", reach=dict(r=[-.32, 1.54, 2.02], pose="grip"))], [P_("shampoo", (-.38, 1.60, 2.02), (0, -90, 0), scale=.85)], bdoor=[-1, .1, 1.5], bathlight=4, **HL)),
 ("He has a *crowbar*. You have a *loofah*.",
  O(C([-.40, 1.40, -.75], [.02, 1.72, -2.2], to=[-.34, 1.42, -.95], fov=42), [HIM(HZ, 0, reach=r1, mood="angry")], [bar], **HL),
  "loofah", O(C([-.50, 1.45, -1.95], [-.06, 1.76, -.45], to=[-.44, 1.47, -1.80], fov=42), [FS(SZ, 180, mood="determined", reach=r2)], [loof], bathlight=4, **HL)),
 ("He *looks* at you. *You* look at him. *Nobody* blinks.",
  O(FA(HZ, 0, .50, .02, .0, 34, dx=.05), [HIM(HZ, 0, mood="angry", blink=False)], **HL),
  "You", O(FA(SZ, 180, .50, -.02, .0, 34, dx=.03), [FS(SZ, 180, mood="determined", blink=False)], bathlight=4, **HL),
  "Nobody", O(C([3.9, 1.50, -1.54], [0, 1.50, -1.54], to=[3.4, 1.50, -1.54], fov=52), [HIM(HZ, 0, reach=r1, mood="angry", blink=False), FS((0, 0, -.72), 180, mood="determined", reach=dict(r=[-.22, 1.72, -1.17], pose="grip"), blink=False)], [bar, P_("loofah", (-.22, 1.80, -1.23), scale=.75)], tv=0, lamp=2, **HL)),
 ("You *scream*. He screams *louder*.",
  O(FA(SZ, 180, .60, -.14, -.04, 46, shake=.9), [FS(SZ, 180, mood="scream", blink=False)], bathlight=4, **HL),
  "louder", O(FA(HZ, 0, .54, .06, -.05, 50, dx=.09, shake=.6), [HIM(HZ, 0, mood="scream", blink=False)], **HL)),
 ("You *slip*. You *slide* down the whole *hallway*. And you take him out like a *bowling* pin.",
  O(C([-.45, .85, .25], [.05, .95, 2.3], to=[-.42, .75, .35], fov=60, shake=.6), [FS((.05, 0, 2.3), 180, "fall", mood="surprise")], bathlight=4, **HL),
  "slide", O(C([.22, .26, -.7], [.0, .52, 2.0], to=[.22, .24, -1.3], fov=50, shake=.5), [FS((.0, 0, 2.2), 180, "crawl", mood="scream", to=[0, 0, .2])], bathlight=4, **HL),
  "hallway", O(C([.35, 1.05, 2.8], [0, .8, -2.35], to=[.25, .95, 1.6], fov=50, shake=.4), [FS((.0, 0, 1.2), 180, "crawl", mood="scream", to=[0, 0, -1.0]), HIM(HZ, 0, reach=BAR(1.18)[0], mood="scream")], [BAR(1.18)[1]], **HL),
  "bowling", O(C([-.75, .70, -.35], [.10, .75, -2.4], to=[-.72, .66, -.45], fov=62, shake=2.5, calm=3), [FS((.35, 0, -.9), 180, "crawl", mood="scream", to=[.35, 0, -2.0]), HIM((-.10, 0, -2.5), 0, "fall", mood="surprise")], **HL)),
 ("The *police* arrive. They look at *him*. They look at *you*.",
  O(C([.10, 1.45, -.6], [0, 1.4, -4], to=[.10, 1.45, -.7], fov=52), [GUARD((.02, 0, -3.4), 0, "idle", mood="focus")], front=[-1, .1, 1.4], **BLUE),
  "him", O(C([-.55, 1.35, -.6], [.05, .25, -1.9], to=[-.5, 1.25, -.7], fov=52), [BAD((.0, 0, -1.9), 0, "lie", foam=1, mood="dazed")], [P_("loofah", (.02, .42, -2.1), scale=.9), P_("duck", (.45, 0, -1.55), (0, -40, 0), scale=1.4)], **BLUE),
  "you", O(C([-.15, 1.15, -2.75], [.0, 1.75, -.35], to=[-.13, 1.17, -2.60], fov=62), [FS(SZ, 180, mood="smile", reach=dict(r=[-.43, 1.42, -.40], l=[.43, 1.42, -.40], pose="fist"))], [P_("duck", (.0, 2.50, -.36), (0, 180, 0), scale=1.5)], bathlight=4, **BLUE)),
 ("*Sir*, which one of you is the *burglar*?",
  O(FA((.02, 0, -2.6), 0, .78, .10, .0, 42, dx=.05), [COP((.02, 0, -2.6), 0, talk=True, moods=[[0, "confused"]])], front=[-1, .1, 1.4], **BLUE),
  "burglar", O(C([.0, 1.60, -3.1], [.0, 1.55, -.4], to=[.0, 1.60, -2.85], fov=56), [BAD((.40, 0, -.55), 180, foam=1, mood="confused"), FS((-.40, 0, -.45), 180, mood="smile", reach=dict(r=[-.62, 1.86, -.86], pose="grip"))], [P_("loofah", (-.62, 1.94, -.92), scale=.8), P_("duck", (.40, 2.46, -.56), (0, 180, 0), scale=1.4)], bathlight=3, **BLUE)),
 ("What would *you* do? *A*, *B*, or *C*?",
  O(FA(SZ, 180, .66, .10, -.05, 46, shake=.1), [FS(SZ, 180, moods=[[0, "determined"], [1.0, "smile"]], reach=dict(r=[-.30, 1.80, -.72], pose="grip"))], [P_("loofah", (-.31, 1.88, -.78), scale=.8)], bathlight=4, **HL)),
]
HOLD = {"option *C*": .35, "*Nobody* blinks": .45, "*burglar*": .5, "*crowbar*": .15, "screams *louder*": .75, "*bowling* pin": .7}
n = 0; P = []
for b in B1: P.append(cp(dict(text=b[0], s3d=b[1], **({"hold": h} if (h := next((v for q, v in HOLD.items() if q in b[0]), None)) else {}), **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
for b in P:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=2, title="Option C: You Fight Him", series=dict(name="WHAT WOULD YOU DO?", label="OPTION C", file="WWYD_02_OptionC"),
    parts=[dict(tt_hook="OPTION C.", part_label=False, tt2=dict(hook="OPTION C.", tag="WHAT WOULD YOU DO?", beats=[]), beats=P, end_y=330, end_card="A, B...\\NOR C?")])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(P), "beats", n, "shots")
