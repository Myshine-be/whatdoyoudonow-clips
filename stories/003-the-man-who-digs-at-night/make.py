"""Story 003 — The Neighbor: "The Man Who Digs at Night". Fiction. Generates episode.json next to this file."""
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

# ---------- cast ----------
YOU = dict(tunic="#3f6fa0", belt="#355f8a", legs="#2f3a52", hair="#4a3324")
WALTER = dict(tunic="#6a7a4a", belt="#5a6a3e", legs="#4a4a52", hat="beanie", capColor="#a5423a", hair="#d8d8d4", beard=True, beardColor="#d8d8d4", glasses=True)
MINER = dict(WALTER, hat="headlamp")
DOT = dict(dress=True, tunic="#8a5a8a", hair="#e6e2dc", longHair=True, glasses=True, skin="#f1d9c6")
COP = dict(tunic="#2c3a5c", belt="#141a2a", legs="#1c2438", hat="police", hair="#3a2a20")
NEWGUY = dict(tunic="#c98a3a", belt="#b5782e", legs="#3a3a48", hair="#2a2018", skin="#c99a72")
def P(x, y=990, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=990, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, walter, miner, dot, cop, newguy = map(_c, (YOU, WALTER, MINER, DOT, COP, NEWGUY))
W_HOME = dict(seed=4, color="#9aa38f", roof="#4b4f5c", door="#a5423a", number="7")
Y_HOME = dict(seed=2, color="#d9c49a", roof="#6b4038", door="#2f5a6e", number="9")
N_HOME = dict(seed=9, color="#b9c8cf", roof="#6b4038", door="#7a5a3a", number="10")
D_HOME = dict(seed=6, color="#d9a9a0", roof="#5a5148", door="#5b7a4a", number="12")

# ---------- backgrounds ----------
def yard(n=True, hx=960, hole=None, extra=(), lit=(), sky=None, homeX=1330, fence=True, fr=(), seed=5):
    """Walter's backyard: his house behind, the hole in front. hole = dict of dig_hole props (None = no hole)."""
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els += [E("stars", seed=seed), E("moon", x=600, y=170, r=46)]
    else: els.append(E("cloud", x=420 + seed * 60, y=190, w=300))
    if fence: els.append(E("plank_fence", x=960, y=850, w=2700, h=190, night=n, seed=seed))
    els += [E("home", x=homeX, y=862, night=n, lit=list(lit), **{k: v for k, v in W_HOME.items() if k != "number"}), E("lawn", top=855, night=n, seed=seed)]
    if hole is not None: els.append(E("dig_hole", x=hx, y=1000, night=n, **hole))
    return els + list(extra)
def street(n=False, a=W_HOME, b=Y_HOME, extra=(), sky=None, xa=480, xb=1430, lita=None, litb=None, seed=3, tilt=0):
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els += [E("stars", seed=seed), E("moon", x=960, y=170, r=44)]
    else: els.append(E("cloud", x=300 + seed * 170, y=170, w=320))
    els += [E("tree", x=960, y=880, seed=seed, size=1.25)]
    if a: els.append(E("home", x=xa, y=880, night=n, lit=lita, **a))
    if b: els.append(E("home", x=xb, y=880, night=n, lit=litb, tilt=tilt, **b))
    return els + [E("suburb_road", top=870, night=n, seed=seed)] + list(extra)
def bed(n=True, extra=(), **kw): return [E("bedroom_in", night=n, picture=kw.pop("picture", 0), **kw)] + list(extra)
def kit(n=False, extra=(), **kw): return [E("kitchen_in", night=n, **kw)] + list(extra)
def paper(lines, bg="#4a3d32", **kw): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("note_paper", x=960, y=560, lines=lines, **kw)]
def book(lines): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#5a4636"), E("notebook", x=960, y=560, scale=1.35, lines=lines)]

OPEN = dict(glow=True, ladder=False)
LAMP = E("camp_lamp", x=560, y=1010)

