"""True Story #1, Part 4 in the new look (Mo, 24/12/2026: "de next parts met de nieuwe look"). Text = episode.json, only the pictures change.
Story state: Glass has NO rifle until beat 13 (that is what he comes back for). Beats 3-8 and 20 = New Year 1824, snow. 9, 11-14 = Fort Atkinson, summer 1824."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FULL = dict(wool=True, shirt="#a89a7c", legs="#33291f", hair="#3a2a1c", beard="#4a3524", beardStyle="full", hat="fur", fur="#4a3a2c", eyes="#4a3a2a", width=1.05)
GREY = dict(wool=True, shirt="#3d4b63", legs="#3a332c", hair="#6a625a", beard="#7a7268", beardStyle="full", hat="brim", felt="#3c3630", age=.7)
YOUNG = dict(wool=True, shirt="#6f7d55", legs="#4a4030", hair="#6b4a2c", beardStyle="none", beard="#6b4a2c", hairStyle="messy", hat="none", age=0, eyes="#4f7a9a", width=.96, skin="#e2ae8c")
ARMY = dict(uniform=True, shirt="#26344f", legs="#b4b1a6", hat="shako", hairStyle="messy")
FITZ = dict(ARMY, hair="#3a2a1c", beard="#3a2a1c", beardStyle="stubble", age=.5, eyes="#59604a", width=1.03)
def G(at, face, act, **k): return dict(kind="trapper_z", id="glass", at=at, face=face, act=act, **k)
def M(id, at, face, act, z=None, **k): return dict(kind="frontiersman_z", id=id, at=at, face=face, act=act, **({"z": z} if z else {}), **k)
P = lambda type, at, **k: dict(type=type, at=at, **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None): return {k: v for k, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on)]).items() if v is not None}
def S(set, time, cast, cam, props=(), look=True, **k): return dict(set=set, time=time, look=look, cast=cast, cam=cam, props=list(props), **k)
R = dict(holds="rifle"); NY = dict(snow=True); FD = dict(nofire=True, sun=[-34, 62, 46]); DAY = dict(sun=[-30, 60, 50]); EVE = dict(sun=[-60, 26, 60])
HENRY = lambda act="look_none", **k: M("henry", [2.25, 0, -16.7], 6, "idle", GREY, **k)
shots = [
 S("wilderness", "day", [G([0, 0, -5.4], 0, "walk", to=[0, 0, .1])], C([.75, 1.05, 2.9], [0, 1.4, -4], lookTo=[0, 1.45, 0], fov=40, on="glass"), [P("pine", [-3.6, 0, -9], s=1.3), P("pine", [3.4, 0, -11], s=1.5), P("pine", [2.3, 0, -6.5], s=.55)], **DAY),
 S("wilderness", "sunset", [G([0, 0, 0], 0, "walk", to=[0, 0, 7])], C([.95, 2.05, 2.7], [0, 1.88, 0], to=[.8, 2.05, 9.5], lookTo=[0, 1.88, 7], fov=36, on="glass"), [P("pine", [-3.4, 0, -4], s=1.2), P("pine", [3.4, 0, -6], s=1.4), P("pine", [-3.6, 0, 3], s=1.1)], **EVE),
 S("wilderness", "sunset", [G([9.4, 0, 3.2], 180, "walk", to=[9.4, 0, -1.6]), M("r1", [9.0, 0, 4.8], 180, "walk", FULL, to=[9.0, 0, 0])], C([4.0, 2.0, -1.9], [9.4, 1.25, 3.7], to=[4.0, 2.0, -6.0], lookTo=[9.4, 1.25, -.9], fov=50, on="glass"), [P("canoe", [11.7, .02, .4], face=8, solid=False)], look={"particles": "snow"}),
 S("fort", "moonlit", [G([0, 0, 8.6], 180, "walk", to=[0, 0, 1.2])], C([1.9, 2.6, 13.4], [.2, 1.9, 6], to=[1.7, 2.4, 6.6], lookTo=[.2, 2.1, -2], fov=46, on="glass"), [P("fill", [2.6, 3.4, 9.5], to=[2.6, 3.4, 3], color="#b8caff", power=16, range=14), P("fill", [0, 2.6, -8], color="#ff9a4a", power=20, range=16)], **NY),
 S("fort", "moonlit", [M("henry", [2.25, 0, -16.7], 0, "idle", GREY, mood="fear"), M("r1", [3.9, 0, -16.8], -8, "idle", FULL, mood="fear"), M("bridger", [4.75, 0, -14.6], -100, "sit", YOUNG)], C([2.3, 2.0, -7.2], [3.15, 1.3, -15.4], to=[2.6, 1.95, -9.6], fov=42, on="henry"), **NY),
 S("fort", "moonlit", [M("henry", [2.3, 0, -16.8], 2, "idle", GREY, mood="fear"), M("r1", [3.75, 0, -16.7], -3, "idle", FULL, mood="fear"), M("r2", [3.05, 0, -17.6], 0, "idle", mood="fear")], C([3.0, 2.0, -10.6], [3.0, 1.65, -17], to=[3.0, 2.0, -11.7], fov=38, on="henry"), **NY),
 S("fort", "moonlit", [M("bridger", [4.75, 0, -14.6], -96, "sit", YOUNG, mood="sad")], C([2.95, 1.66, -13.4], [4.68, 1.5, -14.6], to=[3.3, 1.62, -13.6], fov=33, on="bridger"), [P("fill", [3.3, 2.1, -12.6], color="#ffb878", power=5, range=7)], **NY),
 S("fort", "moonlit", [G([2.7, 0, -12.6], 172, "idle", mood="calm")], C([2.3, 2.12, -14.5], [2.69, 2.08, -12.6], to=[2.42, 2.12, -14.1], fov=30, on="glass"), **NY),
 S("fort", "moonlit", [G([1.75, 0, -12.9], 86, "idle"), M("bridger", [3.05, 0, -12.95], -86, "look_down", YOUNG, mood="sad")], C([2.2, 1.9, -7.6], [2.42, 1.55, -13], to=[2.3, 1.9, -8.2], fov=40, on="glass"), [P("fill", [2.4, 2.3, -10.3], color="#ffb070", power=9, range=10)], **NY),
 S("fort", "day", [M("fitz", [0, 0, -12], 4, "carry_rifle", FITZ, **R)], C([1.35, 1.9, -8.7], [0, 1.6, -12], to=[1.0, 1.95, -9.4], fov=38, on="fitz"), **FD),
 S("prairie", "day", [G([0, 0, 0], 180, "walk", to=[0, 0, -2.3])], C([1.3, 1.5, 3.4], [0, 1.4, -1.5], to=[1.1, 1.6, 2.2], lookTo=[0, 1.5, -4], fov=46, on="glass")),
 S("fort", "day", [G([.03, 0, -9.3], 172, "idle"), M("fitz", [.5, 0, -12.6], -14, "idle", FITZ, **R)], C([.75, 2.1, -6.9], [.0, 1.6, -12], to=[.65, 2.05, -7.5], fov=38, on="fitz"), **FD),
 S("fort", "day", [M("fitz", [0, 0, -12.4], 0, "idle", FITZ, **R), M("s1", [-1.15, 0, -13.3], 6, "carry_rifle", dict(ARMY, hair="#8a5a30", beardStyle="none", age=.1, eyes="#5a7a8a"), **R), M("s2", [1.15, 0, -13.3], -6, "carry_rifle", dict(ARMY, hair="#241a12", beardStyle="none", age=.35, nose=1.1, skin="#d6a07a"), **R)], C([.25, 1.0, -7.6], [0, 1.5, -12.6], to=[.2, 1.05, -8.3], fov=42, on="fitz"), **FD),
 S("fort", "day", [G([0, 0, -12], 8, "carry_rifle", **R)], C([1.15, 2.1, -9.4], [.02, 1.8, -12], to=[.8, 2.05, -10.1], fov=38, on="glass"), **FD),
 S("fort", "day", [G([0, 0, -12], 0, "carry_rifle", **R)], C([-1.3, 1.95, -9.3], [0, 1.66, -11.9], to=[1.2, 1.85, -9.4], fov=40, on=[0, 1.6, -11.8]), **FD),
 S("wilderness", "sunset", [G([7.6, 0, 1.5], 180, "walk", to=[7.6, 0, -4.8], **R)], C([1.2, 3.1, 9.5], [9.5, 1.2, -4], to=[1.2, 3.6, 8.5], fov=50, on="glass"), [P("pine", [3.0, 0, -9.5], s=1.5)]),
 S("wilderness", "moonlit", [G([8.2, 0, -.4], -20, "look", turn=.45, **R)], C([5.2, 2.0, 5.6], [8.5, 1.35, -.2], to=[6.0, 1.95, 5.2], fov=42, on="glass"), [P("campfire", [9.35, 0, 1.1], solid=False)], **NY),
 S("prairie", "sunset", [], C([0, 1.25, 4.6], [0, .75, 0], to=[0, 1.7, 5.4], lookTo=[0, 2.4, -6], fov=46, on=[0, .7, 0]), [P("campfire", [0, 0, 0], solid=False)], **EVE),
 S("wilderness", "day", [G([0, 0, 0], 180, "aim", pitch=.16, **R), dict(kind="grizzly", id="bear", at=[.25, 0, -2.9], face=0, act="rear")], C([7.6, 1.7, -.6], [.1, 1.55, -1.45], to=[6.9, 1.65, -.8], fov=46, on="bear"), [P("pine", [-6, 0, -5], s=1.3), P("pine", [-5.4, 0, -9], s=1.5)], sun=[60, 60, 30]),
 S("wilderness", "sunset", [G([0, 0, -.8], 0, "crawl", to=[0, 0, .6])], C([1.35, 1.05, 3.0], [0, .42, .35], to=[1.3, 1.0, 3.7], lookTo=[-.05, .42, 1.1], fov=46), [P("pine", [-3.5, 0, -7], s=1.3), P("pine", [3, 0, -10], s=1.5), P("rock", [-2.2, 0, -1.8], s=.8)], look={"bare": [[.75, 2.0, .75], [1.2, 3.0, .9], [1.3, 3.9, .8], [.35, 1.35, .45]]}),
 S("fort", "moonlit", [G([3.0, 0, -16.9], 0, "idle")], C([3.35, 2.0, -13.6], [3.0, 1.85, -16.9], to=[3.2, 2.0, -14.1], fov=34, on="glass"), **NY),
 S("wilderness", "sunset", [G([0, 0, 0], 180, "walk", to=[0, 0, -5], **R)], C([1.35, 1.9, 3.7], [0, 1.45, -1.5], to=[1.35, 2.5, 3.2], lookTo=[0, 1.5, -6], fov=44, on="glass"), [P("pine", [-4.4, 0, -7], s=1.3), P("pine", [4.6, 0, -10], s=1.5)]),
]
ep = json.load(open(os.path.join(HERE, "episode.json"))); p = ep["parts"][3]; assert len(shots) == len(p["beats"])
for b, s in zip(p["beats"], shots): b["s3d"] = s
ep["parts"] = [ep["parts"][0], ep["parts"][1], ep["parts"][2], p]; json.dump(ep, open(os.path.join(HERE, "episode_p4v3.json"), "w"), ensure_ascii=False, indent=1)
