"""TRUE STORY #1 — Hugh Glass (1823). 3D v2. Generates episode.json next to this file.
Facts: research.md + sources.md (and ChatGPT review 21/12: uncertain details are framed as "the story goes / accounts say")."""
import json, math, os

def S3(set, time, cast, cam, props=(), **kw):
    d = {"set": set, "time": time, "cast": list(cast), "cam": cam, "props": list(props), "v2": True}; d.update(kw); return d
def B(text, s3d, **kw): d = {"text": text, "s3d": s3d}; d.update(kw); return d
def P(type, at, **kw): return dict(type=type, at=list(at), **kw)
def C(shot, on="glass", angle=25, move="push", **kw): return dict(shot=shot, on=on, angle=angle, move=move, **kw)
def F(frm, look, to=None, fov=42, **kw):
    d = {"from": list(frm), "look": list(look), "fov": fov}; d.update(kw)
    if to: d["to"] = list(to)
    return d
def G(at, face=0, act="idle", **kw): return dict(kind="trapper", id="glass", at=list(at), face=face, act=act, **kw)
def FZ(at, face=0, act="idle", **kw): return dict(kind="frontiersman", id="fitz", at=list(at), face=face, act=act, **kw)
def BR(at, face=0, act="idle", **kw): return dict(kind="frontiersman", id="bridger", at=list(at), face=face, act=act, look={"beard": None, "coat": "#5a5a46"}, **kw)
def HE(at, face=0, act="idle", **kw): return dict(kind="frontiersman", id="henry", at=list(at), face=face, act=act, look={"coat": "#4e4a5a", "beard": "#7a7470"}, **kw)
def MAN(at, face=0, act="idle", id="m", coat="#6e5a3e", **kw): return dict(kind="frontiersman", id=id, at=list(at), face=face, act=act, look={"coat": coat}, **kw)
def BEAR(at, face=0, act="idle", **kw): return dict(kind="grizzly", id="bear", at=list(at), face=face, act=act, **kw)
def CUB(at, face=0, act="idle", id="cub", **kw): return dict(kind="grizzly", id=id, at=list(at), face=face, act=act, scale=.42, **kw)
FIRE = lambda at=(1.4, 0, 0): P("campfire", at)
PINES = [P("pine", (-4, 0, -6), s=1.2), P("pine", (5, 0, -7), s=1.0), P("pine", (-6, 0, 3), s=.9)]
BUSH = lambda at, s=.5: P("pine", at, s=s)
BLOOD = [P("blood", (.3, .02, -.6)), P("blood", (-.4, .02, -1.2))]

