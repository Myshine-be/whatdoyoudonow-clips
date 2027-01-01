"""Story 013 — Reborn as Nobody: "The Sweet Poison". Fiction set in Rome, AD 75 (history notes in sources.md). Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001–012) ----------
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
SKIN = "#e6bf9a"
YOU = dict(tunic="#b8a888", belt="#6b5a44", legs=SKIN, skin=SKIN, hair="#4a3324")
FREE = dict(YOU, tunic="#d9c79a", belt="#8a6a2a")                         # freedman's clean tunic
TOUR = dict(tunic="#3f7aa0", belt="#2f3a52", legs="#2f3a52", skin=SKIN, hair="#4a3324", hat="cap", capColor="#e8b23a")  # today, tourist
LIVIA = dict(dress=True, tunic="#e3a9b8", longHair=True, hair="#2a1d14", skin="#f1d9bf")
PALE = dict(LIVIA, skin="#e8e2d6", tunic="#d9c4c8")
SEN = dict(toga=True, stripe="#6a2a7a", tunic="#f4f0e6", belt="#f4f0e6", legs="#e6c2a0", skin="#e6c2a0", hair="#9a9a9a")
DRACO = dict(tunic="#2f4a6a", belt="#c9a03a", legs="#e6c2a0", skin="#e6c2a0", hair="#14100c", beard=True, beardColor="#14100c", rings=True, cape="#1f2f4a")
CAS = dict(tunic="#c9b48a", belt="#5b4433", legs="#f1d9bf", hair="#5a4030")
COOK = dict(tunic="#9a7a5a", belt="#5b4433", legs="#d4a983", skin="#d4a983", hair="#2a1d14", hat="coif", dress=True)
GUARD = dict(tunic="#8a2f2f", belt="#3a2a20", legs="#e6c2a0", skin="#e6c2a0", hair="#2a1d14", hat="helmet")
MERCH = dict(tunic="#6b3f5a", belt="#3a2a20", legs="#d4a983", skin="#d4a983", hair="#2a1d14", beard=True, beardColor="#2a1d14")
EMMA = dict(tunic="#5a9ab0", belt="#5a9ab0", legs="#5a9ab0", hair="#c9a04a", longHair=True)
def P(x, y=1000, sc=1.2, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1000, sc=1.2, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, free, tour, livia, pale, sen, draco, cas, cook, guard, merch, emma = map(_c, (YOU, FREE, TOUR, LIVIA, PALE, SEN, DRACO, CAS, COOK, GUARD, MERCH, EMMA))

# ---------- backgrounds ----------
def bg(c): return E("rect", x0=-300, y0=-300, w=2520, h=1700, color=c)
def sky(kind="day"): return [E("sky", sky=kind)] + ([E("stars", seed=4)] if kind in ("night", "darknight") else []) + ([E("cloud", x=500, y=180, w=320), E("cloud", x=1500, y=120, w=260)] if kind == "day" else [])
def street(kind="day", seed=21, extra=(), front=(), top=860):
    return sky(kind) + [E("roman_street", top=top, seed=seed, night=kind in ("night", "darknight"))] + list(extra) + list(front)
BLOCK_H = 150
def market(extra=(), front=(), seed=22, crowd=14, cseed=3, angry=False):
    els = street("day", seed=seed) + [E("slave_block", x=960, y=940, w=760, h=BLOCK_H, sign="FOR SALE")] + list(extra)
    if crowd: els.append(E("crowd", count=max(1, crowd // 2), seed=cseed, x0=80, x1=1840, y0=1050, y1=1100, size=1.0, angry=angry))
    return els + list(front)
ONB = 940 - BLOCK_H - 26     # feet on the block
def forum(ruin=False, kind="day", extra=(), front=()):
    els = sky(kind) + [E("hills", top=700, color="#9aa35a" if not ruin else "#8a9a5a"),
                       E("roman_temple", x=420, y=880, w=560, h=520, ruin=ruin, seed=3), E("roman_temple", x=1500, y=860, w=700, h=600, ruin=ruin, seed=7, cols=8),
                       E("pavement", top=860, ruin=ruin, seed=5)]
    return els + list(extra) + list(front)
def house(night=False, lit=False, extra=(), front=(), door=None):
    k = "night" if night else "day"
    return sky(k) + [E("hills", top=760, color="#6f8a4a" if not night else "#2a3a2e"), E("domus", x=960, y=900, night=night, lit=lit, door=door), E("pavement", top=900, night=night, seed=8)] + list(extra) + list(front)
def atrium(extra=(), **kw): return [E("atrium_in", **kw)] + list(extra)
def kitchen(extra=(), **kw): return [E("kitchen_rm", **kw)] + list(extra)
def room(extra=(), **kw): return [E("roman_room", **kw)] + list(extra)
def garden(extra=(), **kw): return [E("peristyle", **kw)] + list(extra)
ONCOUCH = dict(y=772, sc=1.0, pose="lie")         # lying on the couch in roman_room (couchX 1100)
def pot(**kw): return [bg("#2a1d14"), E("lead_pot", x=960, y=660, scale=1.0, **kw)]
def chains(a=0, b=1): return [E("shackles", x=960, y=544, snap=a, animProps=["snap"], anim=[mv("snap", a, b, 0, .35, "in")])]
def tablet(**kw): return [E("wax_tablet", x=960, y=544, **kw)]
def rmap(**kw): return [E("rome_map", x=960, y=544, **kw)]
def paper(lines, size=90, **kw): return [bg("#3a2a20"), E("parchment", x=960, y=544, lines=lines, size=size, **kw)]
SEPIA = ["#704214", .38]
TODAY = ["#2a4a6a", .18]

# ===================== CHAPTER 1 =====================
P1 = [
    B("Iron chains snap shut on your *wrists*.", S(*chains(0, 1), zoom=(1.12, 1.0), shake=4)),
    B("A man shouts a price. For *you*.",
      S(*market(front=[you(900, ONB, sc=1.15, chains=True, shock=True), merch(1180, ONB, sc=1.15, pose="point", facing="left", shout=True)]), zoom=(1.18, 1.02), focus=[1000, 560])),
    B("Rome. The year seventy-five. And you are for *sale*.",
      S(*rmap(pins=[{"x": -110, "y": -100, "label": "ROME"}], title="ITALY · AD 75"), label="AD 75", zoom=(1.0, 1.12), focus=[900, 500])),
    B("Yesterday, you were a tourist at the Roman *Forum*. Phone in your hand. Sun on your *face*.",
      S(*forum(ruin=True, front=[tour(900, 1010, sc=1.15, pose="hold", item="phone", smile=True)]), tint=TODAY, label="YESTERDAY", zoom=(1.0, 1.08))),
    B("An old stone step cracked under your foot, and you fell into the *dark*.",
      S(bg("#0c0a08"), tour(960, 700, sc=1.2, pose="scared", rot=20, anim=[mv("y", 500, 1300, 0, 1, "in"), mv("rot", 0, 50)]), zoom=(1.0, 1.15), shake=6)),
    B("You woke up in the same place. But the temples are *new*.",
      S(*forum(ruin=False, extra=[E("crowd", count=10, seed=8, x0=200, x1=1700, y0=930, y1=980, size=.8)], front=[you(960, 1020, sc=1.2, shock=True)]), zoom=(1.12, 1.0))),
    B("Nobody has a phone. Nobody speaks English. And before dark, a slave trader finds you alone, in strange clothes, with no one to *protect* you.",
      S(*street("dusk", seed=33, front=[you(800, 1020, sc=1.2, shock=True, facing="right"), merch(1150, 1020, sc=1.2, pose="hold", item="staff", facing="left", smile=True)]), zoom=(1.0, 1.1))),
    B("Nobody at the market wants you. Soft hands. No *muscles*.",
      S(*market(seed=23, cseed=5, front=[you(960, ONB, sc=1.15, chains=True), P(500, 1040, 1.2, tunic="#6b7a4a", legs="#d4a983", hair="#2a1d14", beard=True, facing="right", pose="point")]), zoom=(1.0, 1.1), focus=[900, 560])),
    B("A buyer pokes your arm and laughs. *Useless*.",
      S(*market(seed=23, cseed=5, crowd=0, front=[you(820, 1120, sc=2.0, chains=True, shock=True, facing="right"), P(1250, 1120, 2.0, tunic="#6b7a4a", legs="#d4a983", hair="#2a1d14", beard=True, facing="left", smile=True, pose="point")]),
        overlay="USELESS.", overlayAt=.5, zoom=(1.0, 1.06))),
    B("A guard shoves you, and you shout, in English, \"Ow! Watch *it*!\"",
      S(*market(seed=24, cseed=6, front=[you(900, ONB, sc=1.15, chains=True, shout=True, rot=-12, anim=[mv("x", 1000, 820, 0, .3)]), guard(1150, ONB, sc=1.15, pose="point", facing="left", angry=True)]), zoom=(1.2, 1.05), focus=[980, 560], shake=4)),
    B("The crowd stares. Nobody understands a single *word*.",
      S(*street("day", seed=25), E("crowd", count=22, seed=9, x0=60, x1=1860, y0=940, y1=1080, size=1.35, facing="right"), zoom=(1.0, 1.08))),
    B("But behind the crowd, in a curtained litter, a small hand pulls back the *curtain*.",
      S(*street("day", seed=26), E("litter", x=960, y=1020, scale=1.25, hand=True, open=0, animProps=["open"], anim=[mv("open", 0, .45, .3, .8)]), zoom=(1.0, 1.18), focus=[900, 520])),
    B("A moment later, a thin man in a clean tunic pays for you. Cheap.",
      S(*market(seed=27, cseed=7, crowd=6, front=[cas(700, 1040, sc=1.2, pose="hold", item="coinbag"), merch(1050, 1040, sc=1.2, facing="left", smile=True), E("coins", x=880, y=1000, n=3, falling=True)]), zoom=(1.0, 1.12), focus=[880, 640])),
    B("His name is Cassius. He runs the house of a senator, Gaius *Livius*.",
      S(*house(front=[cas(560, 1010, sc=1.1, pose="point"), you(760, 1010, sc=1.1, chains=True, facing="left")]), label="HOUSE OF LIVIUS", zoom=(1.08, 1.0))),
    B("He won't tell you why he picked *you*.",
      S(*atrium(extra=[cas(760, 1000, sc=1.3, facing="right"), you(1200, 1000, sc=1.3, facing="left")]), zoom=(1.0, 1.12), focus=[960, 560])),
    B("They put you in the kitchen. Scrubbing pots. Carrying *water*.",
      S(*kitchen(extra=[you(700, 1000, sc=1.25, pose="hold", item="bucket", facing="right"), cook(1550, 1000, sc=1.2, facing="left")]), zoom=(1.0, 1.08))),
    B("You scrub until your hands bleed. And at night, you sleep on the cold kitchen *floor*.",
      S(*kitchen(dark=True, fire=False, extra=[you(700, 1010, sc=1.2, pose="lie", eyesClosed=True)]), zoom=(1.0, 1.08))),
    B("And on your first day, you meet the senator's daughter. *Livia*. Eleven years old.",
      S(*room(extra=[pale(1100, **ONCOUCH)], couchX=1100), zoom=(1.0, 1.15), focus=[1100, 700])),
    B("She looks at you for a long moment. As if she *knows* you.",
      S(bg("#c98a5a"), pale(960, 1500, sc=2.8), zoom=(1.0, 1.12), focus=[960, 480])),
    B("She's pale. Tired. Her belly hurts all the *time*.",
      S(*room(couch=False, windowX=1400, extra=[pale(900, 1000, sc=1.05, pose="cough")]), zoom=(1.2, 1.3), focus=[900, 640])),
    B("The family doctor comes every week. Draco. Big rings. Big *fee*.",
      S(*atrium(extra=[draco(1200, 1000, sc=1.3, facing="left", smile=True, anim=[mv("x", 1500, 1150, 0, .6)])]), label="DRACO", zoom=(1.0, 1.1))),
    B("He says it's bad air. And he gives her his special medicine. A sweet, dark *syrup*.",
      S(*room(extra=[pale(1100, **ONCOUCH), draco(700, 1000, sc=1.25, pose="hold", item="cup", facing="right")], couchX=1100), zoom=(1.0, 1.1))),
    B("\"Drink it all,\" he says. \"Every *drop*.\"",
      S(bg("#8a5a3a"), draco(960, 1500, sc=2.8, pose="point", smile=True), overlay="EVERY DROP.", overlayAt=.5, zoom=(1.0, 1.08), focus=[960, 480])),
    B("That night, you watch the cook make more of it. Grape juice, boiled for hours, until it's thick and *sweet*.",
      S(*kitchen(night=True, extra=[cook(1000, 1000, sc=1.25, pose="hold", item="staff", facing="right"), you(300, 1000, sc=1.2, facing="right")]), zoom=(1.0, 1.1), focus=[1100, 620])),
    B("The Romans call it sapa. They put it in wine. In sauces. In *everything*.",
      S(bg("#3a2a20"), *[E("amphora", x=x, y=900, scale=1.5) for x in (360, 760, 1160, 1560)], overlay="SAPA", overlayAt=.2, zoom=(1.0, 1.08))),
    B("And they boil it in a big grey *pot*.", S(*pot(steam=True), zoom=(1.0, 1.1))),
    B("You scratch the pot with your thumbnail. Under the soot, it shines like *silver*.",
      S(*pot(scratch=0, animProps=["scratch"], anim=[mv("scratch", 0, 1, .2, .8)]), zoom=(1.1, 1.3), focus=[960, 600])),
    B("Soft. Heavy. *Lead*.", S(*pot(scratch=1), overlay="LEAD.", overlayAt=.55, zoom=(1.3, 1.4), focus=[960, 600])),
    B("You remember a history class. Boiling grape juice in lead makes it sweeter. And slowly poisons whoever drinks *it*.",
      S(*paper(["LEAD POISONING", {"t": "BELLY PAIN", "red": True}, {"t": "TIREDNESS", "red": True}, {"t": "PALE SKIN", "red": True}], size=80), tint=TODAY, zoom=(1.0, 1.1))),
    B("Belly pain. Tiredness. Pale skin. *Livia*.",
      S(*room(night=True, extra=[pale(1100, **ONCOUCH, eyesClosed=True)], couchX=1100), zoom=(1.0, 1.2), focus=[1100, 720])),
    B("You grab the pot and pour every last drop down the *drain*.",
      S(*kitchen(night=True, pot=False, extra=[you(620, 1000, sc=1.25, pose="hold", facing="right"), E("lead_pot", x=820, y=900, scale=.45, pour=True)]), zoom=(1.0, 1.12), focus=[800, 700])),
    B("Behind you, someone *gasps*.",
      S(*kitchen(night=True, pot=False, extra=[you(620, 1000, sc=1.25, shock=True, facing="left")]), zoom=(1.15, 1.2), focus=[620, 600], shake=3)),
    B("Draco. In the doorway. Pointing at you. \"The new slave is poisoning the *house*!\"",
      S(*kitchen(night=True, pot=False, extra=[draco(1500, 1000, sc=1.35, pose="point", facing="left", shout=True, angry=True)]), overlay="POISONER!", overlayAt=.5, zoom=(1.0, 1.12), focus=[1400, 600])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("Two guards drag you into the hall and throw you onto the *floor*.",
      S(*atrium(extra=[guard(600, 1000, sc=1.3, facing="right"), you(960, 1040, sc=1.3, pose="kneel", facing="right"), guard(1320, 1000, sc=1.3, facing="left", angry=True)]), zoom=(1.12, 1.0), shake=3)),
    B("Senator Livius stares down at you. Behind him, Draco *smiles*.",
      S(*atrium(extra=[draco(1500, 1000, sc=1.25, facing="left", smile=True), sen(1150, 1000, sc=1.35, facing="left", angry=True), you(600, 1040, sc=1.3, pose="kneel", facing="right")]), label="SENATOR LIVIUS", zoom=(1.4, 1.45), focus=[1250, 620])),
    B("A slave who ruins the medicine? In Rome, that can mean the *mines*.",
      S(E("passage_in", dark=.55), P(960, 1040, 1.2, tunic="#6b5a44", legs=SKIN, hair="#4a3324", pose="crouch", chains=True), tint=["#000", .25], overlay="THE MINES", overlayAt=.5, zoom=(1.0, 1.1))),
    B("So you say the only thing you can. \"Give me ten *days*.\"",
      S(bg("#7a2a24"), you(960, 1500, sc=2.8, pose="raise"), zoom=(1.0, 1.08), focus=[960, 480])),
    B("\"No more syrup. No more of Draco's medicine. If she isn't better in ten days, send me *anywhere*.\"",
      S(*atrium(extra=[livia(1550, 1000, sc=.9, facing="left"), sen(1150, 1000, sc=1.35, facing="left"), you(650, 1040, sc=1.3, pose="kneel", facing="right")]), zoom=(1.0, 1.1))),
    B("Draco laughs. But the senator looks at his daughter. And he *nods*.",
      S(*atrium(extra=[pale(760, 1000, sc=1.0, facing="right"), sen(1150, 1000, sc=1.35, facing="left")]), zoom=(1.5, 1.6), focus=[960, 640])),
    B("\"Ten days,\" he says. \"Then you *go*.\"", S(bg("#1d1f24"), E("bigtext", x=960, y=600, text="10 DAYS", size=260, color="#f5c842"), zoom=(1.2, 1.0))),
    B("Draco leans close as he walks past. \"Ten days,\" he whispers. \"I'll be *counting*.\"",
      S(bg("#1d1f24"), draco(960, 1500, sc=2.8, smile=True, angry=True), tint=["#3a0a0a", .2], zoom=(1.0, 1.12), focus=[960, 480])),
    B("Day one. You empty every jar of syrup in the *house*.",
      S(*kitchen(fire=False, pot="empty", extra=[you(800, 1000, sc=1.25, pose="hold", facing="right"), E("amphora", x=1000, y=960, scale=.9, rot=-60)]), label="DAY 1", zoom=(1.0, 1.08))),
    B("You sweeten her food with honey *instead*.",
      S(bg("#5a3a20"), E("honey_jar", x=960, y=860, scale=2.6, glow=True), zoom=(1.0, 1.12))),
    B("You bring her water from the public fountain. Cold. Fresh. *Clean*.",
      S(*street("day", seed=28, extra=[E("fountain", x=1000, y=1000, scale=1.2, street=True)], front=[you(650, 1020, sc=1.2, pose="hold", item="bucket", facing="right")]), zoom=(1.0, 1.08))),
    B("Livia watches you with big, dark eyes. She hardly says a *word*.",
      S(*room(extra=[pale(1100, **ONCOUCH), you(600, 1000, sc=1.25, pose="hold", item="bowl", facing="right")], couchX=1100), zoom=(1.0, 1.12), focus=[960, 620])),
    B("When you tell her the syrup was making her sick, she doesn't look surprised. Not at *all*.",
      S(bg("#c98a5a"), livia(960, 1500, sc=2.8), overlay="NOT SURPRISED.", overlayAt=.6, zoom=(1.0, 1.1), focus=[960, 480])),
    B("Day three. The color comes back to her cheeks. She sits up and asks for *bread*.",
      S(*room(extra=[livia(1000, 1000, sc=.95, smile=True), you(650, 1000, sc=1.2, facing="right", smile=True)], couch=False), label="DAY 3", zoom=(1.0, 1.08))),
    B("Day six. She runs through the garden, *laughing*.",
      S(*garden(extra=[livia(700, 1060, sc=1.0, pose="run", smile=True, anim=[mv("x", 400, 1400)])]), label="DAY 6", zoom=(1.0, 1.06))),
    B("She eats. She sleeps through the night. She even laughs at your terrible *Latin*.",
      S(*room(extra=[livia(1100, 1000, sc=.95, smile=True, pose="cheer"), you(700, 1000, sc=1.25, facing="right", smile=True, pose="point")], couch=False, windowX=1500), zoom=(1.0, 1.08))),
    B("The senator watches from the columns. For the first time, he *smiles*.",
      S(*garden(extra=[sen(1300, 1060, sc=1.3, facing="left", smile=True), livia(800, 1060, sc=.9, smile=True, pose="cheer")]), zoom=(1.4, 1.5), focus=[1150, 700])),
    B("But Draco is losing his weekly fee. And the slaves start to *whisper*.",
      S(*kitchen(night=True, extra=[cook(900, 1000, sc=1.25, facing="right"), P(1250, 1000, 1.25, tunic="#7a6a4a", legs="#d4a983", skin="#d4a983", hair="#3a2a20", facing="left")]), zoom=(1.0, 1.12))),
    B("The new one speaks a language nobody knows. He talks to himself at night. He's a *witch*.",
      S(*street("night", seed=29), E("crowd", count=14, seed=12, x0=200, x1=1700, y0=960, y1=1060, size=1.2, angry=True), overlay="WITCH.", overlayAt=.75, zoom=(1.0, 1.1))),
    B("Cassius pulls you aside. In Rome, a slave who scares the household does not last *long*.",
      S(*atrium(night=True, extra=[cas(1100, 1000, sc=1.3, facing="left", pose="point"), you(750, 1000, sc=1.3, facing="right", shock=True)]), zoom=(1.0, 1.12))),
    B("Day nine. One day *left*.",
      S(*house(night=True, lit=False), label="DAY 9", zoom=(1.0, 1.08))),
    B("In the middle of the night, a scream wakes the whole *house*.",
      S(*house(night=True, lit=True, door="open"), zoom=(1.12, 1.25), focus=[960, 600], shake=5)),
    B("Livia is curled up on her bed. Pale again. Holding her *belly*.",
      S(*room(dark=True, extra=[pale(1100, **ONCOUCH, eyesClosed=True)], couchX=1100), zoom=(1.0, 1.15), focus=[1100, 700])),
    B("It's worse than *before*.", S(bg("#2a1a1a"), pale(960, 1500, sc=2.8, eyesClosed=True), overlay="WORSE.", overlayAt=.4, zoom=(1.05, 1.15), focus=[960, 480])),
    B("Draco rushes in, as if he had been waiting right outside the *door*.",
      S(*atrium(night=True, extra=[draco(1200, 1000, sc=1.3, pose="run", facing="left", anim=[mv("x", 1600, 1000)])]), zoom=(1.0, 1.1))),
    B("\"You see?\" he says. \"The slave's witchcraft is *killing* her.\"",
      S(*room(dark=True, extra=[pale(1100, **ONCOUCH), draco(650, 1000, sc=1.3, pose="point", facing="right", angry=True, shout=True)], couchX=1100), zoom=(1.0, 1.1))),
    B("The senator turns to you. His face is *stone*.", S(bg("#2a1d24"), sen(960, 1500, sc=2.8, angry=True), zoom=(1.0, 1.1), focus=[960, 480])),
    B("\"Tomorrow is day ten,\" he says. \"At sunrise, you go to the *mines*.\"",
      S(*atrium(night=True, extra=[sen(1200, 1000, sc=1.35, facing="left", pose="point"), guard(500, 1000, sc=1.25, facing="right"), you(800, 1000, sc=1.25, chains=True, shock=True, facing="right")]), overlay="AT SUNRISE.", overlayAt=.6, zoom=(1.0, 1.1))),
    B("But you know one thing for sure. You threw out every drop of *syrup*.",
      S(*kitchen(night=True, fire=False, pot="empty", extra=[you(900, 1000, sc=1.3, facing="right")]), zoom=(1.08, 1.0))),
    B("So someone in this house is putting the poison *back*.",
      S(bg("#120c0a"), E("honey_jar", x=960, y=860, scale=2.6), E("light_cone", x=960, y=-200, angle=90, spread=14, len=1300, opacity=.18), overlay="SOMEONE.", overlayAt=.55, zoom=(1.0, 1.2))),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("One night. That's all you have *left*.", S(*house(night=True), overlay="ONE NIGHT.", overlayAt=.3, zoom=(1.15, 1.0))),
    B("You don't sleep. You hide in the dark kitchen, behind the big wine *jars*.",
      S(*kitchen(dark=True, fire=False, pot="empty", extra=[you(420, 1000, sc=1.2, pose="crouch", facing="right")]), zoom=(1.0, 1.15), focus=[500, 700])),
    B("Hours pass. A little oil lamp *flickers*.", S(bg("#0e0a08"), E("oil_lamp", x=900, y=900, scale=2.2, stand=False), zoom=(1.0, 1.1))),
    B("You keep your eyes on the doorway. You barely *breathe*.",
      S(bg("#0e0a08"), you(960, 1500, sc=2.8, shock=True), tint=["#000", .3], zoom=(1.0, 1.1), focus=[960, 480])),
    B("Then footsteps. Slow. *Careful*.",
      S(*kitchen(dark=True, fire=False, pot="empty", extra=[P(1500, 1000, 1.3, tunic="#1d1f24", legs="#1d1f24", skin="#1d1f24", hair="#1d1f24", pose="walk", facing="left", anim=[mv("x", 1800, 1450)])]), zoom=(1.0, 1.1))),
    B("A figure steps into the lamplight. Gold rings. *Draco*.",
      S(bg("#1a120c"), draco(960, 1500, sc=2.8, pose="hold", item="candle"), zoom=(1.0, 1.1), focus=[960, 480])),
    B("He takes Livia's honey jar from the shelf.",
      S(*kitchen(dark=True, fire=False, pot="empty", extra=[draco(1000, 1000, sc=1.3, pose="hold", item="honeyjar", facing="right")]), zoom=(1.0, 1.1))),
    B("He pulls a small flask from his robe and pours grey syrup into the *honey*.",
      S(bg("#1a120c"), E("honey_jar", x=1000, y=960, scale=2.2), E("flask", x=1240, y=380, scale=1.6, pour=True), zoom=(1.0, 1.12))),
    B("Sweet. Thick. Impossible to *taste*.", S(bg("#1a120c"), E("honey_jar", x=960, y=900, scale=2.8, glow=True), overlay="IMPOSSIBLE TO TASTE.", overlayAt=.4, zoom=(1.1, 1.2))),
    B("You could shout. But who believes a slave against a *doctor*?",
      S(*kitchen(dark=True, fire=False, pot="empty", extra=[you(420, 1000, sc=1.2, pose="crouch", facing="right", shock=True), draco(1300, 1000, sc=1.25, facing="left")]), zoom=(1.0, 1.08))),
    B("So you wait until he's gone. Then you swap her jar for a clean one that looks exactly the *same*.",
      S(*kitchen(dark=True, fire=False, pot="empty", extra=[you(800, 1000, sc=1.3, pose="hold", item="honeyjar", facing="right"), E("honey_jar", x=1050, y=900, scale=.7)]), zoom=(1.0, 1.15), focus=[900, 640])),
    B("You scratch a tiny mark on the poisoned jar and hide it under your *tunic*.",
      S(bg("#1a120c"), E("honey_jar", x=960, y=900, scale=2.6, mark=True), zoom=(1.0, 1.15))),
    B("Sunrise. The whole household gathers in the *hall*.",
      S(*atrium(dawn=True, extra=[E("crowd", count=12, seed=14, x0=200, x1=1700, y0=960, y1=1060, size=1.1)]), label="DAY 10", zoom=(1.08, 1.0))),
    B("Guards hold your arms. Draco stands next to the senator, *smiling*.",
      S(*atrium(dawn=True, extra=[guard(420, 1000, sc=1.25, facing="right"), you(640, 1000, sc=1.25, chains=True, facing="right"), sen(1150, 1000, sc=1.3, facing="left"), draco(1450, 1000, sc=1.25, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("\"Before I go,\" you say, \"let the doctor eat one spoon of Livia's honey. He says it's safe. Let him *prove* it.\"",
      S(bg("#7a2a24"), you(700, 1500, sc=2.6, pose="point"), E("honey_jar", x=1350, y=1000, scale=1.6), zoom=(1.0, 1.08), focus=[960, 480])),
    B("Draco's smile disappears. The whole hall goes *silent*.", S(bg("#2a1d24"), draco(960, 1500, sc=2.8, shock=True), zoom=(1.1, 1.2), focus=[960, 480])),
    B("\"That's an insult,\" he says. \"I'm a *doctor*.\"",
      S(*atrium(dawn=True, extra=[draco(1200, 1000, sc=1.35, facing="left", angry=True, shout=True), sen(800, 1000, sc=1.3, facing="right")]), zoom=(1.0, 1.1))),
    B("\"Then it's just honey,\" says the senator. \"*Eat*.\"",
      S(bg("#2a1d24"), sen(960, 1500, sc=2.8, pose="point", angry=True), overlay="EAT.", overlayAt=.6, zoom=(1.0, 1.1), focus=[960, 480])),
    B("Draco stares at the jar. He doesn't know it's the clean one. He thinks it's full of *poison*.",
      S(bg("#3a2a20"), E("honey_jar", x=960, y=900, scale=2.8), E("light_cone", x=960, y=-200, angle=90, spread=14, len=1300, opacity=.18), zoom=(1.0, 1.15))),
    B("His hand *shakes*.", S(bg("#2a1d24"), draco(960, 1500, sc=2.8, pose="hold", shock=True, loop={"shake": 4}), zoom=(1.2, 1.3), focus=[1100, 560])),
    B("And he *refuses*.",
      S(*atrium(dawn=True, extra=[draco(1200, 1000, sc=1.35, facing="left", pose="scared"), sen(800, 1000, sc=1.3, facing="right", angry=True)]), overlay="HE REFUSES.", overlayAt=.4, zoom=(1.05, 1.15), focus=[1000, 600])),
    B("The senator rips open Draco's bag. Inside, a small flask of grey *syrup*.",
      S(bg("#3a2a20"), E("flask", x=960, y=860, scale=2.6), E("light_cone", x=960, y=-200, angle=90, spread=16, len=1300, opacity=.2), zoom=(1.0, 1.15))),
    B("You hand him the jar with the tiny mark. The one Draco filled last *night*.",
      S(*atrium(dawn=True, extra=[you(700, 1000, sc=1.3, pose="hold", item="honeyjar", facing="right"), sen(1150, 1000, sc=1.35, facing="left", shock=True)]), zoom=(1.0, 1.1))),
    B("Every week Livia was sick, the senator paid Draco. Every week she got better, Draco lost his *fee*.",
      S(bg("#2a1d14"), E("coins", x=960, y=900, n=18, gold=True, falling=True, scale=2.2), zoom=(1.0, 1.1))),
    B("So he made sure she never got *better*.", S(bg("#1d1f24"), draco(960, 1500, sc=2.8, smile=True), tint=["#3a0a0a", .3], zoom=(1.0, 1.1), focus=[960, 480])),
    B("The guards drag Draco out into the street. He is banished from *Rome*.",
      S(*street("day", seed=30, front=[guard(700, 1020, sc=1.2, pose="walk", facing="right"), draco(960, 1020, sc=1.2, pose="scared", facing="left"), guard(1220, 1020, sc=1.2, pose="walk", facing="right")]), zoom=(1.0, 1.08), pan=[[0, 0], [-80, 0]])),
    B("A week later, in front of a magistrate, the senator touches your head with a small *rod*.",
      S(*forum(extra=[E("crowd", count=8, seed=16, x0=200, x1=1700, y0=930, y1=970, size=.8)], front=[sen(1100, 1030, sc=1.3, pose="raise", item="rod", facing="left"), you(820, 1050, sc=1.3, pose="kneel", facing="right")]), label="A WEEK LATER", zoom=(1.0, 1.12), focus=[960, 640])),
    B("The old words. You are *free*.", S(*forum(front=[free(960, 1030, sc=1.35, pose="cheer", smile=True)]), overlay="FREE.", overlayAt=.35, zoom=(1.12, 1.0))),
    B("You take his family name, the way freed slaves do. Gaius Livius *Felix*.",
      S(*paper(["GAIUS", "LIVIUS", {"t": "FELIX", "red": True}], size=110), zoom=(1.0, 1.1))),
    B("Felix means *lucky*.", S(*paper([{"t": "FELIX", "red": True}, "= LUCKY"], size=130), zoom=(1.1, 1.2))),
    B("For the first time since the Forum, you laugh out *loud*.",
      S(*street("day", seed=34, front=[free(960, 1020, sc=1.3, pose="cheer", smile=True)]), zoom=(1.0, 1.1))),
    B("That night, Livia finds you in the garden. She looks around, to make sure nobody is *listening*.",
      S(*garden(night=True, extra=[free(700, 1060, sc=1.25, facing="right"), livia(1150, 1060, sc=.95, facing="left", anim=[mv("x", 1450, 1100, 0, .5)])]), zoom=(1.0, 1.1))),
    B("Then she speaks. Not in Latin. In perfect *English*.",
      S(bg("#1a2430"), livia(960, 1500, sc=2.8), overlay="IN ENGLISH.", overlayAt=.55, zoom=(1.0, 1.15), focus=[960, 480])),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("\"Finally,\" she whispers. \"Someone else from the *future*.\"",
      S(*garden(night=True, extra=[free(750, 1060, sc=1.35, facing="right", shock=True), livia(1150, 1060, sc=1.0, facing="left")]), overlay="FROM THE FUTURE.", overlayAt=.6, zoom=(1.15, 1.25), focus=[960, 620])),
    B("Before this life, her name was Emma. Twenty-nine. A nurse from Ohio who loved history *books*.",
      S(E("hospital_in", patient=None), emma(800, 1000, sc=1.3, pose="hold", item="notepad", smile=True), tint=TODAY, label="BEFORE", zoom=(1.0, 1.08))),
    B("She fell asleep after a long night shift, and woke up as a five-year-old girl in *Rome*.",
      S(*room(extra=[livia(960, 1000, sc=.75, shock=True)], couch=False), tint=SEPIA, zoom=(1.0, 1.1))),
    B("That was six years *ago*.", S(bg("#1d1f24"), E("bigtext", x=960, y=600, text="6 YEARS", size=260, color="#f5c842"), zoom=(1.2, 1.0))),
    B("She knew about the lead pots from the very first *day*.", S(*pot(steam=True), tint=SEPIA, zoom=(1.0, 1.1))),
    B("She told the cook. She told her father. She told *Draco*.",
      S(*kitchen(extra=[livia(700, 1000, sc=.8, pose="point", facing="right", shout=True), cook(1100, 1000, sc=1.25, facing="left", smile=True)]), tint=SEPIA, zoom=(1.0, 1.08))),
    B("But nobody listens to a little girl. Draco called it fever *talk*.",
      S(*atrium(extra=[livia(700, 1000, sc=.8, facing="right"), draco(1150, 1000, sc=1.3, facing="left", smile=True)]), tint=SEPIA, zoom=(1.0, 1.1))),
    B("And his cure for fever talk was more sweet *syrup*.",
      S(*room(extra=[pale(1100, **ONCOUCH), draco(700, 1000, sc=1.25, pose="hold", item="cup", facing="right", smile=True)], couchX=1100), tint=SEPIA, zoom=(1.0, 1.1))),
    B("So she stopped talking. And she *waited*.",
      S(*room(night=True, windowX=960, extra=[livia(960, 1000, sc=.85)], couch=False), tint=SEPIA, zoom=(1.12, 1.0))),
    B("She waited for someone the adults would listen to. Someone who knew what she *knew*.",
      S(*street("day", seed=31, extra=[E("litter", x=960, y=1020, scale=1.2, open=.5, face=LIVIA)]), tint=SEPIA, zoom=(1.0, 1.12), focus=[960, 560])),
    B("And at the slave market, she heard a stranger shout, \"Ow! Watch *it*!\"",
      S(*market(seed=24, cseed=6, front=[you(900, ONB, sc=1.15, chains=True, shout=True), guard(1150, ONB, sc=1.15, pose="point", facing="left")]), tint=SEPIA, overlay="\"OW! WATCH IT!\"", overlayAt=.6, zoom=(1.1, 1.0), focus=[980, 560])),
    B("\"I told Cassius to buy you,\" she says. \"You're the reason I'm *alive*.\"",
      S(bg("#1a2430"), livia(960, 1500, sc=2.8, smile=True), zoom=(1.0, 1.1), focus=[960, 480])),
    B("\"Why didn't you just tell me?\" you ask. She smiles. \"I had to be sure you were really one of *us*.\"",
      S(*garden(night=True, extra=[free(760, 1060, sc=1.3, facing="right"), livia(1120, 1060, sc=1.0, facing="left", smile=True)]), zoom=(1.0, 1.1))),
    B("The cheap price. Cassius, who wouldn't say why. Now you *know*.",
      S(*atrium(extra=[cas(1100, 1000, sc=1.3, facing="left", smile=True), free(700, 1000, sc=1.3, facing="right", smile=True)]), zoom=(1.0, 1.1))),
    B("Over the next months, the house of Livius *changes*.", S(*house(extra=[E("cloud", x=1200, y=260, w=300)]), label="MONTHS LATER", zoom=(1.0, 1.08), pan=[[0, 0], [60, 0]])),
    B("No lead pots. Clean water from the fountain. Boiled cloth for every *cut*.",
      S(*kitchen(pot=False, extra=[E("cauldron", x=1250, y=640, scale=.8, steam=True, fire=False), free(700, 1000, sc=1.25, pose="point", facing="right"), cook(1550, 1000, sc=1.2, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("The slaves stop getting sick. So does the *senator*.",
      S(*garden(extra=[sen(900, 1060, sc=1.3, smile=True, pose="cheer"), livia(1250, 1060, sc=.9, smile=True, facing="left")]), zoom=(1.0, 1.08))),
    B("Soon, other senators send for the freedman who knows what makes people *sick*.",
      S(*house(front=[P(500, 1010, 1.15, **dict(SEN, stripe="#6a2a7a", hair="#3a2a20")), P(720, 1010, 1.15, **dict(SEN, hair="#5a4030", beard=True)), free(1400, 1010, sc=1.15, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("By the end of the year, you run the whole house. Your own room. Your own money. Your own *name*.",
      S(*atrium(extra=[free(960, 1000, sc=1.35, pose="hold", item="coinbag", smile=True), E("coins", x=1350, y=1000, n=10, gold=True)]), label="END OF THE YEAR", zoom=(1.08, 1.0))),
    B("And nobody calls you a witch *anymore*.",
      S(*street("day", seed=32), E("crowd", count=14, seed=18, x0=200, x1=1700, y0=960, y1=1060, size=1.2, smile=True), free(960, 1020, sc=1.25, smile=True), zoom=(1.0, 1.08))),
    B("Every night, the two of you talk in English in the garden. About pizza. About phones. About *home*.",
      S(*garden(night=True, extra=[free(800, 1060, sc=1.2, pose="sit", facing="right", smile=True), livia(1100, 1060, sc=.9, pose="sit", facing="left", smile=True)]), zoom=(1.08, 1.0))),
    B("Then one evening, Livia hands you a wax tablet. Her hands are *shaking*.",
      S(*room(night=True, couch=False, extra=[free(750, 1000, sc=1.3, facing="right"), livia(1100, 1000, sc=.95, facing="left", pose="hold", item="scroll")]), zoom=(1.0, 1.12), focus=[930, 640])),
    B("She has scratched a mountain into the wax. With smoke pouring out of the *top*.",
      S(*tablet(drawing=0, animProps=["drawing"], anim=[mv("drawing", 0, .95, .05, .85)], stylus=False), zoom=(1.0, 1.1))),
    B("Under it, one word. *Pompeii*.", S(*tablet(drawing=1, word="POMPEII"), zoom=(1.1, 1.25), focus=[960, 760])),
    B("\"My uncle lives there,\" she says.", S(bg("#1a2430"), livia(960, 1500, sc=2.8), zoom=(1.0, 1.1), focus=[960, 480])),
    B("You both know what happens to Pompeii. In four years, the mountain called Vesuvius *explodes*.",
      S(*rmap(pins=[{"x": -110, "y": -100, "label": "ROME"}, {"x": 70, "y": 110, "label": "POMPEII"}], smoke=True, title="AD 79"), overlay="4 YEARS.", overlayAt=.75, zoom=(1.0, 1.2), focus=[1050, 580])),
    B("\"Nobody listened to me last time,\" she says. \"Will they listen to *you*?\"",
      S(bg("#141c28"), livia(960, 1500, sc=2.8, shock=True), zoom=(1.1, 1.2), focus=[960, 480])),
    B("You look at the little girl who saved your life. And you make her a *promise*.",
      S(*garden(night=True, extra=[free(800, 1060, sc=1.3, facing="right", smile=True, pose="point"), livia(1100, 1060, sc=1.0, facing="left", smile=True)]), zoom=(1.15, 1.0))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*house(night=True, lit=True, front=[free(700, 1010, sc=1.1, smile=True), livia(900, 1010, sc=.85, smile=True, facing="left")]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "I Woke Up as a Slave in Ancient Rome, and I Knew What Was Poisoning Them | Reborn as Nobody",
    "description": ("You die on a tour of the Roman Forum and wake up in AD 75, in chains, for sale at a slave market. Nobody wants you. "
                    "Then a senator's steward buys you cheap, and won't say why. In the kitchen you find the secret that is slowly killing the senator's daughter: "
                    "the sweet grape syrup the Romans loved, boiled in a pot made of lead. An animated reincarnation story in ancient Rome.\n\n"
                    "Would YOU have poured out the syrup, knowing it could send you to the mines? 👇\n\n"
                    "Reborn as Nobody: you die today and wake up as a nobody in another age, with everything you know. A new animated story every day. Subscribe so you don't miss the next one.\n\n"
                    "#animation #storytime #whatwouldyoudo"),
    "tags": ["reborn as nobody", "ancient rome", "roman slave", "lead poisoning rome", "time travel story", "reincarnation story",
             "animated story", "storytime", "pompeii", "what would you do"],
    "thumb": {"part": 1, "beat": 24, "t": 0.6, "text": "DON'T DRINK IT",
              "scene": S(bg("#d9a86a"), E("rect", x0=-300, y0=900, w=2520, h=600, color="#a0523a"), E("lead_pot", x=1250, y=700, scale=.85, scratch=1, steam=True), pale(1760, 1560, sc=2.5, shock=True, facing="left"), zoom=(1.0, 1.0), vignette=.3)},
}

ep = {"episode": 13, "title": "The Sweet Poison",
      "series": {"name": "REBORN AS NOBODY", "label": "ROME, AD 75", "file": "Story_013_The_Sweet_Poison",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "REBORN AS NOBODY"},
      "youtube": youtube,
      "summary": "Fiction. A tourist falls through an old step at the Roman Forum and wakes in Rome, AD 75, in chains at a slave market; nobody wants him; shouts 'Ow! Watch it!' in English; a hand in a curtained litter; steward Cassius buys him cheap for Senator Gaius Livius. Daughter Livia (11) pale, tired, belly pain; doctor Draco's sweet syrup. Kitchen: sapa (grape juice boiled down) made in a lead pot; he scratches it, it shines: lead. Pours it out, Draco calls him a poisoner. Ten days: honey, fountain water; she recovers; slaves call him a witch; day 9 she relapses. Night watch: Draco pours grey syrup from a flask into her honey jar; he swaps the jar; at sunrise he asks Draco to eat a spoon; Draco refuses; flask in his bag; motive: weekly fee. Draco banished. Freed with the rod before a magistrate: Gaius Livius Felix ('lucky'). Twist: Livia speaks English: she is Emma, a nurse from Ohio, reborn six years ago; nobody listened to a little girl; she heard him shout in English and told Cassius to buy him. He runs the house, senators ask for him. Ending: wax tablet, a smoking mountain, 'POMPEII' — four years before Vesuvius (AD 79).",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
