"""Story 011 — The Neighbor: "The Man in the Truck". Fiction. Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/003 + 007) ----------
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
PJ = dict(tunic="#9fb0c8", belt="#8a9ab2", legs="#7f8fa8", hair="#4a3324")          # you in pajamas
GUS = dict(tunic="#8a3a32", belt="#6a2a24", legs="#3a3d48", hair="#cfcfca", beard=True, beardColor="#bdbdb8")
GUS_PJ = dict(GUS, tunic="#c9c2b0", belt="#b0a898", legs="#8a8478")
GUS_YOUNG = dict(GUS, hair="#3a2a20", beardColor="#3a2a20")
ROSA = dict(dress=True, tunic="#e3b93a", longHair=True, hair="#2a1a14", skin="#e8c4a0")
BELL = dict(dress=True, tunic="#8a6aa5", hair="#e6e2dc", glasses=True, skin="#f1d9c6")
REYES = dict(tunic="#2c3a5c", belt="#141a2a", legs="#1c2438", hat="police", hair="#1a1410", skin="#c99a72")
DOC = dict(tunic="#f4f4f0", belt="#dcdcd6", legs="#3a4a5a", hair="#2a1a14", longHair=True, skin="#8a5a3a")
DAD9 = dict(tunic="#5a7a5a", belt="#4a6a4a", legs="#2a3040", hair="#1a1410", skin="#c99a72")
MOM9 = dict(dress=True, tunic="#a5524a", longHair=True, hair="#5a3a24")
def P(x, y=1010, sc=1.2, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1010, sc=1.2, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
you, pj, gus, guspj, gusy, rosa, bell, reyes, doc, dad9, mom9 = map(_c, (YOU, PJ, GUS, GUS_PJ, GUS_YOUNG, ROSA, BELL, REYES, DOC, DAD9, MOM9))
Y_HOME = dict(seed=2, color="#9fb8cf", roof="#4b4f5c", door="#2f5a6e", number="14")    # your house
G_HOME = dict(seed=17, color="#c9d6c0", roof="#5a5148", door="#7a5a3a", number="17")   # Gus
B_HOME = dict(seed=11, color="#e0c9a0", roof="#6b4038", door="#a5423a", number="12")   # Mrs. Bell
N_HOME = dict(seed=5, color="#d9b8b0", roof="#3f5a50", door="#5b7a4a", number="9")     # the new family
TRUCK = "#4f6b45"
SEPIA = ["#704214", .38]

def truck(x=1250, y=1040, sc=.85, n=True, facing="left", **kw): return E("pickup", x=x, y=y, scale=sc, night=n, color=TRUCK, facing=facing, **kw)
def street(n=True, a=Y_HOME, b=G_HOME, xa=470, xb=1450, lita=None, litb=None, parked=True, extra=(), sky=None, seed=3, tree=True, porch=False, lamp=False):
    """Alder Street: your house (left), Gus's house 17 (right), the green pickup in his driveway facing your house"""
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els += [E("stars", seed=seed), E("moon", x=760, y=140, r=40)]
    else: els.append(E("cloud", x=300 + seed * 140, y=170, w=320))
    if tree: els.append(E("tree", x=960, y=880, seed=seed, size=1.2))
    if a: els.append(E("home", x=xa, y=880, night=n, lit=lita, **a))
    if b: els.append(E("home", x=xb, y=880, night=n, lit=litb, porch=porch, **b))
    els.append(E("suburb_road", top=870, night=n, seed=seed))
    if lamp: els.append(E("lamppost", x=1000, y=990, lit=True))
    if b and parked: els.append(truck(xb - 120, 1060, .8, n))
    return els + list(extra)
def cab(n=True, sky=None, seed=4, extra=(), **kw):
    """big close-up of the truck front with Gus behind the windshield"""
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els.append(E("stars", seed=seed))
    els += [E("home", x=1700, y=700, scale=.9, night=n, **G_HOME), E("lawn", top=1000, night=n, seed=seed)]
    d = kw.pop("driver", GUS)
    return els + [E("truck_cab", night=n, driver=d, **kw)] + list(extra)
def pond(n=True, extra=(), sky=None, seed=9, **kw):
    els = [E("sky", sky=sky or ("night" if n else "day"))]
    if n: els += [E("stars", seed=seed), E("moon", x=640, y=150, r=46)]
    else: els.append(E("cloud", x=600, y=180, w=360))
    return els + [E("pond", night=n, seed=seed, **kw)] + list(extra)
def door(n=True, extra=(), **kw): return [E("door_in", night=n, **kw)] + list(extra)
def prints(extra=(), **kw): return [E("floor_prints", **kw)] + list(extra)
def cam(**kw): return [E("cam_feed", **kw)]
def bed(n=True, extra=(), **kw): return [E("bedroom_in", night=n, picture=kw.pop("picture", 0), **kw)] + list(extra)
def kit(n=False, extra=(), **kw): return [E("kitchen_in", night=n, **kw)] + list(extra)
def paper(lines, bg="#4a3d32", **kw): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), E("note_paper", x=960, y=560, lines=lines, **kw)]
def book(lines): return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#5a4636"), E("notebook", x=960, y=560, scale=1.35, lines=lines)]
def clock(h, m=0, h2=None, bg="#1a2233"):
    el = E("clockface", x=960, y=530, hour=h, minute=m, scale=2.3)
    if h2 is not None: el["animProps"] = ["hour"]; el["anim"] = [mv("hour", h, h2, .2, .85)]
    return [E("rect", x0=-300, y0=-300, w=2520, h=1700, color=bg), el]
