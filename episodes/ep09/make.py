"""Episode 9 (FINALE) — "The Last Sunrise". 3D. Generates episode.json next to this file."""
import json, math, os

def S3(set, time, cast, cam, props=(), **kw):
    d = {"set": set, "time": time, "cast": list(cast), "cam": cam, "props": list(props)}; d.update(kw); return d
def B(text, s3d, **kw): d = {"text": text, "s3d": s3d}; d.update(kw); return d
def P(type, at, **kw): return dict(type=type, at=list(at), **kw)
def C(shot, on="hero", angle=25, move="push", **kw): return dict(shot=shot, on=on, angle=angle, move=move, **kw)
def F(frm, look, to=None, fov=42, **kw):
    d = {"from": list(frm), "look": list(look), "fov": fov}; d.update(kw)
    if to: d["to"] = list(to)
    return d
def hero(at, face=0, act="idle", **kw): return dict(kind="hero", id="hero", at=list(at), face=face, act=act, **kw)
def spk(at, face=0, act="idle", **kw): return dict(kind="new", id="speaker", at=list(at), face=face, act=act, **kw)
def dw(at, face=0, act="idle", id="dw", **kw): return dict(kind="daywalker", id=id, at=list(at), face=face, act=act, **kw)
def old(at, face=0, act="idle", id="old", **kw): return dict(kind="old", id=id, at=list(at), face=face, act=act, **kw)
def faceto(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])))

# ---------- places ----------
GAR = [(1.6, -26), (3.4, -25.2), (5.2, -26.2), (7, -25.3), (8.8, -26.1), (10.6, -25.4), (2.4, -28.5), (4.4, -28), (6.2, -28.8), (8, -28.1), (9.8, -28.7), (6, -31)]
def garage12(turn=0, face=0, act="idle"): return [dw((x, -1.45, z), face, act, id=f"g{i}", **({"turn": turn} if act == "look" else {})) for i, (x, z) in enumerate(GAR)]
WALL = "#77736f"
DOOR = lambda **k: P("steel_door", (-3.88, 0, 0), face=90, **k)
LAMPR = P("lamp", (1.2, 1.0, 1.0), power=5, color="#ffca80")
def RH(**k): return P("roof_house", (-7.5, 0, 4), face=90, **k)
HP = (2, 0, 0); DP = (-5.0, 0, 4)          # hero's spot on the roof / in front of the roof door
WL = lambda **k: P("work_lamp", (0.6, 0, .9), face=-61, **k)
BAT = lambda l: P("battery", (1.7, 0, 1.7), level=l, face=20)
def ring(r=4.6, act="idle", skip=()):
    out = []
    for i in range(12):
        a = math.radians(i * 30 + 12); x, z = HP[0] + math.sin(a) * r, HP[2] + math.cos(a) * r
        if x > 3.2 and z > 2.4: x, z = x + .6, z - 1.2
        if i in skip: continue
        out.append(dw((round(x, 2), 0, round(z, 2)), faceto((x, 0, z), HP), act, id=f"r{i}"))
    return out
