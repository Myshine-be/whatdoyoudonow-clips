"""Story 009 — Reborn as Nobody: "The Pyramid Secret". Fiction in a real setting (Giza, the Great Pyramid of Khufu).
Generates episode.json next to this file."""
import json, os

# ---------- helpers (same as stories/001–008) ----------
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
def EGY(skin): return dict(tunic=skin, legs=skin, skin=skin, kilt=True, hair="#1a1410")
INI = dict(EGY("#a8714a"), hat="headband", capColor="#e8b23a")
INI_UP = dict(EGY("#a8714a"), hat="wig", collar=True)                     # overseer
KENU = dict(EGY("#7a4f32"), hat="headband", capColor="#a5423a", belt="#a5423a")
MERU = dict(EGY("#8a5a3a"), hair="#cfc8bc", beard=True, beardColor="#cfc8bc")
TEF = dict(EGY("#b9825a"))
HEM = dict(tunic="#f1ece0", skin="#b9825a", dress=True, hat="wig", collar=True)
GUARD = dict(EGY("#8a5a3a"), hat="wig")
TOUR = dict(tunic="#3f6fa0", legs="#2f3a52", skin="#e6c2a0", hair="#4a3324", hat="cap", capColor="#e8763a")
def P(x, y=1000, sc=1.15, **kw): return E("person", x=x, y=y, scale=sc, **kw)
def _c(base):
    def f(x, y=1000, sc=1.15, **kw): d = dict(base); d.update(kw); return P(x, y, sc, **d)
    return f
ini, iniup, kenu, meru, tef, hem, guard, tour = map(_c, (INI, INI_UP, KENU, MERU, TEF, HEM, GUARD, TOUR))
def close(fn, x=760, **kw): return fn(x, 1480, 2.8, **kw)        # head-and-shoulders close-up

# ---------- backgrounds ----------
def sky(kind="day", sun=True, sx=1620, sy=150):
    els = [E("sky", sky=kind)]
    if sun and kind in ("day", "dawn", "sunset", "dusk"): els.append(E("sun", x=sx, y=sy, r=70))
    return els
def site(built=.55, extra=(), front=(), kind="day", night=0, px=1250, pw=900, top=720, palms=(160,), workers=14, seed=3, ruin=False, casing=False, anim=None):
    els = sky(kind) if not night else [E("sky", sky="night"), E("stars", seed=seed), E("moon", x=1600, y=160, r=50)]
    pyr = E("pyramid", x=px, y=top + 40, w=pw, built=built, ramp=not ruin and built < 1, workers=workers, night=night, ruin=ruin, casing=casing)
    if anim: pyr["animProps"] = ["built"]; pyr["anim"] = [anim]
    els += [E("desert", top=top, night=night, seed=seed), pyr]
    els += [E("palm", x=x, y=top + 110, h=360, seed=int(x) % 7, night=night) for x in palms]
    return els + list(extra) + list(front)
def haul(sx=560, built=.55, gang_n=5, pile=0, wet=0, moving=False, gx=None, extra=(), front=(), slip=False, seed=3, **kw):
    gx = gx if gx is not None else sx + 470
    sl = E("sledge", x=sx, y=985, pile=pile, wet=wet, moving=moving, rope=gx - sx - 120, ropeY=-210)
    return site(built, seed=seed, extra=list(extra) + [sl, E("gang", x=gx, y=995, count=gang_n, sp=140, back=0, slip=slip)], front=front, **kw)
YAT = lambda x: 1000 - (x + 300) * .24                             # height of the ramp surface at x
def ramp(extra=(), built=.7):
    return sky("day", sx=300, sy=140) + [E("pyramid", x=1750, y=640, w=1500, built=built), E("ramp_slope")] + list(extra)
def onramp(fn, x, **kw): return fn(x, YAT(x) + 6, **kw)
def rsledge(x, w=300, h=200, **kw): return E("sledge", x=x, y=YAT(x), rot=-13.5, w=w, h=h, **kw)
def hut(dark=True, extra=()): return [E("hut_in", wall="#a8845a", seed=6, hearthX=380, fire=True, dark=dark, windowX=1500, windowSky="#1d2a40" if dark else "#cfe2ea", bed=True)] + list(extra)
def black(extra=()): return [E("sky", sky="black")] + list(extra)
def mark(old=False, light=False, **kw): return [E("wall_mark", x=960, y=544, old=old, light=light, **kw)]
def gmap(): return [E("egypt_map", x=960, y=544, labels=[{"t": "GIZA", "x": -330, "y": -150, "size": 100}, {"t": "EGYPT", "x": 420, "y": 120, "size": 90, "color": "#f5c842"},
                                                        {"t": "NILE", "x": 160, "y": 380, "size": 60}, {"t": "MEDITERRANEAN SEA", "x": 0, "y": -450, "size": 60}])]
def fray(cut=0, snapped=False, knife=False, tight=False, anim=None):
    el = E("rope_fray", x=960, y=544, cut=cut, snapped=snapped, knife=knife, tight=tight)
    if anim: el["animProps"] = ["cut"]; el["anim"] = [anim]
    return [el]
SEPIA = ["#8a5a2a", .28]

