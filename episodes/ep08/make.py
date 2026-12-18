"""Episode 8 — "Fifty-Two Minutes". Generates episode.json next to this file."""
import json, os

# ---------- scene helpers ----------
def S(*els, label=None, overlay=None, zoom=(1, 1.06), pan=None, focus=None, shake=None, tint=None, vignette=None, overlayAt=None):
    sc = {"elements": list(els), "camera": {"zoom": list(zoom)}}
    if label: sc["label"] = label
    if overlay: sc["overlay"] = overlay
    if overlayAt is not None: sc["overlayAt"] = overlayAt
    if pan: sc["camera"]["pan"] = pan
    if focus: sc["camera"]["focus"] = focus
    if shake: sc["camera"]["shake"] = shake
    if tint: sc["tint"] = tint
    if vignette is not None: sc["vignette"] = vignette
    return sc

def E(type, **kw): kw["type"] = type; return kw
def mv(prop, a, b, t0=0, t1=1, ease="inout"): return {"prop": prop, "from": a, "to": b, "t0": t0, "t1": t1, "ease": ease}
def B(text, scene, **kw): d = {"text": text, "scene": scene}; d.update(kw); return d

HERO = dict(scale=1.15)
DW = dict(scale=1.1)  # daywalker

def city_day(seed=5, col="#9aa4b2"): return [E("sky", sky="day"), E("cloud", x=300, y=180, w=300), E("cloud", x=1500, y=240, w=220, opacity=.6), E("skyline", seed=seed, color=col)]
def suburb(seeds=(2, 5, 8), styles=("garage", "gable", "brick"), dark=False):
    return [E("house", x=330, seed=seeds[0], style=styles[0], dark=dark), E("house", x=960, seed=seeds[1], style=styles[1], dark=dark), E("house", x=1590, seed=seeds[2], style=styles[2], dark=dark)]
def fortress_ext(sky="dusk", ladder=True, dark=False, lit=False, extra=()):
    return [E("sky", sky=sky), E("skyline", seed=31, color="#4a4660" if sky in ("dusk", "sunset") else "#283044", maxH=360),
            E("block", x=820, ladder=ladder, ladderTo=270, dark=dark, litTop=lit), E("garage", x=1330, h=270), E("ground", color="#3f4048")] + list(extra)
def stair(floor, dark=True, extra=()): return [E("stairwell", floorNumber=str(floor), dark=dark)] + list(extra)
def apt(dark=False, extra=(), items=("sofa", "lamp", "shelf", "rug", "picture", "table"), wsky=None):
    r = E("room", seed=6, dark=dark, items=list(items));
    if wsky: r["windowSky"] = wsky
    return [r] + list(extra)
def radio_scene(): return [E("sky", sky="black"), E("rect", color="#14161b"), E("radio_glow", x=960, y=700, scale=2.4)]
def roof(sky, extra=()): return [E("sky", sky=sky), E("skyline", seed=12, color="#3a3650" if sky != "night" else "#161b28", maxH=420, base=820), E("rooftop", solar=True)] + list(extra)

# ---------- Ep 7 scene helpers ----------
def bedroom(dark=True, sleeper=True, awake=False, curtain=True, extra=(), wsky="#fff1c4", stand_open=False):
    els = [E("room", seed=23, wall="#8d8798" if not dark else "#5d5868", floor="#6f553f", windowX=1330, windowSky=wsky, items=["picture"])]
    if curtain: els.append(E("curtains", x=1330, y=260, color="#5c3f4a"))
    els += [E("bed", x=900, y=980, sleeper=sleeper, awake=awake), E("nightstand", x=440, y=985, open=stand_open)]
    if dark: els.append(E("rect", color="#05060c", opacity=.42))
    return els + list(extra)
def hall(extra=(), out=None):
    d = E("doorway", x=1250, y=900)
    if out: d["out"] = out
    return [E("rect", color="#cfc3a6"), E("rect", y0=900, h=300, color="#8a6a4c"), E("rect", y0=872, h=28, color="#a89a7c"), d] + list(extra)
def stairs_scene(extra=(), mark=0):
    return [E("rect", color="#b9ad93"), E("rect", y0=960, h=200, color="#7d6046"), E("house_stairs", x=330, y=960, mark=mark)] + list(extra)
def living(extra=(), **kw):
    return [E("room", seed=37, wall="#cfc3a6", floor="#8a6a4c", windowX=1650, windowSky="#cfe2ea", items=["lamp"], **kw)] + list(extra)
def farm(sky="day", ladder=True, sil=1450, sc=1.0, extra=()):
    return [E("sky", sky=sky), E("cloud", x=420, y=190, w=300, opacity=.6), E("field", color="#a89a55" if sky == "day" else "#7d6a3c", seed=9), E("barn", x=640, y=930, scale=.9),
            E("tree", x=1020, y=925, seed=5, dead=True, size=1.1), E("silo", x=sil, y=950, scale=sc, ladder=ladder)] + list(extra)
def top(sky="day", extra=(), hatch=True, hx=960):
    return [E("sky", sky=sky), E("rect", y0=640, h=460, color="#a39a5a" if sky == "day" else "#6a5638"), E("rect", y0=690, h=16, color="#6b5a3e"), E("skyline", seed=52, color="#8f97a3" if sky == "day" else "#4a3648", base=642, minH=20, maxH=90),
            E("silo_top", hatch=hatch, hatchX=hx)] + list(extra)
NIGHT = [E("sky", sky="darknight"), E("stars")]

# ---------- Ep 8 helpers ----------
PIPE = "#7d5a43"
def pipe(x=874, y=702, length=590, rot=-39.4, **kw): return E("rect", x=x, y=y, x0=0, y0=-11, w=length, h=22, color=PIPE, rot=rot, **kw)
def farm_pipe(sky="sunset", ladder=False, extra=(), pipe_kw=None):
    return farm(sky, ladder=ladder, extra=[pipe(**(pipe_kw or {}))] + list(extra))