# ---------- PART 1 — the bear ----------
p1 = [
 B("A grizzly bear rises up in front of you. Taller than a *man*.",
   S3("wilderness", "day", [BEAR((0, 0, -3.2), 0, "rear")], C("low", "bear", -15, dist=5.0, h=-1.0), PINES)),
 B("It's August, eighteen twenty-three. You are Hugh Glass. A fur trapper on the American *frontier*.",
   S3("wilderness", "day", [G((0, 0, 0), 20, "carry_rifle")], C("close", angle=25, dist=2.5), PINES)),
 B("This is a true story, as it was told by the men who were there, and written down years *later*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 60, "walk", to=(2.5, 0, 1.4), holds="rifle")], C("wide", angle=70, dist=11, h=2.5, move="static"), PINES), tt=False),
 B("Months ago, you joined a fur company. Boats full of men, heading up the Missouri *River*.",
   S3("wilderness", "day", [MAN((17, 0, -2), 0, "sit", id="r1"), MAN((17.2, 0, 2.5), 0, "sit", id="r2", coat="#5a4a3a"), G((17, 0, 6.5), 0, "sit")],
      F((17.5, 4.2, 17), (17, .4, 1), (17.4, 3.8, 15), fov=44), [P("canoe", (17, 0, -2)), P("canoe", (17.2, 0, 2.5)), P("canoe", (17, 0, 6.5))])),
 B("In June, Arikara warriors attacked your party on that river. Men *died*. And you were *wounded*.",
   S3("wilderness", "sunset", [G((9, 0, 0), 90, "crouch", holds="rifle"), MAN((8, 0, 2.2), 90, "aim", id="r1", holds="rifle")], F((4.2, 1.9, 6.6), (8.6, 1.0, .8), (4.6, 1.8, 6.0), fov=46, shake=2), [P("canoe", (16.5, 0, 1))]), tt=False),
 B("Now you're crossing dry, open country with a small group of men, led by Andrew *Henry*.",
   S3("prairie", "day", [HE((0, 0, 0), 30, "walk", to=(1.5, 0, 2.6))] + [MAN((-1.6 - i * 1.3, 0, -1.6 - i * 2.0), 30, "walk", id=f"w{i}", to=(-0.1 - i * 1.3, 0, 1.0 - i * 2.0), coat=["#6e5a3e", "#5a4a3a", "#7a6448"][i % 3]) for i in range(4)],
      C("wide", "henry", 110, dist=10, h=2.2, move="orbit"))),
 B("Every day, somebody has to go ahead and find *food*. You're one of the best shots in the *group*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "aim", holds="rifle")], C("medium", angle=40, dist=3.8), PINES)),
 B("So you walk ahead. *Alone*.",
   S3("wilderness", "day", [G((0, 0, 4), 180, "walk", to=(0, 0, -2), holds="rifle")], C("wide", angle=165, dist=9, h=2.5, move="static"), PINES)),
 B("Thick brush. Wild berries. A small river somewhere close. It's *quiet*. Too quiet.",
   S3("wilderness", "day", [G((8, 0, 0), 90, "look", turn=.5, holds="rifle")], C("over_shoulder", at=[16, 1, 0], dist=2.6, h=.7), [BUSH((10, 0, 1.6)), BUSH((10.4, 0, -1.4), .6)]), tt=False),
 B("Then the bushes in front of you *move*.",
   S3("wilderness", "day", [], F((0, 1.2, 4), (0, 1, -3), (0, 1.1, 2.8), fov=44, shake=1), [BUSH((-.9, 0, -3), .7), BUSH((.9, 0, -3.2), .6), BUSH((0, 0, -4), .8)])),
 B("A cub. Small. Curious. And right behind it, its *mother*.",
   S3("wilderness", "day", [CUB((.5, 0, -1.5), 0, "sniff"), BEAR((-.6, 0, -4.4), 10, "walk", to=(-.4, 0, -3.4))], C("low", "cub", 10, dist=3.2, h=-.2), [BUSH((-2.4, 0, -4.6), .7), BUSH((2.2, 0, -5), .7)])),
 B("You're standing between a mother grizzly and her *cubs*.",
   S3("wilderness", "day", [G((0, 0, 0), 180, "idle", holds="rifle"), BEAR((0, 0, -4.4), 0, "roar"), CUB((-1.2, 0, 2.6), 180, "idle", id="c1"), CUB((1.1, 0, 2.2), 170, "sniff", id="c2")],
      F((.6, 1.7, 6.8), (0, 1.0, -2.6), (.5, 1.6, 6.2), fov=46))),
 B("She doesn't wait. She *charges*.",
   S3("wilderness", "day", [BEAR((0, 0, -7), 0, "run", to=(0, 0, -2.4))], C("medium", "bear", 0, dist=4.6, h=-.3, move="pull", shake=2))),
 B("You raise your rifle. There's no time to *run*.",
   S3("wilderness", "day", [G((0, 0, 0), 180, "aim", holds="rifle")], C("close", angle=15, dist=2.4, shake=1), PINES)),
 B("She hits you like a falling *tree*.",
   S3("wilderness", "day", [G((0, 0, 0), 180, "fall", to=(0, 0, 1)), BEAR((.3, 0, -2.6), 0, "swipe")], F((5.5, 1.4, .5), (.2, 1.5, -1.2), fov=48, shake=3), PINES)),
 B("Her claws tear into you. Again. And again. And *again*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "lie"), BEAR((.6, 0, -1.6), 10, "swipe")], C("high", "bear", 40, dist=5, shake=2), BLOOD)),
 B("You scream. And far behind you, the other men hear it *too*.",
   S3("wilderness", "day", [HE((0, 0, 0), 180, "look", turn=.4), MAN((1.6, 0, .8), 200, "run", id="r1", to=(1.6, 0, -3), coat="#5a4a3a")], C("close", "henry", 20, dist=2.6), PINES)),
 B("When they find you, the bear is *dead*. And you look like you will be *next*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "lie"), HE((1.3, 0, .4), -90, "crouch"), BEAR((-2.6, 0, -2), 70, "lie"), MAN((2.4, 0, -1.6), -60, "idle", id="r1", holds="rifle")],
      C("high", "glass", 160, dist=5.2), BLOOD)),
 B("The accounts say your scalp was torn, your throat cut open, your back and your leg ripped apart. You can barely *breathe*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "lie")], F((.4, 2.4, -.8), (0, .3, -1.4), (.35, 2.2, -.9), fov=44), BLOOD), tt=False),
 B("But your heart is still *beating*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 0, "lie")], F((.7, 1.9, .9), (0, .3, -1.0), (.6, 1.7, .6), fov=44), BLOOD)),
 B("The men look at each other. Nobody says it out loud. But everybody thinks it.",
   S3("wilderness", "sunset", [HE((0, 0, 0), 0, "idle"), MAN((1.6, 0, 1.2), -120, "idle", id="r1", holds="rifle"), MAN((-1.6, 0, 1.2), 120, "idle", id="r2", coat="#5a4a3a")], C("medium", "henry", 0, dist=4.6, h=.5)), tt=False),
 B("Out here, a man who can't walk slows everybody down. And slow men get *killed*.",
   S3("wilderness", "dusk", [HE((0, 0, 0), 60, "look", turn=-.4)], C("close", "henry", 30, dist=2.4), PINES)),
 B("So now, somebody has to decide what to do with *you*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 0, "lie"), HE((1.5, 0, .2), -90, "idle"), MAN((2.6, 0, -1.4), -60, "idle", id="r1", holds="rifle")], F((-2.6, 3.2, 3.6), (.8, .5, -.6), (-2.2, 3.0, 3.2), fov=46), [FIRE((-1.8, 0, -.8))])),
]

# ---------- PART 2 — left for dead ----------
p2 = [
 B("Two men are being paid to sit next to you. And wait for you to *die*.",
   S3("wilderness", "moonlit", [G((0, 0, 0), 90, "lie"), FZ((2.2, 0, 1.6), -120, "sit"), BR((2.6, 0, -1.2), -60, "sit")], C("wide", [1.4, 1, 0], 200, dist=7, h=2.5, move="orbit"), [FIRE()]), yt=False),
 B("Hugh Glass. Eighteen twenty-three. A grizzly nearly killed you. And for days, the men carry you on a stretcher made of *branches*.",
   S3("prairie", "day", [G((0, .7, 0), 0, "lie"), MAN((-.6, 0, 1.0), 180, "walk", id="r1", to=(-.6, 0, 3.4)), MAN((.6, 0, -2.4), 180, "walk", id="r2", to=(.6, 0, 0), coat="#5a4a3a")],
      C("wide", "glass", 70, dist=8, h=2, move="static"), [P("log", (0, .45, -.8), l=3.4, face=0)])),
 B("It's slow. And every slow hour out here is *dangerous*.",
   S3("prairie", "sunset", [HE((0, 0, 0), 120, "look", turn=.5)], C("close", "henry", 20, dist=2.4)), tt=False),
 B("So Andrew Henry makes a choice. Two men will stay behind with you. And they'll be *paid* for it.",
   S3("wilderness", "day", [HE((0, 0, 0), 0, "point"), FZ((-1.4, 0, 2.6), 160, "idle"), BR((1.4, 0, 2.6), 200, "idle")], C("medium", "henry", 160, dist=5)), ),
 B("Their job? Stay with you until you die. Bury you. Then catch *up*.",
   S3("wilderness", "day", [FZ((0, 0, 0), 30, "idle", holds="rifle")], C("close", "fitz", 20, dist=2.6), PINES)),
 B("One of them is a man named John *Fitzgerald*.",
   S3("wilderness", "sunset", [FZ((0, 0, 0), -30, "look", turn=.3)], C("extreme", "fitz", 10, dist=1.7), PINES)),
 B("The other is a young man. Most accounts say his name was Jim *Bridger*.",
   S3("wilderness", "sunset", [BR((0, 0, 0), 20, "idle")], C("close", "bridger", 0, dist=2.4), PINES)),
 B("The rest of the group walks away. And you're left by a spring. With two men who are waiting for you to *die*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 0, "lie"), FZ((1.6, 0, -1.4), -50, "idle", holds="rifle"), BR((-1.4, 0, .8), 120, "sit")] + [MAN((-1 + i * 1.2, 0, -8 - i * .8), 180, "walk", id=f"w{i}", to=(-1 + i * 1.2, 0, -12 - i * .8)) for i in range(3)],
      F((3.6, 4.2, 5.6), (0, .5, -4), (3.2, 3.8, 5.0), fov=46), [P("blood", (.3, .02, -.6))])),
 B("One day passes. Then another. You don't *die*. You just keep breathing.",
   S3("wilderness", "moonlit", [G((0, 0, 0), 0, "lie")], F((.6, 1.7, 1.2), (0, .3, -1.1), (.5, 1.6, 1.0), fov=44), [FIRE((1.6, 0, -1))])),
 B("At night, the young one watches you breathe. The older one watches the *dark*.",
   S3("wilderness", "moonlit", [FZ((2.2, 0, 1.6), -120, "sit"), BR((-1.6, 0, 1.2), 100, "sit")], C("medium", "fitz", 10, dist=3.6, h=.2), [FIRE((.4, 0, .4))]), tt=False),
 B("And then one morning, you open your eyes. And the fire is *cold*.",
   S3("wilderness", "sunrise", [G((0, 0, 0), 0, "lie")], C("high", "glass", 150, dist=4.6), [P("log", (1.5, .1, -1), l=1.2, face=40), P("log", (1.5, .1, -1), l=1.2, face=-40), P("blood", (.3, .02, -.6))])),
 B("You turn your head. *Nobody*.",
   S3("wilderness", "sunrise", [], F((0, .4, -1.6), (4, .8, 2), (0, .4, -1.6), fov=48), PINES)),
 B("Your rifle is gone. Your knife is *gone*.",
   S3("wilderness", "sunrise", [G((0, 0, 0), 0, "lie")], F((1.2, 2.2, .8), (0, .3, -.9), (1.0, 2.0, .6), fov=44))),
 B("Your flint and steel, the only way to make a fire. Gone. They took *everything*.",
   S3("wilderness", "sunrise", [FZ((0, 0, 0), 0, "walk", to=(0, 0, 5), holds="rifle"), BR((1.2, 0, -1.2), 0, "walk", to=(1.2, 0, 3.8))], C("wide", "fitz", 180, dist=8, h=2, move="static"), PINES)),
 B("Later, those two men will tell Andrew Henry that Hugh Glass is *dead*.",
   S3("wilderness", "dusk", [HE((0, 0, 0), 180, "idle"), FZ((0, 0, -2.6), 0, "idle", holds="rifle")], F((3.8, 1.7, -.6), (0, 1.4, -1.3), (3.5, 1.65, -.8), fov=44), [FIRE((1.6, 0, -1.4))]), tt=False),
 B("But you're not dead. You're *angry*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "lie")], F((.5, 2.0, .8), (0, .35, -1.3), (.4, 1.8, .5), fov=42))),
 B("You try to stand. Your leg won't hold you. You fall hard, and the pain goes through your whole *body*.",
   S3("wilderness", "day", [G((0, 0, 0), 30, "fall", to=(.3, 0, .6))], C("medium", angle=40, dist=4, shake=2), PINES)),
 B("The nearest help is Fort Kiowa, a trading post on the Missouri River. And it is very, very *far* away.",
   S3("prairie", "day", [G((0, 0, 0), 180, "crawl", to=(0, 0, -.6))], F((1.2, 1.4, 2.6), (0, .3, -6), (1.0, 1.6, 2.8), fov=46))),
 B("You can't walk. You can't hunt. You can't make a *fire*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "lie")], C("top", "glass", dist=10), BLOOD)),
 B("What do you do *now*?",
   S3("wilderness", "day", [G((0, 0, 0), 180, "crawl", to=(0, 0, -.5))], C("medium", angle=30, dist=3.4, h=.5))),
 B("You *crawl*.",
   S3("prairie", "sunset", [G((0, 0, 0), 0, "crawl", to=(0, 0, 1.2))], C("medium", angle=90, dist=4, h=.2))),
]

# ---------- PART 3 — the crawl ----------
p3 = [
 B("You drag yourself through the grass. One arm. Then the *other*.",
   S3("prairie", "day", [G((0, 0, 0), 0, "crawl", to=(0, 0, 1.0))], C("medium", angle=60, dist=3.6, h=.6)), yt=False),
 B("You are Hugh Glass. A grizzly tore you apart. Your own men left you to die. And you are not *done*.",
   S3("prairie", "sunset", [G((0, 0, 0), 60, "crawl", to=(.8, 0, .5))], C("wide", angle=120, dist=10, h=3, move="orbit"))),
 B("You set your face toward the Missouri River. Toward Fort *Kiowa*.",
   S3("prairie", "day", [G((0, 0, 0), 180, "crawl", to=(0, 0, -.8))], F((.8, 1.4, 2.4), (0, .3, -6), (.6, 1.3, 2.0), fov=46))),
 B("Every move hurts. The wounds on your back are open to the *sky*.",
   S3("prairie", "day", [G((0, 0, 0), 90, "crawl", to=(.8, 0, 0))], C("high", angle=200, dist=4), [P("blood", (-.6, .02, 0))]), tt=False),
 B("You eat whatever you can reach. Wild berries. *Roots*.",
   S3("wilderness", "day", [G((0, 0, 0), 180, "crawl", to=(0, 0, -.4))], C("medium", angle=45, dist=3.4, h=.5), [BUSH((.6, 0, -1.6), .45), BUSH((-.7, 0, -1.9), .4)])),
 B("One story says you found a rattlesnake. And ate that *too*.",
   S3("prairie", "day", [G((0, 0, 0), 0, "lie_face")], C("medium", angle=60, dist=3.4, h=.6), [P("rock", (.9, 0, 1.3), s=.6)]), tt=False),
 B("Days turn into weeks. And still, you *move*.",
   S3("prairie", "sunset", [G((0, 0, 0), 30, "crawl", to=(.5, 0, .9))], C("extra_wide", angle=160, dist=22, h=7, move="static"))),
 B("At night, it's freezing. No fire. No blanket. Just you, and the *stars*.",
   S3("prairie", "moonlit", [G((0, 0, 0), 0, "lie")], F((2.4, .8, 1.6), (0, .5, -1), (2.0, 1.4, 1.2), fov=48))),
 B("The story goes that one day, you found wolves around a dead *buffalo*.",
   S3("prairie", "day", [dict(kind="wolf", id=f"wolf{i}", at=[x, 0, z], face=f, act="sniff") for i, (x, z, f) in enumerate([(-1.2, -1, 90), (1.3, -.6, -100), (0, .6, 180)])],
      C("medium", "wolf0", -50, dist=4, h=.8), [P("rock", (0, 0, -.8), s=1.0, color="#5a4030")])),
 B("Some say you waited. Some say you chased them off. Either way, you *eat*.",
   S3("prairie", "day", [G((-2.6, 0, 0), 90, "crawl", to=(-1.6, 0, 0)), dict(kind="wolf", id="wolf0", at=[1.5, 0, 1], face=60, act="run", to=[7, 0, 5])],
      F((-1, 1.8, 4.8), (-.5, .5, 0), fov=48), [P("rock", (0, 0, -.8), s=1.0, color="#5a4030")])),
 B("Slowly, your leg gets stronger. You crawl less. You limp *more*.",
   S3("prairie", "day", [G((0, 0, 0), 0, "limp", to=(0, 0, 2.2))], C("medium", angle=-40, dist=4))),
 B("You find a branch. You lean on it. And you keep *going*.",
   S3("wilderness", "sunset", [G((-3, 0, 0), 90, "limp", to=(-.5, 0, .5), holds="rifle")], C("wide", angle=-70, dist=8, h=1.5, move="static"), PINES)),
 B("Rivers to cross. Hills to climb. The prairie never seems to *end*.",
   S3("prairie", "sunset", [G((0, 0, 0), 180, "limp", to=(0, 0, -2))], C("extra_wide", angle=170, dist=20, h=4, move="rise")), tt=False),
 B("Some accounts say that for the last part of the trip, you floated down a river on a little *raft*.",
   S3("wilderness", "day", [G((18, 0, 0), 180, "sit")], F((12, 3, 6), (18, .6, -2), (12, 2.6, 2), fov=44), [P("canoe", (18, 0, -.3))]), tt=False),
 B("And then, one day in October, you see smoke. *Walls*. A *gate*.",
   S3("fort", "day", [G((0, 0, 14), 180, "limp", to=(0, 0, 10))], F((1.3, 1.9, 19), (0, 1.5, -5), fov=44))),
 B("Fort *Kiowa*.",
   S3("fort", "day", [], F((0, 1.6, 22), (0, 2.5, -10), (0, 2.2, 16), fov=44))),
 B("People run out of the gate. They can't believe what they're *seeing*.",
   S3("fort", "day", [G((0, 0, 3), 180, "limp", to=(0, 0, 1.6))] + [MAN((-1.2 + i * 1.2, 0, -6), 0, "run", id=f"f{i}", to=(-1.2 + i * 1.2, 0, -1.4), coat=["#6e5a3e", "#5a4a3a", "#4e4a5a"][i]) for i in range(3)],
      C("wide", "f1", 0, dist=8, h=1.5, move="static"))),
 B("A man the bear should have killed. A man left behind to *die*.",
   S3("fort", "day", [G((0, 0, 2), 0, "idle")], C("close", angle=20, dist=2.6))),
 B("They give you food. Rest. A warm place by the *fire*. For the first time in weeks, you are safe.",
   S3("fort", "dusk", [G((1.6, 0, -15), -90, "sit")], C("medium", angle=40, dist=3.6), [P("campfire", (3, 0, -15)), P("tent", (-2, 0, -20))])),
 B("But you can't stop thinking about two men. And one *rifle*.",
   S3("fort", "moonlit", [G((1.6, 0, -15), -90, "sit")], C("extreme", angle=25, dist=1.8), [P("campfire", (3, 0, -15))])),
 B("So you ask the only question that matters. Where did they *go*?",
   S3("fort", "moonlit", [G((1.6, 0, -15), -60, "idle")], C("close", angle=-10, dist=2.4, move="pull"), [P("campfire", (3, 0, -15))])),
]

# ---------- PART 4 — the search ----------
p4 = [
 B("You survived the bear. You survived being left behind. Now you're coming back for your *rifle*.",
   S3("wilderness", "day", [G((0, 0, 0), 0, "walk", to=(0, 0, 2.5), holds="rifle")], C("low", angle=10, dist=3.6, h=-.8))),
 B("It's eighteen twenty-three. You're Hugh Glass, the man who was left for dead. And now, you go *looking*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 30, "walk", to=(1.2, 0, 2), holds="rifle")], C("close", angle=25, dist=2.6), PINES), yt=False),
 B("You head up the Missouri River again, as the winter *comes*.",
   S3("wilderness", "sunset", [G((17, 0, 0), 180, "sit"), MAN((17, 0, -3), 180, "sit", id="r1")], F((10, 4, 8), (17, .6, -2), (10.5, 3.5, 5), fov=44), [P("canoe", (17, 0, -1.5), scale=1.3)])),
 B("At the turn of the year, you find Henry's men at a new post, where the Bighorn River meets the *Yellowstone*.",
   S3("fort", "moonlit", [G((0, 0, 8), 180, "walk", to=(0, 0, 0), holds="rifle")], C("wide", angle=160, dist=11, h=3, move="static"))),
 B("You walk in. And everything goes *quiet*.",
   S3("fort", "moonlit", [G((0, 0, -9), 180, "idle", holds="rifle"), HE((-1, 0, -13.5), 20, "look", turn=.2), MAN((4.5, 0, -14), -40, "sit", id="r1")], F((2.6, 2.0, -6.8), (-.5, 1.2, -12), (2.3, 1.9, -7.4), fov=46), [P("campfire", (3, 0, -15))])),
 B("They're not looking at a man. They're looking at a *ghost*.",
   S3("fort", "moonlit", [HE((0, 0, -13), 0, "idle"), MAN((1.6, 0, -13.6), -10, "idle", id="r1"), MAN((-1.6, 0, -14), 15, "idle", id="r2", coat="#5a4a3a")], C("medium", "henry", 0, dist=4.4), [P("campfire", (3, 0, -15))])),
 B("And there he is. The young one. The one most accounts call Jim *Bridger*.",
   S3("fort", "moonlit", [BR((2, 0, -14), -20, "sit")], C("close", "bridger", 0, dist=2.2), [P("campfire", (3, 0, -15))])),
 B("You've thought about this moment for *months*.",
   S3("fort", "moonlit", [G((0, 0, -11), 160, "idle", holds="rifle")], C("extreme", angle=15, dist=1.8), [P("campfire", (3, 0, -15))]), tt=False),
 B("But he's young. And according to the story, you *forgive* him.",
   S3("fort", "moonlit", [G((0, 0, -11.6), 165, "idle"), BR((.7, 0, -14), -15, "idle")], C("medium", "glass", -75, dist=4.4), [P("campfire", (3, 0, -15))])),
 B("Fitzgerald isn't there. They say he has joined the Army, at Fort Atkinson, far down the *river*.",
   S3("fort", "day", [FZ((0, 0, -12), 0, "carry_rifle", holds="rifle", look={"coat": "#2a3a5a", "hat": "brim"})], C("medium", "fitz", 20, dist=4))),
 B("So you keep *going*.",
   S3("prairie", "day", [G((0, 0, 0), 180, "walk", to=(0, 0, -3), holds="rifle")], C("wide", angle=200, dist=9, h=2.4, move="static"))),
 B("The story goes that you find him there in eighteen twenty-four. Wearing a soldier's *coat*.",
   S3("fort", "day", [G((0, 0, -9), 180, "idle"), FZ((0, 0, -12.5), 0, "idle", holds="rifle", look={"coat": "#2a3a5a"})], F((3.2, 1.8, -10.3), (0, 1.5, -12), (2.8, 1.7, -10.0), fov=42))),
 B("But a soldier belongs to the Army now. And the Army protects its *own*.",
   S3("fort", "day", [FZ((0, 0, -12.5), 0, "idle", holds="rifle", look={"coat": "#2a3a5a"}), MAN((-1.8, 0, -13), 20, "carry_rifle", id="s1", holds="rifle", coat="#2a3a5a"), MAN((1.8, 0, -13), -20, "carry_rifle", id="s2", holds="rifle", coat="#2a3a5a")], C("low", "fitz", 0, dist=4.4, h=-.6)), tt=False),
 B("So you don't get your revenge. Accounts say you got something else back. Your *rifle*.",
   S3("fort", "day", [G((0, 0, 0), 0, "carry_rifle", holds="rifle")], C("close", angle=20, dist=2.4))),
 B("Your own rifle. The one they took from you while you were *dying*.",
   S3("fort", "day", [], F((1.6, 1.6, 1.6), (0, .85, 0), (1.3, 1.5, 1.3), fov=40), [P("crate", (0, 0, 0), scale=.9), P("rifle", (0, .82, 0), rot=[0, 30, 90])])),
 B("And then, you go back to the only life you know. Rivers. Mountains. *Furs*.",
   S3("wilderness", "sunset", [G((-2, 0, 0), 90, "walk", to=(3, 0, 1), holds="rifle")], C("extra_wide", angle=60, dist=20, h=5, move="static"), PINES)),
 B("About ten years later, in the winter of eighteen thirty-three, Hugh Glass was killed in an attack on the Yellowstone *River*.",
   S3("wilderness", "moonlit", [G((14, 0, 0), 90, "look", turn=.3, holds="rifle")], C("wide", angle=-40, dist=9, h=2.5, move="orbit"), [FIRE((13, 0, 2))])),
 B("But his story didn't *die*.",
   S3("prairie", "sunset", [], F((0, 1.2, 6), (0, 3, -80), (0, 2.5, 4), fov=46))),
 B("Nearly two hundred years later, it became a Hollywood movie. *The Revenant*.",
   S3("wilderness", "day", [G((0, 0, 0), 180, "aim", holds="rifle"), BEAR((.3, 0, -3.2), 0, "swipe")], F((5.5, 1.4, .5), (.2, 1.7, -1.6), fov=48))),
 B("The man a grizzly couldn't kill. The man his own men left behind. And he crawled *back*.",
   S3("prairie", "sunset", [G((0, 0, 0), 0, "crawl", to=(0, 0, 1))], C("medium", angle=60, dist=3.6, h=.6))),
 B("What would *you* have done?",
   S3("fort", "moonlit", [G((1.6, 0, -15), -60, "idle")], C("close", angle=0, dist=2.2), [P("campfire", (3, 0, -15))])),
 B("This was a true story. Follow for the next *one*.",
   S3("wilderness", "sunset", [G((0, 0, 0), 180, "walk", to=(0, 0, -6), holds="rifle")], C("wide", angle=170, dist=8, h=2, move="pull"), PINES)),
]

for part in (p1, p2, p3, p4):
    for b in part:
        for q in b["s3d"]["props"]:
            if q["type"] in ("canoe", "log", "crate", "rock", "campfire", "pine", "tent"): q["solid"] = False   # people sit in canoes / lie on the stretcher
GLASS = "Eighteen twenty-three. A real man named Hugh Glass."
tt = [
 {"hook": "A GRIZZLY ATTACK.", "beats": [{"from": 0, "text": "A mother grizzly rises up in front of you. And you're standing next to her *cubs*."}, {"from": 1, "text": GLASS + " And this really *happened*."}, 7, 9, 12, 14, 15, 17, 19, 22]},
 {"hook": "LEFT FOR DEAD.", "beats": [{"from": 10, "text": "You wake up. The fire is cold. And the men paid to stay with you are *gone*."}, {"from": 0, "text": GLASS + " Mauled by a grizzly. Left for *dead*."}, 3, 4, 7, 12, 13, 19, 20]},
 {"hook": "HE CRAWLED.", "beats": [{"from": 0, "text": "No rifle. No fire. A leg that won't hold you. So you *crawl*."}, {"from": 1, "text": GLASS + " Mauled by a bear and left for *dead*."}, 4, 6, 7, 10, 14, 15, 16, 20]},
 {"hook": "HE CAME BACK.", "beats": [{"from": 4, "text": "You walk in. And the men who left you for dead see a *ghost*."}, {"from": 1, "text": GLASS + " And he came back for his *rifle*."}, 6, 8, 9, 11, 13, 21]},
]
hooks = ["A GRIZZLY ATTACK.", "LEFT FOR DEAD.", "HE CRAWLED.", "HE CAME BACK."]
parts = [{"tt_hook": h, "tt2": {**t, "tag": "BASED ON A TRUE STORY"}, "beats": b} for h, t, b in zip(hooks, tt, [p1, p2, p3, p4])]
parts[3]["end_card"] = "FOLLOW FOR\\NTHE NEXT TRUE STORY"

TRUE = "Based on a true story. Some scenes are dramatised."
IGT = "#truestory #history #survivalstory #animatedstory #whatwouldyoudo"
FBT = "#truestory #history #survivalstory"
TTT = "#truestory #history #survivalstory #storytime #hughglass"
def ig(hook, body, send, q, follow, n): return f"{hook}\n\n{body}\n\n{send} 👀\n\n{q} 👇\n\n{follow}\n\n🎬 True Story #1 · Part {n}\n\n{TRUE}\n\n{IGT}"
nxt = lambda n: f"Part {n} is on my page. Follow so you don't miss it."
posts = {
 "instagram": [
  ig("A grizzly rises up in front of you 🐻", "1823. Hugh Glass walks ahead of his group to hunt. Then the bushes move.", "Send this to the friend who'd run first", "What would you do?", nxt(2), 1),
  ig("They were paid to wait for him to die 🔥", "Two men stay with the dying Hugh Glass. Then one morning, the fire is cold. And his rifle is gone.", "Send this to the friend who would never leave you behind", "Would you have stayed?", nxt(3), 2),
  ig("No rifle. No fire. So he crawled 🌾", "Mauled by a grizzly and left alone, Hugh Glass sets out for a fort on the Missouri River.", "Send this to the toughest person you know", "How long would you have lasted?", nxt(4), 3),
  ig("He came back for his rifle 🪶", "Hugh Glass finds the men who left him for dead. What he does next is not what you expect.", "Send this to someone who loves true stories", "Would you have forgiven them?", "A new true story is coming. Follow so you don't miss it.", 4)],
 "facebook": [
  f"1823: a grizzly rises up in front of Hugh Glass 🐻 What would you do?\n\nFollow for part 2 👉\n\n{TRUE}\n\n{FBT}",
  f"Mauled by a grizzly, then left for dead by his own men 🔥 Would you have stayed?\n\nFollow for part 3 👉\n\n{TRUE}\n\n{FBT}",
  f"No rifle, no fire, a leg that won't hold him. So he crawled 🌾 Could you?\n\nFollow for part 4 👉\n\n{TRUE}\n\n{FBT}",
  f"He found the men who left him for dead 🪶 Would you forgive them?\n\nFollow for the next true story 👉\n\n{TRUE}\n\n{FBT}"],
 "tiktok": [{"text": t + " " + TTT, "title": f"True Story #1 – Hugh Glass · Part {i + 1}"} for i, t in enumerate([
  "True survival story: a grizzly attack in 1823 🐻 What would you do? 👇",
  "True story: left for dead after a grizzly attack 🔥 Would you have stayed? 👇",
  "True survival story: he crawled after a grizzly attack 🌾 Could you? 👇",
  "Hugh Glass true story: he came back for his rifle 🪶 Would you forgive them? 👇"])],
 "facebook_title": [f"True Story #1 – Hugh Glass · Part {i}" for i in range(1, 5)]}

ep = {"episode": 1, "title": "Hugh Glass", "days": "1823",
 "series": {"name": "TRUE STORY", "label": "HUGH GLASS · 1823", "file": "True_Story_01_Hugh_Glass", "end": "A NEW TRUE STORY IS COMING", "end2": "SUBSCRIBE SO YOU DON'T MISS IT", "badge": "TRUE STORY"},
 "youtube": {"title": "Mauled by a Grizzly, Left for Dead, He Crawled Back | True Story: Hugh Glass (1823)",
  "description": "In 1823, fur trapper Hugh Glass walks ahead of his group to hunt, and runs into a mother grizzly with her cubs. The men paid to stay with him until he dies take his rifle and leave. What he does next became a frontier legend.\n\nWould you have forgiven the men who left you? Tell me in the comments 👇\n\nTRUE STORIES on WhatDoYouDoNow: every episode a different real story from the past, told in the second person. You are the one it happens to.\n\nA new true story is coming. Subscribe so you don't miss it.\n\nBased on a true story. Some scenes are dramatised. Most of what we know about Hugh Glass comes from accounts written down years later.\n\n#truestory #history #animatedstory",
  "tags": ["hugh glass", "hugh glass true story", "the revenant true story", "grizzly bear attack", "true survival story", "mountain man", "frontier history", "animated history", "true story", "whatdoyoudonow"],
  "thumb": {"part": 1, "beat": 0, "t": .6, "text": "LEFT FOR DEAD"}},
 "summary": "TRUE STORY #1. August 1823: trapper Hugh Glass is mauled by a mother grizzly while hunting ahead of Andrew Henry's group. Two paid men (John Fitzgerald and a young man most accounts name Jim Bridger) leave him for dead and take his rifle. He crawls/limps to Fort Kiowa (October), finds Henry's men at the Bighorn/Yellowstone post and forgives Bridger, then finds Fitzgerald in the Army at Fort Atkinson and gets his rifle back (accounts). Killed on the Yellowstone in the winter of 1833. Story became The Revenant.",
 "parts": parts, "posts": posts}
here = os.path.dirname(os.path.abspath(__file__))
json.dump(ep, open(os.path.join(here, "episode.json"), "w"), ensure_ascii=False, indent=1)
wc = lambda s: len(s.replace("*", "").split())
for i, p in enumerate(parts, 1):
    b = p["beats"]; tw = sum(wc(b[x]["text"] if isinstance(x, int) else x["text"]) for x in p["tt2"]["beats"])
    print(f"part {i}: {len(b)} beats, {sum(wc(x['text']) for x in b)} words, tt2 {tw}")
    for x in p["tt2"]["beats"]: assert (x if isinstance(x, int) else x["from"]) < len(b)
