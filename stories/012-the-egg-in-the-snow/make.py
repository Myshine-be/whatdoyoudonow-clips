"""Story 012 — 100 Days in Antarctica: "The Egg in the Snow". Fiction (real emperor-penguin science, see sources.md). Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001–011) ----------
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
YOU = dict(tunic="#c9262d", belt="#8a1a1e", legs="#2f3a52", hair="#4a3324", hat="beanie", capColor="#2f3a52")
LAMP = dict(YOU, hat="headlamp")                                     # outside in the dark
IN = dict(tunic="#5a7a9a", belt="#3f5a78", legs="#2f3a52", hair="#4a3324")   # inside, fleece
BEN = dict(tunic="#3f6fa0", belt="#2f5a8a", legs="#2a3040", hair="#6a4a2a", beard=True, beardColor="#6a4a2a", hat="beanie", capColor="#e8b23a")
PILOT = dict(tunic="#e8763a", belt="#1f4a7a", legs="#2a2d34", hair="#1a1410", skin="#c99a72", hat="cap", capColor="#1f4a7a")
def P(x, y=1000, sc=1.2, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1000, sc=1.2, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, lamp, inn, ben, pilot = map(_c, (YOU, LAMP, IN, BEN, PILOT))
def peng(x, y=1000, sc=1.0, **kw): return E("emperor", x=x, y=y, scale=sc, **kw)
def crook(x, y=1000, sc=1.0, **kw): return peng(x, y, sc, crook=True, **kw)

# ---------- backgrounds ----------
def sky(kind="night", seed=3, moon=True, aur=False, mx=1500):
    els = [E("sky", sky=kind)]
    if kind in ("night", "darknight"): els.append(E("stars", seed=seed))
    if aur: els.append(E("aurora", strength=aur if isinstance(aur, float) else 1))
    if moon and kind == "night": els.append(E("moon", x=mx, y=150, r=44))
    return els
def out(kind="night", top=700, sea=None, seed=3, extra=(), front=(), storm=0, aur=False, moon=True, mx=1500):
    els = sky(kind, seed, moon, aur, mx) + [E("ice_bg", top=top, sea=sea, night=1 if kind in ("night", "darknight", "storm") else 0, seed=seed)]
    els += list(extra) + list(front)
    if storm: els.append(E("blizzard", density=storm, seed=seed))
    return els
def base(kind="night", x=960, y=930, sc=.85, extra=(), front=(), storm=0, aur=False, seed=3, **kw):
    n = kind in ("night", "darknight", "storm")
    return out(kind, top=660, seed=seed, aur=aur, extra=[E("polar_station", x=x, y=y, scale=sc, night=n, **kw)] + list(extra), front=front, storm=storm)
def ice(kind="night", extra=(), storm=0, seed=5, aur=False, front=()):
    """the frozen sea below the station: flat sea ice, the colony lives here"""
    return out(kind, top=560, sea=760, seed=seed, aur=aur, extra=extra, front=front, storm=storm)
def inside(**kw):
    extra = kw.pop("extra", ())
    return [E("polar_in", **kw)] + list(extra)
def gen(**kw):
    extra = kw.pop("extra", ())
    return [E("gen_room", **kw)] + list(extra)
def bg(c): return E("rect", x0=-300, y0=-300, w=2520, h=1700, color=c)
def screen(title, lines, size=60, bg_="#1a2230", **kw): return [bg(bg_), E("console_screen", x=960, y=560, title=title, lines=lines, size=size, **kw)]
def gauge(a, b, label="TEMP", bg_="#1a2430", unit=None):
    el = E("gauge", x=960, y=560, scale=1.45, value=a, label=label, animProps=["value"], anim=[mv("value", a, b)])
    if unit: el["unit"] = unit
    return [bg(bg_), el]
def clock(h, m=0, bg_="#101a2e"): return [bg(bg_), E("clockface", x=960, y=530, hour=h, minute=m, scale=2.3)]
def paper(lines, bg_="#3a3e46", **kw): return [bg(bg_), E("note_paper", x=960, y=560, lines=lines, **kw)]
def egg(snow=True, kind="night", **kw):
    if snow: return out(kind, top=420, seed=21, moon=False) + [E("light_cone", x=960, y=-300, angle=90, spread=16, len=1500, opacity=.18), E("polar_egg", x=960, y=640, scale=1.0, snow=True, **kw)]
    return [bg("#3a2a20"), E("polar_egg", x=960, y=600, scale=1.15, **kw)]
def amap(**kw): return [bg("#1a2430"), E("ant_map", x=960, y=544, scale=1.0, **kw)]
def flags(x=300, y=1000, **kw): return E("flag_line", x=x, y=y, **kw)
SEPIA = ["#704214", .38]

# ===================== CHAPTER 1 =====================
P1 = [
    B("Day one. The last plane of the year lifts off the ice, and you are *alone*.",
      S(*base("dusk", x=1200, y=960, sc=.6, extra=[E("ski_plane", x=700, y=430, scale=.6, anim=[mv("x", 1100, 300), mv("y", 760, 260, 0, 1, "in")])],
              front=[you(1500, 1010, sc=1.1, pose="raise", facing="left")]), label="DAY 1", zoom=(1.12, 1.0), focus=[900, 500])),
    B("The next plane comes back in one hundred *days*.",
      S(*out("dusk", top=640, seed=4, moon=False, extra=[E("ski_plane", x=960, y=380, scale=.35, facing="left", anim=[mv("x", 1200, 600), mv("scale", .45, .2)])]),
        overlay="100 DAYS.", overlayAt=.35, zoom=(1.0, 1.08))),
    B("This is Skua Station. Three orange boxes on the frozen coast of *Antarctica*. Home for one person, for one long, black *winter*.",
      S(*base("night", seed=6, aur=.6), label="SKUA STATION", zoom=(1.1, 1.0), focus=[900, 640])),
    B("The nearest other human being is hundreds of miles *away*.",
      S(*amap(label="SKUA STATION"), zoom=(1.0, 1.15), focus=[1260, 780])),
    B("There were supposed to be two of you. But yesterday, your partner Ben slipped on the ice and broke his *leg*.",
      S(*base("day", x=1300, y=930, sc=.55, seed=7, front=[ben(900, 1040, sc=1.2, pose="lie", shock=True), you(640, 1010, sc=1.2, pose="crouch", facing="right", shock=True)]),
        tint=SEPIA, label="YESTERDAY", zoom=(1.0, 1.1), focus=[860, 820])),
    B("He left on that plane. So now it's just *you*.",
      S(*inside(window=True, view="night", windowX=1300, extra=[inn(700, 1000, sc=1.3, pose="sit", facing="right")]), zoom=(1.0, 1.1), focus=[900, 560])),
    B("Your job: keep the station alive all *winter*. The heaters. The fuel. The weather report, every *morning*.",
      S(*inside(radio=True, radioX=640, window=True, view="aurora", windowX=1450, heater=True, heaterX=1100, extra=[inn(1000, 1000, sc=1.25, pose="point", facing="left")]), zoom=(1.0, 1.08))),
    B("Ben left you a sign on the door. Three rules, in big black *letters*.",
      S(*inside(sign=True, signX=960, window=False, extra=[inn(1400, 1000, sc=1.25, facing="left")]), zoom=(1.0, 1.25), focus=[960, 380])),
    B("Rule one. Never walk outside in a storm without the flag *line*.",
      S(*out("storm", top=640, seed=8, moon=False, extra=[flags(200, 1000, dx=1500, dy=-160, n=8)], front=[lamp(500, 1010, sc=1.1, pose="walk", item="torchdown")], storm=.45),
        overlay="1. THE FLAG LINE", overlayAt=.3, zoom=(1.0, 1.08))),
    B("Rule two. Fire is the *enemy*.",
      S(*gen(backup="off", extra=[E("bigtext", x=960, y=250, text="NO FIRE", size=150, color="#ff4a3a", anim=[mv("opacity", 0, 1, 0, .15)])]), zoom=(1.0, 1.08))),
    B("Rule three. Do not touch the *animals*.",
      S(*paper(["1. FLAG LINE", "2. NO FIRE", {"t": "3. DO NOT TOUCH", "red": True}, {"t": "THE ANIMALS", "red": True}], size=92, h=640), zoom=(1.0, 1.12))),
    B("You laugh. What animals? Out here, there's nothing but ice and *wind*.",
      S(*out("night", top=720, seed=9, aur=.8, front=[lamp(960, 1010, sc=1.1, smile=True)], storm=.12), zoom=(1.15, 1.0))),
    B("Day four. The main generator coughs, shakes, and *dies*.",
      S(*gen(backup="off", alarm=True), label="DAY 4", zoom=(1.0, 1.12), shake=6)),
    B("The lights flicker. The heaters go *quiet*.",
      S(*inside(dark=True, heater="off", heaterX=700, window=True, view="night", extra=[inn(1300, 1000, sc=1.25, shock=True, facing="left")]), zoom=(1.0, 1.1))),
    B("You run to the backup generator and pull the cord. Once. Twice. Three *times*.",
      S(*gen(backup="off", dark=True, extra=[inn(1300, 1000, sc=1.3, pose="pull", facing="right")]), zoom=(1.0, 1.15), focus=[1450, 620], shake=2)),
    B("It roars to life. You slide down onto the cold floor and just *breathe*.",
      S(*gen(backup="on", extra=[inn(1100, 1000, sc=1.25, pose="sit", facing="right", eyesClosed=True)]), zoom=(1.08, 1.0))),
    B("But the backup is small. It drinks fuel fast. And it's all you *have*.",
      S(*gauge(90, 72, label="FUEL"), zoom=(1.0, 1.1))),
    B("Then, on day twelve, you hear *trumpets*.",
      S(*inside(window=True, view="night", windowX=960, extra=[inn(500, 1000, sc=1.3, shock=True, facing="right")]), label="DAY 12", zoom=(1.0, 1.2), focus=[960, 400])),
    B("Out on the frozen sea below the station, a long black line is walking toward you in the *moonlight*.",
      S(*ice("night", seed=11, extra=[E("penguin_line", x=1700, y=1000, dx=-1500, dy=-230, count=16, size=.7)]), zoom=(1.0, 1.1), focus=[1100, 820])),
    B("Emperor penguins. Hundreds of them. Then *thousands*.",
      S(*ice("night", seed=12, aur=.7, extra=[E("huddle", x=960, y=1000, w=1900, depth=230, count=160, size=.55, night=True, seed=3)]), overlay="THOUSANDS.", overlayAt=.55, zoom=(1.18, 1.0))),
    B("They have walked here across the ice to have their *babies*.",
      S(*ice("night", seed=13, extra=[peng(780, 1010, 1.6, night=True, waddle=True), peng(1200, 1010, 1.5, night=True, facing="left", call=True)]), zoom=(1.0, 1.1))),
    B("By day twenty, every mother has laid one egg and gone back to the sea to *eat*.",
      S(*ice("night", seed=14, extra=[E("penguin_line", x=200, y=980, dx=1500, dy=-200, count=12, size=.55)]), label="DAY 20", zoom=(1.0, 1.06))),
    B("Every egg is now on a father's *feet*.",
      S(bg("#26303e"), *out("night", top=500, seed=15, moon=False)[:3], peng(960, 1040, 2.3, night=False, egg=True), zoom=(1.0, 1.15), focus=[1000, 900])),
    B("He keeps it warm under a fold of skin, and he stands like that for more than two months. No food. Just a little *snow*.",
      S(*ice("night", seed=16, front=[peng(760, 1000, 1.2, night=True, egg=True), peng(1160, 1000, 1.15, night=True, egg=True, facing="left")]), overlay="2+ MONTHS.", overlayAt=.45, zoom=(1.0, 1.1))),
    B("When the wind gets bad, they push together in a huge huddle and take turns in the warm *middle*.",
      S(*ice("night", seed=17, extra=[E("huddle", x=960, y=980, w=1100, depth=200, count=110, size=.6, night=True, tight=True, seed=8)], storm=.25), zoom=(1.0, 1.12))),
    B("You watch them every night through your binoculars. For the first time, you don't feel *alone*.",
      S(*inside(window=True, view="penguins", windowX=1300, heater=True, heaterX=400, extra=[inn(820, 1000, sc=1.3, pose="hold", item="binoculars", facing="right", smile=True)]), zoom=(1.0, 1.08))),
    B("Day twenty-nine. The radio *crackles*.",
      S(*inside(radio=True, radioX=960, window=False, extra=[inn(1450, 1000, sc=1.25, facing="left", item="mug", pose="hold")]), label="DAY 29", zoom=(1.0, 1.2), focus=[960, 560])),
    B("Home base. A big storm is coming. Three days *away*.",
      S(*screen("HOME BASE", ["SKUA, COME IN.", {"t": "BIG STORM IN 3 DAYS.", "red": True}, "GET READY."]), zoom=(1.0, 1.08))),
    B("That night, you wake up at three in the morning, and something is *wrong*.",
      S(*clock(3, 0), label="3:00 AM", zoom=(1.0, 1.15))),
    B("You smell *smoke*.",
      S(*inside(night=True, smoke=True, mattress=True, mattressX=960, window=False, extra=[inn(960, 1000, sc=1.35, shock=True, pose="cough")]), overlay="SMOKE.", overlayAt=.3, zoom=(1.0, 1.15), shake=2)),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("Black smoke is pouring out from under the generator room *door*.",
      S(*gen(fire=.5, smoke=True, backup="on", alarm=True), zoom=(1.0, 1.12), shake=4)),
    B("Rule number two. Fire is the *enemy*.",
      S(*paper(["2. FIRE IS", {"t": "THE ENEMY.", "red": True}], size=130, bg_="#2a1a14", tilt=3), zoom=(1.0, 1.15), shake=3)),
    B("The air here is bone *dry*. A small fire grows *fast*.",
      S(*gen(fire=1.0, backup="on", alarm=True), zoom=(1.0, 1.12), focus=[700, 500])),
    B("And there is no fire department. There's only *you*.",
      S(*base("night", seed=18, smoke=True, front=[lamp(330, 1010, sc=1.0, shock=True, facing="right")]), overlay="ONLY YOU.", overlayAt=.5, zoom=(1.0, 1.1))),
    B("You grab the extinguisher, kick the door open, and *spray*.",
      S(*gen(fire=.8, smoke=True, extra=[inn(1300, 1000, sc=1.35, pose="point", facing="left"),
            E("rect", x0=700, y0=560, w=560, h=40, rx=20, color="#f4f7fa", opacity=.85, anim=[mv("w", 50, 560, 0, .4)])]), zoom=(1.0, 1.1), shake=3)),
    B("White foam. Black smoke. Your eyes burn. Your lungs *burn*.",
      S(*gen(fire=.3, smoke=True, extra=[inn(1200, 1000, sc=1.4, pose="cough", facing="left")]), zoom=(1.08, 1.2), focus=[1200, 500], shake=2)),
    B("And then the fire is *out*.",
      S(*gen(burned=True, backup="on", smoke=True), overlay="OUT.", overlayAt=.4, zoom=(1.0, 1.06))),
    B("But the main generator is a black, melted *wreck*.",
      S(*gen(burned=True, backup="on", extra=[inn(1180, 1000, sc=1.25, facing="left", shock=True)]), zoom=(1.0, 1.18), focus=[560, 600])),
    B("The little backup can heat one room. Not the whole *station*. Every other room slowly turns into a *freezer*.",
      S(*base("night", seed=19, lit=False, extra=[E("rect", x0=485, y0=706, w=51, h=43, rx=5, color="#ffd98a")]), zoom=(1.0, 1.14), focus=[700, 640])),
    B("You drag your mattress into the radio room and close every other *door*.",
      S(*inside(radio=True, radioX=500, mattress=True, mattressX=1300, cold=True, window=False, extra=[inn(1000, 1000, sc=1.25, pose="pull", facing="right")]), zoom=(1.0, 1.08))),
    B("Home base says no plane can fly to you in winter. You have to hold *on*.",
      S(*screen("HOME BASE", ["NO FLIGHTS IN WINTER.", {"t": "HOLD ON UNTIL DAY 100.", "red": True}]), zoom=(1.0, 1.1))),
    B("You wear two jackets, three pairs of socks, and a hat. *Indoors*.",
      S(*inside(cold=True, heater=True, heaterX=1400, window=False, extra=[you(800, 1000, sc=1.35, pose="hold", item="mug")]), zoom=(1.0, 1.12), focus=[800, 560])),
    B("Day thirty-two. The storm *hits*.",
      S(*base("storm", seed=20, storm=.75), label="DAY 32", zoom=(1.0, 1.08), shake=6)),
    B("The wind screams around the walls like a *train*.",
      S(*inside(cold=True, radio=True, radioX=1300, window=True, view="storm", windowX=600, extra=[inn(1050, 1000, sc=1.25, pose="scared")]), zoom=(1.0, 1.1), shake=4)),
    B("Outside the window, there's nothing. Just white. Spinning, roaring *white*.",
      S(*out("storm", top=600, seed=21, moon=False, storm=.95), overlay="WHITEOUT.", overlayAt=.4, zoom=(1.0, 1.15), shake=3)),
    B("Out on the ice, the penguins pull together into one big shivering *ball*.",
      S(*ice("storm", seed=22, extra=[E("huddle", x=960, y=960, w=1000, depth=220, count=120, size=.6, tight=True, seed=10)], storm=.55), zoom=(1.0, 1.12), shake=2)),
    B("For nine days, you don't go *outside*. You eat cold soup from the can, and you count the days on the *wall*.",
      S(*inside(cold=True, radio=True, radioX=500, mattress=True, mattressX=1350, tally=40, tallyX=760, window=False, extra=[inn(1300, 1000, sc=1.2, pose="sit", item="mug")]), zoom=(1.0, 1.08))),
    B("Day forty-one. The wind stops. The stars come *out*.",
      S(*base("night", seed=23, aur=True), label="DAY 41", zoom=(1.0, 1.1), focus=[960, 300])),
    B("You have to check the fuel tank. You clip onto the flag line and step into the *cold*.",
      S(*out("night", top=660, seed=24, extra=[flags(250, 1000, dx=1400, dy=-150, n=8)], front=[lamp(420, 1010, sc=1.15, pose="walk")]), zoom=(1.0, 1.08))),
    B("Your headlamp swings across the snow, and then it stops on something small and *white*.",
      S(*out("night", top=640, seed=25, extra=[E("light_cone", x=520, y=640, angle=20, spread=14, len=1100, opacity=.2, anim=[mv("angle", -10, 20)])],
             front=[lamp(500, 1010, sc=1.1, item="torchdown")]), zoom=(1.0, 1.15), focus=[1300, 900])),
    B("An *egg*.",
      S(*egg(), overlay="AN EGG.", overlayAt=.3, zoom=(1.2, 1.0))),
    B("Alone in the snow. Far from the *huddle*. The storm must have pushed it off its father's *feet*.",
      S(*ice("night", seed=26, extra=[E("huddle", x=1500, y=860, w=600, depth=100, count=50, size=.35, night=True, seed=12), E("polar_egg", x=520, y=960, scale=.12, snow=False)]), zoom=(1.0, 1.25), focus=[600, 900])),
    B("On the bare ice, it won't last long. It will freeze like an ice *cube*.",
      S(*egg(color="#d8ecf6"), overlay="FROZEN SOON.", overlayAt=.4, zoom=(1.0, 1.2), tint=["#7ab8e0", .25])),
    B("A few steps away stands one penguin. He has a crooked beak. And his feet are *empty*.",
      S(*ice("night", seed=27, front=[crook(1100, 1000, 1.5, night=True, facing="left")]), zoom=(1.0, 1.2), focus=[1060, 760])),
    B("He looks at the egg. He looks at *you*.",
      S(*out("night", top=500, seed=28, moon=False, extra=[crook(960, 1320, 3.6, facing="left", call=False)]), zoom=(1.0, 1.15), focus=[900, 420], vignette=.5)),
    B("Is this his egg? There's no way to *know*.",
      S(*egg(color="#e6eef0"), zoom=(1.12, 1.0), focus=[960, 600])),
    B("You radio home base. They say *no*. Rule number three. Leave it to *nature*.",
      S(*screen("HOME BASE", [{"t": "DO NOT TOUCH IT.", "red": True}, "RULE THREE.", "LEAVE IT TO NATURE."]), zoom=(1.0, 1.08))),
    B("So you turn around, and you walk *away*. Ten steps. Twenty.",
      S(*out("night", top=660, seed=29, extra=[flags(250, 1000, dx=1400, dy=-150, n=8)], front=[lamp(1200, 1010, sc=1.1, pose="walk", facing="left", anim=[mv("x", 1300, 900)])]), zoom=(1.0, 1.06))),
    B("Then you *stop*.",
      S(*out("night", top=520, seed=30, moon=False, extra=[lamp(960, 1600, sc=3.0, facing="left", eyesClosed=True)]), zoom=(1.0, 1.12), focus=[960, 520], vignette=.6)),
    B("You go back, pick up the egg, and push it inside your jacket, against your *skin*.",
      S(*out("night", top=640, seed=31, front=[lamp(900, 1010, sc=1.35, pose="hold", item="egg"), crook(1400, 1000, 1.1, night=True, facing="left")]), zoom=(1.0, 1.2), focus=[960, 720])),
    B("And right then, behind you, every light in Skua Station goes *dark*.",
      S(*base("darknight", seed=32, lit=False, front=[lamp(1500, 1040, sc=1.0, shock=True, facing="left")]), overlay="DARK.", overlayAt=.3, zoom=(1.0, 1.12), vignette=.7)),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("Total darkness. No moon. You can't see your own *hands*.",
      S(bg("#05070c"), E("stars", seed=33, count=60), lamp(960, 1500, sc=2.6, shock=True, opacity=.35), overlay="PITCH BLACK.", overlayAt=.3, zoom=(1.0, 1.1), vignette=.8)),
    B("You find the flag line with your glove, and you follow it home. One flag at a *time*.",
      S(*out("darknight", top=660, seed=34, moon=False, extra=[flags(250, 1000, dx=1400, dy=-150, n=8, night=True)], front=[lamp(560, 1010, sc=1.15, pose="walk", item="torchlight")]), zoom=(1.0, 1.1))),
    B("The backup generator is silent. Its fuel pipe is frozen *solid*.",
      S(*gen(backup="off", frost=True, dark=True), zoom=(1.0, 1.15), focus=[900, 300])),
    B("You warm the pipe with a tiny gas flame, inch by inch, very, very *carefully*. Fire is the enemy.",
      S(*gen(backup="off", frost=True, torch=True, torchX=760, extra=[inn(1000, 1000, sc=1.3, pose="raise", facing="left")]), zoom=(1.0, 1.2), focus=[900, 360])),
    B("Cough. Cough. The generator roars *back*. The lights come on. The heater *ticks*.",
      S(*gen(backup="on", extra=[inn(1150, 1000, sc=1.25, pose="cheer")]), zoom=(1.08, 1.0), shake=2)),
    B("Then you open your jacket. The egg is still *warm*.",
      S(*egg(snow=False, lamp=True), zoom=(1.0, 1.15))),
    B("You build it a nest. A wool hat in a box, under the warm lamp on the radio *desk*.",
      S(*inside(radio=True, radioX=560, nest=True, nestX=900, window=False, extra=[inn(1300, 1000, sc=1.25, facing="left", smile=True)]), zoom=(1.0, 1.2), focus=[880, 560])),
    B("You turn it gently every few hours. You talk to it. You call it *Lucky*.",
      S(*egg(snow=False, nest=True, lamp=True), overlay="LUCKY.", overlayAt=.6, zoom=(1.0, 1.1))),
    B("Home base is angry. But they don't tell you to put it *back*.",
      S(*screen("HOME BASE", ["YOU BROKE RULE THREE.", "...", "KEEP IT WARM."]), zoom=(1.0, 1.08))),
    B("Then Ben comes on the radio. He laughs for a full minute. Then he tells you everything he knows about emperor *penguins*.",
      S(bg("#2a3442"), E("radio_set", x=960, y=800, scale=1.5, wave=True), E("bigtext", x=1500, y=260, text="HA HA HA", size=90, color="#f5c842", anim=[mv("opacity", 0, 1, .1, .3)]), zoom=(1.0, 1.1))),
    B("Day fifty-eight. The cold gets *inside*.",
      S(*inside(cold=True, radio=True, radioX=500, nest=True, nestX=820, window=True, view="night", windowX=1500, tally=58, tallyX=1000), label="DAY 58", zoom=(1.0, 1.08))),
    B("The backup burns fuel too fast. You do the math. It won't last until day one *hundred*.",
      S(*gauge(60, 22, label="FUEL"), overlay="NOT ENOUGH.", overlayAt=.6, zoom=(1.0, 1.08))),
    B("So you only run the heat a few hours a day. You sleep in your parka, with Lucky against your *chest*.",
      S(*inside(cold=True, dark=True, mattress=True, mattressX=960, heater="off", heaterX=1500, window=False,
                extra=[you(860, 830, sc=1.15, pose="lie", eyesClosed=True)]), zoom=(1.0, 1.15), focus=[960, 760])),
    B("Every night, you look for the crooked beak. He's always there, alone, at the edge of the *huddle*.",
      S(*ice("night", seed=35, aur=.8, extra=[E("huddle", x=1200, y=940, w=900, depth=140, count=80, size=.45, night=True, seed=14)], front=[crook(420, 1000, 1.1, night=True, facing="right")]), zoom=(1.0, 1.1), focus=[500, 760])),
    B("Day seventy-four. The barometer *drops*.",
      S(*gauge(70, 8, label="PRESSURE"), label="DAY 74", zoom=(1.0, 1.1))),
    B("The worst storm of the winter. And the backup generator coughs one last time, and *stops*.",
      S(*gen(backup="off", dark=True, alarm=True, extra=[inn(1200, 1000, sc=1.25, pose="pull", facing="right")]), zoom=(1.0, 1.15), focus=[1450, 620], shake=5)),
    B("This time, it doesn't start again. No pull. No flame. *Nothing*.",
      S(*gen(backup="off", dark=True, frost=True, extra=[inn(1150, 1000, sc=1.25, pose="sit", eyesClosed=True)]), overlay="NOTHING.", overlayAt=.6, zoom=(1.12, 1.0))),
    B("The temperature inside starts to *fall*.",
      S(*gauge(45, 5, label="INSIDE"), zoom=(1.0, 1.12), tint=["#7ab8e0", .2])),
    B("There's one more place. The emergency hut. A little red box down by the shore, with a stove and *fuel*.",
      S(*out("night", top=620, seed=36, extra=[E("refuge_hut", x=960, y=960, scale=1.3, night=True)]), label="REFUGE HUT", zoom=(1.0, 1.1), focus=[960, 760])),
    B("It's three hundred yards away. Along the flag *line*.",
      S(*out("night", top=640, seed=37, extra=[E("polar_station", x=300, y=930, scale=.4, night=True, lit=False), E("refuge_hut", x=1650, y=860, scale=.5, night=True), flags(420, 980, dx=1150, dy=-110, n=9, shrink=.5)]),
        overlay="300 YARDS.", overlayAt=.5, zoom=(1.0, 1.06))),
    B("You pull on everything you own. You put Lucky inside your parka, and you step out into the *storm*.",
      S(*base("storm", seed=38, lit=False, front=[lamp(1200, 1040, sc=1.15, pose="walk")], storm=.6), zoom=(1.0, 1.1), shake=4)),
    B("The wind hits you like a wall. Snow fills your *goggles*. Your eyelashes freeze *together*.",
      S(*out("storm", top=520, seed=39, moon=False, extra=[lamp(960, 1500, sc=2.7, shock=True)], storm=.7), zoom=(1.0, 1.15), focus=[960, 500], shake=6)),
    B("You hold the line with both hands. Flag. Flag. *Flag*.",
      S(*out("storm", top=660, seed=40, moon=False, extra=[flags(150, 1000, dx=1600, dy=-150, n=7, wind=3)], front=[lamp(700, 1010, sc=1.15, pose="pull", anim=[mv("x", 600, 820)])], storm=.6), zoom=(1.0, 1.08), shake=3)),
    B("Halfway there, the rope goes *slack*.",
      S(*out("storm", top=660, seed=41, moon=False, extra=[flags(300, 1000, dx=1200, dy=-120, n=6, broken=2, wind=3)], front=[lamp(900, 1010, sc=1.2, shock=True, pose="hold")], storm=.6), zoom=(1.0, 1.15), focus=[900, 700], shake=3)),
    B("The end is torn off. The storm has ripped the line *apart*.",
      S(bg("#d9e2ea"), E("flag_line", x=200, y=820, dx=500, dy=0, n=2, broken=0, shrink=0, wind=3, scale=2.0), E("blizzard", density=.5, seed=42), overlay="TORN.", overlayAt=.4, zoom=(1.0, 1.15), shake=3)),
    B("Whiteout. Up and down are the same color. You can't see your own *feet*.",
      S(bg("#e6edf3"), lamp(960, 1300, sc=2.2, pose="scared"), E("blizzard", density=.85, seed=43, count=200), zoom=(1.0, 1.12), shake=4)),
    B("And you have no idea which way is *home*.",
      S(bg("#e6edf3"), lamp(960, 1010, sc=.9, facing="left"), E("blizzard", density=.9, seed=44, count=200), overlay="WHICH WAY?", overlayAt=.4, zoom=(1.25, 1.0), vignette=.6)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("Rule one. Never walk in a storm without the line. You just *broke* it.",
      S(*paper([{"t": "1. NEVER WALK", "red": True}, {"t": "WITHOUT THE LINE.", "red": True}], size=110, bg_="#c9d6e0", tilt=-4), E("blizzard", density=.35, seed=45), zoom=(1.0, 1.12), shake=3)),
    B("Walk the wrong way, and you'll walk out onto the frozen sea, and nobody will ever find *you*.",
      S(*ice("storm", seed=46, front=[lamp(960, 1010, sc=.7, pose="walk")], storm=.7), zoom=(1.0, 1.1))),
    B("So you stand still. And you *listen*.",
      S(bg("#e6edf3"), lamp(960, 1500, sc=2.8, eyesClosed=True), E("blizzard", density=.8, seed=47, count=180), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Wind. More wind. And then, very faint, a *trumpet*.",
      S(bg("#e6edf3"), E("blizzard", density=.7, seed=48, count=180), crook(1450, 860, .8, call=True, facing="left", opacity=.35), E("blizzard", density=.4, seed=70), E("bigtext", x=1450, y=420, text="TRUUU!", size=110, color="#1f4a7a", anim=[mv("opacity", 0, .8, .4, .6)]), zoom=(1.0, 1.1))),
    B("A penguin, calling. Again. And *again*.",
      S(*ice("storm", seed=49, extra=[crook(960, 1000, 1.6, call=True, facing="left")], storm=.65), zoom=(1.0, 1.12), focus=[960, 700])),
    B("The colony lives right below the emergency hut. Follow the calls, and you'll find the *shore*.",
      S(*out("night", top=560, seed=50, extra=[E("refuge_hut", x=700, y=820, scale=.8, night=True), E("huddle", x=1300, y=1000, w=900, depth=120, count=70, size=.45, night=True, seed=16)], storm=.3), zoom=(1.0, 1.06))),
    B("You walk toward the sound. Ten steps. Fifty. A *hundred*.",
      S(bg("#e6edf3"), lamp(800, 1010, sc=1.1, pose="walk", anim=[mv("x", 500, 1100)]), E("blizzard", density=.75, seed=51, count=200), zoom=(1.0, 1.08), shake=2)),
    B("The call gets louder. Then your glove hits something hard and *red*.",
      S(*out("storm", top=600, seed=52, moon=False, extra=[E("refuge_hut", x=1150, y=1040, scale=1.6), lamp(620, 1040, sc=1.3, pose="point")], storm=.55), zoom=(1.0, 1.12), shake=2)),
    B("The *hut*.",
      S(*out("night", top=600, seed=53, extra=[E("refuge_hut", x=960, y=980, scale=1.6, night=True, lit=True, stove=True), crook(1500, 1000, 1.0, night=True, call=True, facing="left")], storm=.3),
        overlay="THE HUT.", overlayAt=.3, zoom=(1.12, 1.0))),
    B("You fall inside, slam the door, and light the little *stove*.",
      S(bg("#5a3a2a"), E("rect", x0=-300, y0=860, w=2520, h=400, color="#3a2a20"), E("fire", x=1200, y=820, scale=.6), E("rect", x0=1060, y0=820, w=280, h=60, color="#3a3e46"), E("lantern", x=400, y=600, lit=True),
        you(700, 1000, sc=1.3, pose="sit", facing="right"), zoom=(1.0, 1.1))),
    B("Your hands shake so hard you can barely open your *jacket*.",
      S(bg("#5a3a2a"), E("fire", x=1500, y=900, scale=.5), you(960, 1550, sc=2.8, pose="hold", item="egg", shock=True), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Lucky is warm. And from inside the shell, something taps *back*.",
      S(*egg(snow=False, crack=.35, lamp=True), E("bigtext", x=1300, y=360, text="TAP", size=120, color="#f5c842", anim=[mv("opacity", 0, 1, .5, .6)]), zoom=(1.0, 1.15))),
    B("Day eighty-four. A crack. A tiny gray head. A black-and-white *face*.",
      S(*egg(snow=False, hatch=1, nest=True, lamp=True), label="DAY 84", zoom=(1.12, 1.0))),
    B("Lucky is *born*. And Lucky is *hungry*.",
      S(bg("#5a3a2a"), E("rect", x0=-300, y0=860, w=2520, h=400, color="#3a2a20"), E("penguin_chick", x=960, y=980, scale=3.0, call=True), overlay="HUNGRY.", overlayAt=.55, zoom=(1.0, 1.1))),
    B("You have soup, crackers, and coffee. Nothing a penguin can *eat*.",
      S(bg("#5a3a2a"), E("rect", x0=-300, y0=860, w=2520, h=400, color="#3a2a20"), you(700, 1000, sc=1.3, pose="hold", item="mug", facing="right"), E("penguin_chick", x=1250, y=1000, scale=1.4, facing="left", call=True), zoom=(1.0, 1.08))),
    B("But you remember something from Ben's books. A penguin dad can feed a new chick from his own throat, for up to two weeks. Even while he's *starving*.",
      S(*ice("day", seed=54, extra=[peng(900, 1000, 1.5, bow=True, chick=True)]), tint=SEPIA, overlay="FROM HIS THROAT.", overlayAt=.55, zoom=(1.0, 1.12))),
    B("Day eighty-six. The storm is over. You carry Lucky down onto the *ice*.",
      S(*ice("dusk", seed=55, extra=[E("huddle", x=1300, y=900, w=1300, depth=160, count=120, size=.45, seed=18)], front=[you(560, 1010, sc=1.2, pose="hold", facing="right"), E("penguin_chick", x=650, y=880, scale=.55)]), label="DAY 86", zoom=(1.0, 1.08))),
    B("Thousands of penguins. Thousands of voices. How do you find *one*?",
      S(*ice("dusk", seed=56, extra=[E("huddle", x=960, y=1000, w=2000, depth=260, count=170, size=.6, seed=19)]), zoom=(1.15, 1.0))),
    B("You don't. He finds *you*.",
      S(*ice("dusk", seed=57, extra=[E("huddle", x=1400, y=880, w=1000, depth=120, count=80, size=.4, seed=20)], front=[crook(1300, 1000, 1.2, waddle=True, facing="left", call=True, anim=[mv("x", 1500, 1100)])]), zoom=(1.0, 1.1))),
    B("The crooked beak. He comes running out of the crowd, calling, straight to your *feet*.",
      S(*ice("dusk", seed=58, front=[you(560, 1010, sc=1.25, smile=True, facing="right"), crook(1100, 1000, 1.2, waddle=True, facing="left", anim=[mv("x", 1400, 900)])]), zoom=(1.0, 1.12))),
    B("You set Lucky down on the ice. Lucky whistles. And he bends down, and he *feeds* it.",
      S(*ice("dusk", seed=59, front=[crook(820, 1000, 1.6, bow=True, chick=True)]), zoom=(1.0, 1.18), focus=[960, 760])),
    B("Day ninety-one. The mothers come back from the *sea*. One of them walks straight to the crooked *beak*.",
      S(*ice("day", seed=60, extra=[E("penguin_line", x=1800, y=980, dx=-900, dy=-150, count=8, size=.6)], front=[crook(700, 1000, 1.2, chick=True), peng(1050, 1000, 1.2, facing="left", call=True)]), label="DAY 91", zoom=(1.0, 1.08))),
    B("Lucky has a mom and a dad. And for the first time in ninety-one days, you *cry*.",
      S(*out("dusk", top=520, seed=67, moon=False, extra=[crook(760, 1080, 1.9, chick=True), peng(1250, 1080, 1.9, facing="left", bow=True)]), zoom=(1.0, 1.1), focus=[960, 700])),
    B("Day one hundred. The plane comes back. And Ben is on it, with a cast on his *leg*.",
      S(*base("day", x=1560, y=930, sc=.45, seed=61, extra=[E("ski_plane", x=520, y=850, scale=.55, facing="right")], front=[ben(860, 1030, sc=1.15, smile=True, facing="right"), you(1080, 1030, sc=1.15, smile=True, facing="left")]), label="DAY 100", zoom=(1.0, 1.08))),
    B("That evening, he checks the camera on the emergency hut. And he goes very *quiet*.",
      S(*inside(radio=True, radioX=1300, window=True, view="day", windowX=500, extra=[ben(960, 1000, sc=1.3, pose="hold", item="tablet", shock=True)]), zoom=(1.0, 1.15), focus=[960, 560])),
    B("On the night of the storm, one penguin stood outside that hut in the wind. Calling. For *hours*.",
      S(*out("storm", top=600, seed=62, moon=False, extra=[E("refuge_hut", x=700, y=980, scale=1.2), crook(1300, 1000, 1.2, call=True, facing="left")], storm=.6),
        tint=["#3a5a3a", .3], overlay="CAM 2 · DAY 75 · 2:14 AM", overlayAt=.05, zoom=(1.0, 1.08))),
    B("A crooked beak.",
      S(*out("storm", top=500, seed=63, moon=False, extra=[crook(960, 1500, 3.6, call=True, facing="left")], storm=.35), tint=["#3a5a3a", .3], zoom=(1.0, 1.15), focus=[960, 420])),
    B("He wasn't calling for the colony. He was calling for his egg. And his egg was inside your *jacket*.",
      S(*egg(snow=False, lamp=True), overlay="HIS EGG.", overlayAt=.6, zoom=(1.0, 1.15))),
    B("Rule three says don't touch the animals. Nobody ever wrote a rule about the animals saving *you*.",
      S(*ice("dusk", seed=64, extra=[E("huddle", x=1500, y=900, w=800, depth=110, count=60, size=.4, seed=22)], front=[you(520, 1010, sc=1.15, smile=True, facing="right"), crook(900, 1000, 1.1, facing="left", chick=True)]), zoom=(1.0, 1.08))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*base("dusk", x=1450, y=930, sc=.5, seed=65, front=[you(460, 1010, sc=1.1, smile=True), ben(660, 1010, sc=1.1, smile=True, facing="left"), crook(940, 1000, .9, facing="left", chick=True)]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "Alone in Antarctica for 100 Days, I Broke the One Rule I Couldn't Break | 100 Days in Antarctica",
    "description": ("Day one: the last plane of the year leaves, and you are the only person left at a tiny station on the coast of Antarctica. "
                    "Three rules on the door. Never walk in a storm without the flag line. Fire is the enemy. Do not touch the animals. "
                    "Then a fire kills the main generator, a nine-day storm buries the station, and one night your headlamp finds an emperor penguin egg, alone in the snow. "
                    "A fictional animated survival story with real Antarctic science: emperor penguin dads, huddles and whiteouts.\n\n"
                    "Would YOU have picked up the egg? 👇\n\n"
                    "100 Days in Antarctica is part of our 100 Days series: one person, one remote base, one day counter. A new animated story every day. Subscribe so you don't miss the next one.\n\n"
                    "#animation #storytime #whatwouldyoudo"),
    "tags": ["100 days in antarctica", "antarctica story", "emperor penguin", "penguin story", "alone in antarctica", "animated story",
             "survival story", "100 days", "storytime", "what would you do"],
    "thumb": {"part": 2, "beat": 19, "t": 0.6, "text": "DON'T TOUCH IT",
              "scene": S(*out("night", top=430, seed=66, moon=False), E("light_cone", x=1150, y=-300, angle=90, spread=14, len=1500, opacity=.22),
                         E("polar_egg", x=1150, y=700, scale=.8, snow=True), crook(1680, 1060, 1.9, facing="left"), zoom=(1.0, 1.0), vignette=.2)},
}

ep = {"episode": 12, "title": "The Egg in the Snow",
      "series": {"name": "100 DAYS IN ANTARCTICA", "label": "WINTER ALONE", "file": "Story_012_The_Egg_in_the_Snow",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "100 DAYS"},
      "youtube": youtube,
      "summary": "Fiction. Alone for the winter at Skua Station on the coast of Antarctica (partner Ben broke his leg, left on the last plane; next plane day 100). Rules on the door: flag line, fire is the enemy, don't touch the animals. Day 4 main generator dies, backup. Day 12 emperor penguins arrive; mothers lay and go to sea, fathers hold the eggs 2+ months fasting, huddles. Day 29 storm warning; 3 AM smoke: generator-room fire, main generator wrecked, one heated room, no winter flights. 9-day storm. Day 41 a lone egg in the snow, a crooked-beak male with empty feet; home base says don't touch; you take it; station goes dark. Frozen fuel pipe warmed with a small flame; egg 'Lucky' in a hat under the lamp. Day 74 worst storm, backup dies; walk to the refuge hut, the flag line tears, whiteout; you follow a penguin's calls to the hut. Day 84 Lucky hatches; day 86 the crooked beak finds you and feeds the chick (fathers can feed a chick from the throat up to ~2 weeks); day 91 a mother returns to him. Day 100 Ben checks the hut camera: the crooked beak stood at the hut calling all night of the storm — calling for his egg, inside your jacket.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
