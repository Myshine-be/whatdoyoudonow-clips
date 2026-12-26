"""TRUE STORY - ALCATRAZ 1962, one story in 4 parts (script approved by Mo 26/12/2026 12:49). Facts: research.md, text: script_long.md
Own faces, no portraits of the real men. Violence and working instructions are not shown."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "engine")); from continuity import check
cp = lambda x: json.loads(json.dumps(x)); P = lambda type, at=(0, 0, 0), **k: dict(type=type, at=list(at), **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None, **k): return {**{q: v for q, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on or look)]).items() if v is not None}, **k}
NAMES = dict(m="morris", j="john", c="clarence", w="west", g="guard", a="agent")
def M(w, at, f=0, act="idle", id=None, **k): return dict(kind="lord_z", person=NAMES[w], id=id or w, at=list(at), face=f, act=act, show=k.pop("show", "n"), state=dict(tone="#ecebe5", flush=.15), **k)
def KI(s, I=1.8, side=1): return {**s, "keyI": I, "keyS": side}       # more light on the face, from the other side with side=-1
def S(set, cast, cam, props=(), look=None, **k): return dict(set=set, time=k.pop("time", "day"), look={"dof": .4, "particles": "none", "clouds": False, **(look or {})}, cast=cast, props=list(props), cam=cam, **k)
def CE(cast, cam, props=(), look=None, **c): return S("cell", cast, cam, props, look, cell=c)
def BL(cast, cam, props=(), **b): return S("block", cast, cam, props, block=b)
def SF(cast, cam, props=(), **s): return S("shaft", cast, cam, props, shaft=s)
def LO(cast, cam, props=(), **s): return S("loft", cast, cam, props, loft=s)
N = dict(time="moonlit")
def RF(cast, cam, props=(), **r): return S("roof", cast, cam, props, roof=r, **N)
def OU(cast, cam, props=(), **r): return S("outside", cast, cam, props, look={"vol": .008}, outside=r, **N)
def SH(cast, cam, props=(), time="moonlit", **r): return S("shore", cast, cam, props, shore=r, time=time)
def BA(cast, cam, props=(), time="moonlit", **r): return S("bay", cast, cam, props, look={"gobo": .35, "vol": .010}, bay=r, time=time)
def RO(cam, time="moonlit", **r): return S("rock", [], cam, look={"dof": 0, "gobo": 0, "vol": .010}, rock=r, time=time)
def EV(cast, cam, props=(), **r): return S("evidence", cast, cam, props, evidence=r)
fr = lambda a, b, **k: {"from": a, "to": b, **k}
HO = [.42, .56, -1.9]                                        # the hole under the sink
FACE = lambda w, x, z, dx=.3, d=1.05, y=2.22, fov=36, s=1, **k: C([x + dx, y, z + s * d], [x, 2.12, z], to=[x + dx * .7, y, z + s * (d - .14)], fov=fov, on=w, **k)
def DIG(w, **k): return M(w, (.40, 0, -1.02), 180, "kneel", bow=True, reach=dict(r=[.50, .70, -1.66], pose="grip"), **k)
DCAM = lambda **k: C([-.50, 1.66, -1.70], [.38, 1.46, -1.38], to=[-.42, 1.64, -1.68], fov=54, **k)                  # his face, from beside the wall
OVER = lambda **k: C([.02, 1.95, -.05], [.45, .62, -1.85], to=[.08, 1.75, -.30], fov=50, on=HO, **k)               # over his shoulder to the wall
WALL = lambda **k: C([-.40, .78, -1.42], [.50, .64, -1.86], to=[-.30, .76, -1.48], fov=48, on=HO, **k)
IN = lambda **k: C([.42, .36, -2.30], [.42, 1.22, -1.32], to=[.42, .37, -2.24], fov=62, **k)                         # from inside the wall, through the hole
SPO = P("spoon", (.50, .70, -1.80), rot=[4, 180, 0], scale=1.4)
def GR(z=2.42, x=-.45, **k): return M("g", (x, 0, z), 180, **k)          # a guard in front of the bars
WAKE = dict(reach=dict(r=[-.62, 1.14, 1.52], pose="flat"))
OUTC = lambda w, x=1.52, z=0, **k: M(w, (x, .24, z), -90, "crawl", **{**dict(reach=dict(r=[.62, .40, z - .20], l=[.62, .40, z + .20], pose="claw")), **k, **({"to": [k["to"][0], .24, z]} if "to" in k else {})})     # crawling out of a hole into the shaft
SCAM = lambda z=0, **k: C([-.34, .74, z + .92], [.64, .64, z], to=[-.32, .72, z + .80], fov=58, on=[.6, .7, z], **k)
UP = lambda **k: C([.30, .7, 2.2], [-.10, 8.4, -2.4], to=[.25, 1.1, 1.9], fov=62, on=[0, 5, -1], **k)
def CL(w, y0, y1, z=0, x=-.16, **k): return M(w, (x, y0, z), -90, "climb", to=[x, y1, z], **k)
RK = lambda a, b, **k: C(a, [0, 14, 0], to=b, fov=k.pop("fov", 46), on=[0, 14, 0], **k)
HEAD = [.30, .175, 1.22]
TABLE = [2.6, .87, -1.6]
MEN = lambda act="idle", **k: [M("m", (.0, 0, .2), 0, act, **k), M("j", (-.75, 0, -.55), 6, act, **k), M("c", (.8, 0, -.6), -6, act, **k)]
RIDE = lambda **k: [M("m", (0, .12, -1.35), 180, "kneel", raft=True, **k), M("j", (.12, .12, .25), 180, "kneel", raft=True, **k), M("c", (-.1, .12, 1.65), 180, "kneel", raft=True, **k)]

B1 = [
 ("A *guard* wakes up a prisoner. And his *head* falls off.",
  CE([GR(z=2.20, mood="neutral", **WAKE)], C([.45, 1.66, .36], [-.62, 1.18, 1.52], to=[.30, 1.54, .54], fov=54, on=[-.72, 1.0, 1.4]), bed="head", light="day", hole="gap"),
  "And", CE([GR(z=2.20, mood="neutral", **WAKE)], C([.78, .50, .20], [-.22, .62, 1.42], to=[.80, .40, .10], lookTo=[.20, .22, 1.28], fov=56, on=[0, .3, 1.35]), bed="roll", t0=.02, light="day", hole="gap", faceTo=[.80, .5, .10]),
  "falls", CE([GR(x=-.2, mood="surprise")], C([.62, .16, .40], [.28, .30, 1.35], to=[.55, .15, .55], fov=46, on=HEAD), bed="floor", light="day", hole="gap", faceTo=[.60, .28, .30]),
  "off", CE([GR(x=-.10, z=2.55, moods=[[0, "surprise"], [.4, "fear"]], tilt=.25)], C([.22, 2.26, .95], [-.10, 2.12, 2.55], to=[.16, 2.25, 1.15], fov=38, on="g"), bed="floor", light="day", hole="gap")),
 ("Look at the *eyes*. They're *painted*. It's *plaster*, and real *hair*. The man is *gone*. He just *escaped* from Alcatraz.",
  CE([], C([.52, .30, .62], HEAD, to=[.46, .27, .80], fov=30, on=HEAD), bed="floor", light="day", faceTo=[.55, .32, .50], hole="gap"),
  "painted", CE([], C([.40, .27, .86], [.31, .20, 1.10], to=[.38, .255, .92], fov=26, on=[.31, .2, 1.08]), bed="floor", light="day", faceTo=[.42, .28, .60], hole="gap"),
  "plaster", CE([], C([.66, .46, .84], HEAD, to=[.60, .42, .82], fov=36, on=HEAD), bed="floor", light="day", faceTo=[.55, .32, .50], hole="gap"),
  "hair", CE([], C([.44, .82, 1.52], HEAD, to=[.38, .72, 1.48], fov=40, on=HEAD), bed="floor", light="day", faceTo=[.55, .32, .50], hole="gap"),
  "gone", CE([], C([-.05, 1.75, 1.45], [.38, .62, -1.9], to=[.05, 1.45, .75], fov=54, on=HO), bed="flat", light="day", hole="gap"),
  "escaped", RO(RK([110, 26, 120], [98, 22, 108]))),
 ("And that man is *you*. Frank *Morris*. It's nineteen *sixty-two*. You rob *banks*, and you break out of *prisons*. So they put you in the one place they say *nobody* gets out of. *Alcatraz*.",
  CE([M("m", (.05, 0, 1.25), 0, mood="determined")], C([.62, 2.18, 3.35], [.04, 2.05, 1.4], to=[.48, 2.18, 3.0], fov=36, on="m"), light="day", bed="flat"),
  "Morris", CE([M("m", (.05, 0, 1.25), 0, mood="determined")], C([.20, 2.18, 2.45], [.05, 2.12, 1.25], to=[.17, 2.18, 2.30], fov=30, on="m"), light="day", bed="flat"),
  "sixty-two", BL([M("g", (1.4, 0, -4), 0, "walk", to=[1.4, 0, -2.2])], C([-1.2, 2.3, 6.4], [.2, 3.6, -10], to=[-1.0, 2.2, 4.8], fov=62, on=[0, 2, -4]), light="day"),
  "banks", EV([], C([.24, 2.75, 1.05], [.02, 1.12, .06], to=[.18, 2.55, .92], fov=56, on=[0, 1.15, 0]), [P("folder", (0, 1.12, .05), text="BANK|ROBBERY", head="CRIMINAL RECORD", sub="1962", names=["MORRIS, Frank Lee"], face=5)]),
  "prisons", BL([M("m", (0, 0, -3.2), 0, "walk", to=[0, 0, -1.4], mood="determined"), M("g", (-.95, 0, -4.0), 0, "walk", to=[-.95, 0, -2.2]), M("g", (.95, 0, -4.2), 0, "walk", id="g2", to=[.95, 0, -2.4])], C([.5, 1.75, 1.3], [0, 1.8, -2.4], to=[.45, 1.75, 1.8], fov=46, on="m"), light="day"),
  "nobody", OU([], C([3.4, 1.5, 5.6], [-.5, 4.6, 11], to=[2.6, 1.6, 6.2], fov=60, on=[0, 4.4, 11]), beam=fr([-5, 0, 9], [6, 0, 13], dur=2.5)),
  "Alcatraz", RO(RK([-120, 34, 130], [-100, 28, 112]), time="day")),
 ("A *rock*, in ice-cold *water*. And the men in the *towers* have *guns*.",
  RO(C([90, 5, 150], [0, 17, 0], to=[70, 5, 132], fov=44, on=[0, 14, 0]), time="day"),
  "water", BA([], C([0, 1.7, 8], [0, 1.4, -40], to=[0, 1.3, 5], fov=50, on=[0, 0, -4]), island=[-10, 0, -170], turn=0),
  "towers", OU([], C([14, 1.8, 13], [22, 12.6, 26], to=[14.6, 2.0, 13.8], fov=50, on=[22, 13, 26]), beam=fr([2, 0, 14], [10, 0, 8], dur=2.2), fence2=False)),
 ("It started six *months* ago, with an air *vent* under your *sink*. It's smaller than your *shoulders*. But the concrete around it is *old*. And you have a *spoon*.",
  CE([M("m", (-.42, 0, -.35), 60, "sit", mood="neutral")], C([.95, 1.75, 1.45], [-.35, 1.25, -.45], to=[.90, 1.68, 1.20], fov=56, on="m"), light="day", bed="flat"),
  "vent", CE([], C([.10, 1.10, -.15], [.42, .72, -1.9], to=[.30, .72, -1.05], fov=44, on=HO), light="day", bed="flat"),
  "shoulders", CE([M("m", (.38, 0, -.72), 180, "kneel", bow=True)], C([.0, 1.75, .75], [.42, .85, -1.6], to=[.05, 1.66, .55], fov=50, on="m"), light="day", bed="flat"),
  "old", CE([], WALL(), light="day", bed="flat", hole="dig"),
  "spoon", CE([M("m", (.05, 0, -.35), 0, mood="focus", tilt=.35, reach=dict(r=[-.08, 1.70, .20], pose="grip"))], C([.34, 2.10, 1.10], [-.03, 1.90, .05], to=[.26, 2.05, .95], fov=44, on=[-.06, 1.8, .2]), [P("spoon", (-.08, 1.86, .24), rot=[-90, 0, 8], scale=1.5)], light="day", bed="flat")),
 ("So you *dig*. Every *night*. Next to you, two *brothers* are digging too. *John* and *Clarence*. And one more *man*. *Remember* him.",
  CE([DIG("m", mood="focus")], OVER(), [SPO], hole="dig", dust=True, bed="flat"),
  "night", CE([DIG("m", mood="focus")], DCAM(on="m"), [SPO], hole="dig", dust=True, bed="flat", warm=1.0),
  "brothers", CE([DIG("j", mood="determined")], DCAM(on="j"), [SPO], hole="dig", dust=True, bed="flat", warm=1.0),
  "Clarence", CE([DIG("c", mood="focus")], C([1.08, 1.66, -1.72], [.42, 1.46, -1.38], to=[1.04, 1.64, -1.68], fov=62, on="c"), [SPO], hole="dig", dust=True, bed="flat", warm=1.0),
  "man", CE([DIG("w", mood="focus")], C([.55, 2.0, 2.9], [.35, .9, -1.2], to=[.50, 1.95, 2.6], fov=44, on="w"), [SPO], hole="dig", bed="flat", warm=.25, moon=3),
  "Remember", CE([DIG("w", mood="focus")], C([1.05, 1.0, -1.30], [.46, .76, -1.72], to=[1.02, .98, -1.36], fov=52, on=HO), [SPO], hole="dig", dust=True, bed="flat", warm=.5, moon=4)),
 ("It's too *slow*. So you build a *drill*, from the motor of a broken *vacuum* cleaner. It *works*. But it's *loud*.",
  CE([DIG("m", mood="exhausted")], WALL(), [SPO], hole="dig", dust=True, bed="flat"),
  "drill", EV([], C([.62, 1.95, 1.15], [.02, 1.22, .05], to=[.52, 1.85, 1.0], fov=46, on=[0, 1.2, .05]), [P("drill", (0, 1.23, .0), face=-35, scale=1.7, on=False)], showLamp=False),
  "vacuum", KI(CE([M("m", (.05, 0, -.35), 0, mood="focus", tilt=.35, reach=dict(r=[-.12, 1.62, .22], l=[.16, 1.62, .22], pose="point"))], C([.62, 2.15, 1.25], [.03, 1.86, -.05], to=[.54, 2.08, 1.08], fov=46, on="m"), [P("drill", (.02, 1.68, .27), face=70, scale=1.2)], light="day", bed="flat"), 1.8, -1),
  "works", CE([DIG("m", mood="surprise")], DCAM(on="m"), [P("drill", (.48, .72, -1.52), face=180, scale=1.1)], hole="dig", dust=True, bed="flat", warm=1.2),
  "loud", KI(BL([M("g", (.3, 0, .4), 20, "look", turn=-.7, mood="focus")], C([-.35, 2.2, 1.75], [.3, 2.08, .4], to=[-.25, 2.2, 1.6], fov=42, on="g")), 1.9, -1)),
 ("But there's a *music* hour. So you play the *accordion*. As *loud* as you can. And they *drill*.",
  BL([M("g", (-.6, 0, -1), 0, "walk", to=[-.6, 0, .8])], C([1.4, 1.5, 4.6], [-.6, 2.4, -3], to=[1.3, 1.5, 4.0], fov=56, on="g"), light="day"),
  "accordion", CE([M("m", (-.38, 0, -.35), 45, "sit", upright=True, seat=False, mood="smile", reach=dict(r=[-.42, 1.14, .22], l=[.16, 1.14, -.30], pose="flat"))], C([.85, 1.75, 1.05], [-.28, 1.45, -.25], to=[.78, 1.70, .88], fov=48, on="m"), [P("accordion", (-.13, 1.08, -.04), face=45, play=True, scale=1.0)], light="day", bed="flat"),
  "loud", CE([M("m", (-.38, 0, -.35), 45, "sit", upright=True, seat=False, mood="smile", reach=dict(r=[-.42, 1.14, .22], l=[.16, 1.14, -.30], pose="flat"))], C([.55, 1.72, .70], [-.22, 1.28, -.12], to=[.48, 1.66, .60], fov=46, on=[-.13, 1.15, 0]), [P("accordion", (-.13, 1.08, -.04), face=45, play=True, scale=1.0)], light="day", bed="flat"),
  "drill", CE([DIG("j", mood="determined")], DCAM(on="j"), [P("drill", (.48, .72, -1.52), face=180, scale=1.1)], hole="dig", dust=True, bed="flat", light="day")),
 ("You hide the hole behind painted *cardboard*. A *guard* walks past it. Every *single* day.",
  CE([M("m", (.38, 0, -.95), 180, "kneel", bow=True, reach=dict(r=[.66, .62, -1.72], l=[.16, .62, -1.72], pose="flat"))], C([-.55, 1.30, -1.40], [.44, .72, -1.84], to=[-.45, 1.25, -1.45], fov=54, on=HO), light="day", bed="flat", hole="card"),
  "guard", CE([M("m", (-.42, 0, -.35), 60, "sit", mood="neutral"), M("g", (-1.7, 0, 3.0), 90, "walk", to=[.6, 0, 3.0], turn=.5)], C([.55, .95, -1.55], [-.15, 1.35, 2.2], to=[.50, .95, -1.45], fov=60, on="g"), light="day", bed="flat", hole="card"),
  "single", CE([], C([.92, .70, -1.02], [.40, .56, -1.88], to=[.80, .64, -1.20], fov=44, on=HO), light="day", bed="flat", hole="card")),
 ("And then, one night, the wall *gives* way. You *crawl* through, into the *dark*. And right *behind* you, you hear *keys*.",
  CE([DIG("m", mood="surprise")], C([-.42, .92, -1.34], [.50, .60, -1.86], to=[-.26, .84, -1.42], fov=54, on=HO), hole="open", dust=True, bed="flat", warm=1.4),
  "crawl", SF([OUTC("m", 1.60, to=[1.05, 0, 0], mood="determined")], SCAM(), open=[0]),
  "dark", SF([M("m", (.05, 0, .1), 180, "look", tilt=-.5)], UP(), open=[0]),
  "behind", SF([M("m", (.0, 0, .2), 0, mood="fear", moods=[[0, "neutral"], [.3, "fear"]])], FACE("m", 0, .2, dx=-.22), open=[0]),
  "keys", KI(BL([M("g", (-1.7, 0, -3.4), 0, "walk", to=[-1.7, 0, -1.4], mood="focus")], C([-.5, 1.55, 1.2], [-1.8, 1.7, -2.4], to=[-.6, 1.55, 1.0], fov=46, on="g"), flash=dict(at=[-1.4, 1.5, -2.0], **fr([-3, 1.0, -.6], [-3, 1.2, 2.0], dur=1.8))), 1.9, 1)),
]
B2 = [
 ("You never *knew* this about Alcatraz. There was a *fourth* man. And he never got *out*.",
  SF([OUTC("w", 2.18, mood="pain")], C([-.22, .74, .62], [.66, .52, -.02], to=[-.10, .70, .48], fov=40, on=[.68, .52, 0]), open=[0], tight=True),
  "Alcatraz", SF([OUTC("w", 1.92, mood="pain")], C([-.40, .78, .66], [.76, .66, 0], to=[-.32, .75, .58], fov=40, on=[.8, .66, 0]), open=[0], tight=True),
  "fourth", SF([OUTC("w", 1.60, mood="fear")], C([-.62, .74, .34], [.72, .72, 0], to=[-.54, .73, .30], fov=36, on="w"), open=[0], tight=True),
  "got", CE([M("w", (.35, 0, -.95), 0, "kneel", mood="sad")], C([.15, 1.72, .55], [.35, 1.55, -.95], to=[.18, 1.70, .40], fov=42, on="w"), hole="open", bed="flat", warm=.8)),
 ("But *first*, don't *move*. You're *standing* behind your own cell. And on the other side of that *wall*, a *guard* is walking.",
  SF([M("m", (.0, 0, .2), 0, mood="fear")], FACE("m", 0, .2, dx=.22), open=[0]),
  "standing", SF([M("m", (.05, 0, -.75), 0, mood="fear")], C([-.40, 1.45, 3.2], [.15, 1.4, -.6], to=[-.38, 1.45, 2.8], fov=52, on="m"), open=[-2.4, 0, 2.4]),
  "wall", CE([M("g", (-1.7, 0, 3.0), 90, "walk", to=[.4, 0, 3.0])], C([.80, 1.25, -1.45], [-.25, 1.35, 2.2], to=[.74, 1.25, -1.35], fov=60, on="g"), hole="gap", bed="head", flash=dict(at=[-.3, 1.5, 2.9], **fr([-.8, .9, 1.2], [.4, .5, -1.6], dur=2.0))),
  "guard", BL([M("g", (.2, 0, -.4), 0, "walk", to=[.2, 0, .5], mood="focus")], C([.62, 2.15, 2.1], [.2, 2.05, .0], to=[.60, 2.15, 2.3], fov=38, on="g"), flash=dict(at=[0, 1.5, .6], **fr([-3, 1, 1.5], [-3, 1.4, 4.0], dur=2.0)))),
 ("It's a narrow, dark *shaft*, full of pipes. No *guards* in here. You *climb*. Three floors *up*, on top of the cell *block*, you find an empty *space*. Right above their *heads*.",
  SF([], C([.25, 1.7, 5.2], [-.05, 2.6, -4], to=[.2, 1.8, 3.6], fov=58, on=[0, 2, 0]), open=[-2.4, 0, 2.4]),
  "climb", SF([CL("m", .5, 1.7, 0, mood="determined")], C([.55, 1.2, 2.1], [-.15, 2.4, 0], to=[.52, 1.9, 1.95], fov=52, on="m"), open=[0]),
  "up", SF([CL("m", 3.0, 4.4, -1, mood="determined")], C([.35, .9, 1.4], [-.12, 5.2, -1.3], to=[.32, 1.1, 1.3], fov=52, on=[-.1, 4.6, -1]), open=[0]),
  "space", LO([M("m", (-.6, 0, 2.6), 200, "look", turn=.5)], C([-1.6, 1.9, 4.9], [1.0, 1.7, -1.5], to=[-1.45, 1.9, 4.4], fov=62, on="m"), coats=False, light=.5),
  "heads", LO([M("g", (-6.6, -9, -1.8), 0, "walk", to=[-6.6, -9, -.2])], C([-2.3, 2.6, 1.6], [-6.4, -8.6, -1.6], to=[-2.35, 2.5, 1.3], fov=56, on=[-6.6, -8, -1]), blankets=False, light=.4)),
 ("That's your *workshop* now. One of you *works*. One of you *watches* the guards, through a *periscope* you made yourselves.",
  LO([M("j", (1.4, 0, -1.45), 90, "look_down", mood="focus"), M("c", (.2, 0, -.1), 150, "kneel", bow=True, mood="focus")], C([-1.35, 1.95, 2.9], [1.1, 1.35, -1.4], to=[-1.2, 1.9, 2.5], fov=60, on="j"), [P("flatraft", (.6, 0, -1.0), face=20)]),
  "works", LO([M("j", (1.62, 0, -1.6), 90, "look_down", mood="focus", reach=dict(r=[2.32, .98, -1.42], l=[2.30, .98, -1.82], pose="flat"))], C([2.75, 1.85, -.55], [1.72, 1.80, -1.6], to=[2.65, 1.82, -.65], fov=46, on="j"), [P("vest", (2.55, .95, -1.6), rot=[-90, 0, 80])]),
  "watches", LO([M("m", (-2.0, 0, .75), -90, mood="focus", tilt=.1, reach=dict(r=[-2.38, 1.92, .62], l=[-2.38, 1.78, .92], pose="flat"))], C([-1.25, 2.15, -.55], [-2.2, 2.05, .74], to=[-1.32, 2.15, -.45], fov=46, on="m"), [P("periscope", (-2.44, 2.35, .77), face=-90, scale=1.2)]),
  "periscope", LO([M("g", (-6.2, -9, -2.6), 30, "walk", to=[-6.0, -9, -1.2])], C([-2.75, 1.2, .8], [-6.2, -8.2, -1.8], to=[-2.75, 1.2, .7], fov=22, on=[-6.2, -8, -1.8]), blankets=False, light=0)),
 ("Because getting out of the *building* isn't enough. There's more than a *mile* of black *water* around you. And you don't have a *boat*.",
  RO(C([62, 38, 128], [0, 18, 0], to=[74, 34, 138], fov=52, on=[0, 20, 0])),
  "mile", RO(C([-10, 60, 190], [0, 8, 0], to=[-14, 74, 226], fov=48, on=[0, 10, 0])),
  "water", BA([], C([0, .9, 6], [0, .8, -30], to=[0, .75, 3.5], fov=54, on=[0, 0, -4])),
  "boat", LO([M("m", (.2, 0, .6), 0, mood="confused")], FACE("m", .2, .6, dx=.28))),
 ("So you *make* one. Out of *raincoats*. More than *fifty* of them, stolen or borrowed, *one* by one. You *glue* them together, and press the seams against the hot *steam* pipes.",
  LO([M("c", (-.3, 0, -1.9), 180, "look", tilt=-.1)], C([-1.7, 1.9, 1.2], [.6, 1.75, -3], to=[-1.4, 1.85, .7], fov=58, on=[.2, 1.8, -3])),
  "raincoats", LO([M("c", (.0, 0, -2.25), 180, reach=dict(r=[.02, 1.95, -2.82], l=[-.30, 1.95, -2.82], pose="flat"))], C([1.05, 2.05, -1.35], [-.05, 1.95, -2.7], to=[.95, 2.02, -1.5], fov=48, on="c")),
  "fifty", LO([], C([-2.0, 1.95, -2.45], [1.4, 1.85, -3.0], to=[-1.6, 1.95, -2.35], fov=46, on=[.6, 1.9, -3])),
  "borrowed", CE([M("c", (.0, 0, .9), 0, mood="smile", reach=dict(r=[-.20, 1.62, 1.46], l=[.16, 1.62, 1.46], pose="grip"))], C([.62, 2.10, 3.25], [-.02, 1.72, 1.3], to=[.52, 2.08, 3.0], fov=44, on=[0, 1.75, 1.5]), [P("raincoat", (-.02, 1.05, 1.54), seed=2, scale=.8)], light="day", bed="flat"),
  "glue", LO([M("j", (.1, 0, .35), 180, "kneel", bow=True, mood="focus", reach=dict(r=[.28, .16, -.55], l=[-.18, .16, -.55], pose="flat")), M("c", (.5, 0, -2.6), 0, "kneel", bow=True, mood="focus", reach=dict(r=[.26, .16, -1.72], pose="flat"))], C([-2.2, 1.85, 1.7], [.15, .85, -.6], to=[-2.05, 1.75, 1.45], fov=56, on="j"), [P("flatraft", (.3, 0, -1.1), face=8)]),
  "steam", LO([M("m", (2.75, 0, .5), 90, "kneel", bow=True, mood="focus", reach=dict(r=[3.55, .98, .30], l=[3.55, .98, .74], pose="flat"))], C([2.55, 1.85, 2.15], [3.22, 1.15, .5], to=[2.6, 1.78, 1.95], fov=54, on="m"), [P("raincoat", (3.52, .72, .52), seed=3, scale=.75, rot=[0, -90, 0])])),
 ("If one *seam* opens out there, you *drown*.",
  LO([], C([.7, .62, .25], [.3, .10, -.7], to=[.55, .48, -.05], fov=42, on=[.3, .1, -.6]), [P("flatraft", (.3, 0, -1.1), face=8)]),
  "drown", BA([], C([0, 2.6, .5], [0, 0, -1.6], to=[0, 1.5, .1], fov=52, on=[0, 0, -1]))),
 ("You make *life* vests. You make *paddles*. And you make four *heads*, for four *beds*.",
  LO([M("c", (1.62, 0, -1.6), 90, "look_down", mood="focus", reach=dict(r=[2.36, 1.0, -1.42], pose="flat"))], C([2.75, 1.95, -.35], [2.42, 1.10, -1.6], to=[2.72, 1.88, -.50], fov=56, on=[2.55, .98, -1.6]), [P("vest", (2.55, .95, -1.6), rot=[-90, 0, 80], scale=1.1)]),
  "paddles", LO([], C([1.15, 2.35, 1.9], [.36, .05, .34], to=[1.0, 2.15, 1.65], fov=58, on=[.3, .05, .35]), [P("paddle", (.0, .06, .55), rot=[90, 0, 62]), P("paddle", (.35, .06, .15), rot=[90, 0, 84])]),
  "heads", EV([], C([.08, 1.50, 1.95], [0, 1.40, 0], to=[.03, 1.47, 1.82], fov=60, on=[0, 1.32, .1]), [P("dummyhead", (-.42, 1.335, -.02), person="morris", face=14), P("dummyhead", (-.14, 1.335, .08), person="john", face=5), P("dummyhead", (.14, 1.335, .05), person="clarence", face=-6), P("dummyhead", (.42, 1.335, -.05), person="west", face=-16)], showLamp=False, lamp=[-.7, 2.6, .9], I=7),
  "beds", EV([], C([-.30, 1.42, .62], [-.14, 1.34, .08], to=[-.02, 1.42, .58], fov=36, on=[-.14, 1.34, .1]), [P("dummyhead", (-.42, 1.335, -.02), person="morris", face=14), P("dummyhead", (-.14, 1.335, .08), person="john", face=5), P("dummyhead", (.14, 1.335, .05), person="clarence", face=-6), P("dummyhead", (.42, 1.335, -.05), person="west", face=-16)], showLamp=False, lamp=[-.7, 2.6, .9], I=7)),
 ("Then it's *tonight*. Nine thirty. The *lights* go out. You put the *head* on your pillow. You pull up the *blanket*. And you *go*.",
  CE([M("m", (.05, 0, .45), 0, moods=[[0, "neutral"], [.5, "determined"]])], C([.42, 2.18, 1.72], [.05, 2.12, .45], to=[.36, 2.18, 1.58], fov=38, on="m"), light="day", bed="flat"),
  "lights", BL([], C([-.9, 2.0, 6.2], [0, 4.0, -10], to=[-.8, 2.0, 5.2], fov=62, on=[0, 2, -4])),
  "head", CE([M("m", (.12, 0, 1.15), -90, tilt=.45, mood="focus", reach=dict(r=[-.50, 1.08, 1.52], l=[-.50, 1.08, 1.22], at=0, pose="flat"))], C([-.62, 1.98, -.55], [-.20, 1.48, 1.35], to=[-.60, 1.92, -.38], fov=60, on=[-.6, 1.1, 1.4]), bed="head", hole="open", warm=1.6),
  "blanket", CE([], C([-.05, 1.55, .35], [-.70, .92, 1.35], to=[-.12, 1.48, .52], fov=40, on=[-.72, .97, 1.4]), bed="head", hole="open", warm=1.2),
  "And", CE([M("m", (.42, 0, -.75), 180, "crawl", to=[.42, 0, -1.45])], C([-.10, 1.35, .95], [.42, .45, -1.5], to=[-.02, 1.25, .75], fov=48, on=[.42, .5, -1.4]), bed="head", hole="open", warm=1.0)),
 ("*John* is out. *Clarence* is out. But the fourth man *isn't*. His name is *Allen*.",
  SF([OUTC("j", 1.60, to=[1.0, 0, 0], mood="determined")], SCAM(), open=[0]),
  "Clarence", SF([OUTC("c", 1.60, z=0, to=[1.0, 0, 0], mood="determined")], C([-.32, .92, -.86], [.66, .62, 0], to=[-.30, .90, -.76], fov=58, on=[.6, .6, 0]), open=[0]),
  "isn't", SF([OUTC("w", 1.86, mood="pain")], C([-.50, .82, .70], [.75, .66, 0], to=[-.42, .80, .60], fov=42, on=[.75, .66, 0]), open=[0], tight=True),
  "Allen", CE([DIG("w", mood="fear")], DCAM(on="w"), hole="open", bed="flat", warm=1.4)),
 ("He used *cement* to keep his vent in place. And it got *hard*. The hole is too *small*. He's *stuck*.",
  CE([M("w", (.38, 0, -.95), 180, "kneel", bow=True, reach=dict(r=[.60, .78, -1.76], pose="flat"))], C([-.62, 1.40, -.90], [.28, .46, -1.66], to=[-.54, 1.34, -.98], fov=58, on=HO), [P("cement", (-.08, 0, -1.66), scale=1.0)], light="day", bed="flat", hole="dig"),
  "hard", SF([], C([-.05, .62, .42], [.78, .55, .02], to=[.05, .60, .34], fov=36, on=[.75, .56, .1]), open=[0], tight=True, cellI=24),
  "small", SF([OUTC("w", 1.72, mood="pain")], C([-.48, .78, -.60], [.75, .68, 0], to=[-.40, .76, -.52], fov=42, on=[.72, .66, 0]), open=[0], tight=True),
  "stuck", SF([OUTC("w", 1.60, moods=[[0, "pain"], [.4, "fear"]])], C([-.60, .74, .22], [.70, .73, 0], to=[-.48, .74, .16], fov=34, on="w"), open=[0], tight=True)),
 ("He's *digging* as fast as he can. And you hear *footsteps*.",
  CE([DIG("w", mood="fear")], DCAM(on="w", shake=.5), [SPO], hole="open", dust=True, bed="flat", warm=1.3),
  "And", SF([M("m", (.0, 0, .2), 0, moods=[[0, "determined"], [.35, "fear"]])], FACE("m", 0, .2, dx=-.2, fov=32), open=[0]),
  "footsteps", BL([M("g", (-1.9, 0, -2.6), 0, "walk", to=[-1.9, 0, -.6], mood="focus")], C([-1.2, .55, 1.6], [-1.9, 1.35, -1.6], to=[-1.25, .55, 1.9], fov=54, on=[-1.9, .6, -1.2]), flash=dict(at=[-1.6, 1.5, -1.2], **fr([-3, .9, 0], [-3, .8, 2.6], dur=1.6)))),
]
CR = lambda t0=.05, **k: dict(cap="crash", t0=t0, **k)
B3 = [
 ("The *guards* heard them escape. And *nobody* went to *look*.",
  RF([], C([-1.7, 1.5, 3.4], [.75, .62, 0], to=[-1.6, 1.35, 3.1], fov=50, on=[.9, .7, .2], shake=1.6), **CR(.02)),
  "heard", BL([M("g", (.2, 0, .3), 0, "look", turn=.001, tilt=-.55, mood="surprise")], C([-.25, 1.75, 1.55], [.2, 2.12, .3], to=[-.18, 1.75, 1.42], fov=40, on="g")),
  "And", RF([M("m", (1.4, 0, 2.2), 180, "crawl", mood="fear", to=[1.4, 0, 2.198]), M("j", (2.7, 0, 1.7), 180, "crawl", mood="fear", to=[2.7, 0, 1.698]), M("c", (.1, 0, 2.6), 180, "crawl", mood="fear", to=[.1, 0, 2.598])], C([1.15, .75, -1.05], [1.35, .50, 1.6], to=[1.2, .70, -.85], fov=56, on="m"), cap="off"),
  "look", BL([], C([-.6, 1.2, 5.0], [0, 3.4, -12], to=[-.55, 1.2, 4.4], fov=58, on=[0, 1.5, -4]))),
 ("But *first*, you have to *choose*. You can wait for *Allen*. Or you can *go*.",
  SF([M("m", (.0, 0, .2), 0, mood="sad", tilt=.2)], FACE("m", 0, .2, dx=.2), open=[0]),
  "Allen", SF([OUTC("w", 1.66, mood="fear")], C([-.35, 1.05, .85], [.72, .66, 0], to=[-.30, 1.0, .75], fov=40, on="w"), open=[0], tight=True),
  "go", SF([M("m", (.05, 0, .1), 180, "look", tilt=-.6)], UP(), open=[0])),
 ("You *go*.",
  SF([CL("m", .6, 1.6, 0, mood="determined")], C([.52, .75, 1.75], [-.15, 2.3, 0], to=[.50, 1.1, 1.7], fov=54, on="m"), open=[0])),
 ("*Thirty* feet up, along the *pipes*. The *raft* goes with you. Above you is the last *vent*, the one to the roof. You *push*.",
  SF([CL("m", 5.0, 6.2, -1, mood="determined"), CL("j", 2.4, 3.6, -.9), CL("c", .3, 1.4, -1.0)], C([.40, .8, 2.6], [-.12, 5.0, -1.2], to=[.38, 1.1, 2.4], fov=54, on=[-.1, 4, -1]), open=[0]),
  "raft", LO([M("j", (.1, 0, .6), 40, "idle", reach=dict(r=[-.12, 1.22, .98], l=[.56, 1.22, .58], pose="flat")), M("c", (-1.0, 0, -.2), 40, mood="focus")], C([1.6, 1.85, 2.9], [.0, 1.45, .5], to=[1.45, 1.85, 2.6], fov=52, on="j"), [P("raftroll", (.30, 1.36, .98), rot=[0, 32, 0], scale=.9)]),
  "vent", LO([M("m", (1.0, 0, 1.3), 180, "look", turn=.001, tilt=-.7, mood="determined")], C([1.75, .95, 2.35], [1.0, 3.6, 1.0], to=[1.70, 1.1, 2.2], fov=62, on=[1, 3.4, 1])),
  "push", LO([M("m", (1.0, 1.75, 1.05), 180, "idle", mood="pain", reach=dict(r=[.72, 4.42, 1.0], l=[1.28, 4.42, 1.0], pose="flat"))], C([1.95, 2.75, 2.15], [1.0, 3.95, 1.0], to=[1.90, 2.85, 2.05], fov=54, on="m"), cap=False)),
 ("It breaks *loose*. And it *crashes*.",
  RF([], C([1.6, 1.15, 2.3], [.1, .95, 0], to=[1.5, 1.1, 2.1], fov=46, on=[0, .95, 0]), cap="push"),
  "And", RF([], C([-1.5, 1.7, 3.0], [.85, .66, .1], to=[-1.35, 1.5, 2.7], fov=50, on=[1.0, .7, .2], shake=2.4), **CR(.18))),
 ("Down *below*, the guards *hear* it. They *stop*. They *listen*. You don't *move*. You don't even *breathe*.",
  BL([M("g", (.2, 0, -.6), 0, "walk", to=[.2, 0, .1])], C([1.0, 1.7, 3.2], [.1, 2.0, -.3], to=[.95, 1.7, 3.0], fov=46, on="g")),
  "stop", BL([M("g", (.2, 0, .3), 0, "look", turn=.001, tilt=-.5, mood="surprise")], C([-.3, 1.75, 1.6], [.2, 2.12, .3], to=[-.24, 1.75, 1.45], fov=38, on="g")),
  "listen", BL([M("g", (.2, 0, .3), 0, "look", turn=.9, tilt=-.2, mood="focus")], C([.75, 2.15, 1.25], [.2, 2.12, .3], to=[.70, 2.15, 1.15], fov=34, on="g")),
  "move", RF([M("m", (1.4, 0, 2.2), 180, "crawl", mood="fear", to=[1.4, 0, 2.198]), M("j", (2.7, 0, 1.7), 180, "crawl", mood="fear", to=[2.7, 0, 1.698]), M("c", (.1, 0, 2.6), 180, "crawl", mood="fear", to=[.1, 0, 2.598])], C([-1.6, 1.9, -.2], [1.4, .35, 2.1], to=[-1.45, 1.8, 0], fov=54, on="m"), cap="off"),
  "breathe", RF([M("m", (1.4, 0, 2.2), 180, "crawl", mood="fear", to=[1.4, 0, 2.198])], C([1.72, .42, .10], [1.4, .56, 1.30], to=[1.66, .42, .20], fov=40, on="m"), cap="off")),
 ("*One* second. *Two*. *Three*.",
  RF([M("m", (1.4, 0, 2.2), 180, "crawl", mood="fear", to=[1.4, 0, 2.198])], C([1.52, .46, .22], [1.4, .58, 1.30], to=[1.48, .46, .32], fov=32, on="m"), cap="off"),
  "Two", BL([M("g", (.2, 0, .3), 0, "look", turn=-.6, tilt=-.4, mood="focus")], C([.1, 2.18, 1.35], [.2, 2.12, .3], to=[.12, 2.18, 1.22], fov=32, on="g")),
  "Three", RF([M("j", (2.7, 0, 1.7), 180, "crawl", mood="fear", to=[2.7, 0, 1.698])], C([2.86, .46, -.30], [2.7, .58, .80], to=[2.80, .46, -.20], fov=34, on="j"), cap="off")),
 ("And *nobody* comes to look.",
  BL([M("g", (.6, 0, -1.2), 180, "walk", to=[.6, 0, -3.0])], C([-.6, 1.8, 2.6], [.5, 1.9, -3], to=[-.55, 1.8, 2.4], fov=48, on="g")),
  "comes", RF([M("m", (1.4, 0, 2.2), 180, "crawl", mood="relief", to=[1.4, 0, 2.198])], C([1.10, .50, .12], [1.4, .57, 1.30], to=[1.14, .50, .22], fov=36, on="m"), cap="off")),
 ("Now you're *outside*. For the first time in *years*, there's nothing *above* you. Except the *searchlight*.",
  KI(RF([M("m", (.6, 0, 2.4), 180, "crouch", mood="surprise")], C([1.9, 2.2, 7.4], [.2, 2.4, -8], to=[1.7, 2.1, 6.8], fov=58, on="m"), cap="off"), 1.2, 1),
  "years", KI(RF([M("m", (.6, 0, 1.4), 0, "crouch", mood="relief", tilt=-.4)], C([1.0, .95, 3.0], [.62, 1.38, 1.6], to=[.95, .95, 2.85], fov=38, on="m"), cap="off"), 2.2),
  "above", RF([M("m", (.6, 0, 1.4), 180, "look", turn=.001, tilt=-.5)], C([.9, .6, 3.6], [.4, 5.0, -8], to=[.85, .6, 3.4], fov=62, on="m"), cap="off"),
  "searchlight", RF([M("m", (.6, 0, 1.6), 200, "crouch", mood="fear")], C([2.2, 1.3, 5.6], [-3, 3.2, -8], to=[2.1, 1.3, 5.2], fov=58, on="m"), cap="off", beam=fr([-9, 0, -14], [3, 0, -1.5], dur=1.4))),
 ("You *run*, flat and low, over the roof. You *slide* down a pipe. *Fifty* feet. Then a *fence*, twelve feet high, with barbed *wire* on top. And then *another* one.",
  RF([M("m", (.4, 0, -3.0), 180, "run", to=[.2, 0, -8.5], mood="determined"), M("j", (1.3, 0, -.8), 180, "run", to=[1.0, 0, -6.4]), M("c", (-.6, 0, .6), 180, "run", to=[-.5, 0, -5.0])], C([-2.7, 1.1, 1.4], [.2, 1.3, -4.6], to=[-2.4, 1.1, -3.0], lookTo=[.2, 1.3, -9.4], fov=54, on="m"), cap="off", beam=fr([-12, 0, -20], [-7, 0, -4], dur=2.0)),
  "slide", OU([M("m", (0, 13.0, 1.02), 180, "climb", to=[0, 8.6, 1.02], mood="fear")], C([1.7, 15.4, 3.9], [0, 14.4, .8], to=[1.7, 11.0, 3.9], lookTo=[0, 10.0, .8], fov=50, on="m")),
  "Fifty", OU([M("m", (0, 9.0, 1.02), 180, "climb", to=[0, 5.0, 1.02]), M("j", (0, 14.5, 1.02), 180, "climb", to=[0, 11.0, 1.02])], C([2.8, .6, 5.2], [0, 10.5, .5], to=[2.6, .6, 4.9], fov=58, on=[0, 8, 1])),
  "fence", OU([M("m", (0, 1.0, 10.45), 0, "climb", to=[0, 2.3, 10.45], mood="determined"), M("j", (1.6, .3, 10.45), 0, "climb", to=[1.6, 1.4, 10.45])], C([2.6, 1.3, 14.2], [.4, 3.0, 10.8], to=[2.4, 1.5, 13.8], fov=54, on="m"), fence2=False),
  "wire", OU([M("m", (0, 2.9, 10.45), 0, "climb", to=[0, 3.4, 10.45], mood="pain")], C([1.1, 5.9, 12.6], [.0, 4.9, 10.9], to=[1.0, 5.8, 12.3], fov=46, on=[0, 5, 11.1]), fence2=False),
  "another", OU([M("c", (-.6, 1.2, 16.45), 0, "climb", to=[-.6, 2.2, 16.45]), M("m", (1.2, 0, 13.6), 0, "run", to=[1.2, 0, 15.6])], C([-1.9, 1.5, 11.7], [.2, 2.7, 16.6], to=[-1.7, 1.5, 12.0], fov=56, on="c"))),
 ("And *then*, the *water*.",
  SH([M("m", (.1, .28, 3.0), 180, "idle"), M("j", (-1.1, .28, 3.5), 175), M("c", (1.3, .28, 3.6), 185)], C([.5, 2.8, 9.2], [.1, 1.8, -8], to=[.4, 2.7, 8.6], fov=60, on="m"))),
 ("You're in the one *corner* where the lights and the towers can't *see* you. You blow up the *raft*, with a stolen *squeeze-box*, a tiny accordion. And every squeeze makes a *sound*.",
  SH([M("m", (.2, .28, 2.6), 160, "crouch", mood="focus"), M("j", (-1.2, .28, 3.0), 150, "crouch"), M("c", (1.5, .28, 3.1), 200, "crouch")], C([-3.6, 1.7, -2.4], [.6, 1.2, 4.0], to=[-3.3, 1.7, -2.0], fov=56, on="m")),
  "see", OU([], C([12.5, 1.6, 12.5], [22, 13.0, 26], to=[12.8, 1.7, 12.9], fov=52, on=[22, 13, 26]), beam=fr([-4, 0, 14], [6, 0, 7], dur=2.2), fence2=False),
  "raft", SH([M("m", (.15, .28, 3.05), 180, "kneel", mood="focus", bow=True, reach=dict(r=[.42, 1.02, 2.35], l=[-.14, 1.02, 2.35], pose="flat")), M("j", (-1.7, .28, 1.9), 90, "kneel", bow=True)], C([-3.0, 2.0, 5.2], [-.1, 1.0, 2.2], to=[-2.8, 1.9, 4.9], fov=54, on="m"), [P("squeezebox", (.14, 1.0, 2.33), pump=True, scale=1.15)], raft=dict(at=[0, 0, .2], ashore=True, y=.12, fill=[.05, .6], paddles=False, dur=2.5)),
  "squeeze-box", SH([M("m", (.15, .28, 3.05), 180, "kneel", mood="focus", bow=True, reach=dict(r=[.42, 1.02, 2.35], l=[-.14, 1.02, 2.35], pose="flat"))], C([.85, 1.55, 1.45], [.14, 1.10, 2.45], to=[.75, 1.5, 1.55], fov=42, on=[.14, 1.0, 2.4]), [P("squeezebox", (.14, 1.0, 2.33), pump=True, scale=1.15)], raft=dict(at=[0, 0, .2], ashore=True, y=.12, fill=[.6, .8], paddles=False)),
  "sound", SH([M("m", (.15, .28, 3.05), 180, "kneel", mood="fear", turn=.5, reach=dict(r=[.42, 1.02, 2.35], l=[-.14, 1.02, 2.35], pose="flat"))], C([.70, 2.0, 1.55], [.15, 1.86, 3.0], to=[.62, 1.98, 1.70], fov=36, on="m"), [P("squeezebox", (.14, 1.0, 2.33), pump=True, scale=1.15, speed=2.5)], raft=dict(at=[0, 0, .2], ashore=True, y=.12, fill=[.8, .9], paddles=False))),
 ("The water is *fifty-four* degrees. The *current* pulls toward the ocean. And your *boat* is made of raincoats.",
  SH([M("m", (0, -.62, -.6), 180, "idle", mood="pain")], C([1.5, .95, -2.6], [0, .9, -.6], to=[1.4, .95, -2.4], fov=48, on="m"), bare=True),
  "current", BA([], C([0, 1.1, 5], [-6, .5, -20], to=[-1.5, 1.0, 3.5], fov=52, on=[0, 0, -3]), turn=.5),
  "boat", SH([M("j", (1.9, .1, .4), -90, "kneel", bow=True), M("c", (-1.9, .1, .9), 90, "kneel", bow=True)], C([1.2, 2.7, 5.4], [0, .55, .3], to=[1.05, 2.5, 4.9], fov=58, on=[0, .4, .4]), raft=dict(at=[0, 0, .0], ashore=True, y=.02, paddles=False))),
 ("Back *inside*, Allen finally gets through his *hole*. He climbs all the way up to the *roof*. And there's *nobody* there.",
  SF([OUTC("w", 1.60, to=[1.0, 0, 0], mood="determined")], SCAM(), open=[0], tight=True),
  "climbs", SF([CL("w", 4.0, 5.2, 0, mood="determined")], C([.34, 2.75, 1.55], [-.14, 5.9, -.1], to=[.32, 3.1, 1.45], fov=56, on=[-.1, 5.4, 0]), open=[0]),
  "roof", RF([M("w", (0, -.95, .02), 0, "idle", moods=[[0, "determined"], [.5, "surprise"]])], C([1.1, 1.6, 2.5], [0, 1.15, 0], to=[1.0, 1.55, 2.25], fov=42, on="w"), cap="off"),
  "nobody", RF([M("w", (0, -.95, .02), 180, "look", turn=.7, mood="sad")], C([1.5, 2.6, 5.4], [0, 1.6, -8], to=[1.7, 3.2, 6.6], fov=56, on="w"), cap="off")),
 ("You *push* off. *Three* men, in the *dark*. And nobody ever *sees* you again.",
  SH(RIDE(mood="determined"), C([3.2, 1.7, 2.6], [0, .9, -3.0], to=[3.0, 1.6, 2.2], lookTo=[0, .8, -5.5], fov=50, on=[0, .8, -4]), raft=dict(at=[0, 0, -2.6], to=[0, 0, -5.4], y=-.55 + .55, dur=2.2)),
  "Three", BA(RIDE(mood="fear"), C([1.6, 1.9, -5.2], [0, 1.25, 0], to=[1.5, 1.85, -5.8], fov=50, on="m"), raft=dict(at=[0, 0, 0], to=[0, 0, -1.2], dur=2.2), island=[0, 0, 110], iface=0),
  "dark", BA(RIDE(), C([5, 3.2, 9], [0, .8, -4], to=[5.5, 3.8, 11], fov=50, on=[0, .8, -3]), raft=dict(at=[0, 0, 0], to=[0, 0, -4], dur=2.2)),
  "sees", BA(RIDE(), C([0, 9, 26], [0, 0, -14], to=[0, 13, 34], fov=46, on=[0, 0, -12]), raft=dict(at=[0, 0, -10], to=[0, 0, -16], dur=2.8))),
]
ENV = lambda **k: P("envelope", (0, 1.125, .1), **k); LET = P("letter", (.05, 1.13, .1), face=4)
LCAM = lambda a, b, **k: C(a, b, **k)
SIG = [.12, 1.13, .44]
SOL = lambda n, x, z, **k: M("g", (x, .28, z), 180, "walk", id="g%d" % n, to=[x, .28, z - 1.7], **k)
B4 = [
 ("They *escaped* Alcatraz. Fifty-one years *later*, the police get a *letter*.",
  EV([], C([.75, 1.75, 1.05], [0, 1.15, .1], to=[.55, 1.62, .85], fov=42, on=[0, 1.14, .1]), [ENV(drop=True, turn=.12)]),
  "Alcatraz", RO(RK([110, 40, 140], [96, 34, 124]), a0=1.2),
  "later", EV([M("a", (0, 0, -1.42), 0, "look_down", mood="focus", reach=dict(r=[-.27, 1.17, -.60], l=[.27, 1.17, -.60], pose="flat"))], C([.55, 2.25, .95], [0, 1.50, -.85], to=[.44, 2.15, .75], fov=52, on=[0, 1.3, -.7]), [P("envelope", (0, 1.125, -.55), face=4)]),
  "letter", EV([], C([.09, 2.38, .62], [.05, 1.12, .12], to=[.08, 2.22, .56], fov=52, on=[.05, 1.13, .15]), [LET])),
 ("But first, that *morning*. Seven *o'clock*. The *head* hits the floor. And the guard sees three *empty* beds.",
  BL([M("g", (-2.0, 0, -1.6), 0, "walk", to=[-2.0, 0, .2])], C([.4, 2.0, 4.6], [-1.6, 1.9, -2], to=[.3, 2.0, 4.1], fov=54, on="g"), light="day"),
  "head", CE([GR(z=2.20, mood="surprise", **WAKE)], C([.85, .60, -.05], [.0, .45, 1.40], to=[.82, .42, .05], lookTo=[.25, .20, 1.28], fov=52, on=[.1, .25, 1.35]), bed="roll", t0=-.05, light="day", hole="gap", faceTo=[.80, .5, .10]),
  "guard", KI(CE([GR(x=.01, z=2.5, mood="fear")], C([.15, 1.95, 1.15], [-.1, 2.12, 2.5], to=[.12, 1.95, 1.25], fov=38, on="g"), bed="floor", light="day", hole="gap"), 1.6, -1),
  "empty", CE([], C([.55, 1.75, 1.62], [-.35, .75, .2], to=[.42, 1.66, 1.35], fov=60, on=[-.6, .8, .6]), bed="empty", light="day", hole="gap")),
 ("The whole *island* goes crazy. *Sirens*. *Boats*. *Helicopters*. *Soldiers* search the island across the water, step by *step*.",
  RO(RK([-90, 30, 120], [-74, 26, 104]), time="day"),
  "Sirens", BL([M("g", (.9, 0, -4.5), 0, "run", to=[.9, 0, -.8], mood="determined"), M("g", (-.8, 0, -6), 0, "run", id="g2", to=[-.8, 0, -2.2], mood="determined")], C([.2, 1.3, 3.0], [0, 1.9, -3], to=[.2, 1.3, 3.2], fov=54, on="g"), light="day", siren=True),
  "Boats", BA([], C([6, 2.4, 13], [0, 1.6, 0], to=[5, 2.2, 11], fov=48, on=[0, 1.6, 0]), [P("cutter", (0, .1, -2), to=[0, .1, 1.6], face=0)], time="day", island=[-14, 0, -120], hills=True),
  "Helicopters", BA([], C([4.5, 2.2, 12], [0, 6.0, 0], to=[4.0, 2.2, 11], fov=52, on=[0, 6, 0]), [P("chopper", (1.5, 4.4, -5), to=[-1.0, 4.2, 2.0], face=-15)], time="day", island=[-10, 0, -130]),
  "Soldiers", SH([SOL(1, -2.4, 4.6), SOL(2, -.8, 4.0), SOL(3, .8, 4.5), SOL(4, 2.4, 4.1)], C([.9, 1.5, -1.6], [0, 1.7, 3.6], to=[.8, 1.5, -1.9], fov=58, on="g2"), time="day", bare=True),
  "step", SH([SOL(1, -.4, 3.6)], C([.7, .75, .2], [-.4, .8, 2.6], to=[.65, .72, .0], fov=50, on=[-.4, .7, 2.6]), time="day", bare=True)),
 ("They find a *paddle*. They find a *packet*, wrapped tight against the water. *Names* and *photos*, from the family of the two brothers. The kind of thing you would never leave *behind*.",
  BA([], C([1.2, 2.3, 2.6], [0, .1, 0], to=[1.05, 2.1, 2.3], fov=54, on=[0, .1, 0]), time="day", paddle=True, island=[10, 0, -150]),
  "packet", EV([], C([.62, 2.0, 1.15], [0, 1.18, .06], to=[.50, 1.88, .98], fov=50, on=[0, 1.16, .05]), [P("packet", (0, 1.125, .05), face=18, scale=1.5)]),
  "Names", EV([], C([.0, 2.45, 1.05], [-.05, 1.13, .16], to=[-.03, 2.3, .92], fov=58, on=[-.1, 1.13, .25]), [P("packet", (.10, 1.125, -.10), face=8, scale=1.25, open=True)]),
  "brothers", EV([], C([-.30, 1.78, .78], [-.18, 1.13, .34], to=[-.27, 1.70, .70], fov=50, on=[-.18, 1.13, .34]), [P("packet", (.10, 1.125, -.10), face=8, scale=1.25, open=True)]),
  "behind", KI(EV([M("a", (0, 0, -1.42), 0, "idle", mood="confused")], C([.42, 2.2, .25], [0, 2.10, -1.40], to=[.36, 2.18, .10], fov=38, on="a"), [P("packet", (.10, 1.125, -.10), face=8, scale=1.25, open=True)]), 1.8, 1)),
 ("Then they find a life *vest*. And then *another* one. Still tied *shut*. With *nobody* in it.",
  BA([], C([2.2, 1.5, 3.2], [0, .2, 0], to=[1.9, 1.35, 2.8], fov=46, on=[0, .1, 0]), time="day", vest=True, island=[10, 0, -150]),
  "another", SH([M("g", (.9, .28, 3.9), 180, "kneel", bow=True, mood="focus")], C([-1.3, 1.5, 1.1], [.4, .7, 3.3], to=[-1.1, 1.4, 1.3], fov=50, on="g"), [P("vest", (.35, .42, 2.95), rot=[-78, 0, 25], scale=1.2)], time="day", bare=True),
  "shut", EV([], C([.20, 2.15, 1.0], [0, 1.22, .05], to=[.15, 2.0, .86], fov=52, on=[0, 1.2, .05]), [P("vest", (0, 1.22, .05), rot=[-90, 0, 8], scale=1.4)]),
  "nobody", BA([], C([.9, .75, 1.5], [0, .2, 0], to=[1.3, 1.3, 2.4], fov=44, on=[0, .1, 0]), time="day", vest=True, island=[10, 0, -150])),
 ("But no *raft*, and no stolen *car*, that anyone can prove. And no *bodies*. Not *one*. Not *ever*.",
  SH([], C([1.8, 1.7, 5.4], [-.5, .3, -6], to=[1.4, 1.6, 4.8], fov=54, on=[0, 0, 0]), time="day", bare=True),
  "car", EV([M("a", (-.15, 0, -1.9), 160, "look", turn=.3)], C([.95, 2.15, .25], [-.3, 2.62, -3.0], to=[.85, 2.15, .10], fov=45, on="a"), [P("folder", (.7, 1.12, .1), face=-14)]),
  "bodies", BA([], C([0, 7, 10], [0, 0, -8], to=[0, 6, 7], fov=52, on=[0, 0, -6]), time="day", hills=True),
  "ever", RO(C([-150, 12, 150], [0, 12, 0], to=[-164, 14, 164], fov=40, on=[0, 12, 0]), time="day")),
 ("For seventeen *years*, the FBI looks for you. Then they *close* the case. They say you *drowned*.",
  EV([M("a", (0, 0, -1.42), 0, "look_down", mood="focus", reach=dict(r=[-.26, 1.19, -.66], l=[.30, 1.19, -.60], pose="flat"))], C([.85, 2.45, 1.45], [0, 1.6, -.9], to=[.75, 2.38, 1.25], fov=54, on="a"), [P("folder", (.0, 1.12, -.36), face=4), P("folder", (.95, 1.12, -.2), face=-18), P("packet", (-1.0, 1.125, .2), face=30)]),
  "close", EV([], C([.20, 2.75, 1.05], [.02, 1.12, .06], to=[.14, 2.5, .90], fov=56, on=[0, 1.15, .1]), [P("folder", (0, 1.12, .05), text="CASE|CLOSED", face=4)]),
  "drowned", BA([], C([0, 2.4, .6], [0, 0, -1.8], to=[0, 1.2, .2], fov=54, on=[0, 0, -1]))),
 ("But another team never stops *looking*. And then, in twenty *thirteen*, there's that *letter*. It's *signed*: John Anglin. And it *says*: \"Yes, we all *made* it that night, but barely.\"",
  EV([M("a", (-.15, 0, -2.0), 170, "look", turn=-.4)], C([.85, 2.2, .30], [-.35, 2.72, -3.1], to=[.72, 2.2, .10], fov=45, on="a"), [P("folder", (.7, 1.12, .1), face=-14)]),
  "thirteen", EV([], C([.22, 1.95, .95], [.02, 1.14, .08], to=[.18, 1.85, .84], fov=50, on=[.05, 1.14, .05]), [ENV(face=5)]),
  "letter", EV([], C([.10, 2.40, .72], [.05, 1.12, .12], to=[.09, 2.28, .64], fov=52, on=[.05, 1.13, .15]), [LET]),
  "signed", EV([], C([.24, 1.68, .84], [.22, 1.13, .42], to=[.23, 1.62, .78], fov=56, on=SIG), [LET]),
  "says", EV([], C([.08, 2.02, .36], [.07, 1.13, .0], to=[.08, 1.92, .32], fov=56, on=[.03, 1.13, .0]), [LET])),
 ("The FBI *tests* it. The *handwriting*. The *fingerprints*. The DNA. The result: *inconclusive*. The agents on the case don't *believe* it.",
  EV([M("a", (0, 0, -1.42), 0, "look_down", mood="focus", reach=dict(r=[-.32, 1.17, -.62], l=[.34, 1.17, -.62], pose="flat"))], C([-.55, 2.25, .85], [0, 1.6, -.95], to=[-.46, 2.2, .68], fov=50, on="a"), [P("letter", (.02, 1.13, -.52), face=184)]),
  "handwriting", EV([], C([.30, 1.36, .52], [.0, 1.13, .02], to=[.12, 1.36, .50], fov=36, on=[0, 1.13, .02]), [LET]),
  "fingerprints", EV([M("a", (0, 0, -1.42), 0, "look_down", reach=dict(r=[-.08, 1.17, -.50], pose="point"))], C([.42, 1.72, .22], [-.04, 1.18, -.50], to=[.36, 1.66, .14], fov=46, on=[-.05, 1.16, -.5]), [P("letter", (.02, 1.13, -.45), face=4)]),
  "inconclusive", EV([], C([.20, 2.75, 1.05], [.02, 1.12, .06], to=[.15, 2.58, .95], fov=56, on=[0, 1.15, .1]), [P("folder", (0, 1.12, .05), text="INCON-|CLUSIVE", face=-5)]),
  "believe", KI(EV([M("a", (0, 0, -1.42), 0, "idle", mood="confused")], C([.35, 2.22, -.30], [0, 2.12, -1.5], to=[.30, 2.20, -.42], fov=36, on="a"), [LET]), 1.8, 1)),
 ("Maybe it's a *joke*. Maybe the *ocean* took all three of you that night. Or maybe three old *men* died in their own beds, under different *names*.",
  EV([], C([.55, 1.55, .55], [.05, 1.13, .10], to=[.45, 1.50, .50], fov=38, on=[.05, 1.13, .12]), [LET]),
  "ocean", BA([], C([1.6, 1.6, 4.2], [0, .3, 0], to=[1.9, 2.0, 5.2], fov=50, on=[0, .3, 0]), raft=dict(at=[0, 0, 0], paddles=False), beam=None),
  "men", BA(RIDE(mood="relief"), C([1.5, 1.95, -4.9], [0, 1.3, -.4], to=[1.4, 1.9, -5.2], fov=46, on="m"), raft=dict(at=[0, 0, 0], to=[0, 0, -.8], dur=2.2), island=[0, 0, 130]),
  "names", RO(C([0, 24, 210], [0, 16, 0], to=[0, 28, 236], fov=40, on=[0, 12, 0]))),
 ("Not one of you was *ever* found. So, what do *you* think? Did they *make* it?",
  CE([], C([.55, 1.75, 1.62], [-.35, .75, .2], to=[.46, 1.70, 1.45], fov=60, on=[-.6, .8, .6]), bed="empty", hole="gap", warm=.5),
  "So", EV([], C([-.40, 1.44, .90], [0, 1.34, .05], to=[-.24, 1.43, .80], fov=34, on=[0, 1.34, .1]), [P("dummyhead", (0, 1.335, .05), person="morris", face=-12)], showLamp=False, lamp=[.6, 2.4, .9], I=6),
  "Did", BA(RIDE(), C([0, 3.0, 13], [0, .9, -6], to=[0, 3.4, 15], fov=44, on=[0, .8, -5]), raft=dict(at=[0, 0, -4], to=[0, 0, -7], dur=2.6))),
]
SFX = {
 1: {0: [["keys", .0], ["whoosh", "@And", .0], ["impact", "@falls", -.1], ["boom", "@off", .0]], 1: [["heartbeat", "@painted", 0], ["boom", "@gone", 0], ["foghorn", "@escaped", .1]], 2: [["clang", "@Morris", .1, .35], ["clang", "@prisons", .3, .4]], 3: [["foghorn", .1], ["whoosh", "@towers", 0]], 4: [["whoosh", "@vent", 0], ["heartbeat", "@spoon", 0]], 5: [["scrape", .1], ["scrape", "@night", .2], ["scrape", "@brothers", .1], ["scrape", "@Clarence", .1], ["heartbeat", "@man", .1]], 6: [["scrape", .1], ["switch", "@drill", .2], ["drill", "@works", -.1], ["heartbeat", "@loud", .1]], 7: [["accordion", "@accordion", -.1], ["drill", "@drill", .0, .16]], 8: [["leaves", .2], ["step", "@guard", .1, .35], ["step", "@guard", .7, .35], ["heartbeat", "@single", .1]], 9: [["impact", "@gives", 0, .6], ["boom", "@dark", 0], ["heartbeat", "@behind", .1], ["keys", "@keys", -.15], ["heartbeat", "@keys", .5]]},
 2: {0: [["scrape", .0], ["boom", "@fourth", 0], ["heartbeat", "@got", .1]], 1: [["heartbeat", .1], ["heartbeat", "@move", .2], ["step", "@guard", 0, .35], ["step", "@guard", .55, .35], ["keys", "@guard", .3, .25]], 2: [["creak", "@climb", .1, .25], ["whoosh", "@up", 0], ["step", "@heads", .1, .2]], 3: [["leaves", "@works", .1], ["heartbeat", "@periscope", .1]], 4: [["foghorn", "@building", 0], ["boom", "@water", 0]], 5: [["leaves", "@raincoats", 0], ["leaves", "@glue", .1], ["burn", "@steam", .1, .2]], 6: [["heartbeat", .1], ["splash", "@drown", .1], ["boom", "@drown", .1]], 7: [["leaves", .2], ["boom", "@heads", 0]], 8: [["clang", "@lights", .0, .5], ["powerdown", "@lights", .1, .25], ["heartbeat", "@And", .1]], 9: [["whoosh", .2], ["whoosh", "@Clarence", .1], ["scrape", "@isn't", 0]], 10: [["scrape", "@hard", .1], ["boom", "@stuck", 0]], 11: [["scrape", .0], ["scrape", .7], ["heartbeat", "@And", .1], ["step", "@footsteps", -.1, .5], ["step", "@footsteps", .4, .5], ["step", "@footsteps", .9, .5]]},
 3: {0: [["clang", .02], ["boom", "@heard", 0], ["heartbeat", "@And", .1]], 1: [["heartbeat", .3], ["scrape", "@Allen", 0]], 2: [["whoosh", .1]], 3: [["creak", .2, .25], ["creak", "@vent", .1, .3], ["creak", "@push", .0]], 4: [["creak", .1], ["clang", "@And", .28], ["boom", "@And", .3]], 5: [["step", .2, .35], ["heartbeat", "@stop", .1], ["heartbeat", "@move", .1], ["breath", "@breathe", -.1, .35]], 6: [["heartbeat", .0], ["heartbeat", "@Two", .0], ["heartbeat", "@Three", .0]], 7: [["breath", "@comes", -.6, .5]], 8: [["foghorn", .3], ["whoosh", "@searchlight", 0]], 9: [["step", .0, .4], ["step", .25, .4], ["step", .5, .4], ["whoosh", "@slide", 0], ["creak", "@fence", .1], ["rip", "@wire", .1, .3]], 10: [["splash", "@water", .0]], 11: [["whoosh", "@see", 0], ["squeeze", "@raft", .1], ["squeeze", "@squeeze-box", .1], ["squeeze", "@sound", .1], ["heartbeat", "@sound", .3]], 12: [["splash", .1], ["foghorn", "@current", .2]], 13: [["scrape", .1], ["creak", "@climbs", .1, .3], ["boom", "@nobody", 0]], 14: [["splash", "@push", .1], ["splash", "@Three", .5, .3], ["foghorn", "@sees", .2]]},
 4: {0: [["impact", .26, .5], ["foghorn", "@Alcatraz", 0], ["paper", "@later", .2], ["boom", "@letter", 0]], 1: [["keys", .2], ["impact", "@head", .5], ["boom", "@guard", 0], ["heartbeat", "@empty", .1]], 2: [["siren", .1], ["siren", "@Sirens", .2], ["engine", "@Boats", 0, .3], ["chopper", "@Helicopters", -.1], ["step", "@Soldiers", .2, .4]], 3: [["splash", .1, .3], ["leaves", "@packet", .1], ["leaves", "@Names", .1], ["heartbeat", "@behind", .1]], 4: [["splash", .1, .3], ["whoosh", "@another", 0], ["boom", "@nobody", 0]], 5: [["heartbeat", "@bodies", .1], ["foghorn", "@ever", 0]], 6: [["leaves", .3], ["impact", "@close", .0, .6], ["splash", "@drowned", 0]], 7: [["paper", "@thirteen", .1], ["heartbeat", "@signed", .1], ["boom", "@says", .0]], 8: [["leaves", .1], ["impact", "@inconclusive", 0, .6]], 9: [["splash", "@ocean", .1, .4], ["foghorn", "@names", 0]], 10: [["heartbeat", .1], ["heartbeat", "@So", .2], ["foghorn", "@Did", .1]]},
}
json.dump({str(p): {str(b): {"sfx": x} for b, x in q.items()} for p, q in SFX.items()}, open(os.path.join(H, "sfx.json"), "w"), indent=1)
NS = 0; hash_ = lambda q: sum(map(ord, q))
parts, allb = [], []
for B, hook, end in [(B1, "HIS HEAD FELL OFF.", None), (B2, "THE 4TH MAN\\NNEVER GOT OUT.", None), (B3, "THE GUARDS\\NHEARD IT.", None), (B4, "THEN A LETTER\\NCAME.", "DID THEY\\NMAKE IT?")]:
    bs = []
    for b in B:
        W = b[0]
        for ch in '*.,":?': W = W.replace(ch, " ")
        for w in b[2::2]: 
            if w not in W.split(): print("MISSING", w, "|", b[0])
        pos = [W.split().index(w) for w in b[2::2] if w in W.split()]; ok = pos == sorted(pos) and len(set(pos)) == len(pos) and (not pos or pos[0] > 0); ok or print("ORDER", pos, b[2::2], b[0])
        bs.append(cp(dict(text=b[0], s3d=b[1], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
    for b in bs:
        for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
            for q in s.get("props", []): q.setdefault("solid", False)
            for k in ("bay",):
                if k in s: s[k] = {a: v for a, v in s[k].items() if v is not None}
            s["quality"] = os.environ.get("QUALITY", "cinematic")
            NS += 1
            for c in s["cast"]: c["blinkAt"] = round(NS * 1.618 % 2.7 + (hash_(c["id"]) % 9) * .3, 2)      # every shot starts at 0 s: without this the same man blinks at the same moment of every shot
    parts.append(dict(tt_hook=hook, tt2=dict(hook=hook, tag="BASED ON A TRUE STORY", beats=[]), beats=bs, **({"end_card": end} if end else {}))); allb += bs
for p, q in SFX.items():
    for b, L in q.items():
        W = parts[p - 1]["beats"][b]["text"]
        for ch in '*.,":?': W = W.replace(ch, " ")
        for x in L: isinstance(x[1], str) and x[1][1:] not in W.split() and print("SFX", p, b, x)
bad = check(allb); print("\n".join(bad) or "continuity ok")
ep = dict(episode=6, title="Alcatraz", series=dict(name="TRUE STORY", label="ALCATRAZ · 1962", file="True_Story_06_Alcatraz"), parts=parts,
    youtube=dict(title="A Guard Wakes Up a Prisoner. And His Head Falls Off | True Story: Alcatraz (1962)",
        description="June 11, 1962. Frank Morris and the brothers John and Clarence Anglin leave Alcatraz with spoons, fake heads and a raft made of raincoats. A fourth man never gets out of his cell. And fifty-one years later, the police get a letter.\n\nDid they make it? Tell me in the comments 👇\n\nTRUE STORIES on WhatDoYouDoNow: every episode a different real story from the past, told in the second person. You are the one it happens to.\n\nA new true story is coming. Subscribe so you don't miss it.\n\nBased on a true story. Some scenes are dramatised. Facts: FBI, National Park Service, American Heritage, CBS News.\n\n#truestory #alcatraz #history",
        tags=["alcatraz", "alcatraz escape", "frank morris", "anglin brothers", "prison escape", "escape from alcatraz", "1962", "unsolved mystery", "true crime", "animated history", "true story", "whatdoyoudonow"],
        thumb=dict(part=1, beat=1, t=.6, text="HIS HEAD FELL OFF")))
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1)
n = 0
for i, p in enumerate(parts): k = sum(1 + len(b.get("cuts", [])) for b in p["beats"]); n += k; print("part", i + 1, sum(len(b["text"].split()) for b in p["beats"]), "words", k, "shots")
print(n, "shots")
