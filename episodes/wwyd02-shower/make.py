"""WHAT WOULD YOU DO? #2 - YOU'RE IN THE SHOWER (fiction, script approved by Mo 30/12/2026 08:32). Never show the body: face, hands, bathrobe, a shape behind the curtain."""
import json, os, math
H = os.path.dirname(os.path.abspath(__file__)); cp = lambda x: json.loads(json.dumps(x)); rd = lambda x: round(x, 3)
LK = lambda **k: {**{"dof": .3, "particles": "none", "clouds": False}, **k}
def C(a, look, to=None, lookTo=None, fov=42, **k): return {**{q: v for q, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov)]).items() if v is not None}, **k}
def B(cam, cast=(), props=(), look=None, **t): return dict(set="bath", time="moonlit", look=LK(**(look or {})), cast=list(cast), props=list(props), cam=cam, bath=t)
def O(cam, cast=(), props=(), look=None, **t): return dict(set="home", time="moonlit", look=LK(**(look or {})), cast=list(cast), props=list(props), cam=cam, home=t)
ROBE = dict(tone="#f4e8e0", flush=.25, wet=.75, cut=0, brow=.42, cloth=dict(color="#dfe2df", wet=.1), trim="#d4d8d5", look=dict(art="robe", trousers="#cfd3d0"))
BARE = dict(tone="#f4e8e0", flush=.35, wet=1, cut=0, brow=.42, bare=1, look=dict(art=None, skip=["bodice", "trim", "trousers", "boots"]))
def SAM(at, face=0, act="idle", st=None, **k): return dict(kind="lord_z", person="you", id="sam", at=list(at), face=face, act=act, show="n", state=dict(st or ROBE), **{"mood": "fear", **({"seat": False} if act == "sit" else {}), **k})
def HIM(at, face=0, act="idle", **k): return dict(kind="lord_z", person="dad", id="him", at=list(at), face=face, act=act, show="n", state=dict(tone="#ecdccf", flush=.15, cloth=dict(color="#6d5a48"), trim="#5a4a3a", look=dict(trousers="#33363c")), **{"mood": "neutral", **({"seat": False} if act == "sit" else {}), **k})
def GUARD(at, face, act="idle", **k):   # full-length officer (the "maria" body wears a skirt)
    c = COP(at, face, **k); c.update(person="guard", id="cop2", act=act); c["state"] = {**c["state"], "look": {"art": "cop", "collarColor": "#1d2536", "trousers": "#12161f"}}; return c
def COP(at, face=0, act="idle", id="cop", **k): return dict(kind="lord_z", person="maria", id=id, at=list(at), face=face, act=act, show="n", state=dict(tone="#ead8cc", flush=.12, cap=1, cloth=dict(color="#1d2536", print=None), trim="#141a28", look=dict(art="cop", collarColor="#1d2536")), **{"mood": "focus", **k})
HY = dict(idle=2.13, look=2.13, look_down=2.08, walk=2.11, run=2.02, crouch=1.27, sit=1.52)
def head(at, face, act="idle"): a = math.radians(face); return [at[0] + math.sin(a) * .11, at[1] + HY.get(act, 2.13), at[2] + math.cos(a) * .11]
def FA(at, face, d=.85, side=.22, up=-.06, fov=42, push=.88, act="idle", dy=0, dx=0, **k):      # camera before a face; push = how far it moves in
    a = math.radians(face); h = head(at, face, act); h[1] += dy; h[0] += math.cos(a) * dx; h[2] -= math.sin(a) * dx; f = lambda q: [rd(h[0] + math.sin(a) * d * q + math.cos(a) * side * q), rd(h[1] + up * q), rd(h[2] + math.cos(a) * d * q - math.sin(a) * side * q)]
    return C(f(1), [rd(x) for x in h], to=f(push), fov=fov, **k)
TUB = (-1.44, .17, -1.10)
def SH(moods, d=.62, side=.25, up=-.05, fov=42, face=60, **k):    # his face under the shower
    t = {**dict(water=1, steam=.8, curtain=[-1.9, -1.62], amb=.55, lamp=1.5, fill=.10, fillC="#e6eef2"), **k}; cam = t.pop("cam", {}); m = dict(moods=moods) if isinstance(moods, list) else dict(mood=moods)
    return B(FA(TUB, face, d, side, up, fov, dy=.04, shake=.12, **cam), [SAM(TUB, face, st=BARE, **m)], **t)
def SF(at, face, moods, d=.85, side=.22, up=-.06, fov=42, act="idle", cam=None, **t):     # Sam in his bathrobe, in the bathroom
    m = dict(moods=moods) if isinstance(moods, list) else dict(mood=moods); return B(FA(at, face, d, side, up, fov, act=act, **{"shake": .15, **(cam or {})}), [SAM(at, face, act, **m)], **{**dict(fill=.4, steam=.4), **t})
def HF(at, face, moods, d=.85, side=.22, up=-.06, fov=42, act="idle", who=None, cam=None, **t):
    m = dict(moods=moods) if isinstance(moods, list) else dict(mood=moods); q = who or SAM; return O(FA(at, face, d, side, up, fov, act=act, **{"shake": .15, **(cam or {})}), [q(at, face, act, **m)], **{**dict(fill=.45), **t})