# ===================== CHAPTER 1 =====================
P1 = [
    B("You wake up in ancient Egypt. And you know a secret that nobody will figure out for four thousand *years*.",
      S(*haul(sx=520, gx=1000, gang_n=6, wet=.9, moving=True,
              front=[ini(820, sc=1.2, item="jar", pose="hold")], built=.5), overlay="THE SECRET.", overlayAt=.35, zoom=(1.15, 1.0), focus=[820, 760], shake=2)),
    B("How do you move a stone that's heavier than a *car*?",
      S(*site(.5, extra=[E("sledge", x=900, y=1040, w=520, h=330, pile=.9, loop={"shake": 2})], palms=()), overlay="HEAVIER THAN A CAR.", overlayAt=.3, zoom=(1.0, 1.12), focus=[900, 760])),
    B("Yesterday, that was just a fun question your tour guide asked. And nobody on the bus knew the *answer*.",
      S(*site(1, ruin=True, pw=1000, extra=[tour(700, item="phone", pose="hold"), P(1500, 1010, 1.0, tunic="#e8b23a", legs="#2f3a52", skin="#d4a983", hair="#2a1d14", hat="straw", item="phone", pose="point")]), label="TODAY", zoom=(1.0, 1.08))),
    B("You were on vacation in Giza, in *Egypt*.",
      S(*gmap(), zoom=(1.0, 1.12), focus=[630, 380])),
    B("Hot. Tired. Taking selfies in front of the Great *Pyramid*.",
      S(*site(1, ruin=True, pw=1300, px=1100, palms=(), extra=[tour(700, 1540, 2.6, item="phone", pose="raise", smile=True)]), zoom=(1.0, 1.06), focus=[900, 500])),
    B("Then you squeeze inside, up a narrow passage that never seems to *end*.",
      S(E("passage_in"), tour(820, 1040, 1.35, pose="walk"), P(1180, 1000, 1.0, tunic="#a5423a", legs="#2f3a52", skin="#d4a983", hair="#2a1d14", pose="walk", facing="left"), zoom=(1.0, 1.12), focus=[960, 520])),
    B("Low on one wall, you notice something strange. A tiny drawing, scratched into the *stone*.",
      S(*mark(old=True, light=True), zoom=(1.0, 1.15))),
    B("A jar. A sledge. A little man, pouring *water*.",
      S(*mark(old=True, light=True), zoom=(1.3, 1.6), focus=[880, 520])),
    B("Then your chest goes tight. The lamps spin. Your knees hit the *floor*.",
      S(E("passage_in", dark=.35), tour(900, 1040, 1.4, pose="kneel", shock=True), zoom=(1.0, 1.2), shake=7, tint=["#7a0000", .25], focus=[900, 700])),
    B("And everything goes *black*.",
      S(*black([E("bigtext", x=960, y=580, text="...", size=160, color="#666666")]), zoom=(1.0, 1.0))),
    B("You open your eyes to blinding *sun*.",
      S(E("sky", sky=["#f6e7b8", "#fff7dc"]), E("sun", x=960, y=420, r=170), zoom=(1.3, 1.0), vignette=.6)),
    B("You're lying in hot sand. Your hands are small. Brown. Covered in *dust*.",
      S(E("sky", sky="day"), E("desert", top=600, dunes=False, seed=8), ini(1500, 980, 2.0, pose="lie", shock=True), zoom=(1.0, 1.1), focus=[900, 760])),
    B("A man kicks your foot. Ini! Water! *Move*!",
      S(*site(.5, palms=(), extra=[ini(560, 1010, 1.15, pose="crouch", shock=True), kenu(980, 1010, 1.4, shout=True, angry=True, item="staff", pose="point", facing="left")]), zoom=(1.05, 1.15), focus=[800, 700], shake=3)),
    B("So that's your name now. Ini. Fourteen years old. A water *boy*.",
      S(*site(.5, extra=[ini(900, 1020, 1.5, item="jar", pose="hold")]), label="ABOUT 2560 BC", zoom=(1.0, 1.08), focus=[900, 650])),
    B("And behind you, rising out of the desert, is the Great Pyramid. Only half *built*.",
      S(*site(.5, px=960, pw=1300, top=760, palms=(150, 1780), workers=22), overlay="HALF BUILT.", overlayAt=.5, zoom=(1.18, 1.0), focus=[960, 520])),
    B("Your gang drags the stone blocks up from the river, on wooden *sledges*.",
      S(*haul(sx=420, gx=880, gang_n=7, moving=True, seed=5, extra=[E("river", y0=1030, color="#5f8fa8")]), zoom=(1.0, 1.06), pan=[[80, 0], [-80, 0]])),
    B("The gang even has a name. The Friends of *Khufu*. Khufu is the king.",
      S(*site(.55, palms=(1700,), extra=[E("gang", x=420, y=1010, count=7, sp=170, s=1.15, pose="cheer", back=0)]), overlay="FRIENDS OF KHUFU", overlayAt=.3, zoom=(1.0, 1.08))),
    B("Nobody here is a slave. The men work for the king, and they get paid in bread and *beer*.",
      S(*site(.55, kind="sunset", palms=(1700,), extra=[E("bread_beer", x=960, y=1000, scale=1.3), meru(560, 1010, 1.1, pose="sit", smile=True), tef(1300, 1010, 1.0, pose="sit", smile=True, item="cup")]), zoom=(1.0, 1.1), focus=[960, 800])),
    B("Their foreman is Kenu. Big arms. A big stick. A bigger *temper*.",
      S(*site(.55, palms=()), close(kenu, 900, angry=True), label="KENU", zoom=(1.0, 1.06))),
    B("But today, the sledge is stuck. Deep in the *sand*.",
      S(*haul(sx=600, gx=1060, gang_n=5, pile=1, slip=True, seed=7), overlay="STUCK.", overlayAt=.35, zoom=(1.0, 1.1), shake=2)),
    B("Sand piles up in front of it, like snow in front of a *plow*.",
      S(*site(.55, palms=(), extra=[E("sledge", x=760, y=1040, w=520, h=330, pile=1.6)]), zoom=(1.1, 1.25), focus=[1150, 900])),
    B("The men pull until their feet slip. Nothing. Kenu raises his *stick*.",
      S(*haul(sx=460, gx=900, gang_n=5, pile=1, slip=True, seed=9, front=[kenu(1700, 1010, 1.35, pose="raise", item="staff", angry=True, shout=True, facing="left")]), zoom=(1.0, 1.08))),
    B("And you remember the little drawing on the *wall*.",
      S(*mark(old=True, light=True), zoom=(1.2, 1.35), tint=SEPIA)),
    B("Wet sand. The right amount of water, and the sand turns firm, and a sledge slides much *easier*.",
      S(E("pour_closeup", x=960, y=544, pile=.5, wet=0, animProps=["wet"], anim=[mv("wet", 0, .9)]), zoom=(1.0, 1.08))),
    B("You run to the front, and you pour your whole jar onto the *sand*.",
      S(*haul(sx=420, gx=1060, gang_n=5, pile=.6, wet=0, seed=9, extra=[], front=[ini(860, 1010, 1.2, item="jar", pose="raise", anim=[mv("x", 760, 860, 0, .4)])]), zoom=(1.0, 1.12), focus=[850, 760])),
    B("That's drinking water! Kenu *screams*.",
      S(*site(.55, palms=()), close(kenu, 960, shout=True, angry=True, pose="point"), zoom=(1.05, 1.15), shake=4)),
    B("Pull! you yell. Pull *now*!",
      S(*site(.55, palms=(1750,)), close(ini, 820, shout=True, pose="raise"), zoom=(1.0, 1.12), shake=3)),
    B("And the sledge slides. The men almost fall over, it's so *easy*.",
      S(*site(.55, palms=(), extra=[E("sledge", x=300, y=985, wet=1, moving=True, rope=350, ropeY=-210, anim=[mv("x", 260, 760)]),
                                   E("gang", x=770, y=995, count=5, sp=140, back=0, anim=[mv("x", 730, 1230)])]), overlay="IT SLIDES.", overlayAt=.45, zoom=(1.0, 1.06))),
    B("Everyone stares at you. Then at the wet sand. Then back at you. Nobody says a *word*.",
      S(*site(.55, palms=(1750,), extra=[E("gang", x=980, y=1000, count=5, sp=150, back=0, pose="stand", s=1.1), ini(600, 1010, 1.2, item="jar", pose="hold")]), zoom=(1.0, 1.12), focus=[700, 700])),
    B("That night, a hand clamps over your mouth. Kenu's face, an inch from *yours*.",
      S(*hut(extra=[ini(1560, 870, 1.1, pose="lie", shock=True), kenu(1000, 1010, 1.4, pose="point", angry=True)]), zoom=(1.0, 1.15), focus=[1000, 650], shake=2)),
    B("Where did you learn that, boy? he whispers. Tell me. Or the desert gets *you*.",
      S(*hut(), close(kenu, 900, angry=True, item="copperknife", pose="hold"), zoom=(1.08, 1.2), tint=["#000", .2])),
]

