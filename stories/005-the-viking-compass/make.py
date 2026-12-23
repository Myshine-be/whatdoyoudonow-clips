"""Story 005 — Reborn as Nobody: "The Viking Compass" (Norway → Iceland, around 870). Generates episode.json next to this file."""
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
KOL = dict(tunic="#7a6f5e", hair="#4a3324", legs="#4a3f34", belt="#3a2a20")
KOL_FREE = dict(tunic="#2f5f7a", hair="#4a3324", legs="#3a3a42", belt="#c9a03a", cape="#7a3a2a", beard=True)
ASA = dict(dress=True, hat="scarf", capColor="#8a8a8a", tunic="#6a5f52")
BJORN = dict(tunic="#8a3a2a", hair="#c9773a", beard=True, beardColor="#c9773a", cape="#2f4f8a", legs="#3a3a42", belt="#c9a03a")
GRIM = dict(tunic="#2f4a3a", hair="#3a2c24", beard=True, beardColor="#4a3a30", legs="#2a2a2a", angry=True)
SIGRID = dict(dress=True, longHair=True, hair="#e0c27a", tunic="#3f6fa0")
MODERN = dict(tunic="#e8763a", legs="#2f3a52", hat="beanie", capColor="#2f6fa0", hair="#4a3324")
def P(x, y=1000, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1000, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
kol, kolf, asa, bjorn, grim, sigrid, modern = map(_c, (KOL, KOL_FREE, ASA, BJORN, GRIM, SIGRID, MODERN))
def close(fn, x=960, **kw): return fn(x, 1480, 2.75, **kw)

# ---------- backgrounds ----------
def lh(extra=(), **kw): return [E("longhouse_in", **kw)] + list(extra)
def farm(sky="overcast", night=0, snow=True, x=760, extra=(), lit=False, shore=880):
    els = [E("sky", sky=sky)]
    if night: els += [E("stars", seed=3), E("moon", x=1600, y=150, r=44)]
    els += [E("fjord", top=700, snow=snow, night=night, shore=shore), E("longhouse", x=x, y=950, scale=.75, snow=False, turf="#5f7a3a" if not night else "#2a3420", night=bool(night), smoke=True, lit=lit)]
    return els + list(extra)
def sea(sky="day", top=600, color="#3f6b86", extra=(), fog=0, sun=False):
    els = [E("sky", sky=sky)]
    if sun: els.append(E("sun", x=1500, y=200, r=60))
    els += [E("sea", top=top, color=color)] + list(extra)
    if fog: els.append(E("fog", density=fog, seed=top))
    return els
def deck(sky="day", fog=0, storm=False, night=False, extra=(), mastX=1560, sea_color="#3f6b86", front=(), sun=False):
    els = [E("sky", sky=sky)]
    if sun: els.append(E("sun", x=400, y=160, r=56))
    els += [E("sea", top=560, color=sea_color)]
    if fog: els.append(E("fog", density=fog * .8, seed=11))
    els += [E("deck", rail=760, storm=storm, night=night, mastX=mastX, wet=storm)]
    if fog: els.append(E("fog", density=fog * .3, seed=17))
    return els + list(extra) + list(front)
def bowl(a, b, bg="#2a2018", sea_=False, label=None, t0=0, t1=1):
    kw = {"label": label} if label else {}
    return [E("rect", color=bg), E("compass_bowl", x=960, y=544, scale=.95, angle=a, sea=sea_, animProps=["angle"], anim=[mv("angle", a, b, t0, t1)], **kw)]
def chart(route=0, wrong=0, ship=None, anim=None, extra_labels=()):
    labels = [{"t": "NORWAY", "x": 590, "y": 250}, {"t": "ICELAND", "x": -450, "y": -150}] + list(extra_labels)
    el = E("north_map", x=960, y=544, scale=1.05, route=route, wrong=wrong, labels=labels, **({"ship": ship} if ship else {}))
    if anim: el["animProps"] = [a["prop"] for a in anim]; el["anim"] = anim
    return [E("rect", color="#14100c"), el]
def coast(sky="dawn", night=0, beach=920, extra=()):
    els = [E("sky", sky=sky)]
    if night: els += [E("stars", seed=9)]
    return els + [E("ice_coast", top=640, beach=beach, night=night)] + list(extra)
def firelit(extra=(), fx=300, bg="#24170f"): return [E("rect", color=bg), E("fire", x=fx, y=1080, size=1.3)] + list(extra) + [E("rect", color="#ff9a3a", opacity=.07)]
def parchment(lines, size=110, lh_=160, bg="#14100c"): return [E("rect", color=bg), E("parchment", x=960, y=544, lines=lines, size=size, lh=lh_)]
def crowd(n=8, **kw): return E("crowd", count=n, y0=kw.pop("y0", 980), y1=kw.pop("y1", 1060), size=kw.pop("size", .85), **kw)

L1 = "NORWAY · AROUND 870"

# ===================== CHAPTER 1 =====================
P1 = [
    B("You just woke up as a Viking's slave. And you're the only person alive who knows how to make a *compass*.",
      S(*deck("overcast", fog=.6, extra=[grim(1450, 1010, sc=1.3, facing="left", item="axe", pose="hold"), close(kol, x=760, item="cup", pose="hold", shock=True)]), overlay="THE ONLY ONE.", overlayAt=.55, zoom=(1.0, 1.1), focus=[960, 560], shake=1)),
    B("One second ago, you were on a boat tour in Norway, leaning over the rail for the perfect *photo*.",
      S(E("sky", sky="day"), E("fjord", top=720, water="#4d7f9a"), E("rect", x0=-300, y0=820, w=2520, h=24, color="#e8ecef"), E("rect", x0=-300, y0=844, w=2520, h=400, color="#f4f6f8"),
        *[E("rect", x0=x, y0=700, w=12, h=130, color="#c9ced2") for x in range(-100, 2100, 220)], E("rect", x0=-300, y0=696, w=2520, h=14, color="#c9ced2"),
        modern(900, 980, sc=1.3, item="phone", pose="raise", smile=True), zoom=(1.0, 1.08))),
    B("The boat rolls. Your foot slips. And the water is so cold it feels like *fire*.",
      S(E("rect", color="#0f3346"), E("rect", y0=0, h=120, color="#4d7f9a"), modern(960, 700, sc=1.3, pose="scared", rot=-30, anim=[mv("y", 500, 900)]),
        *[E("rect", x0=900 + i * 40, y0=0, w=18, h=18, rx=9, color="#a8cde0", anim=[mv("y", 600 - i * 50, 150 - i * 60)]) for i in range(4)], overlay="COLD.", overlayAt=.5, zoom=(1.0, 1.1), shake=3)),
    B("Then… *nothing*.",
      S(E("rect", color="#000000"), overlay="NOTHING.", overlayAt=.3, zoom=(1.0, 1.0))),
    B("You wake up coughing. Smoke stings your eyes. You're lying on a dirt floor, next to a *fire*.",
      S(*lh(dark=.35, shields=False, extra=[kol(560, 1040, sc=1.1, pose="lie", eyesClosed=True)]), label=L1, zoom=(1.0, 1.14), focus=[700, 860])),
    B("An old woman in a gray headscarf pokes you with her foot. Up, Kol. The water won't carry *itself*.",
      S(*lh(hearthX=1300, loom=True, loomX=300, extra=[kol(760, 1040, pose="sit"), asa(1050, 1040, sc=1.1, facing="left", pose="point", angry=True)]), zoom=(1.0, 1.08))),
    B("Kol. That's your name now. And around here, Kol isn't really a person. He's a *thrall*.",
      S(*firelit([close(kol, shock=True)]), overlay="THRALL.", overlayAt=.7, zoom=(1.0, 1.1), focus=[960, 520])),
    B("A thrall is a slave. You can be bought. You can be sold. Like a *cow*.",
      S(*farm("overcast", x=1400, extra=[E("cow", x=520, y=990, scale=.9), kol(900, 1010, item="bucket", pose="walk", anim=[mv("x", 840, 1000)])]), zoom=(1.0, 1.08))),
    B("Outside, snow covers everything. Steep mountains drop straight into black *water*.",
      S(E("sky", sky="overcast"), E("cloud", x=500, y=140, w=360, opacity=.6), E("fjord", top=760, snow=True, seed=8), pan=[[160, 0], [-160, 0]], zoom=(1.14, 1.14))),
    B("A long house with a roof made of grass, and smoke rising through a hole in the *top*.",
      S(*farm("day", x=960, extra=[]), zoom=(1.12, 1.0), focus=[960, 760])),
    B("And under a wooden shelter by the shore, a ship. A *Viking* ship.",
      S(E("sky", sky="overcast"), E("fjord", top=700, snow=True, shore=900, seed=12), E("knarr", x=960, y=930, scale=.8, sailUp=False, dragon=True),
        E("rect", x0=380, y0=430, w=1160, h=40, color="#5b3c26"), E("rect", x0=400, y0=470, w=30, h=460, color="#5b3c26"), E("rect", x0=1490, y0=470, w=30, h=460, color="#5b3c26"), zoom=(1.0, 1.1))),
    B("At night, around the fire, you hear the men talk about an island far to the *west*.",
      S(*lh(hearthX=960, extra=[P(520, 1040, tunic="#5a6a7a", beard=True, pose="sit"), P(1360, 1040, tunic="#7a4a3a", beard=True, hair="#b9a37a", pose="sit", facing="left"), kol(1720, 1000, sc=1.0, facing="left", pose="crouch")]), zoom=(1.0, 1.08))),
    B("They call it *Iceland*. And people have only just started to settle *there*.",
      S(*chart(), zoom=(1.0, 1.1), focus=[500, 380])),
    B("Your stomach drops. You know this. It's the Viking Age. Around the year eight hundred and *seventy*.",
      S(*parchment(["THE VIKING AGE", {"t": "AROUND 870 AD", "red": True}]), zoom=(1.0, 1.12))),
    B("Then your master stands up by the fire. Bjorn the Red. Big, loud, with a beard like a *fox*.",
      S(*lh(hearthX=700, loom=True, extra=[bjorn(1100, 1040, sc=1.35, pose="raise"), crowd(6, x0=200, x1=700, seed=5, pose="sit", facing="right")]), zoom=(1.0, 1.1), focus=[1100, 640])),
    B("In spring, he says, we sell the farm. We sail west. Free land, for everyone brave enough to take *it*.",
      S(*firelit([close(bjorn, shout=True, pose="point")], fx=1650), zoom=(1.0, 1.1), focus=[960, 520])),
    B("The free men cheer. The thralls don't. Because thralls carry everything, and they don't get *land*.",
      S(*lh(hearthX=1250, extra=[crowd(7, x0=150, x1=900, seed=9, pose="cheer", smile=True), kol(1500, 1040, facing="left"), asa(1700, 1040, sc=1.0, facing="left")]), zoom=(1.0, 1.08))),
    B("Next to Bjorn sits his steersman. Grim. Dark beard. Cold *eyes*.",
      S(*firelit([close(grim, x=1060)], fx=350), zoom=(1.0, 1.1), focus=[1060, 520])),
    B("Grim finds the way with the sun, the stars and the birds. He has never been *lost*.",
      S(*sea("day", sun=True, extra=[E("raven", x=500, y=300, scale=1.5), E("knarr", x=1100, y=760, scale=.8, crew=6, crewSeed=3)]), zoom=(1.0, 1.08))),
    B("But you know something about the sea between Norway and Iceland. *Fog*.",
      S(*sea("overcast", top=560, color="#5a7484", extra=[E("knarr", x=900, y=740, scale=.7, crew=5)], fog=.75), overlay="FOG.", overlayAt=.6, zoom=(1.0, 1.1))),
    B("Fog that can last for days. No sun. No stars. Nothing to steer *by*.",
      S(*sea("storm", top=520, color="#4a5e6a", extra=[E("knarr", x=1250, y=700, scale=.45, crew=4, opacity=.7)], fog=1), zoom=(1.1, 1.0))),
    B("You have no phone. No map. No *GPS*.",
      S(*lh(dark=.4, shields=False, extra=[close(kol, pose="hold")]), zoom=(1.0, 1.08), focus=[960, 560])),
    B("Then, one evening, you see Bjorn's little son playing with a black *stone*.",
      S(*lh(hearthX=1300, loom=True, loomX=500, extra=[P(860, 1040, sc=.75, tunic="#3f6fa0", hair="#c9773a", item="stone", pose="hold", smile=True), kol(1600, 1040, sc=1.1, facing="left")]), zoom=(1.0, 1.1), focus=[900, 760])),
    B("He holds it near his mother's sewing needles. And the needles *jump* to it.",
      S(E("rect", color="#3a2c20"), E("lodestone", x=960, y=620, needles=4), zoom=(1.0, 1.15))),
    B("Your heart is pounding. Because that's not magic. That's a *magnet*.",
      S(*lh(dark=.45, shields=False, extra=[close(kol, shock=True)]), overlay="A MAGNET.", overlayAt=.55, zoom=(1.0, 1.14), focus=[960, 520])),
    B("That night, you steal one needle. You stroke it along the stone. Same direction. Again and *again*.",
      S(E("rect", color="#241a12"), E("lodestone", x=960, y=640, needles=1, stroke=0, animProps=["stroke"], anim=[mv("stroke", 0, 1, 0, .45), mv("stroke", 0, 1, .5, .95)]), zoom=(1.0, 1.06), tint=["#000", .2])),
    B("You lay it on a wood chip, in a bowl of *water*.",
      S(*bowl(80, 70), zoom=(1.12, 1.0))),
    B("The needle turns. Slowly. And it stops. Pointing *north*.",
      S(*bowl(70, 0, t1=.8, label="NORTH"), zoom=(1.0, 1.06))),
    B("You spin the bowl. It turns back. Every single *time*.",
      S(*bowl(-140, 0, bg="#1d140e"), zoom=(1.06, 1.12))),
    B("Then a voice behind you. What is *that*, thrall?",
      S(*lh(dark=.5, hearthX=1500, extra=[kol(560, 1040, pose="crouch", shock=True), grim(1150, 1040, sc=1.4, facing="left", pose="point")]), zoom=(1.0, 1.1), shake=2)),
    B("Grim grabs your wrist. Thralls who play with magic, he says, end up in the *fjord*.",
      S(E("sky", sky="darknight"), E("stars", seed=13), E("fjord", top=720, snow=True, night=.85, shore=880), grim(1050, 1480, sc=2.75, facing="left"), zoom=(1.0, 1.12), focus=[1000, 520])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("Grim drags you across the snow, straight to Bjorn's high *seat*.",
      S(*lh(hearthX=500, extra=[bjorn(1500, 1040, sc=1.3, pose="sit", facing="left"), kol(800, 1040, pose="walk", anim=[mv("x", 600, 900)]), grim(1000, 1040, sc=1.25, pose="walk", anim=[mv("x", 800, 1100)])]), zoom=(1.0, 1.08))),
    B("He says you stole iron. He says you talk to *spirits*.",
      S(*lh(hearthX=1400, loom=True, loomX=300, extra=[grim(800, 1040, sc=1.3, pose="point", shout=True), kol(1150, 1040, facing="left", pose="scared")]), zoom=(1.0, 1.1), focus=[960, 640])),
    B("The whole hall goes quiet. Nobody here would ever take a thrall's word over *Grim's*.",
      S(*lh(dark=.25, hearthX=960, extra=[crowd(9, x0=150, x1=1750, seed=21, facing="right")]), zoom=(1.08, 1.0))),
    B("Bjorn looks at you for a long time. Then he says one word. *Show*.",
      S(*firelit([close(bjorn, facing="left")], fx=1600), overlay="SHOW.", overlayAt=.7, zoom=(1.0, 1.1), focus=[960, 520])),
    B("Your hands are shaking. You put the bowl on the floor, and lay down the *needle*.",
      S(*lh(hearthX=1500, extra=[kol(900, 1040, pose="kneel", item="bowl"), bjorn(1250, 1040, sc=1.3, facing="left")]), zoom=(1.0, 1.12), focus=[1000, 760])),
    B("It turns. And it stops. Pointing at the wall, toward the *north*.",
      S(*bowl(120, 0, bg="#3a2a1e"), zoom=(1.0, 1.08))),
    B("Bjorn turns the bowl. Again. And again. The needle comes back every *time*.",
      S(*bowl(-90, 0, bg="#2a1e16", t1=.7), zoom=(1.08, 1.0))),
    B("He carries the bowl outside, under the night sky, and looks up at the one star that never *moves*.",
      S(E("sky", sky="night"), E("stars", seed=31, count=180), E("fjord", top=760, snow=True, night=.75, shore=900, seed=4), bjorn(800, 1010, sc=1.2, item="bowl", pose="hold", facing="right"), kol(1150, 1010, sc=1.1, facing="left"),
        E("rect", x0=1490, y0=140, w=24, h=24, rx=12, color="#fff6c8", loop={"pulse": .2}), E("rect", x0=1462, y0=112, w=80, h=80, rx=40, color="#fff6c8", opacity=.18), zoom=(1.0, 1.08))),
    B("The needle points right at *it*.",
      S(*bowl(14, 0, bg="#0c1220", label="NORTH STAR"), zoom=(1.0, 1.1))),
    B("A needle that knows where north is, Bjorn says quietly. Even in *fog*?",
      S(E("sky", sky="night"), E("stars", seed=33), E("fjord", top=760, snow=True, night=.8, shore=900, seed=6), close(bjorn, x=900, facing="right"), zoom=(1.0, 1.1), focus=[900, 520])),
    B("Even in fog, you say. Even at *night*.",
      S(E("sky", sky="darknight"), E("stars", seed=35, count=200), E("moon", x=500, y=200, r=40), close(kol, x=1000, facing="left"), zoom=(1.0, 1.1), focus=[1000, 520])),
    B("Grim spits in the snow. A slave's trick. I don't need a *needle*.",
      S(*farm("night", night=.8, x=1450, lit=True, extra=[grim(800, 1010, sc=1.3, facing="right", pose="point")]), zoom=(1.0, 1.1), focus=[900, 640])),
    B("Bjorn just smiles. Then you'll both sail on my ship. And we'll see who is *right*.",
      S(E("sky", sky="night"), E("stars", seed=37), E("field", color="#2a2e36"), E("longhouse", x=960, y=900, scale=1.15, night=True, lit=True, snow=True, door="open"), bjorn(560, 1010, sc=1.3, smile=True, facing="right"), grim(1250, 1010, sc=1.2, facing="left"), kol(1550, 1010, sc=1.1, facing="left"), zoom=(1.0, 1.06))),
    B("In spring, the ice melts. And the ship is loaded with everything the family *owns*.",
      S(E("sky", sky="day"), E("cloud", x=600, y=160, w=320, opacity=.7), E("fjord", top=700, shore=900, seed=14), E("knarr", x=1150, y=900, scale=.75, sailUp=False, cargo=True),
        kol(420, 1010, item="sack", pose="walk", anim=[mv("x", 300, 560)]), E("viking_gear", kind="barrel", x=700, y=1000), label="SPRING", zoom=(1.0, 1.06))),
    B("Sheep. Cows. Barrels of water. Seeds. Tools. And people, packed in between *them*.",
      S(*deck("day", extra=[E("viking_gear", kind="sheep", x=380, y=1000), E("viking_gear", kind="barrel", x=700, y=990), E("viking_gear", kind="chest", x=1250, y=1000), crowd(5, x0=850, x1=1150, seed=41, size=.9, y0=990, y1=1040)]), zoom=(1.0, 1.06))),
    B("Bjorn's daughter Sigrid sits down beside you. She's the only one who never calls you *thrall*.",
      S(*deck("day", mastX=300, extra=[kol(820, 1010, pose="sit"), sigrid(1120, 1010, sc=1.1, pose="sit", facing="left", smile=True)]), zoom=(1.0, 1.12), focus=[960, 700])),
    B("The ship slides out of the fjord, and Norway gets smaller and *smaller*.",
      S(E("sky", sky="day"), E("fjord", top=700, seed=16), E("knarr", x=960, y=800, scale=.8, crew=6, anim=[mv("scale", .8, .35), mv("y", 800, 720)]), zoom=(1.0, 1.04))),
    B("The first days are easy. Blue sky. Grim steers by the sun, and he's *proud*.",
      S(*deck("day", sun=True, mastX=1700, extra=[grim(800, 1010, sc=1.3, item="oar", pose="hold", angry=False, smile=True), kol(1350, 1010, facing="left")]), label="DAY 2", zoom=(1.0, 1.08))),
    B("Then, on the fifth morning, the world turns *grey*.",
      S(E("sky", sky="overcast"), E("sea", top=600, color="#5a7484"), E("knarr", x=960, y=780, scale=.75, crew=6), E("fog", density=0, animProps=["density"], anim=[mv("density", 0, 1, .1, .9)]), label="DAY 5", zoom=(1.0, 1.08))),
    B("Fog. Thick, wet, silent fog. You can't even see the front of your own *ship*.",
      S(*deck("overcast", fog=.85, sea_color="#5a7484", extra=[kol(960, 1010, sc=1.2, shock=True)]), zoom=(1.0, 1.08))),
    B("One day. Two days. Three. No sun. No *stars*.",
      S(*sea("storm", top=540, color="#4a5e6a", extra=[E("knarr", x=700, y=720, scale=.55, crew=4)], fog=.9), label="DAY 8", pan=[[-100, 0], [100, 0]], zoom=(1.1, 1.1))),
    B("Grim steers by feel. The men whisper. And the water barrels are getting *light*.",
      S(*deck("overcast", fog=.6, sea_color="#4f6874", mastX=300, extra=[grim(1450, 1010, sc=1.25, item="oar", pose="hold", facing="left"), crowd(5, x0=500, x1=1100, seed=47, pose="sit", size=.85, y0=990, y1=1030), E("viking_gear", kind="barrel", x=1700, y=1010)]), zoom=(1.0, 1.06))),
    B("In secret, you put your bowl down on the deck. And your blood goes *cold*.",
      S(*bowl(0, 150, bg="#5a5650", sea_=True, t1=.8), zoom=(1.0, 1.1))),
    B("Grim isn't sailing west. For days, he's been turning *south*.",
      S(*chart(route=0, ship=[-120, 240], anim=[mv("wrong", 0, 1, 0, .8)]), zoom=(1.0, 1.06))),
    B("South means open ocean. Nothing but water, until the barrels run *dry*.",
      S(*sea("overcast", top=480, color="#4a6270", fog=.4), overlay="NOTHING.", overlayAt=.5, zoom=(1.12, 1.0))),
    B("You go straight to Bjorn. Grim is taking us the wrong *way*.",
      S(*deck("overcast", fog=.5, mastX=1750, extra=[kol(700, 1010, sc=1.25, pose="point", shout=True), bjorn(1100, 1010, sc=1.3, facing="left")]), zoom=(1.0, 1.1), focus=[900, 640])),
    B("Grim tears the bowl out of your hands. Your needle lies, *thrall*.",
      S(*deck("overcast", fog=.5, mastX=250, extra=[grim(900, 1010, sc=1.3, item="bowl", pose="raise", shout=True), kol(1250, 1010, sc=1.2, facing="left", pose="scared")]), zoom=(1.0, 1.1), shake=3)),
    B("And he throws it over the *side*.",
      S(*sea("overcast", top=640, color="#4a6270", extra=[E("compass_bowl", x=960, y=300, scale=.15, ripple=False, anim=[mv("y", 200, 700, 0, .6, "in"), mv("opacity", 1, 0, .6, .8)])], fog=.35), zoom=(1.0, 1.1), shake=2)),
    B("Your needle sinks into the grey sea. And the fog closes around the *ship*.",
      S(*sea("storm", top=520, color="#3a4e5a", extra=[E("knarr", x=960, y=720, scale=.6, crew=5)], fog=1), overlay="GONE.", overlayAt=.6, zoom=(1.0, 1.12))),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("Everyone is looking at you now. Grim smiles. No needle. No *magic*.",
      S(*deck("overcast", fog=.55, mastX=1700, extra=[crowd(6, x0=150, x1=700, seed=51, facing="right", y0=990, y1=1040), grim(1150, 1010, sc=1.3, smile=True, angry=False, facing="left")]), zoom=(1.0, 1.1), focus=[1000, 640])),
    B("But Grim doesn't know one thing. You never let go of the *stone*.",
      S(E("sky", sky="overcast"), E("sea", top=560, color="#4a6270"), E("fog", density=.5), close(kol, item="stone", pose="hold", smile=True), zoom=(1.0, 1.1), focus=[960, 560])),
    B("It's been in your pocket since the night you made the first *needle*.",
      S(E("rect", color="#2a2a30"), E("lodestone", x=960, y=600, needles=0), zoom=(1.12, 1.0))),
    B("You need a new needle. And Sigrid is already pulling one out of her sewing *bag*.",
      S(*deck("overcast", fog=.4, mastX=300, extra=[sigrid(860, 1010, sc=1.15, item="needle", pose="hold"), kol(1150, 1010, facing="left")]), zoom=(1.0, 1.14), focus=[960, 680])),
    B("Stroke. Stroke. Stroke. Your fingers are freezing, but you don't *stop*.",
      S(E("rect", color="#3a3e44"), E("lodestone", x=960, y=640, needles=0, stroke=0, animProps=["stroke"], anim=[mv("stroke", 0, 1, 0, .3), mv("stroke", 0, 1, .33, .63), mv("stroke", 0, 1, .66, .96)]), E("fog", density=.3), zoom=(1.0, 1.06))),
    B("No bowl now. So you use Bjorn's drinking cup, full of *water*.",
      S(*deck("overcast", fog=.4, mastX=1600, extra=[kol(960, 1010, sc=1.3, item="cup", pose="hold")]), zoom=(1.0, 1.14), focus=[960, 680])),
    B("The ship rolls. The needle wobbles. And then it *settles*.",
      S(*bowl(-60, 0, bg="#4a4844", sea_=True, t1=.85), zoom=(1.0, 1.1))),
    B("Bjorn looks at the cup. Then at Grim. Then he takes the steering oar *himself*.",
      S(*deck("overcast", fog=.4, mastX=250, extra=[bjorn(1200, 1010, sc=1.3, item="oar", pose="hold", facing="left"), grim(700, 1010, sc=1.2, facing="right")]), zoom=(1.0, 1.08))),
    B("Turn the ship, he shouts. *West*.",
      S(*sea("overcast", top=600, color="#4f6874", extra=[E("knarr", x=960, y=780, scale=.75, crew=6, rot=0, anim=[mv("rot", 0, -4)])], fog=.35), overlay="WEST.", overlayAt=.5, zoom=(1.0, 1.08))),
    B("Grim says nothing. But you can feel him watching you. All *night*.",
      S(*deck("night", night=True, mastX=1700, extra=[E("stars", seed=1, count=40), grim(1100, 1480, sc=2.75, facing="left")]), zoom=(1.0, 1.1), focus=[1100, 520])),
    B("Then the storm *hits*.",
      S(*sea("storm", top=520, color="#2f4450", extra=[E("knarr", x=960, y=760, scale=.75, crew=6, storm=True)]), label="NIGHT", overlay="STORM.", overlayAt=.4, zoom=(1.0, 1.1), shake=5)),
    B("In the dark, Grim leans close. Let your little needle save you now, *thrall*.",
      S(E("rect", color="#10141a"), close(grim, x=1000, facing="left", smile=True), E("rect", color="#8ab0d0", opacity=.06), zoom=(1.0, 1.1), focus=[1000, 520], shake=2)),
    B("Waves as high as the sail. Ice cold water pours over the *side*.",
      S(*deck("storm", storm=True, sea_color="#2f4450", mastX=1650, extra=[crowd(6, x0=200, x1=1300, seed=61, pose="scared", y0=990, y1=1040)]), zoom=(1.0, 1.06), shake=6)),
    B("You hold that little cup against your chest, like it's your own *heart*.",
      S(*deck("storm", storm=True, sea_color="#2f4450", mastX=300, extra=[close(kol, item="cup", pose="hold", shock=True)]), zoom=(1.0, 1.08), focus=[960, 560], shake=3)),
    B("And every time lightning flashes, you check the *needle*.",
      S(*bowl(10, 0, bg="#1a1e24", sea_=True), E("rect", color="#ffffff", opacity=0, anim=[mv("opacity", 0, .7, .3, .35), mv("opacity", .7, 0, .35, .5)]), zoom=(1.0, 1.08))),
    B("By morning, the storm is gone. And so is the *fog*.",
      S(*sea("dawn", top=620, color="#4d7590", extra=[E("knarr", x=900, y=790, scale=.75, crew=6)]), label="DAY 11", zoom=(1.12, 1.0))),
    B("Bjorn opens a little wooden cage. If the raven sees land, it will fly toward *it*.",
      S(*deck("dawn", mastX=1700, extra=[bjorn(900, 1010, sc=1.3, pose="raise"), E("raven", x=1000, y=560, scale=1.2, anim=[mv("y", 640, 200), mv("x", 960, 1300)])]), zoom=(1.0, 1.06))),
    B("The raven circles once. Twice. Then it flies straight *ahead*.",
      S(E("sky", sky="dawn"), E("sea", top=760, color="#4d7590"), E("raven", x=600, y=400, scale=1.6, anim=[mv("x", 500, 1500), mv("y", 450, 300)]), zoom=(1.0, 1.04))),
    B("And there, on the edge of the sky… white *mountains*.",
      S(*coast("dawn", beach=False), zoom=(1.0, 1.14), focus=[960, 500])),
    B("Ice. Black sand. A whole new *land*.",
      S(*coast("day", beach=900, extra=[E("knarr", x=1450, y=860, scale=.45, crew=4)]), label="ICELAND", zoom=(1.12, 1.0))),
    B("Only Grim doesn't cheer. He just stares at the cup in your *hands*.",
      S(*deck("day", mastX=300, extra=[grim(1300, 1010, sc=1.3, facing="left"), kol(800, 1010, sc=1.2, item="cup", pose="hold")]), zoom=(1.0, 1.12), focus=[1050, 640])),
    B("The people cheer so loud, the sheep start *screaming*.",
      S(*deck("day", mastX=1700, extra=[crowd(8, x0=150, x1=1400, seed=71, pose="cheer", smile=True, y0=990, y1=1040), E("viking_gear", kind="sheep", x=1550, y=1020)]), zoom=(1.0, 1.08))),
    B("Bjorn grabs your shoulders. You found it, Kol. You *found* it.",
      S(E("sky", sky="day"), E("ice_coast", top=600, beach=880), bjorn(800, 1010, sc=1.4, smile=True, pose="hold"), kol(1120, 1010, sc=1.3, facing="left", smile=True), zoom=(1.0, 1.1))),
    B("For the first time in this life, someone says your name like it really *matters*.",
      S(E("sky", sky="day"), E("cloud", x=500, y=200, w=320, opacity=.7), E("sea", top=760, color="#3f6b86"), close(kol, smile=True), zoom=(1.0, 1.1), focus=[960, 520])),
    B("That night, they build a fire on the black *beach*.",
      S(*coast("night", night=.8, beach=880, extra=[E("fire", x=960, y=980, size=1.2), crowd(6, x0=500, x1=1450, seed=77, size=.8, y0=990, y1=1040)]), zoom=(1.0, 1.08))),
    B("And Bjorn says something that makes your chest go tight. That needle is worth more than *gold*.",
      S(E("sky", sky="darknight"), E("stars", seed=19), E("ice_coast", top=640, beach=860, night=.85), E("fire", x=1350, y=1000, size=1.1), close(bjorn, x=860, facing="right"), zoom=(1.0, 1.1), focus=[860, 520])),
    B("Nobody will ever take it from me. And nobody will ever take *you*.",
      S(*firelit([close(bjorn, x=1060, facing="left", smile=True)], fx=450), zoom=(1.0, 1.12), focus=[1060, 520])),
    B("You understand. You're not going to be free. You're going to be his *treasure*.",
      S(E("rect", color="#0c0a08"), close(kol, shock=True), E("rect", color="#ff9a3a", opacity=.08), overlay="HIS TREASURE.", overlayAt=.65, zoom=(1.0, 1.12), focus=[960, 520])),
    B("And in the dark, someone else is listening. *Grim*.",
      S(E("sky", sky="darknight"), E("stars", seed=23), E("ice_coast", top=640, beach=860, night=.9), grim(1300, 1010, sc=1.3, facing="left", pose="crouch"), E("rect", color="#000", opacity=.25), zoom=(1.0, 1.14), focus=[1300, 700])),
    B("Hours later, you wake up. There's a knife at your *throat*.",
      S(E("rect", color="#08080c"), close(kol, shock=True, pose="scared"), E("person", x=1600, y=1480, scale=2.75, facing="left", item="knife", pose="point", **{k: v for k, v in GRIM.items()}), overlay="DON'T MOVE.", overlayAt=.5, zoom=(1.0, 1.12), focus=[1200, 520], shake=2)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("Give me the needle, Grim whispers. And the *stone*.",
      S(E("rect", color="#0c0a0a"), close(grim, x=900, item="knife", pose="point"), E("rect", color="#ff9a3a", opacity=.06), zoom=(1.0, 1.1), focus=[900, 520])),
    B("You don't fight. You hand him *everything*.",
      S(*coast("night", night=.9, beach=880, extra=[kol(800, 1010, item="stone", pose="hold", facing="right"), grim(1100, 1010, sc=1.25, facing="left", item="knife", pose="hold")]), zoom=(1.0, 1.12), focus=[960, 700])),
    B("He pushes the ship's little boat into the water, and rows away into the *dark*.",
      S(E("sky", sky="darknight"), E("stars", seed=27), E("sea", top=640, color="#1a2a36"), E("knarr", x=1100, y=820, scale=.32, sailUp=False, rowing=True, crew=1, night=True, anim=[mv("x", 900, 1500)]), E("fog", density=.4, color="#4a5260"), zoom=(1.0, 1.08))),
    B("With a magic needle, he thinks, he can go anywhere. He can be a *king*.",
      S(E("rect", color="#14181e"), close(grim, smile=True, angry=False, item="needle", pose="hold"), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Sigrid runs up to you, crying. He took it. He took *everything*.",
      S(*coast("night", night=.8, beach=880, extra=[E("fire", x=400, y=990, size=.8), sigrid(1150, 1010, sc=1.15, facing="left", pose="scared"), kol(850, 1010, facing="right")]), zoom=(1.0, 1.1))),
    B("You smile. And you pull a thin thread out of your *sleeve*.",
      S(*firelit([close(kol, smile=True, pose="raise")], fx=1550), zoom=(1.0, 1.1), focus=[960, 520])),
    B("On the end of it hangs the real *needle*.",
      S(E("rect", color="#1a140f"), E("rect", x0=955, y0=0, w=4, h=470, color="#e8dcc0"), E("rect", x0=956, y0=470, w=8, h=180, rx=4, color="#c9ced2", loop={"bob": 6}), overlay="THE REAL ONE.", overlayAt=.5, zoom=(1.0, 1.12))),
    B("The one you gave Grim is a plain sewing needle. It points wherever it *wants*.",
      S(*bowl(40, 160, bg="#1a1e24", sea_=True), zoom=(1.0, 1.06))),
    B("And Grim never learned the trick. He thinks the magic is in the *needle*.",
      S(E("sky", sky="overcast"), E("sea", top=560, color="#4a5e6a"), E("knarr", x=960, y=760, scale=.4, sailUp=False, rowing=True, crew=1, anim=[mv("rot", -10, 10)]), E("fog", density=.85), zoom=(1.0, 1.1))),
    B("He rows in circles for three days. Then the sea pushes him back onto the *beach*.",
      S(*coast("overcast", beach=900, extra=[E("knarr", x=1200, y=960, scale=.3, sailUp=False, crew=0, rot=8), P(800, 1010, sc=1.2, **dict(GRIM, angry=False, pose="kneel", sick=True))]), label="3 DAYS LATER", zoom=(1.0, 1.1))),
    B("Bjorn could kill him. Instead, the great steersman now digs *ditches*.",
      S(E("sky", sky="day"), E("hills", top=760, color="#5f7a3a"), E("field", color="#6f6a4a"), P(900, 1000, sc=1.25, **dict(GRIM, angry=False, pose="dig", item="shovel")), E("longhouse", x=1550, y=960, scale=.55), zoom=(1.0, 1.08))),
    B("And that same week, Bjorn throws a feast in the new hall, and calls you up in front of *everyone*.",
      S(*lh(hearthX=960, extra=[crowd(9, x0=120, x1=1800, seed=91, pose="sit", y0=1020, y1=1060), bjorn(800, 1000, sc=1.3, pose="raise"), kol(1150, 1000, sc=1.2, facing="left")]), label="ICELAND", zoom=(1.0, 1.06))),
    B("You were a thrall, he says. Today, you're a free *man*.",
      S(*firelit([close(bjorn, smile=True, pose="point")], fx=1600, bg="#2a1c12"), overlay="FREE.", overlayAt=.65, zoom=(1.0, 1.1), focus=[960, 520])),
    B("The freedom ale goes around. And for the first time in this life, nobody calls you *thrall*.",
      S(*lh(hearthX=500, loom=True, loomX=1700, extra=[kolf(960, 1020, sc=1.25, beard=False, item="cup", pose="raise", smile=True), crowd(6, x0=200, x1=760, seed=93, pose="cheer", smile=True), sigrid(1250, 1020, sc=1.1, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("Bjorn gives you land by a quiet fjord. A farm. And his steering *oar*.",
      S(E("sky", sky="day"), E("cloud", x=1400, y=180, w=300, opacity=.6), E("fjord", top=720, shore=900, seed=19, water="#4d8aa6"), E("longhouse", x=1300, y=950, scale=.6, smoke=True),
        kolf(700, 1010, sc=1.2, item="oar", pose="hold", smile=True, beard=False), zoom=(1.0, 1.08))),
    B("Soon, every captain on the island wants Kol the *Steersman*.",
      S(*sea("day", sun=True, top=620, extra=[E("knarr", x=500, y=800, scale=.5, crew=4, phase=1), E("knarr", x=1450, y=780, scale=.65, crew=5, dragon=True)]), label="YEARS LATER", overlay="KOL THE STEERSMAN.", overlayAt=.55, zoom=(1.0, 1.08))),
    B("You marry Sigrid. And you teach the trick of the stone only to your own *children*.",
      S(*lh(hearthX=1400, extra=[kolf(600, 1020, sc=1.2), sigrid(850, 1020, sc=1.1, facing="left", smile=True), P(1100, 1020, sc=.7, tunic="#3f6fa0", hair="#e0c27a", facing="left", smile=True), P(1250, 1020, sc=.6, tunic="#7a3a2a", hair="#4a3324", facing="left")]), zoom=(1.0, 1.08))),
    B("Because you've seen what people do for a needle that knows the *way*.",
      S(E("rect", color="#14100c"), E("lodestone", x=960, y=620, needles=2), zoom=(1.0, 1.12), tint=["#000", .15])),
    B("You grow old by the sea. And one evening, your grandson asks you for one more *story*.",
      S(E("sky", sky="sunset"), E("sun", x=1600, y=640, r=70), E("fjord", top=740, shore=920, seed=23, water="#6a7a9a"), kolf(800, 1010, sc=1.2, hair="#cfcac0", beardColor="#e8e4dc", pose="sit", smile=True), P(1100, 1010, sc=.75, tunic="#5a7a3a", hair="#c9773a", facing="left", pose="sit"), label="MANY YEARS LATER", zoom=(1.0, 1.08))),
    B("You give him the stone, and the needle. And you tell him: keep going *west*.",
      S(E("sky", sky="sunset"), E("fjord", top=740, seed=24, water="#6a7a9a"), close(kolf, hair="#cfcac0", beardColor="#e8e4dc", item="stone", pose="hold", smile=True), zoom=(1.0, 1.1), focus=[960, 520])),
    B("You never see what happens next. But history *does*.",
      S(E("sky", sky="dusk"), E("sea", top=640, color="#4a5a7a"), E("knarr", x=960, y=800, scale=.6, crew=6, anim=[mv("x", 1100, 600), mv("scale", .6, .3)]), zoom=(1.0, 1.06))),
    B("Around the year one thousand, Vikings sail west of Greenland, and land in North *America*.",
      S(E("sky", sky="day"), E("sea", top=760, color="#3f6b86"), E("hills", top=740, color="#4f7a3a"), *[E("tree", x=x, y=780, seed=s, size=1.2) for x, s in ((300, 2), (560, 5), (1300, 8), (1640, 3))], E("knarr", x=960, y=900, scale=.6, crew=5, sailUp=False),
        overlay="AMERICA.", overlayAt=.7, label="AROUND 1000 AD", zoom=(1.0, 1.08))),
    B("Almost five hundred years before *Columbus*.",
      S(*parchment(["NORTH AMERICA", {"t": "VIKINGS ~1000 AD", "red": True}, "COLUMBUS 1492"], size=96, lh_=140), zoom=(1.0, 1.1))),
    B("And you remember the question your history teacher could never answer. How did they find the *way*?",
      S(*sea("overcast", top=580, color="#5a7484", extra=[E("knarr", x=960, y=760, scale=.7, crew=6)], fog=.8), zoom=(1.12, 1.0))),
    B("Maybe they had a little help. From a slave who knew where north *was*.",
      S(*bowl(30, 0, bg="#0c0a08", label="NORTH", t1=.6), zoom=(1.0, 1.14))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(E("sky", sky="sunset"), E("sun", x=1500, y=620, r=70), E("fjord", top=740, seed=27, water="#6a7a9a"), E("knarr", x=960, y=820, scale=.6, crew=5), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "I Woke Up as a Viking Slave. Then I Made a Compass | Reborn as Nobody",
    "description": "You die on a boat tour in Norway, and wake up around the year 870 as Kol, a thrall (slave) on a Viking farm. Your master wants to sail west to Iceland, through fog that can last for days. Nobody on board has a compass. But you know how to make one: a needle, a magnetic stone and a bowl of water. An animated Viking story about being reborn as a nobody.\n\nWould YOU have told the Vikings about the compass? Tell me in the comments 👇\n\nReborn as Nobody: you die today and wake up as a nobody in another era, with everything you know now. The characters are fictional. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["reborn as nobody", "viking story", "vikings", "viking slave", "compass", "iceland", "animated story", "what would you do", "time travel story", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 27, "t": 0.6, "text": "I MADE A COMPASS",
              "scene": S(E("sky", sky="dusk"), E("sea", top=640, color="#2f4a5c"), E("fog", density=.25, seed=5), E("knarr", x=1180, y=700, scale=.62, crew=6, dragon=True, shields=True),
                         P(1000, 1440, 3.0, **dict(KOL, shock=True, facing="right")), E("compass_bowl", x=1600, y=830, scale=.5, angle=0), zoom=(1.0, 1.0), vignette=.2)},
}

ep = {"episode": 5, "title": "The Viking Compass",
      "series": {"name": "REBORN AS NOBODY", "label": "VIKING AGE · 870", "file": "Story_005_The_Viking_Compass",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "REBORN AS NOBODY"},
      "youtube": youtube,
      "summary": "You drown on a boat tour in Norway and wake up around 870 as Kol, a thrall on Bjorn the Red's farm. Bjorn plans to sail west to newly settled Iceland; steersman Grim navigates by sun, stars and birds. Bjorn's son plays with a lodestone; you magnetise a needle, float it on a wood chip: a compass. Grim calls it magic; Bjorn tests it under the star that never moves and takes you both. Fog for days; your needle shows Grim drifting south; Grim throws the bowl overboard. You kept the stone, Sigrid gives a needle, Bjorn's cup; Bjorn steers west; storm; a raven leads to Iceland. Bjorn wants to keep you as his treasure; Grim steals needle and stone at knifepoint and rows off — but you gave him an unmagnetised needle; he rows in circles and washes back. Bjorn frees you (freedom ale), you become Kol the Steersman, marry Sigrid, teach only your family. Twist: you give the stone to your grandson: keep going west — around 1000 AD Vikings reach North America; maybe they had help.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
