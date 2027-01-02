"""Story 014 — Could You Survive: "The City With No Water". A fictional survivor in the real 1906 San Francisco earthquake and fire
(18–21 April 1906). Every fact is checked in sources.md. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001–013) ----------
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

# ---------- cast (1906 clothes) ----------
YOU = dict(tunic="#4a5a6e", hat="cap", capColor="#3a3a44", hair="#6b4226", legs="#2f3038", belt="#2a2a30", skin="#f1d9bf")
MOM = dict(dress=True, tunic="#6a4a5a", hair="#5a3a24", skin="#f1d9bf")
NELL = dict(dress=True, tunic="#d98aa0", hair="#8a5a2a", longHair=True, skin="#f4e1cc")
ROSSI = dict(tunic="#f1ece0", belt="#5b4433", legs="#3a3a42", hair="#2a1d14", beard=True, beardColor="#2a1d14", skin="#e6c2a0")
SOLDIER = dict(hat="campaign", capColor="#8a7a4a", tunic="#3f4a6a", legs="#6b6245", belt="#5b4433", hair="#3a2a20", skin="#e6c2a0")
FIREMAN = dict(hat="fireman", tunic="#2a3a6a", legs="#22222a", capColor="#1d1f24", hair="#3a2a20")
GENT = dict(hat="bowler", tunic="#2f3038", legs="#2a2a30", hair="#2a1d14", skin="#e6c2a0")
COOK = dict(dress=True, tunic="#7a8a6a", hair="#4a3324", hat="coif", skin="#f1d9bf")
def P(x, y=1000, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base, dsc=1.15):
    def f(x, y=1000, sc=dsc, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, mom, rossi, soldier, fireman, gent, cook = (_c(b) for b in (YOU, MOM, ROSSI, SOLDIER, FIREMAN, GENT, COOK))
nell = _c(NELL, .72)
def crowd(n=8, **kw): d = dict(count=n, y0=960, y1=1060, size=.95); d.update(kw); return E("crowd", **d)

# ---------- backgrounds ----------
def bg(c): return E("rect", x0=-300, y0=-300, w=2520, h=1700, color=c)
def sky(kind="dawn", seed=4):
    els = [E("sky", sky=kind)]
    if kind in ("night", "darknight"): els.append(E("stars", seed=seed))
    if kind == "day": els += [E("cloud", x=420, y=170, w=300), E("cloud", x=1500, y=120, w=240)]
    return els
def homes(kind="dawn", seed=5, n=6, tilt=0, crack=0, burning=0, burnSet=None, smoke=None, chimneyFire=None, broken=None, glow=False, lit=False,
          extra=(), front=(), street_crack=0, anim=None, y=880, sc=1.0, bw=None):
    bw = bw or max(360, 2080 // n)
    night = kind in ("night", "darknight", "red")
    els = sky(kind, seed)
    if glow: els.append(E("firestorm", top=y - 420 * sc, h=180, ground="#1d1f24"))
    row = E("victorian_row", x=960, y=y, seed=seed, count=n, tilt=tilt, crack=crack, burning=burning, night=night, lit=lit, scale=sc, bw=bw)
    for k, v in (("burnSet", burnSet), ("smoke", smoke), ("chimneyFire", chimneyFire), ("broken", broken)):
        if v is not None: row[k] = v
    st = E("cobble_street", top=y + 20, dark=night, crack=street_crack)
    if anim: st["anim"] = [anim]; st["animProps"] = ["crack"]
    els += [st, row] + list(extra)
    if burning: els.append(E("embers", count=60, seed=seed))
    return els + list(front)
def downtown(kind="dawn", seed=8, n=6, burning=0, bricks=False, crack=0, anim=None, extra=(), front=(), glow=False, signs=None):
    night = kind in ("night", "darknight", "red")
    els = sky(kind, seed)
    if glow: els.append(E("firestorm", top=480, h=200, ground="#1d1f24"))
    st = E("cobble_street", top=900, dark=night, crack=crack)
    if anim: st["anim"] = [anim]; st["animProps"] = ["crack"]
    sf = E("storefronts", x=960, y=900, seed=seed, count=n, dark=night, burning=burning, scale=1.05)
    if signs: sf["signs"] = signs
    els += [st, sf] + list(extra)
    if bricks: els.append(E("falling_bricks", count=26, seed=seed, ground=900))
    if burning: els.append(E("embers", count=60, seed=seed))
    return els + list(front)
def kitchen(**kw): extra = kw.pop("extra", ()); return [E("stove_in", **kw)] + list(extra)
def parlor(dark=0, extra=()): return [E("parlor_in", dark=dark, rain=False)] + list(extra)
def sfmap(step=0, **kw): return [bg("#24303a"), E("sf_map", x=960, y=544, step=step, **kw)]
def park(kind="day", extra=(), front=(), tents_n=7):
    els = sky(kind) + [E("hills", top=760, color="#5f7a3e"), E("field", color="#6a8a44", seed=9, y=860)]
    for i, x in enumerate((140, 1790)): els.append(E("tree", x=x, y=900, seed=20 + i, size=1.6))
    els.append(E("tents", x=960, y=900, count=tents_n, seed=3, night=kind in ("night", "darknight")))
    return els + list(extra) + list(front)
def docks(kind="day", extra=(), front=(), crowd_n=12, ferry_x=1100, glow=False):
    els = sky(kind) + ([E("firestorm", top=560, h=160, ground="#1d1f24")] if glow else []) + [E("sea", top=700, color="#3f6b86"),
           E("ferry", x=ferry_x, y=800, scale=.9, crowd=True, moving=True)]
    els += [E("rect", x0=-300, y0=880, w=2520, h=600, color="#6a5440"), E("rect", x0=-300, y0=880, w=2520, h=16, color="#4a3a2a")] + list(extra)
    if crowd_n: els.append(crowd(crowd_n, y0=960, y1=1070, item="bundle", itemShare=.5))
    return els + list(front)
def roof(kind="red", extra=(), front=(), embers=90, fire=True):
    els = sky(kind) + ([E("firestorm", top=760, h=260, ground="#1d1f24")] if fire else [])
    els += [E("skyline", seed=7, color="#241c1a", minH=80, maxH=240, base=780),
            E("rect", x0=-300, y0=800, w=2520, h=700, color="#4a3a34"), E("rect", x0=-300, y0=800, w=2520, h=14, color="#2a201c"),
            E("rect", x0=1380, y0=560, w=60, h=250, color="#7a3a2e")]
    for x in range(-300, 2300, 90): els.append(E("rect", x0=x, y0=814, w=4, h=700, color="#3a2c28"))
    els += list(extra)
    if embers: els.append(E("embers", count=embers, seed=17, y0=0, y1=1000))
    return els + list(front)
def card(lines, size=92, lh=140, color="#14110e"): return [bg(color), E("parchment", x=960, y=544, lines=lines, size=size, lh=lh)]
def wagon(x=960, y=1010, sc=.9, **kw): return E("milk_wagon", x=x, y=y, scale=sc, **kw)
def can(x, y=1000, sc=1.0, **kw): return E("milk_can", x=x, y=y, scale=sc, **kw)
RED = "red"
QUAKE = mv("crack", 0, 1, 0, .45, "out")

# ===================== CHAPTER 1 — 5:12 AM =====================
P1 = [
    B("Five twelve AM.", S(*downtown("dawn", seed=8, bricks=True, crack=.5, front=[wagon(1250, 1010, .9, rear=True, cans=3), you(640, 1240, 1.9, pose="scared", facing="right")]),
                          label="5:12 AM", zoom=(1.1, 1.0), shake=16, focus=[900, 620])),
    B("The street under your wagon starts to *roll*.",
      S(*downtown("dawn", seed=11, anim=QUAKE, front=[wagon(760, 1010, .85, moving=True, driver=dict(YOU, shock=True), cans=3)]), zoom=(1.0, 1.1), shake=12)),
    B("Your milk cans smash onto the *stones*. Milk runs between the cobbles.",
      S(bg("#8a8478"), E("cobble_street", top=640, rails=False, crack=.6), can(700, 900, 1.6, tipped=True, spill=.9), can(1180, 880, 1.4, tipped=True, spill=.6), can(1500, 900, 1.5),
        zoom=(1.15, 1.0), shake=10)),
    B("San Francisco. April eighteenth, nineteen oh *six*.",
      S(*sfmap(0, title="APRIL 18, 1906", pins=[{"x": 320, "y": -80, "label": "SAN FRANCISCO"}]), zoom=(1.0, 1.12), focus=[1100, 480])),
    B("Along the coast, the ground is splitting open for almost three hundred *miles*.",
      S(*sfmap(0, epicenter=True), overlay="296 MILES", overlayAt=.5, zoom=(1.0, 1.1), shake=6)),
    B("You're sixteen. You drive a milk wagon, every morning, before the city wakes *up*.",
      S(*homes("dawn", seed=5, front=[wagon(960, 1010, .85, moving=True, driver=dict(YOU, smile=True))]), label="YOU, 16", zoom=(1.0, 1.08), pan=[[0, 0], [-60, 0]])),
    B("The shaking stops. Daisy, your horse, is *trembling*.",
      S(*downtown("dawn", seed=12, front=[wagon(900, 1010, .95, cans=1, driver=YOU)]), zoom=(1.0, 1.15), focus=[1340, 640])),
    B("You count. Ten seconds. Fifteen. *Twenty*.",
      S(*downtown("dawn", seed=12, front=[you(900, 1040, 1.5, shock=True, facing="right"), E("horse", x=1450, y=1040, scale=.9, color="#8a5a3a")]), zoom=(1.0, 1.1), focus=[1000, 600])),
    B("Then the real earthquake *hits*.",
      S(*downtown("dawn", seed=14, bricks=True, anim=QUAKE, front=[you(900, 1040, 1.3, pose="scared")]), overlay="THE REAL ONE", zoom=(1.2, 1.0), shake=22)),
    B("The whole street rises and falls like a *wave*.",
      S(*homes("dawn", seed=9, tilt=6, anim=QUAKE, front=[wagon(960, 1030, .8, rear=True)]), zoom=(1.08, 1.0), shake=18)),
    B("Chimneys snap off the roofs. Bricks pour down like *rain*.",
      S(*homes("dawn", seed=6, tilt=4, broken=2, extra=[E("falling_bricks", count=30, seed=6, ground=900)]), zoom=(1.0, 1.1), shake=14)),
    B("A stone ledge falls from a hotel. The man walking ahead of you is *gone*.",
      S(*downtown("dawn", seed=15, bricks=True, signs=["HOTEL", "HOTEL"], front=[E("dustcloud", x=1300, y=1000, scale=1.4), you(600, 1040, 1.25, pose="scared", facing="right")]), zoom=(1.0, 1.12), shake=12)),
    B("You can't stand. You can't even *crawl*.",
      S(*downtown("dawn", seed=15, anim=QUAKE, front=[you(900, 1060, 1.5, pose="crawl")]), zoom=(1.15, 1.25), shake=16, focus=[900, 800])),
    B("Across the street, the front wall peels off a boarding house. You can see right inside. Beds. A table. A lamp, still *burning*.",
      S(*downtown("dawn", seed=17, bricks=True, extra=[E("ruins", x=1250, y=900, seed=5, count=3, scale=.8), E("lantern", x=1250, y=640, scale=1.2, lit=True)], front=[you(600, 1050, 1.3, pose="scared", facing="right")]), zoom=(1.0, 1.15), focus=[1150, 620], shake=8)),
    B("Forty-five seconds. Maybe a full *minute*.", S(*card(["45–60", "SECONDS"], size=150, lh=190), zoom=(1.0, 1.1), shake=8)),
    B("Then, *silence*. Just dust, and dogs barking.",
      S(*downtown("overcast", seed=16, extra=[E("dustcloud", x=600, y=960, scale=1.6), E("dustcloud", x=1500, y=980, scale=1.3)], front=[you(960, 1040, 1.3)]), zoom=(1.0, 1.06))),
    B("First rule after an earthquake: get away from brick *walls*.",
      S(*downtown("overcast", seed=16, front=[you(960, 1060, 1.3, pose="pull", facing="left"), E("horse", x=600, y=1060, scale=.85, color="#8a5a3a", flip=True)]), overlay="AWAY FROM WALLS", zoom=(1.0, 1.08))),
    B("Down the street, a theater dome has crashed into the fire *station*.",
      S(*downtown("overcast", seed=18, signs=["FIRE DEPT", "THEATER"], extra=[E("ruins", x=1100, y=900, seed=4, count=5, smoke=True, scale=.7)],
                  front=[fireman(500, 1040, pose="scared"), fireman(760, 1050, pose="point", facing="right")]), zoom=(1.0, 1.1))),
    B("Inside, the city's fire chief lies badly hurt under the *rubble*.",
      S(*downtown("overcast", seed=18, extra=[E("ruins", x=960, y=900, seed=6, count=6, scale=.8)], front=[fireman(960, 1060, pose="lie"), fireman(700, 1040, pose="kneel", facing="right")]),
        zoom=(1.05, 1.18), focus=[960, 700])),
    B("A fireman opens a *hydrant*.", S(*homes("overcast", seed=21, front=[fireman(700, 1040, pose="hold", item="wrench", facing="right"), E("hydrant", x=1100, y=1040, scale=1.5, open=True)]), zoom=(1.0, 1.12), focus=[1000, 700])),
    B("Nothing. Not one *drop*.", S(bg("#4a4640"), E("hydrant", x=960, y=1080, scale=3.0, open=True), zoom=(1.0, 1.15), focus=[1150, 560], overlay="NO WATER", overlayAt=.3)),
    B("The quake has smashed the big water pipes under the *city*.",
      S(bg("#5a4030"), E("rect", x0=-300, y0=-300, w=2520, h=480, color="#8a8478"), E("rect", x0=-300, y0=170, w=2520, h=14, color="#3a3834"),
        E("rect", x0=-300, y0=520, w=1130, h=110, color="#3a4650"), E("rect", x0=1010, y0=560, w=1300, h=110, color="#3a4650"),
        E("rect", x0=800, y0=500, w=40, h=150, color="#2a323a"), E("rect", x0=1000, y0=540, w=40, h=150, color="#2a323a"),
        E("puddle", x=920, y=780, scale=1.6, color="#5a7a90"), E("smoke", x=920, y=640, scale=.5, opacity=.5), zoom=(1.0, 1.12), label="UNDER THE STREET", overlay="BROKEN PIPES", overlayAt=.4)),
    B("And over the rooftops, the first columns of smoke start to *rise*.",
      S(*homes("dawn", seed=7, smoke=1, chimneyFire=4, extra=[E("smoke", x=400, y=500, scale=1.4), E("smoke", x=1600, y=460, scale=1.6)], front=[you(960, 1040, 1.2, shock=True)]), zoom=(1.0, 1.1))),
    B("Home. Mom. Your little sister, *Nell*.", S(*parlor(0, [mom(800, 1000, 1.3, shock=True), nell(1100, 1000, .85, pose="scared")]), zoom=(1.0, 1.1), tint=["#704214", .3], label="HOME")),
    B("You whip Daisy into a gallop, west, toward Van Ness *Avenue*.",
      S(*sfmap(1, vanness=True, you=[300, -120], pins=[{"x": -20, "y": -40, "label": "HOME"}]), zoom=(1.0, 1.15), focus=[900, 520])),
    B("People stand in the street in their nightclothes. Nobody *speaks*.",
      S(*homes("overcast", seed=22, tilt=2, front=[crowd(10, seed=7), wagon(1500, 1040, .7, moving=True, driver=YOU)]), zoom=(1.0, 1.08), pan=[[40, 0], [-40, 0]])),
    B("In the Mission, a hotel on Valencia Street sinks into the soft *ground*.",
      S(*homes("overcast", seed=27, n=4, bw=420, tilt=9, crack=1, front=[E("dustcloud", x=960, y=960, scale=1.5)]), label="VALENCIA STREET", zoom=(1.0, 1.1), shake=6)),
    B("The people on the fourth floor just step out, onto the *street*.",
      S(*homes("overcast", seed=27, n=4, bw=520, tilt=7, y=1240, extra=[E("cobble_street", top=1000)], front=[crowd(6, seed=13, y0=1010, y1=1070, pose="scared")]), zoom=(1.0, 1.08))),
    B("Your wooden house is still standing. Crooked, but *standing*.",
      S(*homes("overcast", seed=23, n=3, bw=520, tilt=4, crack=.8, front=[wagon(1500, 1030, .7)]), zoom=(1.0, 1.1), label="YOUR HOUSE")),
    B("Mom is on the steps with Nell in her arms. Both *alive*.",
      S(*homes("overcast", seed=23, n=3, tilt=4, crack=.8, front=[mom(900, 1020, 1.3, smile=True), nell(1050, 1020, .85, smile=True), you(1350, 1030, 1.3, smile=True, facing="left")]), zoom=(1.0, 1.1))),
    B("Nell won't stop shaking. You put your cap on her head. It covers her whole *face*.",
      S(bg("#3a3040"), nell(960, 1300, 2.4, hat="cap", capColor="#3a3a44", smile=True), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Inside, every picture is on the floor. The piano has walked halfway across the *room*.",
      S(*parlor(.1, [E("debris", top=900, count=6, seed=5), mom(1300, 1000, 1.3, shock=True, facing="left")]), zoom=(1.0, 1.1), tint=["#704214", .2])),
    B("\"I'll make coffee,\" Mom says. \"We all need *coffee*.\"",
      S(*kitchen(kettle=True, pan=True, crack=.6, extra=[mom(1150, 1000, 1.35, pose="hold", item="mug", facing="left")]), zoom=(1.0, 1.1))),
    B("You look at the chimney. It's cracked right *through*.", S(*kitchen(kettle=True, crack=1, window=False), zoom=(1.0, 1.35), focus=[790, 300])),
    B("\"No fire,\" you say. \"Not *today*.\"", S(bg("#2a2026"), you(960, 1480, 2.8, facing="left"), zoom=(1.0, 1.1), focus=[960, 480])),
    B("But a few blocks away, on Hayes Street, a woman is making *breakfast*.",
      S(*kitchen(fire=True, pan="eggs", crack=.7, view="day", extra=[cook(1150, 1000, 1.35, facing="left", smile=True)]), label="HAYES STREET", zoom=(1.0, 1.15), focus=[800, 560])),
]

# ===================== CHAPTER 2 — THE FIRE WITH NO WATER =====================
P2 = [
    B("Nine thirty AM. Her stove heats the broken *chimney*.", S(*kitchen(fire=True, pan="eggs", crack=1, wallFire=.2), label="9:30 AM", zoom=(1.0, 1.2), focus=[790, 420])),
    B("The wall behind it catches *fire*.",
      S(E("stove_in", fire=True, pan="eggs", crack=1, wallFire=0, animProps=["wallFire"], anim=[mv("wallFire", .1, 1, 0, .8)]), cook(1300, 1000, 1.35, pose="scared", facing="left"), zoom=(1.0, 1.1))),
    B("Then the *roof*.", S(*homes("day", seed=31, n=4, burning=.9, burnSet=[1], front=[crowd(6, seed=4)]), zoom=(1.0, 1.12), focus=[760, 500])),
    B("There's no water to stop it. So it *spreads*.", S(*homes("day", seed=31, burning=.8, burnSet=[0, 1, 2], extra=[E("hydrant", x=1500, y=1010, scale=1.2, open=True)]), zoom=(1.0, 1.08), pan=[[0, 0], [-80, 0]])),
    B("People will call it the *ham* and eggs fire.", S(*card(["THE", "\"HAM AND EGGS\"", "FIRE"], size=110, lh=160), zoom=(1.0, 1.08))),
    B("It races east, straight toward City *Hall*.", S(*sky("overcast"), E("cobble_street", top=900), E("city_hall", x=960, y=900, scale=.95), E("firestorm", top=980, h=160, ground="#1d1f24"), zoom=(1.0, 1.1), label="CITY HALL")),
    B("On the way, it reaches the Mechanics' Pavilion, a giant hall turned into a *hospital*.",
      S(*downtown("day", seed=42, signs=["PAVILION", "HOSPITAL"], extra=[E("smoke", x=1300, y=420, scale=1.5)], front=[crowd(8, seed=14, pose="run")]), label="MECHANICS' PAVILION", zoom=(1.0, 1.08))),
    B("Doctors and nurses rush out more than three hundred patients as the fire *arrives*.",
      S(*downtown("day", seed=42, signs=["PAVILION", "HOSPITAL"], burning=.6, front=[gent(700, 1060, 1.0, pose="lie", hat="none"), P(900, 1040, 1.15, **dict(MOM, tunic="#f4f0e6", hat="coif")), P(1200, 1040, 1.15, **dict(GENT, hat="none", tunic="#f4f0e6", pose="pull", facing="left"))]), zoom=(1.0, 1.1))),
    B("Soldiers march down Market Street with rifles on their *shoulders*.",
      S(*downtown("day", seed=33, front=[soldier(500 + i * 260, 1040, 1.1, pose="walk", item="rifle") for i in range(5)]), zoom=(1.0, 1.08), pan=[[60, 0], [-60, 0]])),
    B("General Frederick Funston has sent in the *army*.", S(bg("#2a2620"), soldier(960, 1480, 2.8, facing="left"), zoom=(1.0, 1.1), focus=[960, 480], label="GEN. FUNSTON")),
    B("Then the mayor gives an order. Soldiers may shoot anyone caught *looting*.",
      S(*card(["PROCLAMATION", "LOOTERS", "WILL BE SHOT"], size=100, lh=150), zoom=(1.0, 1.1))),
    B("And nobody may light a stove indoors. Not one, in the whole *city*.", S(*kitchen(fire=False, pan=True, crack=1, dark=True, window=False), overlay="NO FIRES INSIDE", zoom=(1.0, 1.1))),
    B("So families cook in the street, on stoves dragged onto the *sidewalk*.",
      S(*homes("day", seed=34, tilt=2, extra=[E("cauldron", x=700, y=1010, scale=.6, fire=True)], front=[mom(950, 1020, 1.2, pose="hold", item="bowl"), nell(1120, 1020, .8)]), zoom=(1.0, 1.1))),
    B("You have a wagon. And the city is full of hurt *people*.",
      S(*homes("day", seed=35, front=[wagon(1250, 1030, .85), you(600, 1040, 1.25, pose="point", facing="right")]), zoom=(1.0, 1.08))),
    B("You stack the milk cans behind the house. You're going to need the *space*.",
      S(*homes("day", seed=23, n=3, tilt=4, crack=.8, front=[can(1300, 1010), can(1380, 1020), can(1460, 1010), can(1540, 1025), you(1000, 1040, 1.25, pose="hold", item="milkcan", facing="right")]), zoom=(1.0, 1.12), focus=[1250, 700])),
    B("A girl with a broken arm. An old man who can't *walk*.",
      S(*homes("day", seed=36, tilt=3, front=[nell(760, 1030, .8, dress=True, tunic="#7fa0c0", hair="#2a1d14", pose="cough"), gent(1100, 1040, 1.15, pose="kneel", hat="none", hair="#d8d8d8")]), zoom=(1.0, 1.1))),
    B("You drive them to Golden Gate Park. It's turning into a city of *tents*.",
      S(*park("day", front=[wagon(760, 1040, .8, moving=True, driver=YOU), crowd(8, seed=11, x0=1100, x1=1800)]), label="GOLDEN GATE PARK", zoom=(1.0, 1.08))),
    B("A nurse waves you in and points at the grass. \"Put them there. Then go get *more*.\"",
      S(*park("day", front=[P(760, 1040, 1.2, **dict(MOM, tunic="#f4f0e6", hat="coif", skin="#e6c2a0")), gent(1150, 1060, 1.0, pose="lie", hat="none", hair="#d8d8d8"), you(1450, 1040, 1.2, facing="left")]), zoom=(1.0, 1.1))),
    B("Trip after trip. All *day*.", S(*sfmap(1, you=[-300, 60], pins=[{"x": -20, "y": -40, "label": "HOME"}], ferry=False), zoom=(1.05, 1.15), focus=[760, 560])),
    B("On your fifth trip, a soldier grabs Daisy's bridle. \"That wagon belongs to the army *now*.\"",
      S(*downtown("day", seed=36, front=[wagon(900, 1030, .85, driver=dict(YOU, shock=True)), soldier(1500, 1040, 1.2, pose="point", facing="left", item="rifle")]), zoom=(1.0, 1.12), focus=[1250, 640])),
    B("You point at the old man moaning in the back. The soldier looks. And lets you *go*.",
      S(bg("#2a2620"), soldier(960, 1480, 2.8, facing="left"), zoom=(1.08, 1.0), focus=[960, 480])),
    B("At two thirty, near the Mint, the army starts setting off *dynamite*.", S(*downtown("day", seed=37, extra=[E("blast", x=1000, y=900, size=1.1, k=0, animProps=["k"], anim=[mv("k", 0, 1, 0, .9, "out")])]), label="2:30 PM", zoom=(1.0, 1.1), shake=16)),
    B("The plan: blow up buildings, so the fire has nothing left to *eat*.",
      S(*downtown("day", seed=38, extra=[E("ruins", x=760, y=900, seed=9, count=4, scale=.7)], front=[soldier(1300, 1040, 1.2, pose="point", facing="left")]), zoom=(1.0, 1.1))),
    B("But some crews use the wrong explosive. Black *powder*.", S(bg("#2a2620"), E("barrel", x=960, y=900, scale=1.6, color="#2a2a2e"), E("bigtext", x=960, y=420, text="BLACK POWDER", size=110, color="#f5c842"), zoom=(1.0, 1.12))),
    B("It throws burning wood into streets that weren't on fire *yet*.",
      S(*homes("day", seed=39, burning=.6, burnSet=[3, 4], extra=[E("blast", x=1500, y=880, size=.8, k=.3, animProps=["k"], anim=[mv("k", .2, 1, 0, 1, "out")])]), zoom=(1.08, 1.0), shake=10)),
    B("City Hall, already wrecked by the quake, burns. Its tower stands over the ruins like a *skeleton*.",
      S(*sky("red"), E("cobble_street", top=900, dark=True), E("city_hall", x=960, y=900, scale=.95, ruin=True, smoke=True), E("embers", count=50, seed=4), zoom=(1.0, 1.15), focus=[960, 380])),
    B("That night, nobody needs a lamp. The whole sky is *orange*.",
      S(*homes("red", seed=40, glow=True, tilt=3, front=[mom(800, 1020, 1.2), you(1000, 1030, 1.25), nell(1150, 1020, .8)]), zoom=(1.0, 1.08))),
    B("Mom counts what's left. A loaf of bread. Four eggs. And twelve cans of milk you never *delivered*.",
      S(*homes("red", seed=23, n=3, tilt=4, crack=.8, glow=True, front=[mom(800, 1020, 1.2, pose="hold", item="bowl"), can(1100, 1010), can(1180, 1020), can(1260, 1010), can(1340, 1025)]), zoom=(1.0, 1.12), focus=[1050, 700])),
    B("All night, the dynamite keeps going off. Boom. Then quiet. Then *boom*.",
      S(*homes("night", seed=41, glow=True, n=5, extra=[E("blast", x=1500, y=700, size=.6, k=.2, animProps=["k"], anim=[mv("k", 0, 1, 0, .8, "out")])]), zoom=(1.0, 1.06), shake=6)),
    B("You sleep sitting up in the wagon, in front of your *house*, with the reins in your hands in case Daisy bolts.",
      S(*homes("night", seed=23, n=3, tilt=4, crack=.8, glow=True, front=[wagon(1100, 1030, .9, driver=dict(YOU, eyesClosed=True))]), zoom=(1.0, 1.1))),
    B("At sunrise, a soldier rides down your *street*.", S(*homes("dawn", seed=23, n=3, tilt=4, crack=.8, front=[E("horse", x=1300, y=1040, scale=.9, color="#3a2a20", run=True, flip=True), soldier(1300, 840, 1.0, pose="point", facing="left")]), label="DAY 2", zoom=(1.0, 1.08))),
    B("\"Get ready to leave,\" he shouts. \"The fire is coming *this* way.\"",
      S(bg("#3a2a26"), soldier(960, 1480, 2.8, shout=True, pose="point", facing="left"), zoom=(1.08, 1.2), focus=[960, 480], overlay="GET OUT")),
]

# ===================== CHAPTER 3 — VAN NESS =====================
P3 = [
    B("Day two. Thursday, April nineteenth. The fire has burned for a whole day, and it is still *growing*.", S(*sfmap(2, vanness=True, pins=[{"x": -20, "y": -40, "label": "HOME"}]), label="APRIL 19", zoom=(1.0, 1.1))),
    B("Half the city is walking to the water, dragging trunks over the *stones*.",
      S(*downtown("overcast", seed=41, glow=True, front=[crowd(14, seed=21, item="bundle", itemShare=.7)]), zoom=(1.0, 1.08), pan=[[60, 0], [-60, 0]])),
    B("The railroad's ferries carry people across the bay to Oakland. For *free*.",
      S(*docks("overcast", glow=True), label="THE FERRIES", zoom=(1.0, 1.08))),
    B("The crowd at the docks is so thick, you can't even see the *water*.",
      S(*docks("overcast", crowd_n=26, glow=True), zoom=(1.1, 1.2), focus=[960, 700])),
    B("People carry the strangest things. A birdcage. A sewing machine. A clock with no *hands*.",
      S(*docks("overcast", crowd_n=10, front=[P(800, 1050, 1.2, **dict(MOM, tunic="#7a6a4a", item="bundle", pose="hold")), gent(1150, 1050, 1.2, item="chest", pose="hold", facing="left")]), zoom=(1.0, 1.12), focus=[960, 700])),
    B("But Mom won't go. \"Your father built this house with his own hands,\" she says. \"I'm not leaving it to *burn*.\"", S(*parlor(0, [mom(900, 1000, 1.4, facing="right", angry=True), you(1250, 1000, 1.35, facing="left")]), zoom=(1.0, 1.12))),
    B("So you make a deal. Nell goes across the bay with Mrs. Rossi from next *door*.",
      S(*homes("overcast", seed=23, n=3, tilt=4, crack=.8, front=[P(760, 1020, 1.15, **dict(MOM, tunic="#3a5a4a", hair="#1d1410", hat="bonnet")), nell(950, 1020, .8, item="bundle", pose="hold"), rossi(1400, 1030, facing="left")]), zoom=(1.0, 1.1))),
    B("Nell hands your cap back. You put it back on her head. \"Give it to me when you come *home*.\"",
      S(bg("#2a3040"), nell(760, 1300, 2.2, hat="cap", capColor="#3a3a44", facing="right"), you(1250, 1480, 2.6, facing="left", hat="none", smile=True), zoom=(1.0, 1.08), focus=[960, 500])),
    B("Mom stays. You stay. And so does Mr. Rossi, with his wife's *orders*: save the house.",
      S(*homes("overcast", seed=24, n=3, tilt=2, front=[mom(700, 1020, 1.2), you(950, 1030, 1.25), rossi(1250, 1030, 1.2, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("At the dock, Nell waves from the rail until you can't see her *anymore*.",
      S(*docks("day", ferry_x=1250, crowd_n=0, front=[you(500, 1040, 1.3, pose="raise", facing="right")]), zoom=(1.08, 1.0), pan=[[0, 0], [-80, 0]])),
    B("By evening, the fire is at Van Ness Avenue. This is where the army makes its last *stand*.",
      S(*sfmap(2, vanness=True, pins=[{"x": -20, "y": -40, "label": "HOME"}], labels=[{"t": "LAST STAND", "x": 250, "y": -200, "size": 44, "color": "#1d1f24"}]), zoom=(1.0, 1.15), focus=[980, 420])),
    B("A wide avenue, lined with the finest mansions in *town*.", S(*homes("dusk", seed=44, n=4, bw=460, glow=True, lit=True), label="VAN NESS AVE", zoom=(1.0, 1.08), pan=[[0, 0], [80, 0]])),
    B("The plan: blow them up, so the fire can't *cross*.", S(*homes("dusk", seed=44, n=4, bw=460, glow=True, front=[soldier(700, 1040, 1.15, item="rifle"), soldier(1250, 1040, 1.15, pose="point", facing="left")]), zoom=(1.0, 1.1))),
    B("Their owners stand on the sidewalk in fine coats, and *watch*.",
      S(*homes("dusk", seed=44, n=4, bw=460, glow=True, front=[gent(700, 1040, 1.15, hat="bowler"), P(920, 1040, 1.1, **dict(MOM, tunic="#5a2a4a", hat="bonnet", capColor="#2a1d14")), gent(1500, 1040, 1.1, beard=True, facing="left")]), zoom=(1.0, 1.1))),
    B("*Boom*. A wall of dust.", S(*homes("dusk", seed=44, n=4, bw=460, glow=True, extra=[E("blast", x=760, y=880, size=1.3, k=0, animProps=["k"], anim=[mv("k", 0, 1, 0, 1, "out")])]), zoom=(1.2, 1.05), shake=22)),
    B("*Boom*. Another one.", S(*homes("dusk", seed=45, n=4, bw=460, glow=True, extra=[E("ruins", x=500, y=900, seed=3, count=3, scale=.6), E("blast", x=1300, y=880, size=1.3, k=0, animProps=["k"], anim=[mv("k", 0, 1, 0, 1, "out")])]), zoom=(1.2, 1.05), shake=22)),
    B("Blocks away, your own front window *cracks*.", S(*parlor(.3, [you(700, 1000, 1.35, pose="scared"), E("dustcloud", x=1020, y=560, scale=.8)]), zoom=(1.0, 1.15), shake=10, focus=[1020, 400])),
    B("Mom sweeps up the glass, like it's a normal *Thursday*.", S(*parlor(.3, [mom(1000, 1000, 1.35, pose="dig", item="broom")]), zoom=(1.0, 1.1))),
    B("Eleven thirty PM. A line of soldiers stands along the *avenue*. Their faces are black with smoke.",
      S(*homes("night", seed=46, glow=True, n=5, front=[soldier(300 + i * 330, 1040, 1.1, item="rifle") for i in range(5)]), label="11:30 PM", zoom=(1.0, 1.08), pan=[[60, 0], [-60, 0]])),
    B("You climb onto your roof to *watch*. If the fire comes, you want to see it first.", S(*roof(RED, front=[you(900, 900, 1.25, pose="crouch")]), zoom=(1.0, 1.1))),
    B("The heat hits your face from four blocks *away*.", S(bg("#3a1a12"), you(960, 1480, 2.8, shock=True), E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#ff7a2a", opacity=.18), zoom=(1.0, 1.1), focus=[960, 480])),
    B("Across the avenue, the paint on the houses starts to *bubble*.",
      S(*homes("red", seed=47, n=4, bw=460, glow=True, burning=.3), zoom=(1.0, 1.15), focus=[960, 520])),
    B("Down on the street, Mom holds the ladder. \"Come down,\" she says. You don't.",
      S(*homes("red", seed=23, n=3, tilt=4, crack=.8, glow=True, front=[mom(900, 1020, 1.2, pose="raise", facing="right", shout=True)]), zoom=(1.0, 1.1))),
    B("Midnight. A burning board sails over Van Ness like a *bird*.",
      S(*roof(RED, extra=[E("fire", x=700, y=300, size=.5, anim=[mv("x", 300, 1500, 0, 1, "linear"), mv("y", 380, 250, 0, 1)])], front=[you(1000, 900, 1.2, pose="point", facing="left")]), label="MIDNIGHT", zoom=(1.0, 1.08))),
    B("Then another. Then *hundreds*, spinning through the dark like fireflies.", S(*roof(RED, embers=200), zoom=(1.0, 1.12))),
    B("The soldiers fall back. The fire jumps Van *Ness*.", S(*sfmap(3, vanness=True, pins=[{"x": -20, "y": -40, "label": "HOME"}]), overlay="IT JUMPED", zoom=(1.0, 1.2), focus=[920, 420])),
    B("A glowing ember lands on your roof, right next to your *hand*.",
      S(bg("#4a3a34"), E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#4a3a34"), E("fire", x=1000, y=760, size=.4), E("embers", count=40, seed=4),
        E("person", x=650, y=1500, scale=2.6, **dict(YOU, pose="scared")), zoom=(1.1, 1.3), focus=[980, 700])),
]

# ===================== CHAPTER 4 — WINE AND MILK =====================
P4 = [
    B("You slap it with your jacket. It *hisses*.", S(*roof(RED, embers=60, front=[you(900, 900, 1.3, pose="pull", item="blanket")]), zoom=(1.1, 1.2), shake=6, focus=[900, 700])),
    B("More are coming. Sparks fall like orange *snow*.", S(*roof(RED, embers=240), zoom=(1.0, 1.1))),
    B("You need water. But the pipes are *dry*.", S(*homes("red", seed=23, n=3, tilt=4, crack=.8, glow=True, extra=[E("hydrant", x=1500, y=1010, scale=1.3, open=True)], front=[you(1100, 1030, 1.2, shock=True)]), zoom=(1.0, 1.1))),
    B("Mr. Rossi runs out of his house. \"I have *wine*!\" he yells.",
      S(*homes("red", seed=24, n=3, glow=True, front=[rossi(1000, 1030, 1.3, pose="run", shout=True)]), zoom=(1.0, 1.12))),
    B("Barrels of homemade red wine, in his *basement*.", S(bg("#2a1d18"), E("rect", x0=-300, y0=860, w=2520, h=600, color="#3a2a20"), E("cask", x=600, y=900, scale=1.1), E("cask", x=1300, y=900, scale=1.1), E("lantern", x=960, y=900, scale=1.2, lit=True), label="THE BASEMENT", zoom=(1.0, 1.1))),
    B("\"My grandfather's recipe,\" he says, and grabs an axe. \"Forgive me, *Nonno*.\"",
      S(bg("#2a1d18"), E("rect", x0=-300, y0=860, w=2520, h=600, color="#3a2a20"), E("cask", x=1250, y=900, scale=1.1), rossi(700, 1000, 1.35, pose="raise", item="axe", facing="right"), zoom=(1.0, 1.1))),
    B("You smash one open. You soak burlap sacks in the *wine*.",
      S(bg("#2a1d18"), E("rect", x0=-300, y0=860, w=2520, h=600, color="#3a2a20"), E("cask", x=700, y=900, scale=1.2, open=True, spill=1), you(1250, 1000, 1.3, pose="hold", item="wetsack", facing="left"), zoom=(1.0, 1.12))),
    B("You throw them over the roof, one after *another*.", S(*roof(RED, embers=80, front=[you(800, 900, 1.25, pose="raise", item="wetsack"), rossi(1200, 900, 1.2, pose="hold", item="wetsack", facing="left")]), zoom=(1.0, 1.1))),
    B("The sacks hiss and steam. The roof doesn't *burn*.", S(*roof(RED, embers=60, extra=[E("rect", x0=500, y0=820, w=200, h=50, color="#7a2a36"), E("rect", x0=900, y0=830, w=220, h=50, color="#7a2a36"), E("smoke", x=600, y=820, scale=.6), E("smoke", x=1010, y=830, scale=.6)]), zoom=(1.0, 1.12))),
    B("Just before three in the morning, the wine runs *out*.", S(bg("#2a1d18"), E("rect", x0=-300, y0=860, w=2520, h=600, color="#3a2a20"), E("cask", x=960, y=900, scale=1.3, open=True), zoom=(1.0, 1.15), overlay="EMPTY")),
    B("Rossi looks at you. \"What else have we *got*?\"", S(bg("#3a2220"), rossi(960, 1480, 2.8, shock=True), zoom=(1.0, 1.1), focus=[960, 480])),
    B("Behind the house, the milk cans you stacked there *yesterday*.",
      S(*homes("red", seed=23, n=3, tilt=4, crack=.8, glow=True, front=[can(1100, 1010), can(1180, 1020), can(1260, 1010), can(1340, 1025), you(800, 1040, 1.25, pose="point", facing="right")]), zoom=(1.0, 1.15), focus=[1150, 720])),
    B("Sour milk. It stinks. It doesn't *matter*. It's wet.", S(bg("#2a2026"), can(960, 1000, 2.2, pour=True), zoom=(1.0, 1.12))),
    B("All night, you pour sour milk on every spark that *lands*. Your arms shake. Your eyes burn.", S(*roof(RED, embers=120, front=[you(900, 900, 1.25, pose="hold", item="milkcan"), E("milk_can", x=1200, y=900, scale=.7, pour=True)]), zoom=(1.0, 1.1))),
    B("Mom passes up the cans. Rossi beats the flames with a *broom*.",
      S(*roof(RED, embers=90, front=[mom(600, 900, 1.15, pose="hold", item="milkcan", facing="right"), you(950, 900, 1.2), rossi(1300, 900, 1.2, pose="hold", item="broom", facing="left")]), zoom=(1.0, 1.08))),
    B("Around five in the morning, the fire stops at Franklin Street. One block past Van *Ness*.",
      S(*sfmap(3, vanness=True, pins=[{"x": -20, "y": -40, "label": "HOME"}], labels=[{"t": "FRANKLIN ST", "x": -40, "y": 200, "size": 36, "color": "#1d1f24"}]), label="5:00 AM", zoom=(1.0, 1.15), focus=[900, 480])),
    B("Your street is still *there*.", S(*homes("dawn", seed=23, n=3, tilt=4, crack=.8, front=[mom(800, 1020, 1.2, smile=True), you(1000, 1030, 1.25, pose="cheer"), rossi(1250, 1030, 1.2, smile=True, pose="cheer")]), zoom=(1.0, 1.1))),
    B("Mom cries. Then she laughs. Then she makes coffee, outside, on the *sidewalk*.",
      S(*homes("dawn", seed=23, n=3, tilt=4, crack=.8, extra=[E("cauldron", x=1300, y=1010, scale=.55, fire=True)], front=[mom(1000, 1020, 1.2, smile=True, pose="hold", item="mug"), you(700, 1030, 1.2, smile=True, facing="right")]), zoom=(1.0, 1.1))),
    B("In other parts of the city, the fire burns for one more day. On Saturday morning, it's finally *out*.", S(*homes("overcast", seed=50, extra=[E("ruins", x=960, y=900, seed=8, count=9, smoke=True)], n=1, bw=1), label="APRIL 21", zoom=(1.0, 1.08))),
    B("About seventy-four hours. Nearly five square miles. More than five hundred city *blocks*.",
      S(*sfmap(3, labels=[{"t": "74 HOURS", "x": 250, "y": -40, "size": 60, "color": "#1d1f24"}]), zoom=(1.0, 1.1))),
    B("Two hundred twenty-five thousand people have lost their *homes*. More than half the city.", S(*park("overcast", tents_n=7, front=[crowd(14, seed=31, x0=100, x1=1800)]), overlay="225,000", zoom=(1.0, 1.08))),
    B("The city counted a few hundred dead. Today, historians think it was more than three *thousand*.",
      S(*card(["MORE THAN", "3,000", "DEAD"], size=130, lh=180), zoom=(1.0, 1.1))),
    B("Fire Chief Dennis Sullivan never recovered from his injuries. He died on April twenty-*second*.",
      S(*card(["FIRE CHIEF", "DENNIS SULLIVAN", "DIED APRIL 22"], size=96, lh=145), zoom=(1.0, 1.08))),
    B("Two days later, Nell comes home on the ferry. She walks into the kitchen and wrinkles her *nose*.",
      S(*kitchen(view="day", pan=False, extra=[nell(1250, 1000, .9, facing="left"), mom(330, 1000, 1.3, smile=True, facing="right")]), zoom=(1.0, 1.1))),
    B("\"Why does the whole house smell like *cheese*?\"", S(bg("#2a3040"), nell(960, 1300, 2.4, shock=True), zoom=(1.0, 1.1), focus=[960, 520])),
    B("Then she takes off your cap and puts it on your head. \"I came *home*,\" she says.",
      S(bg("#2a3040"), nell(760, 1300, 2.2, facing="right", smile=True), you(1250, 1480, 2.6, facing="left", smile=True), zoom=(1.0, 1.08), focus=[960, 500])),
    B("Here's the *strangest* part. The wine trick really happened. You didn't invent it.", S(*card(["TRUE", "STORY"], size=150, lh=190), zoom=(1.0, 1.1))),
    B("On Telegraph Hill, Italian families saved their homes with sacks soaked in wine from their *basements*.",
      S(*homes("red", seed=52, n=5, glow=True, front=[rossi(700, 1030, 1.1, pose="raise", item="wetsack"), P(1000, 1030, 1.1, **dict(ROSSI, beard=False, hair="#4a3324", tunic="#8a6a45")), P(1300, 1030, 1.05, **dict(COOK, hat="none", item="wetsack", pose="hold"))]),
        label="TELEGRAPH HILL", zoom=(1.0, 1.08))),
    B("And a young banker named Amadeo Giannini hid his bank's money under the load of a wagon. Days later, he lent it to people from a plank across two *barrels*. On a handshake.",
      S(*downtown("overcast", seed=55, extra=[E("ruins", x=960, y=900, seed=11, count=8, scale=.6)], front=[E("plank_desk", x=960, y=1040, scale=.9), gent(1000, 1000, 1.05, facing="left"), P(700, 1040, 1.1, **dict(YOU, hat="none", tunic="#6a5a4a"))]), zoom=(1.0, 1.08))),
    B("His little bank grew into Bank of *America*.", S(*card(["BANK OF ITALY", "→", "BANK OF AMERICA"], size=100, lh=150), zoom=(1.0, 1.1))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*homes("dawn", seed=23, n=3, tilt=4, crack=.8, front=[mom(800, 1020, 1.2, smile=True), nell(960, 1020, .8, smile=True), you(1150, 1030, 1.25, smile=True), wagon(1600, 1030, .6)]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "The Earthquake Broke Every Water Pipe. Then the City Caught Fire | Could You Survive?",
    "description": ("It's 5:12 AM on April 18, 1906. You're sixteen, driving a milk wagon through San Francisco, when the street under you starts to roll. "
                    "The earthquake smashes the water pipes, and then the fires start. For three days the city burns, and the only thing standing between "
                    "the flames and your family's house is what you can carry. A fictional survivor in a real disaster: the 1906 San Francisco earthquake and fire, "
                    "the ham and eggs fire, the dynamite, the last stand on Van Ness Avenue, and the true trick with wine that saved Telegraph Hill.\n\n"
                    "Would YOU have stayed to save the house, or taken the ferry? 👇\n\n"
                    "Could You Survive: you, inside a real historical disaster, minute by minute. A new animated story every day. Subscribe so you don't miss the next one.\n\n"
                    "#animation #storytime #whatwouldyoudo"),
    "tags": ["could you survive", "1906 san francisco earthquake", "san francisco earthquake", "san francisco fire", "earthquake story",
             "animated history", "survival story", "storytime", "history animation", "what would you do"],
    "thumb": {"part": 1, "beat": 18, "t": 0.6, "text": "NO WATER LEFT",
              "scene": S(*homes("red", seed=31, n=5, burning=.9, glow=True), E("hydrant", x=1060, y=1120, scale=2.2, open=True),
                         E("person", x=1560, y=1560, scale=2.6, **dict(YOU, shock=True, facing="left")), zoom=(1.0, 1.0), vignette=.3)},
}

ep = {"episode": 14, "title": "The City With No Water",
      "series": {"name": "COULD YOU SURVIVE", "label": "SAN FRANCISCO · 1906", "file": "Story_014_The_City_With_No_Water",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "COULD YOU SURVIVE"},
      "youtube": youtube,
      "summary": "A fictional 16-year-old milk-wagon driver in the real 1906 San Francisco earthquake and fire (18-21 April 1906): foreshock at 5:12 AM, main shock 20-25 s later, 45-60 s of strong shaking; a cornice kills a man ahead; theater dome crushes the fire station, Chief Dennis Sullivan mortally hurt; water mains broken, hydrants dry. Home west of Van Ness: mother wants coffee, cracked chimney, no fire. Ham and eggs fire (Hayes & Gough, ~9:30 AM) burns City Hall; Funston's troops; mayor's shoot-looters proclamation; indoor cooking banned; wagon carries the hurt to Golden Gate Park; dynamite from 2:30 PM, black powder starts new fires. Day 2: free railroad ferries to Oakland, sister Nell leaves with the neighbour's wife; last stand on Van Ness, mansions dynamited, 11:30 PM soldiers' line, midnight the fire jumps Van Ness. You and Mr. Rossi save the house with wine-soaked sacks, then with the sour milk from your wagon; fire stops at Franklin St by 5 AM 20 April; out on Saturday 21 April after ~74 hours; ~5 sq mi, 500+ blocks, 225,000 homeless, 3,000+ dead (official count a few hundred). Nell: 'Why does the house smell like cheese?' True facts: Telegraph Hill Italians used wine-soaked sacks; A.P. Giannini lent money from a plank across two barrels, on a handshake; Bank of Italy became Bank of America.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