# ===================== CHAPTER 2 =====================
P2 = [
    B("A copper knife is pressed against your throat. And you have one second to *lie*.",
      S(*hut(), close(kenu, 1100, angry=True, item="copperknife", pose="point", facing="left"), close(ini, 560, shock=True), zoom=(1.15, 1.0), shake=3)),
    B("A god showed me, you whisper. In a *dream*.",
      S(*hut(), close(ini, 860, shock=True), zoom=(1.0, 1.1))),
    B("Slowly, Kenu lets go. Then he smiles. Good. From now on, you dream for *me*.",
      S(*hut(), close(kenu, 900, smile=True), zoom=(1.0, 1.1), tint=["#000", .15])),
    B("From that night on, every trick you show the gang, Kenu runs to the bosses and tells them it was *his*.",
      S(*site(.6, palms=(150,), extra=[E("canopy", x=1400, y=1000, chair=True), P(1400, 1000, 1.1, tunic="#f1ece0", skin="#b9825a", dress=True, hat="wig", pose="sit"),
                                       kenu(1060, 1010, 1.3, pose="point", smile=True), ini(560, 1010, 1.05, item="jar", pose="hold")]), zoom=(1.0, 1.08))),
    B("Water carriers in front of every sledge. More blocks every *day*.",
      S(*site(.62, palms=(), workers=26, extra=[E("sledge", x=300, y=960, wet=1, moving=True, w=220, h=150, rope=260, ropeY=-170), E("gang", x=560, y=965, count=4, sp=110, s=.8, back=0),
                                                 E("sledge", x=1200, y=1050, wet=1, moving=True, w=260, h=170, rope=280, ropeY=-180), E("gang", x=1480, y=1055, count=3, sp=130, s=.9, back=0)]), zoom=(1.0, 1.06), pan=[[60, 0], [-60, 0]])),
    B("Kenu gets extra bread and a jar of beer every night. You get nothing. Not even a *thank you*.",
      S(*site(.62, kind="sunset", palms=(1700,), extra=[E("bread_beer", x=1200, y=1000, scale=1.1), kenu(1200, 1010, 1.3, pose="sit", smile=True, item="cup"), ini(520, 1010, 1.05, pose="sit")]), zoom=(1.0, 1.08))),
    B("Then Meru gets hurt. The oldest man in your gang. The only one who's ever kind to *you*.",
      S(*site(.62, palms=()), close(meru, 900, smile=True), label="MERU", zoom=(1.0, 1.08))),
    B("A sharp edge of stone slices his leg open, right below the *knee*.",
      S(E("rect", color="#d8b878"), E("wound_closeup", x=960, y=544, skin="#8a5a3a"), zoom=(1.0, 1.12), shake=3)),
    B("Three days later, the cut is red, and hot, and it *smells*.",
      S(E("rect", color="#8a7458"), E("wound_closeup", x=960, y=544, skin="#8a5a3a", infected=True), label="3 DAYS LATER", zoom=(1.0, 1.12))),
    B("The men whisper that a demon is eating his leg, and they won't even go near his *bed*.",
      S(*hut(dark=False, extra=[meru(1560, 870, 1.1, pose="lie", sick=True), E("gang", x=660, y=1010, count=3, sp=160, s=1.1, pose="scared", back=0)]), zoom=(1.0, 1.08))),
    B("But you know what's really in there. Germs. Living things, too small to *see*.",
      S(E("rect", color="#8a7458"), E("wound_closeup", x=960, y=544, skin="#8a5a3a", infected=True), E("fleas", x=960, y=544, w=560, h=200, count=40), overlay="GERMS.", overlayAt=.35, zoom=(1.1, 1.4))),
    B("You don't argue. You boil water in a pot, until it bubbles like *crazy*.",
      S(*hut(extra=[E("cauldron", x=960, y=960, scale=1.3), ini(620, 1010, 1.2, pose="hold", item="bowl")]), zoom=(1.0, 1.12), focus=[960, 700])),
    B("You wash the cut. You smear it with honey. And you wrap it in clean *linen*.",
      S(E("rect", color="#8a7458"), E("wound_closeup", x=960, y=544, skin="#8a5a3a", bandage=True), zoom=(1.0, 1.1))),
    B("Why boil it? Meru asks, weakly. To kill the tiny animals, you say. He thinks you're *joking*.",
      S(*hut(extra=[meru(1560, 870, 1.1, pose="lie"), ini(1000, 1010, 1.2, pose="sit")]), zoom=(1.0, 1.1), focus=[1000, 700])),
    B("The men laugh at you. But two days later, Meru's fever is *gone*.",
      S(*hut(dark=False, extra=[meru(1100, 1010, 1.25, pose="stand", smile=True), ini(700, 1010, 1.15, smile=True), E("gang", x=560, y=1010, count=1, sp=170, s=1.0, pose="stand", back=0)]), label="2 DAYS LATER", zoom=(1.0, 1.08))),
    B("Nobody laughs anymore. Now they just stare at you, like you're a little bit *scary*.",
      S(*site(.62, palms=(), extra=[E("gang", x=900, y=1000, count=5, sp=150, s=1.1, pose="stand", back=0), ini(560, 1010, 1.2)]), zoom=(1.08, 1.15), focus=[1100, 700])),
    B("Then, up on the ramp, a rope *snaps*.",
      S(*fray(snapped=True), overlay="SNAP.", overlayAt=.1, zoom=(1.2, 1.0), shake=8)),
    B("A block slides back, and its sledge slams down on a boy's *leg*.",
      S(*ramp([rsledge(900, anim=[mv("x", 1150, 900, 0, .4), mv("y", YAT(1150), YAT(900), 0, .4)]), E("person", x=1010, y=YAT(1010) + 30, scale=1.0, pose="lie", shock=True, **TEF)]), zoom=(1.0, 1.1), shake=5, focus=[900, 640])),
    B("It's Tef. Meru's son. He's only nine years *old*.",
      S(*ramp(), close(tef, 860, shock=True, pose="scared"), label="TEF", zoom=(1.0, 1.1))),
    B("Tef screams. Ten men push as hard as they can. The stone doesn't *move*.",
      S(*ramp([rsledge(900), E("person", x=1000, y=YAT(1000) + 30, scale=1.0, pose="lie", shock=True, **TEF)] +
              [onramp(lambda x, y, **k: P(x, y, 1.0, **dict(EGY(c), pose="pull", facing="left", **k)), x) for x, c in ((1220, "#8a5a3a"), (1340, "#a8714a"), (1460, "#7a4f32"))]), zoom=(1.0, 1.08), shake=2)),
    B("You grab a long wooden beam and a rock. A *lever*.",
      S(*ramp([rsledge(900)]), close(ini, 760, item="beam", pose="hold"), overlay="A LEVER.", overlayAt=.5, zoom=(1.0, 1.1))),
    B("Everyone, on the end of the beam! *Now*!",
      S(*ramp([rsledge(900), onramp(ini, 650, sc=1.1, item="beam", pose="raise", shout=True), onramp(meru, 480, sc=1.05, pose="raise")]), zoom=(1.0, 1.1), shake=3, focus=[800, 640])),
    B("The block lifts. One finger. Two. Tef crawls *free*.",
      S(*ramp([rsledge(900, anim=[mv("y", YAT(900), YAT(900) - 40, 0, .5)]), E("person", x=1000, y=YAT(1000) + 30, scale=1.0, pose="crouch", **TEF, anim=[mv("x", 1000, 1300, .4, 1), mv("y", YAT(1000) + 10, YAT(1300) + 10, .4, 1)]),
              onramp(ini, 650, sc=1.1, item="beam", pose="raise")]), zoom=(1.0, 1.12), focus=[1000, 600])),
    B("It goes quiet. Then a voice behind you. Who is this *boy*?",
      S(*site(.7, palms=(), extra=[E("canopy", x=1300, y=1000, chair=True), hem(1300, 1010, 1.25, item="staff", pose="hold", facing="left"),
                                   guard(1620, 1010, 1.15, item="spear", pose="hold", facing="left"), guard(980, 1010, 1.15, item="spear", pose="hold", facing="left")]), zoom=(1.0, 1.1), focus=[1300, 650])),
    B("It's Hemiunu. The king's vizier. The man in charge of building the whole *pyramid*.",
      S(*site(.7, palms=()), close(hem, 900, item="staff", pose="hold", facing="left"), label="HEMIUNU", zoom=(1.0, 1.08))),
    B("And before you can say a single word, Kenu pushes through the crowd and steps *forward*.",
      S(*site(.7, palms=(), extra=[kenu(900, 1010, 1.35, pose="walk", anim=[mv("x", 700, 950)]), hem(1450, 1010, 1.25, item="staff", pose="hold", facing="left")]), zoom=(1.0, 1.1))),
    B("My lord, he's a sorcerer. He talks to tiny demons in the water. I saw him cut that *rope*.",
      S(*site(.7, palms=()), close(kenu, 860, pose="point", angry=True, shout=True), zoom=(1.05, 1.15))),
    B("Two guards grab your *arms*.",
      S(*site(.7, palms=(), extra=[guard(700, 1010, 1.25, pose="hold", item="spear"), ini(900, 1010, 1.2, bound=True, shock=True), guard(1100, 1010, 1.25, pose="hold", item="spear", facing="left")]), zoom=(1.05, 1.2), focus=[900, 700], shake=2)),
]

