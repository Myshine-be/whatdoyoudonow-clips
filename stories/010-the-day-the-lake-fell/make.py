"""Story 010 — Could You Survive: "The Day the Lake Fell" (the Johnstown Flood, 31 May 1889).
A fictional survivor (a 16-year-old telegraph messenger, his mom and his little brother Sam) in a real disaster.
Every fact is listed with its source in sources.md. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/002) ----------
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

# ---------- cast (1889 clothes) ----------
YOU = dict(tunic="#6a5a48", hat="cap", capColor="#3a3a44", hair="#6b4226", legs="#3a3a42", belt="#2a2a30", skin="#efd2b4")
MOM = dict(dress=True, hat="bonnet", tunic="#5a5a78", capColor="#b9a98a", hair="#4a3324")
SAM = dict(tunic="#7a4a3a", hair="#b9873a", legs="#3a3a42", skin="#f1d9bf")
GENT = dict(hat="bowler", tunic="#3a3a48", legs="#2a2a30", beard=True, hair="#3a2a20")
OPER = dict(dress=True, tunic="#3a4a5a", hair="#5a3a24", longHair=False)
ENG = dict(hat="cap", capColor="#2a3a5a", tunic="#2a3a5a", legs="#22222a", beard=True, beardColor="#5a4a3a")
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def you(x, y=990, sc=1.15, **kw): d = dict(YOU); d.update(kw); return P(x, y, sc, **d)
def mom(x, y=990, sc=1.1, **kw): d = dict(MOM); d.update(kw); return P(x, y, sc, **d)
def sam(x, y=990, sc=.72, **kw): d = dict(SAM); d.update(kw); return P(x, y, sc, **d)
def gent(x, y=990, sc=1.15, **kw): d = dict(GENT); d.update(kw); return P(x, y, sc, **d)
def crowd(n=8, **kw):
    d = dict(count=n, y0=960, y1=1060, size=.9); d.update(kw); return E("crowd", **d)
RAIN = lambda n=120, s=21, op=.5: E("rain", count=n, seed=s, opacity=op)
BROWN = "#6a573c"

# ---------- backgrounds ----------
def town(sky="storm", seed=4, n=6, water=None, rain=True, extra=(), dark=False, hills=True, lamps=False):
    els = [E("sky", sky=sky)]
    if hills: els.append(E("hills", top=560, color="#3f5a36" if not dark else "#26341f"))
    els += [E("plank_street", dark=dark), E("storefronts", x=960, y=900, seed=seed, count=n, dark=dark, signs=["DRY GOODS", "HARDWARE", "BAKERY", "HOTEL", "GROCER", "TAILOR", "DRUGS", "SALOON", "FEED STORE", "TELEGRAPH"])]
    if lamps: els += [E("lamppost", x=250, y=930, lit=True), E("lamppost", x=1680, y=930, lit=True)]
    els += list(extra)
    if water: els.append(E("rect", x0=-300, y0=water, w=2600, h=600, color=BROWN, opacity=.9))
    if rain: els.append(RAIN())
    return els
def office(hour=1, minute=0, extra=(), water=0, dark=0):
    return [E("telegraph_in", hour=hour, minute=minute, water=water, dark=dark)] + list(extra)
def vmap(flood=0, pin=None, miles=False, bridge=False, anim=None):
    m = E("valley_map", x=960, y=544, flood=flood, pin=pin, miles=miles, bridge=bridge, scale=1.05)
    if anim: m["anim"] = [anim]; m["animProps"] = ["flood"]
    return [E("rect", color="#1a1612"), m]
def dam(overflow=0, breach=0, sky="storm", extra=(), anim=None, rain=True, sc=.6, y=800):
    d = E("earth_dam", x=960, y=y, overflow=overflow, breach=breach, scale=sc)
    if anim: d["anim"] = anim; d["animProps"] = ["breach", "overflow"]
    els = [E("sky", sky=sky), E("hills", top=430, color="#34482c"), d, E("rect", x0=-300, y0=y - 5, w=2600, h=600, color="#4a5a34"),
           E("rect", x0=900 - (500 if (breach or anim) else 0), y0=y - 5, w=120 + (1000 if (breach or anim) else 0), h=600, color="#5f7a86" if not (breach or anim) else "#6a573c")] + list(extra)
    if rain: els.append(RAIN(90, 7))
    return els
def card(lines, size=92, lh=140, bg="#14110e"):
    return [E("rect", color=bg), E("parchment", x=960, y=544, lines=lines, size=size, lh=lh)]
def telegram(lines, size=78, extra=()):
    return [E("rect", color="#2a2118"), E("parchment", x=960, y=544, lines=["TELEGRAM"] + lines, size=size, lh=120, tilt=-3)] + list(extra)
def parlor(water=0, dark=0, extra=(), anim=None):
    pr = E("parlor_in", water=water, dark=dark)
    if anim: pr["anim"] = [anim]; pr["animProps"] = ["water"]
    return [pr] + list(extra)
def attic(water=0, dark=.25, extra=(), anim=None):
    pr = E("parlor_in", attic=True, water=water, dark=dark)
    if anim: pr["anim"] = [anim]; pr["animProps"] = ["water"]
    return [pr] + list(extra)
def wave(front=1100, anim=None, extra_back=(), dir=1, top=330, sky="storm"):
    fw = E("flood_wall", front=front, dir=dir, top=top)
    if anim: fw["anim"] = [anim]; fw["animProps"] = ["front"]
    return [E("sky", sky=sky), E("hills", top=520, color="#3a5030")] + list(extra_back) + [fw]
def flood(top=780, sky="storm", seed=9, fire=0, wire=False, night=False, extra=(), back=(), rain=True, count=18):
    els = [E("sky", sky=sky), E("hills", top=600, color="#26341f" if night else "#3a5030")] + list(back)
    els += [E("flood_water", top=top, seed=seed, fire=fire, wire=wire, night=night, count=count)] + list(extra)
    if rain: els.append(RAIN(80, seed + 3, .4))
    return els
def raft(x=960, y=860, w=560, tilt=0, people=(), color="#6a3a30"):
    return [E("roof_raft", x=x, y=y, w=w, tilt=tilt, color=color)] + list(people)
def bridge(pile=0, burning=0, night=False, sky="storm", extra=(), y=840, sc=1.0, water=True):
    els = [E("sky", sky=sky), E("hills", top=560, color="#26341f" if night else "#3a5030")]
    if water: els.append(E("flood_water", top=y - 20, seed=33, count=8, night=night, fire=burning * .5))
    els.append(E("stone_bridge", x=960, y=y, pile=pile, burning=burning, night=night, scale=sc))
    return els + list(extra)
def hillside(sky="night", extra=(), fire=True):
    els = [E("sky", sky=sky)]
    if fire: els.append(E("firestorm", top=820, h=160, ground="#1d1418"))
    els += [E("hills", top=760, color="#26341f"), E("rect", x0=-300, y0=900, w=2600, h=400, color="#2a3a22")]
    return els + list(extra) + [RAIN(70, 41, .35)]

L0 = "MAY 31, 1889"

# ===================== CHAPTER 1 =====================
P1 = [
    B("In one hour, a lake is going to fall on your *town*.",
      S(*wave(front=600, anim=mv("front", 300, 1300), extra_back=[E("storefronts", x=1500, y=900, seed=8, count=3, dark=True)]), overlay="A LAKE IS COMING.", overlayAt=.25, zoom=(1.0, 1.12), shake=3)),
    B("And the only warning is a piece of paper in your *pocket*.",
      S(*telegram(["THE DAM MAY", {"t": "POSSIBLY GO", "red": True}], extra=[E("rain", count=60, seed=2, opacity=.25)]), zoom=(1.18, 1.0), focus=[960, 600])),
    B("Johnstown, Pennsylvania. Friday, May thirty-first, eighteen eighty-*nine*.",
      S(*town("storm", seed=4, extra=[you(700, 990, pose="run", anim=[mv("x", 500, 1100)])]), label=L0, zoom=(1.0, 1.08))),
    B("It has rained all night. And the rivers are rising about a foot and a half every *hour*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("river", y0=760, color="#6a573c"), E("bridge", x=960, y=800, w=1500, scale=.6), RAIN(150, 4, .6), label="7:00 AM", zoom=(1.0, 1.1))),
    B("At the Cambria Iron Works, the morning shift shows up. And gets sent straight back *home*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("waterworks", x=1100, y=900, scale=.8, dark=True), E("plank_street", dark=True), crowd(7, x0=200, x1=900, y0=990, y1=1040, facing="left", pose="walk"), RAIN(), label="7:00 AM", zoom=(1.0, 1.06))),
    B("At ten o'clock, the schools close early. The kids are sent *home*.",
      S(*town("storm", seed=12, n=5, extra=[sam(600, 990, pose="run", anim=[mv("x", 400, 900)]), sam(800, 1000, sc=.66, pose="run", hair="#4a3324", tunic="#4a6a7a", anim=[mv("x", 560, 1080)]), sam(1300, 985, sc=.7, pose="walk", hair="#8a5a2a", tunic="#6b7a4a", facing="left")]), label="10:00 AM", zoom=(1.0, 1.06))),
    B("By noon, brown water fills the streets. You wade through it up to your *knees*.",
      S(*town("storm", seed=19, water=930, extra=[you(960, 1060, pose="walk", anim=[mv("x", 760, 1100)])]), zoom=(1.0, 1.1), focus=[960, 800])),
    B("You're sixteen. You run messages for the telegraph *office*.",
      S(*office(hour=12, minute=10, extra=[you(1280, 1000, sc=1.2, smile=True), P(560, 1000, 1.15, **OPER, pose="sit")]), zoom=(1.0, 1.06))),
    B("And today, the wires are buzzing with bad *news*.",
      S(*office(hour=12, minute=40, extra=[P(960, 1480, 2.7, **OPER, shock=True)]), zoom=(1.0, 1.08), focus=[960, 640])),
    B("Fourteen miles up the valley, there's a huge lake. Lake *Conemaugh*.",
      S(*vmap(pin="lake", miles=True), zoom=(1.0, 1.12), focus=[1300, 400])),
    B("It belongs to a private club of rich Pittsburgh *men*.",
      S(E("sky", sky="day"), E("sea", top=760, color="#5f7a86"), E("home", x=520, y=780, scale=.8, seed=3, color="#e0d6c4", roof="#6b4038", porch=True), gent(1200, 1000, smile=True), gent(1450, 1000, sc=1.1, smile=True, facing="left", beard=False, tunic="#2a2a3a"), zoom=(1.0, 1.06))),
    B("Andrew Carnegie and Henry Clay Frick are *members*.",
      S(*card(["SOUTH FORK FISHING", "& HUNTING CLUB", {"t": "CARNEGIE · FRICK", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("And the only thing holding that lake back is an old dam. Made of *dirt*.",
      S(*dam(overflow=0), zoom=(1.0, 1.1), focus=[960, 700])),
    B("Years ago, the club even lowered the top of that dam by about three *feet*.",
      S(*dam(overflow=0, sky="overcast", rain=False, extra=[E("bigtext", x=960, y=560, text="-3 FT", size=150, color="#f5c842")]), zoom=(1.12, 1.0), focus=[960, 560])),
    B("At one o'clock, the first warning about that dam comes over the *wire*.",
      S(*office(hour=1, minute=0, extra=[P(560, 1000, 1.15, **OPER, pose="sit"), you(1300, 1000, sc=1.2, shock=True, facing="left")]), label="1:00 PM", zoom=(1.08, 1.0))),
    B("The operator taps the key faster and faster. Her face goes *white*.",
      S(E("rect", color="#2a2118"), P(960, 1480, 2.7, **OPER, shock=True, pose="hold"), zoom=(1.0, 1.1), focus=[960, 560])),
    B("Nobody *moves*. People just shrug, and go back to *work*.",
      S(*town("storm", seed=27, water=950, extra=[gent(600, 1000), gent(1000, 1000, sc=1.1, tunic="#4a3a2a", beard=False), crowd(4, x0=1250, x1=1750, y0=990, y1=1000)]), zoom=(1.06, 1.0))),
    B("Because people in Johnstown have heard this before. Many *times*.",
      S(*card(["\"THE DAM", "WILL BREAK!\"", {"t": "...AND IT NEVER DID", "red": True}], size=90), zoom=(1.0, 1.08))),
    B("At one fifty-two, another message. Water is running over the top of the *dam*.",
      S(*dam(overflow=1), label="1:52 PM", zoom=(1.0, 1.12), focus=[960, 700], shake=1)),
    B("Then, at two forty-five, a third *message*.",
      S(*office(hour=2, minute=45, extra=[P(700, 1000, 1.15, **OPER, pose="point", shout=True)]), label="2:45 PM", zoom=(1.0, 1.1), shake=1)),
    B("The operator shoves it into your hand. *Run*.",
      S(E("rect", color="#2a2118"), you(960, 1500, sc=2.8, shock=True, item="letter", pose="hold"), zoom=(1.0, 1.1), focus=[960, 560])),
    B("You read it as you run. The dam is becoming dangerous. And may possibly *go*.",
      S(*telegram(["THE DAM IS BECOMING", "DANGEROUS AND MAY", {"t": "POSSIBLY GO", "red": True}], size=70), overlay="MAY POSSIBLY GO.", overlayAt=.55, zoom=(1.0, 1.1))),
    B("You bang on doors. You shout it down the *street*.",
      S(*town("storm", seed=33, water=950, extra=[you(960, 1000, pose="point", shout=True, item="letter")]), zoom=(1.0, 1.1), focus=[960, 700])),
    B("You run past the hardware store. The bakery. The hotel. Nobody even looks *up*.",
      S(*town("storm", seed=37, n=5, water=950, extra=[you(960, 1000, pose="run", item="letter", anim=[mv("x", 300, 1600)]), gent(1500, 1000, facing="left")]), pan=[[120, 0], [-120, 0]], zoom=(1.1, 1.1))),
    B("A man in a bowler hat just laughs. That dam has been breaking for years, *kid*.",
      S(*town("storm", seed=41, n=4, rain=True, extra=[gent(960, 1480, sc=2.7, smile=True)]), zoom=(1.0, 1.06), focus=[960, 560])),
    B("A newspaper editor later wrote that the town waited with its hands in its *pockets*.",
      S(*card(["\"WITH ITS HANDS", "IN ITS POCKETS\"", {"t": "3:00 PM", "red": True}], size=88), zoom=(1.0, 1.08))),
    B("So you stop. And you go home, to your mom and your little brother, *Sam*.",
      S(*parlor(water=.08, extra=[mom(760, 1000), sam(1000, 1000, smile=True), you(1180, 1000, facing="left")]), zoom=(1.0, 1.06))),
    B("Mom is carrying the rugs upstairs, just in case. Sam thinks it's all a big *adventure*.",
      S(*parlor(water=.1, extra=[mom(1500, 1000, pose="hold", item="bundle", facing="left"), sam(800, 1000, smile=True, pose="cheer")]), zoom=(1.06, 1.0))),
    B("You show her the telegram. She reads it twice. Then she puts it down and keeps *working*.",
      S(E("rect", color="#3a2c30"), mom(960, 1480, sc=2.7, item="letter", pose="hold"), zoom=(1.0, 1.08), focus=[960, 560])),
    B("Your house is on the low side of town. Right by the *river*.",
      S(E("sky", sky="storm"), E("hills", top=560, color="#3a5030"), E("house", x=760, y=880, style="gable", seed=5, color="#c9b48a", roof="#6a3a30"), E("house", x=1250, y=885, style="siding", seed=9, dark=True, scale=.9), E("river", y0=880, color="#6a573c"), RAIN(), zoom=(1.0, 1.08))),
    B("You look out the window at the rain. And you almost *laugh*.",
      S(*parlor(water=.1, extra=[you(1300, 1000, sc=1.2, smile=True, facing="right")]), zoom=(1.0, 1.1), focus=[1300, 500])),
    B("Then, from far up the valley, you hear a *train*.",
      S(E("sky", sky="storm"), E("hills", top=560, color="#3a5030"), E("rect", x0=-300, y0=860, w=2600, h=400, color="#4a4a40"), E("rect", x0=-300, y0=872, w=2600, h=8, color="#5a5a60"), E("locomotive", x=1300, y=870, scale=.55, moving=True, whistle=True, anim=[mv("x", 1600, 1100)]), RAIN(80, 2), zoom=(1.0, 1.08))),
    B("Its whistle is screaming. And it won't *stop*.",
      S(E("rect", color="#2a2a30"), E("locomotive", x=1000, y=1020, scale=1.35, whistle=True), zoom=(1.0, 1.12), focus=[960, 400], shake=2, overlay="IT WON'T STOP.", overlayAt=.4)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("That whistle means one thing. Something is coming down the *valley*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("rect", x0=-300, y0=860, w=2600, h=400, color="#4a4a40"), E("locomotive", x=900, y=880, scale=.7, moving=True, whistle=True, anim=[mv("x", 1500, 600)]), RAIN(80, 3), zoom=(1.0, 1.1), shake=2)),
    B("Fourteen miles away, just after three o'clock, the dam *broke*.",
      S(*dam(breach=0, anim=[mv("breach", 0, 1, .1, .9)], sc=.9, y=960), label="~3:10 PM", zoom=(1.0, 1.1), focus=[960, 700], shake=3)),
    B("A whole lake, about two miles long, starts to *move*.",
      S(*vmap(flood=.08, pin="lake", anim=mv("flood", 0, .12)), zoom=(1.0, 1.15), focus=[1300, 420])),
    B("About twenty million tons of water burst through the *gap*.",
      S(*dam(breach=1, sc=1.1, y=1040), overlay="20 MILLION TONS.", overlayAt=.4, zoom=(1.05, 1.15), focus=[960, 760], shake=4)),
    B("A woman at the South Fork station watched it come. She said it just seemed like a mountain *coming*.",
      S(*wave(front=900, top=260, anim=mv("front", 600, 1300), extra_back=[E("house", x=1500, y=900, style="cottage", seed=3, scale=.7)]), zoom=(1.0, 1.1), shake=2)),
    B("About twenty homes in the little village of South Fork are *destroyed*.",
      S(*flood(top=760, seed=11, extra=[E("cottage", x=600, y=800, seed=4, scale=.6, rot=-18, anim=[mv("x", 400, 900)]), E("cottage", x=1400, y=820, seed=9, scale=.55, rot=24, anim=[mv("x", 1300, 1700)])]), label="SOUTH FORK", zoom=(1.0, 1.08), shake=2)),
    B("The water tears trees out by the roots. It lifts houses off their *foundations*.",
      S(*flood(top=700, seed=12, extra=[E("house", x=900, y=760, style="gable", seed=7, scale=.7, rot=-14, anim=[mv("x", 500, 1300)]), E("tree", x=1500, y=760, seed=4, size=1.3, rot=70, anim=[mv("x", 1700, 1100)])]), zoom=(1.0, 1.08), shake=2)),
    B("It even picks up locomotives that weigh eighty *tons*.",
      S(*flood(top=720, seed=14, extra=[E("locomotive", x=960, y=800, scale=.6, rot=-22, anim=[mv("x", 1400, 700), mv("rot", -10, -35)])]), overlay="80-TON TRAINS.", overlayAt=.4, zoom=(1.0, 1.1), shake=2)),
    B("In East Conemaugh, engineer John Hess hears it coming. He says it sounds like a hurricane through the *woods*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("rect", x0=-300, y0=860, w=2600, h=400, color="#4a4a40"), E("locomotive", x=700, y=880, scale=.75), P(1250, 1480, 2.7, **ENG, shock=True, facing="left"), RAIN(70, 9), zoom=(1.0, 1.06))),
    B("So he pulls his whistle wide open, and races into town, screaming a *warning*.",
      S(*vmap(flood=.25, anim=mv("flood", .15, .45)), zoom=(1.0, 1.08))),
    B("Hess survives. But about twenty-five passengers on trains stuck at East Conemaugh are *killed*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("rect", x0=-300, y0=860, w=2600, h=400, color="#4a4a40"), E("locomotive", x=700, y=880, scale=.5, rot=-6), E("flood_wall", front=1300, dir=-1, top=420), zoom=(1.0, 1.08), shake=2)),
    B("The water took about an hour to travel those fourteen *miles*.",
      S(*vmap(flood=.6, miles=True, anim=mv("flood", .45, .9)), label="~1 HOUR", zoom=(1.0, 1.1), focus=[700, 600])),
    B("You grab Sam's hand. Upstairs. *Now*.",
      S(*parlor(water=.25, extra=[you(900, 1000, pose="run", facing="right", anim=[mv("x", 800, 1400)]), sam(1000, 1000, pose="run", anim=[mv("x", 650, 1250)])]), zoom=(1.0, 1.08), shake=2)),
    B("Sam doesn't understand. He asks if he can bring his wooden *horse*.",
      S(E("rect", color="#3a2c30"), sam(960, 1290, sc=2.0, shock=True, pose="hold"), zoom=(1.0, 1.08), focus=[960, 560])),
    B("Mom wants to save the family photographs. The silver. The *Bible*.",
      S(*parlor(water=.3, extra=[mom(960, 1480, sc=2.7, pose="hold", item="bundle")]), zoom=(1.0, 1.06), focus=[960, 560])),
    B("Water pours in under the front door. Then through the *windows*.",
      S(*parlor(water=.35, dark=.15, anim=mv("water", .3, .42)), zoom=(1.0, 1.1), focus=[1300, 600], shake=2)),
    B("There's no time. Leave it all. *Go*.",
      S(*parlor(water=.45, dark=.2, anim=mv("water", .35, .6)), overlay="NO TIME.", overlayAt=.3, zoom=(1.0, 1.14), shake=3)),
    B("You climb into the attic and open the little window under the *roof*.",
      S(*attic(extra=[you(960, 760, sc=1.1, pose="raise"), sam(780, 760, sc=.7, shock=True), mom(560, 760, sc=1.05, shock=True)]), zoom=(1.0, 1.08), focus=[960, 300])),
    B("From up here, you see the whole street. People are running for the *hills*.",
      S(*town("storm", seed=61, water=940, extra=[crowd(8, x0=200, x1=1700, y0=990, y1=1040, pose="run", facing="left")]), zoom=(1.0, 1.08))),
    B("Up the valley, a dark cloud is rolling toward the town. Low. *Fast*.",
      S(*wave(front=200, top=360, anim=mv("front", 0, 400), extra_back=[E("storefronts", x=1300, y=900, seed=51, count=5, dark=True)]), zoom=(1.0, 1.08))),
    B("And under that cloud, a wall of *wreckage*.",
      S(*wave(front=700, top=300, anim=mv("front", 450, 950), extra_back=[E("storefronts", x=1500, y=900, seed=52, count=4, dark=True)]), zoom=(1.05, 1.15), shake=3)),
    B("Houses. Trees. Railroad cars. Rolling over and over at the front of the *water*.",
      S(E("rect", color="#4a3a2a"), E("flood_wall", front=1700, top=-100, ground=1200, mist=False), zoom=(1.2, 1.3), focus=[1200, 540], shake=4)),
    B("Hold your breath. And count with me. One. Two. *Three*.",
      S(E("rect", color="#14110e"), you(960, 1500, sc=2.9, shock=True, eyesClosed=True), zoom=(1.0, 1.12), focus=[960, 520], vignette=.7)),
    B("It's four oh seven PM. The flood hits *Johnstown*.",
      S(*wave(front=1500, top=240, anim=mv("front", 900, 1900), extra_back=[E("storefronts", x=1200, y=900, seed=55, count=6, dark=True)]), label="4:07 PM", overlay="4:07 PM.", overlayAt=.2, zoom=(1.0, 1.1), shake=6)),
    B("The noise is so loud, you can't hear yourself *scream*.",
      S(E("rect", color="#14110e"), you(960, 1500, sc=2.9, shout=True, pose="scared"), zoom=(1.0, 1.14), focus=[960, 520], shake=6)),
    B("It will take about ten minutes to destroy the whole *city*.",
      S(*flood(top=640, seed=17, count=26, back=[E("ruins", x=960, y=700, seed=4, count=8)]), overlay="10 MINUTES.", overlayAt=.4, zoom=(1.0, 1.08))),
    B("Your whole house shakes. Glass flies across the *attic*.",
      S(*attic(water=.1, dark=.3, extra=[you(960, 760, sc=1.1, pose="scared"), sam(760, 760, sc=.7, pose="scared"), E("rain", count=40, seed=7, opacity=.6)]), zoom=(1.0, 1.1), shake=8)),
    B("Then the floor tilts under your *feet*.",
      S(*attic(water=.2, dark=.35, extra=[you(980, 760, sc=1.1, pose="scared", rot=-14), mom(600, 760, sc=1.05, pose="raise", rot=-14, shock=True)]), zoom=(1.0, 1.1), shake=5, pan=[[0, 0], [0, 0]])),
    B("Sam screams. Mom grabs a rafter and holds on with both *hands*.",
      S(*attic(water=.25, dark=.35, extra=[mom(960, 1480, sc=2.7, pose="raise", shout=True)]), zoom=(1.0, 1.08), focus=[960, 560], shake=4)),
    B("And with a crack like a gunshot, your house rips off its *foundation*.",
      S(*flood(top=760, seed=21, extra=[E("house", x=960, y=840, style="gable", seed=5, color="#c9b48a", roof="#6a3a30", rot=-8, anim=[mv("rot", 0, -12), mv("y", 900, 830)])]), zoom=(1.0, 1.1), shake=5)),
    B("You're not in a house anymore. You're on a *boat*. A boat made of your own *home*.",
      S(*flood(top=740, seed=23, extra=[E("house", x=960, y=850, style="gable", seed=5, color="#c9b48a", roof="#6a3a30", rot=6, anim=[mv("x", 1100, 800)])]), zoom=(1.08, 1.0))),
    B("And it's heading straight for the stone *bridge*.",
      S(*vmap(flood=1, bridge=True, pin="bridge"), zoom=(1.0, 1.15), focus=[500, 800])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("Your house is floating. And it's breaking *apart*.",
      S(*flood(top=760, seed=31, extra=[E("house", x=960, y=850, style="gable", seed=5, color="#c9b48a", roof="#6a3a30", rot=-10, loop={"bob": 6})]), zoom=(1.0, 1.12), shake=4)),
    B("The attic wall cracks open. Brown water pours *in*.",
      S(*attic(water=.35, dark=.4, anim=mv("water", .25, .5), extra=[sam(900, 760, sc=.7, pose="scared")]), zoom=(1.0, 1.1), shake=4)),
    B("You push Sam out through the hole, onto the *roof*.",
      S(*flood(top=820, seed=33, extra=raft(960, 880, 620, people=[sam(900, 700, sc=.7, pose="crouch"), you(1120, 790, sc=1.0, pose="raise")])), zoom=(1.0, 1.1), focus=[960, 700])),
    B("The roof is wet and steep. Your shoes slide on the *shingles*.",
      S(E("rect", color="#6a3a30"), *[E("rect", x0=-300, y0=40 + i * 120, w=2600, h=10, color="#4a2a22") for i in range(9)], you(960, 1420, sc=2.6, pose="raise", shock=True), E("rain", count=70, seed=13, opacity=.5), zoom=(1.0, 1.08), focus=[960, 600])),
    B("Then you pull Mom up after *you*.",
      S(E("rect", color="#3a3024"), you(760, 1500, sc=2.8, pose="raise", shout=True, facing="right"), mom(1250, 1700, sc=2.8, pose="raise", shock=True, facing="left"), E("rain", count=50, seed=5, opacity=.4), zoom=(1.0, 1.08), focus=[960, 560])),
    B("You dig your fingers between the boards. And you hang *on*.",
      S(*flood(top=800, seed=34, extra=raft(960, 880, 640, tilt=-6, people=[mom(820, 770, .95, pose="crouch"), sam(960, 700, .65, pose="crouch"), you(1120, 790, 1.0, pose="crouch")])), zoom=(1.0, 1.08))),
    B("All around you, other roofs are floating by. With people on *them*.",
      S(*flood(top=720, seed=35, extra=raft(500, 800, 380, tilt=6, color="#4a4a52", people=[P(500, 700, .7, pose="crouch", tunic="#4a5a6a"), P(560, 712, .55, pose="crouch", tunic="#7a4a3a", dress=True)]) + raft(1400, 860, 460, tilt=-5, people=[mom(1360, 740, .85, pose="crouch"), sam(1450, 750, .6, pose="crouch")])), pan=[[-60, 0], [60, 0]], zoom=(1.06, 1.06))),
    B("Some people will ride roofs like this for hours before anyone can reach *them*.",
      S(*flood(top=760, seed=36, sky="overcast", extra=raft(700, 860, 420, tilt=4, color="#3a4a5a", people=[P(700, 750, .75, pose="sit", tunic="#6a4a5a", dress=True)]) + [E("cloud", x=1300, y=220, w=500, color="#8a8e92", opacity=.6)]), label="HOURS", zoom=(1.08, 1.0))),
    B("A man on a barn roof waves at you. Then he's gone behind the *wreckage*.",
      S(*flood(top=740, seed=37, extra=[E("barn", x=900, y=820, scale=.6, rot=12, anim=[mv("x", 1100, 700)]), P(980, 760, .8, pose="raise", tunic="#5a6a4a", anim=[mv("x", 1180, 780)])]), zoom=(1.0, 1.08))),
    B("The water is full of barbed *wire*.",
      S(*flood(top=620, seed=39, wire=True, count=10), zoom=(1.0, 1.12), focus=[960, 800])),
    B("Miles of it, from the Gautier wire works in town. It wraps around everything it *touches*.",
      S(E("rect", color="#4a3a2a"), E("barbed_wire", cy=560, seed=4, rust=True), overlay="MILES OF BARBED WIRE.", overlayAt=.45, zoom=(1.0, 1.14))),
    B("Your roof spins. Something huge hits it from *below*.",
      S(*flood(top=760, seed=41, extra=raft(960, 880, 620, tilt=-12, people=[mom(820, 760, .95, pose="scared"), sam(1000, 740, .65, pose="crouch"), you(1150, 800, 1.0, pose="scared")])), zoom=(1.0, 1.1), shake=7)),
    B("Mom slips. She's in the *water*.",
      S(*flood(top=760, seed=43, extra=[E("floater", x=700, y=840, scale=1.4, shock=True, belt=False, tunic=MOM["tunic"], hair=MOM["hair"])] + raft(1250, 900, 560, tilt=-6, people=[you(1180, 800, 1.0, pose="point", shout=True, facing="left")])), zoom=(1.0, 1.12), focus=[900, 700], shake=3)),
    B("You reach for her. Your fingers touch *hers*.",
      S(E("rect", color="#5a4a34"), E("flood_water", top=600, seed=45, count=4), you(1150, 1100, sc=2.6, pose="point", facing="left", shock=True), E("floater", x=640, y=820, scale=2.4, shock=True, belt=False, tunic=MOM["tunic"], hair=MOM["hair"]), zoom=(1.0, 1.1), focus=[900, 600])),
    B("And then the current pulls her *away*.",
      S(*flood(top=760, seed=47, extra=[E("floater", x=600, y=840, scale=1.0, belt=False, tunic=MOM["tunic"], hair=MOM["hair"], anim=[mv("x", 700, 100), mv("opacity", 1, 0, .6, 1)])] + raft(1300, 900, 560, people=[you(1260, 800, 1.0, pose="scared", facing="left")])), overlay="SHE'S GONE.", overlayAt=.6, zoom=(1.08, 1.0))),
    B("You scream her name. The roar of the water swallows *it*.",
      S(*flood(top=700, seed=48, count=26, extra=raft(1100, 880, 520, people=[you(1060, 780, .95, pose="point", shout=True, facing="left")])), zoom=(1.0, 1.12), focus=[1000, 700])),
    B("Sam is crying. You hold him tight. And you don't let *go*.",
      S(E("rect", color="#3a3024"), you(900, 1500, sc=2.7, pose="hold", eyesClosed=True), sam(1180, 1260, sc=1.8, pose="hold", shock=True, facing="left"), E("rain", count=60, seed=9, opacity=.4), zoom=(1.0, 1.06), focus=[960, 560])),
    B("Ahead of you, the water is slowing down. And piling *up*.",
      S(*bridge(pile=.3, sc=.7, y=820), zoom=(1.0, 1.08))),
    B("It's the stone railroad bridge. Seven arches of solid *stone*.",
      S(*bridge(pile=0, sky="overcast", y=860, sc=.75), label="THE STONE BRIDGE", zoom=(1.12, 1.0))),
    B("And that bridge doesn't break. It holds like a *wall*.",
      S(*bridge(pile=.2, sc=1.2, y=960), zoom=(1.0, 1.1), focus=[960, 700])),
    B("Normally, the river flows right under those arches. Today, wreckage blocks every single *one*.",
      S(*bridge(pile=.4, sky="overcast", sc=.8, y=860), zoom=(1.0, 1.1), focus=[960, 760])),
    B("Everything the flood carried slams into it. Houses. Trains. *Trees*.",
      S(*bridge(pile=.55, sc=.85, y=880, extra=[E("house", x=500, y=760, style="siding", seed=3, scale=.55, rot=20, anim=[mv("x", 200, 600)])]), zoom=(1.0, 1.08), shake=5)),
    B("The pile grows and grows. In the end, it covers about thirty *acres*.",
      S(*bridge(pile=1, sc=.7, y=840), overlay="30 ACRES OF WRECKAGE.", overlayAt=.4, zoom=(1.1, 1.0))),
    B("A mountain of houses, trees, rail cars and *wire*.",
      S(E("sky", sky="storm"), E("hills", top=520, color="#3a5030"), E("stone_bridge", x=960, y=1250, pile=1, scale=2.0), zoom=(1.0, 1.08))),
    B("Your roof jams into the pile. And it *stops*.",
      S(*bridge(pile=.85, sc=.9, y=900, extra=raft(1300, 860, 420, tilt=14, people=[you(1280, 760, .8, pose="crouch"), sam(1360, 770, .55, pose="crouch")])), zoom=(1.0, 1.1), focus=[1300, 700], shake=3)),
    B("You check Sam. Scratched. Soaked. Shaking. But *alive*.",
      S(E("rect", color="#3a3024"), sam(960, 1350, sc=2.2, shock=True, pose="hold"), zoom=(1.0, 1.06), focus=[960, 560])),
    B("People are trapped all around you. In the wreckage. You can hear them *calling*.",
      S(*bridge(pile=1, sc=1.4, y=1100, extra=[P(500, 830, .8, pose="raise", tunic="#4a5a6a", shout=True), P(1500, 800, .8, pose="raise", tunic="#6a4a5a", dress=True, shout=True), P(1000, 860, .7, pose="crouch", tunic="#5a6a4a")]), zoom=(1.0, 1.06))),
    B("A woman is stuck under a beam just below you. You pull. And pull. And she's *free*.",
      S(E("sky", sky="dusk"), E("stone_bridge", x=960, y=1450, pile=1, scale=1.8), P(760, 1200, 2.2, dress=True, tunic="#6a4a5a", pose="raise", shock=True), you(1200, 1200, sc=2.2, pose="raise", facing="left"), zoom=(1.0, 1.08), focus=[960, 600])),
    B("The rain eases off. It's getting *dark*.",
      S(*bridge(pile=1, sky="dusk", sc=.8, y=860, water=True), label="EVENING", zoom=(1.0, 1.06))),
    B("And then you smell *it*.",
      S(E("rect", color="#14110e"), you(960, 1500, sc=2.9, shock=True, facing="left"), zoom=(1.0, 1.12), focus=[960, 520], vignette=.6)),
    B("*Smoke*.",
      S(*bridge(pile=1, burning=.2, sky="dusk", sc=1.3, y=1050), overlay="SMOKE.", overlayAt=.3, zoom=(1.0, 1.1))),
    B("Around six o'clock, the giant pile of wreckage catches *fire*.",
      S(*bridge(pile=1, burning=.7, night=True, sky="night", sc=.8, y=860), label="6:00 PM", zoom=(1.0, 1.1), shake=2)),
    B("The flames climb through the broken houses like they're made of *paper*.",
      S(*flood(top=560, seed=57, fire=1, night=True, sky="red", rain=False, count=26, extra=[E("embers", count=90, seed=21)]), zoom=(1.0, 1.12), shake=2)),
    B("And you and Sam are stuck right in the middle of *it*.",
      S(*bridge(pile=1, burning=1, night=True, sky="red", sc=1.0, y=900, extra=raft(960, 700, 380, tilt=10, people=[you(930, 610, .75, pose="scared"), sam(1010, 620, .5, pose="scared")])), overlay="IT'S ON FIRE.", overlayAt=.5, zoom=(1.0, 1.14), focus=[960, 600], shake=3)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("The wreckage under your feet is burning. And the water around it is a trap of *wire*.",
      S(*flood(top=700, seed=51, fire=.7, wire=True, night=True, sky="red", rain=False, count=22), zoom=(1.0, 1.12), shake=2)),
    B("The fire jumps from roof to roof. The smoke turns the whole sky *black*.",
      S(*bridge(pile=1, burning=1, night=True, sky="darknight", sc=.75, y=860, extra=[E("embers", count=80, seed=4, dir=1)]), zoom=(1.0, 1.08))),
    B("You put Sam on your back. And you *climb*.",
      S(E("sky", sky="red"), E("firestorm", top=900, h=200, ground="#1d1418"), you(960, 1480, sc=2.6, pose="raise", shock=True), sam(1120, 1200, sc=1.6, pose="hold"), E("embers", count=60, seed=7), zoom=(1.0, 1.08), focus=[960, 560])),
    B("You pull your wet shirt up over Sam's face, to keep out the *smoke*.",
      S(E("rect", color="#2a1a14"), sam(960, 1350, sc=2.2, pose="hold", eyesClosed=True), E("smoke", x=600, y=500, scale=2), E("smoke", x=1400, y=420, scale=2), zoom=(1.0, 1.08), focus=[960, 560])),
    B("Over broken walls. Over smashed rail cars. Over *wire*.",
      S(*bridge(pile=1, burning=.6, night=True, sky="red", sc=1.5, y=1150, extra=[you(700, 820, .9, pose="walk", anim=[mv("x", 500, 900)]), sam(780, 790, .55, pose="hold", anim=[mv("x", 580, 980)])]), zoom=(1.0, 1.06))),
    B("The barbed wire cuts your hands. You keep *going*.",
      S(E("rect", color="#2a1a14"), E("barbed_wire", cy=620, seed=9), E("embers", count=40, seed=12), zoom=(1.0, 1.14), shake=2)),
    B("On the riverbank, men are throwing *ropes*.",
      S(*hillside(extra=[P(700, 920, 1.0, pose="raise", tunic="#4a4a52", item="pole"), P(1000, 920, 1.0, pose="point", tunic="#5a4a3a", hat="bowler", shout=True), P(1300, 920, 1.0, pose="hold", tunic="#3a4a5a")]), zoom=(1.0, 1.08))),
    B("Twenty more feet. Ten. *Five*.",
      S(*flood(top=760, seed=53, fire=.5, night=True, sky="red", rain=False, extra=[you(960, 820, 1.0, pose="run", anim=[mv("x", 1400, 900)]), sam(1000, 800, .55, pose="hold", anim=[mv("x", 1440, 940)])]), zoom=(1.0, 1.14), focus=[960, 700])),
    B("A rope lands right in front of *you*.",
      S(E("rect", color="#2a1a14"), E("rope_fray", x=960, y=544, cut=0, tight=True, bg="#3a2a20", rot=-12), zoom=(1.0, 1.1))),
    B("You tie it around Sam. They pull him to *shore*.",
      S(*hillside(extra=[sam(900, 930, .72, pose="raise", anim=[mv("x", 500, 900)]), P(1100, 920, 1.0, pose="hold", tunic="#4a4a52")]), zoom=(1.0, 1.08))),
    B("Then they pull you. Hand over hand, through the *smoke*.",
      S(*hillside(extra=[you(960, 930, 1.15, pose="crouch", eyesClosed=True), sam(1180, 930, .72, pose="hold", facing="left")]), zoom=(1.08, 1.14), focus=[1000, 760])),
    B("Your legs give out. You lie in the mud. And you breathe. *Breathe*.",
      S(E("rect", color="#14110e"), E("rect", x0=-300, y0=760, w=2600, h=600, color="#3a3024"), you(960, 780, sc=1.6, pose="lie", eyesClosed=True), RAIN(50, 44, .3), zoom=(1.0, 1.1), focus=[960, 700], vignette=.6)),
    B("Behind you, the fire burns all night *long*.",
      S(*bridge(pile=1, burning=1, night=True, sky="darknight", sc=.6, y=820), label="ALL NIGHT", zoom=(1.0, 1.1))),
    B("About eighty people die in that *fire*.",
      S(*card(["THE STONE BRIDGE FIRE", {"t": "ABOUT 80 DEAD", "red": True}], size=88), zoom=(1.0, 1.08))),
    B("You spend the night on a hillside, in the rain, holding *Sam*.",
      S(*hillside(extra=[you(940, 930, 1.15, pose="sit", item="blanket"), sam(1040, 930, .72, pose="sit", eyesClosed=True)]), zoom=(1.0, 1.1), focus=[960, 760])),
    B("In the morning, the rain stops. And Johnstown is *gone*.",
      S(E("sky", sky="overcast"), E("hills", top=600, color="#4a5a3a"), E("ground", color="#5a4a3a", sidewalk=False), E("ruins", x=960, y=900, seed=23, smoke=True), you(1600, 990, sc=1.0, facing="left"), label="JUNE 1, 1889", zoom=(1.0, 1.06))),
    B("Where your street used to be, there's nothing. Just mud, and *silence*.",
      S(E("sky", sky="overcast"), E("ground", color="#5a4a3a", sidewalk=False), E("flood_water", top=980, seed=71, count=6, color="#5a4a3a"), you(960, 990, sc=1.15, eyesClosed=True), zoom=(1.0, 1.1), focus=[960, 700])),
    B("You search for hours. Then, at a building called Alma Hall, you hear your *name*.",
      S(E("sky", sky="overcast"), E("hills", top=600, color="#4a5a3a"), E("ground", color="#5a4a3a", sidewalk=False), E("courthouse", x=960, y=900, scale=.6, color="#a5523e"), crowd(6, x0=300, x1=1600, y0=990, y1=1040), you(1600, 1010, facing="left", shock=True), zoom=(1.0, 1.08))),
    B("About two hundred people spent the night on its upper *floors*.",
      S(E("sky", sky="overcast"), E("courthouse", x=960, y=1000, scale=1.0, color="#a5523e", lit=True), crowd(8, x0=200, x1=1700, y0=1040, y1=1080), label="ALMA HALL", zoom=(1.0, 1.06))),
    B("It's Mom. She grabbed a floating door. And she held on until someone pulled her *in*.",
      S(E("sky", sky="overcast"), E("ground", color="#5a4a3a", sidewalk=False), mom(800, 1480, sc=2.6, pose="raise", smile=True), you(1200, 1480, sc=2.6, pose="raise", smile=True, facing="left"), zoom=(1.0, 1.08), focus=[960, 560])),
    B("More than two thousand two hundred people died in the Johnstown *Flood*.",
      S(*card(["THE JOHNSTOWN FLOOD", {"t": "2,209 DEAD", "red": True}], size=92), zoom=(1.0, 1.08))),
    B("Seven hundred seventy-seven of them were never *identified*.",
      S(E("sky", sky="overcast"), E("field", color="#4a5a3a", seed=4), *[E("headstone", x=200 + i * 220, y=900 + (i % 2) * 40, seed=i + 2) for i in range(8)], overlay="777 NEVER IDENTIFIED.", overlayAt=.4, zoom=(1.0, 1.06))),
    B("Five days later, Clara Barton arrives with the young American Red *Cross*.",
      S(E("sky", sky="overcast"), E("hills", top=600, color="#4a5a3a"), E("ground", color="#5a4a3a", sidewalk=False), E("ruins", x=960, y=900, seed=31, count=6), P(800, 990, 1.15, dress=True, tunic="#2a2a30", hat="bonnet", capColor="#2a2a30"), crowd(4, x0=1100, x1=1700, y0=990, y1=1010, facing="left"), label="JUNE 5, 1889", zoom=(1.0, 1.06))),
    B("It's one of the Red Cross's first big relief efforts. It takes five years to rebuild *Johnstown*.",
      S(E("sky", sky="day"), E("hills", top=600, color="#5a7a4a"), E("plank_street"), E("storefronts", x=960, y=900, seed=77, count=6), crowd(6, x0=200, x1=1700, y0=990, y1=1040, smile=True), label="5 YEARS", zoom=(1.0, 1.06))),
    B("She stays for more than five *months*.",
      S(*card(["CLARA BARTON", {"t": "MORE THAN 5 MONTHS", "red": True}], size=88), zoom=(1.0, 1.08))),
    B("And the rich men of the club? In court, they called it an act of God. No survivor ever won a *dollar* from them.",
      S(E("sky", sky="day"), E("sea", top=760, color="#5f7a86"), E("home", x=700, y=780, scale=.8, seed=3, color="#e0d6c4", roof="#6b4038"), gent(1300, 1480, sc=2.7, facing="left"), zoom=(1.0, 1.06), focus=[1100, 560])),
    B("And here's the part that sounds *impossible*.",
      S(*flood(top=760, seed=61, sky="overcast", rain=False, count=10), zoom=(1.08, 1.0))),
    B("A real sixteen-year-old boy named Victor Heiser rode a barn roof all the way to that stone *bridge*.",
      S(*bridge(pile=.7, sc=.8, y=880, extra=[E("barn", x=1300, y=820, scale=.4, rot=-8)]), zoom=(1.0, 1.1), focus=[1200, 700])),
    B("He lost both of his parents that *day*.",
      S(E("sky", sky="overcast"), E("field", color="#4a5a3a", seed=7), E("headstone", x=820, y=900, seed=3), E("headstone", x=1100, y=900, seed=8, cross=True), zoom=(1.0, 1.08))),
    B("He grew up to become a doctor. And he is credited with saving up to two million *lives*.",
      S(*card(["DR. VICTOR HEISER", {"t": "UP TO 2,000,000 LIVES", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("So tell me. When that third warning came, would you have *run*?",
      S(*town("storm", seed=71, water=950, extra=[you(960, 1480, sc=2.7, item="letter", pose="hold", shock=True)]), overlay="WOULD YOU HAVE RUN?", overlayAt=.5, zoom=(1.0, 1.08), focus=[960, 560])),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(E("sky", sky="dawn"), E("sun", x=1500, y=500, r=70), E("hills", top=600, color="#4a5a3a"), E("river", y0=860, color="#7a6a50"), E("stone_bridge", x=960, y=880, scale=.55), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "A Lake Is About to Fall on Your Town. You Have 1 Hour | Could You Survive?",
    "description": "May 31, 1889. Fourteen miles above Johnstown, Pennsylvania, an old earthen dam holds back a huge lake owned by a club of rich men, and the warnings start coming over the telegraph wire. Nobody listens. Then, just after 3 PM, the South Fork Dam breaks and 20 million tons of water roar down the valley. The Johnstown Flood, minute by minute: the train whistle, the wall of wreckage, the roof that becomes a raft, the Stone Bridge and the fire. An animated survival story. A fictional survivor in a real disaster: the events, times and numbers are real (sources checked).\n\nWhen that third warning came, would YOU have run? Tell me in the comments 👇\n\nCould You Survive: you, inside a real historical disaster, minute by minute. A new animated story every day. Subscribe so you don't miss the next one.\n\n#johnstownflood #history #animatedstory",
    "tags": ["johnstown flood", "johnstown flood 1889", "could you survive", "south fork dam", "dam break", "flood story", "history story", "animated story", "victor heiser", "whatdoyoudonow"],
    "thumb": {"part": 2, "beat": 17, "t": 0.6, "text": "1 HOUR TO LIVE",
              "scene": S(*wave(front=1150, top=200, extra_back=[E("storefronts", x=1400, y=900, seed=8, count=4, dark=True)]),
                         you(1550, 1500, sc=2.7, shock=True, facing="left", pose="scared", item="letter"), zoom=(1.0, 1.0), vignette=.2)},
}

ep = {"episode": 10, "title": "The Day the Lake Fell",
      "series": {"name": "COULD YOU SURVIVE", "label": "JOHNSTOWN · 1889", "file": "Story_010_The_Day_the_Lake_Fell",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "COULD YOU SURVIVE"},
      "youtube": youtube,
      "summary": "Fictional 16-year-old telegraph messenger in Johnstown PA, 31 May 1889. Rain all night, rivers rise ~18 in/hour, schools close 10 AM. Lake Conemaugh 14 miles up the valley, owned by the South Fork Fishing and Hunting Club (Pittsburgh rich men, Carnegie, Frick), held by an earthen dam. Warnings over the wire at 1:00, 1:52 (water running over the dam), 2:45 ('may possibly go'); earlier false alarms, the town waits 'with its hands in its pockets'. Engineer John Hess's whistle. Dam breaks just after 3 (~3:10), 20 million tons, 'like a mountain coming', 80-ton locomotives, ~1 hour for 14 miles, hits at 4:07, ~10 minutes to destroy the city. House torn off, roof raft, barbed wire from the wire works, mom lost in the current, the seven-arch Stone Bridge holds, 30-acre pile, fire ~6 PM burns all night (~80 dead). Rescue by rope, mom found alive at Alma Hall. Facts: 2,209 dead, 777 never identified, Clara Barton arrives June 5 and stays 5+ months, the club called it an act of God, no legal compensation. Fact: Victor Heiser (16) rode a barn roof to the Stone Bridge, lost his parents, became a doctor credited with saving up to 2 million lives.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].replace("*", "").split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
