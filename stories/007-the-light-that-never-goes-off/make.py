"""Story 007 — The Neighbor: "The Light That Never Goes Off". Fiction. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/003) ----------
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
YOU = dict(tunic="#3f6fa0", belt="#355f8a", legs="#2f3a52", hair="#4a3324")
RAY = dict(tunic="#8a8f98", belt="#7a7f88", legs="#3a3d48", hair="#d8d8d4", glasses=True)
RAY_YOUNG = dict(tunic="#6a7a5a", belt="#5a6a4a", legs="#3a3d48", hair="#5a4a3a")
PIKE = dict(dress=True, tunic="#5a7a9a", hair="#e6e2dc", glasses=True, skin="#f1d9c6")
DANNY = dict(tunic="#3a5a3a", belt="#2f4a2f", legs="#2a3040", hair="#5a3a24", beard=True, beardColor="#5a3a24")
TEEN = dict(tunic="#a5423a", belt="#8a3530", legs="#2a3040", hair="#5a3a24")
CAROL = dict(dress=True, tunic="#a56a8a", longHair=True, hair="#8a5a3a")
COP = dict(tunic="#2c3a5c", belt="#141a2a", legs="#1c2438", hat="police", hair="#3a2a20")
COP2 = dict(COP, skin="#c99a72", hair="#1a1410")
def P(x, y=1010, sc=1.2, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1010, sc=1.2, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, ray, rayy, pike, danny, teen, carol, cop, cop2 = map(_c, (YOU, RAY, RAY_YOUNG, PIKE, DANNY, TEEN, CAROL, COP, COP2))
Y_HOME = dict(seed=2, color="#d9c49a", roof="#6b4038", door="#2f5a6e", number="6")     # your house = Danny's old house
R_HOME = dict(seed=7, color="#b9b0c8", roof="#3f5a50", door="#7a5a3a", number="15")    # Ray's house, the attic light
K_HOME = dict(seed=11, color="#c9d6c0", roof="#5a5148", door="#a5423a", number="11")   # Mrs. Pike
SEPIA = ["#704214", .38]
COME = "COME HOME"

def glow(hx, hy, s=1.0, **kw):
    """attic light on a home placed at (hx, hy) with scale s"""
    return E("attic_glow", x=hx - 170 * s, y=hy - 300 * s, r=60 * s, **kw)

# ---------- backgrounds ----------
def street(n=True, attic="on", beam=None, xa=470, xb=1450, lita=None, litb=None, extra=(), sky=None, seed=3, a=Y_HOME, b=R_HOME, tree=True, porch=False):
    """Linden Court: your house (left) and Ray's house 15 (right) with the attic light. attic on|off|blink|fast|None"""
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els += [E("stars", seed=seed), E("moon", x=700, y=140, r=40)]
    else: els.append(E("cloud", x=300 + seed * 140, y=170, w=320))
    if tree: els.append(E("tree", x=960, y=880, seed=seed, size=1.2))
    if a: els.append(E("home", x=xa, y=880, night=n, lit=lita, **a))
    if b: els.append(E("home", x=xb, y=880, night=n, lit=litb, porch=porch, **b))
    els.append(E("suburb_road", top=870, night=n, seed=seed))
    if b and attic:
        kw = {}
        if attic == "off": kw["on"] = False
        if attic == "blink": kw["blink"] = COME
        if attic == "fast": kw["blink"] = "SOS SOS SOS"; kw["u"] = .07
        if beam is not None: kw["beam"] = beam; kw["beamLen"] = xb - xa - 120
        els.append(glow(xb, 880, **kw))
    return els + list(extra)
def attic_close(n=True, attic="on", extra=(), seed=6, sky=None):
    """big close-up of Ray's gable with the attic window"""
    kw = {}
    if attic == "off": kw["on"] = False
    if attic == "blink": kw["blink"] = COME
    if attic == "fast": kw["blink"] = "SOS SOS SOS"; kw["u"] = .07
    els = [E("sky", sky=sky or ("night" if n else "dawn")), E("stars", seed=seed) if n else E("cloud", x=500, y=200, w=300),
           E("moon", x=640, y=170, r=50) if n else E("sun", x=360, y=260, r=60, rays=False), E("tree", x=330, y=1100, seed=seed, size=1.6, night=n),
           E("home", x=1180, y=1180, scale=1.5, night=n, **R_HOME), glow(1180, 1180, 1.5, **kw), E("lawn", top=1170, night=n, seed=seed)]
    return els + list(extra)
def floor(extra=()):
    """dark kitchen floor, low angle"""
    return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#5e6a64"), E("rect", x0=-300, y0=300, w=2520, h=420, color="#3f5a50"), E("rect", x0=-300, y0=700, w=2520, h=24, color="#2a2d34"),
            E("rect", x0=-300, y0=724, w=2520, h=800, color="#8f8676")] + [E("rect", x0=-300 + i * 200, y0=724, w=6, h=800, color="#6f6658") for i in range(14)] + list(extra)
def bed(n=True, extra=(), **kw): return [E("bedroom_in", night=n, picture=kw.pop("picture", 0), **kw)] + list(extra)
def kit(n=False, extra=(), **kw): return [E("kitchen_in", night=n, **kw)] + list(extra)
def paper(lines, bg="#4a3d32", **kw): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("note_paper", x=960, y=560, lines=lines, **kw)]
def book(lines): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#5a4636"), E("notebook", x=960, y=560, scale=1.35, lines=lines)]
def morse(code, reveal=1.0, bg="#2a3040", anim=None, title=None, size=.95):
    el = E("morse_strip", x=960, y=560, code=code, reveal=reveal, size=size)
    if title: el["title"] = title
    if anim: el["animProps"] = ["reveal"]; el["anim"] = [anim]
    return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), el]