def barn_in(hole=False, op=.3, bx=960, bw=320, dark=.3, sleepers=0, extra=(), beam_kw=None):
    els = [E("rect", color="#2f2018")] + [E("rect", x0=x, w=10, color="#1d130e") for x in range(70, 1920, 150)]
    els += [E("rect", y0=0, h=70, color="#22170f"), E("rect", y0=880, h=300, color="#43331f")]
    els += [E("rect", x0=60, y0=780, w=250, h=110, rx=16, color="#a88d45"), E("rect", x0=110, y0=690, w=200, h=95, rx=16, color="#b59a50"), E("rect", x0=1620, y0=790, w=260, h=100, rx=16, color="#9c8340")]
    if sleepers: els.append(E("horde", count=sleepers, seed=44, x0=380, x1=1560, y0=905, y1=1060, pose="sleep", size=.55))
    if dark: els.append(E("rect", color="#05060c", opacity=dark))
    if hole:
        b = E("rect", x0=bx - bw / 2, w=bw, color="#fff3c4", opacity=op)
        if beam_kw: b.update(beam_kw)
        els += [E("rect", x0=bx - bw / 2 - 20, y0=0, w=bw + 40, h=60, color="#f2b46a"), b]
    return els + list(extra)
def wall_down(sky="sunset", extra=()):
    return [E("sky", sky=sky), E("rect", y0=820, h=300, color="#7d6a3c"), E("rect", x0=560, w=800, color="#8d8880"), *[E("rect", x0=560, w=800, y0=y, h=18, color="#67635b") for y in (60, 330, 600)]] + list(extra)
def dws(n, x0, x1, y, sc=.55, pose="walk", seed=0, **kw):
    out = []
    for i in range(n):
        out.append(E("daywalker", x=x0 + (x1 - x0) * i / max(1, n - 1), y=y + ((i * 37 + seed) % 5) * 12, scale=sc, pose=pose, color="#868a92", **kw))
    return out