# ===================== CHAPTER 3 =====================
P3 = [
    B("Sorcery against the king's tomb means death. And every eye in the desert is on *you*.",
      S(*site(.7, palms=(), extra=[E("gang", x=80, y=930, count=4, sp=130, s=.7, pose="stand", angry=True, shout=True, back=0), E("gang", x=1360, y=930, count=4, sp=130, s=.7, pose="stand", angry=True, shout=True, back=0), guard(760, 1020, 1.25, pose="hold", item="spear"),
                                   ini(960, 1030, 1.25, bound=True, shock=True), guard(1160, 1020, 1.25, pose="hold", item="spear", facing="left")]), zoom=(1.15, 1.0), focus=[960, 700], shake=2)),
    B("Hemiunu studies you for a long time. The whole desert holds its *breath*.",
      S(*site(.7, palms=()), close(hem, 1000, facing="left"), zoom=(1.0, 1.12))),
    B("Sorcerer or clever? he says. *Show* me.",
      S(*site(.7, palms=()), close(hem, 1000, facing="left", pose="point"), zoom=(1.05, 1.15))),
    B("He points at the ground where the king's temple will stand. My rope men can't get the corners square, he *says*.",
      S(*site(.7, palms=(160,), extra=[E("rect", x0=300, y0=960, w=1100, h=8, color="#6b4426"), E("rect", x0=300, y0=960, w=8, h=80, color="#6b4426"),
                                       P(700, 1030, 1.0, pose="kneel", item="knotrope", **EGY("#8a5a3a")), P(1200, 1030, 1.0, pose="crouch", **EGY("#7a4f32")), hem(1600, 1020, 1.2, item="staff", pose="point", facing="left")]), zoom=(1.0, 1.08))),
    B("Every corner has to be perfect. And every side has to face north, south, east or west. *Exactly*.",
      S(*site(.7, pw=1300, px=960, top=760, palms=()), overlay="EXACTLY.", overlayAt=.6, zoom=(1.0, 1.12))),
    B("You ask for a rope. You tie twelve knots, all the same distance *apart*.",
      S(*site(.7, palms=()), close(ini, 860, item="knotrope", pose="hold"), zoom=(1.0, 1.1))),
    B("Three spaces up. Four spaces across. Five spaces back to the *start*.",
      S(E("rope_triangle", x=960, y=544, reveal=0, animProps=["reveal"], anim=[mv("reveal", 0, 1, 0, .85, "linear")]), zoom=(1.0, 1.06))),
    B("Pull it tight, and the corner is perfectly square. Every single *time*.",
      S(E("rope_triangle", x=960, y=544), zoom=(1.1, 1.6), focus=[700, 740])),
    B("Hemiunu's rope men check it with their own tools. Then they check it again. It's *perfect*.",
      S(*site(.7, palms=(), extra=[E("rope_triangle", x=960, y=1010, scale=.35), P(600, 1030, 1.0, pose="kneel", **EGY("#8a5a3a")), P(1320, 1030, 1.0, pose="kneel", facing="left", **EGY("#a8714a")), hem(1650, 1020, 1.2, item="staff", pose="hold", facing="left")]), zoom=(1.0, 1.1))),
    B("And north? Hemiunu *asks*.",
      S(*site(.7, palms=(), kind="dusk"), close(hem, 1000, facing="left"), zoom=(1.0, 1.1))),
    B("That night, you lead him far out into the desert, away from the fires, and you point up at the *stars*.",
      S(*site(.7, night=.8, palms=(200,), extra=[ini(820, 1010, 1.2, pose="point"), hem(1080, 1010, 1.25, item="staff", pose="hold")]), zoom=(1.0, 1.1), focus=[900, 600])),
    B("Watch, you say. All night, the stars turn in a circle, around one single *spot*.",
      S(E("star_trails", spin=10), E("desert", top=900, night=.85, dunes=False), zoom=(1.0, 1.08))),
    B("That's north. And it never *moves*.",
      S(E("star_trails", spin=10), E("desert", top=900, night=.85, dunes=False), overlay="NORTH.", overlayAt=.4, zoom=(1.2, 1.8), focus=[960, 220])),
    B("Hemiunu is quiet for a long time. Then he *laughs*.",
      S(E("sky", sky="night"), E("stars", seed=4), E("desert", top=760, night=.8), close(hem, 1000, facing="left", smile=True), zoom=(1.0, 1.1))),
    B("The next morning, you have a new title, and a new life. Ini, Overseer of the *Water*.",
      S(*site(.72, palms=(1700,)), close(iniup, 860, smile=True, item="staff", pose="hold"), label="OVERSEER OF THE WATER", zoom=(1.0, 1.08))),
    B("A clean white kilt. A little house of mud brick. Bread and beer every single *day*.",
      S(*sky("day", sx=1700), E("desert", top=760, seed=6), E("mud_houses", x=200, y=960, count=5, seed=7), E("bread_beer", x=1500, y=1000), iniup(1150, 1010, 1.2, smile=True), zoom=(1.0, 1.08))),
    B("And Kenu has to bow to a fourteen-year-old *boy*.",
      S(*site(.72, palms=(), extra=[iniup(700, 1010, 1.2), kenu(1100, 1010, 1.35, pose="kneel", facing="left")]), zoom=(1.0, 1.1))),
    B("He bows low, with his face in the sand. But his eyes never leave *you*.",
      S(*site(.72, palms=()), close(kenu, 900, angry=True, facing="left"), zoom=(1.1, 1.25), tint=["#000", .15])),
    B("Months pass. Layer after layer, the pyramid *grows*.",
      S(*site(.55, px=960, pw=1300, top=760, palms=(150, 1780), workers=24, anim=mv("built", .55, .8)), label="MONTHS LATER", zoom=(1.0, 1.06))),
    B("Every sledge has a water carrier now. Every cut gets boiled water. Nobody whispers sorcerer *anymore*.",
      S(*haul(sx=520, gx=980, gang_n=5, wet=1, moving=True, built=.8, seed=11, front=[P(760, 1010, 1.1, item="jar", pose="hold", **EGY("#b9825a"))]), zoom=(1.0, 1.06))),
    B("Then, one hot morning, you climb the steepest ramp to check on the work. And you see the *rope*.",
      S(*ramp([rsledge(1250, w=420, h=280, rope=380, ropeY=-160), onramp(iniup, 650, sc=1.1, pose="walk")], built=.85), zoom=(1.0, 1.1), focus=[1000, 500])),
    B("It looks fine. But under the knot, somebody has cut it. Almost all the way *through*.",
      S(*fray(cut=.75), overlay="CUT.", overlayAt=.5, zoom=(1.0, 1.25))),
    B("Above you, held by that one rope, sits the biggest block of the *year*.",
      S(*ramp([rsledge(1250, w=420, h=280, rope=380, ropeY=-160, loop={"shake": 1.5})], built=.85), zoom=(1.0, 1.15), focus=[1250, 380])),
    B("Below it, a line of men. And a boy, carrying water. *Tef*.",
      S(*ramp([rsledge(1450, w=420, h=280, rope=300, ropeY=-160), onramp(tef, 900, sc=1.0, item="jar", pose="hold"),
               onramp(lambda x, y, **k: P(x, y, 1.0, **EGY("#8a5a3a"), **k), 680), onramp(lambda x, y, **k: P(x, y, 1.0, **EGY("#7a4f32"), **k), 520)], built=.85), zoom=(1.0, 1.12), focus=[900, 620])),
    B("The rope groans. Fibers pop, one by one. There's no time to warn *anyone*.",
      S(*fray(cut=.8, tight=True, anim=mv("cut", .8, .9)), zoom=(1.1, 1.3))),
    B("Count with me. *One*.",
      S(*fray(cut=.9, tight=True), overlay="1", overlayAt=.3, zoom=(1.3, 1.4), vignette=.6)),
    B("*Two*.",
      S(*fray(cut=.94, tight=True), overlay="2", overlayAt=.1, zoom=(1.4, 1.5), vignette=.65)),
    B("*Three*.",
      S(*fray(cut=.98, tight=True), overlay="3", overlayAt=.1, zoom=(1.5, 1.6), vignette=.7)),
    B("The rope *breaks*.",
      S(*fray(snapped=True), overlay="SNAP.", overlayAt=.05, zoom=(1.3, 1.0), shake=10)),
]