def stop(n=False, sky=None, extra=(), seed=4):
    els = [E("sky", sky=sky or ("night" if n else "dusk"))]
    if n: els.append(E("stars", seed=seed))
    els += [E("home", x=1560, y=860, scale=.75, night=n, seed=14, color="#c9b0a0", roof="#4b4f5c"), E("suburb_road", top=870, night=n, seed=seed), E("bus_stop", x=760, y=990, night=n, name="LINDEN CT")]
    return els + list(extra)
def attic(n=True, extra=(), **kw): return [E("attic_in", **kw)] + list(extra)
def hosp(extra=(), **kw): return [E("hospital_in", patient=dict(hair="#d8d8d4", glasses=True), **kw)] + list(extra)
def lap(title, rows, bg="#3a3040", cursor=False): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("laptop", x=960, y=520, title=title, rows=rows, cursor=cursor)]

# ===================== CHAPTER 1 =====================
P1 = [
    B("The light in your neighbor's attic has not gone *dark* in twenty years.",
      S(*attic_close(attic="on"), zoom=(1.0, 1.14), focus=[925, 730])),
    B("Not one night. Not on Christmas. Not *once*.",
      S(*street(attic="on", seed=5), overlay="20 YEARS.", overlayAt=.3, zoom=(1.12, 1.0), focus=[1280, 600])),
    B("And every night at eleven eleven, it starts to *blink*.",
      S(*attic_close(attic="blink", seed=8), label="11:11 PM", zoom=(1.05, 1.2), focus=[925, 730])),
    B("Three weeks ago, you moved into number six, Linden *Court*.",
      S(*street(n=False, attic=None, b=None, xa=1250, extra=[E("van", x=420, y=1050), you(860, 1010, pose="walk", item="bundle", anim=[mv("x", 700, 1000)])]), label="6 LINDEN COURT", zoom=(1.0, 1.08))),
    B("Small house. Quiet street. Big old trees. And the rent is almost too low. You never ask *why*.",
      S(E("sky", sky="sunset"), E("home", x=1000, y=900, scale=1.35, **Y_HOME), E("lawn", top=890), E("yard_sign", x=420, y=1020, scale=1.5, text="FOR RENT"), you(1560, 1020, sc=1.3, facing="left", smile=True), zoom=(1.0, 1.1), focus=[960, 700])),
    B("Your bedroom is upstairs, at the front. The window looks straight across the *street*.",
      S(*bed(lamp=True, bed=True, extra=[you(1600, 1010, sc=1.35, facing="right")]), zoom=(1.0, 1.12), focus=[1500, 560])),
    B("Straight at number *fifteen*.",
      S(*street(attic="on", xa=-300, xb=1050, seed=9, tree=False), zoom=(1.0, 1.12), focus=[1000, 560])),
    B("That's where Ray Dunn lives. He's about seventy. He keeps his lawn perfect, he never has visitors, and he wears the same gray cardigan every single *day*.",
      S(E("sky", sky="overcast"), E("home", x=1350, y=900, **R_HOME), E("lawn", top=880), ray(720, 1520, sc=2.8), zoom=(1.0, 1.08), focus=[720, 560])),
    B("On your first morning, you wave at him. He looks at you. He looks up at your window. And he goes back *inside*.",
      S(*street(n=False, attic=None, seed=2, extra=[you(760, 1010, pose="raise", smile=True), ray(1380, 960, sc=1.1, facing="left")]), zoom=(1.0, 1.06))),
    B("That night, you notice the *light*.",
      S(*bed(lamp=False, bed=False, glow=True, extra=[you(1300, 1480, sc=2.6, facing="right")]), zoom=(1.0, 1.1), focus=[1400, 520])),
    B("A small square window, up under his roof. Warm. Yellow. At *midnight*.",
      S(*attic_close(attic="on", seed=12), label="12:00 AM", zoom=(1.25, 1.45), focus=[925, 730])),
    B("At two in the morning, it's still on. At five, still *on*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#1a2233"), E("clockface", x=960, y=530, hour=2, minute=0, scale=2.3, animProps=["hour"], anim=[mv("hour", 2, 5, .3, .8)]), label="5:00 AM", zoom=(1.0, 1.15))),
    B("When the sun comes up, it's still on. And the next night. And the night after *that*.",
      S(*attic_close(n=False, attic="on", sky="dawn"), zoom=(1.0, 1.1), focus=[960, 700])),
    B("The next day, you meet Mrs. Pike from number eleven. She delivered the mail on this street for thirty-two *years*.",
      S(E("sky", sky="day"), E("cloud", x=500, y=170, w=300), E("home", x=900, y=880, **K_HOME), E("suburb_road", top=870, seed=12), pike(1280, 960, smile=True, facing="left", item="bucket", pose="hold"), you(420, 1010, pose="walk", anim=[mv("x", 260, 620)]), zoom=(1.0, 1.08))),
    B("Oh, that light, she says. That light has been on since two thousand *six*.",
      S(E("living_in", view=K_HOME), pike(1080, 1500, sc=2.7, facing="left"), overlay="SINCE 2006.", overlayAt=.55, zoom=(1.0, 1.08), focus=[1000, 560])),
    B("Don't ask Ray about it, honey. Just *don't*.",
      S(E("living_in", view=K_HOME), E("armchair", x=420, y=990), you(430, 1000, sc=1.25, pose="sit"), E("tea_table", x=960, y=1030), pike(1260, 1000, sc=1.2, facing="left", pose="point"), zoom=(1.0, 1.1), focus=[1100, 700])),
    B("So, of course, you do the one thing she told you not to do. You *watch*.",
      S(*bed(bed=False, glow=True, extra=[you(1120, 1480, sc=2.6, item="binoculars", pose="raise")]), zoom=(1.0, 1.06), focus=[1200, 600])),
    B("On your fourth night, at exactly eleven eleven, the light goes *off*.",
      S(*street(attic="off", seed=14, extra=[E("binocs")]), label="11:11 PM", zoom=(1.3, 1.4), focus=[1280, 600])),
    B("Then on. Then off. Long. Short. Long. *Short*.",
      S(*attic_close(attic="blink", seed=15), zoom=(1.3, 1.5), focus=[925, 730])),
    B("It goes on for almost a minute. Then it stops, and it stays on *again*.",
      S(*street(attic="on", seed=16, xa=380, xb=1520), zoom=(1.0, 1.08), focus=[1300, 600])),
    B("You film it with your phone. Every night, the same pattern. Always at eleven *eleven*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2a3040"), E("window_closeup", x=960, y=600, wall="#2a3040", sky="#0e1420"), E("home", x=1200, y=950, scale=.55, night=True, **R_HOME), glow(1200, 950, .55, blink=COME), you(680, 1480, sc=2.6, item="phone", pose="hold"), label="NIGHT 5", zoom=(1.0, 1.08))),
    B("And then, one night, you notice something that makes your skin go *cold*.",
      S(*bed(lamp=True, bed=False, extra=[you(960, 1480, sc=2.7, shock=True)]), zoom=(1.0, 1.15), focus=[960, 560])),
    B("The light isn't just shining out into the street. It's pointed at one window. *Yours*.",
      S(*street(attic="on", beam=178, seed=18, lita=[2]), overlay="YOURS.", overlayAt=.7, zoom=(1.0, 1.08), focus=[960, 560])),
    B("So you do something stupid. You grab a flashlight, you point it at his window, and you click it off and on. Three *times*.",
      S(*bed(bed=False, extra=[you(1240, 1480, sc=2.6, item="torchlight", pose="hold")]), zoom=(1.0, 1.08), focus=[1300, 600])),
    B("Across the street, the attic light goes *dark*.",
      S(*attic_close(attic="off", seed=19), zoom=(1.0, 1.2), focus=[925, 730])),
    B("One second. Five seconds. *Ten*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#0c0f16"), E("bigtext", x=520, y=420, text="1", size=170, anim=[mv("opacity", 0, 1, 0, .08)]), E("bigtext", x=960, y=640, text="5", size=210, anim=[mv("opacity", 0, 1, .3, .38)]), E("bigtext", x=1400, y=880, text="10", size=250, color="#f5c842", anim=[mv("opacity", 0, 1, .6, .68)]), zoom=(1.0, 1.08))),
    B("Then it starts blinking again. Fast. Wild. Like somebody *screaming*.",
      S(*attic_close(attic="fast", seed=21), zoom=(1.2, 1.4), focus=[925, 730], shake=3)),
    B("And at seven the next morning, somebody bangs on your front *door*.",
      S(E("sky", sky="day"), E("home", x=1000, y=800, scale=.6, **R_HOME), E("lawn", top=790), ray(960, 1420, sc=2.5, pose="raise", angry=True), E("peephole"), label="7:00 AM", zoom=(1.0, 1.06), shake=2)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("It's Ray. His face is red, and his hands are *shaking*.",
      S(E("sky", sky="day"), E("home", x=1450, y=900, **Y_HOME), E("lawn", top=880), ray(820, 1520, sc=2.8, angry=True, facing="right"), zoom=(1.0, 1.1), focus=[820, 560])),
    B("Who sleeps in the front room, he says. Who sleeps in that *room*?",
      S(E("sky", sky="day"), E("home", x=1150, y=1250, scale=1.6, lit=[2], **Y_HOME), E("lawn", top=1240), ray(560, 1500, sc=2.6, pose="point", angry=True, facing="right", shout=True), zoom=(1.0, 1.1), focus=[860, 560])),
    B("You tell him the truth. You do. You just moved in. You're *renting*.",
      S(E("sky", sky="day"), E("home", x=1350, y=900, **R_HOME), E("lawn", top=880), you(760, 1520, sc=2.8, scared=False, facing="right"), zoom=(1.0, 1.08), focus=[760, 560])),
    B("For a long moment, he just stares at you. Then he says six *words*.",
      S(*street(n=False, attic=None, seed=6, extra=[you(700, 1010, sc=1.3), ray(1000, 1010, sc=1.3, facing="left", angry=True)]), zoom=(1.0, 1.2), focus=[850, 700])),
    B("Don't you ever touch that light *again*.",
      S(*paper(["DON'T YOU EVER", "TOUCH THAT LIGHT", {"t": "AGAIN.", "red": True}], size=120))),
    B("Then he walks back across the street, and he slams his *door*.",
      S(*street(n=False, attic=None, seed=7, extra=[ray(1100, 1000, sc=1.15, pose="walk", anim=[mv("x", 900, 1360)])]), zoom=(1.0, 1.06))),
    B("Okay. Now you *need* to know.",
      S(*kit(mug=True, extra=[you(820, 1380, sc=2.4, item="mug", pose="hold")]), zoom=(1.0, 1.1), focus=[880, 540])),
    B("You start a notebook, and you write down everything Ray does. He only goes out once a day, at six forty in the *evening*.",
      S(*book(["RAY DUNN, No. 15", "Out: 6:40 PM", "Every day.", "Same way.", "", "", "Light: always ON", {"t": "11:11 = BLINK", "red": True}]), zoom=(1.0, 1.12), focus=[760, 480])),
    B("He walks to the bus stop at the end of the street, and he sits down on the *bench*.",
      S(*stop(extra=[ray(720, 990, sc=1.2, pose="sit")]), label="6:40 PM", zoom=(1.0, 1.1), focus=[760, 760])),
    B("The last bus from the city comes at six forty-five. The doors open. Nobody gets *off*.",
      S(*stop(extra=[ray(720, 990, sc=1.2, pose="sit"), E("rect", x0=1500, y0=620, w=900, h=330, rx=30, color="#2f6a8a", anim=[mv("x0", 2200, 1300, 0, .3)]), E("rect", x0=1520, y0=650, w=860, h=90, color="#bfe0ee", anim=[mv("x0", 2220, 1320, 0, .3)]), E("rect", x0=1600, y0=900, w=96, h=96, rx=48, color="#24262b", anim=[mv("x0", 2300, 1400, 0, .3)]), E("rect", x0=1950, y0=900, w=96, h=96, rx=48, color="#24262b", anim=[mv("x0", 2650, 1750, 0, .3)])]), label="6:45 PM", zoom=(1.0, 1.06))),
    B("And Ray walks home *alone*.",
      S(*street(n=False, sky="dusk", attic="on", seed=8, extra=[ray(800, 1000, sc=1.15, pose="walk", anim=[mv("x", 600, 1000)])]), zoom=(1.0, 1.06))),
    B("Every day. Rain or *snow*.",
      S(*stop(n=True, sky="storm", extra=[ray(720, 990, sc=1.2, pose="sit")] + [E("rect", x0=(i * 137) % 2000 - 40, y0=-60, w=9, h=9, rx=4, color="#ffffff", opacity=.85, anim=[mv("y", (i * 89) % 900 - 300, (i * 89) % 900 + 250, 0, 1, "linear")]) for i in range(70)]), zoom=(1.0, 1.08), focus=[760, 760])),
    B("Then one evening, you look through his kitchen window. The table is set for two. Two plates. Two *cups*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#8a8f98"), E("kitchen_in", night=True, glow=False), E("table_set", x=1000, y=1000, plates=2, night=True), ray(560, 1010, sc=1.25, pose="hold", facing="right"), E("fence_gap", gx=980, gw=1000), zoom=(1.0, 1.1), focus=[980, 760])),
    B("But you've never seen anybody else go in or out of that *house*.",
      S(*street(n=False, attic=None, xa=-200, xb=960, seed=10, tree=False), zoom=(1.0, 1.1), focus=[960, 600])),
    B("So who is the second plate *for*?",
      S(*book(["Table set for 2.", "Nobody else here.", "Bus at 6:45.", "Nobody gets off.", "", "", {"t": "WHO IS", "red": True}, {"t": "IT FOR?", "red": True}]), zoom=(1.0, 1.18), focus=[1250, 480])),
    B("You play your videos again, slowly, frame by frame. A short flash is a dot. A long flash is a *dash*.",
      S(*morse(COME, reveal=0), zoom=(1.0, 1.06))),
    B("It's Morse *code*.",
      S(*morse(COME, reveal=0, title="MORSE CODE"), zoom=(1.06, 1.12))),
    B("Long, short, long, short. That's a *C*.",
      S(*morse(COME, reveal=1 / 8), zoom=(1.2, 1.4), focus=[400, 560])),
    B("Then an O. Then an M. Then an *E*.",
      S(*morse(COME, anim=mv("reveal", 1 / 8, 4 / 8, .1, .9)), zoom=(1.2, 1.1), focus=[700, 560])),
    B("Then four more letters. You stare at the screen until your eyes *burn*.",
      S(*morse(COME, anim=mv("reveal", 4 / 8, 1, .1, .9)), zoom=(1.1, 1.0), focus=[1300, 560])),
    B("Come. *Home*.",
      S(*morse(COME, reveal=1, bg="#1a1a24"), overlay="COME HOME.", overlayAt=.25, zoom=(1.0, 1.08))),
    B("Every night for twenty years, Ray Dunn has been telling somebody to come *home*.",
      S(*street(attic="blink", seed=22, beam=178), zoom=(1.0, 1.08), focus=[1200, 600])),
    B("Somebody who never *came*.",
      S(*stop(n=True, seed=23), zoom=(1.0, 1.12), focus=[760, 760])),
    B("Now your mind starts racing. What if somebody is locked up in that attic? What if they need *help*?",
      S(*bed(lamp=True, bed=False, extra=[you(960, 1480, sc=2.7, shock=True)]), zoom=(1.0, 1.12), focus=[960, 560], shake=1)),
    B("So you call the police, and you ask for a wellness *check*.",
      S(E("living_in", night=True, pics=False, view=dict(R_HOME, night=True, lit=[]), wall="#7f9a94"), E("armchair", x=1420, y=990, color="#a57f55"), you(860, 1500, sc=2.7, item="phone", pose="hold"), zoom=(1.0, 1.08), focus=[900, 560])),
    B("Two officers knock on Ray's door. He lets them in. They go up to the *attic*.",
      S(*street(n=True, attic="on", seed=24, a=None, extra=[E("police_car", x=560, y=1060), cop(1300, 990, sc=1.1), cop2(1450, 990, sc=1.1, facing="left"), ray(1560, 980, sc=1.05, facing="left")]), zoom=(1.0, 1.06))),
    B("Twenty minutes later, they come back out, shaking their *heads*.",
      S(*street(n=True, attic="on", seed=25, a=None, porch=True, extra=[E("police_car", x=560, y=1060), cop(1000, 1000, sc=1.15, pose="walk", facing="left", anim=[mv("x", 1250, 950)]), cop2(1150, 1000, sc=1.15, pose="walk", facing="left", anim=[mv("x", 1400, 1100)])]), zoom=(1.0, 1.06))),
    B("Nobody's up there, one of them tells you. Just an old lamp, a timer, and a little box with a *button*.",
      S(*attic(on=True, photo=True), zoom=(1.0, 1.4), focus=[900, 640])),
    B("Ray stands on his porch and watches them drive away. Then he looks up at your window. He doesn't look angry anymore. He looks *broken*.",
      S(E("sky", sky="night"), E("stars", seed=26), E("home", x=1000, y=1000, scale=1.2, night=True, porch=True, **R_HOME), glow(1000, 1000, 1.2), E("lawn", top=990, night=True), ray(1020, 1500, sc=2.3, facing="left", eyesClosed=False), zoom=(1.0, 1.1), focus=[1000, 760])),
    B("That night, at eleven eleven, you wait at your *window*.",
      S(*bed(bed=False, lamp=False, extra=[you(1300, 1480, sc=2.6, facing="right")]), label="11:10 PM", zoom=(1.0, 1.1), focus=[1450, 520])),
    B("And for the first time in twenty years, the light across the street is *dark*.",
      S(*street(attic="off", seed=27), label="11:11 PM", overlay="DARK.", overlayAt=.7, zoom=(1.0, 1.15), focus=[1280, 600])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("No blinking. No glow. *Nothing*.",
      S(*attic_close(attic="off", seed=30), zoom=(1.15, 1.0), focus=[925, 730])),
    B("At first, you feel guilty. You think he's angry, and he's punishing *you*.",
      S(*bed(lamp=True, bed=True, extra=[you(1500, 1010, sc=1.35, pose="sit", facing="left")]), zoom=(1.0, 1.1), focus=[1200, 700])),
    B("But the next night, it's dark *again*.",
      S(*street(attic="off", seed=31, xa=300, xb=1560), label="NIGHT 2", zoom=(1.0, 1.1), focus=[1400, 620])),
    B("His newspapers are still on the porch. Two of *them*.",
      S(E("sky", sky="overcast"), E("home", x=960, y=1020, scale=1.3, **R_HOME), E("lawn", top=1010), E("newspapers", x=900, y=1060, n=2, scale=1.4), zoom=(1.0, 1.16), focus=[900, 860])),
    B("And at six forty, the bench at the bus stop is *empty*.",
      S(*stop(seed=32), label="6:40 PM", zoom=(1.0, 1.14), focus=[760, 820])),
    B("You run across the street. You knock. No answer. The door is *unlocked*.",
      S(E("sky", sky="night"), E("home", x=1000, y=1100, scale=1.4, night=True, **R_HOME), E("lawn", top=1090, night=True), you(760, 1110, sc=1.6, pose="raise", facing="right"), zoom=(1.0, 1.12), focus=[900, 780])),
    B("Ray? Mister *Dunn*?",
      S(E("living_in", night=True, pics=True, view=dict(Y_HOME, night=True, lit=[2]), wall="#8a8478"), you(820, 1010, sc=1.35, pose="walk", item="phone", anim=[mv("x", 620, 900)]), zoom=(1.0, 1.08))),
    B("You find him on the kitchen floor. He fell two days ago, and he couldn't reach the *phone*.",
      S(*floor(extra=[ray(1150, 960, sc=1.6, pose="lie"), E("item", kind="radio", x=1500, y=860, scale=1.3)]), zoom=(1.0, 1.15), focus=[900, 800])),
    B("He's weak. He's thirsty. His lips are cracked. But his eyes are *open*, and he's trying to say something.",
      S(*floor(extra=[ray(1100, 1000, sc=2.3, pose="lie"), you(1600, 1060, sc=1.9, facing="left", pose="kneel", item="mug")]), zoom=(1.05, 1.15), focus=[960, 760])),
    B("You call nine one one, and you hold his hand until you hear the *siren*.",
      S(*street(attic="off", seed=33, a=None, extra=[E("ambulance", x=760, y=1060, night=True, moving=True, anim=[mv("x", -300, 700, 0, .6)])]), zoom=(1.0, 1.06))),
    B("In the ambulance, he grabs your sleeve. He has only one question. Is the light *on*?",
      S(E("sky", sky="night"), E("stars", seed=34), E("suburb_road", top=870, night=True, seed=34), E("ambulance", x=960, y=1100, scale=1.45, night=True), overlay="IS THE LIGHT ON?", overlayAt=.65, zoom=(1.0, 1.1), focus=[960, 700])),
    B("The next day, you visit him in the hospital. He has a broken hip and a tube in his arm, and he can't stop looking at the *window*.",
      S(*hosp(extra=[you(560, 1010, sc=1.35, facing="right")], awake=True), zoom=(1.0, 1.06))),
    B("And Ray Dunn finally tells you the *truth*.",
      S(*hosp(awake=True), zoom=(1.3, 1.6), focus=[800, 620])),
    B("The second plate is for Danny. His *son*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#4a3d32"), E("old_photo", x=960, y=490, people=[dict(RAY_YOUNG, x=-120, s=1.3, smile=True), dict(TEEN, x=150, s=.85, smile=True, tunic="#3f6fa0")], caption="RAY + DANNY"), zoom=(1.0, 1.12), focus=[960, 520])),
    B("When Danny was a little boy, Ray taught him Morse code with two *flashlights*.",
      S(E("sky", sky="night"), E("stars", seed=35), E("home", x=1150, y=880, night=True, lit=[2], **Y_HOME), E("lawn", top=870, night=True), rayy(560, 1010, sc=1.3, item="torchlight", pose="raise"), label="1997", tint=SEPIA, zoom=(1.0, 1.08), focus=[860, 600])),
    B("Danny up in his bedroom. Ray down in the yard. Good night. Love you. See you *tomorrow*.",
      S(*bed(lamp=False, bed=False, glow=True, extra=[teen(1300, 1300, sc=1.6, item="torchlight", pose="hold", tunic="#3f6fa0", smile=True)]), tint=SEPIA, zoom=(1.0, 1.1), focus=[1300, 600])),
    B("Then Danny turned seventeen. They fought about everything. And about *nothing*.",
      S(*kit(extra=[rayy(700, 1010, sc=1.4, angry=True, pose="point"), teen(1220, 1010, sc=1.35, angry=True, shout=True, facing="left")]), label="2006", tint=SEPIA, zoom=(1.0, 1.08))),
    B("And one night, Ray said the worst thing a father can *say*.",
      S(*kit(n=True, extra=[rayy(860, 1500, sc=2.7, shout=True, angry=True, pose="point")]), tint=SEPIA, zoom=(1.0, 1.12), focus=[860, 560])),
    B("If you walk out that door, don't you ever come *back*.",
      S(*paper(["IF YOU WALK OUT", "THAT DOOR,", {"t": "DON'T EVER", "red": True}, {"t": "COME BACK.", "red": True}], size=110), tint=["#704214", .2])),
    B("Danny took the last bus to the city. Six forty-five. Ray didn't stop him. He didn't even look out the window. And Danny never came *back*.",
      S(*stop(extra=[teen(900, 990, sc=1.2, pose="walk", item="bundle", anim=[mv("x", 600, 1000)])], seed=36), label="2006", tint=SEPIA, zoom=(1.0, 1.06))),
    B("His mother couldn't forgive Ray. They split up. She kept the house. And Danny's *room*.",
      S(E("sky", sky="overcast"), E("home", x=760, y=880, **Y_HOME), E("suburb_road", top=870, seed=37), carol(700, 960, sc=1.1, facing="right"), rayy(1300, 1010, sc=1.2, pose="walk", item="bundle", anim=[mv("x", 1150, 1500)]), tint=SEPIA, zoom=(1.0, 1.06))),
    B("So Ray bought the house right across the street, so he could see Danny's window every night. And at eleven eleven, the minute Danny was born, he sends the same two *words*.",
      S(*street(attic="on", beam=178, seed=38), zoom=(1.0, 1.08), focus=[960, 560])),
    B("And suddenly, you understand. The room. The window. The light that points at *it*.",
      S(*bed(lamp=False, bed=True, glow=True, extra=[you(1600, 1010, sc=1.35, facing="right", shock=True)]), zoom=(1.0, 1.15), focus=[1500, 560])),
    B("It's *your* house.",
      S(*street(attic="on", beam=178, seed=39, lita=[2]), overlay="YOUR HOUSE.", overlayAt=.3, zoom=(1.1, 1.3), focus=[420, 600])),
    B("You're sleeping in Danny's *room*.",
      S(*bed(sleeper=True, lamp=False, glow=True), zoom=(1.0, 1.12), focus=[1200, 700])),
    B("Last year, his mother died. And the house went to *Danny*.",
      S(E("sky", sky="overcast"), E("hills", top=820, color="#7f9a5c"), E("headstone", x=960, y=960, scale=1.6, seed=3), E("tree", x=1500, y=880, seed=8, size=1.2), ray(620, 1010, sc=1.25, facing="right"), zoom=(1.0, 1.1), focus=[900, 700])),
    B("Wait, you say. The house went to Danny? Then who rents it *out*?",
      S(*hosp(awake=True, extra=[you(560, 1500, sc=2.7, facing="right", shock=True)]), zoom=(1.0, 1.08), focus=[700, 560])),
    B("Ray looks at you. A company, he says. D. Dunn *Properties*.",
      S(*hosp(awake=True), overlay="D. DUNN PROPERTIES", overlayAt=.5, zoom=(1.4, 1.7), focus=[800, 620])),
    B("Your rent. Every month, you send it to the same email *address*.",
      S(*lap("INBOX", [{"t": "D. Dunn Properties", "sub": "Rent received. Thank you."}, {"t": "D. Dunn Properties", "sub": "Welcome to 6 Linden Court."}, {"t": "D. Dunn Properties", "sub": "Your lease is attached."}]), zoom=(1.0, 1.1), focus=[960, 480])),
    B("For three weeks, you've been writing to *Danny*.",
      S(*lap("INBOX", [{"t": "D. Dunn Properties", "sub": "Rent received. Thank you.", "red": True}, {"t": "D = DANNY", "red": True}]), overlay="DANNY.", overlayAt=.55, zoom=(1.1, 1.3), focus=[960, 400])),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("That night, you open your laptop, and you write the hardest email of your *life*.",
      S(E("living_in", night=True, pics=False, view=dict(R_HOME, night=True, lit=[]), wall="#6a7488"), E("rect", x0=700, y0=790, w=520, h=30, color="#6b4a34"), E("rect", x0=800, y0=650, w=300, h=150, rx=10, color="#2a2d34"), E("rect", x0=815, y0=665, w=270, h=120, color="#f4f6f8"), E("armchair", x=1300, y=990), you(1280, 1000, sc=1.25, pose="sit", facing="left"), zoom=(1.0, 1.12), focus=[960, 740])),
    B("Your dad is in the hospital. He's going to be okay. The light was for you. Every night. For twenty *years*.",
      S(*lap("NEW MESSAGE", [{"t": "To: D. Dunn Properties"}, {"t": "Your dad is in the hospital."}, {"t": "He's going to be okay."}, {"t": "The light was for you.", "red": True}], cursor=True), zoom=(1.0, 1.1), focus=[960, 480])),
    B("You press send. Then you sit there in the dark, and you refresh the screen. Again. And again. And *again*.",
      S(*lap("SENT", [{"t": "To: D. Dunn Properties", "sub": "Sent 11:58 PM"}]), zoom=(1.1, 1.0), focus=[960, 400])),
    B("One day. Two days. *Nothing*.",
      S(*lap("INBOX", [{"t": "No new messages.", "sub": "Last checked: 1 minute ago"}]), label="DAY 2", zoom=(1.0, 1.12), focus=[960, 420])),
    B("In the hospital, Ray asks you for one thing. Please. Keep the light *on*.",
      S(*hosp(awake=True, extra=[you(620, 1010, sc=1.35, facing="right", pose="hold")]), zoom=(1.0, 1.2), focus=[700, 640])),
    B("So every night, you take his key, and you climb up into his *attic*.",
      S(*attic(on=False, photo=True, extra=[you(500, 1010, sc=1.3, item="torchlight", pose="hold")]), zoom=(1.0, 1.08))),
    B("The lamp. The timer. The little box with the red *button*.",
      S(*attic(on=False, photo=True), zoom=(1.5, 1.9), focus=[860, 650])),
    B("At eleven eleven, the light blinks across the street, into the dark window of Danny's old room. Your *room*.",
      S(*street(attic="blink", beam=178, seed=41), label="11:11 PM", zoom=(1.0, 1.08), focus=[960, 560])),
    B("Come. *Home*.",
      S(*attic(blink=COME, photo=True), zoom=(1.0, 1.14), focus=[1100, 520])),
    B("Night one. Night two. Night *three*.",
      S(*attic_close(attic="blink", seed=42), label="NIGHT 3", zoom=(1.0, 1.2), focus=[925, 730])),
    B("On the fifth day, Ray comes home with a walker. He looks smaller now. Older. And he tells you to *stop*.",
      S(*street(n=False, attic=None, seed=43, extra=[ray(1180, 1000, sc=1.2, pose="walk", facing="right", anim=[mv("x", 1050, 1250)]), E("walker", x=1300, y=1010, scale=1.1, anim=[mv("x", 1170, 1370)]), you(900, 1010, sc=1.2, pose="walk", anim=[mv("x", 780, 980)])]), zoom=(1.0, 1.08))),
    B("He waited twenty years, he says. Maybe that's long *enough*.",
      S(E("sky", sky="dusk"), E("home", x=1350, y=900, porch=True, **R_HOME), E("lawn", top=880), ray(720, 1520, sc=2.8, eyesClosed=True), zoom=(1.0, 1.08), focus=[720, 560])),
    B("But you climb up one more time. One last night. Night *five*.",
      S(*attic(on=False, photo=True, extra=[you(900, 1010, sc=1.3, pose="hold", facing="right")]), label="NIGHT 5", zoom=(1.0, 1.1), focus=[1000, 640])),
    B("Eleven eleven. The light blinks. And you *wait*.",
      S(*attic(blink=COME, photo=True, extra=[you(700, 1010, sc=1.3, facing="right")]), label="11:11 PM", zoom=(1.1, 1.3), focus=[1300, 480])),
    B("Then, down on the street, something blinks *back*.",
      S(*stop(n=True, seed=44, extra=[danny(560, 990, sc=1.2, item="torchlight", pose="raise")]), zoom=(1.0, 1.1), focus=[700, 700])),
    B("A flashlight. By the bus stop. Short, short. Long, *long*.",
      S(*stop(n=True, seed=45, extra=[danny(560, 990, sc=1.2, item="torchlight", pose="raise")]), zoom=(1.4, 1.7), focus=[600, 620])),
    B("You grab a pen, and you write it *down*.",
      S(*book(["NIGHT 5", "11:11 PM", "Bus stop.", "Flashlight:", "..  --", "....  ---  --  .", {"t": "I'M HOME", "red": True}]), zoom=(1.0, 1.12), focus=[1200, 500])),
    B("I'm. *Home*.",
      S(*morse("IM HOME", reveal=1, bg="#1a1a24"), overlay="I'M HOME.", overlayAt=.3, zoom=(1.0, 1.08))),
    B("You fly down the attic stairs. Ray is already at his front door, in his gray cardigan, holding on to his *walker*.",
      S(E("sky", sky="night"), E("stars", seed=46), E("home", x=1150, y=1000, scale=1.2, night=True, porch=True, lit=[0], **R_HOME), E("lawn", top=990, night=True), ray(1080, 1010, sc=1.3, facing="left"), E("walker", x=960, y=1015, scale=1.15), zoom=(1.0, 1.1), focus=[1050, 760])),
    B("A man walks up from the bus stop with a backpack. He's tall. He has a beard. And he's *crying*.",
      S(*street(attic="on", seed=47, a=None, porch=True, litb=[0], extra=[danny(700, 1010, sc=1.25, pose="walk", item="bundle", anim=[mv("x", 300, 820)])]), zoom=(1.0, 1.06))),
    B("Hi, *Dad*.",
      S(E("sky", sky="night"), E("stars", seed=48), E("home", x=1350, y=900, night=True, porch=True, **R_HOME), E("lawn", top=880, night=True), danny(760, 1520, sc=2.8, facing="right"), zoom=(1.0, 1.1), focus=[760, 560])),
    B("Ray doesn't say a word. He lets go of the walker, and he *holds* him.",
      S(E("sky", sky="night"), E("stars", seed=49), E("home", x=1000, y=1000, scale=1.2, night=True, porch=True, lit=[0], **R_HOME), E("lawn", top=990, night=True), E("walker", x=640, y=1015, scale=1.15), danny(900, 1010, sc=1.35, facing="right", pose="hold"), ray(1040, 1010, sc=1.3, facing="left", pose="hold", eyesClosed=True), zoom=(1.0, 1.16), focus=[970, 760])),
    B("And you walk back across the street, to your house. To Danny's old *room*.",
      S(*street(attic="on", seed=50, porch=True, litb=[0, 1], extra=[you(900, 1010, sc=1.2, pose="walk", facing="left", anim=[mv("x", 1100, 700)])]), zoom=(1.0, 1.06))),
    B("The next night, for the first time in twenty years, the attic light is off. Because nobody needs it *anymore*.",
      S(*street(attic="off", seed=51, porch=True, litb=[0, 1]), overlay="OFF.", overlayAt=.6, zoom=(1.0, 1.12), focus=[1300, 620])),
    B("But at eleven eleven, a flashlight blinks at your window from the porch across the *street*.",
      S(*street(attic="off", seed=52, porch=True, litb=[0, 1], lita=[2], extra=[ray(1330, 990, sc=1.0, facing="left"), danny(1500, 990, sc=1.05, facing="left", item="torchlight", pose="raise")]), label="11:11 PM", zoom=(1.0, 1.08))),
    B("Two words. This time, you don't even have to write them down. You know exactly what they *say*.",
      S(*morse("THANK YOU", reveal=1, bg="#1a1a24", size=.9), zoom=(1.0, 1.1))),
    B("And every Sunday now, there's a third plate on Ray's kitchen table. It's for you. And Ray always makes way too much *food*.",
      S(*kit(extra=[E("table_set", x=960, y=1010, plates=3), ray(420, 1010, sc=1.25, smile=True), danny(1500, 1010, sc=1.25, facing="left", smile=True)]), zoom=(1.0, 1.08))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*street(n=False, sky="sunset", attic=None, seed=1, extra=[you(760, 1010, sc=1.2, smile=True), ray(960, 1010, sc=1.2, facing="left", smile=True), danny(1140, 1010, sc=1.2, facing="left", smile=True)]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "My Neighbor's Attic Light Has Been On for 20 Years. It Points at My Window | The Neighbor",
    "description": "The light in your neighbor's attic has not gone dark in twenty years. Every night at 11:11 it starts to blink. And it's pointed at one window across the street: yours. You film it, you decode the Morse code, you call the police. Then one night the light goes out. An animated mystery story about a strange neighbor, a secret signal and a twist you won't see coming.\n\nWould YOU have blinked back? Tell me in the comments 👇\n\nThe Neighbor: strange people next door, and the truth behind their habits. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["the neighbor", "strange neighbor story", "attic light", "morse code story", "animated mystery story", "animated story", "what would you do", "storytime animated", "story with a twist", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 22, "t": 0.6, "text": "WHO IS IT FOR?",
              "scene": S(E("sky", sky=["#14284e", "#3a5a8a"]), E("stars", seed=5), E("home", x=330, y=900, night=.3, lit=[2], **Y_HOME), E("home", x=1430, y=900, scale=1.15, night=.25, **R_HOME),
                         E("attic_glow", x=1430 - 170 * 1.15, y=900 - 300 * 1.15, r=69, beam=177.4, beamLen=1060), E("suburb_road", top=890, night=.2, seed=3),
                         ray(1080, 1100, sc=1.6, facing="left", tunic="#9aa0aa"), zoom=(1.0, 1.0), vignette=.1)},
}

ep = {"episode": 7, "title": "The Light That Never Goes Off",
      "series": {"name": "THE NEIGHBOR", "label": "20 YEARS", "file": "Story_007_The_Light_That_Never_Goes_Off",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "THE NEIGHBOR"},
      "youtube": youtube,
      "summary": "Fiction. Ray Dunn (15 Linden Court) keeps his attic light on for 20 years; every night at 11:11 it blinks Morse COME HOME at your bedroom window (No. 6). You blink back, he bangs on your door; a table set for two; the 6:45 bus nobody gets off; wellness check finds a lamp and a timer box. The light goes dark: Ray fell, you save him. Twist: your bedroom was his son Danny's room (left in 2006 after 'don't ever come back'); your landlord D. Dunn Properties is Danny. You email him and keep the light on; night five a flashlight at the bus stop blinks I'M HOME. Ending: the light is off, a flashlight blinks THANK YOU, a third plate on Sundays.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
