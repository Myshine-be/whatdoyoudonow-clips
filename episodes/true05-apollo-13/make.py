"""TRUE STORY #5 - APOLLO 13, one story in 4 parts (script approved by Mo 26/12/2026 01:07). Facts: research.md, text: script_long.md
Respect: Haise is alive; Lovell and Swigert died. Real quotes only. The three men are told apart by hair and place, no real portraits."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "engine")); from continuity import check
cp = lambda x: json.loads(json.dumps(x)); P = lambda type, at=(0, 0, 0), **k: dict(type=type, at=list(at), **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None, **k): return {**{q: v for q, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on or look)]).items() if v is not None}, **k}
NAMES = dict(l="lovell", f="haise", j="swigert", k="flight", c="ctrl1", d="ctrl2")
def M(w, at, f=180, act="idle", fl=1, id=None, **k): return dict(kind="lord_z", person=NAMES[w], id=id or w, at=list(at), face=f, act=act, show=k.pop("show", "n"), **({"float": fl} if fl else {}), **k)
def S(set, cast, cam, props=(), look=None, **k): return dict(set=set, time=k.pop("time", "day"), look={"dof": .4, "particles": "none", **({"sat": .9} if set in ("odyssey", "aquarius") else {}), **(look or {})}, cast=cast, props=list(props), cam=cam, **k)
def O(cast, cam, props=(), look=None, **ship): return S("odyssey", cast, cam, props, look, ship=dict({"power": 1}, **ship))
def Q(cast, cam, props=(), look=None, **ship): return S("aquarius", cast, cam, props, look, ship=dict({"power": .6}, **ship))
def TUN(cast, cam, **ship): return S("tunnel", cast, cam, ship=dict({"power": .8}, **ship))
def G(kind, a, b, dur=2.0, cam=None, **ship): return S("gaugeset", [], cam or C([.25, 1.75, 2.75], [0, 1.6, 0], to=[.12, 1.68, 2.35], fov=40, on=[0, 1.6, 0]), gauge={"kind": kind, "from": a, "to": b, "dur": dur}, ship=dict({"power": 1}, **ship))
def SUN(cam, side=1, up=.55):   # the sun stands beside the camera, so the ship is lit and still has a shadow side
    a, b = cam["from"], cam["look"]; f = [a[i] - b[i] for i in range(3)]; h = (f[0] ** 2 + f[2] ** 2) ** .5 or 1; n = (h * h + f[1] ** 2) ** .5; return [round(80 * (f[0] / n * .85 + side * f[2] / h * .5), 1), round(80 * (f[1] / n * .4 + up), 1), round(80 * (f[2] / n * .85 - side * f[0] / h * .5), 1)]
def SP(cam, props, look=None, side=1, up=.55, **o): return S("orbit", [], cam, props, look, orbit=o, sun=SUN(cam, side, up))
def HO(cast, cam, light=24, **k): return S("houston", cast, cam, houston=dict(light=light, **k))
def WS(cast, cam, props): return S("workshop", cast, cam, props)
def EN(cam, **e): return S("entry", [], cam, entry=e, look={"dof": 0})
X = dict(f=-.95, l=0, j=.95); X3 = dict(f=(-.44, .72), l=(0, .1), j=(.44, .72))   # a tall picture is narrow: for the three together they float close to each other
def seat(w, z=.35, **k): return M(w, (X[w], 0, z), 180, **k)
def ALL(**k): return [M(w, (X3[w][0], .05 if w != "l" else -.04, X3[w][1]), 180 + dict(f=6, l=0, j=-6)[w], **k) for w in "flj"]
def FC(w, dx=.22, y=2.24, z=-.72, zf=-.58, fov=36, **k): return C([X[w] * .92 + dx, y, z], [X[w], 2.16, .35], to=[X[w] * .92 + dx * .6, y, zf], fov=fov, on=w, **k)
AL = dict(alarm=True); SHK = dict(shake=2.4)
SH = lambda **k: P("apollo", (0, 0, 0), **{"tilt": 32, **k}); BL = dict(blown=True, bay=40)
PANEL = lambda **k: C([.15, 1.85, -.1], [0, 1.25, -1.3], to=[.08, 1.78, -.35], fov=52, on=[0, 1.2, -1.25], **k)
WIN = lambda s=1, **k: C([s * .28, 1.95, -.35], [s * .72, 2.28, -1.45], to=[s * .42, 2.05, -.62], fov=44, on=[s * .72, 2.28, -1.45], **k)
AWIN = lambda s=1, **k: C([s * .5, 2.4, .45], [s * .72, 2.68, -1.3], to=[s * .58, 2.45, -.1], fov=50, on=[s * .72, 2.7, -1.3], **k)
def AQ(w, at=(0, 0, .35), dx=.3, fov=38, d=1.12, y=2.24, **k): return C([at[0] + dx, y, at[2] - d], [at[0], 2.14, at[2]], to=[at[0] + dx * .7, y, at[2] - d + .14], fov=fov, on=w, **k)
sit = lambda w, x, k=0, **q: M(w, (x + .2, .7 * k, -3.1 * k - 1.12), 0, "sit", 0, id=q.pop("id", "%s%d" % (w, k)), seat=False, upright=True, **q)
HS = dict(state=dict(headset=True))
CREW = [sit("c", -2.6, 1, tilt=-.1, **HS), sit("d", 0, 1, tilt=-.15, **HS), sit("c", 2.6, 1, id="c9", **HS)]
FLT = lambda **k: M("k", (.2, 0, -1.05), 0, k.pop("act", "look"), 0, **HS, **k)
FLC = lambda **k: C([.62, 2.3, .95], [.18, 2.08, -1.05], to=[.5, 2.28, .7], fov=36, on="k", **k)
BACK = lambda cam=None, **k: HO([M("k", (.2, 1.4, -7.3), 0, "look", 0, **HS), sit("c", -2.6, 1, **HS), sit("d", 2.6, 1, **HS)], cam or C([.95, 4.05, -9.3], [0, 2.6, 2], to=[.8, 3.95, -8.8], fov=54, on=[0, 2.6, 2]), **k)
TAB = [P("taperoll", (.75, 1.125, .25)), P("sock", (-1.0, 1.125, .3), face=30), P("plasticbag", (-.5, 1.125, .35)), P("roundcan", (1.15, 1.125, -.1)), P("cards", (.35, 1.125, .45))]
ENG = [M("c", (-.75, 0, -1.15), 8, "look_down", 0, mood="focus"), M("d", (.7, 0, -1.1), -8, "look_down", 0, mood="focus")]
BOX = lambda st, at=(0, 1.75, -.12), **k: P("scrubber", at, stage=st, face=20, **k)
COLD = dict(power=.35, frost=.75, breath=[[0, 2.06, .12]])
EARTH = dict(earth=[-160, 46, -420, 52]); MOONB = dict(moon=[-130, -190, -260, 210])

B1 = [
 ("A *bang* shakes your whole ship. You're two hundred thousand *miles* from Earth. And something *behind* you just blew up.",
  SP(C([17, 5, -11], [1.5, 1.2, -3.5], to=[18.5, 5.6, -12.5], fov=42, on=[0, 0, 0], shake=1.2), [SH(face=20, **BL, vent=1.4)], burst=[2.5, 2.5, -4.5], at=.04, dir=[.8, .7, -.2]),      # second 1: the explosion itself
  "whole", O(ALL(mood="surprise"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l", shake=2, calm=1.1), flicker=True, alarm=True, alarmAt=.2),
  "miles", SP(C([15, 7, 34], [0, 0, -2], to=[22, 10, 48], fov=44, on=[0, 0, 0]), [SH(face=70, **BL, vent=1)], **EARTH),
  "behind", SP(C([13, 9, -15], [0, 0, -2], to=[15, 10, -18], fov=50, on=[0, 0, 0], shake=2.5), [SH(face=20, **BL, vent=1.6)], burst=[2.5, 2.5, -4.5], at=.12, dir=[.8, .7, -.2])),
 ("It's April *thirteenth*, nineteen seventy. You're Jim *Lovell*. You're the *commander* of Apollo 13. And in two days, you're supposed to *walk* on the Moon.",
  SP(C([26, 8, 30], [2, 0, 0], to=[20, 6, 26], fov=42, on=[0, 0, 0]), [SH(face=62)], side=-1, up=.2, **EARTH),
  "Lovell", O([seat("l", mood="smile")], FC("l")),
  "commander", O([M("l", (-.30, 0, .1), 180)], C([.35, 2.45, 1.25], [0, 1.65, -1.2], to=[.28, 2.42, 1.05], fov=60, on=[0, 1.7, -1.1]), couch=False),
  "walk", S("lunar", [], sun=[60, 34, 62], cam=C([9, 1.7, 15], [-3, 4.2, -8], to=[7, 1.8, 12], fov=52, on=[-3, 3.4, -8]), props=[P("apollo", (-3, 7.35, -9), rot=[90, 0, 20], csm=False)], look={"dof": 0})),
 ("There are *three* of you. You. *Fred*. And *Jack*, who wasn't even supposed to be here. The *other* guy might get sick, so they *swapped* him out, right before launch. He *never* got sick.",
  O(ALL(mood="smile"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l")),
  "Fred", O([seat("f", mood="smile")], FC("f", dx=.25)),
  "Jack", O([seat("j", mood="neutral")], FC("j", dx=-.25)),
  "other", HO([M("d", (.2, 0, -1.05), 0, "look", 0, mood="sad")] + CREW[:1], C([.75, 2.25, .9], [.2, 2.05, -1.05], to=[.62, 2.22, .7], fov=38, on="d")),
  "swapped", O([M("j", (.05, 0, .25), 180, mood="focus"), M("f", (-.42, .02, .9), 176)], C([.2, 2.3, -1.05], [.0, 2.08, .4], to=[.16, 2.28, -.9], fov=56, on="j"), couchZ=1.3),
  "never", BACK()),
 ("Nine minutes *ago*, you were on *camera*, saying goodnight to Earth. Then *Houston* asks Jack for one small thing. Turn on a *fan*, in a tank. Just *routine*.",
  Q([M("f", (-.33, 0, .5), 180, mood="smile"), M("l", (.30, 0, .6), 180, mood="smile", talk=True)], C([.06, 2.3, -1.12], [0, 2.02, .5], to=[.04, 2.28, -1.0], fov=68, on="l"), [P("tvcam", (.10, 1.66, -.40), face=5, scale=.9)], power=1),
  "camera", Q([M("l", (0, 0, .55), 180, mood="smile", talk=True)], C([.32, 2.24, -.62], [0, 2.12, .55], to=[.26, 2.22, -.5], fov=42, on="l"), [P("tvcam", (.17, 1.86, -.12), face=10, scale=.8)], power=1),
  "Houston", HO([sit("c", 0, 0, tilt=-.22, talk=True, **HS)] + CREW, C([.95, 2.25, .75], [.2, 1.72, -1.1], to=[.8, 2.2, .6], fov=42, on="c0")),
  "fan", O([seat("j", z=-.32, mood="focus", reach=dict(r=[1.02, 1.38, -1.0], at=.15, pose="point"))], C([.35, 2.05, -.35], [1.0, 1.42, -1.05], to=[.45, 1.98, -.45], fov=50, on=[1.0, 1.4, -1.0]), couch=False),
  "routine", O([seat("j", mood="neutral")], FC("j", dx=-.2, zf=-.66))),
 ("*Bang*.",
  O(ALL(mood="surprise"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l", shake=2.4, calm=1.6), flicker=True, alarm=True, alarmAt=.25)),
 ("*Lights* flash. The *alarm* goes off. And you *say*: \"Houston, we've had a *problem*.\"",
  O([], PANEL(shake=1.4), **AL),
  "alarm", O([M("f", (-.34, .02, .55), 184, mood="fear"), M("l", (.26, 0, .25), 180, mood="fear", turn=.4)], C([.04, 2.3, -1.12], [0, 2.08, .4], to=[.02, 2.28, -1.0], fov=62, on="l", shake=1.2), **AL),
  "say", O([seat("l", mood="determined", talk=True)], FC("l", dx=.16, shake=.6), **AL),
  "problem", HO([FLT(moods=[[0, "focus"], [.25, "surprise"]])] + CREW, FLC())),
 ("You *look* at the oxygen. One *tank* says zero. The *other* one is dropping.",
  O([seat("l", moods=[[0, "focus"], [.5, "fear"]], tilt=.12)], FC("l", dx=-.22), **AL),
  "tank", G("o2", .66, .60, cam=C([.9, 1.35, 2.0], [.42, 1.28, 0], to=[.7, 1.3, 1.6], fov=34, on=[.4, 1.3, 0]), alarm=True),
  "other", G("o2", .60, .34, cam=C([-.5, 1.75, 2.3], [-.22, 1.6, 0], to=[-.4, 1.68, 1.7], fov=36, on=[-.25, 1.6, 0]), alarm=True)),
 ("So you *float* to the window. And you see a white *cloud*, streaming out into space.",
  O([M("l", (.15, 0, .55), 180, mood="fear", to=[.5, .06, -.25])], C([-.55, 2.45, 1.0], [.45, 2.15, -1.0], to=[-.42, 2.4, .85], fov=56, on="l"), couch=False, window="vent"),
  "cloud", O([], WIN(1), window="vent")),
 ("That's *not* smoke. That's your *oxygen*. It makes your *power*. It makes your *water*. And you can't *stop* it.",
  O([M("l", (.5, .06, -.12), 180, moods=[[0, "confused"], [.6, "fear"]])], C([.98, 2.36, -1.12], [.5, 2.2, -.12], to=[.9, 2.34, -1.0], fov=44, on="l"), couch=False, window="vent"),
  "oxygen", SP(C([15, 8, 10], [1, 0, -2], to=[12, 7, 7], fov=48, on=[0, 0, 0]), [SH(face=30, **BL, vent=1)], **EARTH),
  "power", O(ALL(mood="fear"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l"), off=[.2, 1.3], min=.35),
  "water", O([], PANEL(), off=[.0, 1.0], min=.45, **AL),
  "stop", G("o2", .34, .16, cam=C([-.5, 1.55, 2.0], [-.22, 1.42, 0], to=[-.38, 1.45, 1.5], fov=36, on=[-.25, 1.4, 0]), alarm=True)),
 ("Your ship is *dying*. And there's *nowhere* to land.",
  SP(C([10, 4, 24], [0, 0, 0], to=[22, 9, 52], fov=46, on=[0, 0, 0]), [SH(face=80, **BL, vent=.8)], **EARTH),
  "nowhere", O([seat("l", mood="fear")], FC("l", dx=.08, fov=30), power=.45)),
]
B2 = [
 ("*Fifteen* minutes. That's all the *power* you've got left. Then this ship goes *dark*. And there's only *one* place to go.",
  O(ALL(mood="fear"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l"), power=.6, **AL),
  "power", G("o2", .24, .10, cam=C([-.5, 1.5, 2.1], [-.22, 1.32, 0], to=[-.4, 1.4, 1.6], fov=36, on=[-.25, 1.3, 0]), alarm=True),
  "dark", O([seat("l", mood="fear")], FC("l", dx=.2), power=.8, off=[.1, .8], min=.12),
  "one", TUN([], C([.1, 2.05, 2.0], [0, 2.0, -3], to=[0, 2.0, .6], fov=60, on=[0, 2, -2]), power=.5)),
 ("The *lander*. *Aquarius*. The little ship that was going to put *you* on the Moon. It's made for *two* men, for two days. You're *three*. And home is *four* days away.",
  SP(C([14, 5, 20], [2.5, 0, 6], to=[11, 4, 16], fov=46, on=[2, 0, 6]), [SH(face=20, **BL)]),
  "Aquarius", Q([], C([.35, 2.3, 1.35], [-.1, 1.9, -1.2], to=[.25, 2.25, 1.1], fov=62, on=[0, 2.0, -1.2]), power=.8),
  "you", S("lunar", [], sun=[60, 34, 62], cam=C([-11, 1.6, 7], [-3, 4.0, -9], to=[-9, 1.7, 5], fov=50, on=[-3, 3.4, -9]), props=[P("apollo", (-3, 7.35, -9), rot=[90, 0, 20], csm=False)], look={"dof": 0}),
  "two", Q([M("l", (-.32, 0, .2), 180), M("f", (.32, 0, .35), 180)], C([.1, 2.36, -1.1], [0, 2.08, .3], to=[.06, 2.34, -1.02], fov=68, on="l"), power=.8),
  "three", Q([M("l", (-.36, 0, .12), 184, mood="fear"), M("f", (.38, 0, .2), 176, mood="fear"), M("j", (.02, .12, .85), 180, mood="fear")], C([.05, 2.36, -1.12], [0, 2.08, .4], to=[.02, 2.34, -1.05], fov=72, on="j"), power=.8),
  "four", SP(C([14, 6, 30], [0, 0, 0], to=[17, 8, 40], fov=42, on=[0, 0, 0]), [SH(face=75, **BL)], earth=[-190, 60, -640, 40])),
 ("You *float* through the tunnel. *Behind* you, Jack turns off the ship. *Switch* by switch.",
  TUN([M("l", (0, .02, -2.0), 0, to=[0, .06, .1], mood="determined")], C([.15, 2.1, 2.1], [0, 2.05, -1.5], to=[.1, 2.1, 1.9], fov=56, on="l")),
  "Behind", O([seat("j", z=-.32, mood="sad", reach=dict(r=[1.02, 1.42, -1.0], at=.1, pose="point"))], C([.3, 2.05, -.35], [1.0, 1.5, -1.05], to=[.4, 1.98, -.45], fov=54, on=[1.0, 1.45, -1.0]), off=[.5, 2.6], min=.15, couch=False),
  "Switch", O([], PANEL(), power=.8, off=[.1, 1.6], min=.1)),
 ("And you *can't* just turn around. So you do the *last* thing you want to do. You *keep* going. Toward the *Moon*. You let it *swing* you around, and throw you back *home*.",
  Q([M("l", (-.4, 0, .1), 180, mood="determined")], AQ("l", (-.4, 0, .1)), power=.7),
  "last", BACK(dot=[1000, 186]),
  "keep", SP(C([-12, 6, -26], [0, 0, 6], to=[-11, 5, -22], fov=48, on=[0, 0, 0]), [SH(face=0, **BL)], moon=[30, 6, 300, 44]),
  "Moon", Q([], AWIN(-1), window="moon", power=.7),
  "swing", SP(C([18, 6, 24], [0, 0, 0], to=[13, 5, 27], fov=46, on=[0, 0, 0]), [SH(face=100, **BL)], mrate=.05, **MOONB),
  "home", SP(C([-9, 4, 26], [0, 0, 0], to=[-8, 4, 23], fov=46, on=[0, 0, 0]), [SH(face=170, **BL)], earth=[60, 40, -500, 34])),
 ("And *there* it is. So *big* that it fills the whole window. You *trained* for years to walk down there. And now you fly right *past* it.",
  Q([M("l", (-.55, 0, -.05), 172, mood="surprise"), M("f", (.55, 0, .05), 188, mood="surprise")], C([.05, 2.4, 1.5], [0, 2.35, -1.2], to=[.02, 2.4, 1.3], fov=60, on=[0, 2.5, -1.1]), window="moon", power=.4),
  "big", Q([], C([-.5, 2.3, .15], [-.75, 2.72, -1.3], to=[-.62, 2.5, -.45], fov=52, on=[-.75, 2.7, -1.3]), window="moon", t0=3, power=.4),
  "trained", S("lunar", [], sun=[-70, 20, -24], cam=C([0, 1.9, 10], [-1, 1.2, -20], to=[0, 2.1, 7], fov=54, on=[0, 1, -10]), look={"dof": 0}, lunar=dict(earth=[-30, 150, -420])),
  "past", Q([M("l", (-.5, 0, .0), 180, mood="sad", gaze=[.2, .1])], AQ("l", (-.5, 0, .0), dx=.35, d=1.0), window="moon", power=.4)),
 ("*Behind* the Moon, the radio goes *silent*. You're *farther* from Earth than any human has ever been. And *nobody* beats that for fifty-six years.",
  SP(C([20, 8, 30], [0, 0, 0], to=[16, 6, 26], fov=46, on=[0, 0, 0]), [SH(face=110, **BL)], moon=[60, -120, -330, 240]),
  "silent", HO([FLT(mood="focus")] + CREW, FLC()),
  "farther", SP(C([10, 5, 22], [0, 0, 0], to=[34, 16, 74], fov=48, on=[0, 0, 0]), [SH(face=110, **BL)], moon=[-150, -260, -420, 260]),
  "nobody", Q([M("f", (-.32, 0, .3), 180, mood="sad"), M("l", (.32, 0, .2), 180, mood="focus")], C([-.05, 2.35, -1.1], [0, 2.08, .3], to=[-.02, 2.33, -1.02], fov=68, on="l"), power=.3)),
 ("Then you *light* the engine of the lander. It was made to put you *down* on the Moon. *Now* it has to push you home.",
  Q([M("l", (-.35, 0, -.25), 180, mood="determined", reach=dict(r=[-.12, 1.52, -.95], at=.1, pose="point"))], C([.55, 2.25, .55], [-.15, 1.65, -1.0], to=[.48, 2.2, .4], fov=52, on=[-.15, 1.6, -1.0], shake=1.2), power=.8),
  "down", SP(C([16, 5, 34], [3, 0, 9], to=[14, 4, 28], fov=46, on=[2, 0, 8], shake=1.0), [P("apollo", (0, 0, 0), face=30, burn=True, **BL)], **MOONB),
  "Now", Q([M("l", (-.32, 0, .2), 180, mood="determined"), M("f", (.33, 0, .3), 180, mood="fear")], C([.08, 2.35, -1.1], [0, 2.08, .3], to=[.05, 2.33, -1.02], fov=68, on="l", shake=1.6), power=.8)),
 ("It *works*. You're going *home*.",
  Q([M("l", (-.4, 0, .1), 180, moods=[[0, "hope"], [.3, "relief"]])], AQ("l", (-.4, 0, .1)), power=.8),
  "home", SP(C([-9, 4, -22], [0, 0, 2], to=[-8, 3.4, -19], fov=46, on=[0, 0, 0]), [SH(face=0, **BL)], earth=[60, 30, 470, 40])),
 ("But in *Houston*, somebody is looking at one *number*. And it's going *up*.",
  HO([sit("c", 0, 0, mood="focus", **HS)] + CREW, C([1.0, 2.25, .75], [.2, 1.72, -1.1], to=[.8, 2.2, .55], fov=42, on="c0")),
  "number", G("co2", .20, .30, cam=C([.0, 1.75, 2.6], [0, 1.65, 0], to=[0, 1.7, 2.3], fov=42, on=[0, 1.6, 0])),
  "up", G("co2", .32, .56, cam=C([-.1, 1.62, 2.0], [0, 1.6, 0], to=[-.05, 1.6, 1.75], fov=42, on=[0, 1.6, 0]))),
 ("It's the *air*. Every *breath* you take is making it *worse*.",
  Q([M("l", (-.36, 0, .12), 184, mood="exhausted"), M("f", (.38, 0, .2), 176, mood="exhausted"), M("j", (.02, .12, .85), 180, mood="exhausted")], C([.05, 2.36, -1.12], [0, 2.08, .4], to=[.02, 2.34, -1.05], fov=72, on="j"), power=.45),
  "breath", Q([M("l", (0, 0, .1), 180, mood="dazed")], AQ("l", (0, 0, .1), dx=.12, d=.92, fov=34), power=.45, frost=.35, breath=[[0, 2.05, -.12]]),
  "worse", G("co2", .54, .74, cam=C([.35, 1.7, 1.7], [.1, 1.65, 0], to=[.25, 1.66, 1.45], fov=40, on=[.1, 1.6, 0]), alarm=True)),
]
B3 = [
 ("Hold your *breath*. The *air* in here is turning into *poison*. And it comes from *you*.",
  Q([M("l", (0, 0, .1), 180, mood="fear")], AQ("l", (0, 0, .1), dx=.15, d=.95, fov=36), power=.4, frost=.5, breath=[[0, 2.05, -.12]]),
  "poison", G("co2", .60, .80, cam=C([.35, 1.7, 1.9], [.1, 1.65, 0], to=[.2, 1.66, 1.5], fov=40, on=[.1, 1.6, 0]), alarm=True),
  "you", Q([M("l", (-.36, 0, .12), 184, mood="exhausted"), M("f", (.38, 0, .2), 176, mood="fear"), M("j", (.02, .12, .85), 180, mood="exhausted")], C([.05, 2.36, -1.12], [0, 2.08, .4], to=[.02, 2.34, -1.05], fov=72, on="j"), power=.45, frost=.5)),
 ("Three *men*, breathing out, in a ship for *two*. The *filters* are filling up. When they're *full*, you get sleepy. And then you don't wake *up*.",
  Q([M("j", (-.32, 0, .2), 180, mood="dazed"), M("f", (.33, 0, .35), 180, mood="exhausted")], C([.0, 2.33, -1.1], [0, 2.08, .3], to=[0, 2.31, -1.0], fov=68, on="j"), power=.45, frost=.5),
  "two", SP(C([16, 5, 20], [2.5, 0, 6], to=[13, 4, 18], fov=46, on=[2, 0, 6]), [SH(face=20, **BL)]),
  "filters", Q([], C([.25, 2.15, -.9], [0, 1.9, .2], to=[.18, 2.1, -.72], fov=60, on=[0, 1.9, .2]), [P("roundcan", (0, 1.66, .2), scale=1.2, rot=[-12, 0, 8])], power=.6),
  "full", Q([M("j", (0, 0, .2), 180, moods=[[0, "exhausted"], [.7, "dazed"]])], AQ("j", (0, 0, .2), dx=-.18, d=1.0), power=.45, frost=.4),
  "up", Q([M("j", (0, 0, .2), 180, mood="sleep", tilt=.2)], AQ("j", (0, 0, .2), dx=-.1, d=.9, fov=34), power=.25, frost=.4)),
 ("There are *more* filters. In the *dead* ship. But those are *square*. And the holes in here are *round*.",
  TUN([M("j", (0, .06, .1), 180, to=[0, .02, -1.9], mood="determined")], C([.15, 2.2, 2.2], [0, 2.05, -2], to=[.1, 2.15, 1.9], fov=56, on="j"), power=.25, torch=True, torchAt=[0, 2, -3]),
  "dead", O([M("j", (.1, 0, -.2), 0, mood="focus")], C([.5, 2.35, .95], [.05, 2.05, -.4], to=[.42, 2.3, .8], fov=52, on="j"), power=.03, frost=.8, torch=True, torchAt=[.1, 2.0, -.5], couch=False),
  "square", Q([], C([.28, 2.05, -.88], [0, 1.95, .1], to=[.2, 2.02, -.72], fov=66, on=[0, 1.95, .1]), [P("scrubber", (0, 1.76, .1), stage=0, face=202)], power=.8),
  "round", Q([], C([.3, 2.05, -.95], [0, 1.95, .3], to=[.2, 2.0, -.7], fov=60, on=[0, 1.95, .3]), [P("roundhole", (0, 1.95, .3), face=180)], power=.8)),
 ("A square *box*. A round *hole*. And your *life* in between.",
  Q([], C([.25, 2.1, -.7], [0, 1.96, .1], to=[.16, 2.06, -.52], fov=66, on=[0, 1.95, .1]), [P("scrubber", (0, 1.76, .1), stage=0, face=215)], power=.8),
  "hole", Q([], C([.1, 2.0, -.6], [0, 1.95, .3], to=[.02, 1.96, -.25], fov=60, on=[0, 1.95, .3]), [P("roundhole", (0, 1.95, .3), face=180)], power=.8),
  "life", Q([M("l", (0, 0, .1), 180, mood="fear")], AQ("l", (0, 0, .1), dx=.2, d=.9, fov=34), power=.5, frost=.4)),
 ("So in *Houston*, they start *building*. With only the things you have on *board*. Plastic *bags*. *Cardboard*. *Tape*. Even a *sock*.",
  HO([FLT(mood="determined", talk=True)] + CREW, FLC()),
  "building", WS(ENG, C([.5, 2.2, 2.7], [0, 1.6, -.4], to=[.35, 2.1, 2.3], fov=48, on="c"), TAB + [P("scrubber", (0, 1.125, -.1), stage=0, face=15)]),
  "board", WS(ENG, C([0, 3.4, 1.35], [0, 1.1, .1], to=[0, 3.1, 1.2], fov=50, on=[0, 1.1, .1]), TAB + [P("scrubber", (0, 1.125, -.1), stage=0, face=15)]),
  "bags", WS([], C([-.25, 1.95, 1.25], [-.5, 1.12, .3], to=[-.32, 1.85, 1.1], fov=36, on=[-.5, 1.12, .3]), TAB),
  "Cardboard", WS([], C([.75, 1.95, 1.4], [.38, 1.12, .42], to=[.66, 1.85, 1.22], fov=34, on=[.38, 1.12, .42]), TAB),
  "Tape", WS([], C([1.05, 1.62, 1.0], [.76, 1.15, .27], to=[.98, 1.55, .86], fov=30, on=[.75, 1.15, .26]), TAB),
  "sock", WS([], C([-.62, 1.8, 1.05], [-.97, 1.14, .3], to=[-.7, 1.7, .92], fov=32, on=[-.97, 1.14, .3]), TAB)),
 ("Then they *read* it to you, over the *radio*. *Step* by step. You *cut*. You *fold*. You *tape*. It looks like *trash*.",
  HO([sit("c", 0, 0, tilt=-.22, talk=True, act_=0, **HS)] + CREW, C([.85, 2.2, .7], [.2, 1.74, -1.1], to=[.72, 2.16, .52], fov=38, on="c0")),
  "radio", Q([M("l", (-.3, 0, .15), 180, mood="focus")], AQ("l", (-.3, 0, .15), dx=.3), [P("checklist", (.1, 1.72, -.25), face=160, w=.3, h=.4)], power=.6),
  "Step", Q([M("j", (0, 0, .5), 180, mood="focus", tilt=.25)], C([.28, 2.35, -.95], [0, 1.9, .2], to=[.22, 2.32, -.82], fov=62, on="j"), [BOX(0, (0, 1.36, .02), scale=.85)], power=.7),
  "cut", Q([], C([.35, 2.15, -.85], [0, 1.8, .1], to=[.28, 2.1, -.72], fov=66, on=[0, 1.8, .1]), [P("scrubber", (0, 1.55, .1), stage=1, face=200)], power=.8),
  "fold", Q([], C([-.35, 2.15, -.85], [0, 1.85, .1], to=[-.28, 2.1, -.72], fov=66, on=[0, 1.85, .1]), [P("scrubber", (0, 1.55, .1), stage=2, face=165)], power=.8),
  "tape", Q([], C([.3, 2.2, -.85], [0, 1.85, .1], to=[.22, 2.12, -.7], fov=66, on=[0, 1.85, .1]), [P("scrubber", (0, 1.55, .1), stage=3, face=205)], power=.8),
  "trash", Q([M("j", (-.36, 0, .62), 176, mood="confused", tilt=.22), M("l", (.36, 0, .66), 184, mood="focus", tilt=.22)], C([.06, 2.42, -1.15], [0, 1.88, .3], to=[.05, 2.38, -1.05], fov=70, on="j"), [BOX(9, (0, 1.36, .12), scale=.8)], power=.7)),
 ("You turn it *on*. And you *wait*. And the *number* goes down.",
  Q([M("l", (-.3, 0, -.15), 180, mood="focus", reach=dict(r=[-.05, 1.55, -.95], at=.1, pose="point"))], C([.5, 2.2, .4], [-.1, 1.6, -1.0], to=[.42, 2.15, .3], fov=50, on=[-.1, 1.55, -1.0]), power=.6),
  "wait", Q([M("l", (-.36, 0, .12), 184, mood="fear"), M("f", (.38, 0, .2), 176, mood="fear"), M("j", (.02, .12, .85), 180, mood="focus")], C([.05, 2.36, -1.12], [0, 2.08, .4], to=[.02, 2.34, -1.05], fov=72, on="j"), power=.6),
  "number", G("co2", .78, .22, 1.5, cam=C([0, 1.72, 2.4], [0, 1.65, 0], to=[0, 1.68, 2.1], fov=42, on=[0, 1.6, 0]))),
 ("You can *breathe*.",
  Q([M("l", (0, 0, .1), 180, moods=[[0, "hope"], [.35, "relief"]])], AQ("l", (0, 0, .1), dx=.18, d=1.0), power=.7)),
 ("But now it's *cold*. There's no power for *heat*. *Water* runs down the walls. You put on your Moon *boots*. The boots for a walk you'll *never* take.",
  Q([M("f", (.3, 0, .1), 180, mood="exhausted", posture="cold")], AQ("f", (.3, 0, .1), dx=-.2), power=.22, frost=.9, breath=[[.3, 2.05, -.12]]),
  "heat", O([], C([.1, 2.0, .6], [0, 1.6, -1.3], to=[.05, 1.95, .35], fov=60, on=[0, 1.7, -1.2]), power=.0, frost=1, sun=14, couch=False),
  "Water", Q([], C([-1.1, 1.95, .35], [-1.86, 1.8, -.1], to=[-1.25, 1.9, .2], fov=40, on=[-1.84, 1.8, -.1]), power=.5, frost=.9, sun=14),
  "boots", Q([], C([.45, 1.95, -.95], [0, 1.6, .1], to=[.35, 1.9, -.78], fov=66, on=[0, 1.6, .1]), [P("moonboots", (0, 1.38, .1), rot=[-14, 200, 6], scale=1.3)], power=.5, frost=.6),
  "never", S("lunar", [], sun=[-70, 20, -24], cam=C([1.5, 1.2, 5], [-1, .9, -14], to=[1.2, 1.6, 8], fov=54, on=[0, .8, -8]), look={"dof": 0}, lunar=dict(earth=[-30, 150, -420]))),
 ("You *drink* one small cup of water a day. *Fred* is sick, and he's *shaking*. *Nobody* really sleeps.",
  Q([M("l", (0, 0, .4), 180, mood="exhausted", tilt=.2)], C([.26, 2.3, -.85], [.02, 2.0, .2], to=[.2, 2.27, -.72], fov=52, on=[.05, 1.85, -.15]), [P("drink", (.12, 1.80, -.05), face=190, scale=.9)], power=.4, frost=.7),
  "Fred", Q([M("f", (0, 0, .2), 180, mood="hurt", posture="cold")], AQ("f", (0, 0, .2), dx=.2, d=1.0), power=.3, frost=.9, breath=[[0, 2.05, -.02]]),
  "shaking", Q([M("f", (-.12, 0, .3), 170, mood="pain", posture="cold"), M("l", (.45, .03, .45), 205, mood="sad", reach=dict(r=[.02, 1.78, .28]))], C([.1, 2.3, -.95], [.1, 2.05, .3], to=[.08, 2.27, -.82], fov=52, on="f"), power=.35, frost=.9, breath=[[-.1, 2.05, .08]]),
  "Nobody", Q([M("j", (0, .05, .5), 172, mood="sleep", posture="cold", tilt=.15)], C([.35, 2.35, -.6], [0, 2.05, .5], to=[.28, 2.3, -.5], fov=46, on="j"), power=.12, frost=.9, sun=14)),
 ("And then, one *morning*, there's the *Earth*. It's getting bigger and *bigger*.",
  Q([M("l", (-.55, 0, -.05), 172, mood="hope")], C([.3, 2.4, 1.3], [-.4, 2.4, -1.2], to=[.2, 2.4, 1.1], fov=58, on=[-.5, 2.4, -.8]), window="earth", power=.3, frost=.5),
  "Earth", Q([], C([-.5, 2.35, .1], [-.75, 2.72, -1.3], to=[-.62, 2.5, -.4], fov=50, on=[-.75, 2.7, -1.3]), window="earth", power=.3, frost=.3),
  "bigger", SP(C([-10, 5, -24], [0, 0, 4], to=[-8, 4, -20], fov=50, on=[0, 0, 0]), [SH(face=0, **BL)], earth=[50, -40, 420, 150])),
 ("But there's one thing that *nobody* can check. The bang was right behind your *heat* shield.",
  Q([M("l", (0, 0, .1), 180, moods=[[0, "confused"], [.5, "fear"]])], AQ("l", (0, 0, .1), dx=-.2, d=.95), power=.4, frost=.5),
  "heat", SP(C([12, 6, 7], [1.2, 1, -.4], to=[8, 4.5, 4], fov=44, on=[1.5, 1, 0]), [SH(face=0, **BL)])),
]
B4 = [
 ("Behind your back is the *heat* shield. It's the *only* thing between you and five thousand *degrees*. If there's a *crack* in it, you burn. And you *can't* look.",
  EN(C([-8, -.6, 12.5], [0, 1.7, 0], to=[-6.6, -.4, 10.4], fov=48, on=[0, 1.6, 0], shake=2), heat=.75),      # second 1: the fire itself
  "back", O([seat("l", mood="fear")], FC("l", dx=.18), power=.35, frost=.6),
  "only", SP(C([7, -5, -9], [0, 0, 1], to=[6, -3.4, -8], fov=46, on=[0, 0, .5]), [P("capsule", (0, 0, 0), rot=[90, 0, 0])], earth=[-120, -160, 420, 130]),
  "degrees", EN(C([11, 1, 15], [0, 1.6, 0], to=[9.5, 1.2, 12.5], fov=46, on=[0, 1.6, 0], shake=1.4), heat=1),
  "crack", EN(C([4.4, -3.4, 7.4], [.2, 1.0, 0], to=[3.8, -3.0, 6.4], fov=44, on=[0, 1.2, 0], shake=2.2), heat=.5),
  "can't", O(ALL(mood="fear"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l"), power=.35, frost=.6)),
 ("*First*, you have to wake up a *frozen* ship. There's *water* on every panel. One *spark*, and it's *over*.",
  TUN([M("j", (0, .06, .1), 180, to=[0, .02, -1.9], mood="determined")], C([.15, 2.2, 2.2], [0, 2.05, -2], to=[.1, 2.15, 1.9], fov=56, on="j"), power=.05, torch=True, torchAt=[0, 2, -3]),
  "frozen", O([], C([.1, 2.1, .7], [0, 1.65, -1.3], to=[.05, 2.0, .45], fov=62, on=[0, 1.7, -1.2]), power=0, frost=1, sun=14, couch=False),
  "water", O([], C([.35, 1.62, -.72], [.12, 1.25, -1.28], to=[.2, 1.55, -.78], fov=38, on=[.12, 1.25, -1.25]), power=0, frost=1, sun=16, torch=True, torchAt=[.1, 1.25, -1.28], couch=False),
  "spark", O([seat("j", z=-.32, mood="fear", reach=dict(r=[1.02, 1.42, -1.0], at=.1, pose="point"))], C([.3, 2.1, -.7], [.95, 1.75, -.6], to=[.36, 2.06, -.68], fov=54, on=[.95, 1.7, -.7]), power=.02, frost=1, torch=True, torchAt=[1.0, 1.5, -1.0], couch=False),
  "over", O([seat("j", mood="fear")], FC("j", dx=-.2), power=.05, frost=.9, torch=True, torchAt=[.9, 2.1, .3])),
 ("You flip the *switch*. And it *lives*.",
  O([], C([.3, 1.7, -.6], [.05, 1.28, -1.3], to=[.22, 1.62, -.72], fov=44, on=[.05, 1.28, -1.25]), power=.02, frost=.9, sun=14, couch=False),
  "lives", O([], PANEL(), on=[.05, .6], power=1, frost=.7)),
 ("Then you let *go* of the broken part. And for the *first* time, you *see* it. \"There's one whole *side* of that spacecraft missing.\"",
  SP(C([14, 5, 20], [0, 0, 0], to=[16, 6, 23], fov=50, on=[0, 0, 0]), [SH(cm=False, tilt=0, face=0, lm=False, to=[0, 0, -7], **BL), P("apollo", (0, 0, 1.2), sm=False, face=0)], earth=[-140, -60, -420, 120]),
  "first", O([M("l", (.55, .06, -.12), 180, mood="surprise")], C([1.0, 2.36, -1.1], [.55, 2.2, -.12], to=[.92, 2.34, -.98], fov=44, on="l"), couch=False, power=.8),
  "see", SP(C([15, 3, 9], [0, 0, -4], to=[12, 3, 6], fov=42, on=[1, 0, -4]), [SH(cm=False, tilt=0, lm=False, tumble=1, face=10, **BL)], earth=[-200, -60, -420, 90]),
  "side", SP(C([9.5, 2.6, 1.5], [1.4, .8, -4.8], to=[8.2, 2.3, -.5], fov=42, on=[1.4, .8, -4.8]), [SH(cm=False, tilt=0, lm=False, tumble=1, face=10, **BL)], earth=[-200, -60, -420, 90])),
 ("Then *Aquarius*. The ship for *two*, that kept *three* men alive. You let her *go* too.",
  SP(C([10, 4, 14], [0, 0, 1], to=[12, 5, 17], fov=48, on=[0, 0, 3]), [P("apollo", (0, 0, 0), csm=False, to=[0, 0, 5])], earth=[-140, -90, -380, 150]),
  "two", Q([], C([.3, 2.3, 1.35], [0, 1.95, -1.2], to=[.35, 2.35, 1.45], fov=62, on=[0, 2.0, -1.2]), window="earth", power=.12, frost=.5, sun=14),
  "three", O(ALL(mood="sad"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l"), power=.8, window="earth"),
  "go", SP(C([-10, 5, -18], [0, 0, 6], to=[-10, 5, -19], fov=46, on=[0, 0, 5]), [P("apollo", (0, 0, 2), csm=False, to=[2, 1, 26])], earth=[90, -120, 420, 170])),
 ("Now it's just *you*. Three men in a small *cone*, *falling* at almost twenty-five thousand miles an hour.",
  O([seat("l", mood="determined")], FC("l", dx=.2), window="earth", power=.8),
  "cone", SP(C([9, 4, -11], [0, 0, 1], to=[8, 3.6, -9.6], fov=48, on=[0, 0, 1]), [P("capsule", (0, 0, 0), rot=[-90, 0, 0])], earth=[20, -190, 330, 210]),
  "falling", EN(C([15, 4, 20], [0, 1.6, 0], to=[13, 3.6, 17], fov=46, on=[0, 1.6, 0], shake=.6), heat=.22)),
 ("The *window* turns orange. And the *radio* goes dead. That's *normal*. In about *three* minutes, it comes back.",
  O([M("l", (.38, 0, -.05), 180, mood="fear", turn=.5)], C([.05, 2.3, 1.15], [-.25, 2.2, -1.4], to=[.0, 2.28, .95], fov=62, on=[-.5, 2.2, -1.2], shake=1.6), couch=False, window="fire", power=.5),
  "radio", HO([sit("c", 0, 0, mood="focus", **HS)] + CREW, C([.95, 2.25, .75], [.2, 1.72, -1.1], to=[.8, 2.2, .6], fov=42, on="c0")),
  "normal", O(ALL(mood="determined"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l", shake=1.2), window="fire", power=.4),
  "three", EN(C([-10, 0, 15], [0, 1.6, 0], to=[-8.4, .4, 12.5], fov=46, on=[0, 1.6, 0], shake=1.8), heat=1)),
 ("In Houston, *nobody* moves. *Three* minutes. They *call* you. *Nothing*.",
  HO([FLT(mood="focus")] + CREW, C([1.6, 2.5, 1.5], [.1, 1.9, -1.8], to=[1.4, 2.45, 1.25], fov=48, on="k"), light=15),
  "Three", BACK(C([-.6, 4.0, -9.2], [.2, 2.6, 2], to=[-.5, 3.95, -8.9], fov=52, on=[0, 2.6, 2]), light=15),
  "call", HO([sit("c", 0, 0, tilt=-.22, talk=True, mood="focus", **HS)] + CREW, C([.8, 2.2, .6], [.2, 1.74, -1.1], to=[.68, 2.16, .45], fov=38, on="c0"), light=15),
  "Nothing", HO([FLT(mood="fear")] + CREW, FLC(), light=15)),
 ("They call *again*. *Nothing*.",
  HO([sit("c", 0, 0, tilt=-.22, talk=True, mood="fear", **HS)] + CREW, C([-.45, 2.15, .5], [.2, 1.74, -1.1], to=[-.35, 2.12, .35], fov=36, on="c0"), light=13),
  "Nothing", HO([sit("d", 0, 0, mood="sad", **HS)] + CREW[:1], C([.75, 2.15, .45], [.2, 1.72, -1.1], to=[.66, 2.12, .32], fov=36, on="d0"), light=13)),
 ("It's a minute and a *half* too long.",
  HO([FLT(mood="fear")] + CREW, C([.42, 2.22, .30], [.2, 2.1, -1.05], to=[.36, 2.2, .1], fov=32, on="k"), light=12)),
 ("And *then*, a voice. It's *Jack*. \"*OK*, Joe.\"",
  HO([FLT(moods=[[0, "fear"], [.5, "surprise"]])] + CREW, FLC(), light=16),
  "Jack", O([seat("j", mood="relief", talk=True)], FC("j", dx=-.2), window="blue", power=.8),
  "OK", HO([FLT(moods=[[0, "relief"], [.4, "smile"]])] + CREW, C([.55, 2.28, .7], [.2, 2.1, -1.05], to=[.46, 2.26, .5], fov=36, on="k"))),
 ("Three *parachutes*. Blue *water*. You're *home*. All *three* of you.",
  S("chutes", [], C([16, 8, 34], [0, 22, 0], to=[14, 7, 31], fov=52, on=[0, 16, 0]), chutes=dict(y=16), look={"dof": 0}),
  "water", S("splash", [], C([11, 2.4, 15], [0, 2.4, 0], to=[10, 2.2, 13.5], fov=46, on=[0, 1.8, 0]), splash=dict(hit=.25), look={"dof": 0}),
  "home", S("splash", [], C([9, 2.6, 13], [0, 1.6, 0], to=[7.6, 2.3, 11], fov=42, on=[0, 1.5, 0]), splash={}, look={"dof": 0}),
  "three", O(ALL(mood="smile"), C([.06, 2.28, -1.12], [0, 2.02, .5], to=[.02, 2.26, -1.02], fov=72, on="l"), window="blue", power=.8)),
 ("You *flew* to the Moon two times. And you *never* walked on it.",
  SP(C([18, 6, 24], [0, 0, 0], to=[13, 5, 27], fov=46, on=[0, 0, 0]), [SH(face=100)], mrate=.05, **MOONB),
  "never", S("lunar", [], sun=[-70, 20, -24], cam=C([0, 1.6, 9], [-1, 1.4, -20], to=[0, 2.6, 13], fov=54, on=[0, 1, -10]), look={"dof": 0}, lunar=dict(earth=[-30, 150, -420]))),
 ("So, what would *you* do? You made it back *alive*. Would you *ever* go up again?",
  O([seat("l", mood="determined")], FC("l", dx=.04, fov=32), window="blue", power=.8),
  "alive", S("splash", [], C([-9, 2.4, 13], [0, 1.6, 0], to=[-8, 2.2, 11.5], fov=44, on=[0, 1.5, 0]), splash={}, look={"dof": 0}, sun=[-50, 40, 40]),
  "ever", SP(C([5, 3, 26], [0, 0, 0], to=[7, 4, 34], fov=46, on=[0, 0, 0]), [SH(face=150)], moon=[-60, 60, -520, 70])),
]
SFX = {
 1: {0: [["bang", .05], ["alarm", .5], ["boom", "@behind", .1], ["bang", "@behind", .12]], 1: [["whoosh", "@walk", 0]], 3: [["static", "@Houston", 0], ["switch", "@fan", .5], ["heartbeat", "@routine", .2]], 4: [["bang", .02], ["alarm", .3]], 5: [["alarm", .1], ["static", "@problem", 0]], 6: [["heartbeat", "@tank", .1], ["heartbeat", "@other", .3]], 7: [["whoosh", .3]], 8: [["boom", "@oxygen", .1], ["powerdown", "@power", .2], ["heartbeat", "@stop", .1]], 9: [["heartbeat", "@nowhere", .2], ["heartbeat", "@nowhere", 1.2]]},
 2: {0: [["alarm", .1, .1], ["heartbeat", "@power", .1], ["powerdown", "@dark", .1]], 2: [["switch", "@Behind", .5], ["switch", "@Switch", .2], ["switch", "@Switch", .7], ["powerdown", "@Switch", .3]], 3: [["whoosh", "@swing", .1]], 4: [["boom", "@big", .1]], 5: [["static", .8]], 6: [["switch", .5], ["engine", "@down", .0]], 8: [["heartbeat", "@number", .1], ["heartbeat", "@up", .1]], 9: [["heartbeat", "@breath", .2], ["heartbeat", "@worse", .2], ["boom", "@worse", .3]]},
 3: {0: [["breath", .05], ["heartbeat", .9], ["alarm", "@poison", .1, .1]], 1: [["heartbeat", "@up", .2]], 3: [["boom", "@hole", .1]], 4: [["static", .1, .12], ["tape", "@Tape", .1]], 5: [["static", .0], ["leaves", "@cut", .1], ["leaves", "@fold", .1], ["tape", "@tape", .1]], 6: [["switch", .55], ["heartbeat", "@wait", .2], ["powerup", "@number", 0, .2]], 8: [["creak", .3, .2], ["drip", "@Water", .3], ["drip", "@Water", .9]], 10: [["whoosh", "@bigger", 0]], 11: [["heartbeat", .4], ["boom", "@heat", .2]]},
 4: {0: [["heartbeat", .3], ["whoosh", "@degrees", 0], ["heartbeat", "@can't", .3]], 1: [["drip", "@water", .3], ["burn", "@spark", .2, .2], ["heartbeat", "@over", .1]], 2: [["switch", .3], ["powerup", "@lives", 0]], 3: [["impact", .3, .5], ["boom", "@side", .2]], 4: [["impact", .3, .4]], 5: [["whoosh", "@falling", .1]], 6: [["static", "@radio", 0]], 7: [["static", "@call", .1], ["heartbeat", "@Nothing", .2]], 8: [["static", .1], ["heartbeat", "@Nothing", .2]], 9: [["heartbeat", .2], ["heartbeat", 1.2]], 10: [["static", .5], ["static", "@OK", -.1, .12]], 11: [["splash", "@water", .25, .8], ["boom", "@water", .25, .4]], 13: [["boom", "@ever", .1, .4]]},
}
json.dump({str(p): {str(b): {"sfx": x} for b, x in q.items()} for p, q in SFX.items()}, open(os.path.join(H, "sfx.json"), "w"), indent=1)
parts, allb = [], []
for B, hook, end in [(B1, "SOMETHING JUST\\NBLEW UP.", None), (B2, "15 MINUTES\\NOF POWER LEFT.", None), (B3, "THEIR OWN BREATH\\NIS KILLING THEM.", None), (B4, "ONE CRACK.\\NTHEY BURN.", "WOULD YOU GO\\NUP AGAIN?")]:
    bs = []
    for b in B:
        for w in b[2::2]: assert w in b[0].replace("*", " ").replace(".", " ").replace(",", " ").replace('"', " ").replace(":", " ").replace("?", " ").split(), (w, b[0])
        bs.append(cp(dict(text=b[0], s3d=b[1], **({"cuts": [dict(at=b[i], s3d=b[i + 1]) for i in range(2, len(b), 2)]} if len(b) > 2 else {}))))
    for b in bs:
        for s in [b["s3d"]] + [q["s3d"] for q in b.get("cuts", [])]:
            for c in s["cast"]: c.pop("act_", None)
            for q in s.get("props", []): q.setdefault("solid", False)
            s["quality"] = os.environ.get("QUALITY", "cinematic")
            if s["cam"].get("shake", 0) > 0: s["look"].update(motionBlur=.08, shutter=.004)       # a shaking camera with frame blending gives double faces
    parts.append(dict(tt_hook=hook, tt2=dict(hook=hook, tag="BASED ON A TRUE STORY", beats=[]), beats=bs, **({"end_card": end} if end else {}))); allb += bs
bad = check(allb); print("\n".join(bad) or "continuity ok")
ep = dict(episode=5, title="Apollo 13", series=dict(name="TRUE STORY", label="APOLLO 13 · 1970", file="True_Story_05_Apollo13"), parts=parts,
    youtube=dict(title="200,000 Miles From Home, and Your Ship Just Blew Up | True Story: Apollo 13 (1970)",
        description="April 13, 1970. Jim Lovell, Fred Haise and Jack Swigert are on their way to the Moon when an oxygen tank explodes. No landing. Almost no power. And air that is slowly turning into poison. This is how they came home.\n\nWould you ever go up again? Tell me in the comments 👇\n\nTRUE STORIES on WhatDoYouDoNow: every episode a different real story from the past, told in the second person. You are the one it happens to.\n\nA new true story is coming. Subscribe so you don't miss it.\n\nBased on a true story. Some scenes are dramatised. Facts: NASA (Apollo Flight Journal, Apollo Expeditions to the Moon), The Planetary Society, Universe Today.",
        tags=["apollo 13", "jim lovell", "nasa", "space disaster", "houston we have a problem", "moon mission", "1970", "survival story", "animated history", "true story", "whatdoyoudonow"],
        thumb=dict(part=1, beat=0, t=.6, text="200,000 MILES FROM HOME")))
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1)
n = 0
for i, p in enumerate(parts): k = sum(1 + len(b.get("cuts", [])) for b in p["beats"]); n += k; print("part", i + 1, sum(len(b["text"].split()) for b in p["beats"]), "words", k, "shots")
print(n, "shots")
