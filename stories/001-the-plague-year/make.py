"""Story 001 — Reborn as Nobody: "The Plague Year" (England, 1347–1348). Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as episodes/ep08/make.py) ----------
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

# ---------- cast ----------
YOU = dict(tunic="#5f7a4a", hair="#6b4226", legs="#4a3a2a")
LORD = dict(tunic="#2f4f8a", cape="#8a2f2f", beard=True, hair="#3a2a20", hat="cap", capColor="#8a2f2f", legs="#2a2a3a")
EDMUND = dict(tunic="#3f5f9a", hair="#b9a37a", legs="#2a2a3a")
PRIEST = dict(hat="monk", tunic="#3a3030", hair="#8a8a8a")
GUARD = dict(hat="helmet", tunic="#7a7f88", legs="#3a3a42")
MERCHANT = dict(hat="hood", tunic="#6a4a5a", hoodColor="#a52a2a", cape="#a52a2a", beard=True, hair="#2a1d14")
MAUD = dict(dress=True, hat="none", longHair=True, tunic="#a0793f", hair="#8a5a2a")
COOK = dict(dress=True, hat="coif", tunic="#6b7a4a")
MONK = dict(hat="monk", tunic="#5a5048", hair="#cfcac0", beard=True, beardColor="#d8d4cc")
def P(x, y=900, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def you(x, y=900, sc=1.15, **kw): d = dict(YOU); d.update(kw); return P(x, y, sc, **d)
def lord(x, y=900, sc=1.2, **kw): d = dict(LORD); d.update(kw); return P(x, y, sc, **d)
def edmund(x, y=900, sc=.9, **kw): d = dict(EDMUND); d.update(kw); return P(x, y, sc, **d)
def priest(x, y=900, sc=1.15, **kw): d = dict(PRIEST); d.update(kw); return P(x, y, sc, **d)
def guard(x, y=900, sc=1.15, **kw): d = dict(GUARD); d.update(kw); return P(x, y, sc, **d)
def merchant(x, y=900, sc=1.15, **kw): d = dict(MERCHANT); d.update(kw); return P(x, y, sc, **d)
def maud(x, y=900, sc=.8, **kw): d = dict(MAUD); d.update(kw); return P(x, y, sc, **d)

# ---------- backgrounds ----------
def village(sky="day", seeds=(1, 4, 7), church=True, extra=(), smoke=True, ground="#7a6a48"):
    els = [E("sky", sky=sky)]
    if sky in ("day", "overcast", "dawn"): els += [E("cloud", x=380, y=170, w=300, opacity=.7), E("cloud", x=1480, y=230, w=220, opacity=.5)]
    els += [E("hills", top=720, color="#8aa35a" if sky in ("day", "dawn") else "#5d6e44"), E("field", color=ground, seed=seeds[0])]
    if church: els.append(E("church", x=1620, y=905, scale=.72))
    els += [E("cottage", x=260, y=905, seed=seeds[0], smoke=smoke, scale=.95), E("cottage", x=860, y=905, seed=seeds[1], scale=.85)]
    if not church: els.append(E("cottage", x=1500, y=905, seed=seeds[2], scale=.95))
    return els + list(extra)
def square(sky="day", extra=()):
    return [E("sky", sky=sky), E("cloud", x=1500, y=200, w=260, opacity=.6), E("hills", top=700, color="#7f9a52"),
            E("cottage", x=200, y=860, seed=12, scale=.75), E("cottage", x=1720, y=860, seed=15, scale=.75, smoke=True),
            E("field", color="#8a7a52", seed=3), E("well", x=960, y=900, scale=.8)] + list(extra)
def stable(dark=False, extra=()):
    els = [E("hut_in", seed=8, wall="#7a6448", hearth=False, windowX=1500, windowSky="#2a3048" if dark else "#cfe2ea", dark=dark)]
    els += [E("rect", x0=60, y0=760, w=300, h=130, rx=18, color="#c2a35e"), E("rect", x0=120, y0=680, w=220, h=90, rx=18, color="#cdb06a"),
            E("rect", x0=1640, y0=780, w=260, h=110, rx=18, color="#b99a52")]
    return els + list(extra)
def manor_ext(sky="day", lit=False, extra=()):
    els = [E("sky", sky=sky)]
    if sky in ("night", "darknight"): els.append(E("stars"))
    if sky in ("night", "darknight"): els.append(E("moon", x=1600, y=170))
    els += [E("hills", top=760, color="#7f9a52" if sky == "day" else "#3a4430"), E("field", color="#6f6a4a" if sky == "day" else "#2f2c24"),
            E("manor", x=820, y=925, scale=.9, lit=lit), E("tree", x=180, y=925, seed=3, size=1.3)]
    return els + list(extra)
def hall(extra=(), throne=True, table=False):
    return [E("hall_in", throne=throne, table=table)] + list(extra)
def chamber(dark=True, extra=(), sick=True, boy_pose="lie"):
    els = [E("hall_in", color="#9a9284", banners=[1640], throne=False),
           E("rect", x0=760, y0=760, w=620, h=110, rx=18, color="#6b4f39"), E("rect", x0=780, y0=730, w=580, h=50, rx=18, color="#efe9dc"),
           E("rect", x0=780, y0=700, w=140, h=50, rx=20, color="#f7f4ea")]
    if boy_pose == "lie": els.append(edmund(1150, 725, sc=.8, pose="lie", sick=sick, eyesClosed=True))
    if dark: els.append(E("rect", color="#05060c", opacity=.38))
    return els + list(extra)
def kitchen(extra=()):
    return [E("hut_in", seed=21, wall="#8a7458", hearthX=960, fire=False, windowX=1560, items=["herbs"]), E("cauldron", x=960, y=930, scale=.95)] + list(extra)
def coast(sky="overcast", extra=(), ship=True):
    els = [E("sky", sky=sky), E("cloud", x=500, y=200, w=380, color="#d8dde0", opacity=.6), E("sea", top=760)]
    if ship: els.append(E("ship", x=1180, y=800, scale=.75))
    return els + list(extra)
def hill(sky="day", burning=False, extra=()):
    return [E("sky", sky=sky), E("cloud", x=1500, y=180, w=280, opacity=.5), E("hills", top=800, color="#8aa35a" if sky == "day" else "#4f5c38"),
            E("hill_barn", x=960, y=860, burning=burning)] + list(extra)
def church_in(extra=()):
    return [E("hall_in", color="#a39c8e", banners=[], throne=False), E("rect", x0=930, y0=180, w=60, h=320, color="#5b4433"), E("rect", x0=850, y0=260, w=220, h=56, color="#5b4433"),
            E("rect", x0=780, y0=700, w=360, h=200, color="#6b4f39")] + list(extra)
def night_village(extra=()):
    return [E("sky", sky="darknight"), E("stars", seed=4), E("moon", x=1650, y=160, r=48), E("hills", top=760, color="#1f2a22"), E("field", color="#2a2620"),
            E("cottage", x=300, y=905, seed=4, scale=.9, lit=True), E("tree", x=1450, y=905, seed=9, size=1.6)] + list(extra)
def crowd_day(n=10, **kw): return E("crowd", count=n, y0=930, y1=1040, size=.85, **kw)
def parchment(lines, size=110, lh=150, bg="#2a2018", **kw): return [E("rect", color=bg), E("parchment", x=960, y=544, lines=lines, size=size, lh=lh, **kw)]

L1, L2 = "YEAR 1347", "SUMMER 1348"

# ===================== CHAPTER 1 =====================
P1 = [
    B("You just woke up in the year thirteen forty-seven. And you know the *plague* is coming.",
      S(*coast("storm", extra=[E("rect", color="#05060c", opacity=.45)]), zoom=(1.0, 1.14), focus=[1180, 640], shake=1)),
    B("One second ago, you were crossing a street, staring at your *phone*.",
      S(E("sky", sky="night"), E("skyline", seed=5, color="#2a3040", windows="lit"), E("ground", color="#3a3b45", markings=True),
        E("hero", x=900, pose="walk", scale=1.15, facing="right", anim=[mv("x", 760, 960)]), E("car", x=1700, y=960, headlights=True, facing="left", moving=True, anim=[mv("x", 1900, 1350)]), zoom=(1.0, 1.08))),
    B("A horn. Two headlights. And then… *nothing*.",
      S(E("rect", color="#fffbe8", anim=[mv("opacity", 1, 0, .25, .9)]), E("rect", color="#000000", opacity=0), overlay="NOTHING.", overlayAt=.55, zoom=(1.0, 1.0), shake=6)),
    B("Now you're lying in wet *straw*. It smells like horses.",
      S(*stable(extra=[you(1100, 905, sc=1.1, pose="lie", eyesClosed=True)]), label=L1, zoom=(1.0, 1.12), focus=[1000, 800])),
    B("Your hands are smaller. Rougher. Covered in *dirt*.",
      S(*stable(extra=[you(960, 1420, sc=2.7, pose="hold", shock=True)]), zoom=(1.0, 1.06), focus=[960, 600])),
    B("A woman in a gray headscarf kicks your foot. Get up, Will. The horses won't feed *themselves*.",
      S(*stable(extra=[you(700, 905, pose="sit"), P(1150, 905, sc=1.2, dress=True, hat="coif", tunic="#6f6a60", facing="left", pose="point", angry=True)]), zoom=(1.0, 1.08))),
    B("Will. That's you now. A stable boy. No family. No money. *Nobody*.",
      S(*square(extra=[you(1250, 960, sc=1.3, pose="stand", facing="left")]), overlay="NOBODY.", overlayAt=.7, zoom=(1.0, 1.14), focus=[960, 700])),
    B("You walk outside, and the whole world is *wrong*.",
      S(*village(extra=[you(560, 960, pose="walk", anim=[mv("x", 480, 640)])]), zoom=(1.12, 1.0))),
    B("Mud roads. Straw roofs. A stone church. No wires. No engines. No *sound*, except chickens.",
      S(*village("dawn", seeds=(3, 9, 2), church=False, extra=[crowd_day(5, x0=300, x1=1700, seed=3)]), pan=[[120, 0], [-120, 0]], zoom=(1.12, 1.12))),
    B("Outside the church, the priest reads the date out loud. The year of our Lord, thirteen forty-*seven*.",
      S(E("sky", sky="day"), E("hills", top=760), E("field", color="#7a6a48"), E("church", x=1150, y=925, scale=1.05), priest(620, 940, item="scroll", pose="hold"), crowd_day(6, x0=150, x1=500, seed=8, facing="right"), zoom=(1.0, 1.08), focus=[700, 700])),
    B("Your stomach drops. Because you *know* this year.",
      S(*village("overcast", seeds=(5, 2, 8), church=False, extra=[you(960, 1500, sc=3.0, shock=True)]), zoom=(1.0, 1.12), focus=[960, 520], tint=["#1a1a2a", .2])),
    B("You remember a history class. A map of Europe, slowly turning *black*.",
      S(*parchment(["THE BLACK DEATH", {"t": "1347 – 1351", "red": True}], size=110, lh=170, bg="#14100c"), zoom=(1.0, 1.12), tint=["#000", .15])),
    B("Next summer, a ship will bring the Black Death to the south coast of *England*.",
      S(*coast("storm"), zoom=(1.0, 1.1), focus=[1180, 600])),
    B("And this little village is a day's walk from the *sea*.",
      S(E("sky", sky="day"), E("sea", top=640, color="#4f7a96"), E("hills", top=800, color="#8aa35a"), E("cottage", x=500, y=980, seed=2, scale=.6), E("cottage", x=760, y=990, seed=6, scale=.55),
        E("church", x=1250, y=985, scale=.5), E("ship", x=1500, y=650, scale=.25), zoom=(1.0, 1.1), focus=[960, 800])),
    B("It will kill about one in three people in Europe. Maybe *more*.",
      S(E("sky", sky="dusk"), E("hills", top=800, color="#4f5c38"), E("crosses", x=960, y=960, count=14, dx=110, seed=4), E("crosses", x=900, y=1040, count=12, dx=140, seed=9, scale=1.3), zoom=(1.0, 1.08), tint=["#2a0a0a", .2])),
    B("But you know something nobody here knows. The sickness rides on *fleas*. And the fleas ride on *rats*.",
      S(E("rect", color="#3a2c20"), E("rect", y0=820, h=300, color="#2a2018"), E("rats", x=960, y=930, count=7, x0=-700, x1=700, size=.9, seed=3), E("fleas", x=960, y=520, w=700, h=240, count=40), zoom=(1.0, 1.15), focus=[960, 800])),
    B("So you try to warn them.",
      S(*square(extra=[crowd_day(8, x0=250, x1=750, seed=21, facing="right"), crowd_day(4, x0=1450, x1=1750, seed=22, facing="left"), you(1200, 930, pose="raise", shout=True, facing="left")]), zoom=(1.0, 1.08))),
    B("Kill the rats. Cover the grain. Wash your hands. Boil your *water*.",
      S(*square(extra=[crowd_day(8, x0=250, x1=750, seed=21, facing="right"), crowd_day(4, x0=1450, x1=1750, seed=22, facing="left"), you(1200, 930, sc=1.3, pose="point", shout=True, facing="left")]), zoom=(1.1, 1.25), focus=[1000, 700])),
    B("They *laugh*. The reeve, the man who runs the village for the lord, slaps you across the face.",
      S(*village("day", seeds=(8, 3, 5), extra=[crowd_day(6, x0=1100, x1=1750, seed=5, smile=True), you(620, 930, pose="scared"), P(820, 930, sc=1.25, tunic="#7a4a3a", beard=True, hair="#2a1d14", angry=True, pose="point", facing="left")]), zoom=(1.0, 1.1), shake=3)),
    B("Fleas don't kill men, boy. God *does*.",
      S(E("sky", sky="overcast"), E("church", x=1300, y=1100, scale=1.4), priest(860, 1500, sc=2.8, angry=True), zoom=(1.0, 1.06), focus=[860, 520])),
    B("Days pass. And nobody listens to a stable *boy*.",
      S(*stable(extra=[you(960, 905, pose="sit"), E("rect", color="#3a1a0a", opacity=.15)]), label=L1, zoom=(1.08, 1.0), tint=["#2a1a0a", .18])),
    B("You scratch the months into the stable wall. Nine left. Eight. *Seven*.",
      S(E("rect", color="#7a6448"), E("rect", x0=300, y0=0, w=40, h=1088, color="#4a3826"), *[E("rect", x0=700 + i * 70, y0=380, w=14, h=240, rx=6, color="#3a2a1c") for i in range(5)], E("rect", x0=660, y0=480, w=380, h=14, color="#3a2a1c"), *[E("rect", x0=1100 + i * 70, y0=380, w=14, h=240, rx=6, color="#3a2a1c") for i in range(3)], zoom=(1.0, 1.12), focus=[1000, 500])),
    B("Then, one night, someone pounds on the stable *door*.",
      S(*stable(dark=True, extra=[you(700, 905, pose="crouch", shock=True)]), overlay="BANG. BANG.", overlayAt=.3, zoom=(1.0, 1.12), shake=4)),
    B("It's one of the lord's guards. You. The boy who talks about sickness. *Come*.",
      S(*night_village([guard(900, 930, sc=1.3, item="torch", pose="hold", angry=True)]), zoom=(1.0, 1.14), focus=[900, 640])),
    B("The lord's only son, Edmund, is burning with *fever*.",
      S(*chamber(extra=[P(560, 880, sc=1.1, **COOK, pose="stand", facing="right"), E("rect", x0=1500, y0=760, w=40, h=100, color="#5b4433")]), zoom=(1.0, 1.12), focus=[1100, 720])),
    B("Three days ago, he cut his leg on a rusty *nail*. Now the cut is red, hot, and full of pus.",
      S(E("rect", color="#efe9dc"), E("wound_closeup", x=960, y=544, infected=True), zoom=(1.0, 1.12))),
    B("The priest has given up. He's already praying for the boy's *soul*.",
      S(*chamber(extra=[priest(620, 880, pose="kneel", item="candle")]), zoom=(1.05, 1.15), focus=[800, 700])),
    B("And then you hear yourself say it. I can *save* him.",
      S(E("hall_in", color="#8f897d", banners=[300], throne=False), you(960, 1480, sc=2.8), E("rect", color="#05060c", opacity=.3), zoom=(1.0, 1.1), focus=[960, 520])),
    B("The lord turns around. He looks at you for a very long *time*.",
      S(E("hall_in", banners=[1600], throne=False), lord(900, 1520, sc=2.8, facing="right"), E("rect", color="#05060c", opacity=.3), zoom=(1.0, 1.15), focus=[900, 500])),
    B("Then save him. And if my son dies… you *hang* beside him.",
      S(*hall(extra=[lord(1300, 920, pose="point", facing="left", angry=True), you(600, 920, pose="scared"), guard(260, 920, item="sword", pose="hold")]), overlay="SAVE HIM… OR HANG.", overlayAt=.45, zoom=(1.0, 1.12), shake=2)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("You have three days to save a boy, with no medicine, in thirteen forty-*seven*.",
      S(*manor_ext("night", lit=True), label="NIGHT ONE", zoom=(1.0, 1.12), focus=[820, 600])),
    B("No antibiotics. No hospital. Just what you *remember*.",
      S(*chamber(extra=[you(600, 880, pose="stand", facing="right")]), zoom=(1.0, 1.1))),
    B("First, you ask for the biggest pot in the kitchen. You fill it with water, and you *boil* it.",
      S(*kitchen([you(1350, 900, pose="hold", item="bucket", facing="left")]), zoom=(1.0, 1.1), focus=[1100, 700])),
    B("The cook stares at you. Why boil clean water? Because it isn't *clean*.",
      S(E("rect", color="#6b5a44"), E("cauldron", x=1500, y=1150, scale=1.4), P(800, 1500, sc=2.8, **COOK, facing="right", shock=True), zoom=(1.0, 1.1), focus=[900, 540])),
    B("You boil strips of linen. You scrub your hands until they turn *red*.",
      S(E("rect", color="#5a4434"), E("hands_wash", x=960, y=640, soap=True), zoom=(1.0, 1.1))),
    B("The priest watches from the doorway. Witchcraft, he *whispers*.",
      S(E("hall_in", color="#6a655c", banners=[], throne=False), E("rect", x0=760, y0=300, w=400, h=600, color="#14100c"), priest(960, 900, sc=1.2, angry=True, facing="left"), E("rect", color="#05060c", opacity=.3), zoom=(1.0, 1.12), focus=[960, 600])),
    B("You clean the wound with boiled water and salt. Edmund screams. The guards reach for their *swords*.",
      S(*chamber(dark=False, extra=[you(700, 880, pose="kneel", item="cloth"), guard(1550, 880, item="sword", pose="hold", facing="left", angry=True)]), zoom=(1.0, 1.08), shake=2)),
    B("You keep going. You wash it, again and again, until the yellow is *gone*.",
      S(E("rect", color="#efe9dc"), E("wound_closeup", x=960, y=544, infected=False), zoom=(1.08, 1.0))),
    B("Then honey. Healers here already use it on wounds. One of the few things they get *right*.",
      S(E("rect", color="#6b4f39"), E("cauldron", x=960, y=900, fire=False, steam=False, liquid="#e3a83a", scale=1.4), zoom=(1.0, 1.1))),
    B("Clean linen. Every few hours, you boil new strips and *change* them.",
      S(E("rect", color="#efe9dc"), E("wound_closeup", x=960, y=544, bandage=True), zoom=(1.0, 1.1))),
    B("You don't sleep. You sit by the bed, and you *wait*.",
      S(*chamber(extra=[you(580, 880, pose="sit", item="candle")]), zoom=(1.0, 1.08))),
    B("Night two. The fever gets *worse*.",
      S(E("rect", color="#efe9dc"), edmund(1400, 600, sc=3.2, pose="lie", sick=True, eyesClosed=True), E("rect", color="#300000", opacity=.25), label="NIGHT TWO", zoom=(1.0, 1.1), shake=1)),
    B("Edmund stops talking. The lord stands in the doorway, holding his *sword*.",
      S(E("hall_in", color="#7a7468", banners=[300], throne=False), E("rect", x0=700, y0=300, w=520, h=600, color="#14100c"), lord(960, 900, item="sword", pose="hold", angry=True), E("rect", color="#05060c", opacity=.3), zoom=(1.0, 1.14), focus=[960, 600])),
    B("Night three. You fall asleep against the *wall*.",
      S(*chamber(extra=[you(560, 880, pose="sit", eyesClosed=True)]), label="NIGHT THREE", zoom=(1.0, 1.08), tint=["#05060c", .2])),
    B("And you wake up to a hand on your *shoulder*.",
      S(E("rect", color="#4a453e"), you(860, 1480, sc=2.7, shock=True), E("rect", color="#fff3c4", opacity=.1), zoom=(1.0, 1.1), focus=[900, 540])),
    B("It's Edmund. He's standing. His forehead is *cool*.",
      S(*chamber(dark=False, sick=False, boy_pose="none", extra=[edmund(960, 1450, sc=2.6, smile=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("I'm hungry, he says. The whole room *breathes* again.",
      S(*hall(table=True, extra=[edmund(700, 900, smile=True), lord(1150, 900, facing="left", smile=True), P(1500, 900, sc=1.2, **COOK, facing="left", smile=True)]), label="MORNING", zoom=(1.0, 1.06))),
    B("The lord doesn't say thank you. Lords don't. But that night, you sleep in the manor, not the *stable*.",
      S(*manor_ext("sunset", lit=True, extra=[E("sun", x=1560, y=620, r=70)]), zoom=(1.0, 1.08))),
    B("And the next morning, he finally *listens*.",
      S(*hall(extra=[lord(960, 900, pose="sit"), you(1450, 900, facing="left", pose="point")]), zoom=(1.0, 1.1))),
    B("You tell him what is coming. Not how you know. Just *what*.",
      S(E("hall_in", banners=[300], throne=False), lord(1000, 1520, sc=2.8, facing="right"), zoom=(1.0, 1.1), focus=[1000, 520])),
    B("A sickness from the sea. Next summer. Black swellings. Fever. Death in a few *days*.",
      S(*coast("storm", extra=[E("rect", color="#200000", opacity=.25)]), overlay="NEXT SUMMER.", overlayAt=.2, zoom=(1.0, 1.12), focus=[1180, 600])),
    B("The lord gives you men. And you get to *work*.",
      S(*village("day", seeds=(6, 11, 2), extra=[you(500, 940, pose="point"), guard(780, 940, facing="left"), P(1100, 940, tunic="#7a4a3a", beard=True, pose="walk", item="bucket", facing="left"), P(1300, 950, tunic="#5a6a7a", pose="walk", facing="left")]), zoom=(1.0, 1.06))),
    B("Traps in every barn. Grain in sealed barrels. Rat holes filled with *stone*.",
      S(E("rect", color="#4a3a2a"), E("rect", y0=860, h=300, color="#3a2c20"), *[E("barrel", x=x, y=880, scale=1.3, color="#7a5a3a") for x in (360, 760, 1160, 1560)], E("rats", x=960, y=960, count=3, x0=-800, x1=800, size=.6, seed=7), zoom=(1.0, 1.08))),
    B("For months, the whole village thinks you have lost your *mind*.",
      S(*square(extra=[crowd_day(8, x0=1150, x1=1780, seed=33, smile=True, facing="left"), you(500, 930, pose="hold", item="rat")]), zoom=(1.0, 1.08))),
    B("Old straw floors are swept out and *burned*.",
      S(*village("overcast", seeds=(10, 13, 4), church=False, extra=[E("fire", x=960, y=960, size=1.3), P(640, 950, tunic="#7a4a3a", pose="hold", item="staff"), P(1300, 960, tunic="#6b7a4a", dress=True, hat="coif", facing="left")]), zoom=(1.0, 1.08))),
    B("And one new rule. Anyone coming from the coast waits forty days in the old barn on the hill, before entering the *village*.",
      S(*hill("day", extra=[you(400, 980, pose="point", facing="right")]), overlay="FORTY DAYS.", overlayAt=.55, zoom=(1.0, 1.1), focus=[900, 700])),
    B("Forty days. One day, the whole world will call it *quarantine*.",
      S(*parchment(["FORTY DAYS", {"t": "QUARANTINE", "red": True}], size=120, lh=170, bg="#3a2c20"), zoom=(1.0, 1.1))),
    B("The priest calls it the devil's rule. Villagers start making the sign of the cross when you walk *past*.",
      S(*square(extra=[crowd_day(7, x0=1000, x1=1750, seed=31, facing="left", pose="scared"), you(500, 930, pose="walk")]), zoom=(1.0, 1.08))),
    B("Then, in the summer of thirteen forty-eight, a cart comes up the road from the *sea*.",
      S(E("sky", sky="day"), E("sun", x=1600, y=180, r=60), E("hills", top=780, color="#9ab35a"), E("field", color="#9a8a5a"),
        E("cart", x=900, y=990, cloak=True, moving=True, anim=[mv("x", 1500, 900)]), merchant(1220, 990, pose="walk", facing="left", anim=[mv("x", 1820, 1220)]), label=L2, zoom=(1.0, 1.08))),
    B("The driver has a red cloak, a heavy purse, and a *cough*.",
      S(E("sky", sky="day"), E("hills", top=780, color="#9ab35a"), merchant(960, 1500, sc=2.8, pose="cough"), zoom=(1.0, 1.12), focus=[960, 520])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("The merchant coughs into his sleeve. And his sleeve comes away *red*.",
      S(E("sky", sky="overcast"), E("palisade", x=960, y=980, w=2200, scale=1.2), merchant(960, 1000, sc=1.5, pose="cough"), E("item", kind="blood_drops", x=1050, y=1010, scale=1.4), label=L2, zoom=(1.0, 1.15), focus=[960, 640], shake=2)),
    B("Close the *gate*!",
      S(E("sky", sky="overcast"), E("palisade", x=960, y=980, w=2200, scale=1.2, open=1, anim=[mv("open", 1, 0, .1, .8)], animProps=["open"]), you(1500, 1000, sc=1.3, pose="raise", shout=True, facing="left"), overlay="CLOSE THE GATE!", overlayAt=.1, zoom=(1.0, 1.08), shake=3)),
    B("The guards hesitate. The merchant is shouting. He has silk. Salt. Silver. He'll *pay*.",
      S(E("sky", sky="overcast"), E("hills", top=760, color="#7f9a52"), E("field", color="#8a7a52"), E("cart", x=1500, y=990, cloak=False), merchant(1100, 990, pose="raise", shout=True, facing="left"), guard(500, 990), guard(700, 990, item="staff", pose="hold"), zoom=(1.0, 1.06))),
    B("You tell them the truth. If he comes in, we all *die*.",
      S(*village("overcast", seeds=(14, 3, 9), extra=[you(960, 1480, sc=2.7, angry=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Then Edmund, the lord's son, steps forward. Do what he *says*.",
      S(E("sky", sky="overcast"), E("palisade", x=960, y=960, w=2200), edmund(760, 990, sc=1.0, pose="point", angry=True), you(1100, 990, facing="left"), guard(1400, 990, facing="left"), zoom=(1.0, 1.1))),
    B("So the merchant goes to the barn on the *hill*.",
      S(*hill("day", extra=[merchant(1250, 940, sc=.6, pose="walk", facing="left", anim=[mv("x", 1500, 1060)])]), zoom=(1.0, 1.08))),
    B("You leave him bread and water on the end of a long *pole*. You never touch him.",
      S(E("sky", sky="day"), E("hills", top=760, color="#8aa35a"), E("rect", x0=1350, y0=380, w=700, h=560, color="#7a5a3a"), E("rect", x0=1500, y0=560, w=220, h=380, color="#2a2018"),
        you(700, 960, sc=1.25, pose="point", item="pole"), merchant(1610, 960, sc=1.1, facing="left", pose="cough"), zoom=(1.0, 1.08))),
    B("He curses you through the wall. He calls you a coward. You don't *answer*.",
      S(*hill("overcast", extra=[merchant(960, 800, sc=.6, pose="raise", shout=True), you(1350, 980, sc=1.0, pose="walk", facing="right", anim=[mv("x", 1250, 1500)])]), zoom=(1.0, 1.08))),
    B("On the third day, the dark swellings *appear*.",
      S(E("hut_in", seed=31, wall="#5a4630", hearth=False, window=False, dark=True), merchant(1000, 890, sc=1.15, pose="lie", sick=True, eyesClosed=True), label="DAY 3", zoom=(1.0, 1.12), focus=[880, 800])),
    B("On the fifth day, he stops *answering*.",
      S(E("rect", color="#7a5a3a"), *[E("rect", x0=x, w=12, color="#5b4433") for x in range(80, 1920, 160)], you(1100, 1450, sc=2.6, facing="left", eyesClosed=True), E("rect", color="#2a0a00", opacity=.25), label="DAY 5", overlay="SILENCE.", overlayAt=.6, zoom=(1.0, 1.15), focus=[960, 700], tint=["#000", .15])),
    B("You burn the barn. The cart. The silk. *Everything*.",
      S(*hill("dusk", burning=True, extra=[you(300, 1000, sc=1.0, item="torch", pose="hold")]), zoom=(1.0, 1.1), shake=2)),
    B("And then the bells *start*.",
      S(E("sky", sky="dusk"), E("hills", top=860, color="#4f5c38"), E("church", x=1250, y=1000, scale=1.2, bell=True), zoom=(1.0, 1.15), focus=[900, 400])),
    B("Not here. In the next village. And the next. Every day, a new bell, ringing for the *dead*.",
      S(E("sky", sky="overcast"), E("hills", top=760, color="#6f7f4a"), E("church", x=500, y=800, scale=.35, bell=True), E("church", x=1100, y=830, scale=.4, bell=True), E("church", x=1650, y=790, scale=.3, bell=True),
        E("crosses", x=960, y=1000, count=10, dx=150, seed=12), zoom=(1.0, 1.08))),
    B("Travelers stop coming. The roads go *quiet*.",
      S(E("sky", sky="overcast"), E("hills", top=740, color="#7a8a4a"), E("field", color="#8a7a52"), E("rect", x0=860, y0=900, w=200, h=200, color="#a8946a"), E("tree", x=400, y=905, seed=2, size=1.4), E("tree", x=1550, y=905, seed=6, dead=True, size=1.3), zoom=(1.0, 1.1))),
    B("Then one morning, a mother and two kids walk up from the coast, begging to come *in*.",
      S(E("sky", sky="dawn"), E("hills", top=760, color="#7f9a52"), E("field", color="#8a7a52"), E("palisade", x=300, y=960, w=900), P(1150, 970, dress=True, hat="coif", tunic="#5a6a7a", pose="walk", facing="left"), maud(1330, 975, sc=.7, tunic="#7a4a3a", hat="none", dress=False, facing="left", pose="walk"), maud(1450, 980, sc=.6, tunic="#6b7a4a", facing="left", pose="walk"), zoom=(1.0, 1.08))),
    B("You send them up the hill, to wait forty days. It's the hardest thing you've ever done. And they *live*.",
      S(E("sky", sky="dawn"), E("hills", top=760, color="#7f9a52"), you(960, 1480, sc=2.7, eyesClosed=True), zoom=(1.0, 1.08), focus=[960, 540])),
    B("From the hill, you can see smoke rising, three valleys away. At night, you can *smell* it.",
      S(E("sky", sky="dusk"), E("hills", top=700, color="#4f5c38"), E("smoke", x=600, y=640, scale=1.2), E("smoke", x=1350, y=660, scale=1.4), you(960, 1100, sc=1.5, facing="right", pose="stand"), zoom=(1.0, 1.1))),
    B("But in your village… *nothing*. Nobody sick. One week. Two. *Six*.",
      S(*village("day", seeds=(2, 5, 13), extra=[crowd_day(6, x0=300, x1=1500, seed=41, smile=True)]), label=L2, zoom=(1.0, 1.08))),
    B("People should be thanking you. Instead, they start to *whisper*.",
      S(*square(extra=[crowd_day(9, x0=150, x1=780, seed=51, facing="right"), you(1500, 930, facing="left", pose="walk")]), zoom=(1.0, 1.1), focus=[700, 700])),
    B("How does a stable boy know what's coming? How does he know where it comes *from*?",
      S(E("rect", color="#2a2018"), P(700, 1400, sc=2.4, tunic="#7a4a3a", beard=True, hair="#2a1d14", facing="right", angry=True), P(1250, 1420, sc=2.4, dress=True, hat="coif", tunic="#6a4a5a", facing="left", shock=True), zoom=(1.0, 1.08), focus=[960, 600])),
    B("Father Osric, the priest, has an answer. He says it in front of the whole *church*.",
      S(*church_in([priest(960, 900, sc=1.3, pose="raise", shout=True), crowd_day(8, x0=150, x1=1750, seed=61, facing="right")]), zoom=(1.0, 1.08))),
    B("Only someone who *sent* the plague could know it was coming.",
      S(*church_in([priest(960, 1500, sc=2.8, angry=True, shout=True)]), overlay="HE SENT IT.", overlayAt=.5, zoom=(1.0, 1.12), focus=[960, 520], tint=["#300000", .15])),
    B("A week later, little Maud, the miller's daughter, gets a fever. Her mother screams for the priest. Not for *you*.",
      S(E("hut_in", seed=41, bed=True, fire=True, hearthX=380), maud(1360, 882, sc=.8, pose="lie", sick=True, eyesClosed=True), P(900, 900, sc=1.15, dress=True, hat="coif", tunic="#6a4a5a", pose="kneel"), zoom=(1.0, 1.1), focus=[1100, 760])),
    B("That night, they come with *torches*.",
      S(*night_village([E("crowd", count=14, y0=900, y1=1040, size=.85, item="torch", itemShare=.7, angry=True, shout=True, seed=71, x0=500, x1=1800, facing="left")]), zoom=(1.0, 1.08), shake=1)),
    B("They drag you out of your bed, and into the *mud*.",
      S(E("sky", sky="darknight"), E("stars", seed=6), E("field", color="#2a2620"), *([you(800, 1000, pose="lie", shock=True), P(1050, 980, tunic="#7a4a3a", beard=True, angry=True, item="torch", pose="hold", facing="left"), P(1300, 990, tunic="#5a6a7a", angry=True, facing="left")]), zoom=(1.0, 1.12), shake=3)),
    B("The lord is two days away, riding back from London. Nobody is coming to *help* you.",
      S(E("sky", sky="darknight"), E("stars", seed=9), E("hills", top=760, color="#1a2218"), E("field", color="#22201a"), E("manor", x=960, y=925, scale=.9), zoom=(1.0, 1.08), tint=["#000", .2])),
    B("Your hands are tied. Someone throws a rope over the old oak *tree*.",
      S(E("sky", sky="darknight"), E("stars", seed=13), E("field", color="#22201a"), E("tree", x=1100, y=925, seed=9, size=2.2), E("rect", x0=1010, y0=520, w=10, h=300, color="#c9a36a"),
        you(1010, 930, bound=True, shock=True), E("crowd", count=10, y0=930, y1=1060, size=.9, item="torch", angry=True, seed=81, x0=200, x1=700, facing="right"), zoom=(1.0, 1.1), focus=[960, 620])),
    B("You try to explain. Fleas. Rats. Nobody *hears* you.",
      S(E("sky", sky="darknight"), E("rect", color="#3a1408", opacity=.5), you(960, 1480, sc=2.7, bound=True, shout=True), zoom=(1.0, 1.1), focus=[960, 540], shake=2)),
    B("Witch, they shout. He brought it *here*!",
      S(*night_village([E("crowd", count=12, y0=940, y1=1060, size=1.0, item="torch", itemShare=.8, angry=True, shout=True, seed=91, x0=200, x1=1750)]), overlay="WITCH!", overlayAt=.2, zoom=(1.08, 1.18), shake=4)),
    B("And Father Osric raises his hand, to give the *signal*.",
      S(E("sky", sky="darknight"), E("stars", seed=13), priest(960, 1500, sc=2.8, pose="raise", angry=True), E("rect", color="#300000", opacity=.2), zoom=(1.0, 1.15), focus=[960, 520])),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("The rope is tight around your neck. The crowd is screaming. You have one *sentence* left.",
      S(E("sky", sky="darknight"), E("stars", seed=13), E("tree", x=1100, y=925, seed=9, size=2.2), E("field", color="#22201a"), E("rect", x0=1010, y0=520, w=10, h=280, color="#c9a36a"), you(1010, 930, bound=True, shock=True, sc=1.2),
        E("crowd", count=10, y0=930, y1=1060, size=.9, item="torch", angry=True, seed=81, x0=200, x1=700, facing="right"), zoom=(1.1, 1.3), focus=[1010, 640], shake=2)),
    B("Ask Maud where she got her *cloak*!",
      S(E("sky", sky="darknight"), you(960, 1500, sc=2.8, bound=True, shout=True), E("rect", color="#300000", opacity=.15), overlay="ASK MAUD!", overlayAt=.3, zoom=(1.0, 1.12), focus=[960, 520], shake=3)),
    B("Silence. Every head turns to the miller's *house*.",
      S(*night_village([E("crowd", count=10, y0=940, y1=1060, size=.9, item="torch", seed=101, x0=900, x1=1750, facing="left")]), zoom=(1.0, 1.12), focus=[500, 700])),
    B("Her mother is holding her by the door. And around the little girl's shoulders is a red *cloak*.",
      S(E("sky", sky="darknight"), E("cottage", x=760, y=930, seed=4, door="open", lit=True, scale=1.2), maud(940, 960, sc=1.0, cape="#a52a2a", sick=True), P(1120, 960, sc=1.2, dress=True, hat="coif", tunic="#6a4a5a", facing="left", shock=True), zoom=(1.0, 1.15), focus=[960, 700])),
    B("The merchant's *cloak*. From the barn on the hill.",
      S(*hill("dusk", extra=[E("rect", color="#000", opacity=.2)]), overlay="THE MERCHANT'S CLOAK.", overlayAt=.2, zoom=(1.0, 1.08))),
    B("She took it before you burned the barn. It was the most beautiful thing she had ever *seen*.",
      S(E("sky", sky="dusk"), E("hills", top=780, color="#5d6e44"), E("rect", x0=1300, y0=480, w=600, h=460, color="#7a5a3a"), E("rect", x0=1440, y0=640, w=200, h=300, color="#2a2018"), maud(900, 960, sc=1.0, item="cloak", pose="hold", smile=True, anim=[mv("x", 1300, 900)]), zoom=(1.0, 1.08))),
    B("You tell them to hold a torch close to the *wool*.",
      S(*night_village([P(860, 990, tunic="#7a4a3a", beard=True, item="torch", pose="point"), maud(1120, 990, sc=1.0, cape="#a52a2a", facing="left")]), zoom=(1.15, 1.3), focus=[1000, 760])),
    B("And in the firelight, they see them. Tiny black specks. *Jumping*.",
      S(E("rect", color="#a52a2a"), *[E("rect", x0=0, y0=y, h=6, color="#8a1f1f") for y in (120, 300, 480, 660, 840, 1000)], E("fleas", x=960, y=544, w=1300, h=700, count=70), zoom=(1.0, 1.15))),
    B("Fleas, you say. I *told* you.",
      S(*night_village([you(860, 1000, sc=1.3, bound=True), E("crowd", count=8, y0=950, y1=1060, size=.95, item="torch", seed=111, x0=1150, x1=1800, facing="left", pose="scared")]), zoom=(1.0, 1.08))),
    B("Nobody moves. Then a voice from the back. Cut him *down*.",
      S(E("sky", sky="darknight"), E("stars", seed=19), E("hills", top=780, color="#1a2218"), E("field", color="#22201a"), E("crowd", count=10, y0=940, y1=1050, size=.9, item="torch", seed=121, x0=300, x1=1500, facing="right"), zoom=(1.0, 1.08), focus=[1400, 700])),
    B("It's Edmund. Holding his father's *sword*.",
      S(E("sky", sky="darknight"), E("stars", seed=17), E("field", color="#22201a"), edmund(960, 1450, sc=2.5, item="sword", pose="hold", angry=True), zoom=(1.0, 1.1), focus=[960, 560])),
    B("The same boy you saved with boiled water and *honey*.",
      S(E("sky", sky="darknight"), E("stars", seed=17), E("field", color="#22201a"), edmund(1100, 960, sc=1.1, item="sword", pose="hold"), you(800, 960, sc=1.2, facing="right", smile=True), zoom=(1.0, 1.1))),
    B("The cloak is burned that same night. Maud's family waits forty days in a hut on the *hill*.",
      S(E("sky", sky="darknight"), E("stars", seed=21), E("hills", top=800, color="#1f2a22"), E("fire", x=960, y=960, size=1.4), you(620, 970, facing="right"), edmund(1300, 970, facing="left"), zoom=(1.0, 1.1))),
    B("And Maud is lucky. Her fever breaks. Nobody else gets *sick*.",
      S(*hill("day", extra=[maud(700, 960, sc=.8, pose="cheer", smile=True)]), label="FORTY DAYS LATER", zoom=(1.0, 1.08))),
    B("When the lord comes home, Father Osric is sent away, to a monastery far in the *north*.",
      S(E("sky", sky="overcast"), E("hills", top=760, color="#6f7f4a"), E("field", color="#8a7a52"), priest(1100, 960, sc=1.0, pose="walk", facing="right", anim=[mv("x", 900, 1500)]), lord(500, 960), zoom=(1.0, 1.06))),
    B("The plague moves on. Across England. Across *Europe*.",
      S(*coast("dusk", ship=True, extra=[E("rect", color="#200000", opacity=.2)]), zoom=(1.12, 1.0))),
    B("And when it is finally over, your village is still *standing*.",
      S(*village("day", seeds=(1, 4, 7), extra=[crowd_day(10, x0=200, x1=1750, seed=131, pose="cheer", smile=True)]), label="1350", zoom=(1.0, 1.08))),
    B("Fields full. Children playing. The church bell rings only for *weddings*.",
      S(E("sky", sky="day"), E("sun", x=300, y=180, r=60), E("hills", top=760), E("field", color="#9a8a5a"), E("church", x=1250, y=925, scale=1.0, bell=True), P(760, 950, tunic="#2f4f8a", smile=True), P(900, 950, dress=True, longHair=True, tunic="#e8e0cc", hair="#b9a37a", smile=True, facing="left"), maud(400, 960, pose="cheer", smile=True), zoom=(1.0, 1.08))),
    B("Years later, the old lord dies. Edmund becomes lord of the manor. And his steward, the man who runs everything, is a former stable *boy*.",
      S(*hall(extra=[edmund(960, 900, sc=1.2, pose="sit", beard=True, cape="#8a2f2f"), you(1450, 900, sc=1.2, facing="left", beard=True, tunic="#3f5a3a", cape="#2f4f8a")]), overlay="THE STEWARD.", overlayAt=.75, label="YEARS LATER", zoom=(1.0, 1.1))),
    B("You dug a new well, far from the latrines. You taught the midwives to wash their *hands*.",
      S(*square(extra=[you(700, 930, beard=True, tunic="#3f5a3a", pose="point"), P(1200, 930, dress=True, hat="coif", tunic="#6b7a4a", facing="left", smile=True, item="bowl", pose="hold")]), zoom=(1.0, 1.08))),
    B("Nobody calls you a witch anymore. Now they just call you *lucky*.",
      S(*village("sunset", seeds=(3, 8, 2), extra=[E("sun", x=1700, y=560, r=70), you(800, 950, beard=True, tunic="#3f5a3a", smile=True)]), zoom=(1.0, 1.08))),
    B("Then, one winter evening, a traveling monk knocks on your *door*.",
      S(E("sky", sky="night"), E("stars", seed=31), E("field", color="#cfd6dc"), E("cottage", x=800, y=905, seed=19, lit=True, thatch="#c9ccd2", smoke=True, scale=1.2), P(1220, 905, **MONK, item="staff", pose="hold", facing="left"), label="WINTER", zoom=(1.0, 1.1))),
    B("He is old. Thin. He looks at the pot of boiling water on your fire, and he *smiles*.",
      S(E("hut_in", seed=51, hearthX=700, fire=False, windowSky="#1a2238"), E("cauldron", x=700, y=930), P(1250, 900, **MONK, item="staff", pose="hold", facing="left", smile=True), zoom=(1.0, 1.1))),
    B("Boiled water. Clean hands. Forty days, he says. You're from the future too, aren't *you*?",
      S(E("hut_in", seed=53, wall="#5a4630", hearth=False, window=False), P(960, 1500, sc=2.8, **MONK, smile=True), E("rect", color="#ff9a3a", opacity=.08), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Your blood turns to *ice*.",
      S(E("hut_in", seed=52, hearth=False, windowSky="#1a2238", window=False), you(960, 1500, sc=2.8, beard=True, tunic="#3f5a3a", shock=True), E("rect", color="#0a1430", opacity=.25), overlay="TOO?", overlayAt=.5, zoom=(1.0, 1.15), focus=[960, 520])),
    B("I woke up here thirty years ago, he says. I knew the plague was coming *too*.",
      S(E("hut_in", seed=51, hearthX=700, fire=True, windowSky="#1a2238"), you(500, 900, beard=True, tunic="#3f5a3a", facing="right", pose="sit"), P(1250, 900, **MONK, pose="sit", facing="left"), zoom=(1.0, 1.08))),
    B("Then why didn't you warn *anyone*?",
      S(E("hut_in", seed=55, wall="#6b5038", hearth=False, window=False), you(800, 1400, sc=2.4, beard=True, tunic="#3f5a3a", facing="right", angry=True, shout=True), E("rect", color="#300000", opacity=.15), zoom=(1.0, 1.1), focus=[900, 560])),
    B("He leans closer. Because the people who survive the plague are our great-great-grandparents.",
      S(E("hut_in", seed=51, hearth=False, window=False), P(1000, 1500, sc=2.9, **MONK), E("rect", color="#000", opacity=.25), zoom=(1.0, 1.18), focus=[1000, 520])),
    B("Change who lives… and maybe you and I are never *born*.",
      S(E("rect", color="#05060c"), P(960, 1500, sc=2.9, **MONK, opacity=.85), overlay="NEVER BORN.", overlayAt=.55, zoom=(1.0, 1.1), focus=[960, 520])),
    B("You look down at your hands. And for one second… they *flicker*.",
      S(E("rect", color="#1a140f"), you(960, 1420, sc=2.7, beard=True, tunic="#3f5a3a", pose="hold", shock=True, loop={"flicker": True}), E("rect", color="#7fb0d8", opacity=.08, loop={"flicker": True}), zoom=(1.0, 1.15), focus=[960, 600], shake=2)),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*village("sunset", seeds=(1, 4, 7), extra=[E("sun", x=1600, y=600, r=70)]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "I Woke Up in 1347 and I Knew the Black Death Was Coming | Reborn as Nobody",
    "description": "You die in the present day, and wake up in 1347 as a stable boy in a small English village. Nobody listens to you. But you know what's coming next summer: the Black Death. With boiled water, clean hands and forty days of quarantine, you try to save a village that calls you a witch.\n\nWhat's the first thing YOU would do if you woke up in 1347? Tell me in the comments 👇\n\nReborn as Nobody: you die today and wake up as a nobody in another era, with everything you know now. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["reborn as nobody", "black death", "1347", "animated story", "what would you do", "time travel story", "medieval", "plague", "storytime", "whatdoyoudonow"],
    "thumb": {"part": 3, "beat": 23, "t": 0.6, "text": "I KNEW THE FUTURE"},
}

youtube["thumb"]["beat"] = next(i for i, b in enumerate(P3) if b["text"].startswith("Your hands are tied"))
ep = {"episode": 1, "title": "The Plague Year",
      "series": {"name": "REBORN AS NOBODY", "label": "YEAR 1347", "file": "Story_001_The_Plague_Year",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "REBORN AS NOBODY"},
      "youtube": youtube,
      "summary": "You die in a car accident and wake up in 1347 as Will, a stable boy in an English village a day's walk from the sea. You know the Black Death arrives next summer. Nobody listens until you save the lord's son Edmund from an infected wound (boiled water, clean linen, honey). The lord lets you organise rat control and a forty-day quarantine in the hill barn. Summer 1348: a coughing merchant with a red cloak is quarantined, dies, the barn is burned. Neighbouring villages die; yours doesn't. Father Osric accuses you of sending the plague; when little Maud gets a fever, a mob tries to hang you. You reveal she took the merchant's red cloak; fleas in the wool. Edmund cuts you down. Years later you are Edmund's steward. Twist: an old monk from the future says he let the plague happen on purpose, because changing who survives may erase you both; your hands flicker.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