# ===================== CHAPTER 4 =====================
P4 = [
    B("The biggest block of the year is sliding down the ramp. Straight at *Tef*.",
      S(*ramp([rsledge(1100, w=420, h=280, moving=True, anim=[mv("x", 1500, 1100), mv("y", YAT(1500), YAT(1100))]), onramp(tef, 600, sc=1.05, item="jar", pose="scared")], built=.85), zoom=(1.15, 1.0), shake=6, focus=[900, 600])),
    B("And you know one thing about sand that nobody else *knows*.",
      S(*ramp(built=.85), close(iniup, 860, shock=True), zoom=(1.0, 1.12))),
    B("Wet sand helps a sledge slide. Dry sand *stops* it.",
      S(*site(.85, palms=(), extra=[E("sledge", x=760, y=1040, w=520, h=330, pile=1.6)]), overlay="DRY SAND STOPS IT.", overlayAt=.45, zoom=(1.0, 1.15), focus=[1150, 900])),
    B("You sprint down the ramp, and you kick a pile of dry sand off the edge, right into its *path*.",
      S(*ramp([rsledge(1250, w=420, h=280, moving=True, anim=[mv("x", 1350, 1250), mv("y", YAT(1350), YAT(1250))]), onramp(iniup, 900, sc=1.15, pose="run", facing="right"),
               E("dustcloud", x=1120, y=YAT(1120), scale=.7)], built=.85), zoom=(1.0, 1.12), shake=4)),
    B("Then you jam your lever under the runner, and you hang on with all your *weight*.",
      S(*ramp([rsledge(1150, w=420, h=280, pile=1.2), onramp(iniup, 820, sc=1.15, item="beam", pose="raise")], built=.85), zoom=(1.05, 1.2), focus=[1000, 640], shake=5)),
    B("The sledge digs in. Sand sprays everywhere. It *grinds*.",
      S(*ramp([rsledge(1080, w=420, h=280, pile=1.6, moving=True, anim=[mv("x", 1150, 1080, 0, .7, "out"), mv("y", YAT(1150), YAT(1080), 0, .7, "out")]), E("dustcloud", x=900, y=YAT(900), scale=1.2)], built=.85), zoom=(1.1, 1.2), shake=8, focus=[1000, 600])),
    B("And it stops. One hand away from Tef's *feet*.",
      S(*ramp([rsledge(1000, w=420, h=280, pile=1.6), onramp(tef, 760, sc=1.1, pose="crouch", shock=True)], built=.85), overlay="ONE HAND AWAY.", overlayAt=.4, zoom=(1.2, 1.35), focus=[880, 640])),
    B("Everybody runs to the rope. The end isn't torn. It's clean. Somebody cut it with a *knife*.",
      S(*fray(snapped=True), zoom=(1.0, 1.3), focus=[820, 544])),
    B("And hanging from Kenu's belt is a copper knife, with palm fibers still stuck to the *blade*.",
      S(*fray(snapped=True, knife=True), zoom=(1.2, 1.6), focus=[560, 800])),
    B("Hemiunu doesn't need a trial. He just looks at Kenu. And Kenu looks at the *ground*.",
      S(*site(.85, palms=()), close(hem, 1000, facing="left", angry=True), zoom=(1.0, 1.1))),
    B("Kenu is sent south, to the far quarries. To cut stone for the rest of his *life*.",
      S(*site(.85, palms=(150,), extra=[guard(1000, 1010, 1.15, pose="walk", item="spear", facing="left", anim=[mv("x", 1200, 700)]), kenu(820, 1010, 1.3, pose="walk", bound=True, facing="left", anim=[mv("x", 1020, 520)])]), zoom=(1.0, 1.06))),
    B("Years pass. You grow up. Your voice gets deeper. Your arms get *stronger*.",
      S(*site(.95, palms=(1700,)), iniup(860, 1020, 1.45, smile=True, item="staff", pose="hold"), label="YEARS LATER", zoom=(1.0, 1.08))),
    B("You teach every gang on the site your tricks. Wet sand. Levers. Boiled water. Clean *linen*.",
      S(*haul(sx=600, gx=1060, gang_n=5, wet=1, moving=True, built=.95, seed=13, front=[iniup(300, 1020, 1.3, item="staff", pose="point")]), zoom=(1.0, 1.06))),
    B("Tef grows up too. He never forgets who saved him, and he works at your side, every *day*.",
      S(*site(.95, palms=(), extra=[iniup(780, 1010, 1.3, smile=True), P(1080, 1010, 1.3, smile=True, **dict(EGY("#b9825a"), hat="headband", capColor="#e8b23a"))]), zoom=(1.0, 1.1))),
    B("And one day, the last stone goes on *top*.",
      S(*site(1, casing=True, px=960, pw=1200, top=760, kind="dawn", palms=(150, 1780)), zoom=(1.0, 1.3), focus=[960, 300])),
    B("The Great Pyramid shines white in the sun, like a mountain made of *light*.",
      S(*site(1, casing=True, px=960, pw=1500, top=800, palms=(140, 1800), workers=0), zoom=(1.15, 1.0))),
    B("For almost four thousand years, nothing people build anywhere on Earth will be *taller*.",
      S(*site(1, casing=True, px=960, pw=1300, top=800, kind="sunset", palms=(140,), extra=[E("mud_houses", x=1300, y=940, count=3, seed=2, scale=.6)]), overlay="NOTHING TALLER.", overlayAt=.5, zoom=(1.0, 1.08))),
    B("On the very last day, you walk alone into the narrow passage, with a torch and a copper *chisel*.",
      S(E("passage_in", lamps=False, dark=.25), iniup(880, 1040, 1.4, item="torch", pose="hold", anim=[mv("x", 780, 900)]), zoom=(1.0, 1.1), focus=[900, 560])),
    B("Low on the wall, you scratch a tiny drawing. A jar. A *sledge*.",
      S(*mark(hand=True, reveal=.1, animProps=["reveal"], anim=[mv("reveal", .1, .5)]), zoom=(1.0, 1.08))),
    B("And a little man, pouring *water*.",
      S(*mark(hand=True, reveal=.5, animProps=["reveal"], anim=[mv("reveal", .5, 1)]), zoom=(1.08, 1.15))),
    B("And your hand *freezes*.",
      S(*mark(hand=True), zoom=(1.2, 1.45), focus=[880, 520], vignette=.6)),
    B("You've seen this drawing before. Four and a half thousand years from *now*.",
      S(*mark(old=True, light=True), zoom=(1.2, 1.35), tint=["#1a2a4a", .2])),
    B("It was the last thing you saw, in your old life, before you *died*.",
      S(E("passage_in", dark=.45), tour(900, 1040, 1.4, pose="kneel", shock=True), zoom=(1.1, 1.25), tint=["#7a0000", .2], focus=[900, 700])),
    B("It was never somebody else's drawing. It was always *yours*.",
      S(*mark(), overlay="IT WAS YOURS.", overlayAt=.45, zoom=(1.0, 1.2), focus=[880, 520])),
    B("In twenty fourteen, scientists tested the trick in a lab. With the right amount of water, the pull needed dropped by about *half*.",
      S(E("pour_closeup", x=960, y=544, pile=.1, wet=.9), label="2014", overlay="ABOUT HALF.", overlayAt=.6, zoom=(1.0, 1.08))),
    B("Maybe you were never really a nobody. Maybe you were the reason they *knew*.",
      S(*site(1, casing=True, px=1200, pw=1100, top=760, kind="sunset", palms=(1800,), extra=[iniup(560, 1020, 1.35, smile=True, item="staff", pose="hold")]), zoom=(1.0, 1.1), focus=[700, 600])),
    B("If you want another story like this, subscribe. A new one comes out every day.",
      S(*site(1, casing=True, px=960, pw=1300, top=780, kind="sunset", palms=(150, 1780)), zoom=(1.0, 1.06))),
]

