"""Story 006 — Could You Survive: "The Last Two Hours of the Titanic" (14–15 April 1912).
A fictional survivor in a real disaster. Every fact is listed with its source in sources.md. Generates episode.json next to this file."""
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

# ---------- cast (1912) ----------
YOU = dict(tunic="#5a6a7a", hat="cap", capColor="#4a4a52", hair="#6b4226", legs="#3a3a42", belt="#2a2a30", skin="#efd2b4")
BAKER = dict(tunic="#efe9dc", legs="#d8d2c4", belt="#c9c0ae", hair="#3a2a20", skin="#f1d9bf")      # chief baker Charles Joughin (real)
OFFICER = dict(hat="officer", tunic="#1e2638", legs="#1e2638", belt="#11141c", hair="#4a3324")
STEWARD = dict(tunic="#e8e2d4", legs="#2a2a30", belt="#2a2a30", hair="#2a1d14")
LOOKOUT = dict(hat="cap", capColor="#22242a", tunic="#2a2c34", legs="#22222a", hair="#4a3324")
LADY = dict(dress=True, hat="bonnet", tunic="#6a4a5a", capColor="#c9b48a", hair="#8a5a2a")
GENT = dict(hat="bowler", tunic="#3a3a48", legs="#2a2a30", hair="#3a2a20", beard=True)
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def cast(base):
    def f(x, y=990, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, baker, officer, steward, lookout, lady, gent = map(cast, (YOU, BAKER, OFFICER, STEWARD, LOOKOUT, LADY, GENT))
def close(fn, x=960, **kw): return fn(x, 1480, 2.8, **kw)
def crowd(n=10, **kw):
    d = dict(count=n, y0=960, y1=1060, size=.9); d.update(kw); return E("crowd", **d)

SEA_N = "#162434"
# ---------- backgrounds ----------
def ocean(sky="darknight", top=760, seed=3, extra=(), color=SEA_N):
    els = [E("sky", sky=sky)]
    if sky in ("night", "darknight"): els.append(E("stars", seed=seed, count=160))
    return els + [E("sea", top=top, color=color)] + list(extra)
def ship(x=960, y=780, sc=.9, tilt=0, lit=True, part="whole", smoke=False, water=True, top=None, color=SEA_N, anim=None, **kw):
    el = E("liner", x=x, y=y, scale=sc, night=True, lit=lit, tilt=tilt, part=part, smoke=smoke, **kw)
    if anim: el["anim"] = anim; el["animProps"] = ["tilt"]
    out = [el]
    if water: out.append(E("rect", x0=-300, y0=top if top is not None else y, w=2600, h=600, color=color, opacity=.93))
    return out
def deck(extra=(), tilt=0, top=620, seed=5, ice=False, boats=(), davits=(300, 1300), wall=True, lamps=(700, 1700), lit=True):
    return ocean(top=top, seed=seed) + [E("boat_deck", davits=list(davits), boats=list(boats), wall=wall, lamps=list(lamps), ice=ice, tilt=tilt, lit=lit)] + list(extra)
def cabin(extra=(), water=0, tilt=0, dark=0, jackets=True):
    return [E("cabin_in", lifejackets=jackets, water=water, tilt=tilt, dark=dark)] + list(extra)
def corridor(extra=(), water=0, tilt=0, dark=0):
    return [E("corridor_in", water=water, tilt=tilt, dark=dark)] + list(extra)
def nest(extra=(), berg=False, near=False):
    els = ocean(top=700, seed=8)
    if berg: els.append(E("iceberg", x=1150, y=720, w=900 if near else 380, h=520 if near else 220, night=True, seed=4))
    return els + [E("crows_nest", x=720, y=900, ring=berg)] + list(extra)
def card(lines, size=92, lh=140, bg="#0e1218"):
    return [E("rect", color=bg), E("parchment", x=960, y=544, lines=lines, size=size, lh=lh)]
def amap(step, labels=()):
    base = [{"t": "SOUTHAMPTON", "x": 560, "y": 60}, {"t": "NEW YORK", "x": -500, "y": 100}]
    return [E("rect", color="#0e1218"), E("atlantic_map", x=960, y=544, step=step, labels=base + list(labels))]
def wireless(extra=()):
    return [E("wireless_in", spark=True)] + list(extra)
def water(extra=(), top=560, seed=12, count=16, sky="darknight"):
    return ocean(sky=sky, top=top, seed=seed + 1) + [E("debris", top=top + 30, count=count, seed=seed)] + list(extra)
def boatview(extra=(), top=700, seed=9):
    return ocean(top=top, seed=seed) + list(extra)

L0 = "APRIL 14, 1912"

# ===================== CHAPTER 1 =====================
P1 = [
    B("You feel the ship *shudder*. A long, low scrape under your feet. And then, nothing.",
      S(*cabin(extra=[close(you, shock=True, facing="left")], dark=.35), zoom=(1.0, 1.12), focus=[960, 520], shake=2)),
    B("It's eleven forty PM. You're on the *Titanic*.",
      S(*ocean(extra=ship(sc=.95, y=790)), label="11:40 PM", zoom=(1.12, 1.0))),
    B("In two hours and forty minutes, this ship will be at the bottom of the ocean. And you have to get *off* it.",
      S(*ocean(top=700, extra=ship(sc=.6, y=720, x=1050, tilt=9, top=720)), overlay="2 HOURS 40 MINUTES.", overlayAt=.35, zoom=(1.0, 1.1))),
    B("This is the story of those two hours and forty minutes. Minute by *minute*.",
      S(E("rect", color="#05070c"), E("clockface", x=960, y=520, hour=11, minute=40, scale=1.6), label="11:40 PM", zoom=(1.0, 1.1))),
    B("Four days ago, on April tenth, nineteen twelve, you walked on board in *Southampton*, England.",
      S(E("sky", sky="day"), E("cloud", x=500, y=200, w=420, opacity=.8), E("sea", top=780, color="#3f6b86"), E("liner", x=1150, y=800, scale=.85, smoke=True), E("rect", x0=-300, y0=900, w=2600, h=300, color="#7a7068"), E("rect", x0=-300, y0=900, w=2600, h=14, color="#5a524a"), you(420, 990, pose="walk", anim=[mv("x", 300, 520)]), crowd(5, x0=700, x1=1700, y0=985, y1=1040, size=.8), label="APRIL 10, 1912", zoom=(1.0, 1.06))),
    B("Her first trip ever. To New *York*.",
      S(*amap(1), zoom=(1.0, 1.06))),
    B("You're nineteen. You spent almost everything you had on a third-class ticket, to start a new life in *America*.",
      S(*cabin(extra=[you(1100, 880, sc=1.15, pose="sit", smile=True), E("item", kind="backpack", x=1300, y=880, scale=.8)], jackets=False), zoom=(1.0, 1.08))),
    B("Everyone says this ship is the safest in the *world*.",
      S(*corridor(extra=[gent(700, 1000, smile=True), lady(1180, 1000, facing="left", smile=True)]), zoom=(1.0, 1.06))),
    B("She is nearly nine hundred feet long. Taller than a building. Brand *new*.",
      S(E("sky", sky="dusk"), E("sea", top=820, color="#3a4e66"), E("liner", x=960, y=840, scale=1.15, lit=True, smoke=True), E("rect", x0=-300, y0=840, w=2600, h=400, color="#3a4e66", opacity=.93), pan=[[200, 0], [-200, 0]], zoom=(1.15, 1.15))),
    B("You fell asleep tonight thinking about New York. About the *skyline*.",
      S(*cabin(dark=.45, jackets=False, extra=[E("bed", x=1200, y=880, sleeper=True, scale=.9)]), zoom=(1.0, 1.08))),
    B("The night is freezing. And the sea is so flat, it shines like *glass*.",
      S(*ocean(top=640, extra=[E("liner", x=1500, y=660, scale=.45, night=True, lit=True), E("rect", x0=-300, y0=660, w=2600, h=600, color=SEA_N, opacity=.93)]), zoom=(1.0, 1.08), pan=[[60, 0], [-60, 0]])),
    B("And that's the *problem*.",
      S(*ocean(top=640, seed=11), overlay="NO WAVES.", overlayAt=.3, zoom=(1.0, 1.1))),
    B("With no waves breaking around it, an iceberg in the dark is almost *invisible*.",
      S(*ocean(top=700, seed=12, extra=[E("iceberg", x=960, y=720, w=520, h=300, night=True, seed=9, opacity=.55)]), zoom=(1.0, 1.12), focus=[960, 600])),
    B("By seven thirty that evening, the Titanic had already received five warnings about ice from other *ships*.",
      S(*card(["ICE WARNINGS", {"t": "5 BY 7:30 PM", "red": True}]), zoom=(1.0, 1.08))),
    B("Up in the crow's nest, lookout Frederick Fleet sees something blacker than the sea, right in front of the *ship*.",
      S(*nest(berg=True, extra=[lookout(640, 900, sc=1.05), lookout(820, 900, sc=1.05, shock=True)]), zoom=(1.0, 1.1), focus=[900, 600])),
    B("He rings the bell three times. He grabs the phone. Iceberg, right *ahead*.",
      S(*nest(berg=True, near=True, extra=[lookout(640, 900, sc=1.05, shout=True, pose="point"), lookout(820, 900, sc=1.05, shock=True, pose="scared")]), zoom=(1.0, 1.14), focus=[960, 560], shake=2)),
    B("For more than thirty seconds, the men on the bridge can only hold their *breath*.",
      S(E("rect", color="#05070c"), E("clockface", x=960, y=520, hour=11, minute=39, scale=1.4), P(560, 1460, 2.6, **dict(OFFICER, shock=True, facing="right")), label="11:39 PM", zoom=(1.0, 1.12), focus=[960, 520])),
    B("The ship turns. Slowly. Too *slowly*.",
      S(*ocean(top=720, seed=14, extra=[E("iceberg", x=1500, y=740, w=700, h=420, night=True, seed=4)] + ship(x=700, y=750, sc=.7, top=750)), zoom=(1.0, 1.12), focus=[1100, 600])),
    B("The ice scrapes along her side, below the *water*.",
      S(*ocean(top=600, seed=15, extra=[E("liner", x=700, y=620, scale=1.6, night=True, lit=True), E("iceberg", x=1550, y=620, w=600, h=500, night=True, seed=6), E("rect", x0=-300, y0=620, w=2600, h=600, color=SEA_N, opacity=.8)]), zoom=(1.0, 1.08), shake=3)),
    B("Chunks of ice fall onto the front deck. Some passengers laugh, and start playing *soccer* with them.",
      S(*deck(ice=True, seed=16, boats=(), davits=(300,), wall=False, lamps=(500, 1500), extra=[gent(700, 1010, smile=True, pose="walk", anim=[mv("x", 600, 760)]), you(1250, 1010, facing="left")]), zoom=(1.0, 1.08))),
    B("Nobody on board is *scared*.",
      S(*ocean(top=700, seed=17, extra=ship(sc=.75, y=720, top=720, x=900)), overlay="NOBODY IS SCARED.", overlayAt=.3, zoom=(1.0, 1.06))),
    B("Most people just go back to their cabins. Back to bed. You almost do the *same*.",
      S(*corridor(extra=[crowd(6, x0=500, x1=1400, y0=950, y1=1010, pose="walk", facing="left"), you(1250, 1010, facing="left")]), zoom=(1.06, 1.0))),
    B("But down in your cabin, at the front of the ship, the floor feels *wrong*.",
      S(*cabin(tilt=2, extra=[you(900, 880, shock=True)]), zoom=(1.0, 1.1))),
    B("You stand still and listen. The engines have *stopped*.",
      S(*corridor(dark=.2, extra=[close(you, facing="right", shock=True)]), overlay="SILENCE.", overlayAt=.55, zoom=(1.0, 1.1), focus=[960, 520])),
    B("It's leaning. Just a little. Toward the *front*.",
      S(*cabin(tilt=4, extra=[E("item", kind="water", x=1600, y=540, scale=.6, rot=4)]), zoom=(1.0, 1.14), focus=[1500, 560])),
    B("You open the door. And in the corridor, a steward is walking fast, carrying *lifejackets*.",
      S(*corridor(tilt=2, extra=[steward(960, 1000, pose="walk", lifejacket=True, anim=[mv("x", 1200, 900)])]), zoom=(1.0, 1.06))),
    B("He doesn't smile. He just says one *sentence*.",
      S(*cabin(tilt=3, extra=[close(steward, lifejacket=True, facing="left")]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Put this on. And go up to the boat deck. *Now*.",
      S(*corridor(tilt=3, extra=[you(960, 1000, lifejacket=True, shock=True, pose="run", anim=[mv("x", 900, 1060)])]), overlay="GO UP. NOW.", overlayAt=.45, zoom=(1.0, 1.1), focus=[960, 600])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("You run up the stairs. And on every deck, you hear the same *word*.",
      S(E("stairwell", floorNumber="D", wall="#e8e0cc"), you(960, 960, pose="run", lifejacket=True), zoom=(1.0, 1.08), shake=1)),
    B("Unsinkable. They keep saying it. The ship is *unsinkable*.",
      S(*ocean(top=700, seed=19, extra=ship(sc=.8, y=720, top=720, tilt=2)), overlay="UNSINKABLE?", overlayAt=.4, zoom=(1.0, 1.08))),
    B("But the man who designed her, Thomas Andrews, has just been down to see the *damage*.",
      S(*corridor(tilt=4, water=.12, extra=[gent(960, 1000, beard=False, hat="none", hair="#2a1d14", pose="walk", anim=[mv("x", 1100, 860)])]), zoom=(1.0, 1.08))),
    B("He tells the captain the ship will not stay afloat for more than two *hours*.",
      S(*card(["ANDREWS:", {"t": "NOT MORE THAN", "red": True}, {"t": "2 HOURS", "red": True}]), zoom=(1.0, 1.1))),
    B("You step out onto the boat deck. The cold hits you like a *slap*.",
      S(*deck(seed=21, boats=(1440,), extra=[you(860, 1010, lifejacket=True, shock=True)]), zoom=(1.0, 1.06))),
    B("Twenty lifeboats. That's all there *is*.",
      S(*ocean(top=700, seed=22, extra=ship(x=960, y=740, sc=1.15, top=740)), overlay="20 LIFEBOATS.", overlayAt=.35, zoom=(1.0, 1.12), focus=[960, 420])),
    B("Enough for one thousand one hundred seventy-eight people. And there are about two thousand two hundred people on this *ship*.",
      S(*card(["LIFEBOAT SEATS: 1,178", {"t": "ON BOARD: ~2,200", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("Do the math. More than half of you are not getting a *seat*.",
      S(*deck(seed=23, boats=(1440,), extra=[close(you, lifejacket=True, shock=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("You think about your mother, waving at the dock. You promised to write the second you *landed*.",
      S(E("sky", sky="day"), E("sea", top=800, color="#3f6b86"), E("liner", x=1450, y=820, scale=.5, smoke=True), E("rect", x0=-300, y0=860, w=2600, h=300, color="#7a7068"), E("rect", x0=-300, y0=860, w=2600, h=14, color="#5a524a"), lady(700, 1000, 1.1, pose="raise", hat="bonnet", tunic="#5a4a5a"), zoom=(1.0, 1.06), tint=["#f2d29a", .12])),
    B("Near the boats, a man in white is carrying bread. Loaves and loaves of *bread*.",
      S(*deck(seed=24, boats=(1440,), extra=[baker(760, 1010, pose="walk", item="bowl", anim=[mv("x", 600, 820)]), you(1200, 1010, facing="left", lifejacket=True)]), zoom=(1.0, 1.06))),
    B("It's Charles Joughin, the chief *baker*.",
      S(*ocean(top=640, seed=25, extra=ship(x=900, y=1150, sc=2.4, top=1150) + [close(baker, smile=True, facing="right")]), label="CHARLES JOUGHIN, CHIEF BAKER", zoom=(1.0, 1.1), focus=[960, 520])),
    B("He sent his thirteen bakers up here with four loaves each. Food for the *lifeboats*.",
      S(*card(["13 BAKERS", {"t": "4 LOAVES EACH", "red": True}]), zoom=(1.0, 1.08))),
    B("At twelve forty, the first lifeboat on your side goes down. Lifeboat number *seven*.",
      S(*ocean(top=640, seed=26, extra=ship(x=960, y=900, sc=1.9, top=900) + [E("lifeboat", x=1000, y=760, people=7, ropes=True, num="7", night=True, anim=[mv("y", 640, 800)])]), label="12:40 AM", zoom=(1.0, 1.06))),
    B("It can carry sixty-five people. It leaves with only twenty-*eight*.",
      S(*card(["LIFEBOAT 7", "SEATS: 65", {"t": "ON BOARD: 28", "red": True}]), zoom=(1.0, 1.1))),
    B("Because nobody wants to get in. The ship is warm. And bright. And it doesn't look like it's *sinking*.",
      S(*deck(seed=27, boats=(1440,), extra=[lady(700, 1010, facing="right"), gent(860, 1010, facing="left", smile=True), officer(1250, 1010, pose="point", facing="left")]), zoom=(1.0, 1.06))),
    B("The boats hang seventy feet above the black water. That *scares* people more than the ship does.",
      S(*ocean(top=640, seed=28, extra=ship(x=960, y=1100, sc=2.6, top=1100) + [E("lifeboat", x=700, y=300, people=0, ropes=True, night=True), E("rect", x0=-300, y0=1000, w=2600, h=200, color=SEA_N)]), zoom=(1.0, 1.1), focus=[700, 400])),
    B("An officer looks right at you. Women and children first, he says. You're not either *one*.",
      S(*deck(seed=29, boats=(1440,), extra=[close(officer, facing="left", angry=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Then, a hiss. And a white light explodes over your *head*.",
      S(*ocean(top=720, seed=30, extra=[E("rocket", x=960, y=260, period=3.0, phase=1.0)] + ship(x=960, y=900, sc=1.2, top=900)), zoom=(1.0, 1.08), shake=1)),
    B("Distress rockets. About eight of them, fired one after *another*.",
      S(*ocean(top=700, seed=31, extra=[E("rocket", x=600, y=240, period=3.2), E("rocket", x=1400, y=300, period=3.2, phase=1.6)] + ship(x=960, y=720, sc=.6, top=720, tilt=3)), label="12:45 AM", zoom=(1.0, 1.06))),
    B("And far away on the horizon, you can see the lights of another *ship*.",
      S(*ocean(top=640, seed=32, extra=[E("liner", x=1500, y=650, scale=.12, night=True, lit=True, funnels=1, masts=False), E("rect", x0=-300, y0=650, w=2600, h=600, color=SEA_N, opacity=.93), you(700, 1000, sc=1.4, facing="right", lifejacket=True, pose="point")]), zoom=(1.0, 1.12), focus=[1300, 620])),
    B("It's the Californian. Its crew sees the rockets. All eight of *them*.",
      S(*ocean(top=640, sky="darknight", seed=33, extra=[E("liner", x=960, y=700, scale=.55, night=True, lit=True, funnels=1, masts=True, boats=False), E("rect", x0=-300, y0=700, w=2600, h=600, color=SEA_N, opacity=.93)]), label="SS CALIFORNIAN", zoom=(1.0, 1.08))),
    B("Its radio operator has already gone to bed. And the Californian does not *come*.",
      S(*wireless(extra=[E("wireless_in", spark=False, dark=.6)]), overlay="NOBODY COMES.", overlayAt=.5, zoom=(1.0, 1.08))),
    B("A British inquiry later said, if she had come, she might have saved many, if not all, of the lives that were *lost*.",
      S(*card(["BRITISH INQUIRY:", {"t": "\"MANY IF NOT ALL\"", "red": True}], size=86), zoom=(1.0, 1.08))),
    B("Meanwhile, the Titanic's own radio men keep calling for help. Over and *over*.",
      S(*wireless(extra=[P(960, 900, 1.15, **dict(STEWARD, tunic="#2a2c34", pose="hold", facing="right"))]), zoom=(1.0, 1.1), focus=[1000, 560])),
    B("And on deck, the band starts to play. Happy songs. As if nothing is *wrong*.",
      S(*deck(seed=34, boats=(), davits=(1500,), extra=[P(600, 1010, 1.05, **dict(STEWARD, tunic="#22262e", item="staff", pose="hold")), P(820, 1010, 1.05, **dict(STEWARD, tunic="#22262e", pose="hold")), P(1040, 1010, 1.05, **dict(STEWARD, tunic="#22262e", pose="hold", facing="left"))]), zoom=(1.0, 1.06))),
    B("You squeeze the cork blocks of your lifejacket. It will keep you floating. But it won't keep you *warm*.",
      S(*ocean(top=620, seed=36, extra=[close(you, lifejacket=True, pose="hold", facing="right")]), zoom=(1.0, 1.1), focus=[960, 560])),
    B("You look down. The front of the ship is already lower than the *back*.",
      S(*ocean(top=700, seed=35, extra=ship(x=960, y=720, sc=.75, top=720, tilt=6, anim=[mv("tilt", 5, 7)])), zoom=(1.0, 1.1))),
    B("And the water is starting to climb the *stairs*.",
      S(*corridor(tilt=6, water=.3, dark=.15, extra=[]), overlay="THE WATER IS CLIMBING.", overlayAt=.4, zoom=(1.0, 1.12), shake=1)),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("The tilt is getting *worse*. Every minute, the deck leans a little more.",
      S(*ocean(top=700, seed=41, extra=ship(x=960, y=720, sc=.75, top=720, tilt=9, anim=[mv("tilt", 8, 10)])), zoom=(1.0, 1.08))),
    B("Now the crowd understands. And everyone wants a *boat*.",
      S(*deck(seed=42, tilt=5, boats=(1440,), extra=[crowd(12, x0=200, x1=1700, y0=980, y1=1060, pose="run", facing="right", shout=True)]), zoom=(1.0, 1.06), shake=2)),
    B("A woman grabs your arm. Have you seen my husband? You shake your head. You don't know what to *say*.",
      S(*corridor(tilt=6, water=.25, dark=.15, extra=[lady(820, 1000, shock=True, pose="hold", facing="right"), you(1100, 1000, lifejacket=True, facing="left")]), zoom=(1.0, 1.08))),
    B("Boat after boat drops into the dark. Some of them still have empty *seats*.",
      S(*boatview(top=680, seed=43, extra=[E("lifeboat", x=600, y=820, people=10, night=True, oars=True), E("lifeboat", x=1350, y=760, people=6, night=True, oars=True, phase=2, scale=.7)]), zoom=(1.0, 1.06))),
    B("At two oh five, the last lifeboat is lowered. And you are still *standing* here.",
      S(*deck(seed=44, tilt=7, boats=(), davits=(300, 1300), extra=[close(you, lifejacket=True, shock=True)]), label="2:05 AM", zoom=(1.0, 1.12), focus=[960, 520])),
    B("Around you, more than a thousand people are still on *board*.",
      S(*ocean(top=700, seed=45, extra=ship(x=960, y=720, sc=.75, top=720, tilt=11)), overlay="NO BOATS LEFT.", overlayAt=.4, zoom=(1.0, 1.08))),
    B("You look for the baker. And you find him doing something *strange*.",
      S(*corridor(tilt=7, water=.35, dark=.25, extra=[you(960, 1000, lifejacket=True, pose="walk", anim=[mv("x", 1100, 900)])]), zoom=(1.08, 1.0))),
    B("He's throwing deck chairs over the rail. One after another. About fifty of *them*.",
      S(*deck(seed=47, tilt=7, boats=(), davits=(1500,), wall=False, lamps=(400,), extra=[baker(800, 1010, pose="raise", facing="right"), E("deckchair", x=1150, y=620, scale=.8, rot=40, anim=[mv("y", 620, 900), mv("rot", 40, 140)]), E("deckchair", x=1000, y=1000, scale=.9)]), zoom=(1.0, 1.06))),
    B("Why? you ask. Something to hold on to, he says. Wood *floats*.",
      S(*ocean(top=600, seed=48, extra=[close(baker, facing="left", smile=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Then he gives you the best advice of your *life*.",
      S(*deck(seed=49, tilt=8, boats=(), davits=(1300,), wall=True, extra=[baker(780, 1010, facing="right", pose="point"), you(1120, 1010, facing="left", lifejacket=True)]), zoom=(1.0, 1.08))),
    B("Stay out of the water as long as you can. Go to the back. The back goes *last*.",
      S(*card(["STAY OUT OF THE WATER.", {"t": "GO TO THE BACK.", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("Because the water is twenty-eight degrees Fahrenheit. Below *freezing*.",
      S(E("rect", color="#0a1a2a"), E("bigtext", x=960, y=640, text="28°F", size=320, color="#bfe6ff"), E("bigtext", x=960, y=820, text="(-2°C)", size=110, color="#8fb6cf"), label="WATER TEMPERATURE", zoom=(1.0, 1.1))),
    B("Most people who fall into water that cold don't last long. The cold *kills*.",
      S(*water(top=560, seed=51, count=10, extra=[E("floater", x=960, y=820, scale=1.2, shock=True, breath=True)]), zoom=(1.0, 1.08))),
    B("You stare at the black water, and you make a decision. You will not jump. Not *yet*.",
      S(*ocean(top=560, seed=150, extra=[E("debris", top=600, count=5, seed=4), close(you, lifejacket=True, facing="right", angry=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("So you climb. Up the leaning deck, toward the back of the ship. Hundreds of people are doing the *same*.",
      S(*deck(seed=52, tilt=12, boats=(), davits=(300, 1300), wall=False, extra=[crowd(10, x0=200, x1=1700, y0=980, y1=1050, pose="walk", facing="left"), you(1100, 1010, pose="walk", facing="left", lifejacket=True)]), zoom=(1.0, 1.06))),
    B("Your shoes slip on the wet wood. You grab a rail. Then a rope. Then the next *rail*.",
      S(E("sky", sky="darknight"), E("stars", seed=152, count=160), E("rect", x0=-300, y0=700, w=2800, h=16, color="#e8e2d4", rot=-14), E("rect", x0=-300, y0=760, w=2800, h=600, color="#6a5a48", rot=-14), you(960, 1400, 2.4, lifejacket=True, pose="raise", facing="left", shock=True), zoom=(1.0, 1.1), shake=1)),
    B("The lights flicker. Then they go *out*.",
      S(*ocean(top=700, seed=53, extra=ship(x=960, y=720, sc=.8, top=720, tilt=15, lit=False)), zoom=(1.0, 1.08), tint=["#000000", .3])),
    B("The front of the ship is underwater now. And the back is rising into the *sky*.",
      S(*ocean(top=700, seed=54, extra=ship(x=900, y=720, sc=.8, top=720, tilt=22, lit=True, anim=[mv("tilt", 18, 24)])), zoom=(1.0, 1.1), shake=2)),
    B("The deck is so steep now that people are sliding down it, toward the water at the *front*.",
      S(*deck(seed=154, tilt=20, boats=(), davits=(), wall=False, lamps=(1500,), extra=[crowd(7, x0=300, x1=1500, y0=980, y1=1040, pose="scared")]), zoom=(1.0, 1.08), shake=3)),
    B("You hear a sound like thunder from deep inside the ship. A crashing, ripping *roar*.",
      S(*ocean(top=700, seed=55, extra=ship(x=900, y=720, sc=.85, top=720, tilt=25, lit=False)), zoom=(1.0, 1.14), shake=4)),
    B("At about two fifteen, the Titanic snaps in *half*.",
      S(*ocean(top=700, seed=56, extra=[E("liner", x=760, y=720, scale=.75, night=True, lit=False, part="stern", tilt=12, anim=[mv("tilt", 6, 20)], animProps=["tilt"]), E("liner", x=900, y=760, scale=.75, night=True, lit=False, part="bow", tilt=40), E("rect", x0=-300, y0=720, w=2600, h=600, color=SEA_N, opacity=.95)]), label="2:15 AM", zoom=(1.0, 1.1), shake=5)),
    B("The back half rises higher and higher. Almost straight *up*.",
      S(*ocean(top=620, seed=57, extra=[E("liner", x=1060, y=640, scale=.7, night=True, lit=False, part="stern", tilt=55, anim=[mv("tilt", 30, 62)], animProps=["tilt"]), E("rect", x0=-300, y0=640, w=2600, h=600, color=SEA_N, opacity=.96)]), zoom=(1.0, 1.1))),
    B("You hold the rail with both hands. And you see the baker right next to you, calm, like he's waiting for a *train*.",
      S(E("sky", sky="darknight"), E("stars", seed=58, count=160), E("rect", x0=500, y0=-300, w=40, h=1600, color="#e8e2d4", rot=0), you(780, 1300, 2.2, lifejacket=True, shock=True, pose="hold", facing="right"), baker(1200, 1300, 2.2, facing="left"), zoom=(1.0, 1.08), shake=2)),
    B("Later, he said he'd had a drink. And that he barely felt the *cold*.",
      S(*ocean(top=640, seed=59, extra=[close(baker, smile=True, facing="left", item="cup")]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("The stern slides down. Faster. The sea comes up to meet *you*.",
      S(*ocean(top=600, seed=60, extra=[E("liner", x=1060, y=620, scale=.9, night=True, lit=False, part="stern", tilt=60, anim=[mv("y", 620, 1100)]), E("rect", x0=-300, y0=620, w=2600, h=600, color=SEA_N, opacity=.97)]), zoom=(1.0, 1.12), shake=3)),
    B("It's two twenty AM. The Titanic is *gone*.",
      S(*ocean(top=620, seed=61, extra=[E("debris", top=650, count=12, seed=8)]), label="2:20 AM", overlay="GONE.", overlayAt=.5, zoom=(1.0, 1.06))),
    B("And you are in the *water*.",
      S(*water(top=520, seed=62, count=12, extra=[E("floater", x=960, y=800, scale=1.5, shock=True, breath=True, skin=YOU["skin"], hair=YOU["hair"])]), zoom=(1.0, 1.14), focus=[960, 560], shake=2)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("The cold is not like cold. It's like being stabbed by a thousand *knives*.",
      S(*water(top=480, seed=71, count=10, extra=[E("floater", x=960, y=1000, scale=2.6, shock=True, breath=True, skin=YOU["skin"], hair=YOU["hair"])]), zoom=(1.0, 1.08), focus=[960, 600], shake=2)),
    B("You can't breathe. Your chest locks. Your hands stop *working*.",
      S(E("rect", color="#04070c"), E("floater", x=960, y=1200, scale=3.2, shock=True, breath=True, skin=YOU["skin"], hair=YOU["hair"]), overlay="BREATHE.", overlayAt=.6, zoom=(1.0, 1.1), tint=["#0a1a2a", .2])),
    B("All around you, people are shouting for help. Hundreds of *voices*.",
      S(*water(top=560, seed=73, count=12, extra=[E("floater", x=x, y=y, scale=s, shock=True, phase=i, hair=h) for i, (x, y, s, h) in enumerate(((300, 760, .8, "#2a1d14"), (620, 820, .9, "#8a5a2a"), (1300, 780, .8, "#b9a37a"), (1600, 860, 1.0, "#3a2a20"), (980, 900, 1.1, YOU["hair"])))]), zoom=(1.0, 1.06))),
    B("The lifeboats are out there in the dark. But almost none of them come *back*.",
      S(*boatview(top=640, seed=74, extra=[E("lifeboat", x=1400, y=700, people=12, night=True, scale=.5), E("lifeboat", x=500, y=720, people=9, night=True, scale=.4, phase=1)]), zoom=(1.0, 1.1), focus=[960, 600])),
    B("Your lifejacket keeps you up. But the baker was right. Out here, you have *minutes*.",
      S(*water(top=520, seed=75, count=14, extra=[E("floater", x=800, y=880, scale=1.4, breath=True, skin=YOU["skin"], hair=YOU["hair"])]), zoom=(1.0, 1.08))),
    B("You can't feel your feet anymore. You can barely feel your *face*.",
      S(E("rect", color="#05070c"), E("clockface", x=960, y=520, hour=2, minute=30, scale=1.4), label="2:30 AM", zoom=(1.0, 1.1), tint=["#0a1a2a", .25])),
    B("You grab a deck chair. One of his. And you kick toward a dark *shape*.",
      S(*water(top=540, seed=76, count=8, extra=[E("deckchair", x=860, y=880, scale=1.1, rot=-10), E("floater", x=700, y=900, scale=1.3, breath=True, skin=YOU["skin"], hair=YOU["hair"]), E("lifeboat", x=1500, y=700, capsized=True, w=520, night=True)]), zoom=(1.0, 1.06), pan=[[0, 0], [-80, 0]])),
    B("It's a lifeboat. Upside *down*.",
      S(*boatview(top=600, seed=77, extra=[E("lifeboat", x=960, y=760, capsized=True, w=900, night=True)]), label="COLLAPSIBLE B", zoom=(1.0, 1.1))),
    B("It's called Collapsible B. It landed upside down when the ship went under. And about thirty men are standing on top of *it*.",
      S(*boatview(top=600, seed=78, extra=[E("lifeboat", x=960, y=780, capsized=True, w=1100, night=True), crowd(14, x0=500, x1=1420, y0=700, y1=712, size=.55, pose="stand")]), zoom=(1.0, 1.08))),
    B("Two hands pull you up. You're on. Soaking. Shaking. But out of the *water*.",
      S(*boatview(top=640, seed=79, extra=[E("lifeboat", x=960, y=900, capsized=True, w=1500, night=True), you(820, 820, 1.3, lifejacket=True, pose="crouch", shock=True), P(1080, 820, 1.3, **dict(LOOKOUT, pose="hold", facing="left"))]), zoom=(1.0, 1.08))),
    B("An officer takes charge. Charles Lightoller. Lean left. Lean right. Keep her *balanced*.",
      S(*boatview(top=640, seed=80, extra=[E("lifeboat", x=960, y=920, capsized=True, w=1500, night=True), officer(960, 830, 1.35, pose="point", shout=True)]), label="2ND OFFICER LIGHTOLLER", zoom=(1.0, 1.1), focus=[960, 560])),
    B("If the boat tips, everyone goes back into the sea. So for hours, you stand perfectly *still*.",
      S(*boatview(top=640, seed=81, extra=[E("lifeboat", x=960, y=900, capsized=True, w=1500, night=True), crowd(10, x0=380, x1=1540, y0=820, y1=832, size=.75, pose="stand")]), zoom=(1.06, 1.0))),
    B("In the water beside the boat, a man is holding on. His legs still in the sea. Another cook holds his *hand*.",
      S(*water(top=560, seed=82, count=6, extra=[E("lifeboat", x=960, y=760, capsized=True, w=1300, night=True), E("floater", x=1300, y=860, scale=1.2, belt=False, tunic="#efe9dc", hair=BAKER["hair"], breath=True)]), zoom=(1.0, 1.1), focus=[1200, 640])),
    B("It's the *baker*.",
      S(*water(top=560, seed=83, count=4, extra=[E("floater", x=960, y=1000, scale=2.6, belt=False, tunic="#efe9dc", hair=BAKER["hair"], skin=BAKER["skin"], breath=True)]), zoom=(1.0, 1.08), focus=[960, 600])),
    B("The men on the boat pray out loud. Over and over. Hour after *hour*.",
      S(*boatview(top=640, seed=84, extra=[E("lifeboat", x=960, y=900, capsized=True, w=1500, night=True), crowd(10, x0=380, x1=1540, y0=820, y1=832, size=.75, pose="kneel")]), zoom=(1.0, 1.06))),
    B("Some of them don't make it until *morning*.",
      S(*ocean(top=640, seed=85, sky="night"), overlay="NOT EVERYONE.", overlayAt=.4, zoom=(1.0, 1.06))),
    B("Then, around four AM, a light appears on the *horizon*.",
      S(*ocean(top=640, seed=86, sky="dawn", color="#2a3a4e", extra=[E("liner", x=1500, y=650, scale=.18, night=True, lit=True, funnels=1, masts=False), E("rect", x0=-300, y0=650, w=2600, h=600, color="#2a3a4e", opacity=.93)]), label="4:00 AM", zoom=(1.0, 1.1), focus=[1400, 600])),
    B("It's the Carpathia. She heard the radio calls, fifty-eight miles away, and raced through the *night*.",
      S(*ocean(top=680, sky="dawn", color="#3a4e66", seed=87, extra=[E("iceberg", x=380, y=700, w=420, h=240, seed=3), E("liner", x=1250, y=700, scale=.6, lit=True, funnels=1, funnelColor="#c9502a", smoke=True), E("rect", x0=-300, y0=700, w=2600, h=600, color="#3a4e66", opacity=.93)]), label="RMS CARPATHIA", zoom=(1.0, 1.06))),
    B("Her captain, Arthur Rostron, was later given a Congressional Gold Medal for this *rescue*.",
      S(*card(["CAPT. ARTHUR ROSTRON", {"t": "CONGRESSIONAL GOLD MEDAL", "red": True}], size=80), zoom=(1.0, 1.08))),
    B("Lightoller blows a whistle. Two lifeboats row over. And you are pulled into one of *them*.",
      S(*boatview(top=640, seed=88, extra=[E("lifeboat", x=1300, y=820, capsized=True, w=900, night=True), E("lifeboat", x=600, y=860, people=8, night=True, oars=True, num="12")]), zoom=(1.0, 1.06))),
    B("By morning, the Carpathia has picked up about seven hundred survivors. More than fifteen hundred people did not *survive*.",
      S(*card(["SURVIVORS: ~700", {"t": "LOST: MORE THAN 1,500", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("You survived because you stayed out of the water until the very last *second*.",
      S(E("sky", sky="dawn"), E("sea", top=720, color="#5a7a94"), E("liner", x=1350, y=740, scale=.55, funnels=1, funnelColor="#c9502a", lit=False), E("rect", x0=-300, y0=740, w=2600, h=600, color="#5a7a94", opacity=.93), E("lifeboat", x=700, y=960, w=900, people=9, oars=True, num="12"), zoom=(1.0, 1.06))),
    B("And here's the part that still sounds *impossible*.",
      S(*ocean(top=640, seed=89, sky="dawn", color="#3a4e66"), zoom=(1.08, 1.0))),
    B("The baker, Charles Joughin, said he was in that freezing water for about two *hours*.",
      S(*card(["CHARLES JOUGHIN", {"t": "~2 HOURS IN THE WATER", "red": True}, "(HIS OWN WORDS)"], size=80, lh=130), zoom=(1.0, 1.08))),
    B("Historians doubt it was really that long. But he lived. With badly swollen *feet*.",
      S(E("sky", sky="day"), E("sea", top=620, color="#3f6b86"), E("boat_deck", night=False, davits=[300], boats=[], wall=True, lit=False, rail=700), baker(900, 1010, 1.2, smile=True, pose="walk", anim=[mv("x", 820, 1000)]), label="ON BOARD THE CARPATHIA", zoom=(1.0, 1.06))),
    B("He died in Paterson, New Jersey, in nineteen fifty-six. At seventy-*eight*.",
      S(*card(["CHARLES JOUGHIN", "DIED 1956", {"t": "PATERSON, NEW JERSEY", "red": True}], size=84), zoom=(1.0, 1.08))),
    B("So tell me. When that first lifeboat left with thirty-seven empty seats, would you have gotten *in*?",
      S(*ocean(top=640, seed=90, extra=ship(x=960, y=900, sc=1.9, top=900) + [E("lifeboat", x=1000, y=780, people=7, ropes=True, num="7", night=True)]), overlay="WOULD YOU GET IN?", overlayAt=.55, zoom=(1.0, 1.08))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(E("sky", sky="dawn"), E("sun", x=1500, y=640, r=70), E("sea", top=720, color="#5a7a94"), E("liner", x=960, y=740, scale=.5, funnels=1, funnelColor="#c9502a", smoke=True, anim=[mv("x", 1100, 800)]), E("rect", x0=-300, y0=740, w=2600, h=600, color="#5a7a94", opacity=.93), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "You're on the Titanic. You Have 2 Hours and 40 Minutes | Could You Survive?",
    "description": "It's 11:40 PM on April 14, 1912. The Titanic just hit an iceberg, and you have two hours and forty minutes to get off the ship. There are only 20 lifeboats for about 2,200 people. The first boat leaves with 28 people in a boat for 65. What do you do? An animated Titanic survival story, minute by minute, told by a fictional survivor. A fictional survivor in a real disaster: the events, times and numbers are real (sources checked).\n\nWould YOU have gotten into lifeboat 7 when nobody else wanted to? Tell me in the comments 👇\n\nCould You Survive: you, inside a real historical disaster, minute by minute. A new animated story every day. Subscribe so you don't miss the next one.\n\n#titanic #history #animatedstory",
    "tags": ["titanic", "could you survive the titanic", "titanic sinking", "titanic story", "1912", "charles joughin", "titanic baker", "animated story", "history", "whatdoyoudonow"],
    "thumb": {"part": 3, "beat": 17, "t": 0.6, "text": "2 HOURS 40 MINUTES",
              "scene": S(E("sky", sky="darknight"), E("stars", seed=91, count=160), E("sea", top=700, color=SEA_N), E("iceberg", x=260, y=700, w=460, h=330, night=True, seed=4),
                         E("liner", x=980, y=700, scale=.7, night=True, lit=True, tilt=12), E("rect", x0=-300, y0=700, w=2600, h=600, color=SEA_N, opacity=.93),
                         P(1640, 1500, 2.7, **dict(YOU, shock=True, lifejacket=True, facing="left", pose="scared")), zoom=(1.0, 1.0), vignette=.2)},
}

ep = {"episode": 6, "title": "The Last Two Hours of the Titanic",
      "series": {"name": "COULD YOU SURVIVE", "label": "THE TITANIC · 1912", "file": "Story_006_The_Last_Two_Hours_of_the_Titanic",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "COULD YOU SURVIVE"},
      "youtube": youtube,
      "summary": "Fictional 19-year-old third-class passenger on the Titanic. 11:40 PM 14 April 1912: lookout Fleet rings the bell three times, the ice scrapes the side, ice chunks on the deck. Steward: lifejacket, boat deck now. Andrews: not more than two hours. 20 lifeboats for 1,178 of ~2,200. Chief baker Charles Joughin brings bread to the boats. 12:40 lifeboat 7 leaves with 28 of 65 seats; women and children first; about eight rockets; the Californian sees them and does not come; the band plays. Last boat 2:05; Joughin throws ~50 deck chairs overboard and says: stay out of the water, go to the back. 28°F water. Ship breaks ~2:15, gone 2:20. You grab a deck chair and reach upturned Collapsible B (~30 men, Lightoller keeps it balanced; Joughin hangs on, a cook holds his hand). ~4 AM Carpathia (58 miles away); whistle, boats pick you up. ~700 survive, 1,500+ lost. Fact: Joughin said ~2 hours in the water, died 1956 in Paterson NJ.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].replace("*", "").split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