P1 = [
    B("Fifty-two minutes until *sunset*.",
      S(E("rect", color="#2a1712"), E("clockface", x=960, y=544, hour=5, minute=55, scale=2.0), label="5:55 PM", zoom=(1.0, 1.12), shake=1)),
    B("You're standing on top of a silo, in the middle of nowhere, with the sun turning orange. And your *ladder* is gone.",
      S(*top("sunset", [E("sun", x=1560, y=520, r=80), E("hero", x=640, y=890, pose="scared", **HERO)]), label="DAY 73", zoom=(1.0, 1.15), focus=[760, 700])),
    B("An hour ago, you followed the daywalker across the river. It led you *here*. And then it cut you off.",
      S(*farm("sunset", ladder=False, extra=[E("hero", x=1450, y=192, scale=.32)]), zoom=(1.0, 1.08), focus=[1300, 400]), tt=False),
    B("Below you, behind the open hatch, hundreds of sacs are *moving*. Stretching. Pushing. Waking up.",
      S(E("silo_inside", seed=17, awake=True, beamOp=.12), tint=["#5a0a00", .15], zoom=(1.0, 1.15), shake=2)),
    B("Small gray hands push against the skin, from the *inside*.",
      S(E("rect", color="#1c191f"), E("sac_closeup", x=960, y=760, scale=1.6, loop={"shake": 3}), zoom=(1.0, 1.12)), tt=False),
    B("You kick the hatch *shut*. And you sit on it.",
      S(*top("sunset", [E("hero", x=960, y=885, pose="crouch", **HERO)], hx=960), zoom=(1.05, 1.2), focus=[940, 760], shake=2)),
    B("You empty your backpack. A knife. A flashlight. One road flare. A lighter. Half a bottle of *water*.",
      S(E("rect", color="#7f807c"), *[E("rect", y0=y, h=6, color="#62635f") for y in (180, 420, 700, 960)], E("item", kind="backpack", x=330, y=640, scale=1.8), E("item", kind="knife", x=700, y=560, scale=1.6), E("item", kind="flashlight", x=980, y=600, scale=1.6), E("item", kind="flare", x=1230, y=560, scale=1.6), E("item", kind="lighter", x=1430, y=620, scale=1.6), E("item", kind="water", x=1660, y=640, scale=1.6), pan=[[60, 0], [-60, 0]], zoom=(1.1, 1.1)), tt=False),
    B("No rope. Nothing to climb *down* with. And nobody is coming to help you.",
      S(*top("sunset", [E("sun", x=300, y=560, r=70), E("hero", x=1100, y=890, pose="crouch", facing="left", **HERO)]), zoom=(1.0, 1.1))),
    B("You look over the edge. Sixty feet of smooth concrete. If you jump, you *break*.",
      S(*wall_down(), overlay="SIXTY FEET.", overlayAt=.45, zoom=(1.0, 1.15), focus=[960, 400])),
    B("And if you break a leg, you're still lying here, in the grass, when the sun goes *down*.",
      S(E("sky", sky="sunset"), E("sun", x=960, y=760, r=110), E("field", color="#6b5a38", seed=8), E("silo", x=1450, y=950), E("barn", x=640, y=930, scale=.9), tint=["#3a0a00", .15], zoom=(1.0, 1.06)), tt=False),
    B("Then you see it. A long metal *pipe*.",
      S(*farm_pipe(extra=[E("hero", x=1450, y=192, scale=.32)]), zoom=(1.0, 1.2), focus=[1100, 500])),
    B("It runs from the top of the silo, all the way down to the roof of the red *barn*. An old grain pipe.",
      S(*farm_pipe(), zoom=(1.3, 1.1), focus=[1050, 560])),
    B("Old. Rusty. Brown with age. Held to the wall with a few loose *bolts*.",
      S(E("rect", color="#8d8880"), *[E("rect", y0=y, h=18, color="#67635b") for y in (160, 520, 880)], E("rect", x=-100, y=640, x0=0, y0=-60, w=2300, h=120, color=PIPE, rot=-12), *[E("rect", x0=x, y0=640 - (x - 0) * .212 - 90, w=60, h=60, rx=8, color="#4a3a30") for x in (420, 1180)], zoom=(1.0, 1.12)), tt=False),
    B("It's not a way down. But it's the only one you've *got*.",
      S(*top("sunset", [E("rect", x=1250, y=850, x0=0, y0=-22, w=900, h=44, color=PIPE, rot=16), E("hero", x=1080, y=880, pose="stand", **HERO)]), zoom=(1.0, 1.15), focus=[1300, 760])),
    B("You pull off your belt, and you loop it over the *pipe*.",
      S(E("sky", sky="sunset"), E("rect", x=-100, y=330, x0=0, y0=-40, w=2300, h=80, color=PIPE, rot=8), E("hero", x=960, y=1180, scale=2.4, pose="raise"), E("rect", x0=890, y0=330, w=140, h=34, rx=10, color="#3b2a20"), zoom=(1.0, 1.1), focus=[960, 400])),
    B("Both hands. Tight. Your feet hang over *nothing*.",
      S(E("sky", sky="sunset"), E("rect", y0=900, h=300, color="#7d6a3c"), E("barn", x=420, y=1240, scale=1.2), E("rect", x=-100, y=240, x0=0, y0=-25, w=2300, h=50, color=PIPE, rot=10), E("hero", x=960, y=930, scale=1.4, pose="raise", loop={"bob": 6}), zoom=(1.0, 1.08))),
    B("Below you, the hatch *bangs*. Once. Twice.",
      S(*top("sunset", [E("hero", x=1500, y=880, pose="scared", facing="left", **HERO)]), overlay="BANG.", overlayAt=.25, zoom=(1.0, 1.2), focus=[960, 860], shake=5), tt=False),
    B("You hold your breath. And you let *go*.",
      S(E("sky", sky="sunset"), E("rect", x=-100, y=240, x0=0, y0=-25, w=2300, h=50, color=PIPE, rot=10), E("hero", x=960, y=720, scale=1.4, pose="raise", anim=[mv("x", 1500, 500, .3, 1, "in"), mv("y", 1030, 850, .3, 1, "in")]), label="6:02 PM", zoom=(1.0, 1.05))),
    B("You slide. Fast. Faster than you *planned*.",
      S(*farm_pipe(extra=[E("hero", x=1250, y=545, scale=.45, pose="raise", anim=[mv("x", 1260, 980, 0, 1, "in"), mv("y", 532, 762, 0, 1, "in")])]), zoom=(1.2, 1.35), focus=[1080, 560])),
    B("The barn roof comes up at you. Twenty feet. *Ten*.",
      S(E("sky", sky="sunset"), E("barn", x=960, y=1700, scale=2.6), E("rect", color="#fff3c4", opacity=.06), zoom=(1.0, 1.35), focus=[960, 600], shake=3), tt=False),
    B("And then, right above your head, the first bolt *snaps*.",
      S(E("rect", color="#8d8880"), *[E("rect", y0=y, h=18, color="#67635b") for y in (160, 520, 880)], E("rect", x=-100, y=640, x0=0, y0=-60, w=2300, h=120, color=PIPE, rot=-12, anim=[mv("rot", -12, -4, .4, .7)]), E("rect", x0=700, y0=400, w=60, h=60, rx=8, color="#4a3a30", anim=[mv("y", 0, 600, .45, 1, "in"), mv("x", 0, 300, .45, 1)]), overlay="SNAP.", overlayAt=.5, zoom=(1.0, 1.1), shake=5)),
]