youtube = {
    "title": "I Woke Up in Ancient Egypt and Knew How They Built the Pyramids | Reborn as Nobody",
    "description": ("You die on vacation in Giza and wake up 4,500 years earlier as Ini, a fourteen-year-old water boy hauling stone for the Great Pyramid. "
                    "The sledge is stuck, the foreman has a stick, and you know a trick nobody will prove until 2014: wet sand. "
                    "Then come germs, a lever, a vizier, a cut rope, and a drawing on a wall you have seen before. "
                    "A fictional animated story in a real place: ancient Egypt, the Great Pyramid of Khufu.\n\n"
                    "What modern trick would you use first if you woke up in ancient Egypt? 👇\n\n"
                    "Reborn as Nobody: you die today and wake up as a nobody in another age, with everything you know now. A new animated story every day. Subscribe so you don't miss the next one.\n\n"
                    "#animation #storytime #whatwouldyoudo"),
    "tags": ["reborn as nobody", "ancient egypt", "great pyramid", "how the pyramids were built", "pyramid secret", "time travel story",
             "animated story", "storytime", "what would you do", "egypt story"],
    "thumb": {"part": 1, "beat": 1, "t": 0.6, "text": "I KNEW THE SECRET",
              "scene": S(*sky("day", sx=1700, sy=140), E("desert", top=720, seed=3), E("pyramid", x=1400, y=760, w=1000, built=.55, ramp=True, workers=10),
                         E("sledge", x=420, y=1000, w=420, h=280, wet=1, rope=False), ini(950, 1500, 2.6, item="jar", pose="hold", shock=True), zoom=(1.0, 1.0), vignette=.15)},
}
ep = {"episode": 9, "title": "The Pyramid Secret",
      "series": {"name": "REBORN AS NOBODY", "label": "EGYPT · 2560 BC", "file": "Story_009_The_Pyramid_Secret",
                 "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "REBORN AS NOBODY"},
      "youtube": youtube,
      "summary": "Fiction in a real setting. A tourist dies in the Great Pyramid's passage after seeing a tiny scratched drawing (jar, sledge, man pouring water) and wakes up c. 2560 BC as Ini, 14, water boy of the gang 'Friends of Khufu' (paid in bread and beer). Wet sand frees a stuck sledge; foreman Kenu takes the credit and threatens him. Germs: boiled water, honey, linen save old Meru. A lever frees Meru's son Tef; vizier Hemiunu arrives, Kenu calls Ini a sorcerer. Test: 12-knot rope (3-4-5 right angle) and north from the circling stars; Ini becomes Overseer of the Water. Kenu cuts a ramp rope; dry sand + lever stop the block a hand from Tef; copper knife with fibres; Kenu sent to the quarries. Pyramid finished in white casing. Twist: on the last day Ini scratches the same drawing in the passage — it was always his. Fact: 2014 lab test, wet sand about halves the pull.",
      "parts": [{"beats": P1}, {"beats": P2}, {"beats": P3}, {"beats": P4}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "episode.json"), "w"), indent=1, ensure_ascii=False)
tot = 0
for i, p in enumerate(ep["parts"]):
    n = sum(len(b["text"].split()) for b in p["beats"]); tot += n
    print(f"chapter {i + 1}: {len(p['beats'])} beats, {n} words")
print("total words", tot)
