"""WHAT WOULD YOU DO? #1 - YOU WAKE UP IN A TRUNK (fiction, script approved by Mo 28/12/2026 22:15). TEST=1: only the test clip (start of part 1)."""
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
  "car", R(C([.62, 1.16, -5.1], [0, .97, -3.1], to=[2.1, 1.0, -7.9], lookTo=[-.25, 1.08, -1.5], fov=44, shake=.6), brake=.7, speed=26),
  "moving", R(C([2.7, .34, .2], [.9, .50, 2.3], to=[2.5, .36, .6], fov=50, shake=.8), brake=.6, speed=26, key=4.2, keyAt=[8, 4, -3])),
 ("Your *hands* are *taped*. Your *head* hurts. You're still wearing your red *coat*.",
  T(C([.40, .38, .62], [.06, .50, .05], to=[.32, .40, .56], fov=56, shake=.4), [YOU(reach=dict(r=[.08, .58, .10], l=[.08, .58, .015], pose="fist", hit=.09))], brake=.35, amb=1.0, handle=False, moon=3),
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
  "gravel", R(C([2.5, .30, -3.9], [1.0, .42, -1.6], to=[2.4, .30, -3.6], fov=48, shake=.8), gravel=True, z0=14, speed=6, brake=.8, key=1.8, keyAt=[8, 5, -6])),
 ("And then you *see* it. A small *handle*. Glowing in the *dark*.",
  T(FC((.17, .34, .20), (.14, .28, .17), 44), [YOU(moods=[[0, "fear"], [.5, "surprise"]])], brake=0, amb=1.0, handle=False, face=.55, faceC="#b8ff6a", faceAt=[-.2, .55, .3]),
  "handle", T(C([-.16, .54, -.02], [.10, .45, .55], to=[-.04, .50, .20], fov=44), brake=.12, amb=.7),
  "dark", T(C([-.22, .60, .28], [.10, .46, .55], to=[-.16, .58, .30], fov=56), [YOU((.62, 0, .16), reach=dict(r=[-.10, .42, .34], l=[-.10, .42, .24], pose="claw", to=dict(r=[.03, .46, .50], l=[-.02, .40, .44], at=.1, dur=1.3)))], brake=.12, amb=.9)),
]
n, bs = 0, []
for b in B1:
    bs.append(cp(dict(text=b[0], s3d=b[1], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
for b in bs:
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
ep = dict(episode=1, title="You Wake Up in a Trunk", series=dict(name="WHAT WOULD YOU DO?", label="THE TRUNK", file="WWYD_01_Trunk"),
    parts=[dict(tt_hook="YOU'RE NOT ALONE", tt2=dict(hook="YOU'RE NOT ALONE", tag="WHAT WOULD YOU DO?", beats=[]), beats=bs, part_label=False, end_card="WHAT WOULD\\NYOU DO?")])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print(len(bs), "beats", n, "shots")
