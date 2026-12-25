"""TRUE STORY #4 - Juliane Koepcke, the whole story in about 60 s (approved script 25/12/2026). Facts: ../true04-juliane-koepcke/research.md
Respect: she is alive, her mother died. No bodies, no gore, no invented quotes. She wears a plain knee-length summer dress."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); cp = lambda x: json.loads(json.dumps(x))
P = lambda type, at=(0, 0, 0), **k: dict(type=type, at=list(at), **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None): return {k: v for k, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on)]).items() if v is not None}
def X(*a): return dict(cuts=[dict(at=a[i], s3d=a[i + 1]) for i in range(0, len(a), 2)])
G0 = dict(hair="#8f6b45", len=.27, skin="#e8b797", dress="#efe3c8", print="#c8553a"); G1 = {**G0, "dirt": True, "one": True, "dress": "#d9ccb0"}
Z0 = dict(slim=.9, medieval=dict(tunic="#efe3c8", hose="#e8b797", long="knee"), hair="#8f6b45", hairStyle="long", beardStyle="none", skin="#e8b797", width=.9, nose=.64, age=-.6, gaunt=-.35, dirt=0, eyes="#4f7f9a")
def J(at=(0, 0, 0), f=0, act="idle", after=True, girl=None, z=None, state=None, **k):   # Juliane; after = after the crash (dirty dress, one sandal)
    return dict(kind="lord_z", person="juliane", state={**(dict(dirt=.55, tear=.8, oneShoe=True) if after else {}), **(dict(hairUp=True) if (girl or {}).get("up") else {}), **(state or {})}, id="j", at=list(at), face=f, act=act, scale=.92, show="n", girl={**(G1 if after else G0), **(girl or {})}, z={**Z0, "dirt": .9 if after else 0, **(z or {})}, **k)
def MOM(at, f, act="sit", **k): return dict(kind="lord_z", person="maria", id="mom", at=list(at), face=f, act=act, scale=.95, show="n", girl=dict(hair="#6a4a30", len=.12, skin="#e2ad8c", dress="#5f7f8f", print=False), z={**Z0, "hair": "#6a4a30", "age": .15, "nose": .72, "eyes": "#5a5040"}, **k)
def MAN(id, at, f, act="walk", shirt="#b9a27a", legs="#4a4438", hat="none", **k): return dict(kind="lord_z", person=dict(p0="m2", p1="m1", p2="m3", p3="m1").get(id, id), state={**dict(cloth=dict(color=shirt), trim=shirt), **(dict(hat=True) if hat == "brim" else {})}, id=id, at=list(at), face=f, act=act, show="n", z=dict(medieval=dict(tunic=shirt, hose=legs, long="short"), hair="#17110d", hairStyle="messy", beardStyle="stubble" if id != "m2" else "none", beard="#17110d", skin="#9a6644", age=.4, eyes="#2a1a10", hat=hat), **k)
SIT = dict(seat=False, upright=True)
def JU(cast, cam, props=(), time="day", look=None, sun=(30, 44, 58), **j): return dict(set="jungle", time=time, look={"dof": .35, **(look or {})}, cast=cast, props=list(props), cam=cam, sun=list(sun), jungle=j)
def FALL(cast, cam, props=(), look=None, **f): return dict(set="freefall", time="day", look={"dof": .15, "particles": "none", **(look or {})}, cast=cast, props=list(props), cam=cam, fall=f)
def STORM(cam, **s): return dict(set="storm", time="day", look={"dof": .1, "particles": "none"}, cast=[], props=[], cam=cam, storm=s)
def CAB(cast, cam, **c): return dict(set="cabin", time="day", look={"dof": .4, "particles": "none"}, cast=cast, props=[], cam=cam, cabin=c)
ROW = P("seat_row", (0, 0, 0), belt=1); FELL = lambda **k: J((0, 0, -.05), 0, "sit", after=False, girl=dict(up=True, len=.3), mood="scream", grip=True, tilt=-.2, **{**SIT, **k})
W = (1.86, 0, -.52); N2 = (1.28, 0, -.52)   # window seat, middle seat
PAX = [MAN("p%d" % i, (x, 0, z), 0, "sit", shirt=s, **SIT) for i, (x, z, s) in enumerate([(-.7, -.52, "#8a4a3a"), (-1.28, -1.8, "#4a6a7a"), (.7, -1.8, "#c9b98a"), (1.86, -1.8, "#6a7a4a")])]
STR = dict(x=0, w=2.4, winding=1.1); RIV = dict(x=9.5, w=12, winding=.7)
WRECK = [P("seat_row", (.2, .28, -1.2), rot=[-38, 24, 14]), P("log", (-3.2, .1, -3.4), l=3.4)]
B = [
 ("You fall out of a *plane*. Two miles *up*. Still strapped to your *seat*.",
  FALL([FELL()], C([.8, 2.4, 3.0], [0, 1.0, .1], to=[-.4, 2.6, 2.4], fov=56, on="j"), [ROW], **{"from": 190, "to": 165}, spin=.7, clouds=.3),
  X("Two", FALL([FELL()], C([2.6, 7.6, 3.4], [.2, -1.2, .3], to=[1.4, 9.6, 2.6], fov=66, on="j"), [ROW], **{"from": 260, "to": 215}, spin=.9, clouds=.2),
    "strapped", FALL([FELL()], C([.75, 1.35, 1.75], [0, .72, .15], to=[.6, 1.3, 1.5], fov=44, on=[0, .8, .3]), [ROW], **{"from": 170, "to": 155}, spin=1.1, clouds=.3))),
 ("It's Christmas Eve, nineteen seventy-*one*. You're *Juliane*. You're *seventeen*. And your *mom* was sitting right next to you.",
  dict(set="map", time="day", look={"dof": .2, "particles": "none"}, cast=[], props=[], cam=C([0, 9.6, 3.2], [0, 0, .1], to=[0, 8.2, 2.7], fov=40, on=[0, 0, .1]), map=dict(view=[-75.1, -10.2, 13], places=[dict(n="LIMA", at=[-77.04, -12.05], t=.15, big=True, side="b"), dict(n="PUCALLPA", at=[-74.53, -8.38], t=1.1, big=True, side="t")], lands=[dict(n="PERU", at=[-75.6, -10.6], s=104)], route=dict(pts=[[-77.04, -12.05], [-76.0, -10.1], [-74.53, -8.38]], t0=.4, t1=1.8))),
  X("Juliane", CAB([J(W, -6, "sit", after=False, turn=.0, **SIT), MOM(N2, 0, **SIT)], C([1.35, 1.8, 1.35], [1.82, 1.66, -.5], to=[1.42, 1.78, 1.05], fov=38, on="j"), flash=[1.1]),
    "mom", CAB([J(W, -10, "sit", after=False, turn=-.5, **SIT), MOM(N2, 8, turn=.45, **SIT)] + PAX[2:], C([1.05, 1.8, 2.15], [1.55, 1.25, -.5], to=[1.2, 1.75, 1.75], fov=40, on="j"), flash=[.7]))),
 ("*Lightning* hits the plane. It breaks *apart*. And the *jungle* is coming *closer*.",
  STORM(C([25, 9, 41], [2, 0, -2], to=[22, 7, 36], fov=50, on=[0, 0, 0]), hit=.12),
  X("breaks", STORM(C([22, 9, -44], [3, 0, 0], to=[20, 7, -50], lookTo=[6, -3, -3], fov=52, on=[0, 0, 0]), hit=-1.2, **{"break": .15}, roll=.9),
    "jungle", FALL([], C([0, 1, .6], [0, -20, 0], to=[0, 1, .5], fov=62, on=[0, -20, 0]), **{"from": 190, "to": 26}, spin=.8, clouds=0, rain=False, fog=1500))),
 ("Then, *nothing*.", JU([], C([0, .35, 0], [.5, 12, -2.4], to=[.05, .37, 0], fov=60, on=[.4, 9, -2]), time="night", look={"particles": "none", "vignette": 1.4, "vol": 0}, clear=1.6, crown=4200, fill=0)),
 ("You open your *eyes*. It's *morning*. You're *alive*. You *yell* for your mom. Only the *jungle* answers.",
  JU([], C([0, .35, 0], [.6, 12, -2.6], to=[.1, .5, .2], lookTo=[.2, 9, -4], fov=58, on=[.4, 9, -2]), look={"vol": .05}, clear=1.6, gap=[.6, -2.4, 2.2]),
  X("alive", JU([J((0, 0, 1.1), 0, "lie", mood="fear")], C([.75, 2.1, .55], [0, .25, -.05], to=[.6, 1.75, .4], fov=40, on=[0, .3, -.05]), clear=2.6, gap=[0, 0, 3], fill=.5),
    "yell", JU([J((0, 0, 0), 6, "look", turn=.35, tilt=-.12, mood="scream")], C([.5, 1.85, 2.15], [0, 1.86, 0], to=[.4, 1.85, 1.85], fov=40, on="j"), clear=2.2),
    "Only", JU([J((0, 0, 0), 20, "look", turn=.5)], C([1.3, 5.2, 9.2], [0, 2.0, 0], to=[1.6, 7.6, 13], fov=50, on="j"), WRECK, clear=2.4, open=.3))),
 ("Your collarbone is *broken*. Your glasses are *gone*. And all you have to *eat* is a bag of *candy*.",
  JU([J((0, 0, 0), 14, "idle", mood="pain", hold="shoulder")], C([.7, 1.9, 2.7], [0, 1.5, 0], to=[.6, 1.85, 2.3], fov=40, on="j"), clear=2.4),
  X("glasses", JU([], C([.2, .85, .8], [0, .04, -.03], to=[.1, .68, .62], fov=40, on=[0, .05, 0]), [P("glasses", (0, .02, 0), face=25)], clear=1.4),
    "eat", JU([], C([.42, .95, .8], [0, .08, 0], to=[.26, .68, .56], fov=40, on=[0, .06, 0]), [P("candy", (0, .02, 0), face=-15)], clear=1.4, seed=8))),
 ("You hear *planes*. They're *looking* for you. But the trees *hide* you. Then, the planes stop *coming*.",
  JU([], C([0, 1.7, 0], [.4, 14, -5], to=[0, 1.7, .1], fov=52, on=[.4, 14, -5]), [P("search_plane", (-16, 46, -20), face=90, to=[16, 47, -16])], look={"vol": .03}, clear=1.6, gap=[.3, -4.2, 3.4]),
  X("looking", JU([J((0, 0, 0), 0, "wave", tilt=-.45, mood="fear")], C([.7, 1.0, 2.9], [0, 1.95, 0], to=[.6, 1.0, 2.6], fov=48, on="j"), clear=2.4, gap=[0, 0, 3]),
    "trees", FALL([], C([-3, 30, 34], [0, 2, -6], to=[3, 29, 32], fov=48, on=[0, 6, 0]), [P("search_plane", (-9, 5, 2), face=100, to=[2, 5.5, 0])], **{"from": 34, "to": 34}, spin=0, clouds=0, storm=False, rain=False),
    "Then", JU([J((0, 0, 0), 12, "look_down", mood="sad")], C([.75, 1.85, 2.5], [0, 1.5, 0], to=[.95, 1.9, 3.1], fov=40, on="j"), clear=2.4))),
 ("Your dad taught you one *rule*. Find *water*, and *follow* it. So you *walk*. *Day* after day.",
  JU([J((0, 0, 0), 10, "look", turn=.55, tilt=.1)], C([.35, 1.9, 2.2], [0, 1.86, 0], to=[.3, 1.9, 1.95], fov=40, on="j"), clear=2.2, seed=12),
  X("water", JU([], C([.5, .75, 3.6], [0, -.1, 0], to=[.2, .6, 2.4], fov=48, on=[0, 0, .4]), stream=dict(x=0, w=1.5, winding=.8), clear=0, seed=12),
    "walk", JU([J((.1, -.34, -2.2), 0, "walk", to=[.1, -.34, .9])], C([.6, 1.6, 6.2], [.1, 1.15, 0], to=[.5, 1.6, 6.6], fov=44, on="j"), stream=STR, clear=0),
    "Day", JU([J((.2, -.34, .6), 180, "limp", to=[.0, -.34, -1.5])], C([-.7, 2.1, 5.2], [.1, 1.2, -1], to=[-.6, 2.2, 5.0], fov=46, on="j"), time="sunset", sun=(-22, 26, -60), stream=STR, clear=0, seed=5, open=1.9))),
 ("The candy runs *out*. And in your *arm*, something is *moving*. *Maggots*.",
  JU([], C([.36, .8, .66], [0, .06, 0], to=[.24, .6, .48], fov=40, on=[0, .05, 0]), [P("candy", (0, .02, 0), face=-15, n=1, out=0)], clear=1.4, seed=8),
  X("arm", JU([J((0, 0, 0), 24, "look_down", turn=-.45, mood="fear", wounds=[dict(j="rSh", p=[-.043, -.17, .012], rot=[0, -1.25, 0], r=.026, dry=True, curve=.04, seed=5)])], C([-.9, 1.9, 2.3], [.05, 1.72, 0], to=[-.8, 1.85, 2.0], fov=40, on="j"), clear=2.2, seed=5),
    "moving", JU([J((0, 0, 0), 60, "idle", mood="fear", wounds=[dict(j="rSh", p=[-.043, -.17, .012], rot=[0, -1.25, 0], r=.026, dry=True, curve=.04, seed=5, grubs=11)])], C([-.55, 1.72, 1.0], [-.09, 1.54, .2], to=[-.34, 1.63, .66], fov=24, on=[-.09, 1.54, .21]), look={"dof": .5}, clear=2.2, seed=5))),
 ("Day *ten*. You can barely *stand*. Then you see a *boat*. You think you're *imagining* it.",
  JU([J((0, 0, 1.4), 35, "crawl", to=[.7, 0, 2.3], mood="pain", z=dict(gaunt=.25))], C([1.9, 1.15, 5.0], [.5, .5, 1.9], to=[2.1, 1.1, 5.1], fov=44, on="j"), clear=3.4, stream=RIV, river=True),
  X("boat", JU([], C([3.0, 2.3, 6.4], [5.3, .1, -.3], to=[3.3, 2.0, 5.0], fov=48, on=[5.2, .1, -1]), [P("boat_z", (5.3, -.1, -1.0), face=8), P("outboard", (5.62, -.12, 1.55), face=188, scale=.8)], clear=3, stream=RIV, river=True),
    "think", JU([J((0, 0, 0), 24, "look", turn=.15, mood="fear", z=dict(gaunt=.25))], C([.75, 1.85, 1.95], [.02, 1.88, 0], to=[.6, 1.85, 1.65], fov=40, on="j"), clear=2.6, stream=RIV, river=True))),
 ("The next day, *men* walk out of the forest. *Ninety-two* people were on that plane. *Only* you make it *home*.",
  JU([J((-.9, .74, -1.2), 20, "sit", seat=False, mood="fear", z=dict(gaunt=.25)), MAN("m1", (2.4, 0, -4.6), -40, to=[1.1, 0, -1.4], hat="brim"), MAN("m2", (3.9, 0, -5.4), -25, to=[2.3, 0, -2.6], shirt="#7f8f9a"), MAN("m3", (2.6, 0, -7.4), 0, to=[2.9, 0, -4.4], shirt="#a35a40")], C([3.0, 2.2, 5.8], [.9, 1.35, -1.8], to=[2.9, 2.1, 5.2], fov=58, on=[.6, 1.3, -1.4]), [P("hut", (-1.2, 0, -1.8), face=8)], clear=4.6, keep=[[3, -4, 2.2]]),
  X("Ninety-two", CAB([], C([0, 2.75, -8.0], [0, 1.25, -1], to=[0, 2.65, -7.2], fov=60, on=[0, 1.4, -3.5]), full=True, flash=[.4], dark=1.0),
    "Only", JU([J((8.6, .02, .3), 200, "sit", seat=False, upright=True, turn=.0, z=dict(gaunt=.2)), MAN("m1", (8.75, .02, -1.2), 196, "sit", hat="brim", seat=False)], C([5.6, 2.2, 5.6], [8.6, .9, -1.2], to=[5.0, 3.4, 8.4], fov=44, on="j"), [P("boat_z", (8.7, -.12, -.5), face=6)], time="sunset", sun=(30, 24, -70), clear=2, stream=dict(x=8.7, w=12, winding=.7), river=True))),
 ("So what would *you* do? *Stay* by the wreck, or *walk*?",
  JU([J((0, 0, 0), 4, "idle", mood="calm")], C([.3, 1.9, 2.3], [0, 1.86, 0], to=[.25, 1.9, 1.95], fov=40, on="j"), clear=2.4, seed=12),
  X("Stay", JU([J((-.5, 0, .5), 40, "crouch", mood="sad")], C([1.9, 1.9, 5.2], [0, .7, -.6], to=[1.7, 1.8, 4.8], fov=46, on="j"), WRECK, clear=2.8),
    "walk", JU([J((.1, -.34, 1.2), 180, "walk", to=[0, -.34, -3.4])], C([-.4, 2.0, 5.4], [.1, 1.2, -1], to=[-.4, 2.1, 4.9], fov=46, on="j"), stream=STR, clear=0))),
]
beats = [dict(text=b[0], s3d=b[1], **(b[2] if len(b) > 2 else {})) for b in B]
# continuity: her dress and skin get dirtier and more worn day after day (24 Dec 1971 -> found on day 11)
import sys; sys.path.insert(0, os.path.join(H, "..", "..", "engine")); from continuity import Track
beats = cp(beats); Track("juliane", {1: dict(dirt=.32, tear=.45, oneShoe=True), 4: dict(dirt=.5, tear=.7, oneShoe=True), 10: dict(dirt=.8, tear=1.0, oneShoe=True), 11: dict(dirt=.7, tear=1.0, oneShoe=True)}).apply(beats, [None, None, None, None, 1, 1, 2, 4, 8, 10, 11, 11])
sfx = {}
ep = dict(episode=4, title="She Fell 2 Miles", series=dict(name="TRUE STORY", label="JULIANE KOEPCKE · 1971", file="True_Story_04_Juliane_60"), parts=[dict(tt_hook="SHE FELL 2 MILES.", tt2=dict(hook="SHE FELL 2 MILES.", tag="BASED ON A TRUE STORY", beats=[]), end_card="WOULD YOU STAY\\NOR WALK?", beats=beats)])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1)
if not os.path.exists(os.path.join(H, "sfx.json")): json.dump(sfx, open(os.path.join(H, "sfx.json"), "w"), indent=1)
print(sum(len(b[0].split()) for b in B), "words", sum(1 + len(b[2]["cuts"]) if len(b) > 2 else 1 for b in B), "shots")