def living(n=False, extra=(), **kw): return [E("living_in", night=n, **kw)] + list(extra)
NB = dict(dir=1)  # prints toward the door (right)

# ===================== CHAPTER 1 =====================
P1 = [
    B("Every night at ten, your neighbor gets into his truck. And he doesn't *drive*.",
      S(*cab(lamp=False, thermos=True), label="10:00 PM", zoom=(1.18, 1.0), focus=[960, 420])),
    B("Engine off. Lights off. He just sits there, staring at your *house*.",
      S(*street(lita=[0], extra=[]), overlay="ENGINE OFF.", overlayAt=.25, zoom=(1.0, 1.14), focus=[1300, 760])),
    B("Until six in the *morning*.",
      S(*clock(10, 0, 18), label="6:00 AM", zoom=(1.0, 1.12))),
    B("Two months ago, you moved into fourteen Alder Street. New job. New town. A small blue house on a quiet *road*.",
      S(*street(n=False, b=None, xa=1250, parked=False, extra=[E("van", x=420, y=1050), you(860, 1010, pose="walk", item="bundle", anim=[mv("x", 700, 1000)])]), label="14 ALDER STREET", zoom=(1.0, 1.08))),
    B("The road ends at Miller's Pond. Deep. Cold. Fenced off, with a sign that says no *swimming*.",
      S(*pond(n=False, gate=0), zoom=(1.0, 1.12), focus=[600, 700])),
    B("Your neighbor across the street is Gus Navarro. He's about sixty-five, he has a bad leg, and he drives an old green *pickup*.",
      S(E("sky", sky="overcast"), E("home", x=1350, y=900, **G_HOME), E("lawn", top=880), truck(1500, 1060, .75, n=False), gus(640, 1520, sc=2.8), zoom=(1.0, 1.08), focus=[640, 560])),
    B("In the daytime, his house is dead quiet. You never see him *awake*.",
      S(*street(n=False, a=None, xb=1000, parked=True, seed=6, tree=False), overlay="NEVER AWAKE.", overlayAt=.5, zoom=(1.0, 1.16), focus=[1000, 700])),
    B("But at ten every night, his front door opens. Gus limps out with a thermos and a *notebook*.",
      S(*street(a=None, xb=1250, porch=True, litb=[0], parked=False, seed=7, extra=[truck(1650, 1060, .8), gus(1180, 1000, sc=1.2, pose="walk", item="notepad", anim=[mv("x", 1180, 1430)])]), label="10:00 PM", zoom=(1.0, 1.06))),
    B("He climbs into the truck and turns it, so the windshield points straight at your front *door*.",
      S(*street(seed=8, extra=[]), zoom=(1.0, 1.1), focus=[1100, 820], pan=[[60, 0], [-40, 0]])),
    B("And he waits. All night *long*.",
      S(*cab(seed=9, thermos=True), zoom=(1.05, 1.25), focus=[1060, 420])),
    B("At midnight, you peek through your curtains. He's still *there*.",
      S(*bed(lamp=False, bed=False, extra=[pj(1300, 1480, sc=2.6, facing="right")]), label="12:00 AM", zoom=(1.0, 1.1), focus=[1400, 520])),
    B("At three, a tiny flashlight clicks on in the cab. He's writing something *down*.",
      S(*cab(seed=10, lamp=True, notebook=True, thermos=True), label="3:00 AM", zoom=(1.1, 1.3), focus=[1150, 440])),
    B("Maybe he can't sleep, you tell yourself. Maybe he just likes his *truck*.",
      S(*kit(n=True, mug=True, extra=[pj(700, 1010, sc=1.25, facing="right", item="mug", pose="hold")]), zoom=(1.0, 1.08))),
    B("Then the strange things start inside your *house*.",
      S(*door(n=True, chain="loose", open=0), zoom=(1.2, 1.0), focus=[920, 520], vignette=.5)),
    B("In the morning, your front door is unlocked. You always lock it. *Always*.",
      S(*door(n=False, chain="loose", open=.12), overlay="UNLOCKED.", overlayAt=.4, zoom=(1.0, 1.12), focus=[1000, 520])),
    B("There's grass on the hallway floor. Wet grass. And *mud*.",
      S(*prints(flour=False, mud=True, prints=6), zoom=(1.0, 1.1))),
    B("Someone has been *inside*.",
      S(*cam(open=0, time="", rec=False), overlay="SOMEONE?", overlayAt=.3, zoom=(1.0, 1.08))),
    B("One morning, Gus is waiting by your mailbox. He looks tired. Can we talk, he asks. It's *important*.",
      S(*street(n=False, a=Y_HOME, b=None, xa=1350, parked=False, seed=11, extra=[E("mailbox", x=860, y=1010, number="14"), gus(1040, 1010, facing="left")]), zoom=(1.0, 1.08))),
    B("You say you're late for work. And you walk right *past* him.",
      S(*street(n=False, a=None, b=G_HOME, xb=1500, parked=True, seed=12, extra=[you(500, 1010, pose="walk", anim=[mv("x", 900, 200)], facing="left"), gus(1000, 1010, facing="left", pose="point")]), zoom=(1.0, 1.06))),
    B("That evening, there's a note in your *mailbox*.",
      S(E("sky", sky="dusk"), E("lawn", top=1100), E("mailbox", x=960, y=1300, scale=2.3, open=True, letter=True, number="14"), zoom=(1.0, 1.12), focus=[880, 600])),
    B("Big, shaky letters. I see you at night. Please lock your *door*.",
      S(*paper(["I SEE YOU", "AT NIGHT.", {"t": "PLEASE LOCK YOUR DOOR.", "red": True}], size=96, tilt=-3), zoom=(1.0, 1.1))),
    B("Your hands go *cold*.",
      S(*kit(n=True, extra=[pj(960, 1520, sc=2.8, shock=True, item="letter", pose="hold")]), zoom=(1.0, 1.12), focus=[960, 540])),
    B("How long has he been *watching*?",
      S(*cab(seed=15, thermos=True), zoom=(1.2, 1.45), focus=[1060, 360], vignette=.5)),
    B("You march across the street and bang on his window. Stay away from my house, you say, or I call the *police*.",
      S(*street(a=None, xb=1700, parked=False, seed=13, extra=[truck(1060, 1060, .9), you(560, 1010, sc=1.25, angry=True, shout=True, pose="point")]), zoom=(1.0, 1.08))),
    B("Gus rolls down the window. He doesn't look angry. He looks *scared*.",
      S(*cab(seed=14, thermos=True, driver=dict(GUS, shock=True)), zoom=(1.1, 1.3), focus=[1060, 400])),
    B("Just lock the door, he says. And put the chain on. *Please*.",
      S(*door(n=True, chain="on"), zoom=(1.0, 1.2), focus=[1150, 450])),
    B("So that night, you lock it. You slide the chain on. You even jam a chair under the door *handle*.",
      S(*door(n=True, chain="on", chair=0), label="11:00 PM", zoom=(1.0, 1.08))),
    B("In the morning, the chair has been pushed *away*.",
      S(*door(n=False, chain="on", chair=1), zoom=(1.0, 1.1), focus=[1400, 700])),
    B("The chain is hanging *loose*.",
      S(*door(n=False, chain="loose", chair=1), zoom=(1.2, 1.5), focus=[1190, 500])),
    B("And your front door is standing wide *open*.",
      S(*door(n=False, chain="loose", chair=1, open=1, outside="street"), overlay="OPEN.", overlayAt=.45, zoom=(1.0, 1.14), focus=[920, 520])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("Somebody opened your front door. From the *inside*.",
      S(*door(n=False, chain="loose", open=1, outside="street", chair=1), overlay="FROM INSIDE.", overlayAt=.3, zoom=(1.14, 1.0), focus=[920, 520])),
    B("You check every room. Every window is locked. The back door is locked. Nothing is *missing*.",
      S(*bed(n=False, lamp=True, bed=True, extra=[you(700, 1010, sc=1.25, pose="point")]), zoom=(1.0, 1.06))),
    B("So how did they get *in*?",
      S(*cam(open=0, time="", rec=False), zoom=(1.0, 1.1), vignette=.4)),
    B("You call the police. Officer Reyes walks through your house and writes it all *down*.",
      S(*street(n=False, a=Y_HOME, b=None, xa=1250, parked=False, seed=15, extra=[E("police_car", x=420, y=1060), reyes(880, 1010, item="notepad", pose="hold", facing="right")]), zoom=(1.0, 1.08))),
    B("You point at the green truck. That man sits there all night, you say. Watching *me*.",
      S(*street(n=False, a=None, xb=1650, parked=True, seed=16, extra=[you(420, 1010, pose="point"), reyes(620, 1010, facing="right")]), zoom=(1.0, 1.06))),
    B("Reyes talks to Gus for ten minutes. Then he walks back and shrugs. His own truck. His own driveway. That's not a *crime*.",
      S(E("sky", sky="day"), E("home", x=1450, y=900, **G_HOME), E("lawn", top=880), reyes(760, 1520, sc=2.8), zoom=(1.0, 1.08), focus=[760, 560])),
    B("Reyes drives away. In his truck, Gus slowly shakes his *head*.",
      S(*cab(seed=19, n=False, thermos=True), zoom=(1.0, 1.15), focus=[1060, 420])),
    B("And you're sure you locked the door, he asks. You're *sure*?",
      S(E("sky", sky="day"), E("home", x=520, y=900, **Y_HOME), E("lawn", top=880), reyes(1240, 1520, sc=2.8, facing="left"), zoom=(1.0, 1.1), focus=[1240, 560])),
    B("You are sure. You are *so* sure.",
      S(E("sky", sky="day"), E("home", x=1450, y=900, **Y_HOME), E("lawn", top=880), you(700, 1520, sc=2.8, angry=True), zoom=(1.0, 1.1), focus=[700, 560])),
    B("That afternoon, you knock at number twelve. Mrs. Bell has lived on Alder Street for fifty *years*.",
      S(*street(n=False, a=B_HOME, b=None, xa=1100, parked=False, seed=17, extra=[bell(800, 1010, facing="right", smile=True), you(1560, 1010, facing="left")]), zoom=(1.0, 1.06))),
    B("Gus? Sweet man, she says. He moved in last spring. He brought me soup when I had the *flu*.",
      S(*living(view=B_HOME, extra=[bell(1080, 1500, sc=2.7, facing="left", smile=True)]), zoom=(1.0, 1.08), focus=[1000, 560])),
    B("Did he ever have a wife, you ask. Mrs. Bell stops *smiling*.",
      S(*living(view=B_HOME, extra=[E("armchair", x=420, y=990), you(430, 1000, sc=1.25, pose="sit"), E("tea_table", x=960, y=1030), bell(1260, 1000, sc=1.2, facing="left")]), zoom=(1.0, 1.1), focus=[1100, 700])),
    B("Rosa, she says. He doesn't talk about *her*.",
      S(*living(view=B_HOME, extra=[bell(880, 1500, sc=2.7, facing="right")]), overlay="ROSA.", overlayAt=.3, zoom=(1.0, 1.12), focus=[900, 560])),
    B("So you make a plan. You buy a tiny camera with night vision, and you hide it on the stairs, aimed at the front *door*.",
      S(*cam(open=0, time="TEST", rec=True), zoom=(1.0, 1.06))),
    B("A tiny red light blinks. Recording. All *night*.",
      S(*cam(open=0, time="9:58 PM", rec=True), zoom=(1.1, 1.3), focus=[300, 200])),
    B("Then you pour a thin line of flour across the floor in front of the door. If anyone walks through, they leave *footprints*.",
      S(*prints(prints=0, extra=[]), zoom=(1.0, 1.1))),
    B("Ten PM. Gus limps out with his thermos and sits down in his *truck*.",
      S(*street(seed=18, porch=True, extra=[]), label="10:00 PM", zoom=(1.0, 1.1), focus=[1300, 820])),
    B("You lock the door. Chain on. Chair under the *handle*.",
      S(*door(n=True, chain="on", chair=0), zoom=(1.08, 1.0))),
    B("You lie in bed and listen. The house creaks. A car goes by. Then *nothing*.",
      S(*bed(lamp=False, sleeper=False, awake=True, time="11:48"), zoom=(1.0, 1.12), focus=[1100, 700])),
    B("You fall *asleep*.",
      S(*bed(lamp=False, sleeper=True, time="12:31"), zoom=(1.08, 1.2), focus=[1000, 760], vignette=.5)),
    B("Six AM. You run down the *stairs*.",
      S(*cam(open=0, time="6:00 AM", rec=False, fig=dict(PJ, x=300, y=900, s=1.6, pose="run", facing="right")), zoom=(1.0, 1.06))),
    B("The door is open *again*.",
      S(*door(n=False, chain="loose", chair=1, open=1, outside="street"), overlay="AGAIN.", overlayAt=.3, zoom=(1.0, 1.15), focus=[920, 520])),
    B("And there are footprints in the *flour*.",
      S(*prints(prints=6, reveal=0, animProps=["reveal"], anim=[mv("reveal", 0, 1, .1, .8)]), zoom=(1.0, 1.08))),
    B("Bare feet. They don't come in from the porch. They come from the stairs, and walk out the *door*.",
      S(*prints(prints=6), zoom=(1.12, 1.0), focus=[1500, 520])),
    B("With shaking hands, you open the camera app. Two fourteen AM. Something moves on the *stairs*.",
      S(*cam(open=0, time="2:14 AM", fig=dict(PJ, x=300, y=730, s=1.3, pose="sleepwalk", facing="right")), zoom=(1.0, 1.08))),
    B("Somebody comes down. Slow. Barefoot. In the *dark*.",
      S(*cam(open=0, time="2:15 AM", fig=dict(PJ, x=560, y=900, s=1.5, pose="sleepwalk", facing="right", anim=[mv("x", 480, 640)])), zoom=(1.0, 1.1), focus=[600, 600])),
    B("They push the chair away. They slide off the chain. They open the *door*.",
      S(*cam(open=1, time="2:16 AM", truck="there", fig=dict(PJ, x=980, y=780, s=1.05, pose="sleepwalk", facing="right")), zoom=(1.0, 1.1), focus=[960, 560])),
    B("Then, in the doorway, they turn around, and stare straight into the *camera*.",
      S(*cam(open=1, time="2:16 AM", truck="there", fig=dict(PJ, x=960, y=1700, s=4.2, facing="left")), zoom=(1.0, 1.08), focus=[960, 420])),
    B("It's *you*.",
      S(*cam(open=1, time="2:16 AM", truck="there", fig=dict(PJ, x=980, y=1900, s=5.2, facing="left")), overlay="IT'S YOU.", overlayAt=.3, zoom=(1.0, 1.06), focus=[980, 380])),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("Every night, you have been walking out of your house. And you never woke up *once*.",
      S(*cam(open=1, time="2:16 AM", truck="there", fig=dict(PJ, x=960, y=790, s=1.0, pose="sleepwalk", facing="right")), overlay="EVERY NIGHT.", overlayAt=.35, zoom=(1.14, 1.0), focus=[960, 560])),
    B("In the video, your eyes are open. But nobody is *home*.",
      S(E("sky", sky="night"), E("stars", seed=21), E("home", x=1400, y=900, night=True, **Y_HOME), E("lawn", top=880, night=True), pj(760, 1520, sc=2.8, pose="sleepwalk"), zoom=(1.0, 1.12), focus=[760, 560], tint=["#3aff7a", .1])),
    B("You walk off the porch and straight down the middle of Alder *Street*.",
      S(*street(seed=22, lita=[], extra=[pj(700, 1090, sc=1.15, pose="sleepwalk", anim=[mv("x", 520, 900)])]), label="2:17 AM", zoom=(1.0, 1.06))),
    B("And across the street, the truck door *opens*.",
      S(*cab(seed=23, driver=None, doorOpen=True, thermos=True), zoom=(1.0, 1.15), focus=[1500, 600])),
    B("Gus climbs out and limps after you. Twenty steps behind. Flashlight off. He never touches *you*.",
      S(*street(seed=24, a=None, b=None, parked=False, extra=[E("home", x=1650, y=880, night=True, **B_HOME), pj(1300, 1090, sc=1.1, pose="sleepwalk", anim=[mv("x", 1150, 1500)]), gus(500, 1090, sc=1.1, pose="walk", item="torchdown", anim=[mv("x", 350, 700)])]), zoom=(1.0, 1.06))),
    B("Twenty minutes later, you walk back in, shut the door, and go up to bed. Gus waits until you're inside. Then he goes back to his *truck*.",
      S(*cam(open=.3, time="2:52 AM", truck="there", fig=dict(PJ, x=500, y=900, s=1.5, pose="sleepwalk", facing="left")), zoom=(1.0, 1.08))),
    B("That evening, before ten, you knock on *his* door.",
      S(*street(seed=25, a=None, xb=1100, parked=False, porch=True, litb=[0, 1], extra=[you(820, 1000, sc=1.2, pose="raise", item="phone")]), label="9:45 PM", zoom=(1.0, 1.1), focus=[1000, 760])),
    B("Gus pours two cups of coffee from his thermos, and he opens the *notebook*.",
      S(*kit(n=True, extra=[E("table_set", x=960, y=1010, plates=0), gus(1400, 1010, sc=1.25, facing="left", item="mug", pose="hold"), you(520, 1010, sc=1.25)]), zoom=(1.0, 1.08))),
    B("Every page is one night. Night one. Night two. Night fifty-*three*.",
      S(*book(["NIGHT 1", "2:14 out", "2:31 pond", "2:52 home", "", "", "NIGHT 53", "2:14 out", {"t": "2:31 POND FENCE", "red": True}, "2:52 home"]), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Two fourteen, out the door. Two thirty-one, at the pond. Two fifty-two, back *home*.",
      S(*book(["NIGHT 53", "2:14 out", {"t": "2:31 POND FENCE", "red": True}, "2:52 home", "chain off", "barefoot"]), zoom=(1.12, 1.3), focus=[780, 480])),
    B("The pond, you whisper. Gus *nods*.",
      S(*kit(n=True, extra=[gus(1000, 1520, sc=2.8, facing="left")]), zoom=(1.0, 1.08), focus=[1000, 560])),
    B("My second week here, I couldn't sleep, he says. I saw somebody walking down the road at three in the *morning*.",
      S(*street(seed=26, extra=[pj(980, 1090, sc=1.0, pose="sleepwalk", anim=[mv("x", 900, 1100)])]), tint=SEPIA, zoom=(1.0, 1.06))),
    B("I followed. And I found you at Miller's Pond, climbing the *fence*.",
      S(*pond(seed=27, gate=0, extra=[pj(860, 760, sc=1.1, pose="raise", rot=-12), gus(1500, 1080, sc=1.2, facing="left", shock=True)]), tint=SEPIA, zoom=(1.0, 1.1), focus=[900, 640])),
    B("One leg over. Barefoot. Eyes *open*.",
      S(*pond(seed=28, gate=0, extra=[pj(960, 1360, sc=2.6, pose="sleepwalk", rot=-6)]), tint=SEPIA, zoom=(1.0, 1.15), focus=[960, 480])),
    B("So I talked to you, soft and slow. Let's go home now. And you turned around and walked right back to *bed*.",
      S(*street(seed=29, porch=True, extra=[pj(700, 1090, sc=1.1, pose="sleepwalk", facing="left", anim=[mv("x", 900, 640)]), gus(1000, 1090, sc=1.1, pose="walk", facing="left", anim=[mv("x", 1240, 960)])]), tint=SEPIA, zoom=(1.0, 1.06))),
    B("Why didn't you just tell me, you ask. I tried, he says. At the mailbox. And with the *note*.",
      S(*paper(["I SEE YOU", "AT NIGHT.", {"t": "PLEASE LOCK YOUR DOOR.", "red": True}], size=96, tilt=2, bg="#2a2420"), zoom=(1.1, 1.0))),
    B("It was never a threat. It was a *warning*.",
      S(*paper(["IT WAS", {"t": "A WARNING.", "red": True}], size=130, tilt=-1, bg="#2a2420"), zoom=(1.0, 1.1))),
    B("But why sit out there every night, you ask. Why *you*?",
      S(*kit(n=True, extra=[you(860, 1520, sc=2.8)]), zoom=(1.0, 1.08), focus=[860, 560])),
    B("Gus takes an old photo out of his wallet. A young woman, laughing, in a yellow *dress*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#4a3d32"), E("old_photo", x=960, y=490, people=[dict(ROSA, x=-120, s=1.25, smile=True), dict(GUS_YOUNG, x=150, s=1.3, smile=True)], caption="GUS + ROSA"), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Rosa walked in her sleep too, he says. For thirty-one years, I was the one who walked behind *her*.",
      S(*street(seed=30, a=None, b=None, parked=False, extra=[rosa(1100, 1090, sc=1.15, pose="sleepwalk", anim=[mv("x", 980, 1250)]), gusy(640, 1090, sc=1.15, pose="walk", anim=[mv("x", 520, 780)])]), tint=SEPIA, zoom=(1.0, 1.06))),
    B("She passed away two winters ago. In her own bed. Safe and *asleep*.",
      S(*bed(n=True, lamp=True, sleeper=False, extra=[E("old_photo", x=620, y=640, scale=.25, people=[dict(ROSA, x=0, s=1.4, smile=True)], caption="ROSA")]), zoom=(1.0, 1.15), focus=[700, 640])),
    B("I don't sleep at night anymore, he says. So I figured I might as well be *useful*.",
      S(*kit(n=True, extra=[gus(1000, 1520, sc=2.8, facing="left", smile=True)]), zoom=(1.0, 1.08), focus=[1000, 560])),
    B("The next day, you see a doctor. Stress, she says. New house, new job. It happens more than you'd *think*.",
      S(*living(wall="#bcd0d6", pics=False, extra=[doc(1300, 1010, facing="left", item="notepad", pose="hold"), you(640, 1010)]), zoom=(1.0, 1.06))),
    B("You buy a door alarm. If that door opens at night, it *screams*.",
      S(*door(n=True, chain="on", alarm=True), zoom=(1.2, 1.5), focus=[1250, 380])),
    B("That night, you walk over to the truck. Go home, Gus, you say. Sleep in your own bed. I've got the *alarm*.",
      S(*cab(seed=31, thermos=True, driver=dict(GUS, smile=True)), label="10:00 PM", zoom=(1.0, 1.15), focus=[1060, 420])),
    B("He smiles. For the first time in two years, Gus goes to bed at *night*.",
      S(*street(seed=32, porch=False, litb=[2], extra=[]), zoom=(1.0, 1.1), focus=[1300, 600])),
    B("Two fourteen AM. The alarm *screams*.",
      S(*door(n=True, chain="loose", open=.4, alarm=True, ring=True, chair=False), label="2:14 AM", shake=6, zoom=(1.0, 1.1))),
    B("You wake up in your open doorway. Barefoot. Cold. Heart *pounding*.",
      S(E("sky", sky="night"), E("stars", seed=33), E("home", x=600, y=1000, scale=1.2, night=True, lit=[0], **Y_HOME), E("lawn", top=990, night=True), pj(560, 1010, sc=1.3, shock=True, pose="scared"), zoom=(1.0, 1.14), focus=[560, 760])),
    B("And across the street, Gus's front door is wide *open*.",
      S(*street(seed=34, a=None, xb=1100, parked=True, porch=True, litb=[], extra=[E("rect", x0=1024, y0=704, w=72, h=176, color="#07090e"), E("rect", x0=1024, y0=704, w=16, h=176, color="#3a2e22")]), overlay="OPEN.", overlayAt=.45, zoom=(1.0, 1.25), focus=[1060, 780])),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("Gus is gone. And nobody is walking behind *him*.",
      S(*street(seed=40, a=None, xb=1100, parked=True, porch=True, extra=[E("rect", x0=1024, y0=704, w=72, h=176, color="#07090e"), E("rect", x0=1024, y0=704, w=16, h=176, color="#3a2e22")]), overlay="GONE.", overlayAt=.3, zoom=(1.14, 1.0), focus=[1060, 780])),
    B("You grab a flashlight and run across the street in your bare *feet*.",
      S(*street(seed=41, extra=[pj(900, 1090, sc=1.15, pose="run", item="torchlight", anim=[mv("x", 500, 1200)])]), zoom=(1.0, 1.06))),
    B("His bed is empty. His slippers are *gone*.",
      S(*bed(n=True, lamp=False, sleeper=False, bedX=1100, extra=[pj(500, 1010, sc=1.25, item="torchlight", pose="point")]), zoom=(1.0, 1.1), focus=[1000, 700])),
    B("Where would he *go*?",
      S(*street(seed=42, a=None, b=None, parked=False, extra=[pj(960, 1520, sc=2.8, item="torchlight", pose="hold", shock=True)]), zoom=(1.0, 1.1), focus=[960, 560])),
    B("Then you know. The road ends at the *pond*.",
      S(*pond(seed=43, gate=1), overlay="THE POND.", overlayAt=.3, zoom=(1.0, 1.12), focus=[1500, 700])),
    B("You run. Past Mrs. Bell's house. Past the last streetlight. Into the *dark*.",
      S(*street(seed=44, a=B_HOME, b=None, xa=500, parked=False, lamp=True, extra=[pj(1100, 1090, sc=1.1, pose="run", item="torchlight", anim=[mv("x", 700, 1700)])]), zoom=(1.0, 1.06))),
    B("Listen. Nothing. No wind. No cars. Only your own *breath*.",
      S(E("rect", x0=-300, y0=-300, w=2520, h=1700, color="#070a10"), pj(960, 1520, sc=2.8, item="torchlight", pose="hold"), zoom=(1.0, 1.12), focus=[960, 560], vignette=.7)),
    B("Then you hear it. The chain-link fence. *Rattling*.",
      S(*pond(seed=45, gate=1), shake=4, zoom=(1.0, 1.2), focus=[700, 700], vignette=.5)),
    B("Your flashlight finds him. Gus is up on the fence. One leg over. In his slippers. Eyes *open*.",
      S(*pond(seed=46, gate=1, extra=[guspj(860, 760, sc=1.1, pose="raise", rot=-12), pj(1560, 1090, sc=1.2, facing="left", item="torchlight", pose="hold")]), zoom=(1.0, 1.12), focus=[900, 640])),
    B("Just like you. Fifty-three nights in a *row*.",
      S(*pond(seed=47, gate=1, extra=[guspj(960, 1360, sc=2.6, pose="sleepwalk", rot=-6)]), zoom=(1.0, 1.15), focus=[960, 480])),
    B("Below him, the water is black and still. And Gus never learned to *swim*.",
      S(*pond(seed=48, fence=False, top=420), zoom=(1.0, 1.15), focus=[640, 620], vignette=.4)),
    B("If you shout, he could fall. So you do what he did for you. You come close. You talk soft and *slow*.",
      S(*pond(seed=49, gate=1, extra=[guspj(820, 760, sc=1.1, pose="raise", rot=-12), pj(1180, 1080, sc=1.2, facing="left", item="torchdown")]), zoom=(1.0, 1.14), focus=[960, 660])),
    B("Gus. It's me. Let's go home *now*.",
      S(*pond(seed=50, gate=1, fence=True, extra=[pj(1000, 1520, sc=2.8, facing="left")]), zoom=(1.0, 1.08), focus=[1000, 560])),
    B("He doesn't move. One second. Two. *Three*.",
      S(*pond(seed=51, gate=1, extra=[guspj(960, 1360, sc=2.6, pose="sleepwalk", rot=-6)]), label="0:03", zoom=(1.0, 1.2), focus=[960, 480], vignette=.6)),
    B("Then he turns his head. He swings his leg back over. And he climbs *down*.",
      S(*pond(seed=52, gate=1, extra=[guspj(900, 1090, sc=1.15, pose="sleepwalk", facing="right", anim=[mv("y", 900, 1090, 0, .5)]), pj(1300, 1090, sc=1.2, facing="left")]), zoom=(1.0, 1.08))),
    B("You walk him all the way up Alder Street. You don't touch him. You just walk *behind*.",
      S(*street(seed=53, a=None, b=None, parked=False, extra=[E("home", x=1650, y=880, night=True, **B_HOME), guspj(1200, 1090, sc=1.1, pose="sleepwalk", facing="left", anim=[mv("x", 1400, 1000)]), pj(1600, 1090, sc=1.1, pose="walk", facing="left", item="torchdown", anim=[mv("x", 1800, 1400)])]), zoom=(1.0, 1.06))),
    B("At his door, he goes inside, lies down in his bed, and falls asleep like nothing *happened*.",
      S(*street(seed=58, a=None, xb=1100, parked=False, porch=True, extra=[guspj(1040, 880, sc=.9, pose="sleepwalk", facing="left"), pj(1500, 1090, sc=1.1, facing="left", item="torchdown")]), zoom=(1.0, 1.1), focus=[1100, 760])),
    B("In the morning, you tell him everything. The fence. The water. His eyes, wide *open*.",
      S(*kit(n=False, extra=[gus(1350, 1010, sc=1.25, facing="left", shock=True), you(700, 1010, sc=1.25, pose="point")]), zoom=(1.0, 1.08))),
    B("Gus sits down very *slowly*.",
      S(*kit(n=False, extra=[E("table_set", x=960, y=1010, plates=0), gus(1000, 1010, sc=1.3, pose="sit", facing="left")]), zoom=(1.0, 1.14), focus=[1000, 760])),
    B("Thirty-one years, he whispers. I walked behind Rosa every night. I was always awake. So nobody ever saw *me*.",
      S(*kit(n=False, extra=[gus(1000, 1520, sc=2.8, facing="left", eyesClosed=True)]), overlay="NOBODY SAW.", overlayAt=.6, zoom=(1.0, 1.1), focus=[1000, 560])),
    B("Then he starts to laugh. And then you're both laughing, at his kitchen table, at six in the morning, in your *pajamas*.",
      S(*kit(n=False, extra=[E("table_set", x=960, y=1010, plates=2), guspj(1400, 1010, sc=1.25, facing="left", smile=True), pj(520, 1010, sc=1.25, smile=True)]), zoom=(1.0, 1.06))),
    B("Now Gus has an alarm on his door too. And he sees the same doctor you *do*.",
      S(*door(n=False, chain="on", alarm=True, color="#7a5a3a"), zoom=(1.0, 1.15), focus=[1150, 420])),
    B("But on the bad nights, alarms aren't enough. So you take *turns*.",
      S(*street(seed=54, lita=[2], litb=[2]), zoom=(1.0, 1.08))),
    B("At ten, one of you climbs into the green truck. Engine off. Lights off. With a thermos and a *notebook*.",
      S(*cab(seed=55, driver=PJ, thermos=True, lamp=True, notebook=True), label="10:00 PM", zoom=(1.18, 1.0), focus=[1060, 420])),
    B("Tonight, it's *your* turn.",
      S(*cab(seed=56, driver=dict(PJ, smile=True), thermos=True), overlay="YOUR TURN.", overlayAt=.3, zoom=(1.05, 1.25), focus=[1060, 420])),
    B("And the new family at number nine is standing at their window, staring at you. They look *scared*.",
      S(*street(seed=57, a=N_HOME, b=None, xa=960, lita=[0, 1], parked=False, extra=[dad9(790, 860, sc=.7, shock=True), mom9(1110, 860, sc=.7, shock=True, facing="left")]), zoom=(1.0, 1.25), focus=[960, 700])),
    B("Tomorrow, maybe, you'll explain. Or maybe you'll just leave them a *note*.",
      S(*paper(["WE SEE YOU", "AT NIGHT.", {"t": "PLEASE LOCK YOUR DOOR.", "red": True}], size=96, tilt=-3, bg="#2a2420"), zoom=(1.0, 1.12))),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*street(n=False, sky="sunset", seed=1, parked=False, extra=[you(760, 1010, sc=1.2, smile=True), gus(960, 1010, sc=1.2, facing="left", smile=True), bell(1160, 1010, sc=1.2, facing="left", smile=True)]), zoom=(1.0, 1.05))),
]

