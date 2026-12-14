"""Episode 6 — "Day Walker". Generates episode.json next to this file."""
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

P1 = [
    B("For seventy days, the *sun* was the one thing that kept you alive.",
      S(*city_day(9), E("ground", color="#6d6a66"), E("sun", x=960, y=260, r=80), E("hero", x=700, **HERO), zoom=(1.12, 1.0), label="DAY 70")),
    B("Now something *walks* in it.",
      S(E("sky", sky="day"), E("skyline", seed=4, color="#b4bcc6"), E("ground", color="#7a7670", ash=True),
        E("daywalker", x=960, pose="walk", facing="left", anim=[mv("x", 1250, 900)], **DW), zoom=(1.0, 1.25), focus=[960, 760])),
    B("You watch the dark *tower* burn until the sun goes down.",
      S(*roof("sunset", [E("tower", x=1400, y=820, scale=.55), E("fire", x=1400, y=400, size=.6), E("smoke", x=1400, y=380, scale=1.2),
                         E("hero", x=1000, y=860, pose="stand", **HERO)]), label="DAY 70")),
    B("Black smoke rises over the city like a *flag*.",
      S(E("sky", sky="dusk"), E("skyline", seed=18, color="#3b3550", windows="dark"), E("smoke", x=960, y=620, scale=2.2), E("smoke", x=1100, y=640, scale=1.6), E("ground", color="#2c2b33"), zoom=(1.0, 1.1))),
    B("That night, you don't sleep. You sit by the *steel door* with your flashlight in your lap, and you listen.",
      S(*apt(dark=True, items=("shelf", "rug", "picture"), wsky="#0e1424"), E("hero", x=640, y=990, pose="sit", item="flashlight", **HERO), label="DAY 70")),
    B("Nothing comes. No groans. No footsteps. Just the *wind*.",
      S(E("sky", sky="night"), E("stars"), E("moon", x=1550, y=180), *suburb((11, 12, 13), ("cottage", "siding", "gable"), dark=True), E("ground", color="#1f2128"), pan=[[0, 0], [-60, 0]])),
    B("You think about your wrist. The arm through the broken glass. The *nails* in your skin.",
      S(E("sky", sky=["#141a2c", "#232c44"]), E("arm_closeup", x=960, y=560, wound=True, healed=True), zoom=(1.0, 1.25), focus=[880, 560])),
    B("But you keep seeing it. That small gray body. Standing in the *sunlight*. Not burning.",
      S(E("sky", sky="day"), E("sun", x=1500, y=170, r=70), E("ground", color="#8a857c", ash=True), E("daywalker", x=960, scale=1.9), zoom=(1.0, 1.18), focus=[960, 600])),
    B("Every rule you wrote in your notebook was built on one *truth*.",
      S(E("rect", color="#2b2420"), E("notebook", x=960, y=560, scale=.95, lines=["RULES", "1. They can't see.", "2. They hear everything.", "3. They can smell you.", "4. Always be inside", "   before the sun goes down."]), zoom=(1.0, 1.08))),
    B("When the sun is up, you are *safe*.",
      S(*city_day(14), E("ground", color="#76736d"), E("sun", x=420, y=200), E("hero", x=1100, pose="walk", anim=[mv("x", 900, 1150)], **HERO), overlay="SAFE.")),
    B("That isn't true *anymore*.",
      S(E("sky", sky="red"), E("skyline", seed=4, color="#2a0f12"), E("ground", color="#1d0d0f"), E("daywalker", x=960, color="#7b7f86", scale=1.4), overlay="NOT ANYMORE.", zoom=(1.0, 1.15), shake=2)),
    B("Day seventy-one. You wait until the sun is high, and you drive east, toward the *edge of town*.",
      S(*city_day(22, "#a4acb8"), E("ground", color="#55565e", markings=True), E("car", x=960, y=960, moving=True, anim=[mv("x", 700, 1200)]), label="DAY 71", pan=[[0, 0], [-80, 0]])),
    B("The way it *ran*.",
      S(E("sky", sky="day"), E("skyline", seed=44, color="#aab2bd", maxH=300), E("ground", color="#5a5a60", markings=True), E("footprints", x=560, y=1000, color="#2e2a26", count=12, scale=1.3), zoom=(1.0, 1.12), pan=[[60, 0], [-60, 0]])),
    B("The houses get smaller. The gardens get bigger. Then the streets turn into *fields*.",
      S(E("sky", sky="day"), E("cloud", x=600, y=200), E("tree", x=250, seed=3), E("tree", x=1700, seed=6, size=1.2), E("field"), E("fence", x=960, y=905, w=900),
        E("car", x=960, y=1010, scale=.7, moving=True, anim=[mv("x", 400, 1500)]), label="11:20 AM")),
    B("No cars. No sound. Just tall grass, bending in the *wind*.",
      S(E("sky", sky="day"), E("cloud", x=1300, y=160, w=340), E("field", color="#93925a", seed=7), E("tree", x=1500, y=905, seed=14, size=.8), E("fence", x=600, y=905, w=700), pan=[[0, 0], [-90, 0]])),
    B("At the end of the last road, there's a *river*. Brown and slow.",
      S(E("sky", sky="overcast"), E("tree", x=300, y=930, seed=8, size=1.1), E("tree", x=1650, y=930, seed=9), E("ground", y=930, color="#6a6a4a", sidewalk=False), E("river", y0=990),
        E("hero", x=700, y=985, **HERO))),
    B("And in the mud along the bank, you find them.",
      S(E("sky", sky="overcast"), E("ground", y=700, color="#5a4632", sidewalk=False), E("hero", x=420, y=900, pose="crouch", **HERO), E("footprints", x=760, y=960, color="#3a2a1c"), zoom=(1.0, 1.15), focus=[800, 900])),
    B("*Footprints*. Small. Bare. Barely bigger than a child's.",
      S(E("rect", color="#5a4632"), E("footprints", x=360, y=600, color="#2e2216", count=9, scale=2.2), zoom=(1.05, 1.2))),
    B("They walk straight to the water's edge, and *stop*.",
      S(E("sky", sky="overcast"), E("ground", y=760, color="#5a4632", sidewalk=False), E("river", y0=900), E("footprints", x=500, y=860, color="#2e2216", count=6, scale=1.4), overlay="THEY STOP.", overlayAt=0.5)),
    B("As if it just *walked* into the river. And never came out.",
      S(E("sky", sky="overcast"), E("ground", y=900, color="#5a4632", sidewalk=False), E("river", y0=960), E("tree", x=1650, y=905, seed=21, dead=True), zoom=(1.0, 1.1))),
    B("You crouch down. Next to the last footprint, something is *scratched* into the mud.",
      S(E("sky", sky="overcast"), E("ground", y=760, color="#5a4632", sidewalk=False), E("river", y0=960), E("hero", x=760, y=950, pose="crouch", **HERO), E("footprints", x=900, y=940, color="#2e2216", count=3), zoom=(1.0, 1.2), focus=[900, 860])),
    B("Lines. *Careful* lines.",
      S(E("mud_drawing", x=960, y=544, floors=10), zoom=(1.6, 1.35), focus=[960, 700])),
    B("A tall building. Ten floors. And a small *figure*, standing on the roof.",
      S(E("mud_drawing", x=960, y=544, floors=10), zoom=(1.0, 1.15), focus=[960, 300])),
    B("*Your* building.",
      S(*fortress_ext(sky="day", ladder=True), E("hero", x=820, y=168, scale=.35), overlay="YOUR BUILDING.", zoom=(1.0, 1.12))),
    B("It knows where you *live*.",
      S(E("mud_drawing", x=960, y=544, floors=10), tint=["#000000", .35], zoom=(1.1, 1.3), shake=1.5)),
]

