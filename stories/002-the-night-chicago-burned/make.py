"""Story 002 — Could You Survive: "The Night Chicago Burned" (Great Chicago Fire, 8–10 October 1871).
A fictional survivor in a real disaster. Every fact is listed with its source in sources.md. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001) ----------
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

# ---------- cast (1871 clothes) ----------
YOU = dict(tunic="#5a6a7a", hat="cap", capColor="#4a4a52", hair="#6b4226", legs="#3a3a42", belt="#2a2a30")
ANNIE = dict(dress=True, tunic="#4f7ab0", hair="#c99a5a", longHair=True)
MOM = dict(dress=True, hat="bonnet", tunic="#7a7a80", capColor="#b9a98a")
FIREMAN = dict(hat="fireman", tunic="#2a3a6a", legs="#22222a", capColor="#1d1f24")
GENT = dict(hat="bowler", tunic="#3a3a48", legs="#2a2a30", beard=True, hair="#3a2a20")
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def you(x, y=990, sc=1.15, **kw): d = dict(YOU); d.update(kw); return P(x, y, sc, **d)
def annie(x, y=990, sc=.72, **kw): d = dict(ANNIE); d.update(kw); return P(x, y, sc, **d)
def mom(x, y=990, sc=1.1, **kw): d = dict(MOM); d.update(kw); return P(x, y, sc, **d)
def fireman(x, y=990, sc=1.15, **kw): d = dict(FIREMAN); d.update(kw); return P(x, y, sc, **d)
def gent(x, y=990, sc=1.15, **kw): d = dict(GENT); d.update(kw); return P(x, y, sc, **d)
def crowd(n=10, **kw):
    d = dict(count=n, y0=960, y1=1060, size=.9); d.update(kw); return E("crowd", **d)

# ---------- backgrounds ----------
def street(sky="dusk", seed=4, n=6, dark=False, lit=False, burning=0, extra=(), glow=False, sc=1.0, y=900):
    els = [E("sky", sky=sky)]
    if sky in ("night", "darknight"): els.append(E("stars", seed=seed))
    if glow: els.append(E("firestorm", top=y - 380 * sc, h=150, ground="#1d1f24"))
    els += [E("plank_street", dark=dark), E("storefronts", x=960, y=y, seed=seed, count=n, dark=dark, lit=lit, burning=burning, scale=sc)]
    if burning: els.append(E("embers", count=70, seed=seed))
    return els + list(extra)
def rooftops(sky="night", glow=True, extra=(), seed=6):
    els = [E("sky", sky=sky), E("stars", seed=seed)]
    if glow: els.append(E("firestorm", top=820, h=170, ground="#1d1f24"))
    els += [E("skyline", seed=seed, color="#2a2420", minH=120, maxH=300, base=900), E("rect", x0=-200, y0=880, w=2400, h=400, color="#3a3028"),
            E("rect", x0=-200, y0=880, w=2400, h=18, color="#4a3a2a")]
    return els + list(extra)
def riverbank(sky="red", far_burning=True, extra=(), bridge=True):
    els = [E("sky", sky=sky)]
    if far_burning: els += [E("firestorm", top=740, h=300, ground="#1d1418")]
    els += [E("river", y0=780, color="#2a3440")]
    if bridge: els.append(E("bridge", x=960, y=850, w=1700, scale=.7))
    return els + list(extra)
def lake(sky="red", extra=(), top=700, embers=True):
    els = [E("sky", sky=sky), E("sea", top=top, color="#34465a")]
    if embers: els.append(E("embers", count=55, seed=31, y0=0, y1=700))
    return els + list(extra)
def water_front(top=930, color="#34465a"): return E("rect", x0=-200, y0=top, w=2400, h=400, color=color, opacity=.88)
def park(sky="red", extra=(), trees_burning=False):
    els = [E("sky", sky=sky), E("embers", count=40, seed=41, y0=0, y1=700), E("hills", top=820, color="#2f3a24"), E("field", color="#33402a", seed=9)]
    for i, x in enumerate((180, 520, 1420, 1760)): els.append(E("tree", x=x, y=880, seed=10 + i, size=1.5))
    if trees_burning:
        for x in (180, 520, 1420, 1760): els.append(E("fire", x=x, y=700, size=.9))
    els += [E("headstone", x=330, y=950, seed=3), E("headstone", x=760, y=930, seed=8, cross=True), E("headstone", x=1220, y=945, seed=5), E("headstone", x=1600, y=960, seed=12)]
    return els + list(extra)
def grave(extra=(), sky="red", burning=False):
    els = [E("sky", sky=sky), E("embers", count=50, seed=51, y0=0, y1=900)]
    if burning: els.append(E("firestorm", top=760, h=260, ground="#2a2418"))
    els += [E("field", color="#33402a", seed=5, y=780), E("headstone", x=300, y=800, seed=2), E("headstone", x=1650, y=790, seed=7, cross=True),
            E("open_grave", x=960, y=930, w=760, scale=1.0)]
    return els + list(extra) + [E("rect", x0=-200, y0=965, w=2400, h=400, color="#33402a")]
def north_side(sky="night", burning=0, extra=(), glow=False):
    els = [E("sky", sky=sky), E("stars", seed=12)]
    if glow: els.append(E("firestorm", top=760, h=200, ground="#1d1f24"))
    els += [E("plank_street", dark=True), E("water_tower", x=600, y=920, scale=.78), E("waterworks", x=1380, y=920, scale=.82, dark=True, burning=burning)]
    if burning: els.append(E("embers", count=60, seed=21))
    return els + list(extra)
def chimap(step, you_at=None, labels=(), arrow=False, bg="#2a2018"):
    lab = [dict(l) for l in labels]
    return [E("rect", color=bg), E("fire_map", x=960, y=544, step=step, you=you_at, arrow=arrow, labels=lab, scale=1.08)]
def ruins_scene(sky="overcast", extra=(), smoke=True, seed=17):
    return [E("sky", sky=sky), E("cloud", x=500, y=180, w=420, color="#9a9a9a", opacity=.5), E("ground", color="#4a4440", sidewalk=False),
            E("ruins", x=960, y=900, seed=seed, smoke=smoke)] + list(extra)

L0 = "OCTOBER 8, 1871"

# ===================== CHAPTER 1 =====================
P1 = [
    B("The sky over Chicago is turning *orange*. And nobody around you is *worried*.",
      S(*rooftops(extra=[you(960, 900, sc=1.3, shock=True, facing="left"), crowd(5, x0=1250, x1=1800, y0=890, y1=900, size=.85, smile=True, facing="left")]), zoom=(1.0, 1.14), focus=[960, 600])),
    B("It's Sunday night. October eighth, eighteen seventy-*one*.",
      S(*street("night", seed=4, dark=True, lit=True, extra=[E("lamppost", x=260, y=930, lit=True), E("lamppost", x=1660, y=930, lit=True)]), label=L0, zoom=(1.12, 1.0))),
    B("You rent a tiny room above a bakery, a few blocks from the *courthouse*.",
      S(E("sky", sky="night"), E("stars", seed=3), E("plank_street", dark=True), E("courthouse", x=1300, y=900, scale=.75, lit=True), E("storefronts", x=300, y=900, seed=12, count=2, dark=True, lit=True), you(900, 990, pose="walk", anim=[mv("x", 760, 980)]), zoom=(1.0, 1.08))),
    B("From the roof, you can see the whole city. About three hundred thousand people. And almost all of it is made of *wood*.",
      S(E("sky", sky="dusk"), E("skyline", seed=8, color="#6a5440", minH=90, maxH=260, base=860), E("skyline", seed=9, color="#4a3a2c", minH=60, maxH=200, base=930), E("rect", x0=-200, y0=920, w=2400, h=400, color="#3a3028"), you(1500, 930, sc=1.0, facing="left"), pan=[[100, 0], [-100, 0]], zoom=(1.1, 1.1))),
    B("Wooden houses. Wooden churches. Even the sidewalks are made of wooden *planks*.",
      S(*street("day", seed=21, n=5, extra=[gent(500, 990, pose="walk", anim=[mv("x", 400, 640)]), mom(1400, 990, facing="left")]), zoom=(1.0, 1.1), focus=[960, 900])),
    B("And the roofs are covered in tar and wooden shingles. They burn *fast*.",
      S(E("sky", sky="dusk"), E("storefronts", x=960, y=1180, seed=27, count=4, scale=1.5, burning=.25), E("embers", count=30, seed=2), zoom=(1.0, 1.1), focus=[960, 400])),
    B("And it has barely rained in months. Since the Fourth of July, only about one inch of rain has *fallen*.",
      S(E("sky", sky=["#d8a86a", "#f2d29a"]), E("sun", x=1500, y=220, r=80), E("field", color="#b9a06a", seed=3), E("tree", x=420, y=900, seed=6, size=1.4, dead=True), E("tree", x=1200, y=900, seed=9, size=1.1, dead=True), overlay="ONE INCH OF RAIN.", overlayAt=.45, zoom=(1.0, 1.08))),
    B("The whole city is as dry as a box of *matches*.",
      S(E("rect", color="#2a2018"), E("rect", x0=560, y0=360, w=800, h=380, rx=20, color="#a5523e"), *[E("rect", x0=600 + i * 64, y0=300, w=26, h=360, rx=8, color="#e9d8a8") for i in range(11)], *[E("rect", x0=596 + i * 64, y0=280, w=34, h=40, rx=16, color="#c0262d") for i in range(11)], zoom=(1.0, 1.12))),
    B("Around eight thirty, a fire started in a small barn behind the O'Leary family's cottage, on DeKoven *Street*.",
      S(E("sky", sky="night"), E("stars", seed=5), E("field", color="#2a2620", seed=2), E("barn", x=1050, y=905, scale=.85), E("fire", x=1050, y=720, size=1.4), E("house", x=380, y=905, style="cottage", seed=7, dark=True, scale=.7), E("smoke", x=1100, y=560), label="8:30 PM", zoom=(1.0, 1.12), focus=[1050, 700])),
    B("That's on the West Side. Across the *river*.",
      S(*chimap(1, you_at=[120, 200], labels=[{"t": "WEST SIDE", "x": -560, "y": 120}, {"t": "DOWNTOWN", "x": 160, "y": 260}, {"t": "NORTH SIDE", "x": 100, "y": -250}, {"t": "RIVER", "x": 160, "y": -90, "size": 34, "color": "#2f4f6a"}]), zoom=(1.0, 1.08), focus=[700, 700])),
    B("Your neighbors climb onto their roofs to watch, like it's a show. Some of them are even *laughing*.",
      S(*rooftops(seed=9, extra=[crowd(7, x0=300, x1=1100, y0=890, y1=900, size=.85, smile=True, facing="left"), you(1500, 900, sc=1.1, facing="left")]), zoom=(1.08, 1.0))),
    B("It's on the other side of the river, a man says. The water will stop it. It always *does*.",
      S(*rooftops(seed=11, extra=[gent(960, 1500, sc=2.7, smile=True, pose="point")]), zoom=(1.0, 1.08), focus=[960, 560])),
    B("But you feel the wind on your face. Hot. Strong. Blowing from the southwest, straight toward *you*.",
      S(*rooftops(seed=14, extra=[E("embers", count=40, seed=3, dir=1), you(960, 1450, sc=2.6, shock=True, facing="left")]), zoom=(1.0, 1.1), focus=[960, 560], shake=1)),
    B("Down in the street, a steam fire engine races past. Horses running. Bell *ringing*.",
      S(*street("night", seed=31, dark=True, lit=True, extra=[E("steamer", x=900, y=990, run=True, anim=[mv("x", -300, 1900)])]), zoom=(1.0, 1.04))),
    B("The whole city has only one hundred eighty-five firefighters. And seventeen horse-drawn steam *engines*.",
      S(E("rect", color="#1a1410"), E("parchment", x=960, y=544, lines=["CHICAGO FIRE DEPT.", "185 FIREFIGHTERS", {"t": "17 STEAM ENGINES", "red": True}], size=96, lh=150), zoom=(1.0, 1.1))),
    B("Tonight, every single one of them is out there. And it's still not *enough*.",
      S(E("sky", sky="red"), E("firestorm", top=860, h=240, ground="#1d1418"), E("plank_street", dark=True, y=940), fireman(700, 1000, item="hose", pose="hold"), fireman(1000, 1000, pose="point"), E("steamer", x=1500, y=1000, horse=False), zoom=(1.0, 1.08), shake=1)),
    B("You walk toward the river, to see it with your own *eyes*.",
      S(*street("night", seed=44, dark=True, glow=True, extra=[you(700, 990, pose="walk", anim=[mv("x", 500, 900)])]), zoom=(1.0, 1.08))),
    B("The heat hits you from three blocks *away*.",
      S(*riverbank(extra=[you(960, 1440, sc=2.6, shock=True, pose="scared")]), zoom=(1.0, 1.1), focus=[960, 600], tint=["#ff6a1a", .12])),
    B("It's not one fire anymore. It's a *wall*.",
      S(*riverbank(bridge=False), overlay="A WALL OF FIRE.", overlayAt=.35, zoom=(1.0, 1.16), focus=[960, 600], shake=2)),
    B("It roars like a train. And it throws burning pieces of wood high into the *air*.",
      S(E("sky", sky="red"), E("firestorm", top=760, h=420, ground="#1d1418"), E("storefronts", x=960, y=1000, seed=88, count=7, dark=True, burning=1, scale=1.0), E("embers", count=120, seed=7, dir=1), zoom=(1.0, 1.12), shake=3)),
    B("Embers fly over your head. Hundreds of them. Riding the *wind*.",
      S(*riverbank(extra=[E("embers", count=120, seed=9, dir=1), crowd(6, x0=200, x1=900, y0=1000, y1=1060, size=.9, facing="left", pose="scared")]), pan=[[-80, 0], [80, 0]], zoom=(1.1, 1.1))),
    B("One lands on a roof behind you. Then another. Then *another*.",
      S(E("sky", sky="night"), E("stars", seed=8), E("plank_street", dark=True), E("storefronts", x=960, y=900, seed=52, count=6, dark=True, burning=.35), E("embers", count=60, seed=12, dir=1), zoom=(1.0, 1.1), focus=[960, 500])),
    B("People are still standing on the bridge, watching. Nobody is *running*.",
      S(*riverbank(extra=[crowd(9, x0=400, x1=1500, y0=850, y1=860, size=.7, facing="left")]), zoom=(1.0, 1.08))),
    B("Then someone screams, and points behind *you*.",
      S(*street("night", seed=58, dark=True, glow=True, extra=[P(960, 1500, sc=2.8, dress=True, hat="bonnet", tunic="#6a4a5a", capColor="#c9b48a", pose="point", shout=True, facing="left")]), zoom=(1.0, 1.08), focus=[960, 560], shake=2)),
    B("It's eleven thirty PM. And the fire has jumped the *river*.",
      S(*chimap(2, you_at=[120, 200], labels=[{"t": "11:30 PM", "x": 0, "y": -330, "size": 70, "color": "#a52a2a"}], arrow=True), label="11:30 PM", zoom=(1.0, 1.1), focus=[700, 600])),
    B("And now, it's burning on *your* side of the city.",
      S(*street("red", seed=61, dark=True, burning=.9, extra=[you(960, 1000, sc=1.25, pose="scared")]), overlay="YOUR SIDE.", overlayAt=.4, zoom=(1.0, 1.14), focus=[960, 700], shake=3)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("The river didn't stop it. Nothing is going to stop *it*.",
      S(*street("red", seed=71, dark=True, burning=1, extra=[you(960, 1440, sc=2.6, shock=True)]), zoom=(1.0, 1.1), focus=[960, 560], shake=2)),
    B("You run back toward your room. The streets are full of *people*.",
      S(*street("red", seed=72, dark=True, glow=True, extra=[crowd(14, x0=100, x1=1800, y0=960, y1=1070, size=.9, pose="run", facing="right"), you(900, 1010, pose="run", facing="left")]), zoom=(1.0, 1.06))),
    B("Men carry chairs and mirrors. Families pull carts piled high with *furniture*.",
      S(*street("red", seed=73, dark=True, glow=True, extra=[E("cart", x=600, y=1010, moving=True, anim=[mv("x", 500, 800)]), gent(860, 1010, pose="walk"), E("cart", x=1400, y=1020, moving=True, load=True), P(1650, 1020, tunic="#6a4a5a", pose="walk", hat="bowler")]), zoom=(1.0, 1.08))),
    B("The carts block the streets. And the fire moves faster than any of *them*.",
      S(E("sky", sky="red"), E("firestorm", top=840, h=320, ground="#2a1a12"), E("plank_street", dark=True, y=930), E("cart", x=500, y=1000), E("cart", x=900, y=1010), E("cart", x=1350, y=995), crowd(10, x0=200, x1=1700, y0=990, y1=1070, size=.9, pose="scared"), zoom=(1.0, 1.1), shake=2)),
    B("So you make your first choice. You take nothing but your coat. And you keep your hands *free*.",
      S(E("sky", sky="red"), E("firestorm", top=1150, h=420), E("embers", count=60, seed=74), you(960, 1440, sc=2.6, pose="raise", angry=True), overlay="HANDS FREE.", overlayAt=.7, zoom=(1.0, 1.08), focus=[960, 560])),
    B("A man runs back into his shop for one more trunk. The doorway collapses behind *him*.",
      S(*street("red", seed=91, dark=True, burning=1, extra=[gent(700, 990, pose="run", facing="right", anim=[mv("x", 500, 820, 0, .5)], opacity=1)]), zoom=(1.0, 1.1), focus=[900, 700], shake=4)),
    B("Then, in the noise, you hear someone *crying*.",
      S(E("sky", sky="red"), E("firestorm", top=700, h=200), E("ground", color="#3a3028", sidewalk=False), *[E("house", x=180 + i * 390, y=905, style="brick", seed=40 + i, dark=True, scale=.85) for i in range(5)], crowd(8, x0=200, x1=1700, y0=990, y1=1070, size=.9, pose="run"), zoom=(1.12, 1.25), focus=[1100, 800])),
    B("A little girl in a blue dress, alone on the wooden sidewalk. Her name is Annie. She lost her mother in the *crowd*.",
      S(*street("red", seed=76, dark=True, extra=[annie(960, 960, sc=.95, pose="scared"), E("lamppost", x=1300, y=950)]), zoom=(1.0, 1.14), focus=[960, 760])),
    B("You can't leave her there. So you take her *hand*.",
      S(*street("red", seed=77, dark=True, glow=True, extra=[you(860, 990, facing="right", pose="hold"), annie(1000, 990, facing="left")]), zoom=(1.0, 1.1), focus=[930, 760])),
    B("Her hand is tiny, and shaking. You promise her you'll find her *mother*.",
      S(E("rect", color="#3a1a14"), annie(1150, 1200, sc=2.0, facing="left", shock=True), you(700, 1290, sc=2.3, facing="right", smile=True), zoom=(1.0, 1.06), focus=[960, 560])),
    B("Behind you, the courthouse bell is ringing. Over and over. Warning the whole *city*.",
      S(E("sky", sky="red"), E("embers", count=50, seed=4), E("plank_street", dark=True), E("courthouse", x=960, y=900, scale=.9, bell=True), zoom=(1.0, 1.14), focus=[960, 300])),
    B("Then the fire reaches the courthouse *too*.",
      S(E("sky", sky="red"), E("firestorm", top=880, h=260, ground="#2a1a12"), E("plank_street", dark=True), E("courthouse", x=960, y=900, scale=.9, burning=1), E("embers", count=80, seed=5), zoom=(1.0, 1.1), shake=1)),
    B("At two thirty in the morning, the tower collapses. The great bell crashes down. People hear it a mile *away*.",
      S(E("sky", sky="red"), E("plank_street", dark=True), E("courthouse", x=960, y=900, scale=.9, burning=1, fallen=True), E("smoke", x=960, y=460), E("embers", count=90, seed=6), label="2:30 AM", overlay="BOOM.", overlayAt=.35, zoom=(1.0, 1.12), focus=[960, 400], shake=6)),
    B("That sound tells everyone the same thing. Downtown is *lost*.",
      S(*street("red", seed=78, dark=True, burning=1, extra=[crowd(10, x0=100, x1=1800, y0=990, y1=1070, size=.9, pose="run", facing="left")]), pan=[[60, 0], [-60, 0]], zoom=(1.08, 1.08))),
    B("So where do you go? Most people head north, across the main river, to the North *Side*.",
      S(*chimap(2, you_at=[120, 200], labels=[{"t": "NORTH SIDE?", "x": 100, "y": -250, "color": "#2f6a3a"}]), zoom=(1.0, 1.1), focus=[900, 450])),
    B("The fire jumped one river. Surely it can't jump *two*.",
      S(E("sky", sky="night"), E("stars", seed=2), E("firestorm", top=800, h=90, ground="#1d1f24"), E("river", y0=780, color="#2a3440"), E("bridge", x=960, y=850, w=1700, scale=.7), crowd(6, x0=500, x1=1400, y0=850, y1=852, size=.7, facing="left"), zoom=(1.0, 1.06))),
    B("You cross the bridge with Annie on your back, in a river of *people*.",
      S(E("sky", sky="night"), E("stars", seed=13), E("river", y0=860, color="#2a3440"), E("bridge", x=960, y=920, w=2000, scale=.8), crowd(8, x0=150, x1=1800, y0=918, y1=922, size=.75, pose="walk", facing="left"), you(900, 920, sc=1.0, pose="walk", facing="left", anim=[mv("x", 1200, 700)]), annie(905, 830, sc=.55, facing="left", pose="sit", anim=[mv("x", 1205, 705)]), zoom=(1.0, 1.08))),
    B("The North Side is quiet. Big houses. Gardens. And the waterworks, the station that pumps water to the whole *city*.",
      S(*north_side(), zoom=(1.12, 1.0))),
    B("Next to it stands a tall stone water tower, finished just two years *ago*.",
      S(E("sky", sky="night"), E("stars", seed=14), E("moon", x=1500, y=200), E("plank_street", dark=True), E("water_tower", x=960, y=960, scale=.95), zoom=(1.0, 1.1), focus=[960, 400])),
    B("You sit down on a doorstep to breathe. Annie falls asleep on your *shoulder*.",
      S(E("sky", sky="night"), E("stars", seed=15), E("plank_street", dark=True), E("house", x=760, y=905, style="brick", seed=4, scale=.9, dark=True), you(1150, 990, pose="sit", facing="left"), annie(1210, 960, sc=.6, pose="sit", facing="left", eyesClosed=True), zoom=(1.0, 1.12), focus=[1100, 800])),
    B("And then the sky starts to *spin*.",
      S(E("sky", sky="red"), E("firestorm", top=1000, h=500), E("smoke", x=900, y=700, scale=2.2, rot=20), E("embers", count=120, seed=17, dir=-1), zoom=(1.0, 1.2), focus=[960, 400], shake=2)),
    B("Over the river, a whirlwind of fire is pulling up burning wood, and throwing it across the *water*.",
      S(*riverbank(extra=[E("smoke", x=960, y=640, scale=1.8), E("embers", count=150, seed=19, dir=1, y0=200, y1=800)]), zoom=(1.0, 1.12), shake=3)),
    B("It's jumping the main river. Right where you just *crossed*.",
      S(*chimap(3, you_at=[180, -250], labels=[{"t": "IT JUMPED AGAIN", "x": 0, "y": 370, "size": 60, "color": "#a52a2a"}], arrow=True), zoom=(1.0, 1.1), focus=[900, 400])),
    B("A burning plank lands on the roof of the *waterworks*.",
      S(*north_side("red", burning=.35, glow=True), zoom=(1.0, 1.14), focus=[1380, 600])),
    B("The roof catches. The workers run out. The great pumps go *silent*.",
      S(*north_side("red", burning=1, glow=True, extra=[crowd(4, x0=1100, x1=1700, y0=990, y1=1040, size=.9, pose="run", facing="left")]), zoom=(1.0, 1.08), shake=2)),
    B("It's around three in the morning. And the water pipes all over the city are running *dry*.",
      S(E("sky", sky="red"), E("embers", count=50, seed=9), E("clockface", x=960, y=520, hour=3, minute=0, scale=1.3), label="3:00 AM", overlay="NO WATER.", overlayAt=.6, zoom=(1.0, 1.1))),
    B("No water for the firemen. No water for *anyone*.",
      S(E("sky", sky="red"), E("firestorm", top=860, h=300, ground="#2a1a12"), E("plank_street", dark=True, y=930), fireman(800, 1000, item="hose", pose="hold", shock=True), fireman(1150, 1000, facing="left", pose="scared"), zoom=(1.0, 1.1))),
    B("The fire is coming. And there's nothing left to fight it *with*.",
      S(*north_side("red", burning=1, glow=True, extra=[you(960, 1450, sc=2.6, shock=True), annie(1300, 1200, sc=1.4, pose="scared", facing="left")]), zoom=(1.0, 1.12), focus=[1000, 560], shake=2)),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("You need water. And there's only one place left that has *plenty*.",
      S(*north_side("red", burning=1, glow=True, extra=[you(700, 1000, pose="run", facing="right", anim=[mv("x", 500, 1000)])]), zoom=(1.0, 1.08))),
    B("The lake. Lake Michigan. Just a few blocks *east*.",
      S(*lake(extra=[E("cloud", x=1300, y=200, w=500, color="#3a2020", opacity=.6), E("rect", x0=-200, y0=820, w=900, h=400, color="#2a1c14"), E("storefronts", x=200, y=830, seed=66, count=3, dark=True, burning=.7, scale=.6)]), zoom=(1.0, 1.08), focus=[960, 700])),
    B("You run with Annie in your arms. The air is so hot it hurts to *breathe*.",
      S(*street("red", seed=81, dark=True, burning=1, extra=[you(900, 1000, pose="run", anim=[mv("x", 600, 1200)]), annie(940, 880, sc=.5, pose="sit", anim=[mv("x", 640, 1240)])]), zoom=(1.0, 1.06), tint=["#ff4a1a", .12])),
    B("Burning sparks sting your neck. Your coat starts to *smoke*.",
      S(E("sky", sky="red"), E("embers", count=140, seed=23, dir=1), you(960, 1460, sc=2.7, shock=True), E("smoke", x=880, y=620, scale=.6), zoom=(1.0, 1.1), focus=[960, 560], shake=2)),
    B("You tear it off, soak it in a horse trough, and wrap it around both of *you*.",
      S(E("sky", sky="red"), E("embers", count=60, seed=24), E("plank_street", dark=True), E("rect", x0=560, y0=850, w=600, h=150, rx=10, color="#5b4433"), E("rect", x0=580, y0=850, w=560, h=30, color="#5f8aa6"), you(1350, 990, pose="hold", item="blanket", facing="left"), annie(1500, 990, facing="left"), zoom=(1.0, 1.1))),
    B("At the shore, the beach is packed with *people*.",
      S(*lake(extra=[E("rect", x0=-200, y0=900, w=2400, h=300, color="#8a7a5a"), crowd(18, x0=100, x1=1800, y0=930, y1=1080, size=.85, facing="left")]), zoom=(1.15, 1.25), focus=[960, 950])),
    B("Rich and poor. Mothers with babies. Men with bundles. Dogs. *Horses*.",
      S(*lake(extra=[E("rect", x0=-200, y0=900, w=2400, h=300, color="#8a7a5a"), E("horse", x=1400, y=1000, scale=.8), gent(500, 1010, item="bundle", pose="hold"), mom(800, 1010, item="bundle", pose="hold"), P(1050, 1010, dress=True, tunic="#8a6a45", hat="bonnet", facing="left")]), zoom=(1.15, 1.22), focus=[960, 900])),
    B("And the heat keeps pushing them back, until they're standing in the *lake*.",
      S(*lake(extra=[crowd(14, x0=100, x1=1800, y0=1000, y1=1060, size=.85, facing="right"), water_front(950)]), pan=[[-60, 0], [60, 0]], zoom=(1.25, 1.25), focus=[960, 980])),
    B("You walk into the cold water. Up to your knees. Then up to your *waist*.",
      S(*lake(top=640, extra=[you(960, 1000, sc=1.2, item="blanket", pose="hold", anim=[mv("y", 960, 1060)]), water_front(930)]), zoom=(1.0, 1.1), focus=[960, 700])),
    B("It's freezing. But it's the only thing around you that isn't *burning*.",
      S(E("sky", sky="red"), E("firestorm", top=720, h=300), E("sea", top=760, color="#34465a"), E("embers", count=60, seed=36), you(960, 1420, sc=2.4, facing="left", pose="hold", item="blanket", shock=True), water_front(1000), zoom=(1.0, 1.08), focus=[960, 560])),
    B("You turn your back to the fire, like everyone else, and hold the wet coat over Annie's *head*.",
      S(E("sky", sky=["#1a2a40", "#3a4a60"]), E("sea", top=640, color="#2a3a50"), you(960, 1080, sc=1.3, facing="left", item="blanket", pose="hold"), annie(1080, 1080, sc=.8, facing="left"), water_front(960, "#2a3a50"), E("rect", color="#ff6a1a", opacity=.12), zoom=(1.0, 1.1), focus=[960, 700])),
    B("One man who stood on that shore later wrote that the lake was lined with people standing in the water, all with their backs to the storm of *fire*.",
      S(E("rect", color="#1a1410"), E("parchment", x=960, y=544, lines=["\u201cALL WITH THEIR BACKS", "TO THE STORM", {"t": "OF FIRE.\u201d", "red": True}], size=96, lh=150), zoom=(1.0, 1.1))),
    B("Behind you, the North Side burns. House after house. Church after *church*.",
      S(E("sky", sky="red"), E("firestorm", top=700, h=420), E("sea", top=760, color="#34465a"), crowd(10, x0=100, x1=1800, y0=900, y1=960, size=.7, facing="left"), water_front(930), zoom=(1.0, 1.08))),
    B("Hours pass. Your legs go *numb*.",
      S(*lake(top=640, extra=[you(960, 1080, sc=1.3, facing="right", item="blanket", pose="hold", eyesClosed=True), water_front(960)]), label="5:00 AM", zoom=(1.08, 1.0), tint=["#0a1430", .2])),
    B("Every few minutes, you dip the coat again, and pour cold water over Annie's *hair*.",
      S(E("sky", sky="red"), E("sea", top=600, color="#2f4256"), annie(1060, 1130, sc=1.8, eyesClosed=True, facing="left"), you(700, 1220, sc=2.1, facing="right", item="blanket", pose="raise"), E("rect", x0=-200, y0=1010, w=2400, h=300, color="#2f4256", opacity=.9), zoom=(1.0, 1.06), focus=[900, 600])),
    B("Then a cloud of burning sparks sweeps over the beach, and people start to *scream*.",
      S(*lake(extra=[E("embers", count=180, seed=33, dir=1, y0=300, y1=1000), crowd(10, x0=100, x1=1800, y0=1000, y1=1060, size=.85, pose="scared"), water_front(950)]), zoom=(1.2, 1.3), focus=[960, 960], shake=3)),
    B("Your eyes burn. Your throat burns. Every breath tastes like *smoke*.",
      S(E("sky", sky="red"), E("embers", count=90, seed=38), E("smoke", x=700, y=900, scale=1.6), you(960, 1460, sc=2.7, pose="cough", eyesClosed=True), zoom=(1.0, 1.1), focus=[960, 560], tint=["#3a2a20", .15])),
    B("You can't stay here. Annie is shaking. Her lips are turning *blue*.",
      S(E("sky", sky="red"), E("sea", top=500, color="#2a3a50"), annie(960, 1250, sc=2.1, pose="scared", shock=True), E("rect", color="#3a5a9a", opacity=.12), zoom=(1.0, 1.1), focus=[960, 600])),
    B("You remember a place to the north. Lincoln Park. Wide open grass. Almost nothing there to *burn*.",
      S(*chimap(3, you_at=[300, -280], labels=[{"t": "LINCOLN PARK", "x": 230, "y": -370, "color": "#2f6a3a"}]), zoom=(1.0, 1.12), focus=[1100, 300])),
    B("You wade north along the shore, until you see the *trees*.",
      S(*lake(top=780, extra=[E("rect", x0=1250, y0=760, w=900, h=40, color="#2f3a24"), E("tree", x=1500, y=780, seed=3, size=1.6), E("tree", x=1750, y=790, seed=5, size=1.3), you(800, 1000, sc=1.1, pose="walk", item="blanket", anim=[mv("x", 500, 900)]), water_front(950)]), zoom=(1.0, 1.06))),
    B("The park is crowded too. And at its southern end lies the old city *cemetery*.",
      S(*park(extra=[crowd(10, x0=150, x1=1750, y0=960, y1=1060, size=.85)]), zoom=(1.0, 1.08))),
    B("Some of the old graves are open. And *empty*.",
      S(*grave(), zoom=(1.0, 1.14), focus=[960, 800])),
    B("And people are climbing *into* them.",
      S(*park(extra=[P(1220, 1030, tunic="#6a4a5a", pose="crouch", facing="left"), E("open_grave", x=1220, y=1010, w=380), E("rect", x0=900, y0=1030, w=700, h=200, color="#33402a")]), zoom=(1.0, 1.12), focus=[1200, 800])),
    B("Down in a hole, the worst of the heat passes over your *head*.",
      S(E("rect", color="#1e140e"), E("rect", x0=0, y0=0, w=1920, h=260, color="#a02a28"), E("embers", count=60, seed=44, y0=0, y1=260), you(960, 1300, sc=2.0, pose="crouch", item="blanket"), zoom=(1.0, 1.08))),
    B("So you climb down into an empty grave, and pull Annie in after *you*.",
      S(*grave(extra=[you(860, 1120, sc=1.2, pose="crouch", facing="right"), annie(1060, 1060, sc=.8, pose="scared", facing="left")]), zoom=(1.0, 1.12), focus=[960, 800])),
    B("Above you, the sky is red. Sparks rain down like *snow*.",
      S(E("sky", sky="red"), E("embers", count=200, seed=55, dir=-1), E("cloud", x=600, y=300, w=600, color="#2a1010", opacity=.6), zoom=(1.0, 1.15))),
    B("The roar gets closer. And *closer*.",
      S(*grave(burning=True, extra=[you(960, 1120, sc=1.2, pose="crouch", shock=True)]), zoom=(1.0, 1.16), focus=[960, 700], shake=3)),
    B("Annie whispers. Are we dead *now*?",
      S(E("rect", color="#1e140e"), annie(960, 1310, sc=2.4, shock=True), E("rect", color="#ff6a1a", opacity=.08), zoom=(1.0, 1.1), focus=[960, 560])),
    B("And then the trees at the edge of the park catch *fire*.",
      S(*park(trees_burning=True, extra=[E("embers", count=100, seed=61)]), overlay="THE TREES CATCH FIRE.", overlayAt=.5, zoom=(1.0, 1.12), shake=3)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("You press Annie against the dirt wall, and cover her with the wet *coat*.",
      S(E("rect", color="#2a1c14"), E("rect", x0=0, y0=0, w=1920, h=220, color="#a02a28"), you(1000, 1350, sc=2.2, pose="crouch", item="blanket", facing="left"), annie(700, 1250, sc=1.4, eyesClosed=True), zoom=(1.0, 1.08))),
    B("The fire screams past above the grave. For one long minute, the air is too hot to *breathe*.",
      S(*grave(burning=True, extra=[E("rect", color="#ff4a1a", opacity=.25)]), zoom=(1.0, 1.14), focus=[960, 700], shake=5)),
    B("Then, slowly, it moves *on*.",
      S(*grave(extra=[E("smoke", x=600, y=700), E("smoke", x=1400, y=650)]), zoom=(1.12, 1.0))),
    B("The open grass doesn't burn like the city did. The park *holds*.",
      S(*park("dusk", extra=[E("smoke", x=400, y=820), crowd(8, x0=150, x1=1750, y0=970, y1=1060, size=.85)]), zoom=(1.0, 1.08))),
    B("You stay in that grave all night. And most of the next *day*.",
      S(*grave(sky="overcast", extra=[you(860, 1120, sc=1.2, pose="crouch", eyesClosed=True), annie(1040, 1060, sc=.8, eyesClosed=True, pose="sit")]), label="MONDAY, OCTOBER 9", zoom=(1.0, 1.1), focus=[960, 800])),
    B("Monday evening, something cold touches your *face*.",
      S(E("sky", sky="storm"), E("rect", color="#0a1020", opacity=.3), *[E("rect", x0=80 + i * 137, y0=(i * 211) % 500, w=4, h=80, color="#cfd6dc", opacity=.6) for i in range(14)], you(960, 1460, sc=2.7, eyesClosed=True, smile=True), zoom=(1.0, 1.1), focus=[960, 560])),
    B("Late that night, rain begins to fall. By then, the fire has almost burned *itself* out.",
      S(E("sky", sky="storm"), *[E("rect", x0=60 + i * 97, y0=(i * 137) % 600, w=4, h=90, color="#cfd6dc", opacity=.5, anim=[mv("y0", (i * 137) % 600, (i * 137) % 600 + 400)], animProps=["y0"]) for i in range(20)], E("ruins", x=960, y=960, seed=5, smoke=True), overlay="RAIN.", overlayAt=.2, zoom=(1.0, 1.08))),
    B("In the morning, you carry Annie back to the shore. And suddenly she lets go of your *hand*.",
      S(E("sky", sky="overcast"), E("sea", top=720, color="#5a7a90"), E("rect", x0=-200, y0=880, w=2400, h=400, color="#8a7a5a"), you(700, 1000, smile=True), annie(1000, 1000, pose="run", anim=[mv("x", 850, 1250)]), label="TUESDAY, OCTOBER 10", zoom=(1.0, 1.08))),
    B("She runs straight into the arms of a woman in a soaked gray dress. Her *mother*.",
      S(E("sky", sky="overcast"), E("sea", top=720, color="#5a7a90"), E("rect", x0=-200, y0=880, w=2400, h=400, color="#8a7a5a"), mom(1050, 1000, pose="cheer", smile=True, facing="left"), annie(880, 1000, pose="cheer", smile=True), zoom=(1.0, 1.12), focus=[960, 760])),
    B("She spent the whole night in the lake, *too*.",
      S(E("sky", sky="red"), E("firestorm", top=700, h=260), E("sea", top=760, color="#34465a"), mom(960, 1080, sc=1.3, facing="left", pose="scared"), water_front(960), label="THE NIGHT BEFORE", zoom=(1.0, 1.08), focus=[960, 700])),
    B("She hugs you so hard you can't *breathe*.",
      S(E("sky", sky="overcast"), E("sea", top=720, color="#5a7a90"), mom(1000, 1500, sc=2.4, pose="cheer", smile=True, facing="left", eyesClosed=True), you(760, 1560, sc=2.5, smile=True, shock=True), zoom=(1.0, 1.06), focus=[900, 560])),
    B("Then you walk back into the city. What's *left* of it.",
      S(*ruins_scene(extra=[you(600, 990, pose="walk", anim=[mv("x", 400, 800)])]), zoom=(1.0, 1.06))),
    B("Chimneys. Broken walls. Smoke. As far as you can *see*.",
      S(*ruins_scene(seed=23), pan=[[120, 0], [-120, 0]], zoom=(1.12, 1.12))),
    B("About seventeen thousand five hundred buildings are gone. More than three square miles of the *city*.",
      S(*chimap(4, labels=[{"t": "17,500 BUILDINGS", "x": 140, "y": 380, "size": 60, "color": "#a52a2a"}]), zoom=(1.0, 1.08))),
    B("Up to three hundred people are dead. And nearly one hundred thousand have no home *left*.",
      S(*ruins_scene("overcast", seed=29, extra=[crowd(9, x0=200, x1=1700, y0=990, y1=1070, size=.9, item="bundle", itemShare=.5)]), zoom=(1.0, 1.08))),
    B("Your bakery. Your little room. All *ash*.",
      S(*ruins_scene(seed=31, extra=[E("parchment", x=1450, y=920, lines=["BAKERY"], w=420, h=150, size=80, tilt=14, scale=.9), you(800, 1460, sc=2.7)]), zoom=(1.0, 1.08), focus=[960, 560])),
    B("Money and food pour in from cities all over the country, and even from *London*.",
      S(E("sky", sky="day"), E("ground", color="#6a6058", sidewalk=False), E("ruins", x=960, y=900, seed=49), E("cart", x=700, y=1000), E("cart", x=1250, y=1010, moving=True), crowd(7, x0=200, x1=1700, y0=990, y1=1060, size=.85, item="bowl", itemShare=.6, smile=True), zoom=(1.0, 1.08))),
    B("But on the North Side, one thing is still *standing*.",
      S(E("sky", sky="overcast"), E("ground", color="#4a4440", sidewalk=False), E("ruins", x=960, y=920, seed=37, smoke=True), E("water_tower", x=960, y=960, scale=.85), zoom=(1.0, 1.12), focus=[960, 500])),
    B("The stone water tower. The only public building in the burned zone that *survived*.",
      S(E("sky", sky="dawn"), E("ground", color="#4a4440", sidewalk=False), E("ruins", x=960, y=920, seed=41), E("water_tower", x=960, y=980, scale=1.0), you(1350, 1000, sc=1.0, facing="left"), overlay="IT SURVIVED.", overlayAt=.6, zoom=(1.0, 1.08))),
    B("It's still standing in Chicago *today*.",
      S(E("sky", sky="day"), E("cloud", x=400, y=200, w=300), E("skyline", seed=3, color="#7a8494", minH=400, maxH=800, base=920), E("ground", color="#5a5b62"), E("water_tower", x=960, y=960, scale=.8), label="TODAY", zoom=(1.0, 1.1), focus=[960, 500])),
    B("Within days, the newspapers have someone to blame. A cow, they say, kicked over a lantern in the O'Leary *barn*.",
      S(E("sky", sky="night"), E("field", color="#2a2620", seed=8), E("barn", x=1300, y=905, scale=.8), E("cow", x=760, y=960, scale=.85), E("lantern", x=1000, y=960, scale=1.4, tipped=True), zoom=(1.0, 1.1))),
    B("But in eighteen ninety-three, the reporter who wrote that story, Michael Ahern, admitted he made it *up*.",
      S(E("rect", color="#1a1410"), E("parchment", x=960, y=544, lines=["THE COW STORY?", {"t": "MADE UP.", "red": True}, "\u2014 THE REPORTER, 1893"], size=100, lh=160), zoom=(1.0, 1.1))),
    B("In nineteen ninety-seven, the Chicago city council officially cleared Mrs. O'Leary and her *cow*.",
      S(E("sky", sky="day"), E("sun", x=1600, y=200, r=60), E("field", color="#8aa35a", seed=4), E("cow", x=960, y=960, scale=.9), label="1997", overlay="NOT GUILTY.", overlayAt=.6, zoom=(1.0, 1.1), focus=[960, 700])),
    B("To this day, nobody knows exactly how the fire *started*.",
      S(E("sky", sky="night"), E("stars", seed=31), E("field", color="#2a2620", seed=2), E("barn", x=960, y=905, scale=.9), overlay="?", overlayAt=.5, zoom=(1.0, 1.12), focus=[960, 600])),
    B("And here's the strangest part. That same night, a much deadlier fire swept through the forests around Peshtigo, *Wisconsin*.",
      S(E("sky", sky="red"), E("firestorm", top=900, h=420, ground="#1d1418"), *[E("tree", x=100 + i * 190, y=900, seed=60 + i, size=1.2 + (i % 3) * .3, dead=True) for i in range(10)], E("embers", count=120, seed=71), label="PESHTIGO, WISCONSIN", zoom=(1.0, 1.1))),
    B("It killed more than twelve hundred people. It's the deadliest wildfire in American *history*.",
      S(E("rect", color="#1a1410"), E("parchment", x=960, y=544, lines=["PESHTIGO FIRE", "OCTOBER 8, 1871", {"t": "1,200+ DEAD", "red": True}], size=100, lh=160), zoom=(1.0, 1.1))),
    B("And almost nobody has ever heard of *it*.",
      S(E("sky", sky="dusk"), *[E("tree", x=100 + i * 190, y=900, seed=60 + i, size=1.2 + (i % 3) * .3, dead=True) for i in range(10)], E("field", color="#3a3028", seed=6), E("smoke", x=900, y=880), zoom=(1.08, 1.0), tint=["#000", .2])),
    B("As for Chicago, the first load of new lumber arrived on the same day the last fire went *out*.",
      S(E("sky", sky="day"), E("cloud", x=600, y=200, w=320), E("ground", color="#6a6058", sidewalk=False), E("ruins", x=960, y=900, seed=45), E("cart", x=960, y=1000, load=False), *[E("rect", x0=780, y0=820 - i * 18, w=330, h=16, color="#c9a36a") for i in range(4)], P(1250, 1010, hat="cap", tunic="#6a4a3a", smile=True, facing="left", pose="point"), zoom=(1.0, 1.08))),
    B("You survived because you kept your hands free, you found water, and you went where there was nothing left to *burn*.",
      S(E("sky", sky="sunset"), E("sea", top=760, color="#5a6a90"), E("rect", x0=-200, y0=900, w=2400, h=400, color="#8a7a5a"), you(760, 1000, smile=True, facing="right"), annie(960, 1000, smile=True, facing="left"), mom(1140, 1000, smile=True, facing="left"), E("sun", x=1650, y=640, r=70, rays=False), zoom=(1.0, 1.08))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(E("sky", sky="day"), E("cloud", x=400, y=200, w=300), E("skyline", seed=3, color="#7a8494", minH=400, maxH=800, base=920), E("ground", color="#5a5b62"), E("water_tower", x=960, y=960, scale=.8), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "Could You Survive the Great Chicago Fire of 1871? | Could You Survive",
    "description": "It's October 8, 1871. A fire starts in a small barn on Chicago's West Side, and everyone says the river will stop it. It doesn't. By morning the courthouse bell has crashed down, the waterworks is on fire and the pipes are dry. You have one night, a lost little girl, and three choices that decide whether you live. A fictional survivor in a real disaster. Every fact in this story is real.\n\nWould YOU have run north, or into the lake? Tell me in the comments 👇\n\nCould You Survive: you, inside a real historical disaster, minute by minute. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["could you survive", "great chicago fire", "chicago fire 1871", "animated story", "what would you do", "history story", "survival story", "mrs oleary cow", "peshtigo fire", "whatdoyoudonow"],
    "thumb": {"part": 3, "beat": 0, "t": 0.6, "text": "THE WHOLE CITY BURNED"},
}
youtube["thumb"]["beat"] = next(i for i, b in enumerate(P3) if b["text"].startswith("It's freezing"))

ep = {"episode": 2, "title": "The Night Chicago Burned",
      "series": {"name": "COULD YOU SURVIVE", "label": "CHICAGO 1871", "file": "Story_002_The_Night_Chicago_Burned",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "COULD YOU SURVIVE"},
      "youtube": youtube,
      "summary": "Sunday 8 October 1871: a fire starts around 8:30 PM in a barn behind the O'Leary cottage on DeKoven Street (West Side). You live downtown; neighbours say the river will stop it. Dry city (one inch of rain since July 4), southwest wind, 185 firefighters and 17 steam engines. 11:30 PM it jumps the South Branch. You leave everything, keep your hands free, find a lost girl, Annie. 2:30 AM the courthouse bell crashes down. You cross to the North Side; a fire whirl carries burning debris over the main branch; the waterworks roof catches (~3 AM) and the pipes run dry. You soak your coat and stand in Lake Michigan with your back to the fire, then move north to Lincoln Park and hide in an empty grave in the old cemetery. Rain late Monday night. Tuesday: Annie finds her mother; ~17,500 buildings gone, up to 300 dead, nearly 100,000 homeless; the 1869 water tower survived and still stands. The cow story was made up (reporter Michael Ahern, 1893; council cleared Mrs. O'Leary in 1997). Same night: Peshtigo fire, deadliest wildfire in US history.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
