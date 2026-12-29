"""WHAT WOULD YOU DO? #1 - YOU WAKE UP IN A TRUNK (fiction, script approved by Mo 28/12/2026 22:15; tightened for the faster pace, 29/12)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); cp = lambda x: json.loads(json.dumps(x))
LK = lambda **k: {**{"dof": .35, "particles": "none", "clouds": False}, **k}
def C(a, look, to=None, lookTo=None, fov=42, **k): return {**{q: v for q, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov)]).items() if v is not None}, **k}
def T(cam, cast=(), look=None, **t): return dict(set="trunk", time="moonlit", look=LK(**(look or {})), cast=list(cast), props=[], cam=cam, trunk=t)
def R(cam, cast=(), look=None, **t): return dict(set="nightroad", time="moonlit", look=LK(**{**dict(dof=.15), **(look or {})}), cast=list(cast), props=[], cam=cam, road=t)
def YOU(at=(.50, 0, .05), **k): return dict(kind="lord_z", person="you", id="you", at=list(at), face=90, act="lie", show="n", state=dict(tone="#f4e8e0", flush=.25, dirt=.02, wet=.12, tape=1, cut=-1, brow=.42), **{**dict(mood="fear", reach=dict(r=[.02, .36, .10], l=[.02, .36, -.02], pose="relax")), **k})
def MAN(**k): return dict(kind="lord_z", person="whistler", id="man", at=[.46, -.02, -.02], face=0, act="sit", upright=True, seat=False, show="n", state=dict(tone="#ecdccf", flush=.15), **{**dict(reach=dict(r=[.26, 1.26, .62], l=[.66, 1.26, .62], pose="grip")), **k})
F0 = [-.73, .21, -.05]                                   # her face when she lies in the boot; crown towards -x
def FC(a, b=None, fov=44, dl=(0, 0, 0), **k): f = [q + w for q, w in zip(F0, dl)]; return C([q + w for q, w in zip(F0, a)], f, to=[q + w for q, w in zip(F0, b or a)], fov=fov, **k)
UP = lambda hit=0, **k: dict(reach=dict(r=[-.20, .57, .10], l=[-.20, .57, .015], pose="fist", **({"hit": hit} if hit else {})), **k)
B1 = [
 ("You wake up in a *trunk*. And the *car* is *moving*.",
  T(FC((.20, .44, .24), (.16, .38, .20), 46, shake=.5), [YOU(moods=[[0, "sleep"], [.35, "sleep"], [.55, "surprise"], [1.0, "fear"]])], brake=[[0, 0], [.18, .75]], amb=.9, handle=False),
  "trunk", T(C([.36, .765, .64], [-.10, .13, -.12], to=[.28, .76, .62], fov=100, shake=.7), [YOU(**UP(.05))], brake=.6, amb=2.6, moon=5, handle=False),
  "car", R(C([.62, 1.16, -5.1], [0, .97, -3.1], to=[2.1, 1.0, -7.9], lookTo=[-.25, 1.08, -1.5], fov=44, shake=.6), brake=.7, speed=26)),
 ("Your *hands* are *taped*. Your *head* hurts. You're still wearing your red *coat*.",
  T(C([.34, .50, .62], [.10, .48, .05], to=[.27, .50, .50], fov=50, shake=.4), [YOU(reach=dict(r=[.08, .56, .10], l=[.08, .56, .0], pose="fist", hit=.05))], brake=.2, amb=1.6, handle=False, moon=4, face=.5, faceC="#cfdcff", faceAt=[.45, .72, .45]),
  "head", T(FC((.17, .50, .27), (.12, .43, .23), 46, (-.01, 0, .03), shake=.3), [YOU(mood="pain")], brake=.14, amb=.9, handle=False, moon=1.6),
  "coat", T(C([.12, .70, .22], [-.10, .24, -.02], to=[-.10, .68, .20], lookTo=[-.34, .22, -.02], fov=66, shake=.3), [YOU(reach=dict(r=[.10, .33, .14], l=[.10, .33, .02], pose="relax"))], brake=.35, amb=1.1, handle=False, moon=3)),
 ("Don't *scream*. *Listen*.",
  T(FC((.24, .40, .10), (.21, .36, .09), 46, (.03, 0, 0), shake=.3), [YOU(moods=[[0, "fear"], [.3, "determined"]])], brake=.5, amb=1.4, handle=False),
  "Listen", T(FC((.20, .26, .60), (.17, .22, .52), 46, (.05, .01, .02), shake=.2), [YOU(mood="focus")], brake=.12, amb=1.1, handle=False, moon=1.8)),
 ("The *driver* is *whistling*. Six *notes*. He always *stops* right before the *last* one.",
  R(C([-.22, 1.60, -.98], [.36, 1.28, .9], to=[-.16, 1.58, -.76], fov=60, shake=.3), [MAN()], inside=True, speed=24),
  "whistling", R(C([-.10, 1.50, -.02], [.0, 1.41, .62], to=[-.08, 1.49, .10], fov=44, shake=.3), [MAN()], inside=True, speed=24),
  "notes", R(C([.02, 1.50, .20], [.40, 1.22, .70], to=[.06, 1.48, .24], fov=54, shake=.2), [MAN()], inside=True, speed=24),
  "stops", T(FC((.14, .46, .16), (.11, .38, .13), 44, shake=.15), [YOU(moods=[[0, "focus"], [.5, "fear"]])], brake=.3, amb=1.4, handle=False),
  "last", R(C([.8, 1.5, -10], [-.2, 1.3, 0], to=[.6, 1.6, -13], fov=44), brake=.5, speed=26)),
 ("Remember every *sound*. Two hard *bumps*. Train *tracks*. Then a *bell*. Then *gravel*.",
  T(C([-.46, .30, .64], [.20, .04, .42], to=[-.40, .27, .63], lookTo=[.26, .05, .42], fov=58, shake=.5), [YOU(mood="focus")], brake=.35, amb=2.2, handle=False, moon=4),
  "bumps", T(C([.30, .76, .62], [-.12, .14, -.12], to=[.26, .74, .60], fov=98, shake=3, calm=4), [YOU(mood="pain")], brake=.8, amb=2.6, moon=4, handle=False, jolt=[.02, .32]),
  "tracks", R(C([-6.8, 1.4, 7.4], [.3, 2.1, -1], to=[-6.6, 1.4, 7.0], fov=62), rails=.75, speed=20, brake=.5, bump=[.65, .85]),
  "bell", R(C([1.8, 1.2, -9.5], [-6.2, 6.0, 12], to=[2.2, 1.3, -9.0], fov=58), chapel=[-13, 17, -.5], chapelV=2.0, speed=12, brake=.4),
  "gravel", R(C([2.5, .30, -3.9], [1.0, .42, -1.6], to=[2.4, .30, -3.6], fov=48, shake=.8), gravel=True, z0=14, speed=6, brake=.35, key=1.0, keyAt=[8, 5, -6])),
 ("And then you *see* it. A small *handle*. Glowing in the *dark*.",
  T(FC((.17, .34, .20), (.14, .28, .17), 44), [YOU(moods=[[0, "fear"], [.5, "surprise"]])], brake=0, amb=1.0, handle=False, face=.55, faceC="#b8ff6a", faceAt=[-.2, .55, .3]),
  "handle", T(C([-.16, .54, -.02], [.10, .45, .55], to=[-.04, .50, .20], fov=44), brake=.12, amb=.7),
  "dark", T(C([-.22, .60, .28], [.10, .46, .55], to=[-.16, .58, .30], fov=56), [YOU((.62, 0, .16), reach=dict(r=[-.10, .42, .34], l=[-.10, .42, .24], pose="claw", to=dict(r=[.03, .46, .50], l=[-.02, .40, .44], at=.1, dur=1.3)))], brake=.12, amb=.9)),
]
GV = dict(gravel=True, z0=14, speed=0, brake=0)          # the car stands still on the gravel
def P(p, at, face=0, act="idle", id=None, **k): return dict(kind="lord_z", person=p, id=id or p, at=list(at), face=face, act=act, show="n", state=dict(tone="#ecdccf", flush=.15, wet=.6), **{"mood": "angry", **k})
GRN = dict(face=.5, faceC="#b8ff6a", faceAt=[-.2, .55, .3])
HAND = dict(r=[.04, .46, .49], l=[-.03, .42, .47], pose="claw")
LOW = dict(face=.42, faceC="#b9ccff")                      # a cold, low light under the lid
DK = dict(still=True, handle=False, brake=0)               # inside, engine off
B1 += [
 ("Cars sold in *America* have had one for over *twenty* years. It *opens* the trunk from the *inside*.",
  T(C([-.30, .50, -.10], [.02, .68, .50], to=[-.22, .52, -.02], fov=58), brake=.12, amb=1.2, cable="whole", moon=2.5),
  "twenty", T(C([-.02, .50, .10], [.10, .46, .55], to=[.0, .49, .20], fov=40), brake=.12, amb=.8, cable="whole"),
  "opens", T(C([.24, .62, .12], [-.06, .60, .62], to=[.18, .61, .22], fov=52), brake=.12, amb=1.4, cable="whole", moon=3)),
 ("You get two *fingers* on it. You wait until the car *slows* down. And you *pull*.",
  T(C([.42, .60, .24], [.05, .45, .50], to=[.36, .59, .26], fov=50, shake=.4), [YOU((.62, 0, .16), reach=HAND)], brake=.12, amb=1.0),
  "slows", R(C([2.5, .62, -5.6], [.35, .85, -2.7], to=[2.2, .60, -5.0], fov=46, shake=.6), speed=9, brake=[[0, .15], [.35, 1.0]], key=1.2, keyAt=[8, 4, -3]),
  "pull", T(C([.40, .60, .12], [.04, .42, .54], to=[.36, .58, .16], fov=50, shake=1.2), [YOU((.62, 0, .16), mood="determined", reach=dict(**HAND, to=dict(r=[.03, .31, .46], l=[-.02, .28, .40], at=.12, dur=.18)))], brake=.9, amb=1.2, pull=.12)),
 ("*Nothing*.",
  T(FC((.17, .38, .20), (.14, .32, .17), 40, shake=.2), [YOU(moods=[[0, "determined"], [.25, "surprise"], [.6, "fear"]])], brake=.10, amb=1.0, handle=False, **GRN)),
 ("You feel along the *cable*. It's been *cut*. Somebody did that on *purpose*.",
  T(C([-.42, .60, .02], [-.10, .70, .42], to=[-.50, .60, .04], lookTo=[-.26, .69, .42], fov=56, shake=.3), [YOU((.72, 0, .16), mood="focus", reach=dict(r=[.10, .62, .38], l=[.05, .57, .34], pose="claw", to=dict(r=[-.17, .67, .38], l=[-.17, .57, .33], at=0, dur=1.1)))], brake=.2, amb=1.6, cable="cut", moon=.01, **LOW, faceAt=[-.45, .52, .10]),
  "cut", T(C([-.40, .60, .22], [-.335, .655, .405], to=[-.38, .62, .27], fov=30, shake=.15), brake=.35, amb=2.0, cable="cut", moon=.01, **LOW, faceAt=[-.52, .58, .16]),
  "purpose", T(FC((.13, .42, .14), (.10, .34, .11), 40, shake=.2), [YOU(moods=[[0, "surprise"], [.3, "fear"]])], brake=.5, amb=1.3, handle=False)),
 ("And under your *fingers*, *scratches*. You didn't *make* them.",
  T(C([-.62, .38, .30], [-.42, .76, .02], to=[-.58, .40, .24], fov=58, shake=.3), [YOU((.50, 0, .05), mood="focus", reach=dict(r=[-.30, .69, .06], l=[-.34, .66, -.03], pose="claw", to=dict(r=[-.36, .69, .02], l=[-.40, .66, -.07], at=.1, dur=.9)))], brake=.4, amb=2.4, handle=False, moon=1, scratch=[-.44, .66], **{**LOW, "face": .9}, faceAt=[-.84, .62, .30]),
  "scratches", T(C([-.50, .42, .16], [-.46, .765, -.03], to=[-.48, .47, .10], fov=54, shake=.2), brake=.25, amb=2.4, handle=False, moon=1, scratch=[-.44, .66], **{**LOW, "face": 1.0}, faceAt=[-.84, .64, .26]),
  "make", T(FC((.12, .36, .18), (.10, .30, .15), 38, shake=.15), [YOU(moods=[[0, "fear"]])], brake=.3, amb=1.2, handle=False)),
 ("The car *stops*. The *engine* dies. The *whistling* stops too.",
  R(C([2.7, .55, -6.4], [.1, .85, -2.4], to=[2.6, .55, -6.2], fov=44), **{**GV, "brake": 1.0, "key": 1.0, "keyAt": [8, 5, -6]}),
  "engine", R(C([3.6, .75, 6.6], [.1, .95, 1.2], to=[3.4, .75, 6.3], fov=44), **{**GV, "headCut": .45, "key": .9, "keyAt": [7, 5, 8]}),
  "whistling", T(FC((.21, .30, .44), (.18, .26, .37), 44, (.03, .01, .01), shake=.1), [YOU(moods=[[0, "focus"], [.5, "fear"]])], amb=1.1, moon=2.2, **DK)),
 ("*Two* doors open. *Not* one. *Two*.",
  R(C([3.9, 1.45, -3.0], [1.35, .95, .55], to=[3.6, 1.42, -2.8], fov=52), **{**GV, "head": False, "doors": [[1, .12]], "key": 1.0, "keyAt": [8, 5, -6]}),
  "Not", R(C([-3.5, .55, -3.6], [-1.35, 1.0, .5], to=[-3.3, .55, -3.3], fov=52), **{**GV, "head": False, "doors": [[1, -2], [-1, .12]], "key": 1.0, "keyAt": [-8, 5, -6]}),
  "Two", R(C([0, .80, -9.4], [0, 1.25, 0], to=[0, .80, -8.9], fov=54), [P("whistler", [1.95, 0, .5], 180), P("brute", [-1.95, 0, .4], 180)], **{**GV, "head": True, "headI": 14, "doors": [[1, -2], [-1, -2]]})),
 ("*Footsteps*. Coming around the *back*. *Slowly*.",
  R(C([2.7, .20, -4.4], [1.75, .32, -1.8], to=[2.6, .20, -4.2], fov=46), [P("whistler", [1.75, 0, -.9], 180, "walk", to=[1.75, 0, -2.5])], **{**GV, "head": False, "doors": [[1, -2]], "key": 1.4, "keyAt": [7, 4, -7]}),
  "back", T(FC((.20, .28, .58), (.18, .25, .52), 44, (.05, .01, .02), shake=.1), [YOU(mood="fear")], amb=1.1, moon=3.2, **DK),
  "Slowly", R(C([.1, .45, -9.6], [0, 1.35, -3.2], to=[.1, .45, -9.0], fov=48), [P("brute", [-1.55, 0, -3.3], 150, "walk", to=[-.55, 0, -4.4]), P("whistler", [1.25, 0, -3.8], 200)], **{**GV, "head": True, "headI": 14, "doors": [[1, -2], [-1, -2]]})),
 ("A *key* slides into the *lock*. Right above your *face*. You have *three* seconds.",
  R(C([-.42, 1.10, -3.40], [.26, .99, -3.26], to=[-.40, 1.10, -3.37], fov=40, shake=.15), [P("whistler", [.50, -.32, -3.60], 0, reach=dict(r=[.20, 1.0, -3.325], pose="fist", to=dict(r=[.20, 1.0, -3.24], at=.05, dur=.35)))], **{**GV, "head": False, "lockKey": .05, "key": .8, "keyAt": [-6, 5, -6]}),
  "lock", T(C([-.16, .66, .24], [0, .50, .64], to=[-.10, .62, .32], fov=40, shake=.3), lockTurn=.15, amb=2.4, moon=2, face=1.3, faceC="#cfdcff", faceAt=[-.35, .70, .25], **DK),
  "face", T(FC((.17, .42, .17), (.13, .35, .14), 42, shake=.15), [YOU(mood="fear")], amb=1.2, moon=2.6, **DK),
  "three", T(FC((.12, .36, .13), (.09, .28, .10), 40, (-.02, .01, .02), shake=.1), [YOU(moods=[[0, "fear"], [.5, "determined"]])], amb=1.3, moon=2.6, **DK)),
 ("Option A. You *kick* the lid, and you *run*. Option B. You *close* your eyes, and you play *asleep*.",
  T(FC((.24, .40, .16), (.20, .34, .14), 46, (.02, 0, 0), shake=.4), [YOU(mood="angry")], amb=1.3, moon=3, **DK),
  "kick", T(C([-.78, .36, -.22], [.26, .74, .52], to=[-.72, .38, -.18], fov=84, shake=3, calm=4), [YOU((.36, 0, .05), mood="angry", kick=.06, reach=dict(r=[-.10, .36, .12], l=[-.10, .36, .02], pose="fist"))], open=[.16, .22, .95], torch=.16, torchI=9, torchAt=[.55, 1.45, 1.7], amb=2.2, moon=4, **DK),
  "run", R(C([-3.2, 1.55, 3], [-3.4, 1.35, 14], to=[-3.6, 1.5, 7.5], lookTo=[-4.4, 1.3, 20], fov=62, shake=4), noCar=True, speed=0, gravel=True, amb=1.2, moon=.8),
  "close", T(FC((.15, .40, .18), (.12, .34, .15), 42, shake=.15), [YOU(moods=[[0, "fear"], [.25, "sleep"]])], amb=1.2, moon=2.6, **DK),
  "asleep", T(C([.30, .765, .60], [-.20, .14, -.10], to=[.22, .765, .56], fov=92, shake=.15), [YOU(mood="sleep")], amb=2.6, moon=4, **DK)),
 ("What do *you* do *now*?",
  T(FC((.24, .46, .36), (.17, .34, .24), 46, (.02, 0, .01), shake=.2), [YOU(moods=[[0, "fear"], [1.4, "surprise"]])], open=[.35, 2.2, .30], torch=.4, torchI=2.4, amb=1.5, moon=4, **DK)),
]
HOLD = {"whistling*. Six": .45, "*Nothing*": .45, "Not* one": .25, "three* seconds": .3}
n, bs = 0, []
for b in B1:
    bs.append(cp(dict(text=b[0], s3d=b[1], **({"hold": h} if (h := next((v for q, v in HOLD.items() if q in b[0]), None)) else {}), **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
for b in bs:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=1, title="You Wake Up in a Trunk", series=dict(name="WHAT WOULD YOU DO?", label="THE TRUNK", file="WWYD_01_Trunk"),
    parts=[dict(tt_hook="YOU'RE NOT ALONE", tt2=dict(hook="YOU'RE NOT ALONE", tag="WHAT WOULD YOU DO?", beats=[]), beats=bs, end_y=330, end_card="A: RUN\\NB: PLAY ASLEEP")] + [dict(tt_hook="", beats=[], todo=True)] * 3)
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(bs), "beats", n, "shots")