P2 = [
    B("The pipe tears *loose*.",
      S(*farm_pipe(pipe_kw=dict(anim=[mv("rot", -39.4, -10, 0, .8, "in")]), extra=[E("hero", x=980, y=760, scale=.45, pose="scared", anim=[mv("y", 740, 820, .3, .9, "in")])]), label="6:03 PM", zoom=(1.2, 1.3), focus=[900, 640], shake=4)),
    B("You hit the barn roof, and the old wood breaks like *paper*.",
      S(E("sky", sky="sunset"), E("barn", x=960, y=1700, scale=2.6), E("smoke", x=960, y=420, scale=1.3), E("hero", x=960, y=520, scale=1.3, pose="scared", anim=[mv("y", 300, 700, 0, .7, "in")]), overlay="CRASH.", overlayAt=.3, zoom=(1.0, 1.1), shake=6)),
    B("You fall through the dark, and land in a pile of old *hay*.",
      S(*barn_in(hole=True, op=.22, extra=[E("rect", x0=700, y0=830, w=520, h=120, rx=40, color="#b59a50"), E("hero", x=960, y=930, pose="crouch", **HERO, anim=[mv("y", 300, 930, 0, .5, "in")])]), zoom=(1.0, 1.1), shake=2)),
    B("Dust everywhere. Your shoulder *burns*. Your hands are bleeding. But nothing is broken.",
      S(*barn_in(hole=True, op=.2, extra=[E("rect", x0=700, y0=830, w=520, h=120, rx=40, color="#b59a50"), E("smoke", x=960, y=700, scale=1.4, opacity=.6), E("hero", x=960, y=930, pose="crouch", **HERO)]), zoom=(1.2, 1.35), focus=[960, 760]), tt=False),
    B("You lie still. You *listen*.",
      S(*barn_in(hole=True, op=.2, dark=.5, extra=[E("hero", x=960, y=930, pose="crouch", **HERO)]), zoom=(1.3, 1.45), focus=[960, 800]), tt=False),
    B("The barn is dark, because the barn has no *windows*.",
      S(*barn_in(hole=True, op=.18, dark=.45), label="6:05 PM", pan=[[80, 0], [-80, 0]], zoom=(1.1, 1.1))),
    B("And in the dark, the things that hate the sun go to *sleep*.",
      S(*barn_in(dark=.4, sleepers=16), zoom=(1.0, 1.12), focus=[960, 900])),
    B("Your eyes slowly get used to it. Rows of gray shapes. On the floor. Between the old *machines*. Twenty. Maybe thirty.",
      S(*barn_in(dark=.35, sleepers=24), pan=[[120, 0], [-120, 0]], zoom=(1.2, 1.2)), tt=False),
    B("And one of them is already sitting *up*.",
      S(*barn_in(dark=.4, sleepers=10, extra=[E("creature", x=1300, y=980, pose="stand", scale=1.3, facing="left")]), overlay="AWAKE.", overlayAt=.5, zoom=(1.0, 1.3), focus=[1300, 700])),
    B("White eyes. No pupils. Its head turns slowly toward the sound of your *breathing*.",
      S(E("rect", color="#1a1310"), E("creature", x=960, y=1500, scale=3.4, pose="stand", facing="left"), zoom=(1.0, 1.12), focus=[960, 420]), tt=False),
    B("It screams. And all of them *wake*.",
      S(*barn_in(dark=.3, extra=[E("horde", count=18, seed=46, x0=200, x1=1700, y0=880, y1=1040, pose="scream", size=.6)]), shake=6, zoom=(1.0, 1.1))),
    B("You jump back into the *light*.",
      S(*barn_in(hole=True, op=.32, dark=.35, extra=[E("hero", x=960, y=960, pose="raise", **HERO, anim=[mv("x", 700, 960, 0, .5, "out")])]), zoom=(1.0, 1.1))),
    B("The hole you made in the roof lets in one long beam of *sunlight*. You stand right in the middle of it.",
      S(*barn_in(hole=True, op=.34, dark=.4, extra=[E("hero", x=960, y=960, pose="stand", **HERO)]), overlay="SUNLIGHT.", overlayAt=.4, zoom=(1.0, 1.2), focus=[960, 600])),
    B("They stop at the edge. They scream. They can't come *in*.",
      S(*barn_in(hole=True, op=.34, dark=.35, extra=[E("horde", count=8, seed=48, x0=300, x1=730, y0=900, y1=1020, pose="scream", size=.75, facing="right"), E("horde", count=8, seed=49, x0=1190, x1=1650, y0=900, y1=1020, pose="scream", size=.75, facing="left"), E("hero", x=960, y=960, pose="scared", **HERO)]), shake=3, zoom=(1.0, 1.1))),
    B("Long gray fingers reach into the light, and start to *smoke*.",
      S(E("rect", color="#2f2018"), E("rect", x0=700, w=520, color="#fff3c4", opacity=.35), E("creature", x=520, y=1500, scale=3.2, pose="walk", facing="right", speed=1.5), E("smoke", x=760, y=420, scale=1.2), zoom=(1.0, 1.1)), tt=False),
    B("But the sun is going down. And the light is moving up the *wall*.",
      S(*barn_in(hole=True, op=.32, dark=.4, beam_kw=dict(y0=0, h=1088, anim=[mv("y", 0, -500)]), extra=[E("hero", x=960, y=960, pose="scared", **HERO)]), overlay="IT'S MOVING.", overlayAt=.5, zoom=(1.0, 1.1))),
    B("Every minute, your little square of light gets *smaller*. Soon, there won't be any left.",
      S(E("rect", color="#2f2018"), E("rect", y0=880, h=300, color="#43331f"), E("rect", x0=700, y0=870, w=520, h=70, color="#fff3c4", opacity=.6, anim=[mv("x", 0, 200), mv("w", 520, 160)], animProps=["w"]), E("hero", x=960, y=900, scale=1.6, pose="crouch"), zoom=(1.0, 1.15), focus=[960, 800]), tt=False),
    B("Rule number two. They hear *everything*.",
      S(E("rect", color="#8a6a4c"), E("notebook", x=960, y=560, lines=["RULES", "1. They can't see.", {"t": "2. They hear", "red": True}, {"t": "   everything.", "red": True}, "3. They can smell you.", "4. Inside before dark."]), zoom=(1.0, 1.25), focus=[700, 500])),
    B("You throw your water bottle at the far wall, as hard as you *can*.",
      S(*barn_in(hole=True, op=.3, dark=.35, extra=[E("hero", x=960, y=960, pose="point", facing="left", **HERO), E("item", kind="water", x=800, y=600, scale=1.2, anim=[mv("x", 860, 120, 0, .8), mv("y", 640, 520, 0, .8), mv("rot", 0, -540, 0, .8, "linear")])]), zoom=(1.0, 1.06))),
    B("Clang. They turn. They run toward the *sound*.",
      S(*barn_in(dark=.35, extra=[E("horde", count=20, seed=51, x0=500, x1=1800, y0=880, y1=1040, pose="run", size=.6, facing="left")]), overlay="CLANG.", overlayAt=.05, pan=[[0, 0], [160, 0]], shake=3)),
    B("And you run the other way. Through the big doors. Out into the *field*.",
      S(*farm("sunset", ladder=False, extra=[E("hero", x=900, y=990, pose="run", anim=[mv("x", 640, 1100)], **HERO)]), label="6:14 PM", zoom=(1.0, 1.08))),
    B("Then you look up. The silo hatch is *open*.",
      S(*top("sunset", hatch=True, extra=[E("daywalker", x=960, y=880, scale=.8, pose="raise", anim=[mv("y", 980, 860)])]), zoom=(1.0, 1.25), focus=[960, 820])),
    B("And down the wall, head first, like spiders, they come *crawling*.",
      S(*wall_down(extra=[E("daywalker", x=760 + i * 130, y=-40 + (i % 3) * 120, rot=180, scale=.75, pose="raise", color="#868a92", anim=[mv("y", -80 + (i % 3) * 110, 380 + (i % 3) * 120)]) for i in range(5)]), overlay="THEY'RE OUT.", overlayAt=.5, zoom=(1.0, 1.08), shake=1.5)),
]

