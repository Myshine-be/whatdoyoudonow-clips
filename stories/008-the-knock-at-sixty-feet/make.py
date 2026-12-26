"""Story 008 — 100 Days Under the Ocean: "The Knock at Sixty Feet". Fiction. Generates episode.json next to this file."""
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
YOU = dict(tunic="#3f6fa0", belt="#e8b23a", legs="#2f3a52", hair="#4a3324")
COLD = dict(YOU, tunic="#a5423a", belt="#7a2a26", hat="beanie", capColor="#2f3a52")
DIVER = dict(tunic="#2a2d34", belt="#e8b23a", legs="#2a2d34", hat="astro", suit=True, capColor="#e8b23a", packColor="#e8b23a", hair="#4a3324")
NEWD = dict(DIVER, capColor="#5fd08a", packColor="#5fd08a", skin="#c99a72", hair="#1a1410")
CREW = dict(tunic="#e8763a", belt="#1f4a7a", legs="#2a2d34", hair="#2a1a14")
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=990, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, cold, diver, newd, crew = map(_c, (YOU, COLD, DIVER, NEWD, CREW))
def swim(x, y, sc=1.0, rot=-70, **kw): d = diver(x, y, sc, pose="walk", **kw); d["rot"] = rot; return d
def sleeper(bx=140, sc=1.0, **kw): d = you(bx - 30, 652, 1.15 * sc, pose="lie", **kw); d["flip"] = True; return d
def octo(x, y, sc=.8, **kw): return E("octopus", x=x, y=y, scale=sc, **kw)

# ---------- backgrounds ----------
def sea(night=0, extra=(), floor=930, seed=5, kelp=7, rays=None, snow=50):
    kw = dict(night=night, floor=floor, seed=seed, kelp=kelp, snow=snow)
    if rays is not None: kw["rays"] = rays
    return [E("ocean_bg", **kw)] + list(extra)
def station(night=0, x=960, y=960, sc=1.0, extra=(), front=(), seed=5, kelp=6, **kw):
    n = night if isinstance(night, (int, float)) else 0
    return sea(n, seed=seed, kelp=kelp) + list(extra) + [E("sea_station", x=x, y=y, scale=sc, night=n > .5, **kw)] + list(front)
def inside(extra=(), **kw): return [E("station_in", **kw)] + list(extra)
def surf(storm=True, extra=(), seed=3):
    els = [E("sky", sky="storm" if storm else "day")]
    els += [E("cloud", x=400, y=160, w=420, color="#5a6068"), E("cloud", x=1400, y=120, w=360, color="#5a6068")] if storm else [E("cloud", x=600, y=170, w=300)]
    els += [E("sea", top=620, color="#2f5a76" if storm else "#3f7fa0"), E("buoy", x=1560, y=640, storm=storm)]
    return els + list(extra)
def port(inner, cx=960, cy=544, r=430): return list(inner) + [E("porthole", cx=cx, cy=cy, r=r)]
def screen(title, lines, size=58, bg="#22262e", **kw): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("console_screen", x=960, y=560, title=title, lines=lines, size=size, **kw)]
def gauge(a, b, label="POWER", bg="#1a2430", unit=None):
    el = E("gauge", x=960, y=560, scale=1.45, value=a, label=label, animProps=["value"], anim=[mv("value", a, b)])
    if unit: el["unit"] = unit
    return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), el]
def eye(blink=None): 
    el = E("octo_eye", x=960, y=544, scale=.9)
    if blink: el["animProps"] = ["blink"]; el["anim"] = [blink]
    return port(sea(.9, floor=False, rays=False, snow=30) + [el], r=470)
def dark_water(extra=(), snow=40): return sea(1, floor=False, rays=False, snow=snow) + list(extra)
def KNOCK(x, y, size=150): return E("bigtext", x=x, y=y, text="KNOCK", size=size, color="#f5c842", anim=[mv("opacity", 0, 1, 0, .1)])

