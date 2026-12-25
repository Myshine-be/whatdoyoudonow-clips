"""TRUE STORY #4 - Juliane Koepcke, LONG VERSION: one story, 4 parts (script approved by Mo 25/12/2026 16:49). Facts: research.md, text: script_long.md
Respect: she is alive, her mother died. No bodies, no faces of victims, no gore, no invented quotes; day 4 shows only the seats from behind (Mo's yes)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "engine")); from continuity import Track, check
cp = lambda x: json.loads(json.dumps(x)); P = lambda type, at=(0, 0, 0), **k: dict(type=type, at=list(at), **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None, **k): return {**{q: v for q, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on)]).items() if v is not None}, **k}
D = lambda preset, side=None, on="j", **k: dict(preset=preset, on=on, **({} if side is None else dict(side=side)), **k)
def J(act="idle", at=(0, 0, 0), f=0, **k): return dict(kind="lord_z", person="juliane", id="j", at=list(at), face=f, act=act, scale=.92, show="n", **k)   # state (dirt, one shoe) comes from Track
def MOM(at, f=0, act="sit", id="mom", **k): return dict(kind="lord_z", person="maria", id=id, at=list(at), face=f, act=act, scale=.95, show="n", **k)
def MAN(id, at, f=None, act="walk", shirt=None, person=None, **k): return dict(kind="lord_z", person=person or id, state={**(dict(cloth=dict(color=shirt), trim=shirt) if shirt else {}), **k.pop("state", {})}, id=id, at=list(at), act=act, show="n", **({} if f is None else dict(face=f)), **k)
SIT = dict(seat=False, upright=True)
def S(cast, cam, props=(), time="day", look=None, sun=(30, 44, 58), flash=False, **j):
    x = {q: j.pop(q) for q in ("rain", "wind") if q in j}; r = dict(set="jungle", time=time, look={"dof": .5, "water": dict(deep="#45462a", clear=.95), **(look or {})}, cast=cast if isinstance(cast, list) else [cast], props=list(props), cam=cam, sun=list(sun), jungle=j, **x)
    if flash: r["flashback"] = True; r["look"].update(sat=.72, vignette=.55, tint=.30)
    return r
def FALL(cast, cam, props=(), look=None, **f): return dict(set="freefall", time="day", look={"dof": .15, "particles": "none", **(look or {})}, cast=cast, props=list(props), cam=cam, fall=f)
def STORM(cam, **s): return dict(set="storm", time="day", look={"dof": .1, "particles": "none"}, cast=[], props=[], cam=cam, storm=s)
def CAB(cast, cam, **c): return dict(set="cabin", time="day", look={"dof": .4, "particles": "none"}, cast=cast, props=[], cam=cam, cabin=c)
ROW = P("seat_row", (0, 0, 0), belt=1); FELL = lambda **k: J("sit", (0, 0, -.05), 0, state=dict(hairUp=True), **{**dict(mood="scream", grip=True, tilt=-.2), **SIT, **k})
W, N2 = (1.86, 0, -.52), (1.28, 0, -.52)
PAX = [MAN("p%d" % i, (x, 0, z), 0, "sit", shirt=s, person=q, **SIT) for i, (x, z, s, q) in enumerate([(-.7, -.52, "#8a4a3a", "m2"), (.7, -1.8, "#c9b98a", "m3"), (1.86, -1.8, "#6a7a4a", "m1")])]
JW = lambda f=-6, **k: J("sit", W, f, **SIT, **k); MW = lambda f=0, **k: MOM(N2, f, **SIT, **k)
STR = dict(x=0, w=2.4, winding=1.1); TINY = dict(x=0, w=1.2, winding=.7); RIV = dict(x=9.5, w=12, winding=.7); WIDE = dict(x=0, w=9, winding=.7)
WRECK = [P("seat_row", (.2, .28, -1.2), rot=[-38, 24, 14]), P("log", (-3.2, .1, -3.4), l=3.4)]
STUCK = [P("seat_row", (0, -.52, -.7), rot=[24, 0, 7]), P("vulture", (-1.5, 0, .3), face=40), P("vulture", (1.7, 0, -.2), face=-60, seed=4)]   # half buried, seen from behind
SW = dict(muscles=dict(blinkR=.86, slitR=.9)); SWT = lambda **k: {**k, "muscles": dict(blinkR=.5, slitR=.6)}   # right eye swollen shut, better after some days
WND = lambda **k: [dict(j="rSh", p=[-.043, -.188, .012], rot=[0, -1.25, 0], r=.030, hole=True, dry=True, curve=.04, seed=5, **k)]
ARM = lambda **k: C([-0.506, 1.667, 1.038], [-0.066, 1.487, 0.238], to=[-0.316, 1.587, 0.738], fov=26, on=[-0.066, 1.487, 0.238], **k)
HUTJ = (-.9, .74, -1.2); HUT = [P("hut", (0, 0, -1.6)), P("fuel_barrel", (.75, .74, -1.9)), P("outboard", (.05, .75, -2.2), face=60, scale=.9)]
PATH = [[0, 1, 1.1], [.1, -1, 1.1], [.2, -3, 1.1], [.2, -5, 1.1], [-.1, -7, 1.1], [-.4, -9, 1.1], [-.3, -11, 1.1], [-.2, -13, 1.1]]
HJ = dict(clear=4.6, keep=[[3, -4, 2.2]])
BOAT = [P("boat_z", (5.3, -.1, -1.0), face=8), P("outboard", (5.62, -.12, 1.55), face=188, scale=.8)]
SKY = C([0, 1.7, 0], [.4, 14, -5], to=[0, 1.7, .1], fov=52, on=[.4, 14, -5], hand=.5, frame=3)
B1 = [
 ("You *fall* out of a plane. Two *miles* up. Still *strapped* to your seat.",
  FALL([FELL()], C([.8, 2.4, 3.0], [0, 1.0, .1], to=[-.4, 2.6, 2.4], fov=56, on="j"), [ROW], **{"from": 190, "to": 165}, spin=.7, clouds=.3),
  "Two", FALL([FELL()], C([2.6, 7.6, 3.4], [.2, -1.2, .3], to=[1.4, 9.6, 2.6], fov=66, on="j"), [ROW], **{"from": 260, "to": 215}, spin=.9, clouds=.2),
  "strapped", FALL([FELL()], C([.75, 1.35, 1.75], [0, .72, .15], to=[.6, 1.3, 1.5], fov=44, on=[0, .8, .3]), [ROW], **{"from": 170, "to": 155}, spin=1.1, clouds=.3)),
 ("There's no *engine*. No *screaming*. Just *wind*. And under you, the jungle is *spinning*.",
  FALL([FELL(mood="fear")], C([.55, 1.9, 1.75], [0, 1.72, .0], to=[.4, 1.85, 1.45], fov=30, on="j", hand=1.6, frame=.9), [ROW], **{"from": 240, "to": 220}, spin=.8, clouds=.3),
  "Just", FALL([FELL(mood="fear")], C([-2.2, 1.6, .9], [0, 1.6, .0], to=[-1.9, 1.5, 1.3], fov=40, on="j", hand=1.2, frame=1.5), [ROW], **{"from": 215, "to": 190}, spin=1.0, clouds=.5),
  "jungle", FALL([FELL(mood="fear")], C([.2, 6.2, -.7], [0, -20, .4], to=[.2, 7.2, -.7], fov=58, on="j"), [ROW], **{"from": 150, "to": 110}, spin=1.9, clouds=.15)),
 ("One minute *ago*, you were flying *home* for Christmas.",
  STORM(C([26, 7, 38], [0, 0, 0], to=[21, 6, 34], fov=46, on=[0, 0, 0]), hit=99),
  "home", CAB([JW(mood="smile", turn=.35), MW(8, mood="smile", turn=.4)] + PAX[1:], C([1.35, 1.8, 1.5], [1.74, 1.50, -.5], to=[1.42, 1.78, 1.2], fov=38, on="j"), flash=[9])),
 ("It's December twenty-fourth, nineteen seventy-*one*. You're *Juliane Koepcke*. You're *seventeen*. And your *mom* is in the seat next to you.",
  dict(set="map", time="day", yt_cam=C([0, 7.0, 2.3], [0, 0, -.35], to=[0, 6.4, 2.1], fov=40, on=[0, 0, -.35]), look={"dof": .2, "particles": "none"}, cast=[], props=[], cam=C([0, 9.8, 3.25], [0, 0, .1], to=[0, 9.0, 3.0], fov=40, on=[0, 0, .1]), map=dict(view=[-75.3, -11.0, 13], country="Peru", hills=[[[[-79.0, -5.6], [-78.0, -8.4], [-76.6, -10.4], [-75.4, -12.6], [-73.6, -14.4], [-71.4, -15.6]], 95]], woods=[[-77.6, -7.2, -73.0, -2.5, 60], [-74.6, -11.6, -69.5, -7.2, 95], [-72.6, -13.2, -69.2, -11.4, 34]], seas=[dict(n="PACIFIC|OCEAN", at=[-77.7, -14.5], s=40)], places=[dict(n="LIMA", at=[-77.04, -12.05], t=.2, big=True, side="b"), dict(n="PUCALLPA", at=[-74.53, -8.38], t=1.9, big=True, side="t")], lands=[dict(n="PERU", at=[-73.7, -12.1], s=66)], route=dict(pts=[[-77.04, -12.05], [-75.9, -10.6], [-74.53, -8.38]], t0=.6, t1=2.4))),
  "Juliane", CAB([JW(mood="smile", gaze=[-.1, 0]), MW()], C([1.35, 1.8, 1.35], [1.82, 1.53, -.5], to=[1.42, 1.78, 1.05], fov=36, on="j"), flash=[9]),
  "mom", CAB([JW(-10, mood="smile", turn=-.5), MW(8, turn=.45, mood="smile", talk=True)] + PAX[1:], C([1.05, 1.8, 2.15], [1.55, 1.25, -.5], to=[1.2, 1.75, 1.75], fov=40, on="mom"), flash=[9])),
 ("Then the sky goes *black*. *Bags* fall from the racks. *Presents* fly through the cabin. People start to *cry*.",
  CAB([JW(-6, turn=-.75, mood="surprise"), MW()], C([.95, 1.78, .75], [1.95, 1.48, -.62], to=[1.1, 1.75, .55], fov=38, on="j", hand=.8, frame=1.5), flash=[.3, 1.1], dark=.45),
  "Bags", CAB([JW(mood="fear", grip=True), MW(mood="fear", grip=True)] + PAX, C([-.25, 2.1, 2.6], [.35, 1.6, -3], to=[-.2, 2.0, 2.2], fov=62, on=[0, 1.6, -2], shake=1.2), flash=[.3], dark=.35, chaos=0, spread=.5),
  "Presents", CAB([JW(mood="fear", grip=True), MW(mood="fear", grip=True)] + PAX, C([.5, 1.75, 2.5], [1.3, 1.5, -.5], to=[.6, 1.7, 2.1], fov=50, on="j", shake=1.4), flash=[.5], dark=.45, chaos=-.2, spread=.6),
  "People", CAB([JW(mood="cry", turn=.5), MW(mood="fear")], C([1.15, 1.78, 1.0], [1.84, 1.48, -.5], to=[1.25, 1.75, .8], fov=34, on="j", shake=.8), flash=[.4], chaos=-1.2, dark=.5)),
 ("A white *light* hits the engine. And your mom says, very *calmly*: \"That is the *end*. It's all *over*.\"",
  STORM(C([25, 9, 41], [2, 0, -2], to=[22, 7, 36], fov=50, on=[0, 0, 0]), hit=.32),
  "mom", CAB([JW(-10, turn=-.4, mood="fear"), MW(10, turn=.6, mood="sad", talk=[.9, 9])], C([1.75, 1.78, .95], [1.25, 1.55, -.5], to=[1.68, 1.76, .72], fov=34, on="mom", hand=.6, frame=1), flash=[.2], dark=0),
  "all", CAB([JW(-14, turn=-.55, moods=[[0, "confused"], [.35, "fear"]]), MW(10, turn=.5)], C([1.2, 1.76, .55], [1.86, 1.50, -.5], to=[1.28, 1.74, .4], fov=30, on="j", hand=.8, frame=.8), flash=[.1], dark=0)),
 ("The nose *drops*. Everybody *screams*. Then, suddenly, it's *quiet*.",
  STORM(C([22, 9, -44], [3, 0, 0], to=[20, 7, -50], lookTo=[6, -3, -3], fov=52, on=[0, 0, 0]), hit=-1.2, **{"break": .1}, roll=.9),
  "Everybody", CAB([JW(mood="scream", grip=True), MW(mood="scream", grip=True)] + PAX, C([.7, 1.9, 1.9], [1.5, 1.55, -.5], to=[.8, 1.8, 1.6], fov=48, on="j", shake=2.6), flash=[.1, .5], chaos=-.7, spread=.8, dark=.3),
  "suddenly", FALL([FELL(mood="surprise")], C([-3.5, 9, 9], [0, 1, 0], to=[-5, 12, 12], fov=50, on="j"), [ROW], **{"from": 420, "to": 395}, spin=.35, clouds=.9)),
 ("You're not in the plane *anymore*. The plane has left *you*.",
  FALL([FELL(moods=[[0, "surprise"], [.8, "fear"]])], C([1.2, .2, 2.7], [0, 1.45, 0], to=[1.0, 0, 2.4], fov=46, on="j", hand=1.2, frame=2), [ROW], **{"from": 390, "to": 370}, spin=.5, clouds=.8),
  "plane", STORM(C([10, 26, -34], [4, -4, 0], to=[12, 34, -40], fov=56, on=[0, 0, 0]), hit=-3, **{"break": -.7}, roll=1.4)),
 ("Three *seats*. One *belt*. Two miles of *air*. The trees come *closer*, like giant heads of *broccoli*. And everything goes *dark*.",
  FALL([FELL(mood="fear")], C([0, 2.2, 5.4], [0, .9, 0], to=[.6, 2.4, 5.0], fov=44, on="j"), [ROW], **{"from": 300, "to": 280}, spin=.9, clouds=.4),
  "One", FALL([FELL(mood="fear")], C([.35, 1.25, 1.25], [0, .82, .1], to=[.28, 1.2, 1.1], fov=34, on=[0, .82, .15]), [ROW], **{"from": 280, "to": 270}, spin=1.0, clouds=.4),
  "Two", FALL([FELL(mood="scream")], C([1.4, 11, 2.4], [0, -12, 0], to=[1.0, 14, 2.0], fov=60, on="j"), [ROW], **{"from": 210, "to": 160}, spin=1.0, clouds=.1),
  "trees", FALL([], C([0, 1, .6], [0, -20, 0], to=[0, 1, .5], fov=62, on=[0, -20, 0]), **{"from": 150, "to": 60}, spin=.8, clouds=0, rain=False, fog=1500),
  "broccoli", FALL([], C([0, 1, .6], [0, -20, 0], to=[0, 1, .5], fov=70, on=[0, -20, 0]), **{"from": 60, "to": 12}, spin=1.3, clouds=0, rain=False, fog=1500),
  "everything", S([], C([0, .35, 0], [.5, 12, -2.4], to=[.05, .37, 0], fov=60, on=[.4, 9, -2]), time="night", look={"particles": "none", "vignette": 1.5, "vol": 0}, clear=1.6, crown=4200, fill=0)),
 ("You open your *eyes*. It's *morning*. You're lying in the *mud*, under your own *seat*. You fell two *miles*. And you're *alive*.",
  S([], C([0, .35, 0], [.6, 12, -2.6], to=[.1, .5, .2], lookTo=[.2, 9, -4], fov=58, on=[.4, 9, -2], hand=1.4, frame=2), look={"vol": .05}, clear=1.6, gap=[.6, -2.4, 2.2]),
  "lying", S(J("lie", (0, 0, 1.0), 0, mood="dazed", **SW), C([2.3, 1.2, 1.6], [0, .45, .2], to=[2.0, 1.1, 1.4], fov=46, on="j"), [P("seat_row", (.0, .95, .15), rot=[72, 0, 6])], clear=2.8, gap=[0, 0, 3]),
  "fell", S(J("lie", (0, 0, 1.0), 0, mood="dazed", **SW), C([.6, 3.0, 1.4], [0, .2, .1], to=[.9, 7.4, 2.2], fov=50, on="j"), [P("seat_row", (.1, .30, -1.7), rot=[-30, 10, 8])], clear=3.0, gap=[0, 0, 3.4]),
  "alive", S(J("lie", (0, 0, 1.0), 0, moods=[[0, "dazed"], [.3, "surprise"]], **SW), C([.62, 1.55, .35], [0, .27, -.12], to=[.5, 1.32, .25], fov=36, on=[0, .3, -.1]), clear=2.6, gap=[0, 0, 3], fill=.5)),
 ("One *shoe*. No *glasses*. One eye is *swollen* shut. You try to *stand*. The world turns *black* again.",
  S(J("lie", (0, 0, 0), 180, mood="dazed"), C([.55, .85, -1.75], [.0, .18, -1.0], to=[.42, .7, -1.6], fov=46, on=[0, .15, -1.0]), clear=2.2),
  "No", S([], C([.2, .85, .8], [0, .04, -.03], to=[.1, .68, .62], fov=40, on=[0, .05, 0]), [P("glasses", (0, .02, 0), face=25)], clear=1.4),
  "One", S(J("look", (0, 0, 0), 0, turn=.12, mood="hurt", **SW), D("close_up", -20, frame=.62), clear=2.4),
  "stand", S(J("stumble", (0, 0, 0), 20, at_s=.35, mood="pain", fatigue=.8, **SW), D("full", 48), clear=2.4),
  "world", S(J("fall", (0, 0, 0), 20, mood="dazed", **SW), D("wide", 60, hand=2.2), look={"vignette": 1.6, "sat": .5}, time="dusk", clear=2.6)),
 ("You *scream* for your mom. You scream until your *voice* is gone.",
  S(J("look", (0, 0, 0), 6, turn=.25, tilt=-.12, mood="scream", **SW), D("close_up", -8, hand=1.2, frame=1.0), clear=2.2),
  "until", S(J("look", (0, 0, 0), -30, tilt=-.2, turn=.2, mood="scream", posture="afraid", **SW), D("low_angle", 30), clear=2.4, seed=8)),
 ("And the only thing that *answers* is the *jungle*.",
  S(J("look", (0, 0, 0), 20, turn=.5, mood="fear", **SW), C([1.3, 5.2, 9.2], [0, 2.0, 0], to=[1.9, 7.6, 15], lookTo=[0, 2.4, 0], fov=50, on="j"), WRECK, clear=2.4, open=.3)),
]
B2 = [
 ("It takes you *half* a day just to *stand* up. Your *collarbone* is broken. There's a *hole* in your arm. And the seat next to yours is *empty*.",
  S(J("wake", (0, 0, 0), 0, at_s=.1, take=1.2, mood="pain", **SW), D("wide", 58, frame=3.2), [P("seat_row", (-.4, .28, -2.0), rot=[-38, 24, 14])], clear=3),
  "stand", S(J("stumble", (0, 0, 0), 20, at_s=.25, mood="pain", fatigue=.8, **SW), D("full", 40, move="crane_up"), clear=2.4),
  "collarbone", S(J("idle", (0, 0, 0), 14, mood="pain", hold="shoulder", **SW), D("medium", 14), clear=2.4),
  "hole", S(J("idle", (0, 0, 0), 60, mood="pain", calm=0, wounds=WND()), ARM(), look={"dof": .5}, clear=2.2, seed=5),
  "seat", S([], C([1.4, 1.7, 2.9], [.2, .6, -1.0], to=[1.1, 1.5, 2.3], fov=40, on=[.2, .6, -1.0]), WRECK, clear=2.6)),
 ("You crawl through the *mud*. You look for your mom *all* day. You find *nothing*. No *plane*. No *people*.",
  S(J("crawl", (0, 0, -.6), 0, to=[0, 0, .3], mood="pain", **SW), C([.9, .55, 2.5], [0, .5, .5], to=[.8, .5, 2.9], fov=42, on="j", hand=.8, frame=2), rain=1, clear=2.6),
  "look", S(J("push_through", (0, 0, -1.6), 0, to=[0, 0, .6], mood="fear", fatigue=.4, **SW), D("tracking", 32), clear=.7, open=.2, seed=8),
  "find", S(J("look", (0, 0, 0), 10, turn=.5, mood="sad", fatigue=.5, **SW), D("establishing", 25, frame=10), clear=2.4, time="sunset", sun=(-22, 30, -60)),
  "No", S([], D("pov", on=[0, 1.9, 0], hand=1.2), clear=1.4, seed=12)),
 ("All you *have* is a small bag of *candy*.", S(J("crouch", (0, 0, 0), 10, mood="sad", tilt=.25, **SW), D("full", 24, frame=2.4, up=10), clear=2.6),
  "small", S([], C([.42, .95, .8], [0, .08, 0], to=[.26, .68, .56], fov=40, on=[0, .06, 0]), [P("candy", (0, .02, 0), face=-15)], clear=1.4, seed=8)),
 ("But you *know* this forest. Your parents study *animals* here. And your dad once *told* you: if you ever get lost, find *water*. Water leads to *people*.",
  S(J("look", (0, 0, 0), 0, turn=.3, moods=[[0, "sad"], [.5, "determined"]], **SW), D("close_up", 10), clear=2.4, seed=12),
  "parents", S([MAN("dad", (-.75, 0, 0), 30, "idle", blink=False, mood="smile", talk=True), MOM((.75, 0, -.1), -30, "point", mood="smile"), J("look", (.05, 0, -.75), 0, mood="smile", state=dict(dirt=0, tear=0, oneShoe=False))], C([.4, 2.1, 5.2], [0, 1.5, -.2], to=[.2, 2.0, 4.6], fov=40, on="dad"), [P("vulture", (1.9, 3.2, -1.2), fly=True, glide=True, face=-60)], time="sunrise", sun=(40, 30, 30), flash=True, clear=3),
  "dad", S([MAN("dad", (0, 0, 0), 14, "idle", mood="neutral", blink=False, talk=True, turn=.2)], D("medium", 10, on="dad", frame=1.4), time="sunrise", sun=(40, 30, 30), flash=True, clear=2.4, seed=12),
  "find", S([], C([.5, .75, 3.6], [0, -.1, 0], to=[.2, .6, 2.4], fov=48, on=[0, 0, .4]), stream=TINY, clear=0, seed=12),
  "leads", S([], C([-1.6, 3.4, 11], [.6, 1.5, -8], to=[-1.0, 2.8, 8], fov=50, on=[1, 1, -6]), stream=WIDE, river=True, clear=0, time="sunrise", sun=(40, 24, -40))),
 ("Then you *hear* it. *Drip*. *Drip*. A tiny *stream*.",
  S(J("look", (0, 0, 0), 0, turn=.6, moods=[[0, "sad"], [.35, "surprise"]], gaze=[.3, 0], **SW), D("close_up", 62, frame=.7), clear=2.4),
  "Drip", S([], C([.34, .34, 1.2], [0, .15, 0], to=[.26, .28, 1.05], fov=44, on=[0, .1, 0]), [P("drip", (0, -.19, 0), every=.85, h=.62)], clear=0, stream=dict(x=0, w=1.4, winding=.2), seed=12),
  "tiny", S(J("drink", (-.9, .0, 0), 90, mood="relief", **SW), C([.9, 1.3, 2.6], [-.45, .7, 0], to=[.8, 1.2, 2.2], fov=42, on="j"), stream=dict(x=.35, w=1.0, winding=.2), clear=0, seed=12)),
 ("So you *follow* it. With *one* shoe. You always put that foot *first*, because you can't see the *snakes*.",
  S(J("walk", (.1, -.34, -2.2), 0, to=[.1, -.34, .6], mood="determined", **SW), D("tracking", 24), stream=STR, clear=0),
  "one", S(J("walk", (0, 0, -1.2), 0, to=[0, 0, .8]), C([.9, .45, 1.1], [0, .22, -.5], to=[.9, .42, 2.5], lookTo=[0, .2, .9], fov=36, on=[0, .2, .2]), clear=1.8),
  "because", S([], C([.45, 1.15, 1.7], [0, .02, .05], to=[.32, .92, 1.4], fov=40, on=[0, .06, 0]), [P("snake", (0, .0, 0), face=-62, s=1.0)], clear=1.2)),
 ("Day *two*. *Planes*! Right *above* you! You *wave*. You *scream*. But the trees are like a *roof*. They can't *see* you.",
  S(J("look", (0, 0, 0), 0, tilt=-.22, moods=[[0, "exhausted"], [.5, "surprise"]], gaze=[0, .15], muscles=dict(blinkR=.5, slitR=.6, wideL=.7)), D("close_up", 30, up=4), clear=2.2, gap=[0, 0, 3]),
  "Planes", S([], SKY, [P("search_plane", (-12, 46, -20), face=90, to=[10, 47, -16])], look={"vol": .03}, clear=1.6, gap=[.3, -4.2, 3.4]),
  "wave", S(J("wave", (0, 0, 0), 0, tilt=-.45, mood="hope", **SW), D("low_angle", 20), clear=2.4, gap=[0, 0, 3]),
  "scream", S(J("look", (0, 0, 0), 0, tilt=-.5, mood="scream", **SW), D("close_up", -20, up=-10, hand=1.3), clear=2.4, gap=[0, 0, 3]),
  "trees", FALL([], C([-3, 30, 34], [0, 2, -6], to=[3, 29, 32], fov=48, on=[0, 6, 0]), [P("search_plane", (-9, 5, 2), face=100, to=[4, 5.5, 0])], **{"from": 34, "to": 34}, spin=0, clouds=0, storm=False, rain=False)),
 ("Day *four*. You hear a sound that you know from *home*. *Wings*. Heavy wings. *King* vultures.",
  S(J("walk", (.1, -.34, -1.8), 0, to=[.1, -.34, .2], fatigue=.6, mood="exhausted", muscles=dict(blinkR=.4)), D("tracking", -30), stream=STR, clear=0, seed=5, time="sunrise", sun=(40, 34, 40)),
  "sound", S(J("look", (0, 0, 0), 0, turn=.4, moods=[[0, "exhausted"], [.4, "confused"]], gaze=[.2, .25], muscles=dict(blinkR=.35)), D("close_up", 40), clear=2.3, seed=5),
  "Wings", S([], C([0, 1.2, 2.2], [0, 5.2, -2], to=[.2, 1.2, 2.0], fov=44, on=[0, 5.2, -2]), [P("vulture", (.95, 5.6, -2.8), face=-60, fly=True, to=[-.75, 5.0, -1.8])], clear=1.6, gap=[0, -2, 3.2]),
  "King", S([], C([.5, 1.2, 3.3], [.02, .80, -.1], to=[.35, 1.1, 2.7], fov=34, on=[-.2, .9, 0]), [P("vulture", (-.32, .46, -.2), face=38), P("vulture", (.36, .46, -.2), face=-55, seed=3), P("log", (0, .05, -.2), l=3)], clear=2.4)),
 ("And they only *land* when there's a lot of dead *meat*.",
  S([], C([1.5, .7, 3.6], [0, .7, -.4], to=[1.2, .65, 3.0], fov=42, on=[0, .7, 0]), [P("vulture", (-.42, 0, .4), face=70), P("vulture", (.5, 0, -.2), face=-40, seed=2), P("vulture", (-.1, 0, -1.2), face=20, seed=5), P("vulture", (.9, 2.3, -2.6), face=-30, fly=True, seed=1, to=[.35, 1.2, -1.8])], clear=2.8, time="dusk")),
 ("You walk around the *bend*. And *there*, stuck in the ground, is a row of three *seats*.",
  S(J("push_through", (0, 0, .8), 180, to=[0, 0, -.5], mood="fear", posture="afraid"), D("over_shoulder", 160), clear=.9, open=.3, seed=5),
  "there", S([], C([2.2, 1.5, -4.8], [0, .8, -.6], to=[1.6, 1.4, -4.0], fov=40, on=[0, .8, -.6]), STUCK, clear=2.8, seed=5, near=[[1.2, -2.6, "fern", 1.1], [-.9, -2.4, "broad", 1.2], [.3, -1.9, "fern", .8]])),
 ("Somebody is still *in* them. One of them is a *woman*.",
  S(J("look", (0, 0, 0), 0, moods=[[0, "confused"], [.5, "fear"]], posture="afraid"), D("close_up", 12, move="dolly_in", amount=1.6), clear=2.4, seed=5),
  "One", S([], C([-1.5, 1.0, -3.6], [.1, .75, -.6], to=[-1.1, .95, -3.0], fov=34, on=[0, .8, -.6]), STUCK, clear=2.8, seed=5, near=[[.6, -1.9, "fern", 1.0]])),
 ("You take one step *closer*. And you *think*: is that my *mom*?",
  S(J("walk", (.35, 0, -4.4), 0, to=[.3, 0, -3.5], posture="afraid", mood="fear", speed=.5), C([.9, 2.35, -6.6], [.1, 1.2, -1.6], to=[.8, 2.3, -5.9], fov=42, on="j", rack=dict(to=[0, .8, -.6], at=.3), hand=.6, frame=2), STUCK, clear=2.8, seed=5),
  "think", S(J("look", (0, 0, 0), 0, mood="fear", muscles=dict(wideL=.8, wideR=.6)), D("extreme", 4, amount=1.5, frame=.46), clear=2.4, seed=5)),
]
B3 = [
 ("*Three* people. One of them is a *woman*. And you have to *know*.",
  S([], C([1.6, 1.1, -4.2], [0, .9, -.6], to=[1.3, 1.0, -3.6], fov=46, on=[0, .8, -.6]), STUCK[:1] + [P("vulture", (-.6, .6, -1.0), face=170, fly=True, to=[.7, 2.4, -3.6]), P("vulture", (.8, .5, -.8), face=160, fly=True, seed=2, to=[1.9, 2.9, -2.6])], clear=2.8, seed=5),
  "woman", S(J("walk", (.4, 0, -4.0), 0, to=[.3, 0, -3.2], posture="afraid", mood="fear", speed=.5), C([-1.2, 2.2, -6.0], [.1, 1.1, -1.4], to=[-1.0, 2.1, -5.4], fov=42, on="j"), STUCK[:1], clear=2.8, seed=5),
  "know", S(J("look", (0, 0, 0), 0, mood="fear", posture="afraid"), D("close_up", -14), clear=2.4, seed=5)),
 ("You look at her *feet*. Her toenails are *painted*. Your mom *never* paints her nails.",
  S(J("crouch", (0, 0, 0), 0, tilt=.15, mood="fear"), D("medium", 30, frame=1.9, up=6), clear=2.4, seed=5),
  "painted", S(J("look", (0, 0, 0), 0, tilt=.12, gaze=[0, -.12], moods=[[0, "fear"], [.5, "surprise"]]), D("extreme", 8, frame=.5, up=-4), clear=2.4, seed=5),
  "mom", S([MOM((0, 0, 0), 10, "idle", mood="smile", turn=.1)], D("medium", 8, on="mom", frame=1.4), time="sunrise", sun=(40, 30, 30), flash=True, clear=2.4)),
 ("It's *not* her. You *breathe* again. And then you're *ashamed* that you're happy.",
  S(J("look", (0, 0, 0), 0, moods=[[0, "fear"], [.45, "relief"]]), D("close_up", 16), clear=2.4, seed=5),
  "ashamed", S(J("crouch", (0, 0, 0), 20, moods=[[0, "sad"], [.6, "cry"]]), D("medium", 30, frame=2.0, up=12), clear=2.6, seed=5)),
 ("You keep *walking*. The stream becomes a *river*. And the *planes*? You *listen*. *Nothing*.",
  S(J("limp", (.1, -.34, 1.2), 180, to=[0, -.34, -.8], fatigue=.6), D("wide", 172, up=8, follow=True), stream=STR, clear=0, seed=5),
  "river", S([], C([-2.2, 3.6, 12], [.6, 1.4, -8], to=[-1.4, 2.6, 8.5], fov=50, on=[0, 1, -6]), stream=WIDE, river=True, clear=0),
  "planes", S([], SKY, clear=1.6, gap=[.3, -4.2, 3.4]),
  "listen", S(J("look", (0, 0, 0), 0, tilt=-.3, turn=.3, moods=[[0, "hope"], [1.0, "sad"]], gaze=[0, .3]), D("close_up", 35, up=-6), clear=2.4, gap=[0, 0, 3])),
 ("They've stopped *looking*. From now on, you're on your *own*.",
  S(J("look", (0, 0, 0), 0, tilt=.22, gaze=[0, -.2], moods=[[0, "sad"], [.7, "cry"]]), D("close_up", -20, up=-6), clear=2.4, time="dusk"),
  "own", S(J("look", (0, 0, 0), 30, mood="sad", fatigue=.6), C([1.5, 6.5, 8.5], [0, 1.2, 0], to=[2.4, 13, 15], fov=50, on="j"), clear=2.4, time="dusk", open=.3)),
 ("The bank is too *thick* to walk. So you get in the *water*. You let the river *carry* you.",
  S(J("push_through", (0, 0, -1.4), 0, to=[0, 0, .2], mood="pain", fatigue=.5), D("medium", 20, frame=2.2, follow=True), clear=.6, open=.15, seed=8, near=[[.7, .6, "broad", 1.6], [-.7, .9, "palm", 1.7]]),
  "water", S(J("walk", (-1.0, -.62, -.8), 40, to=[-.2, -.75, .2], mood="determined", posture="afraid", terrain=False), C([1.6, 1.5, 3.8], [-.5, .7, -.2], to=[1.5, 1.4, 3.4], fov=44, on="j"), stream=WIDE, river=True, clear=0),
  "carry", S(J("swim", (.4, -.28, -3), 0, to=[.4, -.28, 0]), C([1.3, 5.5, 3.6], [.4, 0, -1.6], to=[1.2, 6.5, 4.2], lookTo=[.4, 0, .2], fov=46, on="j"), stream=WIDE, river=True, clear=0)),
 ("Under you are *stingrays*. On the bank, a *caiman* slides into the water. Eight feet *long*. It's coming *your* way. You keep *swimming*.",
  dict(set="underwater", time="day", look=dict(dof=.3, particles="dust"), cast=[], props=[P("ray", (-.55, .55, -1.3), face=50, to=[.12, .68, -.5]), P("ray", (1.6, .4, -2.6), face=-60, seed=2, s=1.0, to=[.8, .45, -2.2])], cam=C([.6, 1.6, 2.9], [0, .6, -.4], to=[.4, 1.5, 2.6], fov=48, on=[0, .6, -.3], hand=.6, frame=2)),
  "On", S([], C([.6, .75, 3.6], [-1.6, .05, .6], to=[.4, .7, 3.3], lookTo=[-.8, 0, .9], fov=42, on=[-1.2, .1, .8]), [P("caiman", (-3.3, .08, .0), face=70, to=[-2.1, -.18, .5])], stream=WIDE, river=True, clear=0, open=2.2),
  "Eight", S([], C([1.5, 4.4, 1.8], [.1, -.2, .0], to=[1.4, 4.2, 2.2], fov=40, on=[0, -.2, .2]), [P("caiman", (-.35, -.17, -.8), face=15, to=[-.02, -.17, .15])], stream=WIDE, river=True, clear=0),
  "coming", S(J("swim", (.5, -.28, -4.6), 10, to=[.8, -.28, -3.4], mood="fear"), C([.0, .30, 3.3], [.2, .05, 0], to=[.1, .28, 3.0], fov=36, on=[.1, 0, .4]), [P("caiman", (.1, -.19, -1.0), face=4, to=[.2, -.19, .5])], stream=WIDE, river=True, clear=0),
  "keep", S(J("swim", (0, -.28, -1), 0, to=[0, -.28, 1.2], mood="fear"), D("wide", 24, up=14, frame=2.4, follow=True, hand=1.0), stream=WIDE, river=True, clear=0)),
 ("The candy is *gone*. You eat *nothing*. You drink brown river *water*. At night, the rain is ice *cold*, and you've got one thin *dress*.",
  S([], C([.36, .8, .66], [0, .06, 0], to=[.24, .6, .48], fov=40, on=[0, .05, 0]), [P("candy", (0, .02, 0), face=-15, n=0, out=0)], clear=1.4, seed=8),
  "nothing", S(J("walk", (0, 0, -1), 0, to=[0, 0, .4], fatigue=.9, mood="exhausted"), D("tracking", 28, frame=2.2), clear=1.6, seed=12),
  "drink", S(J("drink", (-.9, 0, 0), 90, mood="exhausted"), C([1.2, .9, 2.0], [-.4, .75, 0], to=[1.0, .85, 1.7], fov=40, on="j"), stream=dict(x=.35, w=1.0, winding=.2), clear=0, seed=5),
  "night", S(J("crouch", (0, 0, 0), 20, mood="cry", posture="cold", state=dict(wet=1)), D("full", 28, frame=3.0, up=8), time="night", rain=2, wind=2.2, clear=2.6, look={"exp": 1.3}),
  "thin", S(J("idle", (0, 0, 0), 10, mood="cry", posture="cold", state=dict(wet=1)), D("medium", 14, frame=1.4), time="night", rain=2, wind=2.2, clear=2.4)),
 ("Then your arm starts to *burn*. You twist it *around*. You look into the *hole*.",
  S(J("idle", (0, 0, 0), 14, moods=[[0, "exhausted"], [.3, "pain"]], hold="shoulder"), D("medium", 14, frame=1.5), clear=2.4),
  "twist", S(J("look_down", (0, 0, 0), 24, turn=-.45, mood="fear", wounds=WND()), C([-.9, 1.9, 2.3], [.05, 1.72, 0], to=[-.8, 1.85, 2.0], fov=40, on="j"), clear=2.2, seed=5),
  "look", S(J("idle", (0, 0, 0), 60, mood="fear", calm=0, wounds=WND(grubs=6)), ARM(), look={"dof": .6}, clear=2.2, seed=5)),
 ("And something looks *back*. *Maggots*. They're *eating* their way *in*.",
  S(J("idle", (0, 0, 0), 60, mood="fear", calm=0, wounds=WND(grubs=14)), C([-0.316, 1.587, 0.738], [-0.066, 1.487, 0.238], to=[-0.256, 1.557, 0.608], fov=22, on=[-0.066, 1.487, 0.238]), look={"dof": .8}, clear=2.2, seed=5),
  "Maggots", S(J("look", (0, 0, 0), 10, turn=-.4, tilt=.22, gaze=[-.2, -.3], moods=[[0, "fear"], [.25, "disgust"]], wounds=WND(grubs=8)), D("close_up", -24, frame=1.0, up=-2), clear=2.4, seed=5),
  "eating", S(J("idle", (0, 0, 0), 60, mood="fear", calm=0, wounds=WND(grubs=16)), C([-0.256, 1.557, 0.618], [-0.066, 1.487, 0.238], to=[-0.206, 1.527, 0.508], fov=20, on=[-0.066, 1.487, 0.238]), look={"dof": .8}, clear=2.2, seed=5)),
 ("Day *eight*. Day *nine*. You're so *weak* that you don't know anymore what's *real*.",
  S(J("limp", (.2, -.34, .6), 180, to=[.0, -.34, -1.2], fatigue=.9), C([-.7, 2.1, 5.2], [.1, 1.2, -1], to=[-.6, 2.2, 5.0], fov=46, on="j"), time="sunset", sun=(-22, 26, -60), stream=STR, clear=0, seed=5, open=1.9),
  "nine", S(J("stumble", (0, 0, 0), 20, at_s=.3, fatigue=1, mood="exhausted"), D("full", 50, up=-6), clear=2.4, seed=12),
  "know", S(J("look", (0, 0, 0), 0, mood="dazed", fatigue=1, turn=.2), D("close_up", 10, hand=2.4), look={"sat": .75, "vignette": .9, "bloom": 1.1}, clear=2.4, time="sunset", sun=(30, 24, 40))),
 ("Day *ten*. You *fall* down on the sand. You can't get *up* anymore. You close your *eyes*.",
  S(J("limp", (1.6, 0, -2.4), 0, to=[1.7, 0, -1.2], fatigue=1, mood="exhausted"), C([.3, 1.7, 3.2], [1.6, 1.2, -1.6], to=[.4, 1.6, 2.8], fov=44, on="j"), clear=3.4, stream=RIV, river=True),
  "fall", S(J("fall", (1.4, 0, .4), 20, mood="exhausted"), C([-.6, 1.5, -3.0], [1.3, .6, .1], to=[-.4, 1.4, -2.7], fov=46, on="j"), clear=3.4, stream=RIV, river=True),
  "can't", S(J("crawl", (.4, 0, .8), 25, to=[.7, 0, 1.4], mood="pain", fatigue=1), C([1.9, 1.15, 4.3], [.7, .45, 1.6], to=[1.8, 1.05, 4.0], fov=40, on="j"), clear=3.4, stream=RIV, river=True),
  "You", S(J("lie", (0, 0, 1.0), 0, moods=[[0, "exhausted"], [.45, "sleep"]]), C([.62, 1.45, .35], [0, .27, -.12], to=[.5, 1.25, .25], fov=34, on=[0, .3, -.1]), clear=2.8, gap=[0, 0, 3.4])),
 ("And when you *open* them, there's a *boat*.",
  S(J("lie", (0, 0, 1.0), 0, moods=[[0, "sleep"], [.25, "surprise"]]), C([.45, 1.0, .18], [0, .28, -.14], to=[.4, .92, .14], fov=30, on=[0, .3, -.12]), clear=2.8, gap=[0, 0, 3.4]),
  "there's", S([], C([2.4, 1.25, 5.4], [5.2, .35, -.6], to=[2.9, 1.15, 4.2], fov=44, on=[5.2, .2, -.8], hand=1.2, frame=2.4), BOAT, clear=3, stream=RIV, river=True, look={"bloom": .9})),
]
B4 = [
 ("There's a *boat* in front of you. It isn't *real*. Nothing was real *today*. So you *crawl* to it. And you *touch* it.",
  S([], C([3.0, 2.3, 6.4], [5.3, .1, -.3], to=[3.3, 1.9, 4.6], fov=48, on=[5.2, .1, -1]), BOAT, clear=3, stream=RIV, river=True),
  "isn't", S(J("lie_face", (0, 0, -1.0), 0, mood="dazed"), C([.7, .6, 1.5], [0, .3, .2], to=[.6, .55, 1.3], fov=38, on="j"), clear=2.8, look={"bloom": .9}),
  "crawl", S(J("crawl", (1.6, 0, -1.4), 80, to=[2.7, 0, -1.2], mood="hope", fatigue=1), C([5.0, 1.3, 2.2], [2.8, .4, -1.1], to=[5.2, 1.2, 1.9], lookTo=[3.4, .4, -1.1], fov=46, on="j"), BOAT[:1], clear=3, stream=RIV, river=True),
  "touch", S(J("crawl", (3.0, 0, -1.2), 82, mood="hope", speed=.01), C([3.0, 1.55, 1.5], [3.95, .35, -1.0], to=[3.2, 1.35, 1.0], fov=42, on=[4.0, .35, -1.0]), [P("boat_z", (4.45, -.1, -.6), face=8)], clear=3, stream=RIV, river=True)),
 ("*Wood*. It's *real*.",
  S(J("look", (0, 0, 0), 0, moods=[[0, "surprise"], [.6, "relief"]], gaze=[0, -.1]), D("close_up", 10, frame=.7), clear=2.8, stream=RIV, river=True)),
 ("There's a *path*. It's *short*. But every step takes *everything* you have. At the end is a *hut*.",
  S([], C([0, 1.5, 3.2], [-.1, .7, -4], to=[.05, 1.35, 2.2], fov=52, on=[0, .5, -2], hand=1.4, frame=3), [P("trail")], clear=1.2, open=.5, seed=21, keep=PATH),
  "every", S(J("crawl", (.2, 0, -2.4), 0, to=[.15, 0, -1.7], mood="pain", fatigue=1), C([.75, .75, 1.3], [.12, .55, -1.2], to=[.7, .7, 1.5], fov=42, on="j", hand=.8, frame=2), [P("trail")], clear=1.2, open=.5, seed=21, keep=PATH),
  "end", S(J("stumble", (1.1, 0, 2.6), 198, at_s=.8, fatigue=1), C([2.0, 2.2, 6.6], [.2, 1.3, -1.2], to=[1.7, 2.1, 5.8], fov=46, on=[0, 1.4, -1.4]), HUT, **HJ)),
 ("No *people*. No *food*. Just a *motor*, and a barrel of *fuel*.",
  S(J("look", (.3, .74, -.7), 180, terrain=False, turn=.4, fatigue=.8, mood="exhausted"), C([2.3, 1.75, 2.8], [.15, 1.75, -1.5], to=[2.0, 1.75, 2.3], fov=46, on="j"), HUT, **HJ),
  "Just", S([], C([-1.15, 1.9, -.25], [.08, 1.18, -2.2], to=[-1.0, 1.8, -.5], fov=42, on=[.05, 1.1, -2.2]), HUT, **HJ),
  "barrel", S([], C([1.3, 2.1, .75], [.62, 1.32, -1.9], to=[1.2, 2.0, .4], fov=40, on=[.75, 1.4, -1.9]), HUT, **HJ)),
 ("And you *remember* your *dog*. He had maggots *too*. And your dad used *this*.",
  S(J("look", (.2, .74, -.9), 40, terrain=False, moods=[[0, "exhausted"], [.4, "surprise"]]), C([.95, 2.45, .30], [.2, 2.66, -.9], to=[.9, 2.47, .15], fov=36, on="j"), HUT, **HJ),
  "dog", S([], C([.5, 1.2, 2.9], [0, .65, .1], to=[.4, 1.1, 2.5], fov=40, on=[0, .7, .2]), [P("dog", (0, 0, 0), face=35)], time="sunrise", sun=(40, 30, 30), flash=True, clear=2.6),
  "dad", S([MAN("dad", (.1, 0, -.75), 10, "kneel", mood="focus", bow=True)], C([.9, 1.7, 3.2], [0, .9, 0], to=[.8, 1.6, 2.9], fov=42, on="dad"), [P("dog", (-.1, 0, .25), face=80), P("fuelcan", (.85, 0, .2))], time="sunrise", sun=(40, 30, 30), flash=True, clear=2.8)),
 ("So you put the fuel on your *arm*. It *burns* like fire. They come *out*. One by *one*. You count *thirty*.",
  S(J("treat", HUTJ, 20, pour=True, mood="pain", wounds=WND(grubs=14), **SIT), C([.55, 1.98, .70], [-.9, 1.72, -1.05], to=[.4, 1.98, .5], fov=46, on="j"), HUT, **HJ),
  "burns", S(J("treat", HUTJ, 20, moods=[[0, "pain"], [.25, "scream"]], **SIT), C([-.1, 2.45, .35], [-.86, 2.13, -.95], to=[-.2, 2.42, .2], fov=32, on="j", hand=1.2, frame=.9), HUT, **HJ),
  "come", S(J("idle", (0, 0, 0), 60, mood="pain", calm=0, wounds=WND(grubs=10)), C([-0.296, 1.577, 0.698], [-0.066, 1.487, 0.238], to=[-0.256, 1.557, 0.608], fov=22, on=[-0.066, 1.487, 0.238]), look={"dof": .8}, clear=2.2, seed=5),
  "count", S(J("treat", HUTJ, 20, moods=[[0, "pain"], [.5, "determined"], [1.2, "smile", .6]], **SIT), D("close_up", -30, frame=.95, top=.24), HUT, **HJ)),
 ("You could *take* the boat. But you think: it isn't *mine*. So you *stay*. And you sleep on the hard *floor*.",
  S(J("look", (2.4, 0, .4), 70, mood="hope", fatigue=.7), C([1.4, 2.4, 4.6], [3.9, .8, -.4], to=[1.6, 2.3, 4.2], fov=48, on="j", rack=dict(to=[5.3, .2, -1], at=.2)), BOAT, clear=3.2, stream=RIV, river=True, time="sunset", sun=(30, 24, -70)),
  "think", S(J("look", (0, 0, 0), 10, tilt=.15, moods=[[0, "confused"], [.6, "determined"]]), D("close_up", 18), clear=2.8, time="sunset", sun=(30, 24, 40)),
  "sleep", S(J("lie", (-.1, .74, -.7), 60, mood="sleep"), C([-.35, 1.95, .55], [-.75, 1.0, -.95], to=[-.4, 1.8, .3], fov=40, on=[-.9, 1.0, -1.1]), HUT, time="night", **HJ)),
 ("The next day, it *rains*. You're too weak to *walk*. *Nobody* comes. You think: this is where it *ends*.",
  S([], C([3.0, 2.2, 5.8], [.2, 1.5, -1.6], to=[2.7, 2.1, 5.2], fov=46, on=[0, 1.5, -1.6]), HUT, rain=2, wind=2, time="dusk", **HJ),
  "too", S(J("sit", HUTJ, 20, seat=False, mood="exhausted", fatigue=1), C([.6, 1.98, .95], [-.9, 1.68, -1.1], to=[.45, 1.98, .7], fov=46, on="j"), HUT, rain=2, wind=2, time="dusk", **HJ),
  "Nobody", S([], C([-.6, 1.8, -1.2], [2.0, 1.3, 6], to=[-.5, 1.75, -.7], fov=52, on=[2, 1.2, 5]), HUT[:1], rain=2, wind=2, time="dusk", **HJ),
  "where", S(J("sit", HUTJ, 20, seat=False, moods=[[0, "cry"], [.9, "exhausted"]], fatigue=1), D("close_up", 10, frame=.95, top=.08), HUT, rain=2, time="dusk", **HJ)),
 ("Then, *voices*. Three *men* walk out of the forest. And they *freeze*. They think you're a water *spirit*.",
  S(J("sit", HUTJ, 20, seat=False, moods=[[0, "exhausted"], [.3, "surprise"]], turn=.4), D("close_up", 30, frame=1.0, top=.20), HUT, **HJ),
  "Three", S([J("sit", HUTJ, 20, seat=False, mood="hope"), MAN("m1", (3.0, 0, -4.6), -13, to=[2.3, 0, -1.6], state=dict(hat=True)), MAN("m2", (4.2, 0, -5.8), -17, to=[3.4, 0, -3.1]), MAN("m3", (3.1, 0, -7.4), 0, to=[2.9, 0, -4.6])], C([4.6, 1.85, 2.2], [2.6, 1.4, -3.4], to=[4.3, 1.8, 1.9], fov=48, on="m1"), HUT[:1], **HJ),
  "freeze", S([MAN("m1", (0, 0, 0), 0, "idle", moods=[[0, "neutral"], [.2, "surprise"]], posture="afraid", state=dict(hat=True)), MAN("m2", (1.0, 0, -.7), -10, "idle", mood="fear"), MAN("m3", (-.95, 0, -.9), 10, "idle", mood="surprise")], C([.7, 1.9, 3.7], [.05, 1.85, -.3], to=[.6, 1.88, 3.2], fov=40, on="m1"), clear=2.8, seed=12),
  "think", S(J("sit", HUTJ, 20, seat=False, mood="dazed"), C([.2, 2.3, 1.2], [-.9, 2.1, -1.0], to=[.1, 2.3, .9], fov=36, on="j"), HUT[:1], look={"bloom": 1.0, "sat": .8}, **HJ)),
 ("So you *tell* them who you *are*. The girl from the *plane*.",
  S([J("sit", HUTJ, 20, seat=False, mood="hope", talk=True), MAN("m1", (1.0, 0, .55), 228, "idle", state=dict(hat=True))], C([1.5, 1.95, 2.3], [-.5, 1.92, -1.0], to=[1.4, 1.95, 2.0], fov=40, on="j"), HUT[:1], **HJ),
  "girl", S([MAN("m1", (0, 0, 0), 0, "idle", moods=[[0, "confused"], [.4, "surprise"]], state=dict(hat=True))], D("close_up", 12, on="m1", frame=1.0), clear=2.8, seed=12)),
 ("*Eleven* days. Ninety-two *people* were on that plane. You're the only *one* who comes home.",
  S([J("sit", (8.6, .02, .3), 200, **SIT), MAN("m1", (8.75, .02, -1.2), 196, "sit", seat=False, state=dict(hat=True))], C([5.6, 2.2, 5.6], [8.6, .9, -1.2], to=[5.2, 3.0, 7.4], fov=44, on="j"), [P("boat_z", (8.7, -.12, -.5), face=6)], time="sunset", sun=(30, 24, -70), clear=2, stream=RIV, river=True),
  "Ninety-two", CAB([], C([0, 2.75, -8.0], [0, 1.25, -1], to=[0, 2.65, -7.2], fov=60, on=[0, 1.4, -3.5]), full=True, flash=[9], dark=1.1),
  "only", S(J("sit", (0, .2, 0), 0, moods=[[0, "exhausted"], [.7, "cry"]], **SIT), D("close_up", 18), clear=2.4, time="sunset", sun=(30, 24, 40))),
 ("And your *mom*? She *survived* the fall too. She couldn't *move*. She waited for *days*. And nobody *found* her.",
  CAB([JW(-10, mood="smile", turn=-.5), MW(8, turn=.45, mood="smile")], C([1.75, 1.78, 1.05], [1.25, 1.55, -.5], to=[1.68, 1.76, .8], fov=34, on="mom"), flash=[9]),
  "survived", S([], C([1.6, 2.0, 4.0], [.1, .5, -.8], to=[1.3, 1.8, 3.4], fov=42, on=[.1, .6, -1]), WRECK[:1], time="sunrise", sun=(40, 24, 30), clear=2.6, seed=21),
  "waited", S([], C([-1.4, 1.6, 3.4], [.1, .5, -.8], to=[-1.2, 1.5, 3.0], fov=40, on=[.1, .6, -1]), WRECK[:1], time="night", rain=2, clear=2.6, seed=21),
  "nobody", S(J("look", (0, 0, 0), 10, tilt=.2, gaze=[0, -.2], mood="cry"), D("close_up", 16, up=-5), clear=2.4, time="dusk")),
 ("*Years* later, Juliane went *back*. To the same *jungle*. And she spent her life *protecting* it.",
  S([MOM((0, 0, 1.2), 180, "walk", id="later", to=[0, 0, -.8], state=dict(cloth=dict(print=None, color="#b9a888"), trim="#8a7a5a"))], C([1.0, 2.3, 5.4], [0, 1.5, 0], to=[.9, 2.2, 4.4], fov=42, on="later"), time="sunrise", sun=(-30, 24, -50), clear=1.8, seed=21),
  "same", FALL([], C([-3, 30, 34], [0, 2, -6], to=[2, 26, 24], fov=48, on=[0, 6, 0]), [P("vulture", (-4, 24, 18), face=80, fly=True, glide=True, to=[4, 24.5, 15])], **{"from": 34, "to": 30}, spin=0, clouds=0, storm=False, rain=False),
  "protecting", S([], C([1.6, 3.0, 11], [-.4, 1.6, -8], to=[1.2, 4.6, 8], fov=50, on=[0, 1, -6]), stream=WIDE, river=True, clear=0, time="sunrise", sun=(40, 24, -40))),
 ("So, what would *you* do? Stay by the *wreck*, and wait? Or *walk*?",
  S(J("look", (0, 0, 0), 0, mood="determined"), D("close_up", 4, frame=1.0), clear=2.4, seed=12),
  "Stay", S(J("crouch", (-.5, 0, .5), 40, mood="sad"), C([1.9, 1.9, 5.2], [0, .7, -.6], to=[1.7, 1.8, 4.8], fov=46, on="j"), WRECK, clear=2.8),
  "Or", S(J("walk", (.1, -.34, 1.2), 180, to=[0, -.34, -3.4], mood="determined"), C([-.4, 2.0, 5.4], [.1, 1.2, -1], to=[-.4, 2.1, 4.9], fov=46, on="j"), stream=STR, clear=0)),
]
DAYS = [[None] * 9 + [1] * 4, [1, 1, 1, 1, 1, 1, 2, 4, 4, 4, 4, 4], [4, 4, 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 10], [10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11]]
KEYS = {1: dict(swell=1, dirt=.32, tear=.45, oneShoe=True), 2: dict(swell=.8, dirt=.36, tear=.5, oneShoe=True), 4: dict(swell=.45, dirt=.5, tear=.7, oneShoe=True), 8: dict(swell=.15, dirt=.7, tear=.9, oneShoe=True), 10: dict(swell=0, dirt=.8, tear=1.0, oneShoe=True), 11: dict(swell=0, dirt=.7, tear=1.0, oneShoe=True)}
SFX = {   # [effect, second in the sentence] or [effect, "@picture", seconds after that picture starts]
 1: {0: [["whoosh", .05], ["whoosh", "@Two", .1], ["heartbeat", "@strapped", .2]], 1: [["whoosh", "@jungle", .1]], 4: [["thunder", .3], ["bags", "@Bags", .25], ["bags", "@Presents", .1], ["creak", "@People", .1]], 5: [["thunder", .32], ["boom", .34], ["heartbeat", "@mom", .6], ["heartbeat", "@mom", 1.7], ["heartbeat", "@all", .3]],
     6: [["rip", .08], ["creak", "@Everybody", .1], ["bags", "@Everybody", .3], ["whoosh", "@suddenly", 0]], 7: [["boom", "@plane", .1]], 8: [["heartbeat", "@One", .2], ["whoosh", "@trees", .2], ["whoosh", "@broccoli", .3], ["leaves", "@everything", 0], ["impact", "@everything", .12], ["bodyfall", "@everything", .4], ["boom", "@everything", .4]],
     10: [["bodyfall", "@world", .5], ["heartbeat", "@world", .9]], 12: [["boom", .1]]},
 2: {0: [["heartbeat", "@hole", .2]], 1: [["leaves", "@look", .1]], 4: [["drip", "@Drip", .42], ["drip", "@Drip", 1.27], ["splash", "@tiny", .3, .12]], 5: [["splash", .3, .12], ["whoosh", "@because", .2]], 6: [["plane", "@Planes", 1.0], ["plane", "@trees", 1.2]], 7: [["wings", "@Wings", .1], ["wings", "@King", .1]], 8: [["wings", 1.2]], 9: [["leaves", .1], ["boom", "@there", .1]], 10: [["heartbeat", .4]], 11: [["heartbeat", .3], ["heartbeat", 1.3], ["heartbeat", "@think", .3], ["heartbeat", "@think", 1.2], ["boom", "@think", 2.2]]},
 3: {0: [["wings", .1], ["heartbeat", "@know", .2]], 1: [["heartbeat", "@painted", .2]], 3: [["splash", .4, .1]], 5: [["leaves", .2], ["splash", "@water", .4], ["splash", "@carry", .3, .25]], 6: [["splash", "@On", .9], ["boom", "@Eight", .1], ["heartbeat", "@coming", .1], ["heartbeat", "@coming", .9], ["splash", "@keep", .2, .3]], 7: [["splash", "@drink", .2, .12], ["thunder", "@night", .2]], 8: [["heartbeat", "@look", .2]], 9: [["boom", .05], ["heartbeat", "@Maggots", .2]], 10: [["heartbeat", "@know", .2], ["heartbeat", "@know", 1.3]], 11: [["bodyfall", "@fall", .7], ["heartbeat", "@You", .2]], 12: [["whoosh", "@there's", 0], ["boom", "@there's", 1.4]]},
 4: {0: [["heartbeat", "@isn't", .2], ["impact", "@touch", .5, .3]], 2: [["creak", "@end", .3]], 5: [["pour", .3], ["burn", "@burns", .05], ["heartbeat", "@burns", .3], ["heartbeat", "@come", .2]], 7: [["thunder", .4], ["heartbeat", "@where", .4]], 8: [["leaves", "@Three", .1], ["boom", "@freeze", .1]], 11: [["thunder", "@waited", .1]], 13: [["boom", .1]]},
}
json.dump({str(p): {str(b): {"sfx": x} for b, x in q.items()} for p, q in SFX.items()}, open(os.path.join(H, "sfx.json"), "w"), indent=1)
parts, allb = [], []
for n, (B, hook, tag, end) in enumerate([(B1, "SHE FELL 2 MILES.", None, None), (B2, "NOBODY IS COMING.", None, None), (B3, "IT'S IN HER ARM.", None, None), (B4, "IS THE BOAT REAL?", None, "WOULD YOU STAY\\NOR WALK?")]):
    bs = [cp(dict(text=b[0], s3d=b[1], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))) for b in B]; assert len(bs) == len(DAYS[n]), (n, len(bs))
    fixed = [(s, c, cp(c["state"])) for b in bs for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])] for c in s.get("cast", []) if c.get("person") == "juliane" and c.get("state")]
    Track("juliane", KEYS).apply(bs, DAYS[n])
    for s, c, st in fixed: c["state"] = {**c["state"], **st}   # what a shot says itself wins (wet, flashback, hair up)
    for b in bs:
        for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
            for q in s.get("props", []): q.setdefault("solid", False)
            if s.get("set") == "freefall" and s["fall"].get("spin", 1) < .4 and s["fall"].get("spin"): s["amb_db"] = -9   # "it's quiet"
            s["quality"] = os.environ.get("QUALITY", "cinematic")
    parts.append(dict(tt_hook=hook, tt2=dict(hook=hook, tag="BASED ON A TRUE STORY", beats=[]), beats=bs, **({"end_card": end} if end else {}))); allb += bs
bad = check(allb); print("\n".join(bad) or "continuity ok")
ep = dict(episode=4, title="She Fell 2 Miles", series=dict(name="TRUE STORY", label="JULIANE KOEPCKE · 1971", file="True_Story_04_Juliane"), parts=parts,
    youtube=dict(title="She Fell 2 Miles and Woke Up Alone in the Jungle | True Story: Juliane Koepcke (1971)",
        description="Christmas Eve, 1971. Lightning hits a plane over Peru. Juliane Koepcke is 17. She falls two miles, still strapped to her row of seats, and wakes up alone in the rainforest. One sandal, no glasses, a small bag of candy. And one lesson from her father: follow the water.\n\nWould you stay with the wreck, or walk? Tell me in the comments 👇\n\nTRUE STORIES on WhatDoYouDoNow: every episode a different real story from the past, told in the second person. You are the one it happens to.\n\nA new true story is coming. Subscribe so you don't miss it.\n\nBased on a true story. Some scenes are dramatised. Facts: Juliane Diller's (born Koepcke) own accounts to the BBC, VICE and The Irish Times.\n\n#truestory #survival #animatedstory",
        tags=["juliane koepcke", "lansa flight 508", "plane crash survivor", "survival story", "amazon rainforest", "1971", "sole survivor", "animated history", "true story", "whatdoyoudonow"],
        thumb=dict(part=1, beat=0, t=.6, text="SHE FELL 2 MILES")))
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1)
for i, p in enumerate(parts): print("part", i + 1, sum(len(b["text"].split()) for b in p["beats"]), "words", sum(1 + len(b.get("cuts", [])) for b in p["beats"]), "shots")