P3 = [
    B("They're climbing *out*.",
      S(*wall_down(extra=[E("daywalker", x=760 + i * 130, y=200 + (i % 3) * 120, rot=180, scale=.75, pose="raise", color="#868a92", anim=[mv("y", 100 + (i % 3) * 110, 500 + (i % 3) * 120)]) for i in range(5)]), label="6:15 PM", zoom=(1.0, 1.1)), yt=False),
    B("Dozens of small gray bodies. They drop into the tall grass, one after another, and they stand up. In the *sun*.",
      S(*farm("sunset", ladder=False, extra=dws(9, 1250, 1680, 960, sc=.42, pose="stand")), zoom=(1.0, 1.3), focus=[1450, 820])),
    B("No eyes. No noses. No mouths. All of them exactly *the same*.",
      S(E("sky", sky="sunset"), E("sun", x=1500, y=480, r=90), E("field", color="#6b5a38", seed=8), *dws(5, 360, 1560, 1020, sc=1.15, pose="stand"), zoom=(1.0, 1.08)), tt=False),
    B("And all of them turn their heads toward you. At the same *time*.",
      S(E("sky", sky="sunset"), E("field", color="#6b5a38", seed=8), *dws(5, 360, 1560, 1020, sc=1.15, pose="stand", tilt=18), overlay="THEY SEE YOU.", overlayAt=.5, zoom=(1.1, 1.25), shake=1)),
    B("*Run*.",
      S(E("sky", sky="sunset"), E("sun", x=1600, y=560, r=80), E("field", color="#a08a4a", seed=19), E("hero", x=960, y=1000, pose="run", anim=[mv("x", 500, 1400)], **HERO), shake=2)),
    B("It took you forty minutes to walk here from the bridge. You have *thirty*. Maybe less.",
      S(E("rect", color="#2a1712"), E("clockface", x=960, y=544, hour=6, minute=17, scale=2.0), overlay="30 MINUTES.", overlayAt=.4, zoom=(1.0, 1.1))),
    B("Through the yellow fields. Over a broken *fence*. Your lungs are on fire. Your legs are shaking.",
      S(E("sky", sky="sunset"), E("cloud", x=500, y=220, w=300, opacity=.5), E("field", color="#b5a455", seed=21), E("fence", x=960, y=920, w=1600), E("hero", x=900, y=1000, pose="run", anim=[mv("x", 300, 1500)], **HERO), pan=[[0, 0], [-80, 0]]), tt=False),
    B("You look back. They follow you. They don't run. They *walk*. Calm. In one long line.",
      S(E("sky", sky="sunset"), E("sun", x=300, y=600, r=80), E("field", color="#8a7a44", seed=23), *dws(9, 200, 1300, 900, sc=.4, pose="walk"), E("hero", x=1650, y=1000, pose="run", facing="right", **HERO), zoom=(1.0, 1.08))),
    B("Like they know exactly where you're *going*. Like they've always known.",
      S(E("sky", sky="sunset"), E("field", color="#8a7a44", seed=23), *dws(4, 420, 1500, 1040, sc=1.0, pose="walk"), tint=["#3a0a00", .12], zoom=(1.0, 1.12)), tt=False),
    B("Six forty-one. The *bridge*. Six minutes until sunset.",
      S(E("sky", sky="sunset"), E("sun", x=1650, y=640, r=70), E("tree", x=90, y=800, seed=8), E("tree", x=1840, y=800, seed=9), E("river", y0=900), E("bridge", x=960, y=800, w=1560), E("hero", x=300, y=790, scale=.6, pose="run"), label="6:41 PM", zoom=(1.0, 1.1))),
    B("Behind you, the sun touches the *fields*.",
      S(E("sky", sky="sunset"), E("sun", x=960, y=860, r=130), E("field", color="#5a4a2e", seed=8), tint=["#3a0a00", .15], zoom=(1.0, 1.1)), tt=False),
    B("Half the planks are gone. You step from one to the next. One wrong step, and the river takes *you*.",
      S(E("sky", sky="sunset"), E("river", y0=780), *[E("rect", x0=x, y0=700, w=120, h=46, color="#8b6c4a") for x in (40, 200, 520, 680, 1160, 1480, 1640)], E("hero", x=600, y=710, scale=1.4, pose="walk", anim=[mv("x", 240, 720)]), zoom=(1.0, 1.08))),
    B("Halfway across, a plank *cracks*.",
      S(E("sky", sky="sunset"), E("river", y0=780), *[E("rect", x0=x, y0=700, w=120, h=46, color="#8b6c4a") for x in (40, 200, 1160, 1480, 1640)], E("rect", x0=860, y0=700, w=120, h=46, color="#8b6c4a", anim=[mv("rot", 0, 40, .4, .9), mv("y", 0, 300, .5, 1, "in")]), E("hero", x=920, y=710, scale=1.4, pose="scared"), overlay="CRACK.", overlayAt=.4, shake=4)),
    B("You fall. At the last second, your hands catch the edge of the *iron*.",
      S(E("sky", sky="dusk"), E("river", y0=700), E("rect", y0=230, h=60, color="#7a4a34"), E("hero", x=960, y=1060, scale=2.0, pose="raise", anim=[mv("y", 820, 1060, 0, .4, "in")]), zoom=(1.0, 1.1), shake=3)),
    B("Your legs hang over the brown water. Your fingers *slip*.",
      S(E("sky", sky="dusk"), E("river", y0=500), E("rect", y0=-20, h=80, color="#7a4a34"), E("hero", x=960, y=840, scale=2.2, pose="raise", loop={"bob": 5}), zoom=(1.0, 1.15), focus=[960, 300]), tt=False),
    B("One hand lets *go*.",
      S(E("rect", color="#3a2c28"), E("rect", y0=300, h=120, color="#7a4a34"), E("arm_closeup", x=1100, y=560, rot=-70, scale=1.1, anim=[mv("y", 560, 700, .3, .8, "in")]), overlay="SLIPPING.", overlayAt=.4, zoom=(1.0, 1.1), shake=2)),
    B("And a small gray hand grabs your *wrist*.",
      S(E("rect", color="#3a2c28"), E("arm_closeup", x=1000, y=600, wound=True, healed=True), E("rect", x0=1060, y0=440, w=120, h=320, rx=50, color="#9ea2a9"), E("rect", x0=1060, y0=300, w=120, h=200, color="#9ea2a9"), overlay="GRABBED.", overlayAt=.35, zoom=(1.0, 1.15), focus=[1100, 560])),
    B("The same wrist that something grabbed on Day sixty-eight. The one with the *scratch*.",
      S(E("rect", color="#2a1f1c"), E("arm_closeup", x=1000, y=544, wound=True, healed=True, scale=1.3), zoom=(1.1, 1.4), focus=[900, 544]), tt=False),
    B("It's small, but it's *strong*. Much stronger than you. It pulls you back up, onto the planks.",
      S(E("sky", sky="dusk"), E("river", y0=780), *[E("rect", x0=x, y0=700, w=120, h=46, color="#8b6c4a") for x in (40, 200, 520, 680, 1160, 1480, 1640)], E("daywalker", x=760, y=710, scale=1.3, pose="raise"), E("hero", x=1020, y=710, scale=1.4, pose="crouch", anim=[mv("y", 950, 710, 0, .6)]), zoom=(1.0, 1.1))),
    B("The daywalker. It *saved* you.",
      S(E("rect", color="#2b2026"), E("daywalker", x=960, y=1300, scale=4.0, tilt=12), overlay="IT SAVED YOU.", overlayAt=.35, zoom=(1.0, 1.12), focus=[960, 460])),
    B("Then it lets go, steps back, and just *stands* there. It doesn't follow. It just watches you go.",
      S(E("sky", sky="dusk"), E("tree", x=90, y=800, seed=8), E("river", y0=900), E("bridge", x=960, y=800, w=1560), E("daywalker", x=900, y=790, scale=.5), E("hero", x=1350, y=790, scale=.6, pose="walk", facing="right", anim=[mv("x", 1100, 1500)]), zoom=(1.0, 1.15), focus=[1000, 700]), tt=False),
    B("Behind it, across the fields, the sun is *gone*.",
      S(E("sky", sky="dusk"), E("field", color="#3a3026", seed=8), E("barn", x=640, y=930, scale=.9), E("silo", x=1450, y=950), label="6:47 PM", zoom=(1.0, 1.06), tint=["#0a0b18", .25])),
    B("And from the red barn, you hear the *screaming*.",
      S(E("sky", sky="night"), E("field", color="#2a2620", seed=8), E("barn", x=760, y=930, scale=1.1), E("horde", count=14, seed=57, x0=500, x1=1500, y0=900, y1=1040, pose="run", size=.5, facing="right"), overlay="THEY'RE AWAKE.", overlayAt=.4, shake=4, zoom=(1.0, 1.12))),
]

