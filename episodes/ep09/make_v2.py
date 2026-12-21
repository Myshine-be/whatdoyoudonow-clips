"""Ep 9 in 3D v2 (21/12/2026): episode.json -> episode_v2.json. Same text; only camera, positions and light change.
Render with WDYDN_V2=1."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "make.py")).read(); exec(src[:src.index("# ---------- PART 1")])   # helpers
L = lambda at, power=8, color="#b8c4ff", range=10: P("fill", at, power=power, color=color, range=range)
ep = json.load(open(os.path.join(here, "episode.json")))
S = lambda p, b: ep["parts"][p - 1]["beats"][b]["s3d"]
def fx(p, b, cam=None, cast=None, add=(), **kw):
    d = S(p, b)
    if cam: d["cam"] = cam
    if cast is not None: d["cast"] = cast
    d["props"] = d["props"] + list(add); d.update(kw)
def who(p, b, id): return next(c for c in S(p, b)["cast"] if c.get("id") == id)
def prop(p, b, t): return next(c for c in S(p, b)["props"] if c["type"] == t)
def d(p, b, dist, **kw): S(p, b)["cam"].update(dist=dist, **kw)

for part in ep["parts"]:
    for b in part["beats"]:
        s = b["s3d"]
        for c in s["cast"]:
            if c.get("act") == "look" and c.get("turn") == 0: c["turn"] = .001     # engine reads 0 as "default 0.6"
            if str(c.get("id", ""))[:1] == "g" and c["kind"] == "daywalker":        # the twelve: closer together, so 9:16 shows more of them
                c["at"][0] = round(6 + (c["at"][0] - 6) * .55, 2)
        for q in s["props"]:
            if q["type"] in ("roof_house", "fire", "fill"): q["solid"] = False      # characters stand in the doorway / burn on purpose
        cam = s["cam"]
        if cam.get("shot") in ("close", "extreme") and "dist" in cam: cam["dist"] = round(cam["dist"] * 1.14, 2)   # v2 heads are bigger
        if s["set"] == "street": s["v2"] = True; s["skip_cars"] = [3]               # no car in the middle of the horde
# part 1
fx(1, 0, F((4.9, .8, -18.6), (6, -.6, -28), (5.0, .6, -19.4), fov=46))
who(1, 3, "hero")["at"] = [6.4, 0, -10.6]
fx(1, 1, F((-1.6, 1.9, 1.6), (1.75, 1.5, -3.6), (-1.2, 1.85, 1.0), fov=46))
who(1, 4, "hero")["at"] = [0, 0, -.6]
fx(1, 7, F((2.7, 1.5, 1.5), (.3, .95, .05), (2.3, 1.4, 1.25), fov=40))
fx(1, 8, F((1.5, 1.65, 3.4), (-.1, 1.4, 0), (1.35, 1.6, 2.9), fov=44))
who(1, 9, "hero")["at"] = [-.95, 0, -.65]
S(1, 2)["cast"] = [c for c in S(1, 2)["cast"] if c["id"] not in ("g0", "g1", "g3", "g4", "g6", "g8")]
for c in S(1, 20)["cast"]: c["at"][2] = c["to"][2] = -12.6
who(1, 22, "dw")["at"] = [.95, 0, -1.0]
fx(1, 24, F((2.9, 1.8, 1.1), (-3.8, 1.35, .45), (2.6, 1.75, 1.0), fov=46))
# part 2
fx(2, 0, F((2.7, 1.7, -1.5), (-3.8, 1.35, -.55), (2.3, 1.65, -1.35), fov=48))
fx(2, 1, F((-.9, 1.9, 3.7), (.1, 1.7, -1.5), (-.85, 1.85, 3.3), fov=44))
fx(2, 4, F((.2, 1.1, 6.3), (0, 1.45, 0), (.1, 1.2, 5.6), fov=46))
fx(2, 9, F((1.6, 1.7, 2.0), (-3.88, 1.6, .5), (1.2, 1.7, 1.9), fov=54, shake=3))
who(2, 11, "hero").update(aim=1.6, beam=20)
fx(2, 11, F((1.5, 1.7, 3.6), (0, 1.75, -1.4), (1.2, 1.7, 2.8), fov=46), add=[L((.9, 2.0, 1.0), 2.5, "#fff2d0")])
fx(2, 12, F((-1.6, 1.8, 4.9), (.95, .85, 1.1), (-1.4, 1.75, 4.7), fov=48))
fx(2, 15, cast=[])
who(2, 19, "speaker")["at"] = [-5.55, 0, 4]; fx(2, 19, F((-.8, 1.2, 2.9), (-6, 1.65, 4), (-1.3, 1.25, 3.1), fov=46))
fx(2, 22, cast=[hero((2.75, 0, -5), 180)] + [dw((x, -1.5, -12.35), 0, "climb", id=f"c{i}", to=[x, -.3, -12.35]) for i, x in enumerate([-3.2, -1.6, 0, 1.95, 2.75, 3.55, 5.4, 7])])
# part 3
fx(3, 0, F((8.4, 4.6, -6.6), (1.4, 1.1, .4), (7.6, 4.0, -5.8), fov=44), [c for c in S(3, 0)["cast"] if c["id"] == "hero"] + [c for c in ring(3.7) if (c["at"][0] - 8) ** 2 + (c["at"][2] + 6) ** 2 > 36])
fx(3, 1, C("top", dist=14.5), [c for c in S(3, 1)["cast"] if c["id"] == "hero"] + ring(2.75))
fx(3, 2, F((.8, 1.1, 1.1), (-5.2, 1.6, 3.85), (.3, 1.2, 1.35), fov=42)); who(3, 2, "speaker").update(at=[-5.6, 0, 4]); prop(3, 2, "roof_house").update(open=100, openTo=115)
d(3, 3, 3.0)
prop(3, 5, "work_lamp")["power"] = 50
d(3, 5, 3.7)
prop(3, 6, "work_lamp")["power"] = 50
fx(3, 6, F((7.2, 2.3, -3.4), (-3.4, 1.2, 2.2), (6.6, 2.2, -3.1), fov=42))
who(3, 6, "hero")["at"] = [2.4, 0, -1.5]
near = lambda p, b, cam, r: [c for c in S(p, b)["cast"] if c["id"] == "hero" or (c["at"][0] - cam[0]) ** 2 + (c["at"][2] - cam[1]) ** 2 > r * r]
fx(3, 7, cast=near(3, 7, (-2.3, -3.9), 3.4))
fx(3, 9, F((7.4, 1.3, 1.2), (2, 1.2, 0), (6.8, 1.3, 1.0), fov=42), [hero(HP, 90, "look", turn=-.3), dw((.7, 0, -1.15), 80, id="a"), dw((-.4, 0, 1.0), 95, id="b"), dw((-1.0, 0, -.6), 85, id="c"), dw((-1.2, 0, .55), 90, id="e")])
S(3, 9)["props"] = [q for q in S(3, 9)["props"] if q["type"] != "work_lamp"]
fx(3, 11, F((2.0, .95, 4.3), (1.72, .42, 1.7), (1.95, .85, 3.8), fov=38))
fx(3, 16, F((-1.9, 1.95, 2.8), (1.3, 1.3, .4), (-1.5, 1.95, 2.55), fov=44))
d(3, 17, 3.7, angle=-15)
fx(3, 18, F((6.0, 2.0, -1.9), (-1.4, 1.5, 1.7), (5.7, 1.95, -1.75), fov=42), [spk((-2.4, 0, 3.0), 115), hero((2.3, 0, -.5), -61, "point", holds="flare")])
fx(3, 19, F((-2.0, 1.8, -3.0), (2.15, 1.3, 0), (-1.6, 1.75, -2.7), fov=42))
fx(3, 20, F((-.9, 2.0, -4.9), (1.35, 1.45, .3), (-.6, 1.95, -4.4), fov=42), [hero(HP, -61, "point"), spk((.62, 0, .8), 119, "point")], add=[L((.2, 2.6, -2.0), 8, "#ffc0a0")])
fx(3, 21, C("close", "speaker", -22, dist=3.0), [spk((.62, 0, .8), 119, "point")], add=[L((1.6, 2.2, .2), 5, "#ffc0a0")])
fx(3, 22, F((1.3, 1.8, -5.0), (-1.25, 1.15, 1.95), (.5, 1.8, -4.8), fov=44, shake=1),
   [spk((-1.3, 0, 1.95), -62, "walk", to=[-2.4, 0, 2.55]), hero((-.1, 0, 1.35), -62, "walk", to=[-1.2, 0, 1.95])] + [c for c in S(3, 22)["cast"] if c["id"][0] == "s" and c["id"] != "speaker" and c["at"][2] > 5], add=[L((-.6, 2.6, -1.4), 9, "#ffc0a0")])
# part 4
fx(4, 0, F((4.3, 3.6, 2.2), (-4.2, 1.05, 3.55), (3.5, 3.3, 2.35), fov=42))
fx(4, 1, F((-2.2, 1.6, 5.5), (-5.7, 1.05, 3.3), (-2.5, 1.55, 5.3), fov=44))
fx(4, 2, F((1.5, 2.2, 3.6), (-4.9, 1.3, 3.3), (1.1, 2.15, 3.6), fov=44))
d(4, 6, 3.3)
fx(4, 7, F((1.1, 1.7, 2.6), (-3.8, 1.25, 2.5), (.8, 1.65, 2.6), fov=44))
who(4, 9, "speaker")["at"] = [-2.5, 0, 3.0]
d(4, 10, 2.9)
S(4, 11)["props"] = [q for q in S(4, 11)["props"] if q["type"] != "fire"] + [P("fire", at, s=sz, power=pw, solid=False, smoke=sm) for at, sz, pw, sm in
    [((-1.7, 0, 2.6), 1.15, 4, False), ((-2.0, 0, 3.25), 1.0, .01, False), ((-2.3, 0, 2.1), .95, .01, False), ((-3.2, 0, 2.3), .9, 2, True)]]   # flames in front of the legs
fx(4, 15, F((7.5, 1.55, .45), (5.3, .98, -.95), (7.2, 1.45, .25), fov=40))
fx(4, 17, F((4.3, 1.7, -7.8), (4.3, 1.25, -1), (4.3, 1.6, -7.3), fov=40))
fx(4, 18, F((-12.2, 2.4, 1.2), (3, .7, -.4), (-11.4, 2.2, 1.0), fov=44))
who(4, 21, "hero")["at"] = [6.8, 0, 0]
fx(4, 23, F((4.4, 2.2, .1), (60, 2.4, 0), (4.8, 2.1, .1), fov=44)); who(4, 23, "hero")["at"] = [9.4, 0, .6]
json.dump(ep, open(os.path.join(here, "episode_v2.json"), "w"), ensure_ascii=False, indent=1)