GUARD = [(-5.2, 2.6), (-5.0, 3.3), (-4.9, 4.0), (-5.0, 4.7), (-5.2, 5.4), (-4.2, 2.9), (-4.0, 3.7), (-4.0, 4.4), (-4.2, 5.1)]
def guard(skip=()): return [dw((x, 0, z), 90, id=f"w{i}") for i, (x, z) in enumerate(GUARD) if i not in skip]
def horde(z0=0, walk=2, n=26, act="walk"):
    return [dict(kind="old", id=f"h{j}", n=n // 2, spread=8.5, at=[0, 0, z0 - 9 * j], face=0, act=act, **({"to": [0, 0, z0 - 9 * j + walk]} if act == "walk" else {})) for j in range(2)]
SMOKE = [P("smoke_column", (150, -36, -34), h=70, seed=3), P("smoke_column", (175, -36, 4), h=85, seed=5), P("smoke_column", (150, -36, 36), h=62, seed=8)]

# ---------- PART 1 ----------
p1 = [
 B("Twelve of them. On the roof next door. And they've been standing there for three *hours*.",
   S3("rooftop", "night", garage12(), F((3.5, .6, -18), (5.8, -.7, -28), (4.4, .1, -20.5), fov=44))),
 B("Day seventy-three. Ten thirty at night. You're the last person alive on Earth. And you can't stop looking at *them*.",
   S3("room", "night", [hero((1.5, 0, -2.6), 180, "look", turn=.35)], F((-1.6, 1.9, 1.6), (1.4, 1.5, -3.6), (-.9, 1.8, .6), fov=46), [P("bed", (-3, 0, -2.6)), P("drawer", (3.3, 0, -1.2)), LAMPR], wall=WALL)),
 B("Small. Gray. No eyes. No mouths. They don't make a *sound*.",
   S3("rooftop", "night", garage12(), C("close", "g2", 15, h=.05, dist=2.1)), tt=False),
 B("Last night, one of them climbed your ladder. Tonight, nobody climbs. They just *wait*.",
   S3("rooftop", "night", garage12() + [hero((4, 0, -10.6), 180, "flashlight")], F((1.6, 2.7, -6.2), (5.4, -.9, -24), (2.2, 2.4, -7.2), fov=42))),
 B("You empty your backpack. Two knives. One road flare. A flashlight. And you *stop*.",
   S3("room", "night", [hero((0, 0, .1), 0, "look_down")], F((.1, 2.9, 2.9), (0, 1.0, .6), (.1, 2.5, 2.5), fov=42), [P("crate", (0, 0, 1.0)), P("knife", (-.3, 1.03, .9), face=20), P("knife", (-.1, 1.03, .95), face=-10), P("barrel", (-2.6, 0, -2.8)), P("bed", (2.6, 0, -2.6)), P("flare", (.28, 1.03, 1.1), rot=[0, 0, 80], scale=.8)], wall=WALL)),
 B("Your lighter is *gone*.",
   S3("room", "night", [hero((0, 0, 0), 0, "idle")], C("close", angle=12, dist=1.9), [P("barrel", (-2.6, 0, -2.8)), P("bed", (2.6, 0, -2.6)), LAMPR], wall=WALL)),
 B("You had it on the silo. You had it on the bridge. Right until something small and gray pulled you *up*.",
   S3("bridge", "sunset", [hero((0, -1.9, 1.75), 180, "hang"), dw((0, .06, .9), 0, "look_down")], F((3.6, .6, 5.6), (0, .3, 1.3), (3.0, .5, 4.8), fov=40))),
 B("It didn't just save you. It *stole* from you.",
   S3("bridge", "sunset", [dw((0, .06, 0), 90, "point", holds="lighter")], C("medium", "dw", 35, dist=2.6, h=.15)), tt=False),
 B("Then the radio comes *alive*.",
   S3("room", "dark", [hero((-1.7, 0, -1.2), 55, "look")], F((1.5, 1.35, 2.3), (-.4, 1.15, -.3), (1.1, 1.3, 1.7), fov=40), [P("crate", (.3, 0, .2)), P("radio", (.3, 1, .2), face=35), P("lamp", (.95, 1.3, .9), color="#7fe0a0", power=3, range=6), P("lamp", (-2.8, 2.2, 1.5), color="#ffca80", power=3)], wall=WALL)),
 B("\"They are *ready*,\" says the calm voice. \"So tonight, we come to you.\"",
   S3("room", "dark", [hero((-1.2, 0, -.6), 40, "look_down")], C("close", angle=30, dist=2.0), [P("crate", (.3, 0, .4)), P("radio", (.3, 1, .4), face=-120), P("lamp", (.1, 1.5, .8), color="#7fe0a0", power=4, range=6)], wall=WALL)),
 B("You run up to the roof, and you look *east*.",
   S3("rooftop", "night", [hero((-5, 0, 3.4), to=(9.8, 0, -1), act="run", face=106)], F((3, 2.2, -6), (4, 1.2, 1.4), (6, 2, -6), fov=46), [RH(open=105)])),
 B("The street is *moving*.",
   S3("street", "night", horde(-6, 3), F((3.4, 15, 24), (0, 0, -4), (2.6, 11, 18), fov=42), [P("lamp", (-5.6, 5, 2), color="#9fb4ff", power=60, range=40)])),
 B("Hundreds of old ones. Shoulder to shoulder, from one side of the road to the *other*.",
   S3("street", "night", horde(-3, 4), F((0, 1.5, 8), (0, 1.5, -6), (0, 1.3, 7), fov=48), [P("lamp", (0, 4.5, 6), color="#9fb4ff", power=30, range=30)])),
 B("And in front of them walks something tall and *black*, with eyes like lamps.",
   S3("street", "night", horde(-6, 2) + [spk((0, 0, 1.4), 0, "walk", to=[0, 0, 3])], F((.9, .7, 8.2), (0, 1.5, 1.5), (.7, .8, 7), fov=36), [P("lamp", (2, 3.6, 7), color="#b8c4ff", power=34, range=24)])),
 B("The speaking one. It always sent *others*. Tonight, it came itself.",
   S3("street", "night", horde(-7, 1) + [spk((0, 0, 1), 0, "look", turn=.3)], C("close", "speaker", 20, dist=2.1), [P("lamp", (1.6, 2.8, 4), color="#b8c4ff", power=16, range=16)]), tt=False),
 B("You check your watch. Ten past twelve. The sun comes up at *five*.",
   S3("rooftop", "night", [hero((9.6, 0, -1), 90, "look_down")], F((11.2, 2.1, .9), (9.6, 1.6, -1), (10.9, 2.0, .6), fov=40), [P("lamp", (11.4, 2.4, -1.6), color="#a8b8ff", power=5, range=8)])),
 B("Almost five hours. But you have a steel door. And you have traps on three *floors*.",
   S3("hallway", "night", [hero((0, 0, 1), 0, "sneak", to=[0, 0, 3])], C("medium", angle=-15, dist=4.4, h=.1), [P("barrel", (-1.1, 0, -1.4)), P("barrel", (1.1, 0, -3)), P("crate", (1, 0, -5), scale=.8)]), tt=False),
 B("They stop in front of your building. And everything goes *quiet*.",
   S3("street", "night", horde(-5, act="idle") + [spk((0, 0, 2), 0)], F((-4.2, 3.2, 13), (0, 1.2, -2), (-3.4, 2.8, 11.5), fov=40), [P("lamp", (0, 5, 8), color="#9fb4ff", power=40, range=30)])),
 B("The speaking one looks up. Straight at *you*.",
   S3("street", "night", horde(-6, act="idle") + [spk((0, 0, 1), 0, "look", turn=0, tilt=-.55)], F((.5, 5.6, 4.6), (0, 1.9, 1), (.35, 4.4, 3.6), fov=36), [P("lamp", (1, 5, 5), color="#b8c4ff", power=30, range=20)])),
 B("It lifts one long finger. And on the garage roof, twelve small heads turn at the same *time*.",
   S3("rooftop", "night", garage12(turn=1.2, act="look"), F((10.5, .2, -20), (6, -.7, -28), (9.4, 0, -21), fov=40))),
 B("They jump. They land on your wall. And they climb *in*.",
   S3("rooftop", "night", [dw((x, y, -12.35), 0, "climb", id=f"c{i}", to=[x, y + 1.6, -12.35]) for i, (x, y) in enumerate([(-1.5, -10), (1, -7.5), (3.4, -9.4), (6, -7), (4.8, -12), (.2, -12.6), (-3, -7.2), (7.8, -10.4)])],
      F((8, -5.5, -21), (2.2, -9, -12), (6.4, -6, -20), fov=48), [P("facade", (0, 0, -12.02), face=180)])),
 B("Floor two. You wait for the crash of the oil bucket. *Nothing*.",
   S3("hallway", "night", [dw((-.4, 0, -3), 0, "sneak", to=[-.3, 0, -1]), dw((.5, 0, -4.4), 0, "sneak", id="d2", to=[.5, 0, -2.4])], F((.2, .8, 2.6), (0, .8, -3), (.1, .7, 1.8), fov=46), [P("barrel", (1.1, 0, -1.2), scale=.9)])),
 B("Floor four. Silence. Floor six. The bright lamps go *out*.",
   S3("hallway", "dark", [dw((.75, 0, -.7), -60, "point"), dw((-.7, 0, -3.4), 10, id="d2")], F((-.6, 1.5, 4.2), (.2, .9, -1), (-.5, 1.4, 3.6), fov=44), [P("work_lamp", (.1, 0, -.2), face=8, die=True, power=60), P("lamp", (0, 2.6, 2), color="#8a9ad8", power=2, range=9)]), tt=False),
 B("They know every trap. They learned them from *you*.",
   S3("room", "night", [hero((.6, 0, .3), -90, "idle")], C("close", angle=22, dist=2.1, move="orbit"), [DOOR(), P("lamp", (-1.4, 1.8, 1.2), color="#ffca80", power=3)], wall=WALL)),
 B("And then, very politely, something knocks on your steel *door*.",
   S3("room", "night", [hero((.9, 0, .5), -90, "idle", holds="knife")], F((2.9, 1.9, 1.7), (-3.4, 1.25, -.1), (2.3, 1.8, 1.45), fov=44), [DOOR(shake=.6)], wall=WALL)),
]

# ---------- PART 2 ----------
p2 = [
 B("Three slow knocks. On the *last* door you have.",
   S3("room", "night", [hero((-1.2, 0, 1.3), -125, "look")], F((.6, 1.5, -1.2), (-3.8, 1.3, .3), (-.1, 1.45, -.8), fov=46), [DOOR(shake=1)], wall=WALL), yt=False),
 B("\"Open,\" says the voice on the other side. \"We are not here to *kill* you.\"",
   S3("hallway", "dark", [spk((0, 0, 0), 180)], F((-.9, 1.9, 3.2), (.1, 1.75, -1.5), (-.8, 1.85, 2.7), fov=42), [P("steel_door", (0, 0, -1.5)), P("lamp", (.9, 2.2, .6), color="#b8c4ff", power=6, range=9)])),
 B("You hold your knife with both hands. You don't *answer*.",
   S3("room", "night", [hero((-1.6, 0, 0), -90, "look", turn=.15, holds="knife")], C("medium", angle=-30, dist=3.2, h=.1), [DOOR(), P("bed", (2.6, 0, -2.6)), P("barrel", (1.2, 0, 3))], wall=WALL), tt=False),
 B("\"The small ones have your blood. They walk in the sun. But *we* still burn.\"",
   S3("hallway", "dark", [spk((0, 0, 0), 0, "look", turn=-.3)], C("close", "speaker", 10, dist=1.9), [P("lamp", (.9, 1.9, 1.7), color="#b8c4ff", power=5, range=9)])),
 B("\"One human. One night. All of your blood. And the sun will never touch us *again*.\"",
   S3("hallway", "dark", [spk((0, 0, 1), 0)] + [old((-.8 + (i % 3) * .8, 0, -1.4 - (i // 3) * 1.7), 0, id=f"o{i}") for i in range(9)], F((.2, 1.1, 5.4), (0, 1.5, 0), (.1, 1.2, 4.6), fov=46), [P("lamp", (0, 2.6, 3), color="#aab8f0", power=8, range=14)])),
 B("If that works, there are no safe hours anymore. No more daytime. Not for *anyone*.",
   S3("street", "sunrise", horde(-3, 3) , F((0, 2.4, 10), (0, 1.6, -4), (0, 2.1, 8.8), fov=46)), tt=False),
 B("You look at your watch. One *twenty*.",
   S3("room", "night", [hero((.2, 0, .4), -60, "look_down")], C("close", angle=-20, dist=2.0, h=.2), [LAMPR], wall=WALL)),
 B("The door is steel. The wall around it is *not*.",
   S3("room", "night", [], F((.4, 1.6, 1.6), (-3.8, 1.5, .4), (-.5, 1.6, 1.3), fov=44, shake=1), [DOOR(shake=2), P("crack", (-3.88, 2.7, 1.35), face=90, n=4)], wall=WALL)),
 B("Something heavy hits it. Dust falls from the *ceiling*.",
   S3("room", "night", [hero((.3, 0, .3), -90, "look", turn=-.2, tilt=-.3)], C("medium", angle=15, dist=3.0, shake=3), [DOOR(shake=3)], wall=WALL), tt=False),
 B("Again. A crack runs through the concrete, as long as your *arm*.",
   S3("room", "night", [], F((-1.6, 1.7, 2.0), (-3.88, 1.6, 1.3), (-2.1, 1.7, 1.8), fov=46, shake=3), [DOOR(shake=3), P("crack", (-3.88, 2.9, 1.35), face=90, n=8), P("crack", (-3.88, 2.6, -1.3), face=90, n=6, seed=9)], wall=WALL)),
 B("*Think*. It knows everything about you. But what do you know about it?",
   S3("room", "night", [hero((.6, 0, 0), -90, "look", turn=.5)], C("extreme", angle=25, dist=1.5), [LAMPR], wall=WALL)),
 B("Big round eyes. On Day sixty-seven, you pointed a flashlight at them. And it went *blind*.",
   S3("silo_inside", "dark", [hero((0, 0, 2.4), 180, "flashlight"), spk((0, 0, -1.4), 0, "scream")], F((1.5, 1.7, 3.6), (0, 1.6, -1.4), (1.2, 1.7, 2.8), fov=46))),
 B("And on your roof, you have solar panels. A battery. And one last work *lamp*.",
   S3("rooftop", "night", [], F((3.6, 2.2, 3.6), (.4, .7, .8), (3.1, 1.8, 3.0), fov=42), [WL(power=40), BAT(1), RH()])),
 B("You don't have to win this. You only have to make it to *five o'clock*.",
   S3("rooftop", "night", [hero((1.6, 0, -.4), 30, "look", turn=.3)], C("medium", angle=10, dist=3.0), [WL(power=30), BAT(1), RH()])),
 B("Three forty. Behind you, the wall breaks *open*.",
   S3("hallway", "night", [hero((0, 0, 2), 0, "run", to=[0, 0, 6.5])] + [old((-.7 + (i % 3) * .7, 0, -5 - (i // 3) * 1.6), 0, "run", id=f"o{i}", to=[-.7 + (i % 3) * .7, 0, -.5 - (i // 3) * 1.6]) for i in range(6)], F((.5, 1.3, 10), (0, 1.3, 0), (.4, 1.4, 11), fov=40, shake=2))),
 B("There's one way onto this roof. One door. One bolt, on the *outside*.",
   S3("rooftop", "night", [hero((-4.4, 0, 3), -60, "look_down")], F((-2.6, 1.9, 6.6), (-5.9, 1.2, 3.9), (-3.0, 1.8, 6.1), fov=44), [RH(open=35), P("lamp", (-3.6, 2.6, 5.6), color="#a8b8ff", power=7, range=9)])),
 B("You could lock it. But tonight, you leave it *open*.",
   S3("rooftop", "night", [hero((-4.2, 0, 3.6), 90, "walk", to=[-1.2, 0, 2.2])], F((2.2, 1.4, .8), (-4.6, 1.3, 3.6), (2.8, 1.5, .6), fov=42), [RH(open=20, openTo=105), P("lamp", (0, 2.6, 4), color="#a8b8ff", power=9, range=12)])),
 B("Because you don't want to keep it out anymore. You want it up here. When the *sun* comes.",
   S3("rooftop", "night", [hero(HP, -61, "idle")], C("close", angle=15, dist=2.1), [P("lamp", (.4, 2.0, 1.8), color="#b8c4ff", power=4, range=7)])),
 B("You switch off every light. You stand in the dark. And you *listen*.",
   S3("rooftop", "night", [hero(HP, -61, "idle")], F((8, 5.5, -7), (-1, .6, 1.4), (7, 4.8, -6), fov=42), [WL(off=True), BAT(1), RH(open=105)]), tt=False),
 B("Slow footsteps on the stairs. Just *one* pair.",
   S3("rooftop", "night", [spk((-5.75, 0, 4), 90)], F((-1.6, 1.0, 3.2), (-6, 1.6, 4), (-2.4, 1.1, 3.4), fov=42), [RH(open=120), P("lamp", (-3.4, 2.7, 2.4), color="#8a9ad8", power=5, range=8)])),
 B("The old ones would tear you to pieces. And it needs you *whole*.",
   S3("hallway", "dark", [old((-.8 + (i % 3) * .8, 0, -(i // 3) * 1.6), 0, "scream" if i == 1 else "idle", id=f"o{i}") for i in range(9)], F((0, 1.7, 3.0), (0, 1.5, -1), (0, 1.6, 2.5), fov=48), [P("lamp", (0, 2.6, 2.4), color="#aab8f0", power=7, range=12)]), tt=False),
 B("Then you hear something else. Behind you. And *below* you.",
   S3("rooftop", "night", [hero((2, 0, -6), 0, "look", turn=1.3)] , C("medium", angle=40, dist=3.1), [P("lamp", (3.4, 2.4, -4.4), color="#b8c4ff", power=5, range=8)])),
 B("Small gray fingers come over the edge of the roof. On every *side*.",
   S3("rooftop", "night", [hero((3, 0, -4), 180, "idle")] + [dw((x, -1.5, -12.3), 0, "climb", id=f"c{i}", to=[x, -.35, -12.3]) for i, x in enumerate([-2.5, -.4, 1.6, 3.6, 5.6, 7.6])], F((2.4, 3.2, -16.2), (2.8, .2, -10), (2.6, 2.7, -15.6), fov=46), [P("lamp", (3, 3, -9), color="#b8c4ff", power=10, range=12)])),
]

# ---------- PART 3 ----------
BL = P("lamp", (2.6, 3.4, -2.4), color="#a8b8ff", power=9, range=14)
p3 = [
 B("Ten floors up. No way down. And they're climbing onto the roof on every *side*.",
   S3("rooftop", "night", [hero(HP, -61, "look", turn=1.2)] + ring(6), F((9, 6.4, -6.5), (1.4, .4, .4), (8, 5.6, -5.6), fov=44), [WL(off=True), BAT(1), RH(open=105), BL]), yt=False),
 B("Twelve small bodies make a *circle*. And you're standing in the middle.",
   S3("rooftop", "night", [hero(HP, -61, "idle")] + ring(4.2), C("top", dist=11), [WL(off=True), BAT(1), RH(open=105), BL])),
 B("The door swings open. And the speaking one steps *out*.",
   S3("rooftop", "night", [spk((-5.9, 0, 4), 90, "walk", to=[-4.4, 0, 3.4])], F((-.4, 1.0, 1.4), (-5.2, 1.6, 3.9), (-1.2, 1.1, 1.8), fov=40), [RH(open=60, openTo=115), P("lamp", (-2.6, 3, 1.8), color="#a8b8ff", power=10, range=10)])),
 B("\"No ladder,\" it says. \"No way down. You did this to *yourself*.\"",
   S3("rooftop", "night", [spk((-4.4, 0, 3.4), 115, "point")], C("close", "speaker", 12, dist=2.3), [RH(open=115), P("lamp", (-2.4, 2.6, 1.6), color="#a8b8ff", power=6, range=9)]), tt=False),
 B("You kick the *switch*.",
   S3("rooftop", "night", [hero((1.9, 0, .2), -61, "idle")], F((-2.2, 1.0, 3.6), (1.2, 1.2, .5), (-1.8, 1.0, 3.2), fov=42), [WL(turn_on=True, power=60), BAT(.6), RH(open=115)])),
 B("White light. Straight into those big round *eyes*. It screams.",
   S3("rooftop", "night", [spk((-4.4, 0, 3.6), 115, "scream")], C("medium", "speaker", 15, dist=3.2, shake=2), [WL(power=160), RH(open=115)])),
 B("It falls back into the doorway. It can't see. It can't come any *closer*.",
   S3("rooftop", "night", [hero((2.4, 0, -.5), -61, "idle"), spk((-4.4, 0, 3.6), 115, "scream", to=[-5.7, 0, 4])], F((5.4, 2.5, -2.4), (-3.4, 1.0, 2.8), (4.9, 2.3, -2.1), fov=40), [WL(power=140), BAT(.6), RH(open=115)])),
 B("Two minutes past four. Fifty-eight minutes until *sunrise*.",
   S3("rooftop", "night", [hero(HP, -61, "look", turn=1.4)] + ring(), F((-4, 2.2, -4), (3.5, 1.5, .6), (-3.2, 2.0, -3.6), fov=46), [WL(power=60), BAT(.6), BL])),
 B("But the twelve have no eyes. The light does nothing to *them*.",
   S3("rooftop", "night", ring(3.4) + [hero(HP, -61)], C("close", "r9", 10, dist=2.2), [WL(power=60), BL]), tt=False),
 B("They could grab you. They don't. They just stand there. *Watching*.",
   S3("rooftop", "night", [hero(HP, 90, "look", turn=-.4)] + ring(3.6), F((7.2, .75, 1.2), (2, 1.25, 0), (6.6, .8, 1.0), fov=42), [WL(power=60), P("lamp", (4, 2.8, .6), color="#b8c4ff", power=5, range=9)])),
 B("\"Your light is *dying*,\" says the voice from the doorway. \"I can hear it.\"",
   S3("rooftop", "night", [spk((-5.75, 0, 4), 100, "look", turn=.2)], F((-2.8, 1.5, 2.8), (-6, 1.7, 4), (-3.4, 1.55, 3.1), fov=38), [WL(power=45), RH(open=115)])),
 B("You look at the battery. Nine *percent*.",
   S3("rooftop", "night", [hero((2.3, 0, .6), 5, "look_down")], F((2.6, .75, 3.6), (1.75, .5, 1.6), (2.3, .65, 3.0), fov=40), [WL(power=45), BAT(.1), P("lamp", (2.6, 1.5, 3), color="#ffb090", power=2, range=5)])),
 B("You have to keep it talking. \"Why *me*?\" you ask.",
   S3("rooftop", "night", [hero(HP, -61, "idle")], C("close", angle=-18, dist=2.0), [WL(power=60), P("lamp", (.2, 2, 1.9), color="#ffffff", power=4, range=6)])),
 B("\"Everyone else hid, and waited, and died. You *learned*.\"",
   S3("rooftop", "night", [spk((-5.6, 0, 4), 105)], C("extreme", "speaker", 8, dist=1.7), [RH(open=115), P("lamp", (-3.9, 2.2, 3.2), color="#dfe6ff", power=4, range=6)])),
 B("Four twenty-one. Something comes over the edge of the roof. Number *thirteen*.",
   S3("rooftop", "night", [dw((6, -.2, -12.3), 0, "climb", to=[6, .55, -12.1])], F((4.2, 2.1, -7.4), (6, .9, -12), (4.6, 1.9, -8.2), fov=42), [P("lamp", (5, 2.6, -9), color="#b8c4ff", power=7, range=9)])),
 B("It's the one that saved you. It walks right past you. And it smells like *smoke*.",
   S3("rooftop", "night", [hero(HP, -120, "look", turn=.7), dw((3.4, 0, -2.2), -52, "walk", to=[-1.2, 0, 1.4])], F((-1.6, 1.3, -3.4), (1.6, 1.15, -.2), (-1.8, 1.25, -2.8), fov=44), [WL(power=45), BL])),
 B("Four thirty-one. The lamp flickers. And *dies*.",
   S3("rooftop", "night", [hero((2.4, 0, -.4), -61, "idle")], F((-1.9, 1.4, 2.6), (1.2, 1.35, .5), (-1.4, 1.4, 2.3), fov=42), [WL(die=True, power=60), BAT(.1), P("lamp", (3, 3, 2), color="#8a9ad8", power=3, range=8)])),
 B("You light your last flare. Red light. Fifteen *minutes*.",
   S3("rooftop", "night", [hero(HP, -61, "point", holds="flare")], C("medium", angle=20, dist=2.9), [P("lamp", (.9, 1.5, 1.2), color="#ff4a2a", power=7, range=9)])),
 B("It waits at the edge of the red. It knows how to *count*.",
   S3("rooftop", "night", [spk((-2.2, 0, 2.4), 119), hero(HP, -61, "point", holds="flare")], F((3.6, 1.75, -1.5), (-1.6, 1.5, 2.1), (3.2, 1.7, -1.3), fov=40), [P("lamp", (.8, 1.5, .8), color="#ff4a2a", power=9, range=8), RH(open=115)]), tt=False),
 B("Four forty-six. The flare goes *out*.",
   S3("rooftop", "predawn", [hero(HP, -61, "look_down")], F((-1.2, 1.7, -2.4), (2, 1.3, 0), (-.8, 1.7, -2.1), fov=42), [P("lamp", (1.1, .3, .8), color="#ff4a2a", power=1.5, range=4)])),
 B("Long black fingers close around your *wrist*. The one with the scratch.",
   S3("rooftop", "predawn", [hero(HP, -61, "point"), spk((.95, 0, .62), 119, "point")], F((3.0, 1.75, 3.1), (1.5, 1.45, .3), (2.7, 1.7, 2.7), fov=36))),
 B("\"Fourteen minutes,\" it whispers. \"That's *enough*.\"",
   S3("rooftop", "predawn", [spk((.95, 0, .62), 119, "point"), hero(HP, -61, "look", turn=.2)], F((2.5, 1.95, -1.0), (.9, 1.85, .7), (2.3, 1.95, -.7), fov=34))),
 B("It drags you toward the stairs. Down into the dark, where the sun never *comes*.",
   S3("rooftop", "predawn", [spk((-1.0, 0, 1.8), -62, "walk", to=[-3.2, 0, 3.0]), hero((.1, 0, 1.2), -62, "walk", to=[-2.1, 0, 2.4])] + [dw((x, 0, z), 90, id=f"s{i}") for i, (x, z) in enumerate([(-4.6, 1.2), (-4, .2), (-3.6, 6.6), (-2.4, 7)])], F((3.4, 2.1, -1.4), (-3.4, 1.0, 2.9), (2.4, 1.9, -.6), fov=42, shake=1), [RH(open=115)])),
 B("\"Hold the door,\" it tells the daywalker. And the daywalker walks to the *door*.",
   S3("rooftop", "predawn", [dw((-2.6, 0, 1.2), -55, "walk", to=[-4.7, 0, 2.7])], F((-1.2, 1.2, 5.4), (-4.6, 1.0, 2.8), (-1.6, 1.1, 5.2), fov=46), [RH(open=115)])),
 B("And *closes* it.",
   S3("rooftop", "predawn", [dw((-4.75, 0, 3.6), -90, "point")], F((-1.9, 1.5, 5.6), (-5.7, 1.15, 3.9), (-2.4, 1.4, 5.3), fov=42), [RH(open=100, openTo=0, at_frac=.7)])),
]

# ---------- PART 4 ----------
p4 = [
 B("The daywalker closed the door. And you're all still *outside*.",
   S3("rooftop", "predawn", [dw((-5.1, 0, 4), 90), spk((-2.6, 0, 3), -70), hero((-1.2, 0, 1.4), -50)] , F((1.6, 1.9, .2), (-4.4, 1.1, 3.5), (.9, 1.8, .6), fov=42), [RH(bolt=1)]), yt=False),
 B("It pushes the bolt. Click. Exactly the way you do it. Every *night*.",
   S3("rooftop", "predawn", [dw((-5.35, 0, 4.35), -90, "point")], F((-3.4, 1.5, 2.6), (-5.9, 1.1, 4.1), (-3.9, 1.4, 2.9), fov=38), [RH(boltTo=1)])),
 B("\"*Open* it,\" says the speaking one. It doesn't move.",
   S3("rooftop", "predawn", [dw((-5.2, 0, 4), 90), spk((-3.0, 0, 3.4), -72, "point")], F((-1.2, 2.4, 1.8), (-5.0, .95, 4), (-1.6, 2.2, 2.0), fov=40), [RH(bolt=1)])),
 B("It watched you lock the dark out before every sunset. Now it does the same. Before *sunrise*.",
   S3("rooftop", "predawn", [dw((-5.2, 0, 4), 90)], C("close", "dw", 14, dist=1.9, h=0), [RH(bolt=1)])),
 B("The speaking one runs at the door. And twelve small bodies step in *front* of it.",
   S3("rooftop", "predawn", guard() + [spk((.2, 0, 2.2), -65, "run", to=[-2.7, 0, 3.6])], F((3.6, 2.6, .6), (-4, .9, 3.7), (2.4, 2.2, 1.2), fov=42), [RH(bolt=1)])),
 B("It throws one aside. Another one takes its *place*.",
   S3("rooftop", "predawn", guard(skip=(6,)) + [spk((-3.0, 0, 3.7), -90, "scream"), dw((-3.4, .8, 2.6), 40, "fall", id="thrown", to=[-1.4, .1, -.4])], F((-.2, 1.5, 7.4), (-3.4, 1.1, 3.2), (-.5, 1.5, 6.9), fov=44, shake=2), [RH(bolt=1)]), tt=False),
 B("\"We *made* you!\" it screams.",
   S3("rooftop", "predawn", [spk((-2.8, 0, 3.7), -90, "scream")] + guard(skip=(5, 6, 7, 8)), C("close", "speaker", -28, dist=2.3, shake=1), [RH(bolt=1)])),
 B("But it has your *blood*. And it already made its choice.",
   S3("rooftop", "predawn", [hero((-3.4, 0, 1.6), -20, "look", turn=-.1), dw((-4.2, 0, 3.4), 158, "idle")], F((-1.7, 1.5, 4.7), (-3.8, 1.2, 2.3), (-1.9, 1.45, 4.3), fov=42), [RH(bolt=1)])),
 B("Behind the river, the sky turns *orange*.",
   S3("rooftop", "sunrise", [hero((9.4, 0, -4), 130, "idle")], F((5.6, 2.1, -.4), (40, 6.5, -34), (6.2, 2.1, -1.0), fov=46))),
 B("The first light hits the water tank. Then the wall. Then the *door*.",
   S3("rooftop", "sunrise", guard() + [spk((-2.4, 0, 3.6), 130, "idle")], F((5, 3.2, -4.6), (-5.0, 1.4, 2.4), (3.8, 2.8, -3.6), fov=42), [RH(bolt=1)])),
 B("The speaking one sees the *sun*. For the first time. And the last.",
   S3("rooftop", "sunrise", [spk((-2.4, 0, 3), 130, "look", turn=0)], C("close", "speaker", 12, dist=2.3), [RH(bolt=1)])),
 B("Black skin turns to *smoke*. And the voice from your radio goes quiet. Forever.",
   S3("rooftop", "sunrise", [spk((-2.4, 0, 3), 120, "scream")], C("medium", "speaker", 10, dist=4.6, h=-.3, move="pull"), [RH(bolt=1), P("fire", (-2.4, 0, 2.9), s=.8, power=6)])),
 B("Down in the street, hundreds of old ones wait for an order. The *sun* comes first.",
   S3("street", "sunrise", horde(-4, act="scream"), F((2.4, 6.5, 14), (0, .8, -5), (2, 5.6, 12.4), fov=42), [P("fire", (x, 0, z), s=.7, power=3) for x, z in [(-2, -1.5), (2.4, -4), (0, -8)]])),
 B("Then it's quiet. You look up. And you see *smoke*.",
   S3("rooftop", "sunrise", [hero((8.6, 0, 0), 90, "look", turn=.2, tilt=-.1)], C("close", angle=-25, dist=2.1))),
 B("Across the city. In the south. Beyond the river. Three nests. All *burning*.",
   S3("rooftop", "sunrise", [hero((9.6, 0, 0), 90, "idle")], F((3.2, 2.5, 0), (60, 5.5, 0), (4.2, 2.4, 0), fov=50), SMOKE)),
 B("The daywalker opens its hand. In it lies your *lighter*. Empty.",
   S3("rooftop", "sunrise", [dw((5, 0, -1), 110, "point", holds="lighter")], C("medium", "dw", 30, dist=2.0, h=.1))),
 B("On Day seventy, it watched you burn a nest. And it *learned*.",
   S3("farm", "night", [dw((-4, 0, 12), 160, "idle")], F((-7.5, 1.5, 19), (-1.4, 6.0, 2), (-7, 1.4, 18), fov=50), [P("fire", (0, 19, 0), s=2.5), P("fire", (-2, 0, 3.4), s=2)])),
 B("You raise your hand. It raises its hand. And you're not sure who is copying *who*.",
   S3("rooftop", "sunrise", [hero((3.2, 0, -1), 90, "wave"), dw((5.6, 0, -1), -90, "wave")], F((4.4, 1.6, 4.6), (4.4, 1.15, -1), (4.4, 1.5, 4.0), fov=44))),
 B("Then thirteen small figures walk east. Into the *light*.",
   S3("bridge", "sunrise", [dw((-6.5 + i * .95, .06, -.5 + (i % 2) * .9), 90, "walk", id=f"e{i}", to=[-3.9 + i * .95, .06, -.5 + (i % 2) * .9]) for i in range(13)], F((-11, 2.3, 1.2), (3, .7, -.4), (-10.2, 2.1, 1.0), fov=44))),
 B("The scratch on your wrist is just a thin white *line* now.",
   S3("rooftop", "sunrise", [hero((8, 0, 2), 105, "look_down")], C("close", angle=30, dist=2.2)), tt=False),
 B("And then, the radio *crackles*.",
   S3("rooftop", "sunrise", [hero((6.4, 0, 0), 40, "look", turn=.5)], F((9.6, 1.5, 2.8), (7.4, 1.05, .8), (9.2, 1.45, 2.5), fov=40), [P("crate", (7.6, 0, 1), scale=.8), P("radio", (7.6, .8, 1), face=50)])),
 B("\"Hello? We saw the smoke. There are nine of us. Is anybody *there*?\"",
   S3("rooftop", "sunrise", [hero((7.0, 0, .2), 55, "look_down")], C("medium", angle=20, dist=2.8), [P("crate", (7.9, 0, 1.0), scale=.8), P("radio", (7.9, .8, 1.0), face=-125)])),
 B("You don't trust voices anymore. \"Then stand in the *sun*,\" you say.",
   S3("rooftop", "sunrise", [hero((7, 0, .2), 90, "look", turn=.1)], C("extreme", angle=15, dist=1.6))),
 B("And far away, a mirror flashes in the *daylight*.",
   S3("rooftop", "sunrise", [hero((9.4, 0, .8), 90, "idle")], F((5.2, 2.2, -.4), (60, 1.5, 0), (6.0, 2.1, -.3), fov=44), [P("glint", (140, -2, -8), s=5)])),
 B("You open your notebook. Rule number seven. You are not the last one *alive*.",
   S3("rooftop", "sunrise", [hero((8.2, 0, -2), 95, "look", turn=0, tilt=-.1)], C("medium", angle=22, dist=3.2, move="orbit"), [P("crate", (9.2, 0, -.6), scale=.7), P("notebook", (9.2, .7, -.6), face=40)])),
 B("That was the last episode of The Silent City. Next: true stories. Real people. Real survival. Follow so you don't miss it.",
   S3("rooftop", "sunrise", [hero((9.4, 0, -3), 125, "idle")], F((5.4, 2.0, .6), (60, 9, -46), (3.0, 3.4, 3.4), fov=48)), pause=.3),
]

# ---------- framing / light after QC ----------
def fx(part, i, cam=None, cast=None, props=None, add=(), **kw):
    d = part[i]["s3d"]
    if cam: d["cam"] = cam
    if cast is not None: d["cast"] = cast
    if props is not None: d["props"] = props
    d["props"] = d["props"] + list(add); d.update(kw)
L = lambda at, power=8, color="#b8c4ff", range=10: P("fill", at, power=power, color=color, range=range)
WARM = "#ffca80"
DL = L((-2.4, 2.3, .9), 9, WARM, 9)   # light on the steel door
fx(p1, 0, F((4.6, .7, -19.6), (6, -.75, -28), (5.1, .3, -21.6), fov=46), add=[L((4, 3, -22), 22, range=20)])
fx(p1, 2, add=[L((4, 1.6, -22.5), 8)])
fx(p1, 4, props=[P("crate", (0, 0, 1.0)), P("knife", (-.32, 1.03, .85), face=20), P("knife", (-.12, 1.03, .85), face=-10), P("torch", (.12, 1.05, 1.2), rot=[90, 0, 0]), P("flare_off", (.3, 1.05, .9), rot=[90, 0, 15]), P("barrel", (-2.6, 0, -2.8)), L((.8, 2.4, 2.2), 7, WARM)])
fx(p1, 7, F((2.3, 1.45, 1.3), (.3, .95, .05), (1.9, 1.35, 1.0), fov=38))
fx(p1, 8, F((1.3, 1.6, 3.0), (-.1, 1.25, 0), (1.1, 1.5, 2.4), fov=42), [hero((-.75, 0, -.8), 40, "look", turn=.1)], add=[L((-1, 2, 1.6), 4, WARM)])
fx(p1, 9, C("close", angle=8, dist=2.3), [hero((-.6, 0, -.3), 45, "look", turn=.1, tilt=.12)])
fx(p1, 10, F((11.2, 1.7, -3.0), (6.4, 1.3, .4), (11.2, 1.8, -3.4), fov=48), [hero((3.4, 0, 2.2), to=[8.6, 0, -1], act="run")], add=[L((9, 3, -4), 10)])
fx(p1, 12, cast=horde(-7, 3))
fx(p1, 13, F((.9, .9, 9.4), (0, 1.45, 1.5), (.7, 1.0, 8.4), fov=38))
fx(p1, 15, C("medium", angle=35, dist=2.7), [hero((9.4, 0, -1), 100, "look", turn=0, tilt=.3)])
fx(p1, 16, add=[L((0, 2.2, 5.5), 6, "#dfe6ff")])
fx(p1, 17, F((0, 3.6, 13), (0, 1.3, 0), (0, 3.0, 11), fov=40))
fx(p1, 19, add=[L((8, 2.5, -22.5), 16, range=16)])
fx(p1, 20, add=[L((4, -6, -17), 40, range=24)])
fx(p1, 21, add=[L((0, 2.2, 1), 6, "#dfe6ff")])
fx(p1, 22, add=[L((-.5, 2, 2.6), 6, "#c8d4ff")])
fx(p1, 24, F((2.7, 1.8, 1.1), (-3.8, 1.35, .15), (2.3, 1.75, 1.0), fov=46), [hero((-.9, 0, .95), -100, "idle")], add=[DL])
fx(p2, 0, F((2.0, 1.7, -1.5), (-3.8, 1.35, .1), (1.4, 1.65, -1.2), fov=46), [hero((-1.4, 0, -1.15), -75, "idle")], add=[DL])
fx(p2, 2, C("medium", angle=-20, dist=2.3), add=[L((-3.4, 2.2, .8), 5, WARM)])
fx(p2, 3, C("close", "speaker", 10, dist=2.6))
fx(p2, 6, C("close", angle=18, dist=2.3), [hero((.2, 0, .4), 40, "look", turn=0, tilt=.25)])
fx(p2, 7, F((2.7, 1.6, 1.5), (-3.88, 1.45, .4), (2.2, 1.6, 1.4), fov=50, shake=1), add=[DL])
fx(p2, 9, F((1.4, 1.7, 2.0), (-3.88, 1.6, .8), (.9, 1.7, 1.9), fov=52, shake=3), props=[DOOR(shake=3), P("crack", (-3.88, 2.9, 1.25), face=90, n=9), P("crack", (-3.88, 2.7, -1.2), face=90, n=6, seed=9), DL])
fx(p2, 12, F((-1.3, 1.9, 4.4), (1.2, .8, 1.2), (-.9, 1.8, 4.0), fov=40), add=[L((1.6, 2.6, 3.6), 8)])
fx(p2, 13, props=[L((2.8, 2.2, 1.4), 5), L((.2, 2, -2), 3)])
fx(p2, 18, F((7, 4.4, -5), (.2, .7, .9), (6, 3.8, -4.2), fov=42))
fx(p2, 19, F((-1.4, 1.1, 3.0), (-6, 1.75, 4), (-2.0, 1.2, 3.3), fov=46), add=[L((-3.9, 1.8, 3.4), 6)])
fx(p2, 22, F((2.6, 3.6, -17.5), (2.7, .55, -9), (2.65, 3.0, -16.6), fov=44), [hero((2.9, 0, -5), 180)] + [dw((x, -1.5, -12.3), 0, "climb", id=f"c{i}", to=[x, -.3, -12.3]) for i, x in enumerate([-2.6, -.6, 1.4, 2.8, 4.2, 6.2])])
fx(p3, 0, F((8, 5.6, -6), (1.6, .5, .3), (7, 4.8, -5), fov=46))
fx(p3, 4, add=[L((-1, 1.8, 2.4), 4)])
fx(p3, 7, F((-2.6, 2.0, -4.2), (2.4, 1.25, .3), (-2.0, 1.9, -3.7), fov=46))
fx(p3, 10, F((-2.4, 1.7, 2.6), (-5.9, 1.85, 4), (-2.8, 1.75, 2.8), fov=44))
fx(p3, 11, F((1.95, .85, 3.9), (1.62, .42, 1.7), (1.9, .75, 3.3), fov=36), [])
fx(p3, 15, F((-2.9, 1.5, 3.6), (1.6, 1.05, -.6), (-2.6, 1.45, 3.2), fov=44), [hero((2.4, 0, .5), -61, "look", turn=.5), dw((3.0, 0, -1.6), -49, "walk", to=[-.3, 0, 1.2])], props=[L((-.5, 2.8, 1), 9)])
fx(p3, 17, props=[L((.9, 1.6, 1.2), 7, "#ff4a2a", 9)])
fx(p3, 18, F((4.6, 1.9, -1.4), (-1.4, 1.5, 1.7), (4.2, 1.85, -1.2), fov=42), [spk((-2.2, 0, 2.4), 119), hero((2.3, 0, -.7), -61, "point", holds="flare")], props=[L((-.4, 1.6, .9), 9, "#ff4a2a", 9), RH(open=115)])
fx(p3, 20, F((-.6, 2.0, -4.6), (1.45, 1.5, .3), (-.3, 1.95, -4.0), fov=42), add=[L((.4, 2.4, -2.4), 7, "#ffc0a0")])
fx(p3, 21, C("close", "speaker", -38, dist=2.5), add=[L((2.4, 2.4, -1.6), 5, "#ffc0a0")])
fx(p3, 22, add=[L((-.6, 2.8, -.2), 6, "#ffc0a0")])
fx(p3, 23, F((.6, 1.5, 3.2), (-4.8, 1.05, 3.2), (.1, 1.4, 3.2), fov=46), [dw((-2.2, 0, 2.9), -80, "walk", to=[-4.5, 0, 3.1])], add=[L((-2.6, 2.6, 2), 7, "#ffc0a0")])
fx(p3, 24, F((-.7, 1.6, 4.5), (-5.5, 1.15, 3.8), (-1.3, 1.5, 4.4), fov=44), [dw((-4.6, 0, 3.1), -70, "point")], add=[L((-3, 2.6, 5), 6, "#ffc0a0")])
fx(p4, 0, F((2.6, 3.3, 2.4), (-4.2, .95, 3.6), (1.8, 3.0, 2.6), fov=42), [dw((-5.1, 0, 4), 90), spk((-2.9, 0, 2.7), -60), hero((-2.0, 0, 4.1), -80)], add=[L((-3, 3, 5.4), 7, "#ffc0a0")])
fx(p4, 1, F((-3.0, 1.55, 5.4), (-5.85, 1.05, 3.65), (-3.4, 1.5, 5.1), fov=40), [dw((-5.3, 0, 3.15), -80, "point")], add=[L((-4, 2.2, 5.4), 5, "#ffc0a0")])
fx(p4, 2, F((-.4, 2.2, 2.2), (-4.9, 1.1, 3.8), (-.8, 2.1, 2.4), fov=44), [dw((-5.2, 0, 4), 90), spk((-3.2, 0, 2.9), -62, "point")], add=[L((-3.4, 2.8, 4.8), 6, "#ffc0a0")])
fx(p4, 4, add=[L((-1, 3, 1), 8, "#ffc0a0")])
fx(p4, 5, F((.9, 1.7, 7.0), (-3.3, 1.15, 3.2), (.6, 1.65, 6.6), fov=46, shake=2), add=[L((-1.6, 2.8, 5.6), 7, "#ffc0a0")])
fx(p4, 7, F((-.1, 1.5, 2.6), (-3.8, 1.1, 2.55), (-.4, 1.45, 2.6), fov=42), [hero((-3.5, 0, 2.05), 50, "look", turn=-.3), dw((-3.9, 0, 3.05), 125)], add=[L((-1.6, 2.4, 3.2), 6, "#ffc0a0")])
fx(p4, 9, F((5, 3.2, -3.4), (-4.2, 1.3, 3.2), (3.8, 2.8, -2.6), fov=44))
fx(p4, 15, F((7.1, 1.5, .25), (5.3, .98, -.95), (6.8, 1.4, 0), fov=38), [dw((5, 0, -1), 90, "point", holds="lighter")])
fx(p4, 17, F((4.5, 1.7, -7.0), (4.5, 1.2, -1), (4.5, 1.6, -6.4), fov=40), [hero((3.75, 0, -1), 90, "wave"), dw((5.25, 0, -1), -90, "wave")])
fx(p4, 20, F((9.9, 1.6, 2.9), (7.2, 1.25, .5), (9.6, 1.55, 2.7), fov=42))
fx(p4, 21, C("medium", angle=15, dist=3.0), [hero((7.0, 0, .2), 55, "look", turn=0, tilt=.22)])
fx(p4, 23, F((4.6, 2.2, .1), (60, 2.4, 0), (5.2, 2.1, .1), fov=44), [hero((9.4, 0, .75), 90, "idle")])
fx(p4, 24, F((11.2, 2.3, 1.5), (8.5, .95, -1.5), (11.0, 2.2, 1.2), fov=42), [hero((8.0, 0, -1.9), 50, "look", turn=0, tilt=.2)], props=[P("crate", (8.8, 0, -1.0), scale=.8), P("notebook", (8.8, .8, -1.0), face=40)])
fx(p2, 0, F((2.3, 1.7, -1.5), (-3.8, 1.35, -.25), (1.8, 1.65, -1.3), fov=48))
fx(p2, 2, C("medium", angle=-20, dist=2.1), [hero((-.9, 0, 0), -90, "look", turn=.15, holds="knife")])
fx(p2, 12, F((-1.6, 1.8, 4.6), (1.0, .85, 1.1), (-1.3, 1.7, 4.3), fov=44), props=[WL(power=40), P("battery", (1.35, 0, 1.75), level=1, face=-40), RH(), L((.2, 2.4, 3.8), 7)])
fx(p3, 15, F((-3.1, 1.5, 3.6), (1.9, 1.05, -.05), (-2.8, 1.45, 3.3), fov=46))
fx(p3, 24, F((-.2, 1.6, 4.4), (-5.5, 1.15, 3.55), (-.8, 1.5, 4.3), fov=44))
fx(p4, 1, F((-2.5, 1.6, 5.3), (-5.7, 1.05, 3.5), (-2.8, 1.55, 5.1), fov=42), [dw((-5.35, 0, 3.05), -65, "point")])
fx(p4, 2, F((-.2, 2.0, 3.6), (-4.9, 1.15, 3.5), (-.5, 1.95, 3.6), fov=46), [dw((-5.2, 0, 4.1), 100), spk((-3.7, 0, 2.85), -50, "point")])
fx(p4, 3, add=[L((-2.8, 2.0, 4.8), 7, "#ffc0a0")])
fx(p4, 6, add=[L((-4.6, 2.6, 2.4), 8, "#ffc0a0")])
fx(p4, 7, F((.6, 1.7, 2.6), (-3.8, 1.2, 2.5), (.2, 1.65, 2.6), fov=44))
fx(p4, 17, cast=[hero((3.75, 0, -1), 105, "wave"), dw((5.25, 0, -1), -140, "wave")])
fx(p4, 19, C("close", angle=18, dist=2.3), [hero((8, 0, 2), 105, "look", turn=0, tilt=.28)])
fx(p4, 24, F((11.4, 2.3, 1.7), (8.5, 1.15, -1.5), (11.2, 2.25, 1.4), fov=44))
for part in (p1, p2, p3, p4):
    for b in part:
        d = b["s3d"]
        if d["time"] == "night" and d["set"] in ("rooftop", "street", "farm"): d["time"] = "moonlit"
        for q in d["props"]:
            if q["type"] == "lamp": q["type"] = "fill"

ALIVE = "You're the last person alive on Earth."
tt = [
 {"hook": "TWELVE OF THEM.", "beats": [{"from": 0, "text": "Twelve of them. On the roof next door. And all of them are waiting for *you*."}, {"from": 3, "text": ALIVE + " And tonight, the monsters found your *home*."}, 9, 11, 13, 18, 19, 20, 24]},
 {"hook": "IT WANTS ALL OF IT.", "beats": [{"from": 4, "text": "\"One human. One night. All of your *blood*.\""}, {"from": 7, "text": ALIVE + " And there's one steel door between you and *them*."}, 9, 11, 12, 14, 17, 22]},
 {"hook": "NO WAY DOWN.", "beats": [{"from": 20, "text": "Long black fingers close around your wrist. Fourteen minutes before *sunrise*."}, {"from": 1, "text": ALIVE + " And they trapped you on your own *roof*."}, 4, 5, 10, 16, 22, 23, 24]},
 {"hook": "IT SAW THE SUN.", "beats": [{"from": 10, "text": "This thing has never seen the sun. In one minute, it *will*."}, {"from": 4, "text": "It came to take the blood of the last person alive. But its own children blocked the *door*."}, 6, 9, 11, 14, 21, 23, 24]},
]
hooks = ["TWELVE OF THEM.", "THE LAST DOOR.", "NO WAY DOWN.", "IT LOCKED THE DOOR."]
parts = [{"tt_hook": h, "tt2": {**t, "tag": "YOU ARE THE LAST ONE ALIVE"}, "beats": b} for h, t, b in zip(hooks, tt, [p1, p2, p3, p4])]
parts[3]["end_card"] = "THE END"

IGT = "#zombieapocalypse #animatedstory #horrorstory #whatwouldyoudo #thesilentcity"
FBT = "#zombieapocalypse #animatedstory #thesilentcity"
TTT = "#zombieapocalypse #animatedstory #horrorstory #storytime #thesilentcity"
def ig(hook, body, send, q, follow, n): return f"{hook}\n\n{body}\n\n{send} 👀\n\n{q} 👇\n\n{follow}\n\n🎬 The Silent City – Ep 9 (Finale) · Part {n}\n\n{IGT}"
nxt = lambda n: f"Part {n} is on my page. Follow so you don't miss it."
posts = {
 "instagram": [
  ig("Twelve of them on the roof next door 🌙", "They don't move. They just wait. Then the radio says: tonight, we come to you.", "Send this to the friend who wouldn't last one night", "What would you do first?", nxt(2), 1),
  ig("Three slow knocks on your last door 🚪", "It doesn't want to kill you. It wants your blood. And the wall is already cracking.", "Send this to the friend who would open that door", "Would you lock the roof, or leave it open?", nxt(3), 2),
  ig("Ten floors up and no way down 🔦", "One lamp. One flare. Fifty-eight minutes until sunrise. And they're climbing up on every side.", "Send this to the friend you'd want next to you on that roof", "Whose side is the daywalker on?", nxt(4), 3),
  ig("It locked the door before sunrise 🌅", "The last night of The Silent City. One choice. One sunrise. And one voice on the radio.", "Send this to someone who watched from the beginning", "Did you see that ending coming?", "Next up: true stories. Real people, real survival. Follow so you don't miss it.", 4)],
 "facebook": [
  f"Twelve of them are waiting on the roof next door 🌙 What would you do first?\n\nFollow for part 2 👉\n\n{FBT}",
  f"It knocks three times on your last door 🚪 Would you open it?\n\nFollow for part 3 👉\n\n{FBT}",
  f"Ten floors up, no way down, 58 minutes until sunrise 🔦 Would you make it?\n\nFollow for part 4 👉\n\n{FBT}",
  f"The finale: it locked the door right before sunrise 🌅 Did you see that coming?\n\nFollow for the next true story 👉\n\n{FBT}"],
 "tiktok": [{"text": t + " " + TTT, "title": f"The Silent City – Ep 9 (Finale) · Part {i + 1}"} for i, t in enumerate([
  "Zombie apocalypse story: twelve of them found your home 🌙 What would you do first? 👇",
  "Animated horror story: it knocks on your last door 🚪 Would you open it? 👇",
  "Last man on earth story: trapped on the roof until sunrise 🔦 Would you make it? 👇",
  "Zombie story finale: it has never seen the sun 🌅 Did you see that coming? 👇"])],
 "facebook_title": [f"The Silent City – Ep 9 (Finale) · Part {i}" for i in range(1, 5)]}

ep = {"episode": 9, "title": "The Last Sunrise", "days": "73–74",
 "series": {"name": "THE SILENT CITY", "label": "EPISODE 9 · FINALE", "file": "The_Silent_City_Ep9", "end": "THE END", "end2": "NEXT: TRUE STORIES — SUBSCRIBE", "badge": "FINALE"},
 "youtube": {"title": "The Silent City – Episode 9 (FINALE): The Last Sunrise | Zombie Survival Animated Story",
  "description": "Twelve of them are waiting on the roof next door, and tonight the thing that speaks is coming for your blood. You only have to survive until five o'clock.\n\nThe zombie apocalypse story ends here: one steel door, one lamp, one flare, and a rooftop with no way down. And something small and gray that has to choose a side.\n\nWould you have left that door open? Tell me in the comments 👇\n\nThe Silent City is an animated survival story told in the second person: one morning everyone on Earth is gone, and something comes out at night. This is the final episode.\n\nNext on this channel: true stories. Real people, real survival. Subscribe so you don't miss the first one.\n\n#zombieapocalypse #animatedstory #survivalstory",
  "tags": ["the silent city", "zombie apocalypse story", "zombie survival", "animated story", "animated horror story", "survival story", "last man on earth", "what would you do", "series finale", "whatdoyoudonow"],
  "thumb": {"part": 4, "beat": 11, "t": .5, "text": "THE LAST SUNRISE"}},
 "summary": "FINALE. The speaking one comes with the horde to drain your blood so all of them can walk in the sun. You lure it onto the roof and hold it off with a work lamp and a flare until 4:46. The daywalker bolts the roof door from the outside; the sun burns the speaker and the horde. The daywalkers burned the three nests with your stolen lighter. Real survivors answer: nine people, a mirror flash in daylight. Rule 7: you are not the last one alive.",
 "parts": parts, "posts": posts}
here = os.path.dirname(os.path.abspath(__file__))
json.dump(ep, open(os.path.join(here, "episode.json"), "w"), ensure_ascii=False, indent=1)
wc = lambda s: len(s.replace("*", "").split())
for i, p in enumerate(parts, 1):
    b = p["beats"]; tw = sum(wc(b[x]["text"] if isinstance(x, int) else x["text"]) for x in p["tt2"]["beats"])
    print(f"part {i}: {len(b)} beats, {sum(wc(x['text']) for x in b)} words, no-tt-cut {sum(wc(x['text']) for x in b if x.get('tt', True))}, tt2 {tw}")
    assert all(b[0 if isinstance(x, int) and x >= len(b) else (x if isinstance(x, int) else x['from'])] for x in p["tt2"]["beats"])