youtube = {
    "title": "My Neighbor Sits in His Truck All Night, Staring at My House | The Neighbor",
    "description": "Every night at ten, your neighbor gets into his truck. Engine off. Lights off. He sits there until six in the morning, staring at your front door. Then your door starts opening at night, from the inside. You hide a camera on the stairs and pour flour on the floor. What you see on the video changes everything. An animated mystery story about a strange neighbor, a secret notebook and a twist you won't see coming.\n\nWould YOU have trusted Gus? Tell me in the comments 👇\n\nThe Neighbor: strange people next door, and the truth behind their habits. A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo",
    "tags": ["the neighbor", "strange neighbor story", "creepy neighbor", "sleepwalking story", "animated mystery story", "animated story", "what would you do", "storytime animated", "story with a twist", "whatdoyoudonow"],
    "thumb": {"part": 1, "beat": 0, "t": 0.6, "text": "WHY IS HE WATCHING?",
              "scene": S(*cab(seed=5, thermos=True, driver=dict(GUS, angry=True)), zoom=(1.0, 1.0), vignette=.2)},
}

ep = {"episode": 11, "title": "The Man in the Truck",
      "series": {"name": "THE NEIGHBOR", "label": "ENGINE OFF", "file": "Story_011_The_Man_in_the_Truck",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "THE NEIGHBOR"},
      "youtube": youtube,
      "summary": "Fiction. Gus Navarro (17 Alder Street) sits in his green pickup every night 10 PM-6 AM facing your house (14); your door is found unlocked/open with the chain off; note 'I see you at night. Please lock your door.'; police: not a crime; Mrs. Bell: wife Rosa; camera + flour line: bare footprints go OUT; footage 2:14 AM: it's you, sleepwalking; Gus followed you 53 nights to Miller's Pond fence and walked you home (Rosa sleepwalked 31 years, he always walked behind her). Door alarm; Gus sleeps at night for the first time and HE sleepwalks to the pond; you talk him down. Ending: you take turns in the truck, the new family at number 9 thinks you're the creepy neighbor.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
