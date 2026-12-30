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
# ---------------- part 2: the house and the cellar ----------------
def Q(cam, cast=(), props=(), look=None, **t): return dict(set="cellar", time="moonlit", look=LK(**{**dict(dof=.3), **(look or {})}), cast=list(cast), props=list(props), cam=cam, cellar=t)
def BR(at, face=0, act="idle", **k): return dict(kind="lord_z", person="brute", id="brute", at=list(at), face=face, act=act, show="n", state=dict(tone="#e6cbb8", flush=.2, **k.pop("st", {})), **{"mood": "angry", **k})
def ME(at, face=0, act="sit", tape=0, **k): return dict(kind="lord_z", person="you", id="you", at=list(at), face=face, act=act, show="n", state=dict(tone="#f4e8e0", flush=.25, dirt=.06, wet=.08, cut=-1, brow=.42, **(dict(tape=1) if tape else {})), **{"mood": "fear", **({"seat": False} if act == "sit" else {}), **k})
HOUSE = dict(noCar=True, speed=0, gravel=True, clear=[-13, 12, -14, 26], side=False, amb=1.5, moon=1.0, far=80)
OLD = dict(type="oldhouse", at=[-2, 0, 13], rot=[0, 180, 0], solid=False)
def HS(cam, cast=(), **k): return {**R(cam, cast, **{**HOUSE, **k}), "props": [OLD]}
LID = dict(still=True, handle=False, brake=0, open=[-.5, .1, 1.15], sky="#0b111b", trees=True, torchI=2.4, torch=.01, torchAt=[.42, .98, .92], face=.55, faceC="#ffe2b8", faceAt=[.15, .78, .75])
B2 = [
 ("You play *asleep*. And he calls you by the wrong *name*.",
  T(FC((.20, .44, .30), (.16, .36, .24), 46, shake=.6), [YOU(mood="sleep", blink=False)], **{**DK, "open": [.10, .18, 1.0], "torch": .16, "torchI": 5, "amb": 1.0, "moon": 3}),
  "calls", T(C([-.55, .36, -.30], [.12, .92, .85], to=[-.50, .38, -.22], fov=70, shake=.4), [BR((.12, -.62, 1.02), 180, "look_down", reach=dict(r=[.10, .70, .55], l=[.62, .62, .72], pose="claw"))], amb=1.6, moon=2, **LID),
  "name", T(C([.10, .62, .30], [-.36, .24, -.02], to=[-.06, .54, .24], fov=52, shake=.3), [YOU(mood="sleep", blink=False)], amb=1.5, moon=2, **LID)),
 ("This is *Alex*, he says. You are *not* Alex. You don't *know* anybody called Alex.",
  T(C([-.45, .46, -.10], [.08, 1.10, .92], to=[-.38, .50, -.02], fov=50, shake=.3), [BR((.06, -.62, 1.02), 180, "look_down", talk=True)], amb=1.7, moon=2, **LID),
  "not", T(FC((.16, .36, .19), (.12, .30, .15), 42, shake=.15), [YOU(moods=[[0, "sleep"]], blink=False)], amb=1.3, moon=2.4, **LID),
  "know", T(FC((.10, .30, .13), (.08, .25, .11), 34, (-.01, .01, .02), shake=.1), [YOU(mood="sleep", blink=False)], amb=1.3, moon=2.4, **LID)),
 ("Keep your eyes *closed*. Breathe *slowly*. He's watching your *chest*. *In*. And *out*.",
  T(FC((.24, .42, .10), (.20, .36, .10), 46, shake=.15), [YOU(mood="sleep", blink=False)], amb=1.4, moon=2.6, **LID),
  "slowly", T(C([.34, .56, .62], [-.10, .24, -.02], to=[.22, .52, .52], fov=54, shake=.15), [YOU(mood="sleep", blink=False, reach=dict(r=[-.05, .37, .10], l=[-.05, .37, -.02], pose="relax"))], amb=1.6, moon=2.6, **LID),
  "chest", T(C([-.50, .52, -.10], [.06, 1.13, .90], to=[-.46, .54, -.06], fov=38, shake=.2), [BR((.06, -.62, 1.02), 180, "look_down", mood="focus")], amb=1.7, moon=2, **LID),
  "In", T(C([-.05, .74, .20], [-.20, .22, -.02], to=[-.05, .68, .18], fov=56, shake=.1), [YOU(mood="sleep", blink=False)], amb=1.6, moon=2.6, **LID),
  "out", T(FC((.17, .30, .40), (.15, .26, .34), 42, (.04, .01, .02), shake=.1), [YOU(mood="sleep", blink=False)], amb=1.4, moon=2.6, **LID)),
 ("It *works*. He throws you over his *shoulder*. You *open* one eye.",
  T(C([-.50, .34, -.10], [.10, .95, .95], to=[-.46, .34, -.04], fov=66, shake=1.0), [BR((.10, -.62, 1.02), 180, "look_down", reach=dict(r=[-.10, .75, .75], l=[.45, .75, .75], pose="claw", to=dict(r=[-.32, .30, .25], l=[.20, .30, .25], at=.05, dur=.4)))], amb=1.6, moon=2, **LID),
  "shoulder", {**R(C([.05, 1.55, -5.4], [.02, .15, -4.6], to=[.05, 1.55, -3.0], lookTo=[.02, .15, -2.2], fov=62, roll=3.04, shake=1.2), [BR((0, 0, -4.5), 0, "walk", to=[0, 0, -2.1])], **{**HOUSE, "key": 2.6, "keyAt": [6, 6, -6], "amb": 2.4}), "props": []},
  "open", T(FC((.13, .33, .15), (.10, .27, .11), 38, shake=.3), [YOU(moods=[[0, "sleep"], [.15, "focus"]], blink=False)], amb=1.5, moon=3, **LID)),
 ("An old *house*. *Boards* on the windows. *Nobody* for miles.",
  HS(C([1.6, 1.5, -6.5], [-2.0, 3.6, 9], to=[1.0, 1.5, -4.6], fov=62, shake=.6), key=3.2, keyAt=[9, 8, -8]),
  "Boards", HS(C([-.2, 1.6, 5.2], [.6, 2.6, 9.8], to=[-.0, 1.6, 6.0], fov=48, shake=.5), key=3.0, keyAt=[7, 7, -4]),
  "Nobody", HS(C([3.6, 3.4, -9.5], [-1.6, 2.4, 8], to=[3.4, 3.8, -10.5], fov=52), [BR((-.6, 0, .5), 0, "walk", to=[-.9, 0, 2.6])], key=3.0, keyAt=[9, 8, -8])),
 ("Behind you, the *car* drives off. Six *notes*. The *whistling* man is *leaving*.",
  R(C([.4, 1.2, -4.8], [0, .95, -2.4], to=[.5, 1.3, -11.5], fov=46), gravel=True, z0=14, speed=5, brake=.25, key=.6, keyAt=[7, 5, -6]),
  "notes", R(C([-.12, 1.52, -.30], [.30, 1.38, .55], to=[-.10, 1.50, -.18], fov=48, shake=.3), [MAN()], inside=True, speed=12),
  "leaving", R(C([-.6, 1.1, -12], [-1.0, 1.0, 0], to=[-.7, 1.2, -19], fov=42), gravel=True, z0=20, speed=8, brake=.15, key=.5, keyAt=[7, 5, -6])),
 ("Inside, he carries you *down*. You *count* the steps. *Eleven*. *Twelve*. *Thirteen*.",
  Q(C([2.30, .75, 2.75], [2.55, 3.75, -2.9], to=[2.32, .85, 2.55], fov=62, shake=.3), [BR((2.55, 3.05, -2.75), 0, "walk", to=[2.55, 3.05, -2.0])], door=[-1, .1, 1.75], bulb=2.5, amb=.8),
  "count", Q(C([2.45, 4.0, -1.5], [2.56, 1.2, 1.2], to=[2.45, 3.0, -.2], lookTo=[2.56, .1, 2.3], fov=64, roll=.35, shake=1.0), door=[-1, .1, 1.75], bulb=6, amb=1.6),
  "Eleven", Q(C([2.30, .30, 2.92], [2.56, .95, 1.1], to=[2.30, .30, 2.88], fov=62, shake=.4), [BR((2.56, .80, 1.0), 0, "walk", to=[2.56, .25, 1.75])], door=[-1, .1, 1.75], bulb=6, amb=1.2, key=.9, keyAt=[-3, 3, 5]),
  "Thirteen", Q(C([.75, .20, 1.75], [2.1, .42, 2.35], to=[.70, .20, 1.70], fov=46, shake=.6), [BR((2.45, 0, 2.55), -100, "walk", to=[1.75, 0, 2.45])], bulb=6, amb=1.2, key=.7, keyAt=[-3, 3, 2])),
 ("He drops you on the *floor*. He cuts the *tape*. And then he *waits*.",
  Q(C([.50, .46, 1.30], [-.28, .30, .08], to=[.44, .40, 1.18], fov=46, shake=2.2, calm=5), [ME((.95, 0, .10), 90, "lie", 1, mood="pain", reach=dict(r=[.42, .46, .16], l=[.42, .46, .06], pose="fist"))], bulb=6, amb=1.2, fill=.5, swing=.22),
  "tape", Q(C([.34, 1.05, .85], [-.03, .64, .30], to=[.28, 1.0, .78], fov=38, shake=.3), [ME((-.62, 0, .30), 90, "crouch", 1, reach=dict(r=[-.02, .66, .24], l=[-.02, .66, .36], pose="fist"))], [dict(type="knife", at=[.02, .72, .52], to=[-.06, .70, .36], rot=[0, 180, 0], solid=False)], bulb=7, amb=1.4, key=.8, keyAt=[3, 4, 3]),
  "waits", Q(C([-.35, .78, .62], [.55, 1.12, -.25], to=[-.30, .78, .58], fov=46, shake=.2), [BR((.65, 0, -.35), -45, "crouch", mood="focus")], bulb=6, fill=.6, amb=.8)),
 ("You can *stop* pretending, Alex. He *knew*. The whole *time*.",
  Q(C([0.04, 1.02, 0.26], [0.58, 1.27, -0.28], to=[0.10, 1.04, 0.21], fov=46, shake=.2), [BR((.65, 0, -.35), -45, "crouch", talk=True, blink=False)], bulb=6, fill=.55, amb=.7),
  "knew", Q(C([0.17, 1.10, 0.60], [-0.59, 1.33, 0.25], to=[0.07, 1.10, 0.56], fov=42, shake=.2), [ME((-.70, 0, .30), 75, "crouch", moods=[[0, "surprise"], [.4, "fear"]])], bulb=6, fill=.55, amb=.8, key=.4, keyAt=[4, 3, 3]),
  "time", Q(C([-1.6, 2.6, 2.4], [0, .7, 0], to=[-1.4, 2.7, 2.1], fov=52), [ME((-.70, 0, .30), 75, "crouch"), BR((.65, 0, -.35), -65, "crouch")], bulb=6, amb=.7)),
 ("He holds up a *photo*. The face is too *dark*. But you can see the *coat*. *Red*. Just like *yours*.",
  Q(C([-.40, 1.36, .74], [.27, 1.31, .06], to=[-.32, 1.34, .66], fov=40, shake=.3), [BR((.65, 0, -.35), -45, "crouch", reach=dict(r=[.40, .70, .10], pose="grip", to=dict(r=[.24, 1.02, .06], at=0, dur=.5)))], [dict(type="photo", at=[.24, 1.20, .12], rot=[0, -44, 4], solid=False)], bulb=6, amb=.9, key=.5, keyAt=[-3, 3, 3]),
  "dark", Q(C([-.05, 1.20, .40], [.20, 1.20, .10], to=[.02, 1.20, .32], fov=36, shake=.2), props=[dict(type="photo", at=[.20, 1.18, .10], rot=[0, -40, 4], solid=False)], bulb=5, amb=.9, key=.7, keyAt=[-3, 3, 3]),
  "coat", Q(C([.04, 1.12, .30], [.20, 1.08, .10], to=[.09, 1.11, .24], fov=34, shake=.15), props=[dict(type="photo", at=[.20, 1.18, .10], rot=[0, -40, 4], solid=False)], bulb=5, amb=1.1, key=1.2, keyAt=[-3, 3, 3]),
  "yours", Q(C([.05, .92, .75], [-.60, .86, .28], to=[-.04, 1.10, .66], lookTo=[-.58, 1.24, .27], fov=44, shake=.2), [ME((-.70, 0, .30), 70, "crouch", mood="surprise")], bulb=6, fill=.5, amb=.9, key=.6, keyAt=[4, 3, 3])),
 ("So they took the *wrong* person. You could *tell* him. Right *now*.",
  Q(C([-0.08, 1.12, 0.58], [-0.61, 1.33, 0.26], to=[-0.14, 1.11, 0.54], fov=42, shake=.15), [ME((-.70, 0, .30), 70, "crouch", moods=[[0, "surprise"], [.5, "focus"]])], bulb=6, fill=.55, amb=.8, key=.4, keyAt=[4, 3, 3]),
  "tell", Q(C([-1.15, 1.52, .72], [.60, 1.12, -.30], to=[-1.08, 1.50, .68], fov=46, shake=.2), [ME((-.70, 0, .30), 115, "crouch"), BR((.65, 0, -.35), -60, "crouch")], bulb=6, amb=.7),
  "now", Q(C([-0.18, 1.10, 0.54], [-0.60, 1.4, 0.27], to=[-0.22, 1.10, 0.51], fov=38, shake=.1), [ME((-.70, 0, .30), 65, "crouch", moods=[[0, "fear"]])], bulb=6, fill=.55, amb=.8, key=.4, keyAt=[4, 3, 3])),
 ("Or you're worth *nothing* to him.",
  Q(C([.35, .55, 1.9], [.62, 1.30, -.6], to=[.35, .52, 1.75], fov=50, shake=.2), [BR((.65, 0, -.45), 0, "look_down")], bulb=5, amb=.6, fill=.8, swing=.16),
  "nothing", Q(C([-1.15, 1.02, -1.75], [-1.95, 1.05, -3], to=[-1.25, 1.03, -1.95], fov=52, shake=.2), bulb=4, amb=.9, key=.5, keyAt=[2, 3, 4])),
 ("He leans in *closer*. Are you *Alex*. Or *not*?",
  Q(C([-0.44, 1.18, 0.32], [0.55, 1.27, -0.25], to=[-0.12, 1.19, 0.18], fov=46, shake=.2), [BR((.60, 0, -.32), -52, "crouch", mood="angry")], bulb=6, fill=.55, amb=.7),
  "Alex", Q(C([0.08, 1.22, 0.08], [0.60, 1.27, -0.30], to=[0.14, 1.22, 0.04], fov=40, shake=.15), [BR((.60, 0, -.32), -52, "crouch", talk=True)], bulb=6, fill=.55, amb=.75),
  "not", Q(C([-0.20, 1.12, 0.50], [-0.61, 1.4, 0.27], to=[-0.24, 1.12, 0.48], fov=36, shake=.1), [ME((-.70, 0, .30), 70, "crouch", mood="fear")], bulb=6, fill=.55, amb=.8, key=.4, keyAt=[4, 3, 3])),
 ("Option A. You tell the *truth*. Option B. You say *yes*.",
  Q(C([0.00, 1.14, 0.70], [-0.59, 1.33, 0.27], to=[-0.08, 1.13, 0.64], fov=42, shake=.15), [ME((-.70, 0, .30), 65, "crouch", mood="focus")], bulb=6, fill=.55, amb=.8, key=.5, keyAt=[4, 3, 3]),
  "truth", Q(C([-.55, .30, 1.3], [2.55, 4.0, -2.9], to=[-.45, .32, 1.1], fov=56, shake=.2), door=[.2, .5, 1.6], bulb=2.5, amb=.5),
  "yes", Q(C([-0.22, 1.12, 0.26], [0.60, 1.27, -0.30], to=[-0.14, 1.14, 0.22], fov=42, shake=.15), [BR((.60, 0, -.32), -52, "crouch", moods=[[0, "focus"], [.3, "smile"]])], bulb=6, fill=.55, amb=.75)),
 ("What do *you* do *now*?",
  Q(C([-0.04, 1.14, 0.64], [-0.59, 1.33, 0.27], to=[-0.16, 1.13, 0.56], fov=42, shake=.15), [ME((-.70, 0, .30), 68, "crouch", moods=[[0, "fear"], [1.4, "focus"]])], bulb=6, fill=.55, amb=.8, key=.45, keyAt=[4, 3, 3])),
]
HOLD = {"whistling*. Six": .45, "*Nothing*": .45, "Not* one": .25, "three* seconds": .3, "anybody called": .2, "And *out*": .3, "The whole *time*": .25}
n = 0
def beats(B):
    out = []
    for b in B: out.append(cp(dict(text=b[0], s3d=b[1], **({"hold": h} if (h := next((v for q, v in HOLD.items() if q in b[0]), None)) else {}), **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
    return out
bs, bs2 = beats(B1), beats(B2)
for b in bs + bs2:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=1, title="You Wake Up in a Trunk", series=dict(name="WHAT WOULD YOU DO?", label="THE TRUNK", file="WWYD_01_Trunk"),
    parts=[dict(tt_hook="YOU'RE NOT ALONE", tt2=dict(hook="YOU'RE NOT ALONE", tag="WHAT WOULD YOU DO?", beats=[]), beats=bs, end_y=330, end_card="A: RUN\\NB: PLAY ASLEEP")] + [
      dict(tt_hook="THAT'S NOT YOUR NAME", tt2=dict(hook="THAT'S NOT YOUR NAME", tag="WHAT WOULD YOU DO?", beats=[]), beats=bs2, end_y=330, end_card="A: THE TRUTH\\NB: SAY YES")] + [dict(tt_hook="", beats=[], todo=True)] * 2)
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(bs), len(bs2), "beats", n, "shots")