NC = dict(chain=False)            # part 1: the chain is not there yet for the viewer
DOOR = (1.05, 0, .60)             # Sam in front of the bathroom door
KNOB = [1.86, 1.0, .18]           # the lock button, inside
W2 = dict(tile="#d9cfc0", wall="#8a6f62", door="#cfc6b4", unit="#6a4a3a", cloth="#e6dcc8")   # part 4: the new house
# ---------------------------------------------------------------- part 1
B1 = [
 ("You're in the *shower*. And *somebody* just *closed* your front *door*.",
  SH([[0, "sleep"], [.9, "sleep"]], d=.66, side=.30, up=.05),
  "somebody", B(C([.95, 1.75, 1.15], [-1.0, 1.65, -.7], to=[.80, 1.75, .95], fov=54), water=1, steam=.9, curtain=[-1.9, .60], ghost=.75, lamp=2.0),
  "closed", O(C([.25, 1.55, .4], [-.05, 1.35, -4], to=[.2, 1.5, -.6], fov=52), front=[.02, .30, 0, 1.1], hall=2.2, **NC),
  "door", SH([[0, "sleep"], [.06, "surprise"]], d=.50, side=.18, up=-.02, fov=44)),
 ("You live *alone*.",
  O(C([-.10, .75, -1.9], [-.86, .12, -3.0], to=[-.2, .65, -2.1], fov=46), hall=2.4, **NC)),
 ("You turn *off* the water. *Don't* move. *Listen*.",
  B(C([-1.10, 1.70, -.50], [-1.86, 1.38, -1.0], to=[-1.14, 1.68, -.54], fov=48, shake=.1), [SAM((-1.20, .17, -1.05), -100, st=BARE, reach=dict(r=[-1.78, 1.32, -.80], pose="grip"))], water=[[0, 1], [.35, 0]], steam=.7, curtain=[-1.9, -1.88]),
  "Don't", SH([[0, "fear"]], d=.60, side=-.22, up=-.03, water=0, drip=True),
  "Listen", SH([[0, "focus"], [.4, "fear"]], d=.42, side=.34, up=.02, fov=40, water=0, drip=True)),
 ("*Drip*. *Drip*. Then a *floorboard*. In your *hallway*.",
  B(C([-1.30, 2.50, -.72], [-1.62, 2.72, -1.1], to=[-1.32, 2.48, -.74], fov=34), drip=True, steam=.4, curtain=[-1.9, -1.88]),
  "floorboard", O(C([-.62, .16, -.9], [.05, .20, -2.3], to=[-.60, .16, -.95], fov=48), [HIM((.05, 0, -2.75), 0, "walk", to=[.05, 0, -1.5])], hall=2.2, fill=.35, **NC),
  "hallway", O(C([.35, 1.75, 2.7], [0, 1.45, -3], to=[.32, 1.75, 2.2], fov=46), [HIM((-.05, 0, -2.7), 0, "walk", to=[-.05, 0, -2.0])], hall=.5, amb=.22, bathlight=3, **NC)),
 ("Maybe it's the *wind*. Maybe it's the *neighbors*. But you *locked* that door. You *always* do.",
  B(C([.95, 1.95, -.2], [1.24, 2.2, -1.6], to=[1.0, 2.0, -.4], fov=46), moon=3, lamp=1.4, drip=True),
  "neighbors", SH([[0, "focus"]], d=.62, side=.28, water=0, steam=.5),
  "locked", O(C([.05, 1.55, -3.1], [.44, 1.34, -4], to=[.12, 1.5, -3.35], fov=40), hall=3.4, fill=1.0, **NC),
  "always", SH([[0, "fear"]], d=.46, side=-.18, fov=40, water=0, steam=.5)),
 ("Then you hear *keys*. Somebody *drops* them in the *bowl* by the door. Like he *lives* here.",
  SH([[0, "surprise"]], d=.55, side=.24, water=0, steam=.5),
  "drops", O(C([.28, 1.62, -2.62], [.80, 1.28, -3.0], to=[.32, 1.58, -2.66], fov=42), keys=.12, hall=3, fill=.5, **NC),
  "bowl", O(C([.55, 1.55, -2.72], [.81, 1.19, -3.0], to=[.60, 1.50, -2.76], fov=34), hall=3, fill=.5, **NC),
  "lives", O(C([-.55, 1.10, -1.6], [.35, 1.35, -3.2], to=[-.5, 1.10, -1.7], fov=50), [HIM((.25, 0, -3.0), 90, reach=dict(r=[.66, 1.32, -3.05], pose="relax"))], hall=2.2, amb=.5, fill=.8, **NC)),
 ("Your *phone* is on the bed. In the *other* room. *Eight* steps away.",
  O(C([.10, 1.75, 4.2], [.95, .9, 5.75], to=[.25, 1.65, 4.5], fov=44), bedlamp=2.4),
  "other", O(C([.98, 1.55, 5.1], [.95, .92, 5.74], to=[.97, 1.42, 5.25], fov=38), bedlamp=2.4, ring=99, fill=.3),
  "Eight", O(C([.6, 1.9, -.4], [.25, 1.0, 6], to=[.5, 1.9, .3], fov=54), hall=2.0, bedlamp=2.6)),
 ("There's a *lock* on the bathroom door. A *tiny* one. You *reach* out. You *turn* it.",
  B(C([.35, 1.75, .95], [1.9, 1.15, .45], to=[.55, 1.65, .85], fov=50), locked=False, steam=.5, lamp=2.4),
  "tiny", B(C([1.45, 1.10, .45], [1.86, .98, .17], to=[1.52, 1.08, .40], fov=34), locked=False, fill=.4),
  "reach", SF(DOOR, 90, [[0, "fear"]], d=.70, side=-.42, up=.0, fov=48),
  "turn", B(C([1.40, 1.22, .52], [1.84, 1.0, .20], to=[1.44, 1.18, .48], fov=42, shake=.1), [SAM((1.02, 0, .50), 90, reach=dict(r=[1.77, .99, .19], pose="claw"))], lock=.35, fill=.4)),
 ("*Click*. Way too *loud*.",
  B(C([1.50, 1.06, .40], [1.86, .97, .17], to=[1.53, 1.05, .37], fov=30, shake=.2), lock=.02, fill=.4),
  "loud", SF(DOOR, 90, [[0, "pain"], [.3, "fear"]], d=.62, side=-.20, up=-.02, fov=44)),
 ("The footsteps *stop*.",
  O(C([-.7, .20, .9], [.1, .22, -.6], to=[-.68, .20, .85], fov=46), [HIM((.05, 0, -.7), 0)], hall=2.4, fill=.4, bathlight=3, **NC)),
 ("Then they come *closer*. *Slowly*. Two *shoes*, under the door. They don't *move*.",
  O(C([.05, .32, 2.4], [0, .55, 0], to=[.05, .30, 2.3], fov=54), [HIM((-.05, 0, -.4), 0, "walk", to=[.05, 0, .9])], hall=.7, bathlight=3, amb=.25, **NC),
  "Slowly", SF(DOOR, 90, [[0, "fear"]], d=.55, side=.30, up=-.10, fov=44),
  "shoes", B(C([.35, .30, .95], [1.95, .12, .60], to=[.75, .22, .85], fov=40), shoes=dict(**{"in": [.05, .55]}), lamp=1.5, hall=1.6),
  "move", B(C([1.10, .10, .78], [2.0, .08, .60], to=[1.22, .09, .75], fov=34), shoes={}, lamp=1.3, hall=1.8)),
 ("The *handle* goes down. It *stops*. It goes back *up*.",
  B(C([1.25, 1.30, .60], [1.86, 1.10, .20], to=[1.32, 1.27, .54], fov=38), handle=[[.10, 3.0, 1]], fill=.35),
  "stops", SF(DOOR, 90, [[0, "surprise"], [.3, "fear"]], d=.50, side=-.26, up=.02, fov=42),
  "up", B(C([1.45, 1.22, .42], [1.86, 1.09, .19], to=[1.42, 1.22, .45], fov=36), handle=[[-.75, 1.4, 1]], fill=.35)),
 ("And then he *knocks*. Very *softly*.",
  B(C([.05, 1.95, 1.05], [1.7, 1.85, .45], to=[.18, 1.95, 1.0], fov=50), [SAM((1.05, 0, .35), 80)], shoes={}, lamp=1.8, steam=.4),
  "softly", O(C([-.35, 1.95, 2.75], [.70, 1.90, 1.98], to=[-.28, 1.95, 2.66], fov=44), [HIM((.42, 0, 1.95), 90, reach=dict(r=[1.00, 1.86, 1.92], pose="fist", to=dict(r=[1.05, 1.86, 1.92], at=.1, dur=.12)), mood="smile")], hall=1.2, amb=.35, fill=.3)),
 ("Take your *time*, he says.",
  HF((.10, 0, 1.95), 60, [[0, "smile"]], d=.66, side=.12, up=-.03, fov=42, cam=dict(dx=.10), who=lambda *a, **k: HIM(*a, talk=True, **k), hall=1.6, amb=.35, fill=.35),
  "says", SF(DOOR, 90, [[0, "surprise"], [.3, "fear"]], d=.55, side=.16, up=-.02, fov=42)),
 ("Option A. You climb out the *window*. *Second* floor. Option B. You *answer* him.",
  SF((.95, 0, -.35), 160, [[0, "fear"]], d=.70, side=.40, up=-.02, fov=48),
  "window", B(C([.75, 2.05, .35], [1.24, 2.15, -1.6], to=[.95, 2.10, -.35], fov=52), moon=3.5, lamp=1.6),
  "Second", B(C([1.10, 2.35, -.75], [1.30, 2.05, -1.6], to=[1.14, 2.36, -.95], fov=44, roll=.12), moon=4, lamp=1.2),
  "answer", B(C([-.15, 2.05, 1.25], [1.6, 1.80, .45], to=[0, 2.05, 1.15], fov=50), [SAM((1.05, 0, .45), 90)], shoes={}, lamp=1.8)),
 ("What do *you* do *now*?",
  SF(DOOR, 90, [[0, "fear"], [1.2, "surprise"]], d=.72, side=.20, up=-.03, fov=44)),
]
# ---------------------------------------------------------------- part 2
MIR = lambda a, b, fov=44, **k: B(C(a, [-1.9, 2.02, .55], to=b, fov=fov), **k)
BR = (.42, 0, 5.05)               # him in the bedroom
PH = lambda **k: HIM(BR, 0, reach=dict(r=[.27, 2.02, 5.17], pose="claw"), **k)
PHP = [dict(type="smartphone", at=[.255, 2.09, 5.14], rot=[10, 90, 12], solid=False)]
B2 = [
 ("You *answer* him. And he calls you by your *name*.",
  B(C([.25, 1.95, .95], [1.4, 2.0, .60], to=[.35, 1.95, .90], fov=46), [SAM((.98, 0, .60), 90, talk=True)], shoes={}, lamp=2.0),
  "calls", O(C([-.60, 1.95, 1.75], [.45, 2.08, 1.95], to=[-.45, 1.97, 1.78], fov=42), [HIM((.42, 0, 1.95), 60, talk=True, mood="smile")], hall=1.6, amb=.35, fill=.3),
  "name", SF(DOOR, 90, [[0, "surprise"]], d=.52, side=.18, up=-.02, fov=42)),
 ("Almost *done*! you shout. Your voice is *shaking*.",
  B(FA(DOOR, 90, .66, -.24, -.02, 44, shake=.2), [SAM(DOOR, 90, talk=True)], fill=.4, steam=.4),
  "shaking", SF(DOOR, 90, [[0, "pain"], [.4, "fear"]], d=.46, side=.24, up=-.06, fov=40)),
 ("No *rush*, *Sam*, he says. You have *never* heard that voice before.",
  O(FA((.10, 0, 1.95), 60, .62, .05, -.04, 40, dx=.10), [HIM((.10, 0, 1.95), 60, talk=True, mood="smile")], hall=1.6, amb=.35, fill=.35),
  "Sam", SF(DOOR, 90, [[0, "surprise"], [.4, "fear"]], d=.44, side=.10, up=-.01, fov=42),
  "never", B(C([1.05, .12, .80], [2.0, .08, .60], to=[1.18, .10, .76], fov=36), shoes={}, lamp=1.3, hall=1.8)),
 ("Turn the *water* back on. Now he *can't* hear you.",
  B(C([-.92, 1.68, -.80], [-1.82, 1.40, -1.02], to=[-1.0, 1.64, -.82], fov=48), [SAM((-1.45, 0, -.20), -165, reach=dict(r=[-1.76, 1.40, -1.03], pose="grip"))], water=[[0, 0], [.35, 1]], steam=.5, curtain=[-1.9, -1.88]),
  "can't", B(C([-1.05, 1.0, -1.05], [-1.62, 2.8, -1.1], to=[-1.05, .95, -1.05], fov=60), water=1, steam=.9, curtain=[-1.9, -1.88])),
 ("The *window*. It's *painted* shut.",
  B(C([.45, 2.25, -.10], [1.24, 2.1, -1.6], to=[.55, 2.22, -.35], fov=50), [SAM((1.00, 0, -.72), 170, reach=dict(r=[1.36, 2.02, -1.46], l=[1.04, 2.02, -1.46], pose="claw"))], moon=3, water=1, steam=.6),
  "painted", B(C([.80, 2.30, -1.0], [1.26, 2.20, -1.6], to=[.86, 2.28, -1.04], fov=40, shake=.4), [SAM((1.10, 0, -.90), 175, reach=dict(r=[1.34, 2.13, -1.47], pose="claw", to=dict(r=[1.34, 2.19, -1.47], at=.1, dur=.2)))], moon=3, fill=.4, water=1)),
 ("You need something *heavy*. You *look* around. *Shampoo*. A *towel*. The *lid* of the toilet tank. That one weighs *more* than a brick.",
  SF((.90, 0, -.20), 200, [[0, "focus"]], d=.62, side=.24, water=1),
  "look", B(C([.2, 2.3, 1.3], [-.4, .9, -1.2], to=[.5, 2.3, 1.2], lookTo=[.6, .9, -1.4], fov=60), water=1, steam=.6, curtain=[-1.9, -1.3]),
  "Shampoo", B(C([.55, 1.25, -.95], [.40, .92, -1.50], to=[.50, 1.18, -1.05], fov=40), water=1, fill=.4),
  "towel", B(C([-.25, 1.75, .20], [.35, 1.35, 1.50], to=[-.15, 1.70, .35], fov=48), water=1),
  "lid", B(C([.85, 1.85, -.55], [1.24, 1.25, -1.38], to=[.92, 1.75, -.65], fov=44), water=1, fill=.4),
  "more", B(C([.10, 2.05, -.95], [1.24, 1.62, -1.12], to=[.18, 2.08, -.95], fov=54, shake=.3), [SAM((1.24, 0, -.62), 180, mood="determined", reach=dict(r=[1.54, 1.26, -1.36], l=[.94, 1.26, -1.36], pose="grip", to=dict(r=[1.54, 1.66, -1.12], l=[.94, 1.66, -1.12], at=.1, dur=.5)))], lidUp=.1, water=1, fill=.4)),
 ("The room fills with *steam*. The *mirror* turns *white*.",
  B(C([1.5, 2.2, 1.3], [-.8, 1.4, -.6], to=[1.35, 2.2, 1.2], fov=62), water=1, steam=[0, 1.0, .5, 1.8], curtain=[-1.9, -1.3], fog=.4),
  "mirror", MIR([.10, 1.98, .85], [-.05, 1.99, .75], 50, fog=[.0, .9, .25, 1], steam=.7, water=1)),
 ("And then you *see* it. *Letters*. Somebody *wrote* on the glass with a *finger*. *Before* you got in.",
  SF((-.75, 0, .55), 270, [[0, "focus"], [.25, "surprise"]], d=.60, side=.26, steam=.8, water=1),
  "Letters", MIR([-.30, 1.90, .85], [-.42, 1.93, .75], 50, fog=1, text="HI SAM", textAt=[-.4, 1.8], steam=.7, water=1),
  "wrote", B(C([-1.42, 1.98, .98], [-1.9, 1.99, .74], to=[-1.42, 1.98, .40], lookTo=[-1.9, 1.99, .22], fov=40), fog=1, text="HI SAM", steam=.4, water=1),
  "Before", SF((-.75, 0, .55), 270, [[0, "surprise"], [.3, "fear"]], d=.46, side=-.20, steam=.8, water=1)),
 ("HI *SAM*.",
  MIR([.22, 2.02, .55], [.02, 2.02, .55], 50, fog=1, text="HI SAM", steam=.6, water=1)),
 ("He was in *here*. *Today*.",
  B(C([-.2, 2.05, 1.35], [-1.75, 1.95, .72], to=[-.3, 2.05, 1.25], fov=56), [SAM((-1.05, 0, .02), 290)], fog=1, text="HI SAM", steam=.8, water=1),
  "Today", SF((-.75, 0, .55), 270, [[0, "fear"]], d=.42, side=.12, steam=.8, water=1, fov=40)),
 ("Then your *phone* rings. In the *bedroom*. The *shoes* walk *away*.",
  O(C([.80, 1.62, 5.05], [.95, .92, 5.74], to=[.84, 1.50, 5.2], fov=40), ring=.02, bedlamp=2.0, fill=.25),
  "bedroom", SF(DOOR, 90, [[0, "surprise"]], d=.55, side=-.24, water=1),
  "shoes", B(C([.75, .16, .85], [2.0, .10, .55], to=[.80, .16, .82], fov=40), shoes=dict(out=[.45, 1.1]), lamp=1.3, hall=1.8, water=1)),
 ("He picks it *up*. Hi, *Mom*, he says. Sam's in the *shower*.",
  O(C([1.95, 1.80, 6.35], [.52, 1.62, 5.15], to=[1.85, 1.80, 6.25], fov=48), [HIM((.42, 0, 5.05), 30, "look_down", reach=dict(r=[.66, 1.58, 5.42], pose="claw"))], [dict(type="smartphone", at=[.66, 1.66, 5.42], rot=[50, 30, 0], solid=False)], bedlamp=2.6, taken=-1, amb=.5),
  "Mom", O(FA(BR, 0, .72, .22, -.03, 42), [PH(talk=True, mood="smile")], PHP, bedlamp=2.6, fill=.4, amb=.5),
  "shower", SF(DOOR, 90, [[0, "surprise"], [.25, "fear"]], d=.44, side=.14, water=1, fov=42)),
 ("You *open* the door. *One* inch. He's in your *bedroom*, with his *back* to you.",
  B(C([.05, 2.0, 1.20], [1.7, 1.75, .40], to=[.18, 1.98, 1.12], fov=48), [SAM((1.02, 0, .55), 90, reach=dict(r=[1.76, 1.10, .20], pose="grip"))], open=[.15, .7, .16, 0], locked=False, water=1, steam=.5),
  "One", B(C([3.0, 1.98, .10], [1.75, 2.08, .26], to=[2.85, 1.98, .12], fov=38), [SAM((1.50, 0, .20), 90)], open=[0, .5, .42, .25], locked=False, hall=.22, fill=.2, water=1),
  "bedroom", O(C([.05, 1.95, 1.5], [.36, 1.45, 5.2], to=[.10, 1.95, 2.0], fov=44), [PH()], PHP, bedlamp=2.8, hall=1.4),
  "back", O(C([.30, 1.95, 3.3], [.42, 1.75, 5.1], to=[.32, 1.95, 3.6], fov=42), [PH(talk=True)], PHP, bedlamp=2.8, hall=1.4, fill=.6)),
 ("The front *door* is *ten* steps away.",
  O(C([.55, 1.95, 1.9], [0, 1.35, -4], to=[.40, 1.95, 1.3], fov=54), hall=2.0, **NC),
  "ten", O(C([.10, .55, 1.6], [0, .75, -4], to=[.05, .55, .2], fov=60), hall=2.0, **NC)),
 ("Option A. You *run*. Option B. You *lock* yourself in, and you *wait*.",
  O(C([.05, 1.55, -2.6], [0, 1.75, 1.5], to=[.05, 1.55, -2.9], fov=50, shake=.6), [SAM((.10, 0, 1.4), 180, "run", to=[.05, 0, -1.4])], hall=2.4, amb=.6, fill=.5),
  "lock", B(C([1.40, 1.22, .52], [1.84, 1.0, .20], to=[1.46, 1.16, .46], fov=40), [SAM((1.02, 0, .50), 90, reach=dict(r=[1.77, .99, .19], pose="claw"))], lock=.25, fill=.4, water=1),
  "wait", B(C([-.55, 1.15, 1.30], [1.35, .95, .30], to=[-.42, 1.15, 1.20], fov=48), [SAM((1.30, 0, -.25), -60, "crouch")], shoes={}, lamp=1.4, steam=1, water=1)),
 ("What do *you* do *now*?",
  SF(DOOR, 90, [[0, "fear"], [1.2, "surprise"]], d=.70, side=-.20, up=-.03, fov=44, water=1, steam=.8)),
]
# ---------------------------------------------------------------- part 3
CL = (-1.62, 0, -.60)             # Sam in the closet, looking out
IN = dict(inI=1.5, gap=True, hall=1.6, amb=.35)
def CF(moods, d=.36, side=.34, up=-.04, fov=52, face=90, **t): return HF(CL, face, moods, d, side, up, fov, **{**IN, "fill": .25, **t})
CO = lambda x=5.25, z=-1.05, **k: HIM((x, .16, z), -90, "sit", upright=True, **k)
SL = lambda cast=(), fov=44, to=None, **t: O(C([-1.70, 2.06, -.10], [2.6, 1.0, -1.72], to=to or [-1.64, 2.045, -.12], fov=max(30, fov)), cast, **{**dict(gap=True, hall=1.4, nest=False, tilt=.20, coats=False), **t})
OP = lambda pct=4, call=0, x=-1.36, y=1.68: [dict(type="oldphone", at=[x, y, -.60], rot=[-14, 14, 0], solid=False, pct=pct, call=call)]
TH = lambda pct, call=1, fov=34, press=0: O(C([-1.24, 1.84, -.10], [-1.36, 1.68, -.60], to=[-1.25, 1.82, -.14], fov=fov), [SAM((-1.72, 0, -.86), 60, "look_down", reach=dict(r=[-1.375, 1.555, -.655], pose="claw", **({"to": dict(r=[-1.37, 1.575, -.645], at=.05, dur=.12)} if press else {})))], OP(pct, call), **{**IN, "inI": .9})
B3 = [
 ("You run to the front *door*. And there's a *chain* on it. It's *not* yours.",
  O(C([.45, 1.95, .3], [-.05, 1.45, -4], to=[.40, 1.90, -1.2], fov=52, shake=1.0), [SAM((-.05, 0, -1.7), 180, "run", to=[-.05, 0, -2.9])], hall=2.6),
  "chain", O(C([.02, 1.72, -3.15], [.40, 1.50, -4], to=[.10, 1.66, -3.3], fov=38), hall=2.8, rattle=.1, fill=.4),
  "not", HF((-.05, 0, -3.1), 180, [[0, "surprise"], [.3, "fear"]], d=.55, side=-.34, hall=2.6)),
 ("There's a *padlock*. And behind you, the bedroom goes *quiet*.",
  O(C([.18, 1.46, -3.40], [.40, 1.38, -3.9], to=[.22, 1.45, -3.46], fov=36), hall=2.8, rattle=.05, fill=.45),
  "behind", HF((-.05, 0, -3.0), 0, [[0, "fear"]], d=.70, side=.24, hall=2.4),
  "quiet", O(C([-.05, 1.90, -2.2], [.15, 1.4, 5], to=[-.05, 1.90, -1.8], fov=46), hall=1.2, bedlamp=2.6)),
 ("*Hide*. *Now*. The hall *closet*. You pull the door *shut*. You stop *breathing*.",
  HF((-.05, 0, -2.6), -30, [[0, "determined"]], d=.60, side=.22, hall=2.4, cam=dict(shake=.5)),
  "closet", O(C([.85, 1.70, -1.7], [-1.15, 1.35, -.6], to=[.70, 1.70, -1.5], fov=56, shake=.5), [SAM((-.15, 0, -1.2), -50, "walk", to=[-.70, 0, -.80])], closet=[.0, .4, 1.4, .3], only=0, hall=2.4),
  "shut", O(C([.60, 1.65, -.9], [-1.15, 1.45, -.6], to=[.50, 1.65, -.85], fov=46), closet=[.05, .35, 0, 1.0], only=0, gap=True, hall=2.2),
  "breathing", CF([[0, "fear"]], d=.34, side=.30)),
 ("Through the *slats*, you see him walk *by*. He isn't *looking* for you. He isn't even in a *hurry*.",
  SL([HIM((.10, 0, .60), 180, "walk", to=[.10, 0, -.9])], 50),
  "by", CF([[0, "fear"]], d=.30, side=-.34, up=.0),
  "looking", O(C([.85, 1.85, -2.5], [-.05, 1.6, -.9], to=[.80, 1.85, -2.5], fov=50), [HIM((-.15, 0, .3), 180, "walk", to=[-.10, 0, -1.2])], hall=1.8, fill=.3),
  "hurry", O(C([-.55, .22, -2.3], [.1, .35, -.9], to=[-.55, .22, -2.35], fov=50), [HIM((.05, 0, -.4), 180, "walk", to=[.05, 0, -1.6])], hall=1.8)),
 ("He takes off his *shoes*. He puts them next to *yours*. He *sits* down on your *couch*.",
  O(C([-.05, 1.15, -2.0], [-.86, .10, -2.75], to=[-.12, 1.05, -2.1], fov=46), his=[.1], hall=2.4, fill=.35),
  "yours", O(C([-.30, .45, -2.35], [-.88, .08, -2.78], to=[-.36, .40, -2.42], fov=42), his=True, hall=2.4, fill=.4),
  "sits", O(C([2.3, 1.55, -2.9], [5.0, .95, -1.3], to=[2.5, 1.5, -2.8], fov=48), [CO()], his=True, tvI=9),
  "couch", SL([CO(5.25, -2.15)], 30, his=True)),
 ("He knows which *remote* works. He knows which *mug* is *broken*.",
  O(C([4.45, 1.15, -2.0], [3.80, .57, -1.72], to=[4.40, 1.08, -1.95], fov=42), [HIM((4.95, .10, -1.55), -90, "sit", upright=True, reach=dict(r=[3.90, .62, -1.72], pose="claw"))], tvI=9, fill=.35),
  "mug", O(C([4.02, .98, -.72], [3.68, .60, -1.16], to=[3.98, .92, -.78], fov=36), tvI=9, fill=.4),
  "broken", O(FA((5.25, .16, -1.05), -90, .80, .24, -.04, 42, act="sit"), [CO(mood="smile")], tvI=9, fill=.35)),
 ("How *long* has he been *coming* here?",
  CF([[0, "focus"], [.6, "fear"]], d=.32, side=.24),
  "coming", SL([CO(5.25, -2.15)], 30, his=True, to=[-1.58, 2.03, -.15])),
 ("You step *back*, into the *coats*. And your *foot* touches something *soft*.",
  O(C([-1.28, 1.75, -.12], [-1.85, 1.75, -.62], to=[-1.26, 1.78, -.10], fov=66), [SAM((-1.60, 0, -.60), 90, to=[-1.72, 0, -.60])], inI=.5, hall=1.4),
  "foot", O(C([-1.24, .95, .10], [-1.62, .06, -.42], to=[-1.30, .62, -.02], fov=52), inI=1.6, inAt=[-1.25, .9, -.1], gap=True, hall=1.4),
  "soft", CF([[0, "surprise"]], d=.34, side=.26, up=.06)),
 ("A *blanket*. A *pillow*. Your *gray* sweater, the one you lost in *March*. Your *spoons*. Empty *cans*.",
  O(C([-1.28, 1.35, -.10], [-1.80, .08, -.75], to=[-1.30, 1.25, -.15], fov=58), inI=2.2, inAt=[-1.35, 1.1, -.2], gap=True, hall=1.4),
  "pillow", O(C([-1.42, .85, -.62], [-1.98, .18, -1.12], to=[-1.46, .78, -.66], fov=50), inI=2.2, inAt=[-1.4, 1.0, -.6], gap=True, hall=1.4),
  "gray", O(C([-1.25, .85, .12], [-1.62, .12, -.34], to=[-1.28, .75, .06], fov=50), inI=2.2, inAt=[-1.3, 1.0, -.1], gap=True, hall=1.4),
  "March", CF([[0, "surprise"], [.3, "fear"]], d=.32, side=-.26, up=.04),
  "spoons", O(C([-1.20, .42, -.52], [-1.30, .02, -.28], to=[-1.20, .36, -.48], fov=46), inI=2.2, inAt=[-1.2, .8, -.4], gap=True, hall=1.4),
  "cans", O(C([-1.20, .40, -.20], [-1.42, .08, .10], to=[-1.22, .36, -.14], fov=50), inI=2.2, inAt=[-1.2, .8, -.1], gap=True, hall=1.4)),
 ("He didn't break in *tonight*.",
  CF([[0, "fear"]], d=.30, side=.14, up=.0, fov=50)),
 ("He *lives* in your *closet*.",
  O(C([-1.20, 2.35, .18], [-1.85, .2, -.9], to=[-1.22, 2.45, .20], fov=74), [SAM((-1.45, 0, -.35), 200, "look_down")], inI=1.2, inAt=[-1.30, .75, .12], hall=1.6, gap=True),
  "closet", O(C([.95, 1.75, .9], [-1.15, 1.4, -.6], to=[.98, 1.78, 1.2], fov=48), gap=True, inI=.6, hall=1.8)),
 ("And under the *pillow*, there's an old *phone*. *Four* percent.",
  O(C([-1.32, .85, -.72], [-1.84, .18, -1.08], to=[-1.40, .72, -.78], fov=46), (), [dict(type="oldphone", at=[-1.80, .135, -1.05], rot=[-90, 0, 70], solid=False)], pillow=.1, inI=2.4, inAt=[-1.4, .9, -.6], gap=True, hall=1.4),
  "phone", O(C([-1.52, .52, -.90], [-1.80, .13, -1.05], to=[-1.58, .44, -.93], fov=36), (), [dict(type="oldphone", at=[-1.80, .135, -1.05], rot=[-90, 0, 70], solid=False)], pillow=-2, inI=1.6, inAt=[-1.4, .9, -.6], gap=True, hall=1.4),
  "Four", TH(4, 0, fov=36)),
 ("Option A. You *call* 911, and he might *hear* you. Option B. You *wait* until he falls *asleep*.",
  CF([[0, "determined"]], d=.34, side=.28),
  "hear", O(C([3.2, 1.45, -2.4], [5.2, 1.45, -1.05], to=[3.4, 1.45, -2.3], fov=40), [HIM((5.25, .16, -1.05), -90, "sit", upright=True, mood="focus")], tvI=9, his=True, fill=.3),
  "wait", O(C([-1.24, 1.30, .16], [-1.60, 1.16, -.48], to=[-1.24, 1.30, .13], fov=58), [SAM((-1.72, 0, -.60), 60, "crouch")], **{**IN, "inI": 1.2}),
  "asleep", O(FA((5.25, .16, -1.05), -90, .95, .30, -.04, 42, act="sit"), [CO(moods=[[0, "neutral"], [.3, "sleep"]])], tvI=9, fill=.3)),
 ("What do *you* do *now*?",
  CF([[0, "fear"], [1.2, "surprise"]], d=.38, side=.20, fov=54)),
]
# ---------------------------------------------------------------- part 4
EAR = lambda moods, d=.36, side=.30, fov=52, **t: O(FA(CL, 90, d, side, -.04, fov, shake=.12), [SAM(CL, 90, moods=moods, reach=dict(r=[-1.52, 2.04, -.77], pose="claw"))], [dict(type="oldphone", at=[-1.545, 2.10, -.755], rot=[0, 180, 8], solid=False)], **{**IN, "fill": .25, **t})
BLUE = dict(police=.02, hall=.25, amb=.25, lamp=0, tv=0, bathlight=.5)
DO = (-.42, 0, -.60)              # him right in front of the closet
B4 = [
 ("You *call* 911. And in the living room, the *TV* goes *silent*.",
  TH(4, 1, press=1),
  "TV", O(C([3.6, 1.25, -1.0], [1.62, 1.0, .02], to=[3.45, 1.22, -.95], fov=40), tv=[.40], tvI=12, his=True, fill=.8),
  "silent", EAR([[0, "surprise"], [.3, "fear"]])),
 ("911, what's your *emergency*? You can't *speak*. He's right *there*.",
  EAR([[0, "fear"]], d=.32, side=.22),
  "speak", CF([[0, "pain"], [.4, "fear"]], d=.30, side=-.28),
  "there", SL([HIM((3.2, 0, -1.6), -90, "walk", to=[2.4, 0, -1.6])], 34, his=True, tv=0)),
 ("If you can't *talk*, press *any* button.",
  EAR([[0, "focus"]], d=.34, side=.34),
  "any", TH(3, 1, fov=28)),
 ("*Beep*.",
  TH(3, 1, fov=26, press=1)),
 ("Is somebody in your *house*? *Beep*. Are you in *danger*? *Beep*.",
  SL([HIM((1.6, 0, -1.7), -80, "idle", mood="focus")], 34, his=True, tv=0),
  "Beep", TH(3, 1, fov=26, press=1),
  "danger", EAR([[0, "fear"]], d=.30, side=.18),
  "Beep", TH(3, 1, fov=24, press=1)),
 ("Stay on the *line*. We're *coming*.",
  EAR([[0, "fear"], [.5, "determined"]], d=.34, side=.26),
  "coming", O(C([.7, 1.85, 1.6], [-.2, 1.3, -1.6], to=[.65, 1.85, 1.3], fov=52), [HIM((.75, 0, -1.7), -100, "walk", to=[.1, 0, -1.5])], hall=.8, tv=0, amb=.28)),
 ("*Three* percent. *Two*.",
  TH(3, 0, fov=26),
  "Two", TH(2, 0, fov=22)),
 ("Then the *light* between the slats goes *dark*. He's *standing* in front of the *closet*.",
  O(C([-1.95, 2.02, -.14], [-1.0, 1.92, -.48], to=[-1.88, 2.02, -.16], fov=56), [HIM((.4, 0, -.6), -90, "walk", to=[-.62, 0, -.42])], hall=2.2, gap=True, nest=False, tv=0, tilt=.15, coats=False),
  "dark", CF([[0, "surprise"], [.2, "fear"]], d=.32, side=.20, hall=.4, inI=.8),
  "standing", O(C([.95, 1.80, -2.2], [-.60, 1.55, -.6], to=[.88, 1.80, -2.0], fov=50), [HIM(DO, -90)], hall=1.6, tv=0, gap=True)),
 ("*Sam*, he says. That's *my* room.",
  O(FA((-.35, 0, -.1), -120, .60, .16, -.04, 46, dx=.10), [HIM((-.35, 0, -.1), -120, talk=True, mood="smile")], hall=2.2, tv=0, fill=.7, gap=True),
  "my", CF([[0, "surprise"], [.3, "fear"]], d=.28, side=.12, fov=54)),
 ("The door *opens*. One *inch*. *Two*.",
  O(C([-1.95, 2.05, -.35], [-1.0, 1.92, -.85], to=[-1.88, 2.05, -.38], fov=56), [HIM(DO, -90, mood="smile", reach=dict(r=[-.98, 1.12, -.66], pose="claw"))], closet=[.05, 1.0, 1.0, .1], only=1, gap=True, nest=False, hall=2.4, tv=0, fill=.4),
  "Two", CF([[0, "fear"]], d=.30, side=.24, closet=[-1, .1, .35], only=0, hall=2.4)),
 ("And then, *blue* light. On *every* wall. *Police*! Open *up*!",
  O(C([.60, 1.85, 1.9], [-.1, 1.5, -2.2], to=[.55, 1.85, 1.6], fov=52), [HIM((-.30, 0, -.8), -90)], **BLUE),
  "every", O(C([2.0, 1.9, .2], [4.6, 1.5, -3.6], to=[2.2, 1.9, .1], fov=62), **BLUE),
  "Police", O(C([-.05, 1.65, -2.4], [0, 1.45, -4], to=[-.0, 1.65, -2.2], fov=58, shake=1.4), rattle=.02, **BLUE),
  "up", O(FA(DO, -90, .60, .34, -.04, 44, dx=.05), [HIM(DO, -90, moods=[[0, "surprise"]])], fill=.35, **BLUE)),
 ("He turns his *head*. One *second*. And you throw your whole *body* against that *door*.",
  O(FA(DO, -150, .62, .20, -.03, 44, dx=.10), [HIM(DO, -150, mood="surprise")], fill=.35, **BLUE),
  "second", CF([[0, "fear"], [.25, "angry"]], d=.30, side=.18, **{**BLUE, "inI": 1.2}),
  "body", O(C([-1.95, 1.95, .12], [-1.35, 1.85, -.62], to=[-1.92, 1.95, .10], fov=62, shake=1.2), [SAM((-1.72, 0, -.6), 90, mood="angry", to=[-1.42, 0, -.6], reach=dict(r=[-1.18, 1.70, -.78], l=[-1.18, 1.70, -.42], pose="flat"))], **{**BLUE, "inI": .12, "coats": False, "closet": [-1, .1, .3], "only": 0}),
  "door", O(C([.95, 1.60, -1.9], [-.70, 1.35, -.6], to=[1.0, 1.55, -1.95], fov=56, shake=3, calm=4), [HIM((-.30, 0, -.60), -90, mood="pain", to=[.05, 0, -.60]), SAM((-1.35, 0, -.6), 90, "run", to=[-.75, 0, -.6], mood="angry")], burst=.10, fill=.4, **BLUE)),
 ("He goes *down*. You *scream*. And the front *door* flies off its *hinges*.",
  O(C([-.55, .95, 1.5], [.35, .35, -.7], to=[-.52, .90, 1.4], fov=56, shake=2, calm=4), [HIM((-.10, 0, -.60), -90, "fall", mood="pain")], burst=-2, fill=1.4, **BLUE),
  "scream", O(FA((-.75, 0, -.6), 120, .62, .20, -.02, 46, shake=.6), [SAM((-.75, 0, -.6), 120, mood="scream")], fill=.45, burst=-2, **BLUE),
  "door", O(C([.10, 1.45, -.6], [0, 1.4, -4], to=[.10, 1.45, -.5], fov=58, shake=2.5, calm=3), [GUARD((.02, 0, -5.0), 0, "run", to=[.05, 0, -2.7], mood="determined")], fly=.12, torch=[24, [0, 1.7, -5.2], [.05, 1.2, 0]], dust=True, **BLUE)),
 ("*Later*, an officer holds up his *keys*. He didn't *break* in, she says. He used to *rent* this place. He just never moved *out*.",
  O(C([.80, 1.95, 1.6], [-.05, 1.65, -1.8], to=[.74, 1.95, 1.4], fov=46), [COP((-.35, 0, -1.7), 35), SAM((.42, 0, -.55), 205)], hall=2.4, chain=False, police=-1, policeI=2.5, fill=.3),
  "keys", O(C([-.02, 1.80, -1.05], [-.14, 1.66, -1.58], to=[-.05, 1.78, -1.15], fov=38), [COP((-.25, 0, -2.05), 20, reach=dict(r=[-.14, 1.76, -1.60], pose="fist"))], [dict(type="keyring", at=[-.14, 1.70, -1.56], rot=[0, 20, 0], scale=1.3, solid=False)], hall=2.6, chain=False, police=-1, policeI=2, fill=.45),
  "break", O(FA((-.20, 0, -1.9), 25, .95, .10, .02, 42), [COP((-.20, 0, -1.9), 25, talk=True)], hall=2.6, chain=False, police=-1, policeI=2, fill=.4),
  "rent", HF((.45, 0, -.75), 200, [[0, "surprise"]], d=.62, side=.22, hall=2.4, police=-1, policeI=2.2),
  "out", O(C([-1.20, 1.25, -.35], [-2.29, 1.02, -.95], to=[-1.45, 1.18, -.55], fov=40), closet=[-1, .1, 1.5], gap=True, inI=2.0, police=-1, policeI=2)),
 ("You've lived here for *eleven* months.",
  HF((.45, 0, -.75), 200, [[0, "surprise"], [.6, "fear"]], d=.46, side=-.16, hall=2.4, police=-1, policeI=2.2)),
 ("*New* house. New *locks*. You check every *closet*. *Empty*. You take a long, *hot* shower.",
  B(C([1.6, 2.35, 1.4], [-.6, 1.0, -.8], to=[1.45, 2.3, 1.3], fov=66), curtain=[-1.9, -1.0], **W2),
  "locks", B(C([1.30, 1.35, .65], [1.86, 1.08, .20], to=[1.38, 1.30, .56], fov=38), lock=.25, fill=.4, **W2),
  "closet", O(C([.70, 1.70, -.2], [-1.6, 1.2, -.65], to=[.45, 1.70, -.35], fov=52), nest=False, photo=False, closet=[.05, .5, 1.5], inI=3.5, inAt=[-1.3, 2.2, -.4], hall=3.4, fill=.6, fdoor="#2f4a3e", chain=False),
  "Empty", SF((.2, 0, .4), 200, [[0, "relief" if False else "smile"]], d=.70, side=.22, **W2),
  "hot", SH([[0, "sleep"]], d=.60, side=.28, up=.04, tile=W2["tile"], wall=W2["wall"], cloth=W2["cloth"])),
 ("The *mirror* turns *white*. And then you see the *letters*.",
  MIR([.10, 1.98, .85], [-.05, 1.99, .75], 50, fog=[0, 1.1, .2, 1], steam=.8, water=1, **W2),
  "letters", SF((-.75, 0, .55), 270, [[0, "neutral"], [.25, "surprise"]], d=.55, side=.24, steam=.8, **W2)),
 ("*TAKE* *YOUR* *TIME*.",
  MIR([.20, 2.02, .55], [-.05, 2.02, .55], 50, fog=1, text="TAKE|YOUR|TIME", textAt=[-.2, 1.1], steam=.6, **W2)),
 ("What do *you* do *now*?",
  SF((-.75, 0, .55), 270, [[0, "surprise"], [.5, "fear"]], d=.50, side=.10, steam=.8, fov=44, **W2)),
]
HOLD = {"You live *alone*": .35, "*Listen*": .45, "*Drip*. *Drip*": .15, "*Click*": .35, "footsteps *stop*": .45, "goes back *up*": .35, "Very *softly*": .35, "HI *SAM*": .5, "lives* in your": .4, "*Beep*.": .2, "*my* room": .35, "TAKE": .7, "eleven* months": .35, "He's right *there*": .2}
n = 0
def beats(L):
    out = []
    for b in L: out.append(cp(dict(text=b[0], s3d=b[1], **({"hold": h} if (h := next((v for q, v in HOLD.items() if q in b[0]), None)) else {}), **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
    return out
P = [beats(x) for x in (B1, B2, B3, B4)]
for b in sum(P, []):
    for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
        n += 1; s["quality"] = "cinematic"
        for c in s["cast"]: c["blinkAt"] = round(n * 1.618 % 2.7 + .3, 2)
HK = ["YOU LIVE ALONE.", "HE KNOWS YOUR NAME.", "HE NEVER LEFT.", "DON'T HANG UP."]; EC = ["A: THE WINDOW\\NB: ANSWER HIM", "A: RUN\\NB: LOCK IT", "A: CALL 911\\NB: WAIT", "WHAT WOULD\\NYOU DO?"]
ep = dict(episode=2, title="You're in the Shower", series=dict(name="WHAT WOULD YOU DO?", label="THE SHOWER", file="WWYD_02_Shower"),
    parts=[dict(tt_hook=h, tt2=dict(hook=h, tag="WHAT WOULD YOU DO?", beats=[]), beats=b, end_y=330, end_card=e) for h, b, e in zip(HK, P, EC)])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); print([len(p) for p in P], "beats", [sum(1 + len(b.get("cuts", [])) for b in p) for p in P], "shots")