# ===================== CHAPTER 1 =====================
P1 = [
    B("Sixty feet under the Pacific Ocean, something is knocking on your *window*.",
      S(*port(dark_water([E("bigtext", x=720, y=770, text="KNOCK", size=170, color="#f5c842", anim=[mv("opacity", 0, 1, 0, .06), mv("scale", 1.4, 1, 0, .2)]),
                          E("octopus", x=1260, y=600, scale=.9, reach=.35, anim=[mv("y", 660, 580)])]), r=470), zoom=(1.15, 1.0), shake=4)),
    B("Three knocks. Every night. And you are the only human being down *here*.",
      S(*station(1, x=960, y=1010, sc=.9, floods=True, front=[octo(1500, 880, .35, eye="open")]), overlay="3 KNOCKS.", overlayAt=.25, zoom=(1.0, 1.1), focus=[1100, 650])),
    B("Day one. The storm hits the surface at *noon*.",
      S(*surf(extra=[E("support_ship", x=760, y=640, scale=.8, storm=True)]), label="DAY 1", zoom=(1.0, 1.08), shake=3)),
    B("Your support ship has to run for the harbor. And the little sub can only carry three *people*.",
      S(*sea(.2, seed=8, extra=[E("minisub", x=960, y=520, scale=1.1, crew=3, lights=True)]), overlay="3 SEATS.", overlayAt=.6, zoom=(1.0, 1.08))),
    B("Your three crewmates squeeze inside. You *stay*.",
      S(*station(.25, x=760, y=980, sc=.75, seed=9, extra=[E("minisub", x=1500, y=360, scale=.6, crew=3, moving=True, anim=[mv("y", 560, 120), mv("x", 1350, 1650)])],
                 front=[swim(1260, 820, .6, rot=-40, item="torchlight")]), zoom=(1.0, 1.06))),
    B("Somebody has to keep Deep Lantern alive. That's your station. A steel tube on four legs, on the bottom of the *sea*.",
      S(*station(0, seed=2, extra=[E("fish_school", count=10, x0=0, x1=1920, y0=150, y1=350, seed=2)]), label="DEEP LANTERN", zoom=(1.12, 1.0), focus=[960, 700])),
    B("The ship will come back for you in one hundred *days*.",
      S(*inside(tally=1, bunk=True, window=True, view="fish", extra=[you(1060, 990, sc=1.25, item="phone", pose="hold")]), overlay="100 DAYS.", overlayAt=.55, zoom=(1.0, 1.08))),
    B("Four people used to live in a space the size of a school bus. Now it's just you, and the hum of the *machines*.",
      S(*station(.15, x=960, y=980, sc=1.1, seed=40, extra=[E("fish_school", count=8, x0=0, x1=1920, y0=120, y1=320, seed=12, dir=-1)], front=[swim(1560, 760, .55, rot=-60)]), zoom=(1.0, 1.1), focus=[960, 640])),
    B("And here's the thing about living this deep. You can't just swim *up*.",
      S(*sea(.1, seed=11, kelp=4, extra=[E("light_cone", x=960, y=-300, angle=90, spread=10, len=1400, opacity=.12), swim(960, 820, 1.2, rot=-10)]), zoom=(1.0, 1.1), focus=[960, 300])),
    B("At sixty feet, the water presses on you almost three times harder than the air at the *surface*.",
      S(*gauge(10, 92, label="PRESSURE"), overlay="ALMOST 3X", overlayAt=.6, zoom=(1.0, 1.08))),
    B("Your body is full of that pressure now. Go up too fast, and the gas in your blood can fizz into *bubbles*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#6a1a1c"), E("rect", x0=-300, y0=380, w=2520, h=330, color="#a5262a"),
        *[E("rect", x0=(i * 211) % 1900, y0=420 + (i * 53) % 240, w=34, h=34, rx=17, color="#ffd2c8", opacity=.8, anim=[mv("opacity", 0, .9, i / 30, i / 30 + .2), mv("x0", (i * 211) % 1900, (i * 211) % 1900 + 160)]) for i in range(24)],
        overlay="LIKE A SHAKEN SODA.", overlayAt=.65, zoom=(1.0, 1.12))),
    B("Divers call it the *bends*. And it can kill you.",
      S(*inside(dark=True, window=False, extra=[you(960, 1500, sc=2.7, shock=True)]), overlay="THE BENDS.", overlayAt=.2, zoom=(1.0, 1.1), focus=[960, 520])),
    B("So the only way home is slow. A sealed ride up, and days of careful *waiting*.",
      S(*sea(.15, seed=14, extra=[E("minisub", x=760, y=600, scale=.9, crew=1, moving=True, anim=[mv("y", 640, 420)])]), zoom=(1.0, 1.06))),
    B("That first night, the pipes tick, the lights hum, and outside, the ocean is *black*.",
      S(*inside(night=True, bunk=True, view="empty", extra=[sleeper()]), label="NIGHT 1", zoom=(1.0, 1.12), focus=[700, 600])),
    B("Then, at two in the morning, a sound wakes you *up*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#101a2e"), E("clockface", x=960, y=530, hour=2, minute=0, scale=2.3), label="2:00 AM", zoom=(1.0, 1.15))),
    B("Drip. Drip. *Dripping*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2a2d34"), *[E("rect", x0=950, y0=200, w=22, h=34, rx=11, color="#8fd0f0", anim=[mv("y0", 200, 900, k / 3, k / 3 + .3, "in")]) for k in range(3)],
        E("rect", x0=700, y0=900, w=520, h=24, rx=12, color="#8fd0f0", opacity=.6), zoom=(1.0, 1.2), focus=[960, 600])),
    B("A thin line of water is running down the wall above your *bunk*.",
      S(*inside(night=True, bunk=True, bunkX=240, leak=True, leakX=320, window=False, extra=[you(760, 990, sc=1.25, shock=True, facing="left")]), zoom=(1.0, 1.12), focus=[400, 500])),
    B("A leak. Sixty feet of ocean, pushing on a crack as thin as a *hair*.",
      S(*station(.6, x=960, y=1600, sc=2.0, seed=4, kelp=0, leak=True, cable=False), overlay="A CRACK.", overlayAt=.5, zoom=(1.0, 1.15), focus=[560, 500])),
    B("You grab the patch kit with shaking hands. You scrape. You glue. You press with all your *weight*.",
      S(*inside(night=True, leak=True, leakX=780, window=False, bunk=False, extra=[you(900, 990, sc=1.35, item="patch", pose="raise", facing="left")]), zoom=(1.0, 1.15), focus=[820, 500], shake=2)),
    B("One hour later, the dripping *stops*.",
      S(*inside(night=True, window=False, radio=True, extra=[you(1300, 990, sc=1.3, pose="sit", item="mug")]), label="3:10 AM", zoom=(1.08, 1.0))),
    B("You don't sleep again. You just *listen*.",
      S(*inside(night=True, dark=True, bunk=True, view="empty", extra=[sleeper()]), zoom=(1.0, 1.15), focus=[300, 600], vignette=.6)),
    B("Every sound down here is loud. The pipes. The pumps. Your own *heartbeat*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#1a2233"), E("gauge", x=960, y=560, scale=1.3, value=88, label="HEART", animProps=["value"], anim=[mv("value", 70, 96)]), zoom=(1.0, 1.12), shake=1)),
    B("The days fall into a rhythm. Check the air. Check the walls. Talk to the ship on the *radio*.",
      S(*inside(radio=True, radioX=560, tally=9, tallyX=1000, window=False, extra=[you(1000, 990, sc=1.25, item="tablet", pose="hold", facing="left")]), label="DAY 9", zoom=(1.0, 1.08))),
    B("Outside the big window, fish drift past like silver *coins*.",
      S(*port(sea(.1, floor=False, seed=6, extra=[E("fish_school", count=26, x0=300, x1=1600, y0=250, y1=800, seed=6)])), zoom=(1.0, 1.08))),
    B("By day eighteen, it almost feels like *home*.",
      S(*inside(tally=18, tallyX=600, bunk=True, bunkX=1700, view="fish", windowX=1250, extra=[you(500, 990, sc=1.25, smile=True, item="mug", pose="hold")]), label="DAY 18", zoom=(1.0, 1.08))),
    B("You talk to the fish. You give them names. You sing, very badly, and nobody *complains*.",
      S(*port(sea(.05, floor=False, seed=41, extra=[E("fish_school", count=18, x0=300, x1=1600, y0=300, y1=760, seed=9, dir=-1)])), zoom=(1.08, 1.0))),
    B("And on day nineteen, at two in the morning, it *starts*.",
      S(*station(1, x=960, y=1000, sc=.85, seed=12, lit=False), label="DAY 19 · 2:00 AM", zoom=(1.12, 1.0), vignette=.6)),
    B("Knock.",
      S(*inside(night=True, dark=True, bunk=True, view="empty", extra=[sleeper(), KNOCK(1100, 300)]), zoom=(1.0, 1.06), shake=5)),
    B("Knock.",
      S(*inside(night=True, dark=True, window=False, extra=[you(960, 1500, sc=2.7, shock=True), KNOCK(1500, 360, 170)]), zoom=(1.0, 1.06), shake=6)),
    B("Knock. From the outside of the hull. Sixty feet down. Where nobody can *be*.",
      S(*station(1, x=960, y=1150, sc=1.3, seed=13, front=[E("bigtext", x=960, y=200, text="KNOCK", size=200, color="#f5c842", anim=[mv("opacity", 0, 1, 0, .08)])]), overlay="WHO IS OUT THERE?", overlayAt=.7, zoom=(1.0, 1.12), shake=4)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("You press your face against the cold glass, and you switch on the outside *lights*.",
      S(*inside(night=True, view="empty", windowX=1100, extra=[you(1380, 1500, sc=2.6, facing="left", item="torchlight")]), zoom=(1.0, 1.12), focus=[1150, 450])),
    B("Nothing. Just water, and tiny white flakes drifting down like *snow*.",
      S(*port(sea(.7, floor=False, rays=False, snow=140, extra=[E("light_cone", x=960, y=1300, angle=-90, spread=22, len=1500, opacity=.18)])), overlay="NOTHING.", overlayAt=.2, zoom=(1.0, 1.1))),
    B("You check the cameras. Empty. You ask the ship. They say it's just the metal *cooling*.",
      S(*screen("CAMERAS 1-4", ["CAM 1  ...  NO MOTION", "CAM 2  ...  NO MOTION", "CAM 3  ...  NO MOTION", "CAM 4  ...  NO MOTION", "", {"t": "SHIP: METAL COOLING", "red": True}], size=56), zoom=(1.0, 1.08))),
    B("But metal doesn't knock three times. Every night. At exactly two *o'clock*.",
      S(*inside(night=True, tally=23, tallyX=300, window=False, radio=True, radioX=1400, extra=[you(860, 990, sc=1.3, angry=True, pose="point")]), label="DAY 23", zoom=(1.0, 1.1))),
    B("On night twenty-six, you wait at the window with a *flashlight*.",
      S(*inside(night=True, dark=True, view="empty", windowX=1300, extra=[you(980, 990, sc=1.3, item="torchlight", pose="hold", facing="right")]), label="NIGHT 26", zoom=(1.0, 1.14), focus=[1150, 520])),
    B("Knock. Knock. *Knock*.",
      S(*inside(night=True, dark=True, window=False, extra=[KNOCK(420, 320, 160), E("bigtext", x=960, y=560, text="KNOCK", size=180, color="#f5c842", anim=[mv("opacity", 0, 1, .3, .38)]), E("bigtext", x=1500, y=800, text="KNOCK", size=200, color="#ff5a4a", anim=[mv("opacity", 0, 1, .6, .68)])]), zoom=(1.0, 1.08), shake=5)),
    B("You switch it on. And an *eye* stares back at you.",
      S(*eye(), zoom=(1.3, 1.0), shake=2)),
    B("It's as big as your hand. Gold. With a black bar across the *middle*.",
      S(*eye(blink=mv("blink", 0, 1, .7, .85)), zoom=(1.0, 1.25))),
    B("Then the rock behind it *moves*.",
      S(*port(dark_water([E("light_cone", x=960, y=1200, angle=-90, spread=20, len=1500, opacity=.18), octo(960, 520, 1.0, color="#6a6a62", anim=[mv("scale", .95, 1.05)])])), zoom=(1.0, 1.1), shake=2)),
    B("It isn't a rock. It's an *octopus*. A giant one. Each arm is as long as you are tall.",
      S(*sea(.55, seed=16, extra=[octo(1150, 520, 1.0), diver(500, 990, 1.25)]), overlay="A GIANT OCTOPUS.", overlayAt=.3, zoom=(1.0, 1.08))),
    B("And she's tapping on your glass with the tip of one *arm*.",
      S(*inside(night=True, view="arm", windowX=960, window=True, extra=[you(1400, 990, sc=1.3, shock=True, facing="left")]), zoom=(1.0, 1.25), focus=[960, 420])),
    B("You name her *Ink*.",
      S(*station(.6, x=600, y=1000, sc=.7, seed=17, floods=True, front=[octo(1400, 640, .7, eye="open")]), overlay="INK.", overlayAt=.35, zoom=(1.0, 1.12), focus=[1300, 600])),
    B("Because when she gets scared, she blows a cloud of black ink into the water, and she *vanishes*.",
      S(*sea(.4, seed=42, kelp=3, extra=[octo(960, 460, .8, anim=[mv("opacity", 1, 0, .4, .7)]), *[E("cloud", x=760 + k * 140, y=420 + (k % 2) * 90, w=320, color="#0c0d10", opacity=.9, anim=[mv("opacity", 0, .95, .3 + k * .05, .55 + k * .05)]) for k in range(4)]]), zoom=(1.0, 1.1))),
    B("Every night, she comes back. Every night, the same three *knocks*.",
      S(*inside(night=True, tally=31, tallyX=200, view="eye", windowX=1300, extra=[you(860, 990, sc=1.25, smile=True, facing="right")]), label="DAY 31", zoom=(1.0, 1.08))),
    B("You read everything the station computer has about octopuses. Three hearts. Blue blood. Smart enough to open a *jar*.",
      S(*screen("GIANT PACIFIC OCTOPUS", ["3 HEARTS", "BLUE BLOOD", "CHANGES COLOR", {"t": "CAN OPEN JARS", "red": True}], size=72), zoom=(1.0, 1.1))),
    B("So you leave a jar outside the hatch with a crab inside. In the morning, the lid is off, and the crab is *gone*.",
      S(*sea(.2, seed=18, kelp=3, extra=[E("rect", x0=860, y0=700, w=200, h=240, rx=30, color="#bfe6f0", opacity=.6), E("rect", x0=850, y0=660, w=220, h=50, rx=10, color="#e8b23a", anim=[mv("x0", 850, 1250, .2, .6), mv("y0", 660, 900, .2, .6)]), octo(1300, 560, .55, reach=.5)]), label="DAY 33", zoom=(1.0, 1.1), focus=[960, 700])),
    B("Then, one by one, things start to go *missing*.",
      S(*inside(window=False, radio=True, radioX=1500, extra=[E("rect", x0=300, y0=560, w=560, h=300, color="#a5423a"), E("rect", x0=320, y0=580, w=520, h=260, color="#2a2d34"), you(1060, 990, sc=1.25, pose="point", facing="left", angry=True)]), label="DAY 38", zoom=(1.0, 1.1))),
    B("A wrench from the outside tool box. A glove. Your best *flashlight*.",
      S(*screen("MISSING", ["WRENCH", "GLOVE", {"t": "FLASHLIGHT", "red": True}], size=86, bg="#2a1a1a"), zoom=(1.0, 1.08))),
    B("Ink is a *thief*. And honestly, you love her for it.",
      S(*sea(.5, seed=19, extra=[octo(960, 480, .9, light=160)]), overlay="THIEF.", overlayAt=.3, zoom=(1.0, 1.08))),
    B("Every morning, you check the tool box. Every morning, something else is gone. And every night, three *knocks*.",
      S(*sea(.15, seed=43, kelp=4, extra=[E("rect", x0=700, y0=760, w=520, h=200, rx=14, color="#a5423a"), E("rect", x0=660, y0=560, w=40, h=220, rx=10, color="#7a2a26"), swim(1400, 700, .9, rot=-30, facing="left", shock=True)]), label="DAY 44", zoom=(1.0, 1.08))),
    B("Then, on day forty-seven, the lights *flicker*.",
      S(*inside(dark=True, tally=47, tallyX=300, window=False, bunk=True, bunkX=1700, extra=[you(960, 990, sc=1.25, shock=True)]), label="DAY 47", zoom=(1.0, 1.08), shake=2)),
    B("Your power comes down a thick cable from a buoy on the surface. And something is *pulling* on it.",
      S(*station(.4, x=1300, y=1000, sc=.65, seed=20, extra=[E("buoy", x=1495, y=-40, scale=.6)]), zoom=(1.0, 1.12), pan=[[0, -120], [0, 60]], focus=[1300, 500])),
    B("The heaters slow down. The walls turn *cold*.",
      S(*gauge(70, 18, label="HEAT", bg="#1a2a3a"), zoom=(1.0, 1.1))),
    B("You can see your own breath, *inside*.",
      S(*inside(cold=True, night=True, window=False, extra=[cold(960, 1500, sc=2.7), *[E("cloud", x=1080, y=520 - k * 40, w=120 + k * 30, color="#ffffff", opacity=.35, anim=[mv("opacity", 0, .4, k * .2, k * .2 + .2)]) for k in range(3)]]), zoom=(1.0, 1.1), focus=[960, 520])),
    B("On day fifty-two, the radio *dies*.",
      S(*inside(cold=True, night=True, radio="dead", radioX=960, window=False, extra=[cold(1450, 990, sc=1.25, facing="left", shock=True)]), label="DAY 52", zoom=(1.0, 1.15), focus=[960, 560])),
    B("You try the backup radio. Static. You try again. *Static*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#22262e"), E("radio_set", x=960, y=820, scale=2.0, wave=False, night=True), E("bigtext", x=960, y=200, text="SSSHHHHH", size=110, color="#9aa1a9", loop={"shake": 3}), zoom=(1.0, 1.1))),
    B("No voice from the ship. No weather. Nobody who knows if you're still *alive*.",
      S(*surf(storm=False, extra=[E("support_ship", x=700, y=640, scale=.55)]), overlay="NO SIGNAL.", overlayAt=.3, zoom=(1.0, 1.06))),
    B("And that night, Ink doesn't knock three times. She *pounds*.",
      S(*inside(cold=True, night=True, dark=True, view="arm", windowX=1200, extra=[cold(560, 990, sc=1.3, shock=True, facing="right"), KNOCK(1200, 150, 120)]), zoom=(1.0, 1.1), shake=8)),
    B("Over and over. Like she's *panicking*.",
      S(*eye(blink=mv("blink", 0, .6, .1, .3)), overlay="PANIC.", overlayAt=.4, zoom=(1.0, 1.2), shake=6)),
    B("Then she stops. And through the glass, you see something wrapped all around *her*.",
      S(*inside(cold=True, night=True, dark=True, view="net", windowX=1100, extra=[cold(1600, 1500, sc=2.6, facing="left", shock=True)]), zoom=(1.0, 1.3), focus=[1100, 420])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("A net. A huge, torn fishing net, as green as *seaweed*.",
      S(*port(dark_water([E("light_cone", x=960, y=1300, angle=-90, spread=22, len=1500, opacity=.2), octo(960, 560, .9, netted=True)])), overlay="A NET.", overlayAt=.25, zoom=(1.12, 1.0), shake=2)),
    B("Divers call it a ghost net. Lost by a fishing boat, and still *catching* things.",
      S(*sea(.3, seed=21, extra=[E("ghost_net", x=960, y=520, w=1300, h=700, seed=4), E("fish_school", count=6, x0=500, x1=1400, y0=400, y1=650, seed=8, dir=0.0001)]), overlay="GHOST NET.", overlayAt=.3, zoom=(1.0, 1.08))),
    B("Fish. A crab. And now, *Ink*.",
      S(*sea(.6, seed=22, kelp=2, extra=[octo(960, 500, 1.0, netted=True, flash=True)]), zoom=(1.0, 1.15), focus=[960, 520])),
    B("And the net has wrapped itself around your power *cable* too.",
      S(*station(.6, x=700, y=1000, sc=.8, seed=23, net=True), zoom=(1.0, 1.15), focus=[1000, 600])),
    B("Every wave up on the surface jerks the cable. And every jerk pulls Ink a little *tighter*.",
      S(*surf(extra=[E("rect", x0=-300, y0=640, w=2520, h=60, color="#2f5a76")]), overlay="TIGHTER.", overlayAt=.6, zoom=(1.0, 1.1), focus=[1560, 600], shake=3)),
    B("You know the rules. Never dive alone. Never dive at *night*.",
      S(*screen("DIVE RULES", ["1. NEVER DIVE ALONE", "2. NEVER DIVE AT NIGHT", "", {"t": "TIME NOW: 2:40 AM", "red": True}], size=66), zoom=(1.0, 1.08))),
    B("You put on your *suit*.",
      S(*inside(cold=True, night=True, window=False, extra=[diver(960, 990, 1.35, pose="hold", item="torchlight")]), zoom=(1.0, 1.12), focus=[960, 600])),
    B("Your hands shake so badly, it takes you three tries to lock the *helmet*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2a2d34"), diver(960, 1600, 2.8, pose="raise", loop={"shake": 3}), E("bigtext", x=1500, y=300, text="CLICK?", size=100, color="#f5c842", anim=[mv("opacity", 0, 1, .6, .7)]), zoom=(1.0, 1.1), focus=[960, 480])),
    B("Helmet. Air hose. A knife strapped to your *leg*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3a3e46"), diver(960, 1600, 2.8), E("knife", x=1240, y=760, scale=1.8, kr=80), E("hose", x=1180, y=980, x2=500, y2=-900, sag=200), zoom=(1.0, 1.1), focus=[960, 520])),
    B("You drop through the round hatch in the floor, into the black *water*.",
      S(*dark_water([E("light_cone", x=960, y=0, angle=90, spread=16, len=1200, opacity=.22), swim(960, 120, 1.2, rot=180, anim=[mv("y", -100, 500)])]), zoom=(1.0, 1.08))),
    B("The water is so cold, it *burns*.",
      S(*dark_water([diver(960, 1600, 2.8, shock=True)], snow=80), tint=["#1a4a7a", .3], zoom=(1.0, 1.1), focus=[960, 520], shake=3)),
    B("Your headlamp makes one small white circle. Outside of it, there is *nothing*.",
      S(*dark_water([E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#000", opacity=.4), E("light_cone", x=400, y=700, angle=-10, spread=12, len=1500, opacity=.3), swim(400, 760, .9, rot=-80)], snow=90), zoom=(1.0, 1.08), vignette=.7)),
    B("You follow the cable down, one hand on the steel, into the cold *dark*.",
      S(*dark_water([E("rect", x0=1100, y0=-300, w=26, h=1700, color="#1d1f24"), E("light_cone", x=1000, y=420, angle=90, spread=14, len=900, opacity=.25), swim(1060, 360, .9, rot=180, anim=[mv("y", 200, 520)])]), zoom=(1.0, 1.1))),
    B("Then your light finds *her*.",
      S(*dark_water([E("light_cone", x=0, y=900, angle=-25, spread=14, len=1600, opacity=.3), octo(1300, 450, .7, netted=True)]), zoom=(1.0, 1.2), focus=[1300, 500])),
    B("Ink is pressed against one leg of the station, wrapped in green *rope*.",
      S(*station(.8, x=400, y=1050, sc=1.3, seed=24, floods=True, front=[octo(1150, 650, .75, netted=True), swim(1650, 700, .8, rot=80, facing="left")]), zoom=(1.0, 1.1), focus=[1100, 600])),
    B("When she sees you, her skin flashes white. Then *red*.",
      S(*dark_water([octo(960, 480, 1.15, netted=True, flash=True)]), zoom=(1.0, 1.15), focus=[960, 460])),
    B("You don't know if that means help me, or stay *away*.",
      S(*dark_water([E("helmet_view", hud="O2 81%")] , snow=60)[:1] + [octo(960, 600, .9, netted=True, eye="open"), E("helmet_view", hud="AIR OK")], zoom=(1.0, 1.08))),
    B("You start to cut. One rope. Two. *Ten*.",
      S(*dark_water([E("ghost_net", x=960, y=560, w=1500, h=900, seed=6), E("knife", x=900, y=560, scale=2.4, kr=-30, anim=[mv("x", 700, 1200), mv("kr", -30, 20)])]), overlay="10.", overlayAt=.75, zoom=(1.0, 1.1), shake=2)),
    B("Her arm curls around your wrist. Not pulling. Just *holding*.",
      S(*dark_water([E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#0a1a2e", opacity=.5), diver(560, 1650, 2.8, pose="raise"), octo(1500, 500, 1.0, reach=1, eye="open")]), zoom=(1.0, 1.12), focus=[960, 500])),
    B("Through your mask, you can see her eye. Gold. Calm. Watching every move of the *knife*.",
      S(*eye(), E("helmet_view", hud="AIR OK"), zoom=(1.1, 1.2))),
    B("One more rope, and she slides free like *smoke*.",
      S(*sea(.75, seed=25, kelp=3, extra=[E("ghost_net", x=700, y=700, w=700, h=500, seed=8, opacity=.8), octo(1100, 500, .8, anim=[mv("x", 1000, 1700), mv("y", 520, 200), mv("opacity", 1, 0, .5, 1)])]), zoom=(1.0, 1.08))),
    B("She's gone. Into the dark. Without even looking *back*.",
      S(*dark_water([E("light_cone", x=300, y=800, angle=-20, spread=14, len=1600, opacity=.25), swim(300, 860, .9, rot=-75)], snow=70), overlay="GONE.", overlayAt=.4, zoom=(1.12, 1.0))),
    B("You laugh into your helmet. Then you turn to the *cable*.",
      S(*station(.8, x=500, y=1050, sc=1.0, seed=26, floods=True, net=True, front=[swim(1250, 520, .8, rot=-60)]), zoom=(1.0, 1.12), focus=[900, 500])),
    B("And sixty feet above you, a big wave hits the *surface*.",
      S(*surf(extra=[E("rect", x0=-300, y0=560, w=2520, h=80, color="#e6f0f4", opacity=.7, anim=[mv("x0", -2400, 400, 0, .7)])]), zoom=(1.0, 1.1), shake=6)),
    B("The cable jerks. The net jumps. And it wraps around your *air hose*.",
      S(*dark_water([E("hose", x=400, y=-100, x2=500, y2=900, sag=-200, kink=True), E("ghost_net", x=760, y=420, w=600, h=500, seed=10), swim(950, 840, 1.0, rot=-90, shock=True)]), overlay="YOUR AIR.", overlayAt=.6, zoom=(1.0, 1.12), shake=5)),
    B("You pull. It holds. You pull *harder*.",
      S(*dark_water([diver(960, 1650, 2.8, pose="raise", shock=True), E("hose", x=1100, y=650, x2=900, y2=-700, kink=True)]), zoom=(1.0, 1.08), shake=6)),
    B("And the net only pulls *tighter*.",
      S(*dark_water([E("ghost_net", x=960, y=560, w=1100, h=760, seed=16, anim=[mv("scale", 1.2, .9)]), swim(960, 860, .9, rot=-90, shock=True)]), zoom=(1.0, 1.15), shake=4)),
    B("Your knife slips out of your glove and spins away into the *dark*.",
      S(*dark_water([E("knife", x=960, y=300, scale=1.6, kr=0, anim=[mv("y", 300, 950), mv("kr", 0, 540), mv("opacity", 1, .2, .6, 1)])]), zoom=(1.0, 1.1))),
    B("The hose kinks. The air in your helmet starts to taste *wrong*.",
      S(*dark_water([E("helmet_view", hud="AIR LOW", hudRed=True)])[:1] + [E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3a0a0a", opacity=.3), E("helmet_view", hud="AIR LOW", hudRed=True)], zoom=(1.0, 1.1), shake=3)),
    B("Your head starts to spin. Your fingers go numb. Your own light starts to look very far *away*.",
      S(*dark_water([E("light_cone", x=960, y=560, angle=-90, spread=8, len=500, opacity=.2), swim(960, 640, .7, rot=-90, eyesClosed=True)], snow=30), tint=["#000", .35], zoom=(1.0, 1.25), vignette=.85)),
    B("You can't swim up. Up means the bends. And down means the *net*.",
      S(*dark_water([E("bigtext", x=960, y=200, text="UP = BENDS", size=110, color="#ff5a4a"), E("bigtext", x=960, y=940, text="DOWN = NET", size=110, color="#ff5a4a"), swim(960, 620, .9, rot=0, shock=True)]), zoom=(1.0, 1.08))),
    B("And then, in the black water, a light switches *on*.",
      S(*dark_water([E("light_cone", x=1400, y=300, angle=150, spread=14, len=1600, opacity=.35, anim=[mv("opacity", 0, .35, .3, .4)])], snow=60), zoom=(1.0, 1.15), focus=[1400, 300], vignette=.7)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("A flashlight. *Your* flashlight.",
      S(*dark_water([octo(1300, 300, .7, light=150, eye="open")]), overlay="YOUR FLASHLIGHT.", overlayAt=.3, zoom=(1.2, 1.0), focus=[1300, 350])),
    B("Held in the curled arm of a giant *octopus*.",
      S(*dark_water([octo(960, 400, 1.1, light=120)]), zoom=(1.0, 1.1), focus=[960, 500])),
    B("The beam swings across the sand, and there, half buried, is your *knife*.",
      S(*sea(.9, seed=27, kelp=2, rays=False, extra=[E("light_cone", x=1500, y=-100, angle=125, spread=10, len=1300, opacity=.3), E("knife", x=760, y=980, scale=1.4, kr=-15)]), zoom=(1.0, 1.25), focus=[760, 900])),
    B("You kick down. You grab it. You *cut*.",
      S(*dark_water([E("ghost_net", x=960, y=500, w=1200, h=800, seed=12), E("knife", x=960, y=520, scale=2.6, kr=-40, anim=[mv("kr", -40, 40, 0, .5), mv("x", 800, 1200)]), E("hose", x=200, y=1100, x2=1600, y2=-1300)]), zoom=(1.0, 1.1), shake=4)),
    B("The hose goes loose. Cold, clean air rushes into your *helmet*.",
      S(*sea(.6, floor=False, seed=28, extra=[E("light_cone", x=960, y=1200, angle=-90, spread=20, len=1500, opacity=.2)])[:1] + [E("helmet_view", hud="AIR OK")], overlay="AIR.", overlayAt=.4, zoom=(1.1, 1.0))),
    B("Then you saw through the net around the cable, rope by rope, until it drifts away like a dead *jellyfish*.",
      S(*station(.7, x=600, y=1000, sc=.8, seed=29, floods=True, extra=[E("ghost_net", x=1400, y=400, w=600, h=450, seed=14, anim=[mv("y", 500, 150), mv("x", 1300, 1700)])], front=[swim(1000, 620, .7, rot=-50)]), zoom=(1.0, 1.08))),
    B("When you climb back up through the hatch, the lights are bright. The heaters *roar*.",
      S(*inside(tally=58, tallyX=300, bunk=True, bunkX=1700, view="fish", windowX=1250, extra=[you(760, 990, sc=1.25, smile=True, pose="raise")]), label="DAY 58", zoom=(1.0, 1.08))),
    B("Ten minutes later, the radio crackles. Deep Lantern, do you *copy*?",
      S(*inside(radio=True, radioX=960, window=False, extra=[you(1450, 990, sc=1.25, facing="left", shock=True)]), overlay="DO YOU COPY?", overlayAt=.45, zoom=(1.0, 1.15), focus=[960, 600])),
    B("You do. You answer, and you start crying, and you can't *stop*.",
      S(*inside(window=False, bunk=False, radio=True, radioX=500, extra=[you(1100, 1500, sc=2.7, eyesClosed=True, smile=True)]), zoom=(1.0, 1.08), focus=[1100, 520])),
    B("You tell them everything. The knocks. The net. The octopus with your flashlight. There's a long silence. Then somebody on the ship starts to *laugh*.",
      S(*surf(storm=False, extra=[E("support_ship", x=900, y=640, scale=.75), crew(1300, 600, .5, smile=True, item="phone", pose="hold")]), zoom=(1.0, 1.1), focus=[900, 400])),
    B("From that night on, Ink is back. Three knocks. Two in the *morning*.",
      S(*inside(night=True, view="arm", windowX=1300, bunk=True, bunkX=160, extra=[sleeper(160, smile=True)]), label="2:00 AM", zoom=(1.0, 1.08))),
    B("Day sixty. Day seventy. Day ninety. The marks on the wall slowly fill *up*.",
      S(*inside(tally=90, tallyX=200, window=False, extra=[you(1500, 990, sc=1.25, item="patch", pose="raise", facing="left")]), label="DAY 90", zoom=(1.0, 1.1), focus=[700, 400])),
    B("You tell her about Earth. About pizza. About rain. She *listens*. Or she pretends to.",
      S(*port(sea(.5, floor=False, seed=30, extra=[octo(960, 500, 1.0, eye="open")])), zoom=(1.0, 1.1))),
    B("On day ninety-nine, she doesn't *come*.",
      S(*inside(night=True, tally=99, tallyX=200, view="empty", windowX=1300, extra=[you(900, 990, sc=1.25, facing="right")]), label="DAY 99", zoom=(1.0, 1.12), focus=[1200, 500])),
    B("You wait at the window all night, with the lights off and one hand on the glass. *Nothing*.",
      S(*port(dark_water(snow=120)), overlay="NOTHING.", overlayAt=.5, zoom=(1.0, 1.06), vignette=.6)),
    B("And you remember what the computer said. Her kind only lives a few years. And at the end, a mother hides in a den and guards her eggs until they *hatch*.",
      S(*screen("GIANT PACIFIC OCTOPUS", ["LIVES: A FEW YEARS", "MOTHER GUARDS HER EGGS", {"t": "UNTIL THEY HATCH", "red": True}], size=66), zoom=(1.0, 1.1))),
    B("Day one hundred. The sub comes down through the blue, right on *time*.",
      S(*station(.1, x=650, y=990, sc=.7, seed=31, extra=[E("minisub", x=1350, y=300, scale=.8, crew=2, lights=True, moving=True, anim=[mv("y", 100, 420)])]), label="DAY 100", zoom=(1.0, 1.08))),
    B("You lie in a sealed chamber for days, while the pressure slowly lets you *go*.",
      S(*inside(window=False, bunk=True, bunkX=960, extra=[sleeper(960, smile=True), E("gauge", x=1600, y=380, scale=.6, value=60, animProps=["value"], anim=[mv("value", 60, 12)], label="PRESSURE")]), zoom=(1.0, 1.08))),
    B("Then sunlight. Real sunlight. On your *face*.",
      S(E("sky", sky="day"), E("sun", x=1500, y=200, r=80), E("sea", top=760, color="#3f7fa0"), E("support_ship", x=900, y=780, scale=.5), you(700, 1500, sc=2.7, smile=True, eyesClosed=True), zoom=(1.0, 1.08), focus=[800, 520])),
    B("The new crew goes down to take your place. And that night, they call the *ship*.",
      S(*surf(storm=False, extra=[E("support_ship", x=820, y=640, scale=.7)]), label="NIGHT 100", zoom=(1.0, 1.08))),
    B("Something knocked on our window, they say. Three times. Then it led us to a den under the *station*.",
      S(*station(.7, x=960, y=930, sc=.8, seed=32, floods=True, front=[newd(1500, 1010, .8, item="torchlight", pose="hold", facing="left"), E("bigtext", x=960, y=150, text="KNOCK KNOCK KNOCK", size=90, color="#f5c842")]), zoom=(1.0, 1.1))),
    B("It's full of eggs. Thousands of them. Tiny and white, like grains of *rice*.",
      S(*sea(.8, seed=33, rays=False, extra=[E("egg_den", x=960, y=900, scale=1.15, strands=16), E("light_cone", x=1800, y=200, angle=150, spread=14, len=1400, opacity=.22)]), overlay="EGGS.", overlayAt=.4, zoom=(1.0, 1.15), focus=[960, 620])),
    B("And lined up in front of the den, like a gift, is everything you ever lost. A wrench. A glove. Your *flashlight*.",
      S(*sea(.8, seed=34, rays=False, kelp=2, extra=[E("egg_den", x=960, y=780, scale=.8, strands=12), E("rect", x0=520, y0=900, w=220, h=36, rx=10, color="#8a929c"), E("rect", x0=860, y0=890, w=160, h=60, rx=20, color="#e8b23a"), E("item", kind="flashlight", x=1260, y=930, scale=1.5)]), zoom=(1.0, 1.2), focus=[960, 880])),
    B("And there's Ink. Old. Pale. Still *guarding*.",
      S(*sea(.85, seed=35, rays=False, extra=[E("egg_den", x=960, y=1000, scale=1.3, strands=14), octo(960, 700, .7, pale=True, eye="open")]), zoom=(1.0, 1.12), focus=[960, 600])),
    B("She lifts one arm, and she taps the new diver's helmet. Three *times*.",
      S(*sea(.85, seed=36, rays=False, kelp=1, extra=[newd(600, 1600, 2.6), octo(1400, 500, .9, pale=True, reach=.8), E("bigtext", x=1000, y=200, text="KNOCK  KNOCK  KNOCK", size=90, color="#f5c842", anim=[mv("opacity", 0, 1, .4, .5)])]), zoom=(1.0, 1.1))),
    B("And sixty feet above them, on the deck of the ship, you finally *smile*.",
      S(E("sky", sky="night"), E("stars", seed=9), E("moon", x=1500, y=160, r=50), E("sea", top=760, color="#1f3a52"), E("rect", x0=-300, y0=830, w=2520, h=400, color="#3a4048"), E("rect", x0=-300, y0=820, w=2520, h=20, color="#a5423a"), you(900, 1050, sc=1.6, smile=True, item="mug", pose="hold"), zoom=(1.0, 1.1), focus=[900, 600])),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*station(.3, x=960, y=980, sc=.8, seed=37, floods=True, front=[octo(1550, 700, .45, eye="open")]), zoom=(1.0, 1.08))),
]

youtube = {
    "title": "Something Knocks on My Underwater Station Every Night at 2 AM | 100 Days Under the Ocean",
    "description": ("You are alone in an underwater station, sixty feet down in the Pacific, for one hundred days. On day nineteen, at two in the morning, "
                    "something knocks on the outside of the hull. Three times. Every night. A fictional animated survival story with real ocean science: "
                    "the bends, ghost nets and the giant Pacific octopus.\n\n"
                    "Would you have gone out into the black water to cut her free? 👇\n\n"
                    "100 Days Under the Ocean is part of our 100 Days series: one person, one remote base, one day counter. A new animated story every day. Subscribe so you don't miss the next one.\n\n"
                    "#animation #storytime #whatwouldyoudo"),
    "tags": ["100 days under the ocean", "underwater station", "giant pacific octopus", "octopus story", "animated story", "survival story",
             "ghost net", "deep sea", "storytime", "what would you do"],
    "thumb": {"part": 1, "beat": 6, "t": 0.6, "text": "WHO'S KNOCKING?",
              "scene": S(*sea(1, floor=False, rays=False, snow=40), E("octo_eye", x=1340, y=470, scale=.78), E("porthole", cx=1340, cy=470, r=440, wall="#3a3e46"), zoom=(1.0, 1.0), vignette=.15)},
}
ep = {"episode": 8, "title": "The Knock at Sixty Feet",
      "series": {"name": "100 DAYS UNDER THE OCEAN", "label": "60 FEET DOWN", "file": "Story_008_The_Knock_at_Sixty_Feet",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "100 DAYS"},
      "youtube": youtube,
      "summary": "Fiction. Alone for 100 days in Deep Lantern, a station 60 ft down in the Pacific (storm, sub has 3 seats, you stay; can't swim up: the bends). Day 1 leak patched. Day 19, 2 AM: three knocks on the hull every night. Night 26: a giant Pacific octopus (Ink) taps the glass; she opens a crab jar and steals a wrench, a glove, your flashlight. Day 47 power cable pulled, cold; day 52 radio dies; Ink pounds — she is caught in a ghost net that is also wrapped around the cable. Night dive, you cut her free; the net catches your air hose, knife lost; Ink lights the sand with your stolen flashlight; you cut free and clear the cable. Day 99 she doesn't come; day 100 rescue; the new crew is knocked three times and led to her den full of eggs, with your lost things lined up in front.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
