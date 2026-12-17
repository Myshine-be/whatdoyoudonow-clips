"""Episode 7 — "The Ladder". Generates episode.json next to this file."""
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

P1 = [
    B("The rope ladder is *moving*.",
      S(E("rope_closeup", x=960, y=544, tight=True), label="2:14 AM", zoom=(1.0, 1.12), shake=2)),
    B("It's the middle of the night. You've been sitting by the back window for *hours*, in the dark, watching.",
      S(*apt(dark=True, items=("rug", "shelf"), wsky="#0b1020"), E("hero", x=1180, y=990, pose="sit", item="flashlight", **HERO), label="DAY 73", zoom=(1.0, 1.1)), tt=False),
    B("There is no *wind* tonight.",
      S(E("sky", sky="night"), E("stars"), E("moon", x=420, y=200), E("skyline", seed=61, color="#151b28", windows="dark"), E("tree", x=1500, seed=6, dead=True), E("ground", color="#1d1f26"))),
    B("But the ropes are tight, and they *shake*. Left. Right. Left.",
      S(*fortress_ext(sky="darknight", ladder=False, dark=True, extra=[E("rope_ladder", x=1052, y=316, h=324, w=26, sw=4, loop={"shake": 3})]), zoom=(1.2, 1.5), focus=[1050, 450])),
    B("Something is climbing *up*.",
      S(*NIGHT, E("rect", x0=300, w=620, color="#4b4e57"), E("rope_ladder", x=1060, y=-60, h=1250, w=110, sw=12), E("daywalker", x=1060, y=860, scale=1.3, pose="raise", anim=[mv("y", 1250, 820)]), zoom=(1.0, 1.08), shake=2)),
    B("You press your head against the glass and look down. All you see is *black*.",
      S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#1c1e25"), E("hero", x=620, y=1080, scale=1.7, facing="right"), zoom=(1.0, 1.1)), tt=False),
    B("This ladder is your only way *out*. Tonight, it's the way *in*.",
      S(*fortress_ext(sky="darknight", ladder=False, dark=True, lit=True, extra=[E("rope_ladder", x=1052, y=316, h=324, w=26, sw=4), E("daywalker", x=1052, y=560, scale=.4, pose="raise", anim=[mv("y", 640, 540)])]), zoom=(1.0, 1.25), focus=[980, 420])),
    B("You take out your *knife*, and you open the window.",
      S(*apt(dark=True, items=("rug", "picture"), wsky="#1b2740"), E("hero", x=1180, y=990, pose="hold", item="knife", **HERO), zoom=(1.0, 1.25), focus=[1250, 700])),
    B("You cut the first rope. Back and forth. Back and *forth*. Snap.",
      S(E("rope_closeup", x=960, y=544, knife=True, tight=True), zoom=(1.0, 1.1))),
    B("The ladder swings to one side. The climbing *stops*.",
      S(*fortress_ext(sky="darknight", ladder=False, dark=True, extra=[E("rope_ladder", x=1064, y=316, h=324, w=26, sw=4, anim=[mv("rot", 0, -9, 0, .4)]), E("daywalker", x=1085, y=560, scale=.4, pose="raise")]), zoom=(1.3, 1.5), focus=[1060, 480])),
    B("For three seconds, nothing moves. Not you. Not *it*.",
      S(E("rect", color="#0d1119"), E("hero", x=960, y=1300, scale=2.6, pose="stand"), E("rect", x0=0, w=420, color="#2c2f38"), E("rect", x0=1500, w=420, color="#2c2f38"), zoom=(1.0, 1.08)), tt=False),
    B("Then it climbs *faster*.",
      S(*NIGHT, E("rect", x0=300, w=620, color="#4b4e57"), E("rope_ladder", x=1060, y=-60, h=1250, w=110, sw=12, rot=-4), E("daywalker", x=1080, y=860, scale=1.7, pose="raise", loop={"shake": 5}, anim=[mv("y", 1200, 500)]), overlay="FASTER.", shake=5)),
    B("You cut the second rope. It *tears*. The ladder drops. And your knife slips out of your hand, and falls with it.",
      S(E("rope_closeup", x=960, y=544, cut=2), E("knife", x=900, y=560, scale=1.8, anim=[mv("y", 420, 1250, .35, .8, "in"), mv("rot", 0, 300, .35, .8, "linear")]), zoom=(1.0, 1.06), shake=2)),
    B("You wait for a scream. There is no *scream*.",
      S(E("sky", sky="darknight"), E("stars", seed=19), E("block", x=500, y=900, dark=True, litTop=True), E("ground", color="#17191f"), zoom=(1.0, 1.06)), tt=False),
    B("You switch on the *flashlight*.",
      S(*apt(dark=True, items=("shelf",), wsky="#05070c"), E("hero", x=700, y=990, pose="point", item="flashlight", flashlight=True, **HERO), zoom=(1.0, 1.1))),
    B("It stands on the roof of the parking garage. Not a *scratch*. The ladder lies around its feet.",
      S(E("sky", sky="darknight"), E("garage", x=960, y=1200, w=1700, h=420), E("rect", x0=640, y0=100, w=640, h=664, color="#fff6c8", opacity=.14), E("item", kind="rope", x=1130, y=772, scale=1.3), E("item", kind="rope", x=790, y=776, scale=1.1),
        E("daywalker", x=960, y=780, scale=1.6), zoom=(1.0, 1.1), focus=[960, 600])),
    B("And in its small gray hand, it holds your *knife*.",
      S(E("rect", color="#0d1018"), E("daywalker", x=820, y=1120, scale=2.7, pose="hold", item="knife"), overlay="YOUR KNIFE.", overlayAt=.35, zoom=(1.0, 1.15), focus=[960, 620])),
    B("Then it moves the knife through the air. Back and forth. Back and forth. Exactly the way *you* did.",
      S(E("sky", sky="darknight"), E("garage", x=960, y=1200, w=1700, h=420), E("daywalker", x=900, y=780, scale=1.9, pose="cut", item="knife"), zoom=(1.05, 1.2), focus=[960, 520])),
    B("When the sun is up, you walk over to that *roof*.",
      S(E("sky", sky="dawn"), E("sun", x=1560, y=420, r=70), E("skyline", seed=63, color="#8c8da0", maxH=380, base=800), E("garage", x=960, y=1240, w=2100, h=440), E("hero", x=700, y=790, pose="walk", anim=[mv("x", 480, 820)], **HERO), label="7:30 AM"), tt=False),
    B("The ladder is gone. The knife is gone. But it left you *something*.",
      S(E("sky", sky="dawn"), E("skyline", seed=63, color="#8c8da0", maxH=300, base=800), E("garage", x=960, y=1240, w=2100, h=440), E("hero", x=640, y=790, pose="crouch", **HERO), E("rect", x0=985, y0=772, w=90, h=10, color="#f6f2e6"), E("puddle", x=1030, y=768, w=34, color="#5d5f66"), zoom=(1.1, 1.5), focus=[900, 720])),
    B("An old *photo*, under a small stone.",
      S(E("rect", color="#86888d"), E("photo", x=960, y=544, smudge=True, scale=.62, rot=-5), E("puddle", x=1010, y=300, w=130, color="#4d4f55", scale=1.0), zoom=(1.0, 1.1))),
    B("A man with a blue cap, smiling, in front of a *house*.",
      S(E("rect", color="#5b5d63"), E("photo", x=960, y=544, smudge=True, rot=-2), zoom=(1.0, 1.25), focus=[760, 640])),
    B("That man is *you*. And that is your old house.",
      S(E("rect", color="#3a3c42"), E("photo", x=960, y=544, smudge=True, rot=1), overlay="IT'S YOU.", zoom=(1.35, 1.5), focus=[740, 640], shake=1)),
]

P2 = [
    B("It left you a *photo* of yourself.",
      S(E("rect", color="#3a3c42"), E("photo", x=960, y=544, smudge=True, rot=2), label="DAY 73", zoom=(1.3, 1.0), focus=[760, 640]), yt=False),
    B("That photo was hanging in your *hallway*. You left it there the day you moved out.",
      S(E("rect", color="#cfc3a6"), E("rect", y0=900, h=300, color="#8a6a4c"), E("photo", x=700, y=420, scale=.42, crease=False), E("rect", x0=1120, y0=270, w=190, h=250, color="#5b4433"), E("rect", x0=1136, y0=286, w=158, h=218, color="#a9c6d8"), E("rect", x0=1400, y0=300, w=230, h=180, color="#5b4433"), E("rect", x0=1416, y0=316, w=198, h=148, color="#d9c27a"), zoom=(1.0, 1.15), focus=[760, 460])),
    B("So it walked through your door, looked at your walls, and *picked* one.",
      S(*hall([E("daywalker", x=700, y=930, scale=1.25, facing="left", pose="raise"), E("rect", x0=330, y0=330, w=230, h=180, color="#5b4433"), E("rect", x0=346, y0=346, w=198, h=148, color="#c4d2b4")]), zoom=(1.0, 1.08)), tt=False),
    B("At eleven o'clock, you stop the car in your old *street*.",
      S(*city_day(71, "#b3bcc7"), E("house", x=300, seed=41, style="siding"), E("house", x=800, seed=42, style="brick"), E("house", x=1330, seed=43, style="garage"), E("tree", x=1700, seed=13), E("ground", color="#5c5d64", markings=True), E("car", x=900, y=985, scale=.9, moving=True, anim=[mv("x", 300, 900, 0, .9, "out")]), label="11:00 AM")),
    B("The same cars. The same mailboxes. The same garden chairs. Only the grass is up to your *knees* now.",
      S(E("sky", sky="day"), E("cloud", x=1400, y=170), E("house", x=420, seed=44, style="cottage"), E("house", x=1500, seed=45, style="gable"), E("field", color="#7c9455", seed=12), E("car", x=960, y=960, scale=.75, wreck=True), E("fence", x=420, y=960, w=560), pan=[[40, 0], [-70, 0]]), tt=False),
    B("And there it is. Your *house*.",
      S(E("sky", sky="day"), E("cloud", x=350, y=190), E("tree", x=330, seed=7, size=1.3), E("ground", color="#7c9455", sidewalk=False), E("house", x=1020, y=905, seed=5, style="gable", color="#ece3b4", roof="#6b3f32", scale=1.9), E("rect", x0=969, y0=726, w=102, h=178, color="#16171c"), E("hero", x=420, y=990, **HERO), zoom=(1.0, 1.12), focus=[960, 650])),
    B("The front door is *open*. You remember closing it.",
      S(E("rect", color="#ece3b4"), *[E("rect", y0=y, h=5, color="#d3c999") for y in range(60, 1000, 70)], E("rect", x0=690, y0=190, w=430, h=760, color="#16171c"), E("rect", x0=1120, y0=160, w=190, h=820, color="#7a3b2e"), E("rect", x0=650, y0=160, w=40, h=790, color="#f6f2e6"), E("rect", x0=650, y0=160, w=480, h=36, color="#f6f2e6"), E("rect", y0=950, h=200, color="#a9a18f"), overlay="OPEN.", zoom=(1.0, 1.25), focus=[900, 600])),
    B("You step *inside*.",
      S(*hall([E("hero", x=1050, y=950, pose="walk", facing="left", anim=[mv("x", 1220, 860)], **HERO)]), label="11:08 AM")),
    B("Small gray *handprints*. On the door. On the wall. All the way down the hallway.",
      S(E("rect", color="#cfc3a6"), E("rect", y0=900, h=300, color="#8a6a4c"), E("rect", y0=872, h=28, color="#a89a7c"), E("handprints", x=220, y=600, count=9, dx=185, s=.62), pan=[[90, 0], [-120, 0]], zoom=(1.1, 1.1))),
    B("Your photos are not on the wall anymore. They're on the floor. In one straight *line*.",
      S(E("rect", color="#8a6a4c"), *[E("rect", y0=y, h=5, color="#6f543b") for y in range(40, 1088, 130)], E("photo_row", x=960, y=544), zoom=(1.0, 1.12), pan=[[60, 0], [-60, 0]])),
    B("You as a child. You at school. You on your first day at work. You with people whose names you try not to *think* about.",
      S(E("rect", x0=-800, w=3600, color="#7d6046"), *[E("rect", x0=-800, w=3600, y0=y, h=5, color="#65492f") for y in range(80, 1088, 130)], E("photo_row", x=960, y=544, scale=1.7), pan=[[520, 0], [-520, 0]], zoom=(1.0, 1.0)), tt=False),
    B("And they are in the right *order*. From the first one to the last.",
      S(*hall([E("hero", x=640, y=960, pose="crouch", **HERO), *[E("rect", x0=780 + i * 90, y0=990, w=70, h=16, color="#5b4433") for i in range(6)]], out="#cfe2ea"), zoom=(1.1, 1.3), focus=[860, 820]), tt=False),
    B("It didn't come here to hunt you. It came here to *study* you.",
      S(E("rect", color="#2a2320"), E("photo_row", x=960, y=800, n=5, scale=.8), E("daywalker", x=960, y=980, scale=3.0, tilt=14), tint=["#0a0a12", .25], zoom=(1.0, 1.14), focus=[960, 500])),
    B("Then you see the living room *wall*. Something has been drawing on it, with black coal from your fireplace.",
      S(*living([E("rect", h=900, w=1400, color="#cfc3a6"), E("coal_map", x=820, y=440, scale=.46, step=3), E("rect", y0=872, h=28, color="#a89a7c"), E("rect", y0=900, h=300, color="#8a6a4c"), E("hero", x=1390, y=1010, facing="left", **HERO)]), zoom=(1.0, 1.1))),
    B("A tall *building*. Yours.",
      S(E("coal_map", x=960, y=544, step=1), zoom=(1.2, 1.45), focus=[420, 520])),
    B("A river. And three *circles*.",
      S(E("coal_map", x=960, y=544, step=3), zoom=(1.0, 1.1))),
    B("And from your building, right across the water, a red line runs to the last *circle*.",
      S(E("coal_map", x=960, y=544, step=4), zoom=(1.05, 1.3), focus=[1300, 600])),
    B("It isn't a drawing. It's a *map*.",
      S(E("coal_map", x=960, y=544, step=4), overlay="IT'S A MAP.", zoom=(1.0, 1.04), tint=["#000", .18])),
    B("You open your notebook, and copy every *line*. Your hand isn't steady.",
      S(E("rect", color="#8a6a4c"), E("notebook", x=960, y=560, lines=["DAY 73", "Nest 1: the city", "Nest 2: the south", "Nest 3: across", "   the river", {"t": "It drew me a map.", "red": True}, {"t": "Why?", "red": True}]), zoom=(1.0, 1.12)), tt=False),
    B("And then you *hear* it. Right above your head.",
      S(*living([E("hero", x=760, y=1000, pose="scared", **HERO)]), E("rect", y0=0, h=110, color="#8d8064"), zoom=(1.0, 1.15), focus=[760, 560], shake=1)),
    B("In your bedroom, something is *breathing*.",
      S(*stairs_scene(mark=0), E("rect", color="#05060c", opacity=.5), overlay="BREATHING.", overlayAt=.45, zoom=(1.0, 1.25), focus=[1400, 300])),
    B("The daywalker doesn't have a *mouth*.",
      S(E("rect", color="#14161d"), E("daywalker", x=960, y=1330, scale=4.3), zoom=(1.0, 1.1), focus=[960, 480])),
    B("So this is something *else*.",
      S(E("rect", color="#0a0a0e"), E("rect", x0=720, y0=120, w=480, h=1000, color="#403b50"), E("rect", x0=720, y0=120, w=130, h=1000, color="#4a3a2c"), E("creature", x=1030, y=960, scale=1.9, color="#15161b", pose="stand"), overlay="SOMETHING ELSE.", overlayAt=.3, zoom=(1.0, 1.15), shake=1.5)),
]

P3 = [
    B("Something is *breathing* in your bedroom.",
      S(*stairs_scene(), E("rect", color="#05060c", opacity=.45), E("hero", x=180, y=1000, **HERO), label="11:40 AM", zoom=(1.0, 1.15), focus=[1200, 400]), yt=False),
    B("You should leave. But there's a second *knife* up there, in the drawer next to your bed.",
      S(E("rect", color="#5d5868"), E("nightstand", x=960, y=1000, scale=3.6, open=True), E("item", kind="knife", x=930, y=700, scale=2.0), zoom=(1.0, 1.12), focus=[960, 680])),
    B("After last night, you have nothing left to fight with. And nobody survives out here with empty *hands*.",
      S(E("sky", sky="night"), E("ground", color="#202228"), E("horde", count=14, seed=31, x0=1000, x1=1900, size=.8, facing="left"), E("hero", x=480, pose="scared", **HERO), zoom=(1.0, 1.08)), tt=False),
    B("Thirteen steps. You lived here for *years*. You know every sound this house makes, and where it makes it.",
      S(*stairs_scene([E("hero", x=376, y=904, pose="stand")]), zoom=(1.0, 1.06)), tt=False),
    B("The third step *creaks*. You step over it.",
      S(*stairs_scene([E("hero", x=650, y=736, pose="walk", anim=[mv("x", 470, 670), mv("y", 848, 736)])], mark=3), zoom=(1.25, 1.35), focus=[640, 700])),
    B("The bedroom is dark, even now. The curtains are *closed*.",
      S(*bedroom(sleeper=False), zoom=(1.05, 1.2), focus=[1330, 450])),
    B("And in your own bed, under your own blanket, one of them is *sleeping*.",
      S(*bedroom(), overlay="IN YOUR BED.", overlayAt=.5, zoom=(1.0, 1.3), focus=[800, 800])),
    B("Long gray fingers on your *pillow*. Its chest goes up. And down. Slowly.",
      S(E("rect", color="#4a4655"), E("bed", x=1500, y=1220, scale=3.0, sleeper=True), E("rect", color="#05060c", opacity=.25), zoom=(1.0, 1.1), focus=[800, 640]), tt=False),
    B("The drawer is right next to its *head*. If it smells you, it's over.",
      S(*bedroom(extra=[E("hero", x=230, y=1000, pose="crouch", **HERO)]), zoom=(1.2, 1.4), focus=[500, 840]), tt=False),
    B("You hold your breath. You open it. One inch. *Two*.",
      S(*bedroom(stand_open=True, extra=[E("hero", x=250, y=1000, pose="hold", **HERO)]), zoom=(1.35, 1.5), focus=[460, 820])),
    B("Your hand closes around the *knife*.",
      S(E("rect", color="#2a1d14"), E("rect", x0=0, y0=780, h=400, color="#8b6c4a"), E("knife", x=1010, y=560, scale=4.2), E("rect", x0=0, y0=500, w=560, h=170, rx=30, color="#8a8f98"), E("rect", x0=520, y0=480, w=330, h=210, rx=80, color="#f2d5bd"), E("rect", color="#05060c", opacity=.2), zoom=(1.0, 1.1))),
    B("And then, downstairs, somebody *knocks*.",
      S(*hall(), label="11:52 AM", zoom=(1.0, 1.15), focus=[1250, 620], shake=1)),
    B("Tap. Tap. *Tap*.",
      S(*hall([E("daywalker", x=1170, y=905, scale=1.3, pose="raise", facing="right")]), zoom=(1.2, 1.35), focus=[1200, 640], shake=4)),
    B("The white eyes *open*.",
      S(E("rect", color="#4a4655"), E("bed", x=1560, y=1250, scale=3.2, sleeper=True, awake=True), E("rect", color="#05060c", opacity=.2), overlay="AWAKE.", zoom=(1.0, 1.2), focus=[900, 620], shake=2)),
    B("The daywalker stands in your front door, in the bright sun. It knows they *hear* everything. It did that on purpose.",
      S(E("sky", sky="day"), E("sun", x=1500, y=180), E("ground", color="#7c9455", sidewalk=False), E("house", x=900, y=905, seed=5, style="gable", color="#ece3b4", roof="#6b3f32", scale=2.3), E("rect", x0=839, y0=688, w=122, h=216, color="#16171c"), E("daywalker", x=905, y=930, scale=1.1), zoom=(1.0, 1.4), focus=[905, 800])),
    B("The thing in your bed sits up. It screams. It *jumps*.",
      S(*bedroom(sleeper=False, extra=[E("creature", x=800, y=940, pose="scream", facing="left", scale=1.35, anim=[mv("x", 980, 560, .45, 1, "in"), mv("y", 840, 980, .45, 1)]), E("hero", x=250, y=1010, pose="scared", **HERO)]), shake=5, zoom=(1.0, 1.15), focus=[600, 700])),
    B("You don't run. You grab the curtains, and you *pull*.",
      S(*bedroom(sleeper=False, curtain=False, extra=[E("curtains", x=1330, y=260, color="#5c3f4a", anim=[mv("y", 260, 1200, .6, .95, "in"), mv("rot", 0, 12, .6, .95)]), E("hero", x=1180, y=1000, pose="raise", **HERO)]), zoom=(1.05, 1.2), focus=[1250, 600])),
    B("*Sunlight*.",
      S(*bedroom(dark=False, sleeper=False, curtain=False), E("rect", color="#fff3c4", opacity=.6), overlay="SUNLIGHT.", zoom=(1.1, 1.0))),
    B("It burns before it can *reach* you.",
      S(*bedroom(dark=False, sleeper=False, curtain=False, extra=[E("creature", x=720, y=980, pose="scream", scale=1.25, loop={"shake": 4}), E("smoke", x=720, y=800, scale=1.1), E("fire", x=720, y=985, size=.8), E("rect", color="#fff3c4", opacity=.14), E("hero", x=1500, y=1000, pose="scared", facing="left", **HERO)]), zoom=(1.0, 1.12), shake=2)),
    B("When the smoke clears, the daywalker is at the bottom of the stairs. Its head is *tilted*.",
      S(*stairs_scene([E("daywalker", x=190, y=985, scale=1.35, tilt=20), E("hero", x=1290, y=400, facing="left")]), zoom=(1.0, 1.1))),
    B("It wasn't trying to *kill* you. It wanted to see what you would do.",
      S(E("rect", color="#b9ad93"), E("daywalker", x=960, y=1180, scale=3.3, tilt=20), overlay="IT WAS A TEST.", overlayAt=.5, zoom=(1.0, 1.12), focus=[960, 520])),
    B("Then it lifts one arm, and *points*.",
      S(*hall([E("daywalker", x=760, y=950, scale=1.5, pose="point")]), zoom=(1.05, 1.2), focus=[900, 680])),
    B("East. Across the *river*. The last circle on the map.",
      S(E("coal_map", x=960, y=544, step=4), zoom=(1.3, 1.6), focus=[1480, 610])),
    B("It wants you to *follow*.",
      S(E("sky", sky="day"), E("cloud", x=500, y=180), E("house", x=250, seed=42, style="brick"), E("tree", x=700, seed=15), E("ground", color="#6a6b70", markings=True), E("daywalker", x=1200, y=960, scale=1.0, pose="run", anim=[mv("x", 900, 1500)]), overlay="FOLLOW ME.", overlayAt=.35, zoom=(1.0, 1.08))),
]

P4 = [
    B("It wants you to follow. And you *do*.",
      S(*city_day(81, "#a4acb8"), E("ground", color="#55565e", markings=True), E("car", x=960, y=965, moving=True, anim=[mv("x", 600, 1150)]), label="DAY 73", pan=[[40, 0], [-80, 0]])),
    B("It takes you *hours* to find a way across. The old steel bridge is rusty, and half the planks are gone.",
      S(E("sky", sky="overcast"), E("tree", x=90, y=800, seed=8), E("tree", x=1840, y=800, seed=9), E("river", y0=900), E("bridge", x=960, y=800, w=1560), E("hero", x=700, y=790, pose="walk", scale=.6, anim=[mv("x", 400, 1000)]), label="4:30 PM", zoom=(1.0, 1.1))),
    B("On the other side, nothing but yellow *fields*.",
      S(E("sky", sky="day"), E("cloud", x=1200, y=200, w=340), E("field", color="#b5a455", seed=19), E("fence", x=1500, y=905, w=700), E("tree", x=300, y=905, seed=31, size=.9), E("hero", x=820, y=1000, pose="walk", anim=[mv("x", 700, 980)], **HERO), pan=[[30, 0], [-60, 0]]), tt=False),
    B("And one farm. With a tall gray *silo*.",
      S(*farm(), label="5:10 PM", zoom=(1.0, 1.15), focus=[1200, 600])),
    B("You check the sky. An hour and a half of *light*. That's just enough.",
      S(E("sky", sky="day"), E("sun", x=1300, y=430, r=85), E("cloud", x=600, y=230, w=320), E("field", color="#a89a55", seed=29), E("hero", x=640, y=990, pose="raise", **HERO), zoom=(1.0, 1.06)), tt=False),
    B("From the top of the silo hangs a *rope ladder*.",
      S(*farm(sil=1080, sc=1.0)[:3], E("silo", x=960, y=1000, scale=1.25, ladder=True), zoom=(1.0, 1.2), focus=[900, 400])),
    B("*Your* rope ladder. Tied with your own knots.",
      S(E("sky", sky="day"), E("rect", x0=420, w=1100, color="#a3a49f"), *[E("rect", x0=420, w=1100, y0=y, h=22, color="#77786f") for y in (120, 480, 840)], E("rope_ladder", x=960, y=-40, h=1250, w=240, sw=26), E("item", kind="rope", x=842, y=190, scale=1.2), E("item", kind="rope", x=1080, y=190, scale=1.2), overlay="YOUR ROPE LADDER.", zoom=(1.0, 1.12))),
    B("You know it's *bait*. But you have to see what's in there.",
      S(E("sky", sky="day"), E("rect", y0=820, h=300, color="#a89a55"), E("silo", x=1380, y=1300, scale=1.9, ladder=True), E("hero", x=620, y=1000, **HERO), zoom=(1.0, 1.08)), tt=False),
    B("You climb. And you don't look *down*.",
      S(E("sky", sky="day"), E("cloud", x=300, y=600, w=300), E("rect", x0=640, w=900, color="#a3a49f"), *[E("rect", x0=640, w=900, y0=y, h=18, color="#77786f") for y in (60, 330, 600, 870)], E("rope_ladder", x=1000, y=-60, h=1250, w=120, sw=12), E("hero", x=960, y=900, pose="raise", anim=[mv("y", 1150, 720)], **HERO), zoom=(1.0, 1.05))),
    B("At the top, there's an open *hatch*. You look inside.",
      S(*top("day", [E("hero", x=640, y=905, pose="crouch", **HERO)]), zoom=(1.0, 1.2), focus=[860, 820])),
    B("*Sacs*. Hundreds of them. From the floor, all the way up to the roof.",
      S(E("silo_inside", seed=17), overlay="HUNDREDS.", overlayAt=.35, zoom=(1.3, 1.0))),
    B("The sun falls through the hatch, right on top of them. And they don't *burn*.",
      S(E("rect", color="#1c191f"), E("sac_closeup", x=420, y=640, scale=.8), E("sac_closeup", x=1500, y=640, scale=.8), E("sac_closeup", x=960, y=560), E("rect", x0=560, w=800, color="#fff3c4", opacity=.22), zoom=(1.0, 1.1))),
    B("Small. Gray. Smooth. No eyes. No *mouths*.",
      S(E("rect", color="#1c191f"), E("sac_closeup", x=960, y=760, scale=1.7), zoom=(1.0, 1.1)), tt=False),
    B("This is not a nest of *monsters*. This is an army that walks in the sun.",
      S(E("sky", sky="sunset"), E("sun", x=960, y=560, r=120), E("field", color="#6b5a38", seed=8), *[E("daywalker", x=240 + (i % 7) * 240 + (i // 7) * 120, y=920 + (i // 7) * 70, scale=.75 + (i // 7) * .2, color="#80848c") for i in range(13)], overlay="AN ARMY.", overlayAt=.5, zoom=(1.0, 1.1))),
    B("Then, from deep below, that calm, slow *voice*.",
      S(E("silo_inside", seed=17, beamOp=.12), E("rect", color="#000", opacity=.5), E("talker", x=960, y=1040, scale=.9), zoom=(1.0, 1.25), focus=[960, 760]), tt=False),
    B("\"You came. It told us you *would*.\"",
      S(E("rect", color="#0b0a0e"), E("sac_closeup", x=250, y=640, scale=.7, opacity=.5), E("sac_closeup", x=1670, y=640, scale=.7, opacity=.5), E("talker", x=960, y=1560, scale=2.7), overlay="\"YOU CAME.\"", zoom=(1.0, 1.12), focus=[960, 520])),
    B("\"We asked it to learn how you think. It learns *fast*.\"",
      S(E("rect", color="#0b0a0e"), E("talker", x=960, y=2060, scale=4.0), zoom=(1.0, 1.1), focus=[960, 500]), tt=False),
    B("You turn around. The daywalker stands behind you. With your *knife*.",
      S(*top("sunset", [E("hero", x=1350, y=900, pose="scared", facing="left", **HERO), E("daywalker", x=560, y=920, scale=1.25, pose="hold", item="knife")]), zoom=(1.0, 1.2), focus=[800, 740])),
    B("It cuts the first rope. Back and forth. Exactly the way you *taught* it.",
      S(E("rope_closeup", x=960, y=544, knife=True, gray=True, bg="#c98a55", wall="#7f807c"), zoom=(1.0, 1.12))),
    B("Then the second. The ladder *falls*.",
      S(E("sky", sky="sunset"), E("field", color="#7d6a3c", seed=9), E("silo", x=960, y=1000), E("rope_ladder", x=905, y=290, h=650, w=34, sw=5, anim=[mv("y", 290, 900, .3, .9, "in"), mv("rot", 0, 50, .3, .9)]), E("hero", x=960, y=242, scale=.42, pose="scared"), zoom=(1.0, 1.05), shake=2)),
    B("It climbs down the wall like a *spider*, and it doesn't look back.",
      S(E("sky", sky="sunset"), E("rect", x0=560, w=900, color="#8d8880"), *[E("rect", x0=560, w=900, y0=y, h=18, color="#67635b") for y in (60, 330, 600, 870)], E("daywalker", x=1000, y=300, rot=180, scale=1.3, pose="raise", anim=[mv("y", -50, 760)], loop={"shake": 2}), zoom=(1.0, 1.06)), tt=False),
    B("No ladder. No way *down*. And the sun is turning orange.",
      S(*top("sunset", [E("sun", x=1560, y=520, r=80), E("hero", x=640, y=890, **HERO)]), label="5:55 PM", zoom=(1.25, 1.0), focus=[800, 700])),
    B("Fifty-two minutes until *sunset*.",
      S(E("rect", color="#2a1712"), E("clockface", x=960, y=544, hour=5, minute=55, scale=2.0), overlay="52 MINUTES.", overlayAt=.2, zoom=(1.0, 1.1))),
    B("And below you, in the dark, hundreds of sacs start to *move*.",
      S(E("silo_inside", seed=17, awake=True, beamOp=.14), tint=["#5a0a00", .18], zoom=(1.0, 1.2), shake=3)),
    B("Episode eight is coming. Follow so you don't miss it.",
      S(*farm("sunset", ladder=False, sil=1250, extra=[E("hero", x=1250, y=192, scale=.32)]), zoom=(1.0, 1.05), focus=[1250, 200]), pause=0.3),
]

TAGS_IG = "#zombie #survival #animation #storytime #thesilentcity"
TAGS_TT = "#zombie #survival #apocalypse #animation #storytime #fyp #thesilentcity"
def ig(hook, tease, q, n):
    nxt = f"Part {n + 1} is on my page." if n < 4 else "Episode 8 is coming."
    return f"{hook}\n\n{tease}\n\n{q} 👇\n\n{nxt} Follow so you don't miss it.\n\n🎬 The Silent City – Ep 7 · Part {n}\n\n{TAGS_IG}"
def tk(hook, n): return {"text": f"{hook} Ep 7 · Part {n} 👇 {TAGS_TT}", "title": f"The Silent City – Ep 7 · Part {n}"}
posts = {
    "instagram": [
        ig("Something is climbing up 🪜", "2:14 in the morning. Your only way out just became the way in. You cut the ropes… and in the morning, it has left you something. 📷", "Would you have cut the ladder?", 1),
        ig("It was in your old house 🏚️", "Small gray handprints in the hallway. Your photos on the floor, in one straight line. And a map on the living room wall, drawn in coal. 🗺️", "Why would it draw you a map?", 2),
        ig("There's something in your bed 🛏️", "You need the knife. It's in the drawer, right next to its head. You open it, one inch at a time… and then somebody knocks downstairs. 🚪", "Would you have gone up those stairs?", 3),
        ig("It wanted you to follow 🌾", "An empty farm. A silo without windows. And your own rope ladder, hanging from the top. You climb up, and you look inside. 😨", "How would you get down?", 4),
    ],
    "tiktok": [tk("Something is climbing up your ladder 🪜", 1), tk("It was in your old house 🏚️", 2), tk("There's something sleeping in your bed 🛏️", 3), tk("You should not have followed it 🌾", 4)],
}

youtube = {
    "title": "The Silent City – Episode 7: The Ladder | Zombie Survival Animated Story",
    "description": "It's the middle of the night, and the rope ladder outside your window is moving. Something is climbing up.\n\nYou cut the ropes. But the daywalker is watching, and it learns from everything you do. In the morning it has left you a photo, from a house you haven't seen in weeks. And it wants you to follow.\n\nWould you have climbed that silo? Tell me in the comments 👇\n\nThe Silent City is an animated survival story told in the second person: one morning everyone on Earth is gone, and something comes out at night. New episodes every few days. Subscribe so you don't miss Episode 8.\n\n#zombie #survival #animation",
    "tags": ["the silent city", "zombie survival", "animated story", "zombie apocalypse", "survival story", "what would you do", "animation", "horror story", "last man on earth", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 16, "t": 0.2, "text": "IT HAS MY KNIFE"},
}

ep = {"episode": 7, "title": "The Ladder", "days": "73", "youtube": youtube,
      "summary": "At 2:14 AM the daywalker climbs the rope ladder; you cut both ropes and drop your knife. It takes both and leaves a photo of you from your old house. There it has laid out your photos in order and drawn a coal map: your building, the river, three circles, a line to the third. An old one sleeps in your bed; the daywalker knocks to wake it, you burn it with sunlight: a test. It points east. Across the river: a farm with a silo, your ladder hanging from it. Inside: hundreds of sacs with daywalkers. The voice: 'You came. It told us you would.' The daywalker cuts the ladder with your knife, the way you taught it. You are stuck on top, 52 minutes before sunset.",
      "parts": [{"beats": P1, "tt_hook": "SOMETHING IS CLIMBING."}, {"beats": P2, "tt_hook": "IT KNOWS WHO YOU ARE."}, {"beats": P3, "tt_hook": "IT'S IN YOUR BED."}, {"beats": P4, "tt_hook": "IT WAS A TRAP."}], "posts": posts}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
for i, p in enumerate(ep["parts"]):
    n = lambda bs: sum(len(b["text"].split()) for b in bs)
    tt = [b for b in p["beats"] if b.get("tt") is not False]
    print(f"part {i + 1}: {len(p['beats'])} beats, {n(p['beats'])} words | TikTok {len(tt)} beats, {n(tt)} words")
