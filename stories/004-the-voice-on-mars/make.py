"""Story 004 — 100 Days on Mars: "The Voice on Mars". Fiction. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001–003) ----------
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
SUIT = dict(tunic="#ece8e0", belt="#3f6fa0", legs="#d8dcde", hat="astro", suit=True, capColor="#3f6fa0", hair="#4a3324")
YOU_IN = dict(tunic="#3f6fa0", belt="#f5c842", legs="#2f3a52", hair="#4a3324")
DANA_SUIT = dict(tunic="#e8763a", belt="#1f4a7a", legs="#d9d2c4", hat="astro", suit=True, capColor="#1f4a7a", hair="#2a1a14", longHair=True, skin="#c99a72", packColor="#c9ced2")
DANA_IN = dict(tunic="#1f4a7a", belt="#e8763a", legs="#2a2a30", hair="#2a1a14", longHair=True, skin="#c99a72")
CMDR = dict(tunic="#f4f0e6", belt="#a5423a", legs="#c9ced2", hat="astro", suit=True, capColor="#a5423a", hair="#d8c08a", longHair=True, skin="#f1d9c6")
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=990, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, youin, dana, danain, cmdr = map(_c, (SUIT, YOU_IN, DANA_SUIT, DANA_IN, CMDR))

# ---------- backgrounds ----------
def mars(mode="day", top=860, seed=4, extra=(), night=None, hills=True, tracks=None, earth=None, sunX=None):
    n = night if night is not None else (.5 if mode == "night" else (.15 if mode == "dusk" else 0))
    els = [E("mars_sky", mode=mode, sun=True, **({"sunX": sunX} if sunX else {}))]
    if mode == "night": els.append(E("stars", seed=seed))
    if earth: els.append(E("earth_dot", x=earth[0], y=earth[1], label="EARTH"))
    if hills: els.append(E("hills", top=top - 40, color="#8a4a30" if n < .3 else "#4a2a22"))
    els.append(E("mars_ground", top=top, seed=seed, night=n, **({"tracks": tracks} if tracks is not None else {})))
    return els + list(extra)
def base(mode="day", x=960, y=900, sc=1.0, extra=(), front=(), seed=4, lit=None, panels=True, dust=0, dishBroken=False, breach=False, storm=0):
    n = .5 if mode == "night" else (.15 if mode == "dusk" else 0)
    els = mars(mode, seed=seed, night=n)
    if panels: els.append(E("solar_array", x=x - 640 * sc, y=y + 20, scale=.8 * sc, n=3, night=n, dust=dust))
    els.append(E("dome", x=x, y=y, scale=sc, night=n, lit=lit if lit is not None else mode in ("night", "dusk"), dust=dust, dishBroken=dishBroken, breach=breach))
    els += list(extra)
    if storm: els.append(E("dust_storm", density=storm, seed=seed))
    return els + list(front)
def hab(extra=(), **kw): return [E("hab_in", **kw)] + list(extra)
def screen(title, lines, size=58, bg="#22262e", **kw): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("console_screen", x=960, y=560, title=title, lines=lines, size=size, **kw)]
def gauge(a, b, label="OXYGEN", bg="#2a1a1a"): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("gauge", x=960, y=560, scale=1.45, value=a, label=label, animProps=["value"], anim=[mv("value", a, b)])]
def radio(wave=True, night=True, extra=()): return [E("hab_in", night=night, window=False, screens=False), E("radio_set", x=960, y=900, scale=1.6, wave=wave, night=night)] + list(extra)

# ===================== CHAPTER 1 =====================
P1 = [
    B("Day one. The oxygen alarm won't *stop*.",
      S(*hab(alarm=True, extra=[youin(1100, 1330, sc=2.7, pose="scared")]), label="DAY 1", zoom=(1.0, 1.12), focus=[1000, 560], shake=3)),
    B("You're on Mars. And you are completely *alone*.",
      S(*base(seed=7, x=1180, sc=.8, extra=[you(520, 1000, sc=.9, facing="right")]), overlay="ALONE.", overlayAt=.35, zoom=(1.12, 1.0), focus=[900, 760])),
    B("Yesterday, your three crewmates climbed into their ship and flew home. You stayed behind. On *purpose*.",
      S(*mars("dusk", seed=11, extra=[E("lander", x=1240, y=880, scale=.7, flame=True, name="ARES 4", anim=[mv("y", 880, 150, .1, 1, "in")]), you(560, 1000, sc=1.25, pose="raise")]), label="DAY 0", zoom=(1.0, 1.06))),
    B("Somebody has to keep the base running until the next crew lands. In one hundred *days*.",
      S(*base(seed=3, x=1100, sc=1.0, extra=[you(420, 1000, sc=1.2, item="wrench", pose="hold")]), overlay="100 DAYS.", overlayAt=.6, zoom=(1.0, 1.08), focus=[960, 700])),
    B("You're the first person ever to live alone on another *planet*.",
      S(*mars("day", seed=21, top=880, extra=[E("dome", x=1300, y=900, scale=.35), you(640, 1000, sc=1.7, facing="right")]), zoom=(1.18, 1.0), focus=[900, 700])),
    B("Earth calls it an experiment. You call it the best job in the solar *system*.",
      S(*base(seed=25, x=760, sc=.9, extra=[E("rover", x=1480, y=1000, scale=.7), you(1100, 1000, sc=1.25, smile=True, facing="left")]), zoom=(1.0, 1.08))),
    B("And on the very first morning, the air is running *out*.",
      S(*gauge(62, 38), zoom=(1.0, 1.1))),
    B("Your oxygen machine, the one thing that keeps you alive, has gone *dark*.",
      S(*hab(window=False, screensX=1400, extra=[E("oxy_machine", x=620, y=900, scale=1.3, broken=True), youin(1060, 990, sc=1.25, facing="left", shock=True)]), zoom=(1.0, 1.1), focus=[760, 620], tint=["#300", .18])),
    B("Outside, the air is almost all carbon dioxide. And it's far too thin to *breathe*.",
      S(*mars("day", seed=5, top=820, extra=[you(960, 1330, sc=2.7, pose="stand")]), overlay="CO₂", overlayAt=.3, zoom=(1.0, 1.08), focus=[960, 560])),
    B("So you open the panel, and you get to *work*.",
      S(*hab(window=False, screensX=1450, extra=[E("oxy_machine", x=760, y=900, scale=1.3, broken=True), youin(1080, 990, sc=1.3, facing="left", pose="crouch", item="wrench")]), zoom=(1.0, 1.14), focus=[880, 640])),
    B("It splits water into hydrogen and oxygen. Somewhere inside, a wire has burned *through*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3a3e46"), E("oxy_machine", x=960, y=1220, scale=2.6, broken=True), zoom=(1.0, 1.12), focus=[1100, 500])),
    B("Four hours later, your hands are shaking. Then the alarm goes *quiet*.",
      S(*hab(window=False, screensX=1450, extra=[E("oxy_machine", x=760, y=900, scale=1.3), youin(1120, 990, sc=1.3, facing="left", pose="sit", smile=True)]), overlay="O₂ OK", overlayAt=.4, zoom=(1.08, 1.0), focus=[900, 640])),
    B("You breathe. And you start to *count*.",
      S(*hab(tally=1, tallyX=300, extra=[youin(560, 1330, sc=2.6, pose="raise", facing="left")]), zoom=(1.0, 1.12), focus=[400, 300])),
    B("Day nine. You talk to Earth every single evening. But every message takes minutes to get there, and minutes more to come *back*.",
      S(*screen("HARBOR BASE → EARTH", ["Day 9. All systems OK.", "Oxygen: normal.", "Sending...", "", {"t": "Reply in ~40 minutes", "red": True}]), label="DAY 9", zoom=(1.0, 1.08))),
    B("So you get used to talking to *nobody*.",
      S(*hab(night=True, sky="night", extra=[youin(560, 990, sc=1.35, pose="sit", item="tablet")]), zoom=(1.0, 1.1), focus=[600, 640])),
    B("You play music. You talk to the plants. You even give the rover a name. You call it *Biscuit*.",
      S(*mars("day", seed=27, top=860, extra=[E("rover", x=1150, y=1000, scale=1.1), you(560, 1000, sc=1.3, pose="point", smile=True)]), overlay="BISCUIT.", overlayAt=.75, zoom=(1.0, 1.08))),
    B("A day here is about forty minutes longer than a day at home. You sleep in the extra *time*.",
      S(*hab(night=True, bunk=True, bunkX=1380, screens=False, windowX=700, sky="night", extra=[youin(1740, 650, sc=1.1, pose="lie", eyesClosed=True)]), zoom=(1.12, 1.2), focus=[1500, 640])),
    B("And every evening, you watch the sun go down. On Mars, the sunset is *blue*.",
      S(*mars("dusk", seed=9, top=880, sunX=1300, extra=[E("dome", x=420, y=900, scale=.5, lit=True, night=.15), you(860, 1000, sc=1.3, pose="sit", facing="right")]), zoom=(1.0, 1.1), focus=[1200, 700])),
    B("Day twenty-three. The greenhouse lights *flicker*.",
      S(E("greenhouse_in", health=.9, loop={"flicker": True}), youin(960, 1040, sc=1.35, shock=True), label="DAY 23", zoom=(1.0, 1.08))),
    B("Then they go out completely. And over the next three days, half of your plants *die*.",
      S(E("greenhouse_in", health=.25, lights=False, seed=3), zoom=(1.15, 1.0), focus=[960, 700])),
    B("You fix what you can. You save the potatoes. You lose the *tomatoes*.",
      S(E("greenhouse_in", health=.6, seed=5), youin(1200, 1040, sc=1.35, item="wrench", pose="hold", facing="left"), zoom=(1.0, 1.1), focus=[1000, 760])),
    B("Potatoes for breakfast. Potatoes for lunch. Potatoes for *dinner*.",
      S(*hab(screensX=1350, windowX=420, extra=[youin(860, 990, sc=1.3, pose="sit", item="bowl")]), zoom=(1.0, 1.1), focus=[860, 700])),
    B("That night, you cross out day thirty on the wall, and you feel almost *proud*.",
      S(*hab(night=True, tally=30, tallyX=120, screens=False, windowX=1500, sky="night", extra=[youin(1100, 1000, sc=1.3, smile=True, pose="point", facing="left")]), zoom=(1.0, 1.12), focus=[700, 380])),
    B("You sleep well that night. For the last time in a very long *time*.",
      S(*hab(night=True, bunk=True, bunkX=1380, screens=False, windowX=700, sky="night", extra=[youin(1740, 650, sc=1.1, pose="lie", eyesClosed=True)]), zoom=(1.2, 1.12), focus=[1500, 640], tint=["#000", .15])),
    B("Day thirty-one. Two fourteen in the *morning*.",
      S(*base("night", seed=13, x=960, lit=False), E("earth_dot", x=1500, y=200), label="DAY 31 · 2:14 AM", zoom=(1.0, 1.1))),
    B("You wake up because the radio is making a *sound*.",
      S(*hab(night=True, bunk=True, bunkX=1380, screens=False, windowX=500, sky="night", extra=[youin(1620, 720, sc=1.1, pose="sit", facing="left", shock=True)]), zoom=(1.1, 1.2), focus=[1500, 620])),
    B("Static. Then a *voice*.",
      S(*radio(), zoom=(1.0, 1.16), focus=[960, 700])),
    B("Hello? Is anybody at Harbor *Base*?",
      S(*radio(), overlay="\u201cHELLO?\u201d", overlayAt=.1, zoom=(1.16, 1.24), focus=[800, 700])),
    B("Is anybody there? Please. Please *answer*.",
      S(*base("night", seed=15, x=960, sc=.8, lit=True), E("earth_dot", x=1250, y=190), overlay="\u201cPLEASE ANSWER.\u201d", overlayAt=.3, zoom=(1.0, 1.12), focus=[960, 760])),
    B("It's a woman's voice. Weak. Tired. And very, very *real*.",
      S(*hab(night=True, window=False, screens=False, extra=[youin(960, 1310, sc=2.8, shock=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("But there are exactly zero other people on *Mars*.",
      S(*mars("night", seed=17, top=900, earth=(1150, 170), extra=[E("dome", x=960, y=910, scale=.3, lit=True, night=.5)]), overlay="0 OTHER PEOPLE.", overlayAt=.35, zoom=(1.0, 1.15), focus=[960, 860])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("So who is *calling*?",
      S(*radio(extra=[youin(1580, 1270, sc=2.5, shock=True, facing="left")]), overlay="WHO IS CALLING?", overlayAt=.2, zoom=(1.0, 1.1), focus=[1200, 600])),
    B("Who is this? you whisper. The voice coughs. Then it *answers*.",
      S(*radio(extra=[youin(1580, 1250, sc=2.4, pose="hold", item="radio", facing="left")]), zoom=(1.0, 1.08), focus=[1200, 640])),
    B("My name is Dana Ward. I'm the pilot of the Kestrel. We crashed. Sixty kilometers north of *you*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#22262e"), E("mars_map", x=960, y=560, labels=[{"t": "HARBOR BASE", "x": -420, "y": 340}, {"t": "KESTREL?", "x": 380, "y": -320, "color": "#ff6a5a"}, {"t": "60 KM", "x": 40, "y": 80, "color": "#f5c842"}], route=1), zoom=(1.0, 1.1))),
    B("You've never heard of a ship called Kestrel. Nobody *has*.",
      S(*screen("SEARCH: SHIPS ON MARS", ["ARES 4 ...... home", "HOPE 2 ...... on the way", "", {"t": "KESTREL ..... NO RECORD", "red": True}]), zoom=(1.0, 1.1))),
    B("So you write to Earth, and you wait for the *answer*.",
      S(*hab(night=True, sky="night", extra=[youin(520, 990, sc=1.35, pose="sit", item="tablet")]), label="3:02 AM", zoom=(1.0, 1.1), focus=[600, 600])),
    B("You stare at the screen for forty minutes. Then the answer *arrives*.",
      S(*hab(night=True, sky="night", screensX=960, window=False, extra=[youin(960, 1330, sc=2.6, pose="stand", facing="right")]), label="3:42 AM", zoom=(1.0, 1.1), focus=[960, 440])),
    B("There is no Kestrel. There is nobody else on Mars. Please *rest*.",
      S(*screen("MISSION CONTROL", ["There is no Kestrel.", "There is nobody else on Mars.", "Please rest."]), zoom=(1.0, 1.08))),
    B("And then one more line. On day one, your oxygen was low. And low oxygen can confuse the *brain*.",
      S(*screen("MISSION CONTROL", ["There is no Kestrel.", "There is nobody else on Mars.", "Please rest.", {"t": "Day 1: your oxygen was low.", "red": True}, {"t": "Low oxygen can confuse the brain.", "red": True}], size=54, bg="#3a1416"), zoom=(1.2, 1.35), focus=[900, 640])),
    B("You read it three times. And for the first time, you're *afraid* of yourself.",
      S(*hab(dark=True, window=False, screens=False, extra=[youin(960, 1310, sc=2.8, pose="scared")]), zoom=(1.1, 1.0), focus=[960, 520], tint=["#000", .2])),
    B("You check your own numbers. Day one was bad. Maybe bad enough to break *something*.",
      S(*gauge(38, 38, label="DAY 1", bg="#1a1d24"), zoom=(1.0, 1.12))),
    B("Because they could be right. What if she's only in your *head*?",
      S(*hab(night=True, sky="night", bunk=True, bunkX=1380, screens=False, windowX=600, extra=[youin(1500, 990, sc=1.3, pose="sit", facing="left")]), zoom=(1.0, 1.1), focus=[1300, 700])),
    B("You switch the radio off. You lie in the dark. You don't *sleep*.",
      S(*hab(night=True, dark=True, bunk=True, bunkX=1380, screens=False, windowX=700, sky="night", extra=[youin(1740, 650, sc=1.1, pose="lie", shock=True)]), zoom=(1.15, 1.2), focus=[1500, 640])),
    B("The next night, at two fourteen exactly, she calls *again*.",
      S(*radio(), label="DAY 32 · 2:14 AM", zoom=(1.0, 1.1), focus=[960, 700])),
    B("She says her name again and again, like she's scared you'll *forget* it.",
      S(*radio(extra=[youin(1600, 1000, sc=1.3, pose="sit", facing="left")]), overlay="\u201cDANA. DANA WARD.\u201d", overlayAt=.25, zoom=(1.0, 1.08))),
    B("She tells you about her home in Arizona. Her dog. Her little brother, who thinks she's on a training trip in *Texas*.",
      S(*hab(night=True, sky="night", screensX=1350, windowX=420, extra=[E("radio_set", x=1300, y=900, scale=.9, wave=True, night=True), youin(760, 990, sc=1.3, pose="sit", smile=True)]), zoom=(1.0, 1.1), focus=[960, 700])),
    B("You record every word, and you send the recordings to *Earth*.",
      S(*screen("UPLOAD", ["dana_day32.wav", "dana_day33.wav", "dana_day34.wav", "Sending..."]), zoom=(1.0, 1.08))),
    B("Earth writes back. We hear nothing but *static*.",
      S(*hab(night=True, sky="night", screensX=960, window=False, extra=[youin(960, 1330, sc=2.6, shock=True)]), overlay="\u201cONLY STATIC.\u201d", overlayAt=.3, zoom=(1.0, 1.1), focus=[960, 440])),
    B("Day forty-four. The sky turns dark *orange*.",
      S(*base("storm", seed=19, x=1100, storm=.35), label="DAY 44", zoom=(1.0, 1.08))),
    B("Then the dust storm *hits*.",
      S(*base("storm", seed=19, x=1100, dust=.4, storm=1, front=[]), shake=4, zoom=(1.06, 1.14))),
    B("It swallows the sun. And your solar panels start to *starve*.",
      S(*mars("storm", seed=23, extra=[E("solar_array", x=960, y=980, scale=1.4, n=4, dust=.8)]), E("dust_storm", density=.9, seed=4), zoom=(1.0, 1.1))),
    B("Without the sun, the base gets colder every day. You sleep in your jacket, under every blanket you can *find*.",
      S(*hab(dark=True, bunk=True, bunkX=1380, screens=False, windowX=700, stormy=True, extra=[youin(1740, 650, sc=1.1, pose="lie", item="blanket")]), zoom=(1.12, 1.2), focus=[1400, 640], tint=["#0a1a30", .2])),
    B("The power drops. The heat drops. And the big antenna snaps in the *wind*.",
      S(*base("storm", seed=29, x=700, sc=1.3, dust=.6, dishBroken=True, storm=.8), zoom=(1.0, 1.15), focus=[1150, 560], shake=3)),
    B("Now you can only send short lines of text. No pictures. No *sound*.",
      S(*screen("LINK STATUS", [{"t": "MAIN ANTENNA: OFFLINE", "red": True}, "Backup link: text only", "Pictures: NO", "Sound: NO"]), zoom=(1.0, 1.08))),
    B("You go outside, and you brush the dust off the panels. Again. And again. And *again*.",
      S(*mars("storm", seed=31, extra=[E("solar_array", x=1060, y=980, scale=1.3, n=3, dust=.5), you(560, 1000, sc=1.35, pose="dig", item="brush")]), E("dust_storm", density=.75, seed=8), zoom=(1.0, 1.08))),
    B("And every night, Dana's voice gets a little *weaker*.",
      S(*radio(wave=True, extra=[E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#000", opacity=.35)]), zoom=(1.2, 1.3), focus=[800, 700])),
    B("On day fifty-two, she says something *new*.",
      S(*hab(night=True, sky="night", stormy=True, extra=[E("radio_set", x=600, y=900, scale=1.1, wave=True, night=True), youin(1150, 1000, sc=1.3, facing="left", pose="sit")]), label="DAY 52", zoom=(1.0, 1.1), focus=[900, 640])),
    B("I have three days of air left. Please. I know you're *there*.",
      S(*radio(), overlay="3 DAYS OF AIR.", overlayAt=.2, zoom=(1.12, 1.2), focus=[960, 700])),
    B("Earth sends you an order. Do not leave the base. Stay *inside*.",
      S(*screen("MISSION CONTROL", [{"t": "DO NOT LEAVE THE BASE.", "red": True}, {"t": "STAY INSIDE.", "red": True}, "This is an order."], size=64), zoom=(1.0, 1.1))),
    B("If you drive out there and find nothing, you could die out there. *Alone*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#22262e"), E("mars_map", x=960, y=560, route=.5, animProps=["route"], anim=[mv("route", 0, 1)], labels=[{"t": "60 KM", "x": 40, "y": 80, "color": "#f5c842"}, {"t": "NOTHING?", "x": 380, "y": -320, "color": "#ff6a5a"}]), zoom=(1.0, 1.1))),
    B("You look at the rover. You look at the *radio*.",
      S(*base("night", seed=37, x=1350, sc=.9, extra=[E("rover", x=520, y=1010, scale=.9, night=.5)]), zoom=(1.0, 1.08), focus=[700, 800])),
    B("You leave one message for Earth. Gone to get Dana. Back in two *days*.",
      S(*screen("HARBOR BASE → EARTH", ["Gone to get Dana.", "Back in two days."], size=72), zoom=(1.0, 1.1))),
    B("Then you put on your *suit*.",
      S(E("airlock_in", open=0, animProps=["open"], anim=[mv("open", 0, .9, .35, 1)], light="green"), you(1500, 1000, sc=1.4, facing="left"), zoom=(1.0, 1.1))),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("The rover rolls out into the *dark*.",
      S(*mars("night", seed=41, earth=(1500, 160), extra=[E("rover", x=900, y=1010, moving=True, lights=True, night=.4, anim=[mv("x", 600, 1100)])]), label="DAY 52 · 11:40 PM", zoom=(1.0, 1.06))),
    B("Sixty kilometers. On Earth, that's under an hour on the highway. Here, it's a whole night of rocks and *craters*.",
      S(*mars("night", seed=43, top=760, extra=[E("rover", x=960, y=900, scale=.35, moving=True, lights=True, night=.4)]), zoom=(1.25, 1.25), pan=[[200, 0], [-200, 0]])),
    B("Outside, it's colder than any winter on *Earth*.",
      S(*mars("night", seed=44, top=880, extra=[E("rover", x=1100, y=1000, scale=.8, lights=True, moving=True, night=.4)]), tint=["#0a2040", .25], zoom=(1.0, 1.08))),
    B("You drive slowly. One broken wheel out here, and nobody is coming to *help*.",
      S(*mars("night", seed=45, top=900, extra=[E("rover", x=960, y=1140, scale=1.8, moving=True, lights=True, night=.4)]), zoom=(1.0, 1.1), focus=[600, 900])),
    B("Every hour, you call her name on the *radio*.",
      S(*mars("night", seed=47, top=700, tracks=1000), E("helmet_view", hud="CH 4 · CALLING"), zoom=(1.0, 1.05))),
    B("Dana? Dana, can you hear *me*?",
      S(*mars("night", seed=49, top=720, tracks=900), E("helmet_view", hud="CH 4 · NO SIGNAL", hudRed=True), overlay="\u201cDANA?\u201d", overlayAt=.1, zoom=(1.05, 1.1))),
    B("Nothing. Just static. You start to talk to yourself, just to hear one voice that you know is *real*.",
      S(*mars("night", seed=52, top=690, tracks=960), E("helmet_view", hud="CH 4 · NO SIGNAL", hudRed=True), zoom=(1.1, 1.0))),
    B("The sun comes up. And the empty desert goes on and *on*.",
      S(*mars("dusk", seed=53, top=880, sunX=500, extra=[E("rover", x=1300, y=1000, scale=.7, moving=True)]), zoom=(1.0, 1.08))),
    B("Morning. You reach the exact spot she gave you. And there's *nothing*.",
      S(*mars("day", seed=55, top=860, extra=[E("rover", x=1500, y=990, scale=.6), you(860, 1000, sc=1.3)]), label="60 KM NORTH", overlay="NOTHING.", overlayAt=.5, zoom=(1.0, 1.1))),
    B("No ship. No tracks. No Dana. Just red rock in every *direction*.",
      S(*mars("day", seed=57, top=840, extra=[you(960, 990, sc=.6)]), zoom=(1.3, 1.3), pan=[[-220, 0], [220, 0]])),
    B("And a cold thought creeps into your helmet. Earth was right. You drove all this way for a *ghost*.",
      S(*mars("day", seed=59, top=820, extra=[you(960, 1330, sc=2.7, pose="stand", eyesClosed=True)]), zoom=(1.0, 1.1), focus=[960, 500])),
    B("You sit down in the red dust, and for a long minute, you don't *move*.",
      S(*mars("day", seed=60, top=860, extra=[E("rover", x=1450, y=990, scale=.6), you(760, 1000, sc=1.3, pose="sit")]), zoom=(1.12, 1.0), focus=[800, 820])),
    B("You turn back toward the rover. And then, out of the corner of your eye, something *flashes*.",
      S(*mars("day", seed=61, top=860, extra=[E("rover", x=520, y=1000, scale=.8), you(1060, 1000, sc=1.3, facing="right", shock=True), E("beacon", x=1650, y=860, color="#ff8a3a", speed=10)]), zoom=(1.0, 1.12), focus=[1300, 820])),
    B("Orange. Bright orange. Half buried in the *sand*.",
      S(*mars("day", seed=63, top=700, hills=False, extra=[E("parachute", x=960, y=980, w=1300)]), zoom=(1.0, 1.1))),
    B("A *parachute*.",
      S(*mars("day", seed=65, top=820, extra=[E("parachute", x=1150, y=1000, w=700), you(560, 1000, sc=1.35, pose="crouch", facing="right")]), overlay="A PARACHUTE.", overlayAt=.2, zoom=(1.0, 1.08))),
    B("You follow the lines over the next *hill*.",
      S(*mars("day", seed=67, top=900, extra=[you(700, 1000, sc=1.3, pose="run", anim=[mv("x", 500, 1300)])]), zoom=(1.0, 1.06))),
    B("And there it is. A small white capsule, lying on its side in the *dust*.",
      S(*mars("day", seed=69, top=860, extra=[E("capsule", x=900, y=990, scale=1.3, smoke=False)]), zoom=(1.12, 1.0), focus=[960, 760])),
    B("The name on the side says *Kestrel*.",
      S(*mars("day", seed=71, top=820, extra=[E("capsule", x=1150, y=1010, scale=1.9, chute=False)]), overlay="KESTREL.", overlayAt=.4, zoom=(1.0, 1.1), focus=[1000, 700])),
    B("There's a dent in the side as big as a car door. The heat shield is cracked in *half*.",
      S(*mars("day", seed=72, top=840, extra=[E("capsule", x=1150, y=1010, scale=1.8, chute=False, smoke=True)]), zoom=(1.12, 1.0), focus=[900, 700])),
    B("You bang on the hatch. No *answer*.",
      S(*mars("day", seed=73, top=860, extra=[E("capsule", x=1150, y=990, scale=1.3, chute=False), you(620, 1000, sc=1.4, pose="raise", facing="right")]), shake=2, zoom=(1.0, 1.1), focus=[900, 760])),
    B("You pull it open. And in the dark, something *moves*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#0e1014"), danain(960, 1380, sc=2.8, pose="stand", eyesClosed=True, anim=[mv("opacity", .2, 1)]), E("helmet_view", hud="LIGHT ON"), zoom=(1.0, 1.1), focus=[960, 600])),
    B("She's thin. Her oxygen tank reads almost zero. But she's *alive*.",
      S(*mars("day", seed=75, top=860, extra=[E("capsule", x=1450, y=990, scale=1.1, chute=False, hatch=True), dana(720, 1000, sc=1.3, pose="lie"), you(1050, 1000, sc=1.35, pose="kneel", facing="left")]), overlay="ALIVE.", overlayAt=.6, zoom=(1.0, 1.12), focus=[880, 860])),
    B("She looks at you like you're the ghost. You came, she *whispers*.",
      S(*mars("day", seed=77, top=780, extra=[dana(960, 1330, sc=2.7, smile=True, facing="right")]), zoom=(1.0, 1.08), focus=[960, 520])),
    B("You give her your spare oxygen. She breathes like she's been holding her breath for three *weeks*.",
      S(*mars("day", seed=78, top=860, extra=[dana(860, 1000, sc=1.3, pose="sit"), you(1180, 1000, sc=1.35, facing="left", pose="hold", item="tablet")]), zoom=(1.0, 1.12), focus=[960, 800])),
    B("On the drive home, she tells you the *truth*.",
      S(*mars("dusk", seed=79, top=880, extra=[E("rover", x=960, y=1000, moving=True, lights=True, night=.15)]), zoom=(1.0, 1.08))),
    B("Kestrel was a private test flight. Her company told the whole world the ship was *empty*.",
      S(*screen("HALCYON SPACE · NEWS", ["Kestrel test flight:", "launch success.", {"t": "Crew on board: NONE", "red": True}]), zoom=(1.0, 1.1))),
    B("If it worked, they'd say: surprise, a person flew to Mars. If it failed, nobody would ever *know*.",
      S(E("sky", sky="day"), E("cloud", x=500, y=200, w=320), E("hills", top=880, color="#7f9a5c"), E("lander", x=960, y=900, scale=.75, flame=True, name="KESTREL", anim=[mv("y", 900, 300, .2, 1, "in")]), label="EARTH · LAUNCH DAY", zoom=(1.0, 1.08))),
    B("Dana was supposed to be their big *surprise*.",
      S(*mars("dusk", seed=80, top=820, extra=[dana(960, 1330, sc=2.7, facing="right")]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("It failed. And they never told *anyone*.",
      S(*mars("night", seed=81, top=860, extra=[E("capsule", x=960, y=990, scale=1.2, smoke=True, night=.5)]), zoom=(1.12, 1.0), focus=[960, 800])),
    B("Officially, I don't exist, she *says*.",
      S(*hab(night=True, window=False, screens=False, extra=[danain(960, 1310, sc=2.8)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("You get her back to the base. But one number on the screen makes your stomach *drop*.",
      S(*hab(night=True, sky="night", extra=[youin(560, 990, sc=1.3, shock=True), danain(860, 990, sc=1.25, pose="sit", facing="left")]), zoom=(1.0, 1.12), focus=[560, 440])),
    B("The oxygen machine was built for *one*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3a3e46"), E("oxy_machine", x=960, y=1100, scale=2.1), overlay="BUILT FOR ONE.", overlayAt=.3, zoom=(1.0, 1.12), focus=[960, 560], tint=["#300", .15])),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("Day fifty-four. Two people. Air for *one*.",
      S(*hab(screensX=1300, windowX=420, extra=[youin(860, 990, sc=1.3, facing="right"), danain(1120, 990, sc=1.25, facing="left")]), label="DAY 54", zoom=(1.0, 1.08))),
    B("Earth's numbers say the air runs out before day one *hundred*.",
      S(*screen("OXYGEN FORECAST", ["Crew: 2", "Machine: built for 1", {"t": "Runs out: before Day 100", "red": True}]), zoom=(1.0, 1.1))),
    B("So you make rules. Move slowly. Talk quietly. Sleep as much as you *can*.",
      S(*hab(night=True, bunk=True, bunkX=1380, screens=False, windowX=500, sky="night", extra=[youin(1740, 650, sc=1.1, pose="lie", eyesClosed=True), danain(1200, 990, sc=1.25, pose="sit", eyesClosed=True)]), zoom=(1.08, 1.16), focus=[1400, 700])),
    B("A body at rest uses less *air*.",
      S(*gauge(41, 44), zoom=(1.0, 1.08))),
    B("You play cards. You whisper jokes. Dana wins every single *game*.",
      S(*hab(night=True, sky="night", screensX=1400, windowX=420, extra=[youin(760, 990, sc=1.25, pose="sit", smile=True), danain(1120, 990, sc=1.25, pose="sit", facing="left", smile=True)]), zoom=(1.0, 1.1), focus=[960, 760])),
    B("You write to Earth. She is real. She is here. Her name is Dana *Ward*.",
      S(*hab(screensX=960, window=False, extra=[youin(760, 990, sc=1.3, pose="sit", item="tablet"), danain(1180, 990, sc=1.25, facing="left", smile=True)]), overlay="SHE IS REAL.", overlayAt=.3, zoom=(1.0, 1.1), focus=[960, 620])),
    B("Earth answers. Please complete your medical *checklist*.",
      S(*screen("MISSION CONTROL", ["Please complete your", {"t": "medical checklist.", "red": True}, "Daily. Thank you."], size=66), zoom=(1.0, 1.1))),
    B("Dana laughs for the first time. So I'm still a ghost, she *says*.",
      S(*hab(extra=[danain(960, 1310, sc=2.8, smile=True)]), zoom=(1.0, 1.08), focus=[960, 520])),
    B("Day sixty-one. The greenhouse is still half dead. And Dana has an *idea*.",
      S(E("greenhouse_in", health=.35, lights=False, seed=9), danain(960, 1040, sc=1.3, pose="point", facing="right"), label="DAY 61", zoom=(1.0, 1.08))),
    B("Kestrel carried grow lamps. Bright purple ones, built to test plants on *Mars*.",
      S(*mars("day", seed=83, top=860, extra=[E("capsule", x=960, y=990, scale=1.3, chute=False, hatch=True), E("beacon", x=830, y=760, color="#d98aff", speed=4)]), zoom=(1.0, 1.1))),
    B("So you drive all the way back to the capsule, and you take every last *one*.",
      S(*mars("day", seed=85, top=880, tracks=1300, extra=[E("rover", x=960, y=1010, moving=True, facing="left", anim=[mv("x", 1200, 760)])]), zoom=(1.0, 1.06))),
    B("One week later, the greenhouse is *green* again.",
      S(E("greenhouse_in", health=1, purple=True, seed=11), youin(700, 1040, sc=1.3, smile=True), danain(1260, 1040, sc=1.25, smile=True, facing="left"), label="DAY 68", zoom=(1.12, 1.0))),
    B("Dana names the biggest potato Earth. Because Earth doesn't believe in her *either*.",
      S(E("greenhouse_in", health=1, purple=True, seed=12), danain(960, 1310, sc=2.7, smile=True, item="bowl", pose="hold"), zoom=(1.0, 1.08), focus=[960, 520])),
    B("And more plants make more oxygen. Not a lot. But *enough*.",
      S(*gauge(40, 55), zoom=(1.0, 1.08))),
    B("Day eighty-one. A hissing sound wakes you *up*.",
      S(*hab(night=True, alarm=True, sky="night", bunk=True, bunkX=1380, screens=False, windowX=600, extra=[youin(1620, 720, sc=1.1, pose="sit", facing="left", shock=True)]), label="DAY 81", zoom=(1.1, 1.2), focus=[1500, 620])),
    B("Somewhere in the wall, there's a tiny hole. And the air is *leaking* out.",
      S(*base("night", seed=87, x=960, sc=1.6, panels=False, breach=True), zoom=(1.2, 1.5), focus=[1150, 560])),
    B("You can't find it. The alarm screams. The gauge *falls*.",
      S(*gauge(52, 21), shake=3, zoom=(1.0, 1.1))),
    B("Dana tears a page out of a notebook, and holds it up near the wall. It bends toward the *hole*.",
      S(*hab(night=True, alarm=True, window=False, screens=False, extra=[E("rect", x0=1100, y0=520, w=60, h=90, color="#f4f0e6", rot=0, anim=[mv("x", 0, 40)]), danain(1300, 990, sc=1.35, pose="raise", facing="left")]), zoom=(1.0, 1.2), focus=[1150, 560])),
    B("You slap a patch over it. And the hissing *stops*.",
      S(*hab(night=True, window=False, screens=False, extra=[youin(980, 990, sc=1.35, pose="raise", item="patch", facing="left"), danain(1340, 990, sc=1.3, facing="left", smile=True)]), zoom=(1.0, 1.12), focus=[900, 560])),
    B("You both sit on the floor, laughing and shaking at the same *time*.",
      S(*hab(night=True, window=False, screens=False, extra=[youin(860, 990, sc=1.3, pose="sit", smile=True), danain(1120, 990, sc=1.25, pose="sit", facing="left", smile=True)]), zoom=(1.0, 1.1), focus=[960, 760])),
    B("Day ninety-nine. Neither of you can *sleep*.",
      S(*hab(night=True, sky="night", tally=99, tallyX=120, screens=False, windowX=1500, extra=[youin(860, 990, sc=1.25, pose="sit"), danain(1160, 990, sc=1.25, pose="sit", facing="left")]), label="DAY 99", zoom=(1.0, 1.08))),
    B("At two fourteen, out of habit, Dana picks up the radio. Hello? Is anybody *there*?",
      S(*radio(extra=[danain(1580, 1270, sc=2.5, pose="hold", item="radio", facing="left", smile=True)]), label="2:14 AM", zoom=(1.0, 1.1), focus=[1200, 640])),
    B("Day one hundred. The day you've been counting toward since the *alarm*.",
      S(*base("dusk", seed=89, x=960, sc=.9), label="DAY 100", overlay="DAY 100.", overlayAt=.2, zoom=(1.12, 1.0))),
    B("A bright light falls out of the *sky*.",
      S(*base("dusk", seed=91, x=600, sc=.7, extra=[E("lander", x=1350, y=900, scale=.7, flame=True, anim=[mv("y", 150, 900, 0, .9, "out")])]), zoom=(1.0, 1.06))),
    B("The new crew walks in. Their commander is ready to find one tired, confused *astronaut*.",
      S(E("airlock_in", open=.9, light="green"), cmdr(960, 1000, sc=1.4, pose="walk", anim=[mv("x", 1150, 900)]), zoom=(1.0, 1.08))),
    B("Instead, she finds *two*.",
      S(*hab(extra=[youin(760, 990, sc=1.3, smile=True), danain(1020, 990, sc=1.25, smile=True, pose="raise"), cmdr(1560, 990, sc=1.3, facing="left", shock=True)]), overlay="TWO.", overlayAt=.35, zoom=(1.0, 1.08))),
    B("The commander stares at Dana for a long time. Then she asks: Who is *that*?",
      S(*hab(window=False, screens=False, extra=[cmdr(960, 1310, sc=2.8, shock=True, facing="left")]), zoom=(1.0, 1.08), focus=[960, 520])),
    B("Dana smiles. Tell my company I'm a little *late*.",
      S(*hab(window=False, screens=False, extra=[danain(960, 1310, sc=2.8, smile=True)]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("That night, Earth finally gets a picture. Two people. One base. And a greenhouse full of purple *light*.",
      S(E("greenhouse_in", health=1, purple=True, seed=13), youin(800, 1040, sc=1.3, smile=True, pose="raise"), danain(1120, 1040, sc=1.25, smile=True, facing="left", pose="raise"), zoom=(1.0, 1.1))),
    B("Day one hundred and one. Dana makes her first call home. And this time, Earth *answers*.",
      S(*screen("KESTREL · DANA WARD", ["Calling home...", "", {"t": "CONNECTED.", "red": False}], size=80), label="DAY 101", zoom=(1.0, 1.1))),
    B("And the woman who didn't exist becomes the first person ever rescued from *Mars*.",
      S(*mars("dusk", seed=93, top=880, sunX=1500, extra=[E("dome", x=480, y=900, scale=.6, lit=True, night=.15), E("lander", x=1600, y=900, scale=.5, night=.15), you(860, 1000, sc=1.2, facing="right"), dana(1060, 1000, sc=1.2, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*mars("night", seed=95, top=900, earth=(1300, 200), extra=[E("dome", x=960, y=910, scale=.5, lit=True, night=.5)]), zoom=(1.0, 1.06))),
]

youtube = {
    "title": "You're Alone on Mars. Then Someone Calls Your Radio | 100 Days on Mars",
    "description": "You're the only person on Mars. Day thirty-one, two fourteen in the morning, the radio wakes you up: \"Hello? Is anybody at Harbor Base?\" Earth says there's nobody else on Mars, and that low oxygen can confuse the brain. So who is calling? An animated survival story about being alone on Mars for one hundred days.\n\nWould YOU have taken the rover? Tell me in the comments 👇\n\n100 Days on Mars: you are the last one left on a remote base, one day counter, one problem at a time. This story is fiction. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["100 days on mars", "alone on mars", "mars survival story", "animated story", "space survival story", "what would you do", "storytime animated", "sci fi story", "mars base", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 22, "t": 0.6, "text": "WHO IS CALLING?",
              "scene": S(E("mars_sky", mode="night"), E("stars", seed=6), E("earth_dot", x=1600, y=170), E("hills", top=560, color="#6a3a28"), E("mars_ground", top=600, seed=8, night=.3, color="#c8683e"),
                         E("dome", x=1560, y=640, scale=.5, lit=True, night=.25), E("radio_set", x=1560, y=1040, scale=1.05, wave=True),
                         P(1000, 1500, 2.8, **dict(SUIT, shock=True, facing="right")), zoom=(1.0, 1.0), vignette=.1)},
}

ep = {"episode": 4, "title": "The Voice on Mars",
      "series": {"name": "100 DAYS ON MARS", "label": "DAY 1 OF 100", "file": "Story_004_The_Voice_on_Mars",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "100 DAYS ON MARS"},
      "youtube": youtube,
      "summary": "Fiction. You stay alone on Harbor Base for 100 days until the next crew lands. Day 1 the oxygen machine fails; you fix it. Day 31 at 2:14 AM a woman calls on the radio: Dana Ward, pilot of the Kestrel, crashed 60 km north. Earth says nobody else is on Mars and low oxygen can confuse the brain. A dust storm breaks the big antenna (text only). Day 52 she has three days of air; you drive out against orders, find a parachute and the capsule; she is alive. Twist: her company called the test flight uncrewed and hid the crash. Air for one: rest, Kestrel's purple grow lamps revive the greenhouse, a leak on day 81. Day 100 the commander expects one confused astronaut and finds two.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
