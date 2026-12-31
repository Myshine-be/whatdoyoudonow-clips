"""OPTION C, version 2 (comedy, fiction; Mo 31/12/2026 10:30: more slapstick, he jumps on him, less foam: only round the hips; he hits his head and is out cold).
The narrator stays dead serious; the burglar and the police have their own voices. The hips are always covered with foam (person "youbare": a shell with foam, like swimming trunks)."""
import os, json
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "..", "wwyd02-shower", "make.py")).read().split("# ---------------------------------------------------------------- part 1")[0]
exec(compile(src.replace("os.path.abspath(__file__)", "__file__"), "helpers", "exec"), globals())
H = os.path.dirname(os.path.abspath(__file__))
BODY = dict(tone="#f4e8e0", flush=.35, wet=1, cut=0, brow=.42, foam=3, look=dict(art=None, trousers="#f2f6f8"))
def FS(at, face=0, act="idle", **k): c = SAM(at, face, act, st=k.pop("st", BODY), **k); c["person"] = "youbare"; return c
NC = dict(chain=False); HL = dict(hall=3.0, fill=.9, **NC); BLUE = dict(police=.0, policeI=2.0, hall=3.0, fill=.9, chain=False)
P_ = lambda t, at, rot=(0, 0, 0), **k: dict(type=t, at=list(at), rot=list(rot), solid=False, **k)
D90 = (.30, 0, 1.95); SZ = (.0, 0, .55); HZ = (.0, 0, -1.10)
UP = lambda x, z, y=2.62, w=.52, **k: dict(r=[x + w * k.get("m", 1), y, z], l=[x - w * k.get("m", 1), y, z], pose=k.get("pose", "flat"))
HUG = dict(kick=-1, kickTo=[-1.35, 1.35, -1.35, 1.35, .62])      # legs round his waist
def KOALA(x=0, z=-1.10, **k): return FS((x, .26, z + .55), 180, reach=dict(r=[x + .16, 1.86, z - .18], l=[x - .16, 1.80, z - .18], pose="claw"), **{**HUG, **k})
AVA, BUR = "en-US-AriaNeural", "en-US-ChristopherNeural"
_e = json.load(open(os.path.join(H, "..", "wwyd02-shower", "episode.json")))["parts"][0]["beats"]; B1S = [q for b in _e for q in [b["s3d"]] + [c["s3d"] for c in b.get("cuts", [])]]
B1 = [
 (dict(hold=.10), "You *jump* on a burglar. *Naked*.",   # cold open (GROWTH.md, 31/12/2026): the best moment first
  O(C([3.7, 1.75, -1.55], [0, 1.62, -1.62], to=[3.3, 1.75, -1.60], fov=54), [FS((0, .10, -.10), 180, mood="scream", kick=.0, kickTo=[.35, .4, -1.2, 1.3, .55], reach=dict(r=[.30, 2.45, -1.9], l=[-.30, 2.45, -1.9], pose="claw"), to=[0, .50, -1.62]), HIM((0, 0, -2.2), 0, mood="fear", reach=dict(r=[-.42, 2.1, -1.80], l=[.42, 2.1, -1.80], pose="flat"))], tv=0, lamp=2, **HL),
  "Naked", O(C([-.85, 1.60, 2.70], [.25, 1.80, 1.95], to=[-.70, 1.66, 2.55], fov=56), [FS(D90, -80, mood="determined", reach=dict(r=[.28, 1.38, 1.62], l=[.28, 1.38, 2.28], pose="fist"))], bdoor=[-1, .1, 1.5], bathlight=5, **HL)),
 (dict(hold=.10), "Ten seconds *earlier*.",   # pictures: the bed and the phone (11:47) of the shower story, part 1, shots 19 and 20
  B1S[19], "earlier", B1S[20]),
 (dict(), "You're in the *shower*. *Somebody* is in your *house*.",
  SH([[0, "sleep"]], d=.66, side=.30, up=.05),
  "Somebody", B(C([.95, 1.75, 1.15], [-1.0, 1.65, -.7], to=[.80, 1.75, .95], fov=54), water=1, steam=.9, curtain=[-1.9, .60], ghost=.75, lamp=2.0),
  "house", O(C([.35, .85, 1.4], [0, 1.35, -3], to=[.30, .85, 1.1], fov=46), [HIM((.05, 0, -2.6), 0, "walk", to=[.05, 0, -1.7])], hall=.9, amb=.25, fill=.2, **NC)),
 (dict(), "Option A. The *window*. Option B. *Answer* him.",
  B(C([.75, 2.05, .35], [1.24, 2.15, -1.6], to=[.95, 2.10, -.35], fov=52), moon=3.5, lamp=1.6),
  "B", B(C([.45, .26, .92], [1.95, .12, .60], to=[.72, .20, .86], fov=38), shoes={}, lamp=1.5, hall=1.8)),
 (dict(hold=.35), "You pick option *C*.",
  B(FA(TUB, 60, .56, .18, -.02, 42, dy=.04, shake=.12), [FS(TUB, 60, moods=[[0, "fear"], [.5, "determined"]])], water=0, steam=.8, curtain=[-1.9, -1.62], amb=.55, lamp=1.5, fill=.25)),
 (dict(hold=.5), "You open the *door*. *Naked*.",
  O(C([-.95, 1.05, 2.35], [.80, 1.35, 1.95], to=[-.92, 1.05, 2.25], fov=66), [FS((.62, 0, 1.95), -90, mood="determined", reach=dict(r=[.60, 1.38, 1.62], l=[.60, 1.38, 2.28], pose="fist"))], bdoor=[.0, .35, 1.5], bathlight=5, **HL),
  "Naked", O(C([-.85, 1.60, 2.70], [.25, 1.80, 1.95], to=[-.70, 1.66, 2.55], fov=56), [FS(D90, -80, mood="determined", reach=dict(r=[.28, 1.38, 1.62], l=[.28, 1.38, 2.28], pose="fist"))], bdoor=[-1, .1, 1.5], bathlight=5, **HL)),
 (dict(voice=BUR, hold=.12), "\"*Whoa*! Whoa, whoa, *whoa*!\"",
  O(FA(HZ, 0, .62, .12, -.02, 44, dx=.05, shake=.4), [HIM(HZ, 0, talk=True, moods=[[0, "surprise"], [.5, "fear"]], reach=dict(r=[-.24, 1.72, -.52], l=[.24, 1.72, -.52], pose="flat"))], **HL)),
 (dict(hold=.10), "And you *jump* on him.",
  O(C([3.7, 1.75, -1.55], [0, 1.62, -1.62], to=[3.3, 1.75, -1.60], fov=54), [FS((0, .10, -.10), 180, mood="scream", kick=.0, kickTo=[.35, .4, -1.2, 1.3, .55], reach=dict(r=[.30, 2.45, -1.9], l=[-.30, 2.45, -1.9], pose="claw"), to=[0, .50, -1.62]), HIM((0, 0, -2.2), 0, mood="fear", reach=dict(r=[-.42, 2.1, -1.80], l=[.42, 2.1, -1.80], pose="flat"))], tv=0, lamp=2, **HL)),
 (dict(hold=.40), "He did *not* expect that.",
  O(C([2.7, 2.0, -1.45], [0, 1.95, -1.98], to=[2.3, 2.0, -1.5], fov=48, shake=.8), [KOALA(z=-2.2, mood="scream"), HIM((0, 0, -2.2), 0, mood="surprise", reach=dict(r=[-.50, 2.75, -2.25], l=[.50, 2.75, -2.25], pose="flat"))], tv=0, lamp=2, **HL)),
 (dict(hold=.35), "You *fight*.",
  O(C([-1.02, 2.18, -1.0], [.05, 2.12, -.88], to=[-.95, 2.18, -.72], fov=62, shake=1.6), [KOALA(mood="scream", blink=False), HIM(HZ, 0, mood="scream", blink=False, reach=dict(r=[-.55, 2.70, -1.15], l=[.55, 2.70, -1.15], pose="claw"))], **HL)),
 (dict(hold=.42), "You *slip*.",
  O(C([-.90, 1.25, .10], [.10, .85, 1.35], to=[-.88, 1.05, .15], fov=74, shake=.6), [FS((.05, 0, .85), 180, "fall", mood="surprise")], bathlight=4, **HL)),
 (dict(hold=.42), "He *slips*.",
  O(C([-.62, .95, .35], [.05, .95, -1.5], to=[-.58, .78, .25], fov=60, shake=.6), [HIM((.05, 0, -1.5), 0, "fall", mood="surprise")], **HL)),
 (dict(hold=.50), "You slip *again*.",
  O(C([.35, 2.75, 1.15], [.0, .45, 1.45], to=[.30, 2.55, 1.20], fov=66, shake=.6), [FS((.0, 0, .75), 180, "fall", mood="scream")], bathlight=4, **HL)),
 (dict(hold=.20), "He gets *up*. He steps on the *soap*.",
  O(C([.42, .55, .35], [.0, 1.55, -1.25], to=[.40, .62, .15], fov=58), [HIM((.0, 0, -1.25), 0, mood="angry", reach=dict(r=[-.42, 1.45, -.95], l=[.42, 1.45, -.95], pose="fist"))], **HL),
  "steps", O(C([.55, .16, .10], [.16, .13, -.50], to=[.50, .14, .04], fov=56), [HIM((.13, 0, -1.25), 0, "walk", to=[.13, 0, -.50])], [P_("soapbar", (.10, 0, -.36), (0, 35, 0), scale=1.5)], **HL)),
 (dict(hold=.75), "He hits his *head*. And he's out *cold*.",
  O(C([-.55, .55, -3.35], [.05, 1.15, -1.2], to=[-.50, .40, -3.25], fov=66, shake=1.4, calm=3), [HIM((.05, 0, -.85), 0, "fall", mood="scream")], [P_("soapbar", (.05, .10, -.60), scale=1.5, slide=dict(v=[-.5, 2.6], spin=9))], **HL),
  "out", O(C([-.42, 1.55, -.55], [.02, .20, -2.05], to=[-.36, 1.30, -.80], fov=52), [HIM((.0, 0, -1.55), 0, "lie", mood="dazed")], [P_("duck", (.0, .62, -2.42), scale=.9, orbit=dict(r=.30, v=3.4, ph=q * 2.094)) for q in range(3)], **HL)),
 (dict(hold=.55), "You *won*. *Naked*.",
  O(C([-.25, .55, -1.25], [.0, 1.75, .35], to=[-.22, .60, -1.05], fov=66), [FS((.0, 0, .35), 180, mood="smile", reach=UP(0, .20, 2.85, .46, pose="fist"))], bathlight=5, **{**HL, "fill": 2.4}),
  "Naked", O(FA((.0, 0, .35), 180, .60, .10, -.03, 44, dx=.03), [FS((.0, 0, .35), 180, moods=[[0, "smile"], [.45, "surprise"]])], bathlight=4, **HL)),
 (dict(), "Then the *police* walk in.",
  O(C([.10, 1.45, -.6], [0, 1.4, -4], to=[.10, 1.45, -.9], fov=52), [GUARD((.02, 0, -3.6), 0, "walk", mood="focus", to=[.02, 0, -3.0])], front=[-1, .1, 1.4], **BLUE)),
 (dict(voice=AVA, rate="+8%", hold=.05), "\"*Sir*! Hands *up*!\"",
  O(FA((.02, 0, -2.6), 0, .78, .10, .0, 42, dx=.05), [COP((.02, 0, -2.6), 0, talk=True, moods=[[0, "angry"]])], front=[-1, .1, 1.4], **BLUE)),
 (dict(hold=.45), "You put your hands *up*. The foam starts to *slide*.",
  O(C([-.10, 1.45, -2.35], [.0, 1.52, .35], to=[-.08, 1.45, -2.10], fov=56), [FS((.0, 0, .35), 180, mood="fear", reach=dict(r=[.40, 1.5, .1], l=[-.40, 1.5, .1], pose="flat", to=dict(r=[.44, 2.66, .22], l=[-.44, 2.66, .22], at=.15, dur=.35)))], bathlight=4, **{**BLUE, "fill": 2.4}),
  "foam", O(C([-.42, .30, -.70], [.0, .14, .30], to=[-.36, .24, -.55], fov=44), [FS((.0, 0, .35), 180, mood="fear", reach=UP(0, .22, 2.66, .44))], [P_("foamblob", (.02, 1.0, .08), scale=1.25, drop=dict(t=.10)), P_("foamblob", (-.14, 1.0, .02), scale=.8, drop=dict(t=.62)), P_("foamblob", (.13, 1.0, .0), scale=.95, drop=dict(t=1.05))], bathlight=4, **BLUE)),
 (dict(voice=AVA, rate="+12%", pitch="+12Hz", hold=.45), "\"Sir! Hands *down*! Hands *DOWN*!\"",
  O(FA((.02, 0, -2.6), 0, .70, .10, .0, 42, dx=.05, shake=.4), [COP((.02, 0, -2.6), 0, talk=True, moods=[[0, "surprise"], [.6, "fear"]])], front=[-1, .1, 1.4], **BLUE),
  "DOWN", O(C([.12, 2.0, -1.30], [.02, 2.02, -2.6], to=[.12, 2.02, -1.45], fov=50, shake=.4), [COP((.02, 0, -2.6), 0, talk=True, mood="surprise", reach=dict(r=[-.10, 2.12, -2.28], pose="flat"))], front=[-1, .1, 1.4], **BLUE)),
 (dict(), "What would *you* do? *A*, *B*, or *C*?",
  O(C([.10, 1.66, -1.62], [.0, 1.70, .35], to=[.06, 1.68, -1.36], fov=52), [FS((.0, 0, .35), 180, moods=[[0, "fear"], [1.0, "smile"]], reach=dict(r=[.10, 1.18, -.02], l=[-.10, 1.18, -.02], pose="grip"))], [P_("duck", (.0, 1.13, -.08), (0, 180, 0), scale=1.7)], bathlight=4, **{**HL, "fill": 2.4})),
]
n = 0; P = []
for b in B1: P.append(cp(dict(text=b[1], s3d=b[2], **b[0], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(3, len(b), 2)]} if len(b) > 3 else {}))))
for b in P:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=2, title="Option C: You Fight Him", series=dict(name="WHAT WOULD YOU DO?", label="OPTION C", file="WWYD_02_OptionC"),
    voice="en-US-AndrewMultilingualNeural", rate="+9%",
    parts=[dict(tt_hook="OPTION C.", part_label=False, tt2=dict(hook="OPTION C.", tag="WHAT WOULD YOU DO?", beats=[]), beats=P, end_y=330, end_card="A, B...\\NOR C?")])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(P), "beats", n, "shots")
