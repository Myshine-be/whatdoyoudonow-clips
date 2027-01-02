"""THE DOG DOOR (comedy, fiction). Story by ChatGPT (handoff/tasks/2027-01-01_script-wwyd-comedy.result.md #1), picked by Mo 2/1/2027.
Changes by Claude: the two identical doors are already shown in the beginning (so the ending is clear at once), the narrator barks himself, dead serious."""
import os, json
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "..", "wwyd02-shower", "make.py")).read().split("# ---------------------------------------------------------------- part 1")[0]
exec(compile(src.replace("os.path.abspath(__file__)", "__file__"), "helpers", "exec"), globals())
H = os.path.dirname(os.path.abspath(__file__))
# "you": flannel pyjamas with piping, pink slippers, a day without shaving; matte, dry skin (the robe of the shower story was wet)
ROBE = dict(tone="#f6e6da", flush=.35, wet=0, matte=1, stub=.55, cut=0, brow=.40, cloth=dict(color="#4a6a98", stripe=["#dfe6ee", 26]), trim="#f1ece0", collarColor="#4a6a98", look=dict(art="pajama", collarColor="#4a6a98", trousers="#4a6a98", trouserStripe=["#dfe6ee", 26], boots="#e2557d"))
P_ = lambda t, at, rot=(0, 0, 0), **k: dict(type=t, at=list(at), rot=list(rot), solid=False, **k)
HL = dict(hall=3.2, fill=.9, chain=False, flap=0, fdoor="#2f5a50")
def I(cam, cast=(), props=(), **k): return O(cam, cast, props, **{**HL, **k})                       # inside, the hall: the flap is at (-.05, .52, -3.95)
def X(cam, cast=(), props=(), **k): return dict(set="porch", time="moonlit", look=LK(vol=0, gobo=0), cast=list(cast), props=list(props), cam=cam, porch=dict(a=0, b=0, fill=.8, **{}) | k)   # outside: your door x -.95, his x .95
NBP = os.environ.get("NBP", "ctrl1")
def NB(at, face=0, act="idle", **k): return dict(kind="lord_z", person=NBP, id="nb", at=list(at), face=face, act=act, show="n", state=dict(tone="#f8e4d6", flush=.45, matte=1, stub=.25, brow=.5, glasses=True, cloth=dict(color="#e6e9ec"), trim="#e6e9ec", look=dict(art="tie2", collarColor="#f2f3f3", trousers="#5a4a38", hairC="#5c3a22", brow="#5c3a22", hair=dict(root="#4a2e1a", tip="#7e5534"))), **{"mood": "neutral", **k})
MAN, FX, AX, BX = "en-US-BrianNeural", -.05, -.78, .78     # FX: flap in the hall, AX / BX: your door and his, seen from outside
GRAB = lambda x, y, z, pose="claw", **k: dict(r=[x, y, z], pose=pose, **k)
_e = json.load(open(os.path.join(H, "..", "wwyd02-shower", "episode.json")))["parts"][0]["beats"]; B1S = [q for b in _e for q in [b["s3d"]] + [c["s3d"] for c in b.get("cuts", [])]]
def DG(at, face=180, dog=None, **k): return SAM(at, face, "crawl", dog=dog or dict(up=0), **k)     # you, on hands and knees
def NH(**k): return NB((FX, 0, -4.93), 0, "crawl", dog=dict(low=.5), **k)      # his arm through the flap, seen from inside (the body stays behind the door)
ME = (FX, 0, -2.90)                 # head about z -3.75
def HO(at0=None, **k): return DG((AX, -.34, at0 or -.50), 0, **(dict(to=[AX, -.34, -.38]) if at0 else {}), reach=dict(r=[AX - .2, .0, -.40], l=[AX + .2, .0, -.40], pose="flat"), **k)   # your head out of the flap
DOGOUT = (BX, -.40, -.28)
SL = "#e2557d"
FACE = lambda d=.64, sx=.16, dy=0, fov=48, push=.9, **k: C([FX + sx, .98 + dy, -3.06 - d], [FX, .97, -3.06], to=[FX + sx * push, .98 + dy, -3.06 - d * push], fov=fov, **k)   # his face on all fours (body at z -2.15)
def YOU(z=-2.15, **k): return DG((FX, 0, z), **k)
FRONT = lambda x=-.84, y=1.30, fov=60, **k: C([x, y, -3.78], [FX + .22, .66, -2.60], to=[x * .9, y * .95, -3.72], fov=fov, **k)
B1 = [
 (dict(hold=.05), "You see *fingers* coming through your *dog door*.",
  I(C([.40, .46, -2.86], [FX + .02, .27, -3.68], to=[.32, .40, -3.00], fov=48, shake=.2), [NH(reach=GRAB(FX + .02, .42, -3.80, "claw", hit=.055, to=dict(r=[FX + .03, .27, -3.60], at=.0, dur=.30)))], [P_("slipper", (FX + .04, 0, -3.36), (0, 165, 0), color=SL)], flap=[[0, 48], [.4, 66]]),
  "through", I(FA((FX, 0, -2.2), 180, .70, .16, -.05, 46, dx=.03, shake=.3), [SAM((FX, 0, -2.2), 180, moods=[[0, "shock"]])]),
  "dog", I(C([.55, .62, -2.55], [FX, .50, -3.90], to=[.46, .58, -2.72], fov=50), [], [P_("slipper", (FX + .04, 0, -3.36), (0, 165, 0), color=SL)], flap=[[0, 62], [.16, -8], [.30, 14], [.44, -4], [.56, 0]])),
 (dict(hold=.25), "You live *alone*. You don't own a *dog*.",
  X(C([.10, 1.75, 5.9], [0, 1.25, 0], to=[.06, 1.70, 5.2], fov=46), [NB((AX, 0, .78), 180, "crouch")], [P_("groceries", (.0, 0, .62), (0, 20, 0), scale=1.25)]),
  "don't", I(C([.42, .86, -3.55], [FX, 1.40, -2.1], to=[.36, .88, -3.40], fov=60), [SAM((FX, 0, -2.1), 180, moods=[[0, "confused"]])])),
 (dict(), "*A*, call out through the door. *B*, run upstairs for your *phone*.",
  I(C([.86, 1.98, -3.74], [FX, 1.94, -3.36], to=[.78, 1.98, -3.72], fov=58), [SAM((FX, 0, -3.25), 180, talk=True, mood="fear", reach=dict(r=[.14, 1.90, -3.72], l=[-.24, 1.90, -3.72], pose="flat"))]),
  "B", B1S[20]),
 (dict(hold=.15), "You pick *C*. Pretend you're a *guard dog*.",
  I(FA((FX, 0, -2.5), 180, .56, .15, -.03, 42, dx=.03, shake=.15), [SAM((FX, 0, -2.5), 180, moods=[[0, "fear"], [.45, "proud"]])]),
  "Pretend", I(FRONT(), fill=1.7, cast=[YOU(mood="bark", dog=dict(wag=1, walk=.5, up=.2), to=[FX, 0, -2.45])])),
 (dict(hold=.72), "*Woof*.",
  I(FACE(shake=.6), [YOU(mood="bark", barks=[.04, .42, .80], blink=False, dog=dict(bark=[.04, .42, .80]))], look=dict(shutter=.003))),
 (dict(voice=MAN, rate="+6%", hold=.10), "\"*Easy*, buddy!\"",
  X(C([AX + .30, 1.16, .07], [AX, 1.36, .78], to=[AX + .26, 1.18, .12], fov=58, shake=.3), [NB((AX, 0, 1.05), 180, "crouch", talk=True, moods=[[0, "shock"], [.22, "coax"]])])),
 (dict(hold=.40), "You *growl*. He slides in a *cookie*.",
  I(FACE(.58, .12, -.16, 46, shake=.4), [YOU(mood="growl", blink=False, dog=dict(low=.1, up=.34))], look=dict(shutter=.006)),
  "slides", I(C([.80, .62, -3.55], [FX, .48, -3.02], to=[.74, .58, -3.55], fov=66), [YOU(z=-2.15, mood="confused", dog=dict(up=-.9, low=.3))], [P_("biscuit", (FX, .01, -3.90), (0, 20, 0), scale=1.5, run=dict(to=[.04, 0, .46], t=.10, d=.60, spin=3.5))], flap=[[0, 26], [.5, 30], [.8, 0]])),
 (dict(hold=.40), "You *eat* it. He slides in *another*.",
  I(FACE(.60, .14, -.16, 46), [YOU(chew=True, dog=dict(up=.34), moods=[[0, "confused"], [.55, "proud"]])], [P_("biscuit", (FX + .03, .80, -3.27), (80, 0, 14), scale=.55, bite=1, tug=[.002, .010, .002, 16.3])]),
  "another", I(C([FX + .05, 1.20, -2.45], [FX, .08, -3.55], to=[FX + .05, 1.10, -2.55], fov=54), [], [P_("biscuit", (FX, .01, -3.90), (0, 0, 0), scale=1.5, run=dict(to=[.0, 0, .56], t=.06, d=.50, spin=-3.0))], flap=[[0, 26], [.4, 30], [.7, 0]])),
 (dict(voice=MAN, rate="+6%", hold=.10), "\"*Sit*!\"",
  X(C([AX + .34, 1.16, .07], [AX - .04, 1.34, .78], to=[AX + .30, 1.18, .12], fov=62), [NB((AX, 0, 1.05), 180, "crouch", talk=True, mood="strict", reach=dict(l=[AX - .24, 1.40, .36], pose="flat"))])),
 (dict(hold=.40), "You *sit*. He pulls your *slipper* outside.",
  I(C([.30, 1.05, -3.74], [FX, 1.02, -2.45], to=[.26, 1.05, -3.64], fov=62), [SAM((FX, 0, -2.45), 180, "crouch", moods=[[0, "proud"]], reach=dict(r=[FX + .12, .10, -2.95], l=[FX - .12, .10, -2.95], pose="flat"))]),
  "pulls", I(C([.52, .52, -2.80], [FX, .26, -3.72], to=[.44, .48, -2.92], fov=50), [NH(reach=GRAB(FX + .02, .12, -3.77, "grip", to=dict(r=[FX + .02, .30, -4.08], at=.35, dur=.6)))], [P_("slipper", (FX + .02, 0, -3.58), (0, 0, 0), color=SL, run=dict(to=[0, .18, -.34], t=.35, d=.6))], flap=[[0, 50], [.9, 58]])),
 (dict(hold=.60), "You grab the *toe*. You start a game of *tug-of-war*.",
  I(C([.96, 1.08, -2.95], [FX, .60, -3.30], to=[.90, 1.04, -3.0], fov=72, shake=.6), [YOU(z=-2.20, mood="growl", dog=dict(low=.1, wag=.6), reach=dict(r=[FX + .08, .36, -3.46], l=[FX - .08, .36, -3.46], pose="grip", tug=[0, .01, .055, 9]))], [P_("slipper", (FX, .30, -3.66), (0, 180, 0), color=SL, tug=[0, .01, .055, 9])], flap=84),
  "tug-of-war", X(C([AX + 1.35, .95, 1.55], [AX, .78, .70], to=[AX + 1.25, .92, 1.50], fov=54, shake=.7), [NB((AX, 0, 1.10), 180, "crouch", mood="growl", reach=dict(r=[AX + .08, .44, .50], l=[AX - .08, .44, .50], pose="grip", tug=[0, .01, .055, 9]))], [P_("slipper", (AX, .38, .28), (0, 0, 0), color=SL, tug=[0, .01, .055, 9])], a=-60)),
 (dict(hold=.45), "You stick your *head* through.",
  X(C([AX + .40, .70, 1.45], [AX, .62, .20], to=[AX + .34, .70, 1.30], fov=46), [HO(moods=[[0, "growl"], [.62, "caught"]], at0=-1.02)], a=[[0, 20], [.35, 88]])),
 (dict(voice=MAN, rate="+10%", hold=.55), "\"*Wrong house*!\"",
  X(C([-.20, 1.20, 4.1], [-.25, 1.16, .2], to=[-.20, 1.18, 3.7], fov=54, shake=.3), [HO(mood="caught", dog=dict(up=0, turn=.35)), NB((AX + 1.02, 0, .95), -28, talk=True, mood="shock", reach=dict(r=[AX + .68, 1.72, 1.45], l=[AX + 1.40, 1.72, 1.45], pose="flat"))], [P_("groceries", (.0, 0, .62), (0, 20, 0), scale=1.25), P_("slipper", (-.35, .5, 1.25), (0, 60, 0), color=SL, drop=dict(t=.15))], a=86)),
 (dict(hold=.70), "*His* dog sticks its head through the *other* door.",
  X(C([BX - .42, .72, 1.60], [BX, .62, .25], to=[BX - .36, .72, 1.45], fov=44), [], [P_("pup", (BX, -.40, -.78), tilt=[[.75, 0], [1.0, .30]], run=dict(to=[0, 0, .52], t=.10, d=.40))], b=[[0, 0], [.12, 86]]),
  "other", X(C([0, .95, 4.1], [0, .76, 0], to=[0, .92, 3.8], fov=50), [HO(mood="caught", dog=dict(turn=.55), gaze=[.5, 0])], [P_("pup", DOGOUT, (0, -14, 0), tilt=[[0, .05], [.5, .05], [.75, -.32]])], a=86, b=86)),
 (dict(voice=MAN, rate="+6%", hold=.95), "\"*Stay*!\"",
  X(C([0, .95, 4.3], [0, 1.15, 0], to=[0, .95, 4.0], fov=54), [HO(mood="caught"), NB((0, 0, 1.15), 0, talk=True, mood="shock", reach=dict(r=[-.72, 1.45, 1.35], l=[.72, 1.45, 1.35], pose="flat"))], [P_("pup", DOGOUT, tilt=.0 or [[0, .0], [.9, .0], [1.15, .28]])], a=86, b=86)),
 (dict(), "What would *you* pick? *A*, *B*, or *C*?",
  X(C([.0, 1.00, 3.7], [.0, .86, .6], to=[.0, .98, 3.3], fov=52), [SAM((-.40, 0, .62), 6, "crouch", moods=[[0, "caught"], [1.3, "proud"]], reach=dict(r=[-.50, .10, 1.16], l=[-.24, .10, 1.16], pose="flat"))], [P_("pup", (.42, 0, .55), (0, -8, 0), tilt=[[0, 0], [1.2, 0], [1.5, .10], [2.6, .10], [2.9, -.06]]), P_("biscuit", (.0, .01, 1.45), (0, 30, 0), scale=1.6)], fill=2.2)),
]
n = 0; P = []
for b in B1: P.append(cp(dict(text=b[1], s3d=b[2], **b[0], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(3, len(b), 2)]} if len(b) > 3 else {}))))
for b in P:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=3, title="The Dog Door", series=dict(name="WHAT WOULD YOU DO?", label="THE DOG DOOR", file="WWYD_03_DogDoor"),
    voice="en-US-AndrewMultilingualNeural", rate="+9%",
    parts=[dict(tt_hook="HOME ALONE.", part_label=False, tt2=dict(hook="HOME ALONE.", tag="WHAT WOULD YOU DO?", beats=[]), beats=P, end_y=330, end_card="A, B...\\NOR C?")])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(P), "beats", n, "shots")