# ===================== CHAPTER 1 =====================
P1 = [
    B("Your neighbor has been digging in his backyard. Every *night*.",
      S(*yard(hx=1290, hole=dict(glow=True, w=400), homeX=430, extra=[miner(1530, 1000, sc=1.75, facing="left", pose="dig", item="shovel"), E("camp_lamp", x=830, y=1010)]), zoom=(1.0, 1.12), focus=[1300, 900])),
    B("For forty-one *days*.",
      S(*yard(hx=960, hole=dict(glow=True), homeX=520, seed=8, extra=[miner(1180, 1000, sc=1.5, facing="left", pose="dig", item="shovel")]), overlay="41 DAYS.", overlayAt=.2, zoom=(1.12, 1.0), focus=[1000, 760])),
    B("It always starts at three in the morning. Not two fifty. Not three ten. *Three*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#1a2233"), E("clockface", x=960, y=530, hour=3, minute=0, scale=2.3), label="3:00 AM", zoom=(1.0, 1.15))),
    B("You hear it through your bedroom window. Shovel. Dirt. Shovel. *Dirt*.",
      S(*bed(awake=True, time="3:00", glow=True), zoom=(1.0, 1.12), focus=[1300, 600])),
    B("His name is Walter Boone. He's about seventy, he lives alone, and he never *smiles*.",
      S(E("sky", sky="overcast"), E("home", x=1350, y=900, **W_HOME), E("lawn", top=880), walter(720, 1520, sc=2.8), zoom=(1.0, 1.08), focus=[720, 560])),
    B("Two months ago, you moved into the house right next to his. Number nine, Hollow *Lane*.",
      S(*street(extra=[E("van", x=560, y=1050), you(1150, 1010, pose="walk", item="bundle", anim=[mv("x", 1000, 1250)])]), label="9 HOLLOW LANE", zoom=(1.0, 1.08))),
    B("The rent was cheap. Really cheap. And you never asked *why*.",
      S(E("sky", sky="sunset"), E("home", x=1000, y=900, scale=1.35, **Y_HOME), E("lawn", top=890), E("yard_sign", x=420, y=1020, scale=1.5), you(1560, 1020, sc=1.3, facing="left", smile=True), zoom=(1.0, 1.1), focus=[960, 700])),
    B("In your first week, Walter knocked on your door. You looked through the peephole, and you pretended you weren't *home*.",
      S(E("sky", sky="day"), E("home", x=1000, y=800, scale=.6, **D_HOME), E("lawn", top=790), walter(960, 1420, sc=2.5, item="letter", pose="hold"), E("peephole"), zoom=(1.0, 1.06))),
    B("He stood there for ten whole minutes. Just looking at your *house*.",
      S(E("sky", sky="overcast"), E("home", x=1250, y=900, scale=1.3, **Y_HOME), E("lawn", top=890), walter(420, 1030, sc=1.35), zoom=(1.12, 1.0), focus=[700, 700])),
    B("And that same night, the digging *started*.",
      S(*yard(hx=760, hole=None, homeX=1400, seed=11, extra=[miner(760, 1000, sc=1.3, pose="dig", item="shovel"), E("camp_lamp", x=1080, y=1010, facing="left")]), label="NIGHT 1", zoom=(1.0, 1.12), focus=[800, 800])),
    B("At first, you made excuses for him. Maybe it's a pool. Maybe it's a vegetable *garden*.",
      S(*kit(mug=True, extra=[you(800, 1370, sc=2.3, item="mug", pose="hold")]), zoom=(1.0, 1.08), focus=[960, 480])),
    B("But nobody plants tomatoes at three in the *morning*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2f3a44"), E("window_closeup", x=960, y=600, wall="#2f3a44", sky="#16203a"), E("moon", x=1240, y=330, r=44), you(700, 1500, sc=2.6), zoom=(1.0, 1.08))),
    B("You think about calling the police. But what do you tell them? Hello, my neighbor owns a *shovel*?",
      S(E("living_in", night=True, pics=False, view=dict(W_HOME, night=True), wall="#7f9a94"), E("armchair", x=1420, y=990, color="#a57f55"), you(860, 1500, sc=2.7, item="phone", pose="hold"), zoom=(1.0, 1.08), focus=[900, 560])),
    B("So you buy a notebook, and you start writing everything *down*.",
      S(*book(["Night 1: digging.", "Night 2: digging.", "Night 3: digging.", "3:00 AM. Always.", {"t": "WHY 3:00?", "red": True}, "", "What is he hiding?"]), zoom=(1.0, 1.12), focus=[760, 480])),
    B("Night eleven. He carries a long, heavy bag from his truck to the hole. He comes back with *nothing*.",
      S(*yard(hx=520, hole=dict(glow=True), homeX=900, seed=14, extra=[E("pickup", x=1560, y=1010, night=True), miner(1100, 1010, sc=1.25, pose="walk", item="sack", facing="left", anim=[mv("x", 1240, 780)])]), label="NIGHT 11", zoom=(1.0, 1.06))),
    B("Night sixteen. Three more bags. And a big stack of wooden *beams*.",
      S(*yard(hx=1500, hole=dict(glow=True), homeX=1500, seed=17, extra=[E("sandbags", x=450, y=1020, count=3, scale=1.2), E("beams", x=960, y=1030, scale=1.05)]), label="NIGHT 16", zoom=(1.0, 1.1), focus=[760, 900])),
    B("By now, you can't sleep either. You sit in the dark, and you wait for *three*.",
      S(*bed(time="2:59", glow=False, extra=[you(1180, 910, sc=1.25, pose="sit", facing="left")]), label="2:59 AM", zoom=(1.0, 1.15), focus=[960, 760])),
    B("Night twenty-two. He lies down flat on the grass, and he presses his ear against the *ground*.",
      S(*yard(hx=430, hole=dict(boards=True), homeX=1480, seed=21, extra=[miner(1080, 1040, sc=1.5, pose="lie")]), label="NIGHT 22", zoom=(1.0, 1.18), focus=[960, 960])),
    B("He stays like that for almost an hour. And his face is turned toward your *house*.",
      S(E("sky", sky="night"), E("stars", seed=4), E("home", x=1330, y=870, night=True, lit=[1], **Y_HOME), E("plank_fence", x=960, y=885, w=2700, h=130, night=True), E("lawn", top=880, night=True), miner(860, 1040, sc=1.4, pose="lie"), zoom=(1.0, 1.08), focus=[1150, 800])),
    B("But the strangest thing isn't what you see. It's what you *don't* see.",
      S(*bed(lamp=True, bed=False, curtains=True, extra=[you(960, 1480, sc=2.7, item="notepad", pose="hold")]), zoom=(1.0, 1.1), focus=[960, 600])),
    B("Weeks and weeks of digging. And there is no pile of *dirt*.",
      S(*yard(n=False, hx=960, hole=dict(boards=True), homeX=1420, seed=2), overlay="NO DIRT.", overlayAt=.55, zoom=(1.0, 1.1), focus=[960, 850])),
    B("Not in the yard. Not in his truck. Not *anywhere*.",
      S(E("sky", sky="day"), E("home", x=500, y=900, **W_HOME), E("suburb_road", top=880, seed=6), E("pickup", x=1250, y=1040, scale=1.35), zoom=(1.0, 1.1), focus=[1250, 850])),
    B("So where is all that dirt *going*?",
      S(*book(["Nights 1 to 36: digging.", "11 bags. In.", "24 beams. In.", "Dirt out: ZERO", "", "", {"t": "WHERE IS", "red": True}, {"t": "THE DIRT?", "red": True}]), zoom=(1.0, 1.18), focus=[1250, 480])),
    B("On night thirty-six, you turn off every light, and you watch him through your *binoculars*.",
      S(*bed(bed=False, glow=True, extra=[you(1120, 1480, sc=2.6, item="binoculars", pose="raise")]), label="NIGHT 36", zoom=(1.0, 1.06), focus=[1200, 600])),
    B("Shovel. Dirt. Shovel. Dirt. Then he *stops*.",
      S(*yard(hx=1250, hole=dict(glow=True), homeX=960, seed=30, extra=[miner(860, 1010, sc=1.7, pose="dig", item="shovel"), E("binocs")]), zoom=(1.0, 1.05))),
    B("Slowly, he turns around. And he looks straight at your dark *window*.",
      S(E("sky", sky="night"), E("stars", seed=9), E("home", x=1300, y=870, night=True, seed=4, color="#9aa38f", roof="#4b4f5c"), E("lawn", top=860, night=True), miner(960, 1520, sc=3.0, facing="left"), E("binocs"), zoom=(1.0, 1.1), focus=[960, 600])),
    B("The next morning, there's a note in your mailbox. No name. No stamp. Just seven *words*.",
      S(E("sky", sky="dawn"), E("home", x=1400, y=900, **Y_HOME), E("suburb_road", top=880, seed=9), E("mailbox", x=640, y=1010, open=True, letter=True, number="9", scale=1.6), you(1010, 1020, sc=1.35, facing="left"), zoom=(1.0, 1.1), focus=[760, 700])),
    B("Do not sleep in the back *room*.",
      S(*paper(["DO NOT SLEEP", "IN THE", {"t": "BACK ROOM", "red": True}], size=140), zoom=(1.0, 1.12))),
    B("You sleep in the back *room*.",
      S(*bed(n=False, time="8:14", extra=[you(960, 1010, sc=1.35, shock=True, item="letter", pose="hold", facing="right")]), zoom=(1.0, 1.14), focus=[1050, 640])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("How does he know where you *sleep*?",
      S(*kit(extra=[you(960, 1500, sc=2.7, shock=True, item="letter", pose="hold")]), zoom=(1.0, 1.12), focus=[960, 560])),
    B("You close the curtains. You lock every window. You push a chair against the front *door*.",
      S(E("living_in", night=True, pics=False, view=dict(W_HOME, night=True), wall="#7f9a94"), E("armchair", x=560, y=990, color="#a57f55"), you(860, 1000, sc=1.3, facing="left", pose="hold"), zoom=(1.0, 1.08), focus=[800, 700])),
    B("And that's when you start to notice things *inside* your house.",
      S(*bed(lamp=True, curtains=True, picture=5, extra=[]), zoom=(1.0, 1.1), focus=[700, 500])),
    B("Every night, you close your bedroom *door*.",
      S(*bed(bed=False, lamp=True, extra=[you(560, 1010, sc=1.45, facing="left", pose="hold")]), label="11:00 PM", zoom=(1.0, 1.14), focus=[420, 640])),
    B("Every morning, it's *open*.",
      S(*bed(n=False, sleeper=True, door=1, time="7:00"), label="7:00 AM", zoom=(1.0, 1.14), focus=[420, 640])),
    B("The picture on the wall hangs straight when you go to bed. When you wake up, it's *crooked*.",
      S(E("bedroom_in", night=False, picture=0, animProps=["picture"], anim=[mv("picture", 0, 13, .35, .8)], bed=False), zoom=(1.7, 1.9), focus=[690, 400])),
    B("And in the kitchen, there's a thin crack in the wall that you've never seen *before*.",
      S(E("kitchen_in", crack=.2, animProps=["crack"], anim=[mv("crack", .2, .9)]), zoom=(1.2, 1.4), focus=[1450, 380])),
    B("Somebody is coming into your house. At night. While you *sleep*.",
      S(*bed(sleeper=True, door=1, time="2:41"), overlay="WHO'S INSIDE?", overlayAt=.5, zoom=(1.0, 1.12), focus=[500, 640])),
    B("So you put your phone on the shelf, you point it at the bedroom door, and you press *record*.",
      S(E("living_in", night=True, pics=False, view=dict(W_HOME, night=True), wall="#6a7488"), E("rect", x0=-100, y0=800, w=2200, h=60, color="#6b4f39"), E("item", kind="can_food", x=420, y=800, scale=1.4), E("rect", x0=900, y0=560, w=130, h=240, rx=16, color="#1f2530"), E("rect", x0=914, y0=582, w=102, h=190, color="#5aa0d8"), E("rect", x0=950, y0=660, w=30, h=30, rx=15, color="#ff3b3b"), you(1380, 1420, sc=2.4, facing="left", pose="point"), zoom=(1.0, 1.1), focus=[1050, 640])),
    B("You barely sleep. And in the morning, you watch the video while your coffee gets *cold*.",
      S(*kit(mug=True, extra=[you(820, 1380, sc=2.4, item="phone", pose="hold")]), zoom=(1.0, 1.1), focus=[880, 540])),
    B("One in the morning. Nothing. Two in the morning. *Nothing*.",
      S(E("phone_view", time="2:00 AM"), zoom=(1.0, 1.06))),
    B("Twelve minutes past three. The door *moves*.",
      S(E("phone_view", time="3:12 AM", door=0, animProps=["door"], anim=[mv("door", 0, .5, .3, 1)]), zoom=(1.05, 1.25), focus=[560, 520])),
    B("It opens slowly, all by itself. And there's nobody *there*.",
      S(*bed(door=.95, sleeper=True, time="3:12"), overlay="NOBODY.", overlayAt=.6, zoom=(1.15, 1.45), focus=[340, 600])),
    B("You watch it again. And this time, you turn the volume all the way *up*.",
      S(E("phone_view", time="3:12 AM", door=.95, wave=True), zoom=(1.0, 1.08))),
    B("Knock. Knock. *Knock*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#0c0f16"), E("bigtext", x=520, y=420, text="KNOCK.", size=170, anim=[mv("opacity", 0, 1, 0, .08)]), E("bigtext", x=960, y=640, text="KNOCK.", size=210, anim=[mv("opacity", 0, 1, .3, .38)]), E("bigtext", x=1340, y=880, text="KNOCK.", size=250, color="#f5c842", anim=[mv("opacity", 0, 1, .55, .63)]), zoom=(1.0, 1.08), shake=2)),
    B("It's not coming from the door. It's coming from under the *floor*.",
      S(*bed(awake=True, time="3:12", door=.95), zoom=(1.05, 1.4), focus=[1100, 1000], shake=1)),
    B("The next day, you cross the street to see Dorothy. She's eighty-one, and she knows everything about *everybody*.",
      S(E("sky", sky="day"), E("cloud", x=500, y=170, w=300), E("tree", x=1560, y=880, seed=9, size=1.3), E("home", x=880, y=880, **D_HOME), E("suburb_road", top=870, seed=12), dot(1260, 960, smile=True, facing="left"), you(420, 1010, pose="walk", anim=[mv("x", 260, 620)]), zoom=(1.0, 1.08))),
    B("Walter? she says. Nice man. Quiet man. Until he started with the *holes*.",
      S(E("living_in"), dot(1080, 1500, sc=2.7, facing="left", item="mug", pose="hold"), zoom=(1.0, 1.08), focus=[1000, 560])),
    B("Holes, you ask? More than *one*?",
      S(E("living_in"), you(820, 1500, sc=2.7, shock=True), zoom=(1.0, 1.1), focus=[860, 560])),
    B("She pours you some tea. The people who lived in your house before you, she says, left in the middle of the *night*.",
      S(E("living_in"), E("armchair", x=420, y=990), E("armchair", x=1500, y=990, color="#7a7aa0"), you(430, 1000, sc=1.25, pose="sit"), E("tea_table", x=960, y=1030), dot(1250, 1000, sc=1.15, facing="left", pose="hold", item="mug"), zoom=(1.0, 1.08))),
    B("They left their beds. They left their plates on the table. Nobody on this street ever saw them *again*.",
      S(E("sky", sky="night"), E("stars", seed=17), E("home", x=1000, y=900, scale=1.25, night=True, seed=2, color="#d9c49a", roof="#6b4038", door="#07090e", lit="all"), E("lawn", top=890, night=True), E("footprints", x=1060, y=960, count=8, color="#1a2418"), zoom=(1.0, 1.12), focus=[960, 700])),
    B("And the evening before they left, Walter was standing at their *door*.",
      S(E("sky", sky="dusk"), E("home", x=1150, y=900, scale=1.3, **Y_HOME), E("lawn", top=890, color="#6a7a4a"), walter(900, 1000, sc=1.3), zoom=(1.0, 1.22), focus=[950, 760], tint=["#201020", .2])),
    B("You walk home fast. You don't look at his *house*.",
      S(*street(n=True, extra=[you(900, 1010, pose="run", anim=[mv("x", 500, 1250)])], lita=[1]), zoom=(1.0, 1.06))),
    B("But there's a gap in the fence, right behind your kitchen. And you have to *know*.",
      S(E("sky", sky="night"), E("stars", seed=27), E("moon", x=1180, y=180, r=46), E("plank_fence", x=960, y=940, w=2700, h=420, night=True, gap=62), E("rect", x0=999, y0=530, w=48, h=400, color="#ffc35a", opacity=.55), E("lawn", top=930, night=True), you(640, 1030, sc=1.35, pose="walk", anim=[mv("x", 480, 860)]), zoom=(1.0, 1.1), focus=[960, 740])),
    B("You wait until it's dark. And you put one eye against the *wood*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2a211a"), *[E("rect", x0=-200 + i * 250, y0=-300, w=240, h=1700, color=("#3a2c22" if i % 2 else "#42332a")) for i in range(10)], E("rect", x0=1292, y0=-300, w=20, h=1700, color="#ffc35a", opacity=.9), you(1010, 1540, sc=2.9), zoom=(1.0, 1.12), focus=[1100, 560])),
    B("The boards are gone. There's a light shining down in the hole. And a *ladder*.",
      S(E("sky", sky="night"), E("stars", seed=2), E("lawn", top=700, night=True), E("dig_hole", x=960, y=860, w=430, glow=True, ladder=True), E("fence_gap", gx=960, gw=620), zoom=(1.0, 1.12), focus=[960, 760])),
    B("It's not a pool. It's not a garden. It goes down, and then it *turns*.",
      S(E("cutaway", night=True, dug=.12, walter=False, litW=[1]), zoom=(1.0, 1.25), focus=[800, 640])),
    B("It's a tunnel. And it goes straight under your *house*.",
      S(E("cutaway", night=True, dug=.1, beams=1, arrow=True, animProps=["dug"], anim=[mv("dug", .1, .75, 0, .8)], number="9"), overlay="YOUR HOUSE.", overlayAt=.6, zoom=(1.0, 1.08), focus=[1200, 600])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("There is a tunnel under your bedroom. And your neighbor is inside *it*.",
      S(E("cutaway", night=True, dug=.75, beams=1, walter=True, walterX=1400, number="9", litY=[1]), zoom=(1.0, 1.35), focus=[1400, 700])),
    B("You call your landlord. No answer. You call the homeowners association. They tell you to fill out a *form*.",
      S(*kit(extra=[you(760, 1400, sc=2.4, item="phone", pose="hold", angry=True)]), zoom=(1.08, 1.0), focus=[820, 560])),
    B("So you make a plan. A very bad *plan*.",
      S(*book(["THE PLAN", "Thursday, 10:00", "Walter: store", "40 minutes", {"t": "GO DOWN THERE", "red": True}, "", "Bring:", "flashlight", "phone", "good shoes"]), zoom=(1.0, 1.12), focus=[760, 480])),
    B("Every Thursday at ten, Walter drives to the hardware store. He's gone for forty *minutes*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#8fa3a0"), E("clockface", x=960, y=540, hour=10, minute=0, scale=2.2), label="THURSDAY", zoom=(1.0, 1.1))),
    B("Thursday. Ten o'clock. The truck rolls *away*.",
      S(E("sky", sky="overcast"), E("tree", x=1500, y=880, seed=5, size=1.4), E("home", x=700, y=880, **W_HOME), E("suburb_road", top=870, seed=16), E("pickup", x=900, y=1030, moving=True, anim=[mv("x", 700, 2300, .1, 1, "in")]), zoom=(1.0, 1.04))),
    B("You climb over the *fence*.",
      S(E("sky", sky="overcast"), E("home", x=1450, y=880, scale=.9, **{k: v for k, v in W_HOME.items() if k != "number"}), you(900, 800, sc=1.35, pose="raise", anim=[mv("y", 960, 760, 0, .8)]), E("plank_fence", x=960, y=960, w=2700, h=330, seed=12), E("lawn", top=950, seed=3), zoom=(1.0, 1.08), focus=[960, 700])),
    B("You pull the boards aside. Cold air comes up out of the hole. It smells like wet *stone*.",
      S(*yard(n=False, sky="overcast", hx=900, hole=dict(ladder=True, w=460), homeX=1500, seed=6, extra=[*[E("rect", x0=1230 + i * 22, y0=1000 + i * 12, w=360, h=26, color="#9b7a52") for i in range(3)], you(560, 1010, sc=1.45, shock=True)]), zoom=(1.0, 1.2), focus=[860, 900])),
    B("You count the steps on the ladder. Ten. Fifteen. *Twenty*.",
      S(E("tunnel_wall", seed=4), E("rect", x0=700, y0=-300, w=44, h=1800, color="#c9a36a"), E("rect", x0=1160, y0=-300, w=44, h=1800, color="#c9a36a"), *[E("rect", x0=700, y0=-60 + i * 170, w=500, h=34, color="#b58a54") for i in range(8)], you(952, 860, sc=1.8, pose="raise", anim=[mv("y", 620, 1180)]), zoom=(1.0, 1.08), tint=["#000", .25])),
    B("At the bottom, you turn on your flashlight. And you *freeze*.",
      S(E("tunnel_in", light=.12), you(560, 1010, sc=1.6, shock=True, item="torchlight", pose="point"), zoom=(1.0, 1.06))),
    B("One old man didn't dig this in forty-one *days*.",
      S(E("tunnel_in", light=.55, seed=8), zoom=(1.0, 1.25), focus=[960, 580])),
    B("It's wide. It's black. It's old. And the walls are held up by brand-new wooden *beams*.",
      S(E("tunnel_in", light=1, lamp=True, seed=12, lampX=560), E("sandbags", x=1330, y=1030, count=5), you(760, 1020, sc=1.35), zoom=(1.0, 1.08))),
    B("You start walking. Ten steps. Twenty *steps*.",
      S(E("cutaway", dug=.75, beams=1, bags=True, number="9"), E("person", **dict(YOU, x=900, y=868, scale=.5, pose="walk", anim=[mv("x", 860, 1330)])), zoom=(1.15, 1.3), focus=[1150, 680])),
    B("Then you see that somebody wrote on the beams, in white *chalk*.",
      S(E("tunnel_in", light=.8, signs=["FENCE"], seed=15), you(1240, 1500, sc=2.6, facing="left", item="torchlight", pose="hold"), zoom=(1.0, 1.08), focus=[960, 500])),
    B("Fence. Kitchen. *Hallway*.",
      S(E("tunnel_in", light=.9, signs=["KITCHEN", "HALLWAY"], seed=21), zoom=(1.0, 1.22), focus=[960, 90])),
    B("And on the last one, right above your head. *Bed*.",
      S(E("tunnel_in", light=.7, signs=["BED"], seed=26), you(960, 1080, sc=1.6, shock=True), overlay="YOUR BED.", overlayAt=.6, zoom=(1.0, 1.1), focus=[960, 400])),
    B("There's a map on the wall. It's a drawing of your house, with every room. And there's a thick red circle around the place where you *sleep*.",
      S(E("tunnel_wall"), E("house_plan", x=960, y=580, circle=True), zoom=(1.0, 1.3), focus=[1250, 740])),
    B("Next to it, there's a list of dates. And behind every date, there's a *number*.",
      S(E("tunnel_wall", seed=13), E("note_paper", x=960, y=580, w=900, h=800, size=84, lh=112, tilt=1.5, lines=["NIGHT 8: 2", "NIGHT 17: 3", "NIGHT 26: 5", "NIGHT 35: 9", {"t": "NIGHT 41: 14", "red": True}]), zoom=(1.0, 1.1))),
    B("Two. Three. Five. Nine. Last night, *fourteen*. He underlined it twice.",
      S(E("tunnel_wall", seed=19, color="#3a3430"), E("note_paper", x=960, y=560, w=1100, h=520, size=230, tilt=-1, lines=[{"t": "14", "red": True}]), E("rect", x0=800, y0=690, w=320, h=14, color="#b3261e"), E("rect", x0=815, y0=716, w=290, h=12, color="#b3261e"), zoom=(1.0, 1.2), focus=[960, 600])),
    B("Then, above you, a truck door *slams*.",
      S(*yard(n=False, sky="overcast", hx=430, hole=dict(ladder=True), homeX=700, seed=19, extra=[E("pickup", x=1400, y=1030, scale=1.15, load=True), walter(980, 1020, sc=1.3, facing="left")]), overlay="HE'S BACK.", overlayAt=.3, zoom=(1.0, 1.08), shake=1)),
    B("You turn off the light. You squeeze behind a pile of heavy bags, and you hold your *breath*.",
      S(E("tunnel_in", light=.2, seed=31), you(620, 1030, sc=1.4, pose="crouch", shock=True), E("sandbags", x=660, y=1060, count=8, scale=1.15), zoom=(1.0, 1.12), focus=[700, 800])),
    B("Boots on the ladder. He walks right past *you*.",
      S(E("tunnel_in", light=.35, seed=33), miner(960, 1010, sc=1.55, pose="walk", anim=[mv("x", 300, 1350)]), E("sandbags", x=480, y=1080, count=8, scale=1.3), zoom=(1.0, 1.05))),
    B("He puts his hand flat on the ceiling, like a doctor. And he whispers: Not yet. Please. Not *yet*.",
      S(E("tunnel_in", light=.7, lamp=True, seed=36, lampX=1330), miner(860, 1330, sc=2.2, pose="raise"), zoom=(1.0, 1.1), focus=[900, 500])),
    B("You wait until he's deep inside. Then you climb, you run, and you call the *police*.",
      S(E("sky", sky="overcast"), E("plank_fence", x=960, y=900, w=2700, h=260, seed=22), E("lawn", top=890, seed=8), you(900, 1010, sc=1.45, pose="run", item="phone", anim=[mv("x", 300, 1500)]), zoom=(1.0, 1.06))),
    B("An officer shines his light into the hole for a long time. Sir, he says, did you dig under this person's *house*?",
      S(*yard(hx=1130, hole=dict(ladder=True), homeX=560, seed=25, sky="dusk", extra=[cop(820, 1020, sc=1.4, item="torchdown", pose="hold"), walter(1520, 1020, sc=1.35, facing="left")]), zoom=(1.0, 1.08), focus=[1100, 800])),
    B("Walter doesn't lie. Yes, he *says*.",
      S(E("sky", sky="dusk"), E("home", x=1450, y=900, night=.35, seed=4, color="#9aa38f", roof="#4b4f5c"), E("lawn", top=880, night=.35), walter(900, 1520, sc=2.8), zoom=(1.0, 1.12), focus=[900, 580])),
    B("They put him in the back of the car. And through the glass, he shouts at you. The same words, over and *over*.",
      S(*street(n=True, a=None, b=Y_HOME, xb=1450, extra=[E("police_car", x=720, y=1020, scale=1.35, passenger=dict(WALTER, shout=True))]), zoom=(1.0, 1.25), focus=[620, 800])),
    B("Not the back room! Please! Not *tonight*!",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#1f2530"), E("rect", x0=260, y0=120, w=1400, h=820, rx=60, color="#6d8194"), walter(920, 1500, sc=2.9, shout=True, pose="scared"), E("rect", x0=-300, y0=940, w=2520, h=600, color="#1f2530"), overlay="NOT TONIGHT!", overlayAt=.45, zoom=(1.0, 1.12), shake=2, tint=["#2a3aff", .08])),
    B("That night, for the first time in forty-one days, nobody is *digging*.",
      S(*yard(hx=960, hole=dict(boards=True), homeX=1420, seed=40), label="NIGHT 42", zoom=(1.1, 1.0), focus=[960, 860])),
    B("It's completely quiet. And at three in the morning, your bed starts to *move*.",
      S(E("bedroom_in", night=True, awake=True, time="3:00", picture=8, door=.4, bedX=1000, animProps=["bedX"], anim=[mv("bedX", 1020, 1290, .55, 1, "in")], tilt=1.5), zoom=(1.0, 1.1), focus=[1100, 640], shake=1)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("Your bed is rolling across the floor. All by *itself*.",
      S(E("bedroom_in", night=True, awake=True, time="3:01", picture=14, door=.8, bedX=1290, animProps=["bedX"], anim=[mv("bedX", 1200, 1480)], tilt=3, crack=.3), zoom=(1.05, 1.15), shake=2)),
    B("The glass on your nightstand slides. It falls. It *breaks*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3f4f58"), E("rect", x0=-300, y0=880, w=2520, h=600, color="#54422f"), E("rect", x0=300, y0=520, w=760, h=640, color="#4a3830"), E("rect", x0=260, y0=490, w=840, h=44, rx=8, color="#6b5040"), E("rect", x0=0, y0=0, w=90, h=130, rx=10, color="#cfe6f0", opacity=.9, x=700, y=360, anim=[mv("x", 560, 1120, 0, .45, "in"), mv("y", 360, 900, .45, .7, "in"), mv("rot", 0, 100, .45, .7), mv("opacity", 1, 0, .7, .72)]), *[E("rect", x0=0, y0=0, w=34, h=18, color="#cfe6f0", x=1080 + i * 46, y=930, rot=20 + i * 47, opacity=0, anim=[mv("opacity", 0, 1, .7, .72), mv("y", 850 - (i % 3) * 40, 930 + (i % 2) * 22, .7, .85)]) for i in range(8)], zoom=(1.0, 1.08), shake=2)),
    B("You put one foot down. And the floor isn't *flat* anymore.",
      S(E("bedroom_in", night=True, time="3:02", picture=18, door=0, bedX=1520, nightstand=False, tilt=6, crack=.45), you(900, 1000, sc=1.4, pose="scared"), zoom=(1.08, 1.15), shake=2)),
    B("A crack runs across the wall. It sounds like *thunder*.",
      S(E("bedroom_in", night=True, bed=False, picture=22, tilt=6, crack=.2, animProps=["crack"], anim=[mv("crack", .1, 1, .1, .7)]), zoom=(1.15, 1.3), focus=[1000, 400], shake=5)),
    B("You grab the door. You pull. It won't open. The whole frame is *bent*.",
      S(E("bedroom_in", night=True, bed=False, picture=22, tilt=8, crack=1, door=0), you(640, 960, sc=1.55, facing="left", pose="hold", shock=True), overlay="STUCK.", overlayAt=.5, zoom=(1.12, 1.25), focus=[560, 640], shake=3)),
    B("And then you understand. Nobody was ever opening your door at *night*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#141a26"), you(960, 1520, sc=2.9, shock=True), zoom=(1.0, 1.15), focus=[960, 600], shake=2)),
    B("Your house was leaning. A little more, every single *night*.",
      S(E("sky", sky="night"), E("stars", seed=33), E("home", x=960, y=920, scale=1.3, night=True, tilt=7, crack=True, seed=2, color="#d9c49a", roof="#6b4038", door="#2f5a6e"), E("lawn", top=890, night=True), zoom=(1.0, 1.1), focus=[960, 700], shake=1)),
    B("The door. The crooked picture. The crack in the kitchen. And Walter's numbers? He was measuring how far your floor had *dropped*.",
      S(E("tunnel_wall", seed=13), E("note_paper", x=560, y=600, w=620, h=620, size=62, lh=92, tilt=-4, lines=["NIGHT 26: 5", "NIGHT 35: 9", {"t": "NIGHT 41: 14", "red": True}]), E("house_plan", x=1330, y=580, scale=.72, circle=True), zoom=(1.0, 1.08))),
    B("Then something smashes your window. A crowbar. And then a *hand*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#3f4f58"), E("window_closeup", x=960, y=600, wall="#3f4f58", sky="#16203a"), miner(1130, 1420, sc=2.4, facing="left", item="crowbar", pose="raise", anim=[mv("y", 1700, 1400, 0, .4, "out")]), E("rect", x0=300, y0=940, w=1320, h=700, color="#3f4f58"), overlay="CRASH.", overlayAt=.15, zoom=(1.0, 1.1), shake=4)),
    B("It's Walter. Give me your hand, he shouts! *Now*!",
      S(E("sky", sky="night"), E("stars", seed=12), E("home", x=1450, y=900, night=True, tilt=8, scale=1.2, seed=2, color="#d9c49a", roof="#6b4038", crack=True), E("lawn", top=880, night=True), miner(860, 1500, sc=2.7, pose="point", shout=True), zoom=(1.0, 1.1), focus=[900, 560], shake=3)),
    B("You jump. And behind you, the whole back room *drops*.",
      S(E("sky", sky="night"), E("stars", seed=36), E("sink_pit", x=1300, y=930, w=1000), E("home", x=1300, y=900, night=True, scale=1.15, seed=2, color="#d9c49a", roof="#6b4038", crack=True, anim=[mv("y", 900, 1180, .25, .9, "in"), mv("rot", 7, 17, .25, .9, "in")]), E("lawn", top=960, night=True), E("dustcloud", x=1300, y=960, size=1.4, opacity=0, anim=[mv("opacity", 0, 1, .4, .8)]), you(560, 1020, sc=1.3, pose="run", facing="left", anim=[mv("x", 800, 420)]), zoom=(1.0, 1.06), shake=6)),
    B("Not slowly. All at once. Your bed, your lamp, your walls. Straight down into the *dark*.",
      S(E("cutaway", night=True, cavity=True, dug=.75, beams=.35, collapse=0, animProps=["collapse"], anim=[mv("collapse", 0, 1, .15, .6, "in")]), E("dustcloud", x=1420, y=640, size=1.1, opacity=0, anim=[mv("opacity", 0, 1, .4, .8)]), zoom=(1.0, 1.15), focus=[1350, 560], shake=4)),
    B("Then it's quiet. Just dust. And you, sitting on the wet grass, next to the man you sent to the police *station*.",
      S(E("sky", sky="night"), E("stars", seed=41), E("moon", x=1150, y=180, r=50), E("home", x=1450, y=1010, night=True, tilt=15, seed=2, color="#d9c49a", roof="#6b4038", crack=True), E("lawn", top=910, night=True), E("dustcloud", x=1450, y=940, size=.9), you(560, 1030, sc=1.4, pose="sit"), miner(820, 1030, sc=1.4, pose="sit"), zoom=(1.0, 1.1), focus=[760, 800])),
    B("They let me go at midnight, he says. I promised them I would wait until morning. He shakes his head. I *lied*.",
      S(E("sky", sky="night"), E("stars", seed=44), E("plank_fence", x=960, y=900, w=2700, h=260, night=True), E("lawn", top=890, night=True), miner(960, 1500, sc=2.8), zoom=(1.0, 1.1), focus=[960, 580])),
    B("And then he tells you *everything*. A hundred years ago, there was a coal mine under this whole street. His grandfather worked down there.",
      S(E("tunnel_in", light=.6, lamp=True, seed=44, lampX=500), P(700, 1010, 1.3, hat="cap", tunic="#5a5248", belt="#3a342c", legs="#3a342c", capColor="#3a342c", beard=True, item="lantern", pose="hold"), P(1240, 1010, 1.3, hat="cap", tunic="#6a5a48", belt="#3a342c", legs="#3a342c", capColor="#4a4034", item="shovel", pose="dig", facing="left"), label="100 YEARS AGO", zoom=(1.0, 1.08), tint=["#6a4a20", .22])),
    B("The company closed it. The maps got lost. And nobody told the people who built houses on *top*.",
      S(E("cutaway", cavity=True, dug=1, shaft=False), zoom=(1.0, 1.12), focus=[1200, 640])),
    B("Nobody even asked why it was called Hollow *Lane*.",
      S(E("sky", sky="sunset"), E("home", x=1480, y=900, **D_HOME), E("suburb_road", top=880, seed=30), E("rect", x0=690, y0=300, w=24, h=720, color="#4a4f5c"), E("rect", x0=430, y0=260, w=560, h=150, rx=14, color="#2f6a4a"), E("bigtext", x=710, y=366, text="HOLLOW LANE", size=88, stroke=0), zoom=(1.0, 1.22), focus=[710, 440])),
    B("Walter found the old map when he worked for the county. He showed it to everybody. And everybody *laughed*.",
      S(E("living_in", pics=False, view=D_HOME, wall="#a9a58f"), walter(520, 1010, sc=1.35, item="scroll", pose="hold"), P(1120, 1010, 1.25, tunic="#3a4a6a", belt="#2a3650", legs="#2a2a30", smile=True, facing="left"), P(1340, 1010, 1.2, dress=True, tunic="#a5523e", longHair=True, smile=True, facing="left", hair="#6a4a2a"), P(1560, 1010, 1.3, tunic="#5a5a62", belt="#4a4a52", legs="#2a2a30", smile=True, facing="left", hair="#2a2018", beard=True), zoom=(1.0, 1.06))),
    B("So he dug down to the old tunnel, all alone, to hold up your *house*.",
      S(E("cutaway", night=True, cavity=True, dug=.75, beams=1, fill=.2, bags=True, walter=dict(pose="raise"), walterX=1380), zoom=(1.0, 1.35), focus=[1380, 680])),
    B("The heavy bags were full of sand. The beams were for your *floor*.",
      S(E("tunnel_in", light=1, lamp=True, seed=48, lampX=960), E("sandbags", x=480, y=1040, count=7), E("beams", x=1420, y=1040, scale=.9), zoom=(1.0, 1.1), focus=[960, 700])),
    B("And the dirt? Every night, he pushed it into the empty space under your bed. That's why there was never a *pile*.",
      S(E("cutaway", night=True, cavity=True, dug=.75, beams=1, fill=.05, animProps=["fill"], anim=[mv("fill", .05, .85)], walter=dict(pose="dig", item="shovel"), walterX=1120, labels=[{"t": "THE DIRT", "x": 1420, "y": 700, "color": "#f5c842"}]), zoom=(1.05, 1.2), focus=[1300, 640])),
    B("The knocking was him, testing the rock. And he worked at three in the morning because you can only hear the ground when everybody's *asleep*.",
      S(*yard(hx=1480, hole=dict(glow=True), homeX=1100, seed=47, extra=[miner(760, 1040, sc=1.5, pose="lie")]), label="3:00 AM", zoom=(1.0, 1.16), focus=[800, 940])),
    B("The family before you? He told them the truth. And they *believed* him.",
      S(E("sky", sky="night"), E("stars", seed=52), E("home", x=500, y=880, night=True, lit="all", seed=2, color="#d9c49a", roof="#6b4038"), E("suburb_road", top=870, night=True, seed=33), P(980, 1010, 1.2, tunic="#7a5a8a", belt="#6a4a7a", legs="#2a2a30", pose="run", item="bundle"), P(1180, 1010, 1.15, dress=True, tunic="#4f8a7a", longHair=True, pose="run"), E("pickup", x=1560, y=1050, night=True, color="#a5423a"), zoom=(1.0, 1.06))),
    B("I wrote you six letters, he says. And you remember them. White envelopes, no name. You thought they were *ads*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#4a3d32"), E("envelopes", x=960, y=580, scale=1.25, n=6), overlay="SIX LETTERS.", overlayAt=.1, zoom=(1.0, 1.12))),
    B("The city closes your house. They promise to check the rest of the street. In nine *months*.",
      S(E("sky", sky="overcast"), E("home", x=960, y=1000, tilt=12, crack=True, scale=1.1, **Y_HOME), E("suburb_road", top=890, seed=36), *[E("rect", x0=-200 + i * 120, y0=880, w=60, h=26, color="#f5c842") for i in range(20)], *[E("rect", x0=-140 + i * 120, y0=880, w=60, h=26, color="#1d1f24") for i in range(20)], E("yard_sign", x=420, y=1010, text="CLOSED", scale=1.4), cop(1560, 1010, sc=1.3, facing="left"), zoom=(1.0, 1.08))),
    B("Nine months. And there are eleven more houses on Hollow *Lane*.",
      S(E("sky", sky="dusk"), *[E("home", x=130 + i * 420, y=820, scale=.6, seed=20 + i, night=.25, lit=[i % 2]) for i in range(5)], E("suburb_road", top=812, night=.25, seed=38), zoom=(1.15, 1.15), pan=[[110, 0], [-110, 0]], overlay="11 MORE HOUSES.", overlayAt=.45)),
    B("So now it's three in the morning again. Shovel. Dirt. Shovel. Dirt. But tonight, there are *two* shovels.",
      S(*yard(hx=960, hole=dict(glow=True), homeX=1450, seed=55, extra=[miner(700, 1010, sc=1.45, pose="dig", item="shovel"), you(1230, 1010, sc=1.45, pose="dig", item="shovel", facing="left", hat="headlamp", capColor="#3f6fa0")]), label="3:00 AM", zoom=(1.0, 1.14), focus=[960, 800])),
    B("And across the street, your new neighbor is standing behind his dark window. He's holding a *notebook*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#2a3040"), E("window_closeup", x=960, y=600, wall="#2a3040", sky="#0e1420"), newguy(960, 1430, sc=2.5, item="notepad", pose="hold", shock=True), E("rect", x0=300, y0=954, w=1320, h=700, color="#2a3040"), E("rect", x0=946, y0=180, w=16, h=760, color="#2b2b2b", opacity=.0), zoom=(1.0, 1.14), focus=[960, 560], tint=["#0a1030", .15])),
    B("You wave at him. He closes the *curtains*.",
      S(E("sky", sky="night"), E("stars", seed=58), E("home", x=1330, y=880, night=True, seed=9, color="#b9c8cf", roof="#6b4038", door="#7a5a3a", number="10"), E("suburb_road", top=870, night=True, seed=40), you(560, 1500, sc=2.6, pose="raise", smile=True, hat="headlamp", capColor="#3f6fa0"), zoom=(1.0, 1.08))),
    B("So tomorrow, you'll write him a letter. And you really hope he *reads* it.",
      S(E("sky", sky="dawn"), E("home", x=1350, y=900, **N_HOME), E("suburb_road", top=880, seed=42), E("mailbox", x=860, y=1010, open=True, number="10", scale=1.6), you(480, 1020, sc=1.4, item="letter", pose="hold"), zoom=(1.0, 1.14), focus=[800, 720])),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*street(sky="sunset", extra=[you(860, 1010, sc=1.2, smile=True), walter(1060, 1010, sc=1.2, facing="left", smile=True)], b=D_HOME, seed=1), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "My Neighbor Has Been Digging Every Night for 41 Days | The Neighbor",
    "description": "Your neighbor digs in his backyard every night at exactly 3:00 AM. Forty-one nights in a row. But there's no pile of dirt. Then a note shows up in your mailbox: do not sleep in the back room. And you sleep in the back room. An animated mystery story with a twist you won't see coming.\n\nWould YOU have climbed down that ladder? Tell me in the comments 👇\n\n0:00 Forty-one nights\n2:07 Knock. Knock. Knock.\n4:06 Down the ladder\n6:20 The back room\n\nThe Neighbor: strange people next door, and the truth behind their habits. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["the neighbor", "creepy neighbor story", "strange neighbor", "animated mystery story", "animated story", "what would you do", "storytime animated", "mystery story with twist", "suspense story", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 0, "t": 0.6, "text": "WHAT'S HE HIDING?",
              "scene": S(E("sky", sky=["#1c3a6a", "#4a78b0"]), E("stars", seed=5), E("home", x=560, y=590, scale=.85, seed=4, color="#9aa38f", roof="#4b4f5c", night=.3, lit=[1, 2]),
                         E("lawn", top=580, color="#7fa65a", night=.25), E("dig_hole", x=1450, y=900, w=620, glow=True),
                         miner(1180, 960, sc=2.6, pose="dig", item="shovel", tunic="#8aa050", belt="#74883f", capColor="#d9483a"), zoom=(1.0, 1.0), vignette=.1)},
}

ep = {"episode": 3, "title": "The Man Who Digs at Night",
      "series": {"name": "THE NEIGHBOR", "label": "41 NIGHTS", "file": "Story_003_The_Man_Who_Digs_at_Night",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "THE NEIGHBOR"},
      "youtube": youtube,
      "summary": "Fiction. Walter Boone (7 Hollow Lane) digs in his yard every night at 3 AM for 41 nights; no dirt pile; a note says DO NOT SLEEP IN THE BACK ROOM. Your doors open by themselves, a crack appears, knocking under the floor. You find an old tunnel with new beams under your bed and have him taken away. That night the house collapses; Walter pulls you out. Twist: old coal mine under the street, he was holding up your house, the dirt went under your bed, his six letters looked like ads. Ending: you dig with him, and a new neighbour watches you with a notebook.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