P2 = [
    B("It drew your *home* in the mud. Ten floors. And you, standing on the roof.",
      S(E("mud_drawing", x=960, y=544, floors=10), zoom=(1.25, 1.0), focus=[960, 400], label="DAY 71"), yt=False),
    B("You drive back faster than you have ever *driven*.",
      S(*city_day(27, "#9aa2ae"), E("ground", color="#505159", markings=True), E("car", x=960, y=960, moving=True, loop={"shake": 2}), pan=[[200, 0], [-200, 0]])),
    B("No more silence. No more careful turns. Just the road, and the *sun*, sinking lower.",
      S(E("sky", sky="sunset"), E("sun", x=1500, y=640, r=90, anim=[mv("y", 560, 700)]), E("skyline", seed=8, color="#3b2b4a"), E("ground", color="#2e2a33", markings=True),
        E("car", x=700, y=960, scale=.8, moving=True, anim=[mv("x", 300, 900)]))),
    B("Five fifty-two P M. Your building is still *standing*.",
      S(*fortress_ext(sky="dusk", ladder=True), E("car", x=420, y=965, scale=.6), label="5:52 PM", zoom=(1.15, 1.0))),
    B("The lobby *barricade* hasn't moved. The glass is still broken, but nothing got through.",
      S(E("room", items=["picture"], wall="#6b6e75", floor="#4a4b50", windowSky="#c27a52"), E("barricade", x=960, y=960, w=700, seed=4), E("item", kind="blood_drops", x=1380, y=1000), label="LOBBY")),
    B("You climb. Second floor. The oil *bucket*, untouched.",
      S(*stair(2, dark=False, extra=[E("item", kind="oil_bottle", x=900, y=720, scale=.8), E("hero", x=420, y=900, pose="walk", **HERO)]), zoom=(1.0, 1.08))),
    B("Fourth. Sixth. The work *lamps*, still aimed down the stairs.",
      S(*stair(6, dark=True, extra=[E("item", kind="work_lamp", x=1200, y=500, on=False), E("item", kind="work_lamp", x=1420, y=420, on=False), E("hero", x=600, y=820, pose="walk", **HERO)]))),
    B("Eighth. You squeeze through the *gap* in the furniture wall.",
      S(E("room", items=["shelf"], wall="#3e414a", floor="#3a3530"), E("barricade", x=760, y=980, w=520, seed=8), E("barricade", x=1300, y=980, w=480, seed=9), E("hero", x=1030, y=990, pose="walk", **HERO), label="FLOOR 8")),
    B("Tenth. The steel door is still *locked*. You let out a breath you didn't know you were holding.",
      S(*stair(10, dark=True, extra=[E("rect", x0=1180, y0=420, w=260, h=480, color="#5b6068"), E("rect", x0=1390, y0=640, w=20, h=60, color="#c9ccd2"), E("hero", x=900, y=900, **HERO)]))),
    B("Inside, everything is exactly how you left it.",
      S(*apt(dark=False, wsky="#d0704a"), E("barrel", x=1700, y=960), E("barrel", x=1560, y=960, color="#2f6fd0"), E("item", kind="solar_panel", x=300, y=1040, scale=.6))),
    B("The water. The radio. The *notebook* on the table.",
      S(*apt(dark=False, items=("table", "rug", "picture", "lamp"), wsky="#d0704a"), E("radio_glow", x=1260, y=780, scale=.5), zoom=(1.0, 1.2), focus=[1250, 820])),
    B("*Almost* everything.", S(*apt(dark=True, wsky="#3b2b4a"), zoom=(1.0, 1.1), overlay="ALMOST.")),
    B("By the back window, one of the water barrels is *open*. The lid lies on the floor.",
      S(*apt(dark=False, items=("rug", "shelf"), wsky="#c27a52"), E("barrel", x=1450, y=960, open=True), E("lid", x=1250, y=1020), E("puddle", x=1400, y=1010, w=140, color="#5f8fbf"), zoom=(1.0, 1.25), focus=[1420, 880])),
    B("And on the glass, there's a *handprint*. Small. Gray. Smudged.",
      S(E("window_closeup", x=960, y=544, hand=True, sky="#c27a52"), zoom=(1.0, 1.2), focus=[1180, 480])),
    B("On the *outside* of the glass.", S(E("window_closeup", x=960, y=544, hand=True, sky="#a8603e"), overlay="ON THE OUTSIDE.", zoom=(1.2, 1.3), focus=[1180, 480])),
    B("You're on the *tenth* floor.", S(*fortress_ext(sky="dusk", ladder=True), zoom=(1.0, 1.3), focus=[820, 220])),
    B("You look down. Your rope ladder hangs from the window, all the way to the roof of the *parking garage*.",
      S(*fortress_ext(sky="dusk", ladder=True), pan=[[0, -260], [0, 140]], zoom=(1.4, 1.4), focus=[1050, 500])),
    B("Your escape *route*.", S(*fortress_ext(sky="sunset", ladder=True), zoom=(1.2, 1.25), focus=[1080, 520])),
    B("It didn't need to break in. It used the way out you built for *yourself*.",
      S(*fortress_ext(sky="sunset", ladder=True, extra=[E("daywalker", x=1080, y=560, scale=.5, pose="walk", anim=[mv("y", 820, 520), mv("opacity", 0, 1, 0, .2)])]), zoom=(1.1, 1.25), focus=[1080, 600])),
    B("The sun goes down. You don't turn on the light. You sit in the dark, facing the window, flashlight in your hand.",
      S(*apt(dark=True, items=("rug", "shelf", "lamp"), wsky="#0b1020"), E("hero", x=700, y=990, pose="sit", item="flashlight", **HERO), label="11:58 PM")),
    B("At midnight, it starts. *Tap*.", S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#15171c"), label="12:00 AM", zoom=(1.0, 1.06), shake=3)),
    B("Tap. *Tap*.", S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#15171c"), zoom=(1.06, 1.14), shake=4)),
    B("You point the flashlight at the glass, and switch it *on*.",
      S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#15171c", beam=True, anim=[mv("opacity", 0.4, 1, 0.6, 0.75)]), zoom=(1.14, 1.3))),
]

P3 = [
    B("Tap. Tap. Tap. Something is *knocking* on your window. Ten floors up.",
      S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#15171c"), label="12:00 AM", zoom=(1.0, 1.15), shake=3), yt=False),
    B("The beam hits the glass.", S(E("window_closeup", x=960, y=544, sky="#05070c", wall="#15171c", beam=True), zoom=(1.1, 1.0))),
    B("Nothing there. Just your own *reflection*.",
      S(E("window_closeup", x=960, y=544, sky="#0b0e16", wall="#15171c"), E("hero", x=960, y=780, opacity=.25, scale=1.6), zoom=(1.0, 1.08))),
    B("Then you see it. Not at the window. *Below*. On the roof of the parking garage.",
      S(*fortress_ext(sky="darknight", ladder=True, dark=True, lit=True, extra=[E("daywalker", x=1250, y=630, scale=.55), E("stars")]), zoom=(1.0, 1.35), focus=[1200, 620])),
    B("Standing at the edge. Small. Gray. *Perfectly* still.",
      S(E("sky", sky="darknight"), E("stars"), E("garage", x=960, y=1200, w=1600, h=420), E("daywalker", x=960, y=780, scale=1.6), zoom=(1.0, 1.1), focus=[960, 600])),
    B("Your light is right on it. And it doesn't *flinch*.",
      S(E("sky", sky="darknight"), E("garage", x=960, y=1200, w=1600, h=420), E("item", kind="work_lamp", x=0, y=0, on=False, opacity=0), E("rect", x0=700, y0=200, w=520, h=700, color="#fff6c8", opacity=.18),
        E("daywalker", x=960, y=780, scale=1.6), overlay="IT DOESN'T FLINCH.", zoom=(1.1, 1.2), focus=[960, 600])),
    B("The old ones would *scream*. The new ones would cover their eyes.",
      S(E("sky", sky="night"), E("ground", color="#1f2128"), E("creature", x=600, pose="scream", scale=1.2), E("creature", x=1300, pose="stand", color="#1f2228", scale=1.3), zoom=(1.0, 1.08))),
    B("This one has no eyes to *cover*.",
      S(E("rect", color="#0b0d12"), E("daywalker", x=960, y=1300, scale=4.2), zoom=(1.0, 1.15), focus=[960, 480])),
    B("Down in the street, the *horde* is back.",
      S(E("sky", sky="night"), E("stars"), E("skyline", seed=19, color="#151a26", windows="dark"), E("ground", color="#202228"), E("horde", count=34, seed=8), pan=[[80, 0], [-80, 0]])),
    B("Dozens of them. Shuffling. Sniffing. But they don't come for the *building*.",
      S(E("sky", sky="night"), E("ground", color="#202228"), E("horde", count=22, seed=12, x0=200, x1=1700, y0=880, y1=1040, size=.75), zoom=(1.1, 1.0))),
    B("They stand around the parking garage. Facing it. Like they are *waiting* for an order.",
      S(E("sky", sky="darknight"), E("stars"), E("garage", x=960, y=920, w=900, h=320), E("daywalker", x=960, y=600, scale=.6), E("ground", color="#1b1d22", y=920),
        E("horde", count=26, seed=14, x0=150, x1=1770, y0=940, y1=1060, pose="stand", facing="right", size=.6), zoom=(1.0, 1.1))),
    B("Then it lifts one arm. Slowly. The way you are holding up your *flashlight*.",
      S(E("sky", sky="darknight"), E("garage", x=960, y=1200, w=1600, h=420), E("daywalker", x=960, y=780, scale=1.6, pose="raise"), zoom=(1.0, 1.12), focus=[960, 520])),
    B("You lower your arm. It lowers its *arm*.",
      S(E("rect", color="#0e1018"), E("hero", x=560, y=960, pose="stand", **HERO), E("daywalker", x=1360, y=960, scale=1.3, facing="left"), E("rect", x0=955, y0=0, w=10, h=1088, color="#2a2d36"))),
    B("You take a step back. It takes a step *back*.",
      S(E("rect", color="#0e1018"), E("hero", x=560, y=960, pose="walk", facing="left", anim=[mv("x", 600, 480)], **HERO),
        E("daywalker", x=1360, y=960, scale=1.3, pose="walk", anim=[mv("x", 1320, 1440)]), E("rect", x0=955, y0=0, w=10, h=1088, color="#2a2d36"))),
    B("It's *copying* you.", S(E("rect", color="#0e1018"), E("daywalker", x=960, y=1000, scale=2.2, pose="raise"), overlay="IT'S COPYING YOU.", zoom=(1.0, 1.15), shake=1)),
    B("Your blood is in its body. And now, it's *learning* from you.",
      S(E("sky", sky=["#1c2440", "#2c3a5c"]), E("arm_closeup", x=960, y=560, wound=True, healed=True), zoom=(1.0, 1.2), focus=[900, 560])),
    B("You don't move until the sky turns *gray*.",
      S(*fortress_ext(sky="dawn", ladder=True, extra=[E("daywalker", x=1250, y=630, scale=.55)]), label="6:41 AM", zoom=(1.0, 1.1))),
    B("When the sun comes up, the horde *runs* for the shadows.",
      S(E("sky", sky="dawn"), E("sun", x=300, y=700, r=80, anim=[mv("y", 820, 640)]), E("skyline", seed=19, color="#4a5068"), E("ground", color="#3f4048"),
        E("horde", count=20, seed=5, pose="run", facing="right", x0=100, x1=1500, y0=900, y1=1030, size=.6, anim=[mv("x", 0, 500)]))),
    B("It doesn't. It stands in the first light, turns, and climbs down the side of the garage like a *spider*.",
      S(E("sky", sky="dawn"), E("sun", x=1600, y=520, r=70), E("garage", x=960, y=1150, w=1200, h=500), E("daywalker", x=1585, y=700, scale=1.0, pose="raise", anim=[mv("y", 640, 1000)]), zoom=(1.0, 1.1))),
    B("*Gone*.", S(E("sky", sky="dawn"), E("garage", x=960, y=1150, w=1200, h=500), zoom=(1.0, 1.08), overlay="GONE.")),
    B("You sit down at the table. Your hands are still *shaking*.",
      S(*apt(dark=False, items=("table", "rug", "shelf"), wsky="#e9c9a2"), E("hero", x=1000, y=990, pose="sit", loop={"shake": 1.5}, **HERO), label="DAY 72")),
    B("And then, for the first time in four days, your radio *crackles*.", S(*radio_scene(), zoom=(1.0, 1.15), shake=1.5)),
    B("Static. Breathing. And then that calm, slow *voice*.", S(*radio_scene(), zoom=(1.15, 1.3))),
    B("\"You burned one *nest*.\"", S(*radio_scene(), overlay="\"YOU BURNED ONE NEST.\"", zoom=(1.3, 1.36))),
    B("A pause. \"There are *others*.\"", S(E("sky", sky="red"), E("skyline", seed=33, color="#2a0f12"), E("beacon", x=600, y=380), E("beacon", x=1300, y=420, phase=2), E("ground", color="#1d0d0f"), overlay="\"THERE ARE OTHERS.\"", overlayAt=0.3, zoom=(1.0, 1.12))),
]

P4 = [
    B("\"You burned one nest. There are *others*.\" Then the radio goes *dead*.", S(*radio_scene(), label="DAY 72", zoom=(1.2, 1.0)), yt=False),
    B("You grab the notebook. Under rule number four, you write a *new* one.",
      S(E("rect", color="#2b2420"), E("notebook", x=960, y=560, lines=["RULES", "1. They can't see.", "2. They hear everything.", "3. They can smell you.", "4. Always be inside", "   before the sun goes down."]), zoom=(1.0, 1.1), focus=[960, 700])),
    B("Rule number five. The sun doesn't *protect* you anymore.",
      S(E("rect", color="#2b2420"), E("notebook", x=960, y=560, lines=["RULES", "1. They can't see.", "2. They hear everything.", "3. They can smell you.", "4. Always be inside", "   before the sun goes down.", {"t": "5. The sun doesn't", "red": True}, {"t": "   protect you anymore.", "red": True}]),
        zoom=(1.0, 1.35), focus=[1220, 330], overlay="RULE NUMBER FIVE.")),
    B("Then you start *thinking*.", S(*apt(dark=False, items=("table", "lamp", "shelf"), wsky="#a9c6d8"), E("hero", x=1000, y=990, pose="sit", **HERO))),
    B("The voice waited until you were home. Until you were sitting right at that *table*.",
      S(*apt(dark=False, items=("table", "rug", "picture"), wsky="#a9c6d8"), E("radio_glow", x=1260, y=780, scale=.5), zoom=(1.0, 1.3), focus=[1250, 820])),
    B("That voice has to come from a *radio*. And a radio has to be somewhere.", S(*radio_scene(), zoom=(1.0, 1.1))),
    B("You take the small hand radio up to the *roof*.", S(*roof("day", [E("hero", x=900, y=860, pose="hold", item="radio", **HERO)]), label="DAY 72")),
    B("You turn it slowly. North. *Nothing*. West. Nothing.",
      S(*roof("day", [E("hero", x=900, y=860, pose="hold", item="radio", **HERO, anim=[mv("rot", -6, 6)])]), zoom=(1.0, 1.08))),
    B("East. The static gets *louder*.",
      S(*roof("overcast", [E("hero", x=900, y=860, pose="point", **HERO), E("radio_glow", x=1300, y=760, scale=.6)]), zoom=(1.0, 1.15), focus=[1100, 700], overlay="EAST.")),
    B("You turn back. *Quieter*. East again. Louder. There is no doubt.",
      S(*roof("overcast", [E("hero", x=900, y=860, pose="hold", item="radio", **HERO, anim=[mv("rot", 6, -6)])]), zoom=(1.15, 1.2), focus=[900, 700])),
    B("East. Where the daywalker ran. Where the city ends, and the *fields* begin.",
      S(E("sky", sky="day"), E("cloud", x=500, y=210), E("tree", x=1500, seed=12, size=1.1), E("field", color="#8f8f58"), E("river", y0=1000), E("footprints", x=500, y=960, color="#3a2a1c"), pan=[[0, 0], [-120, 0]])),
    B("That evening, you stay on the roof longer than you *should*.", S(*roof("sunset", [E("hero", x=900, y=860, **HERO)]), label="6:30 PM")),
    B("You count the minutes. You know exactly how long the light will *last*.",
      S(E("rect", color="#1a1416"), E("clockface", x=960, y=544, hour=6, minute=40, scale=1.6), zoom=(1.0, 1.1))),
    B("Six forty-seven. The sun touches the *rooftops*.",
      S(E("sky", sky="sunset"), E("sun", x=960, y=640, r=100, anim=[mv("y", 560, 690)]), E("skyline", seed=12, color="#2b2038"), label="6:47 PM", zoom=(1.0, 1.1))),
    B("And across the city, a light starts to *blink*.",
      S(E("sky", sky="night"), E("stars"), E("skyline", seed=40, color="#141a28", windows="dark", base=1000), E("beacon", x=520, y=520), zoom=(1.0, 1.15), focus=[520, 520])),
    B("Just like on day *sixty*.", S(E("sky", sky="night"), E("stars"), E("skyline", seed=40, color="#141a28", windows="dark", base=1000), E("beacon", x=520, y=520))),
    B("Then a second one. Further *south*.",
      S(E("sky", sky="night"), E("stars"), E("skyline", seed=40, color="#141a28", windows="dark", base=1000), E("beacon", x=520, y=520), E("beacon", x=1180, y=640, phase=1.5), zoom=(1.0, 1.06))),
    B("Then a third. Far beyond the river, out in the *fields*.",
      S(E("sky", sky="night"), E("stars"), E("skyline", seed=40, color="#141a28", windows="dark", base=1000), E("beacon", x=520, y=520), E("beacon", x=1180, y=640, phase=1.5), E("beacon", x=1760, y=880, phase=3, color="#ff9a7a"),
        pan=[[0, 0], [-160, -40]], zoom=(1.0, 1.15))),
    B("Three lights. Three *nests*.",
      S(E("sky", sky="red"), E("skyline", seed=40, color="#2a0f12", base=1000), E("beacon", x=520, y=520), E("beacon", x=1180, y=640, phase=1.5), E("beacon", x=1760, y=880, phase=3, color="#ff9a7a"), overlay="THREE NESTS.", shake=1)),
    B("Three places where something is growing in the dark. Waiting for blood. Waiting for *yours*.",
      S(E("sky", sky="interior"), E("nest", x=960, y=900, count=9, seed=44), tint=["#3a0000", .25], zoom=(1.0, 1.12))),
    B("And suddenly, you understand what that little gray thing was doing out there.",
      S(E("sky", sky="dusk"), E("field", color="#6f6a48"), E("daywalker", x=960, y=980, scale=.7, pose="walk", facing="right", anim=[mv("x", 700, 1300)]), zoom=(1.0, 1.1))),
    B("It wasn't running *away*.", S(E("sky", sky="sunset"), E("field", color="#5f5a40"), E("daywalker", x=1300, y=960, scale=.5, pose="run"), zoom=(1.0, 1.05))),
    B("It was going *home*.",
      S(E("sky", sky="night"), E("stars"), E("field", color="#2a2a22"), E("beacon", x=1500, y=760, color="#ff9a7a"), E("daywalker", x=1300, y=930, scale=.4, pose="walk"), overlay="IT WAS GOING HOME.", zoom=(1.0, 1.2), focus=[1450, 800])),
    B("And it knows the way to *yours*.",
      S(*fortress_ext(sky="darknight", ladder=True, dark=True, lit=True, extra=[E("stars")]), zoom=(1.0, 1.25), focus=[820, 300], shake=1)),
    B("Tonight, you don't sleep by the door. You sit by the *window*, and you watch the ladder.",
      S(*apt(dark=True, items=("rug", "shelf"), wsky="#0b1020", ), E("hero", x=1250, y=990, pose="sit", item="flashlight", **HERO), label="DAY 72")),
    B("Episode seven is coming. Follow so you don't miss it.",
      S(E("sky", sky="night"), E("stars"), E("moon", x=1500, y=200), *suburb((21, 22, 23), ("siding", "cottage", "brick"), dark=True), E("ground", color="#1b1d22"), zoom=(1.0, 1.06)), pause=0.3),
]

TAGS_IG = "#zombie #survival #animation #storytime #thesilentcity"
TAGS_TT = "#zombie #survival #apocalypse #animation #storytime #fyp #thesilentcity"
posts = {
    "instagram": [
        f"It walks in the sun now ☀️\n\nThe nest is gone. But the small gray thing that walked out of it doesn't burn. You follow its footprints to the river… and find something scratched into the mud. 🏚️\n\nWould you have followed it? 👇\n\nPart 2 is on my page. Follow so you don't miss it.\n\n🎬 The Silent City – Ep 6 · Part 1\n\n{TAGS_IG}",
        f"A handprint. On the outside of the glass 😨\n\nTen floors up. Your escape route is now its way in. You sit in the dark, flashlight in your hand… and at midnight, something starts tapping. 🔦\n\nWould you open the curtain? 👇\n\nPart 3 is on my page. Follow so you don't miss it.\n\n🎬 The Silent City – Ep 6 · Part 2\n\n{TAGS_IG}",
        f"It's copying you 🩸\n\nIt stands in your light and doesn't flinch. You lift your arm, it lifts its arm. Then the radio wakes up… and that calm voice is back. 📻\n\nWhat would you do now? 👇\n\nPart 4 is on my page. Follow so you don't miss it.\n\n🎬 The Silent City – Ep 6 · Part 3\n\n{TAGS_IG}",
        f"Three lights. Three nests 🔴\n\nRule number five: the sun doesn't protect you anymore. You follow the signal east… and when the sun goes down, the city starts to blink. 🌃\n\nWhere would you go first? 👇\n\nEpisode 7 is coming. Follow so you don't miss it.\n\n🎬 The Silent City – Ep 6 · Part 4\n\n{TAGS_IG}",
    ],
    "tiktok": [
        {"text": f"It walks in the sun now ☀️ Ep 6 · Part 1 👇 {TAGS_TT}", "title": "The Silent City – Ep 6 · Part 1"},
        {"text": f"A handprint on the outside of the glass 😨 Ep 6 · Part 2 👇 {TAGS_TT}", "title": "The Silent City – Ep 6 · Part 2"},
        {"text": f"It's copying you 🩸 Ep 6 · Part 3 👇 {TAGS_TT}", "title": "The Silent City – Ep 6 · Part 3"},
        {"text": f"Three lights. Three nests 🔴 Ep 6 · Part 4 👇 {TAGS_TT}", "title": "The Silent City – Ep 6 · Part 4"},
    ],
}

youtube = {
    "title": "The Silent City – Episode 6: Day Walker | Zombie Survival Animated Story",
    "description": "The nest is burned. But the small gray thing that crawled out of it walks in the sunlight… and it doesn't burn.\n\nYou follow its footprints to the edge of town, and find something scratched into the mud: your own building. That night, something taps on your window. Ten floors up.\n\nWhat would you do now? Tell me in the comments 👇\n\nThe Silent City is an animated survival story told in the second person: one morning everyone on Earth is gone, and something comes out at night. New episodes every few days. Subscribe so you don't miss Episode 7.\n\n#zombie #survival #animation",
    "tags": ["the silent city", "zombie survival", "animated story", "zombie apocalypse", "survival story", "what would you do", "animation", "horror story", "last man on earth", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 7, "t": 0.7, "text": "IT DOESN'T BURN"},
}

ep = {"episode": 6, "title": "Day Walker", "days": "70-72", "youtube": youtube,
      "summary": "The newborn walks in the sun; its footprints lead east to the river where it scratched a drawing of your building into the mud. It used your rope ladder: open water barrel, handprint outside the 10th-floor window. At midnight it stands on the garage roof in your light, the horde gathers around it, it copies your movements. At dawn it climbs away. The radio voice: 'You burned one nest. There are others.' Rule 5: the sun doesn't protect you anymore. Direction-finding points east; at sunset three blinking lights: three nests, one beyond the river. It was going home.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}], "posts": posts}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
for i, p in enumerate(ep["parts"]):
    words = sum(len(b["text"].split()) for b in p["beats"])
    print(f"part {i + 1}: {len(p['beats'])} beats, {words} words")