P4 = [
    B("The sun is gone. And they are *coming*.",
      S(E("sky", sky="night"), E("field", color="#2a2620", seed=8), E("horde", count=18, seed=58, x0=200, x1=1700, y0=880, y1=1040, pose="run", size=.55, facing="right"), label="6:47 PM", shake=3), yt=False),
    B("You run the last part of the bridge, jumping over the holes, and you don't look *back*.",
      S(E("sky", sky="night"), E("stars"), E("river", y0=900, color="#1f2a33"), E("bridge", x=960, y=800, w=1560), E("hero", x=1300, y=790, scale=.6, pose="run", anim=[mv("x", 1000, 1700)]), tint=["#05060c", .25])),
    B("Your car is still where you left it. The doors are not *locked*.",
      S(E("sky", sky="night"), E("skyline", seed=81, color="#151b28", windows="dark"), E("ground", color="#24262c", markings=True), E("car", x=1000, y=965), E("hero", x=560, y=990, pose="run", anim=[mv("x", 300, 640)], **HERO), tint=["#05060c", .2]), tt=False),
    B("You open the door. And you *freeze*.",
      S(E("rect", color="#14161c"), E("car", x=1060, y=1500, scale=3.0), E("hero", x=420, y=1100, scale=1.6, pose="scared", facing="right"), zoom=(1.0, 1.1))),
    B("On the driver's seat lies your first *knife*. The one it took from you last night.",
      S(E("rect", color="#1c1e24"), E("rect", x0=300, y0=160, w=1320, h=900, rx=90, color="#4a4f5a"), E("rect", x0=380, y0=520, w=1160, h=40, color="#3c4049"), E("knife", x=960, y=720, scale=3.4, rot=-12), overlay="YOUR KNIFE.", overlayAt=.45, zoom=(1.0, 1.15))),
    B("It was here. Before you. It *knew* you would make it back.",
      S(E("rect", color="#14161c"), E("daywalker", x=960, y=1300, scale=3.6, tilt=-14), tint=["#05060c", .3], zoom=(1.0, 1.1), focus=[960, 480]), tt=False),
    B("Behind you, on the bridge, the first *shapes*.",
      S(E("sky", sky="night"), E("stars"), E("river", y0=900, color="#1f2a33"), E("bridge", x=960, y=800, w=1560), E("horde", count=10, seed=60, x0=300, x1=1000, y0=770, y1=800, size=.4, pose="run", facing="right"), tint=["#05060c", .3])),
    B("You start the car. It makes no *sound*. Headlights off. You drive.",
      S(E("sky", sky="darknight"), E("skyline", seed=82, color="#121722", windows="dark"), E("ground", color="#1c1d22", markings=True), E("car", x=960, y=965, moving=True, anim=[mv("x", 700, 1500, .2, 1, "in")]), tint=["#05060c", .25])),
    B("For the first time since Day sixty-eight, you are outside after *dark*.",
      S(E("sky", sky="darknight"), E("stars", seed=7), E("moon", x=1500, y=180), E("skyline", seed=84, color="#121722", windows="dark"), E("ground", color="#1c1d22"), E("car", x=960, y=965, scale=.7, moving=True, anim=[mv("x", 400, 1500)]), label="7:02 PM"), tt=False),
    B("Shapes on every corner. You drive slowly, and you don't *breathe*.",
      S(E("sky", sky="darknight"), E("skyline", seed=86, color="#121722", windows="dark"), E("ground", color="#1c1d22", markings=True), E("horde", count=10, seed=61, x0=100, x1=700, y0=880, y1=960, size=.5, pose="walk"), E("horde", count=8, seed=62, x0=1300, x1=1850, y0=880, y1=960, size=.5, pose="walk"), E("car", x=960, y=1000, scale=.8, moving=True, anim=[mv("x", 860, 1060)]), tint=["#05060c", .2], zoom=(1.0, 1.08))),
    B("Rule number four. Always be inside before the sun goes down. You *broke* it.",
      S(E("rect", color="#8a6a4c"), E("notebook", x=960, y=560, lines=["RULES", "1. They can't see.", "2. They hear everything.", "3. They can smell you.", {"t": "4. Always be inside", "red": True}, {"t": "before the sun goes down.", "red": True}]), zoom=(1.0, 1.2), focus=[700, 640]), tt=False),
    B("Seven thirty-one. Your *building*. Dark and quiet, the way you left it.",
      S(*fortress_ext(sky="darknight", ladder=False, dark=True, extra=[E("car", x=420, y=975, scale=.6)]), label="7:31 PM", zoom=(1.0, 1.1))),
    B("Through the lobby. Through the gap in the furniture wall. Past every *trap*.",
      S(*stair(8, extra=[E("barricade", x=960, y=900, w=900), E("hero", x=960, y=960, pose="walk", flashlight=True, item="flashlight", anim=[mv("x", 700, 1200)], **HERO)]), zoom=(1.0, 1.08)), tt=False),
    B("Ten floors. Steel door. *Locked*.",
      S(E("rect", color="#2a2d34"), E("rect", x0=700, y0=160, w=520, h=800, color="#5a606b"), E("rect", x0=700, y0=160, w=520, h=800, color="#000", opacity=.0), *[E("rect", x0=1120, y0=y, w=70, h=34, rx=6, color="#c9ccd2") for y in (360, 560, 760)], E("rect", y0=960, h=200, color="#3a3d44"), E("hero", x=520, y=990, pose="hold", facing="right", **HERO), label="FLOOR 10", overlay="LOCKED.", overlayAt=.6, zoom=(1.0, 1.1))),
    B("You sit on the floor, and for a long time, you only *breathe*.",
      S(*apt(dark=True, items=("rug", "shelf", "lamp"), wsky="#0b1020", extra=[E("hero", x=900, y=990, pose="sit", **HERO)]), zoom=(1.0, 1.1)), tt=False),
    B("Then the radio comes *alive*.",
      S(*radio_scene(), overlay="KSSHHH.", overlayAt=.3, zoom=(1.0, 1.1), shake=1)),
    B("\"You see now. It will not let you *fall*.\"",
      S(E("rect", color="#0b0a0e"), E("talker", x=960, y=1560, scale=2.7), E("radio_glow", x=260, y=900, scale=1.2), overlay="\"YOU SEE NOW.\"", zoom=(1.0, 1.12), focus=[960, 520])),
    B("\"You are too important. Eat. Drink. Sleep. We need you *strong*.\"",
      S(E("rect", color="#0b0a0e"), E("talker", x=960, y=2060, scale=4.0), zoom=(1.0, 1.1), focus=[960, 500])),
    B("\"When they are ready, we will come for *you*.\"",
      S(*radio_scene(), E("rect", color="#5a0a00", opacity=.15), zoom=(1.0, 1.15)), tt=False),
    B("You open your notebook, and you write rule number *six*.",
      S(*apt(dark=True, items=("table", "lamp"), wsky="#0b1020", extra=[E("hero", x=900, y=990, pose="sit", item="flashlight", **HERO)]), zoom=(1.05, 1.25), focus=[900, 760])),
    B("They need me *alive*.",
      S(E("rect", color="#8a6a4c"), E("notebook", x=960, y=560, lines=["RULES", "1. They can't see.", "2. They hear everything.", "3. They can smell you.", "4. Inside before dark.", "5. The sun doesn't", "   protect you anymore.", {"t": "6. They need me", "red": True}, {"t": "   alive.", "red": True}]), overlay="RULE SIX.", overlayAt=.3, zoom=(1.0, 1.25), focus=[1250, 520])),
    B("Then you go to the back window, and you switch on the *flashlight*.",
      S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#1c1e25", beam=True), E("hero", x=620, y=1080, scale=1.7, facing="right"), zoom=(1.0, 1.1)), tt=False),
    B("On the roof of the parking garage, small gray figures stand in the moonlight. Not one. *Twelve*.",
      S(E("sky", sky="darknight"), E("stars", seed=23), E("moon", x=1600, y=170), E("garage", x=960, y=1200, w=1700, h=420), E("rect", x0=380, y0=100, w=1160, h=664, color="#fff6c8", opacity=.1), *dws(12, 330, 1590, 760, sc=.62, pose="stand"), overlay="TWELVE.", overlayAt=.6, zoom=(1.0, 1.12))),
    B("And all of them are looking up at *you*.",
      S(E("sky", sky="darknight"), E("garage", x=960, y=1300, w=2100, h=460), *dws(5, 420, 1500, 860, sc=1.1, pose="stand", tilt=-24), tint=["#05060c", .2], zoom=(1.0, 1.15), focus=[960, 600], shake=1)),
    B("Episode nine is coming. Follow so you don't miss it.",
      S(*fortress_ext(sky="darknight", ladder=False, dark=True, lit=True, extra=dws(12, 1180, 1480, 635, sc=.14, pose="stand")), zoom=(1.0, 1.06)), pause=0.3),
]

TAGS_IG = "#zombie #survival #animation #storytime #thesilentcity"
TAGS_TT = "#zombie #survival #apocalypse #animation #storytime #fyp #thesilentcity"
def ig(hook, tease, q, n):
    nxt = f"Part {n + 1} is on my page." if n < 4 else "Episode 9 is coming."
    return f"{hook}\n\n{tease}\n\n{q} 👇\n\n{nxt} Follow so you don't miss it.\n\n🎬 The Silent City – Ep 8 · Part {n}\n\n{TAGS_IG}"
def tk(hook, n): return {"text": f"{hook} Ep 8 · Part {n} 👇 {TAGS_TT}", "title": f"The Silent City – Ep 8 · Part {n}"}
posts = {
    "instagram": [
        ig("Fifty-two minutes until sunset ⏳", "You're stuck on top of a silo, and below you hundreds of sacs are waking up. The only way down is an old rusty pipe… held to the wall by a few loose bolts. 🔩", "Would you have slid down that pipe?", 1),
        ig("You fell into the wrong barn 🌾", "No windows. No light. Rows of gray shapes sleeping on the floor. And one of them is already sitting up. ☀️", "How would you get out?", 2),
        ig("They walk in the sun 👣", "Dozens of small gray bodies climb out of the silo and follow you to the bridge. Then a plank breaks… and something grabs your wrist. 🌉", "Why would it save you?", 3),
        ig("Rule number six 📓", "You made it home after dark for the first time. The radio tells you why they let you live. And on the garage roof, they are waiting. 🌙", "What does rule six mean for you?", 4),
    ],
    "tiktok": [tk("Fifty-two minutes until sunset ⏳", 1), tk("You fell into a barn full of them 🌾", 2), tk("Something grabbed your wrist 🌉", 3), tk("They followed you home 🌙", 4)],
}

youtube = {
    "title": "The Silent City – Episode 8: Fifty-Two Minutes | Zombie Survival Animated Story",
    "description": "You're stuck on top of a silo, fifty-two minutes before sunset, and below you hundreds of sacs are waking up.\n\nYou slide down a rusty pipe, crash into a barn full of sleeping creatures, and race the sun back to the bridge. Then a plank breaks, and something grabs your wrist. Something that needs you alive.\n\nWhat would you have done on top of that silo? Tell me in the comments 👇\n\nThe Silent City is an animated survival story told in the second person: one morning everyone on Earth is gone, and something comes out at night. New episodes every few days. Subscribe so you don't miss Episode 9.\n\n#zombie #survival #animation",
    "tags": ["the silent city", "zombie survival", "animated story", "zombie apocalypse", "survival story", "what would you do", "animation", "horror story", "last man on earth", "whatdoyoudonow"],
    "thumb": {"part": 4, "beat": 23, "t": 0.6, "text": "THEY FOLLOWED YOU"},
}

ep = {"episode": 8, "title": "Fifty-Two Minutes", "days": "73", "youtube": youtube,
      "summary": "5:55 PM on top of the silo, 52 minutes to sunset, the sacs hatching. You slide down a rusty grain pipe on your belt; it tears loose and you crash through the barn roof into the hay. The barn is full of sleeping old ones; one wakes, all wake. You stand in the beam of sunlight from the hole while it moves up the wall, then throw your bottle (rule 2) and run out. Dozens of new daywalkers climb out of the silo and follow you in a line, walking, in the sun. At the bridge a plank breaks; the daywalker grabs your scratched wrist and pulls you up, then stays behind. Sunset 6:47, the barn screams. Your first knife lies on the driver's seat. You drive home in the dark (first time since Day 68), 7:31 PM. The radio: 'It will not let you fall. You are too important. We need you strong. When they are ready, we will come for you.' Rule 6: they need me alive. Twelve small gray figures stand on the garage roof, looking up at your window.",
      "parts": [{"beats": P1, "tt_hook": "NO WAY DOWN."}, {"beats": P2, "tt_hook": "A BARN FULL OF THEM."}, {"beats": P3, "tt_hook": "IT GRABBED YOUR WRIST."}, {"beats": P4, "tt_hook": "THEY FOLLOWED YOU HOME."}], "posts": posts}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
for i, p in enumerate(ep["parts"]):
    n = lambda bs: sum(len(b["text"].split()) for b in bs)
    tt = [b for b in p["beats"] if b.get("tt") is not False]
    print(f"part {i + 1}: {len(p['beats'])} beats, {n(p['beats'])} words | TikTok {len(tt)} beats, {n(tt)} words")
