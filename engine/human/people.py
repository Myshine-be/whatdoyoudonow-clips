"""Who is who: shape recipe per person. Same recipe = same face, hair and clothes in every scene (story continuity).
look = colours for people.js: map (skin texture), tone, iris, hair {root, tip}, brow, cloth {print | color}, trim"""
LATIN = {"asian": .5, "caucasian": .35, "african": .15}
def man(seed, det, hair, look, **k): return dict(sex=1, age={"young": .75, "old": .25}, muscle=.25, weight=-.1, ideal=.3, race=LATIN, clothes="man", dress=dict(seed=seed), hair=dict(n=11000, points=9, clumps=900, wave=.002, part=-.03, **hair), brow=1.35, seed=seed, details=det, look=dict(map="man", hairC="#0d0906", brow="#1c130d", iris="#3a2415", hair=dict(root="#0c0806", tip="#1d1510"), **look), **k)
PEOPLE = {
  "juliane": dict(sex=0, age={"young": .72, "child": .28}, muscle=-.2, weight=-.2, ideal=.5, flat=1, race={"caucasian": 1}, clothes="dress", dress={}, hair=dict(n=13000, len=.40), look=dict(shoes=True), details={
    "head/head-oval": .3, "eyes/l-eye-scale-incr": .25, "nose/nose-scale-horiz-decr": .3, "nose/nose-point-width-decr": .25, "nose/nose-hump-decr": .3, "chin/chin-bones-decr": .2, "mouth/mouth-lowerlip-volume-incr": .15, "eyebrows/eyebrows-trans-up": .1, "cheek/l-cheek-volume-incr": .15, "neck/neck-scale-horiz-decr": .2}),
  "maria": dict(sex=0, age={"young": .7, "old": .3}, muscle=-.1, weight=.1, ideal=.4, flat=.7, race={"caucasian": 1}, clothes="dress", dress=dict(sleeve=.16, below_knee=.05), hair=dict(n=12000, len=.20, wave=.007, part=-.02), seed=5, look=dict(map="mother", iris="#6a5a40", hairC="#2a1c12", hair=dict(root="#33241a", tip="#6a4c34"), cloth=dict(print=None, color="#3f6670"), trim="#e8dcc4"), details={
    "head/head-round": .25, "nose/nose-scale-vert-incr": .15, "chin/chin-width-incr": .15, "mouth/mouth-scale-horiz-incr": .15, "head/head-age-incr": .2}),
  "dad": dict(sex=1, age={"young": .35, "old": .65}, muscle=0, weight=.05, ideal=.3, race={"caucasian": 1}, clothes="man", dress=dict(seed=21), hair=dict(n=11000, points=9, clumps=900, wave=.002, part=-.03, len=.04), brow=1.1, seed=21, details={"head/head-rectangular": .3, "nose/nose-scale-vert-incr": .3, "head/head-age-incr": .3}, look=dict(map="man", tone="#fff2ea", hairC="#5a5048", brow="#6a5c50", iris="#5a7488", hair=dict(root="#5c544c", tip="#8a8178"), cloth=dict(print=None, color="#8a8a6a"), trim="#7a7a5c", trousers="#5a5240")),
  "m1": man(11, {"head/head-square": .4, "nose/nose-width2-incr": .3, "chin/chin-bones-incr": .2}, dict(len=.045), dict(cloth=dict(print=None, color="#b39a6e"), trim="#a48c62")),
  "m2": man(12, {"head/head-round": .45, "nose/nose-scale-horiz-incr": .25, "cheek/l-cheek-bones-incr": .3}, dict(len=.06), dict(cloth=dict(print=None, color="#6f8590"), trim="#647a85")),
  "m3": man(13, {"head/head-rectangular": .4, "nose/nose-hump-incr": .35, "mouth/mouth-scale-horiz-incr": .2}, dict(len=.035), dict(cloth=dict(print=None, color="#9a5238"), trim="#8a4830")),
  # ---- Apollo 13 (1970). Long sleeves; art = what is sewn or worn on the shirt (people.js, shirtArt) ----
  "lovell": man(31, {"head/head-rectangular": .35, "head/head-age-incr": .25, "nose/nose-scale-vert-incr": .2, "forehead/forehead-scale-vert-incr": .25, "chin/chin-width-incr": .15}, dict(len=.034), dict(tone="#fff0e6", art="astro", cloth=dict(print=None, color="#aaa9a4"), trim="#aaa9a4", trousers="#a5a49e"), long=.485, white=1),
  "haise": man(32, {"head/head-round": .3, "nose/nose-scale-horiz-incr": .15, "cheek/l-cheek-volume-incr": .2, "chin/chin-bones-decr": .1}, dict(len=.030), dict(tone="#fff2e8", art="astro", cloth=dict(print=None, color="#aaa9a4"), trim="#aaa9a4", trousers="#a5a49e"), long=.485, white=1),
  "swigert": man(33, {"head/head-square": .45, "chin/chin-width-incr": .3, "chin/chin-bones-incr": .25, "mouth/mouth-scale-horiz-incr": .15}, dict(len=.042), dict(tone="#ffeee2", art="astro", cloth=dict(print=None, color="#aaa9a4"), trim="#aaa9a4", trousers="#a5a49e"), long=.485, white=1),
  "flight": man(34, {"head/head-square": .35, "head/head-age-incr": .15, "chin/chin-bones-incr": .3, "nose/nose-width2-incr": .15}, dict(len=.016), dict(tone="#ffeee4", art="vest", cloth=dict(print=None, color="#b4b1a6"), trim="#b4b1a6", trousers="#2c2e36"), long=.485, white=1),
  "ctrl1": man(35, {"head/head-oval": .3, "head/head-age-incr": .1, "nose/nose-hump-incr": .2}, dict(len=.040), dict(tone="#fff2ea", art="tie", glasses=True, cloth=dict(print=None, color="#b2b0a6"), trim="#b2b0a6", trousers="#33363e"), long=.485, white=1),
  "ctrl2": man(36, {"head/head-round": .4, "chin/chin-width-incr": .2, "cheek/l-cheek-volume-incr": .3}, dict(len=.028), dict(tone="#ffece0", art="tie2", cloth=dict(print=None, color="#a9b0b8"), trim="#a9b0b8", trousers="#4a4238"), long=.485, white=1),
}
_H = {"lovell": ("#33251a", "#523c2a", "#5a7086"), "haise": ("#1f1610", "#3a2a1e", "#5c6a58"), "swigert": ("#3e2d1c", "#66502f", "#54788c"), "flight": ("#4a3a26", "#75603f", "#66808e"), "ctrl1": ("#17100c", "#2c2018", "#4a3a2a"), "ctrl2": ("#40362b", "#665845", "#6a7a80")}
for _n, (_a, _b, _i) in _H.items():
    _c = PEOPLE[_n]; _c["race"] = {"caucasian": 1}; _c["dress"]["sleeve"] = _c.pop("long"); _c.pop("white"); _c["look"].update(hairC=_a, brow=_a, iris=_i, hair=dict(root=_a, tip=_b))

# ---- Alcatraz (1962). Prisoners in blue work shirts, a guard in grey uniform, an agent in shirt and tie. Own faces, no portraits of the real men ----
_IN = dict(cloth=dict(print=None, color="#5d7690"), trim="#516a84", trousers="#38465c", art="denim", collarColor="#6d88a6")
_AL = {
  "morris": (41, {"head/head-rectangular": .3, "chin/chin-bones-incr": .25, "cheek/l-cheek-bones-incr": .25, "nose/nose-scale-vert-incr": .15}, .040, "#fff0e4", ("#1d140e", "#38281c", "#6d6248"), _IN),
  "john": (42, {"head/head-square": .35, "chin/chin-width-incr": .25, "nose/nose-width2-incr": .15}, .048, "#ffeee0", ("#3a2a1b", "#5e462e", "#5f7c92"), _IN),
  "clarence": (43, {"head/head-oval": .3, "nose/nose-scale-horiz-incr": .15, "mouth/mouth-scale-horiz-incr": .2, "chin/chin-width-incr": .1}, .036, "#ffece0", ("#33241a", "#543d2a", "#5a7488"), _IN),
  "west": (44, {"head/head-round": .35, "cheek/l-cheek-volume-incr": .2, "nose/nose-hump-incr": .25}, .030, "#fff0e6", ("#15100c", "#2c221a", "#4c4030"), _IN),
  "guard": (45, {"head/head-square": .4, "head/head-age-incr": .2, "chin/chin-width-incr": .25, "nose/nose-scale-vert-incr": .2}, .018, "#ffece0", ("#43382c", "#6a5a48", "#5a6c7c"), dict(cloth=dict(print=None, color="#70757a"), trim="#666b70", trousers="#3b3f46", art="guard", cap=True)),
  "agent": (46, {"head/head-rectangular": .4, "head/head-age-incr": .3, "chin/chin-bones-incr": .2}, .026, "#fff0e4", ("#4a443e", "#7d746a", "#66747e"), dict(cloth=dict(print=None, color="#b4b2aa"), trim="#b4b2aa", trousers="#2c2e34", art="tie")),
}
for _n, (_s, _d, _l, _t, (_a, _b, _i), _k) in _AL.items():
    _c = PEOPLE[_n] = man(_s, _d, dict(len=_l), dict(_k)); _c["look"].update(tone=_t); _c["race"] = {"caucasian": 1}; _c["dress"]["sleeve"] = .485
    _c["look"].update(hairC=_a, brow=_a, iris=_i, hair=dict(root=_a, tip=_b))

# ---- THE LAST HEARTBEAT (Mo's own anime series, bible V3 of 27/12/2026). Drawn faces: large eyes, small nose, clean jaw. anime = recipe for render3d/anime.js ----
_E = {"eyes/l-eye-scale-incr": 1.5, "eyes/l-eye-height2-incr": .35, "eyes/l-eye-corner2-up": .5, "cheek/l-cheek-inner-decr": .3, "head/head-scale-vert-incr": .15, "eyes/l-eye-bag-decr": .6, "nose/nose-scale-horiz-decr": .7, "nose/nose-scale-depth-decr": .35, "nose/nose-point-width-decr": .6, "nose/nose-hump-decr": .4, "nose/nose-flaring-decr": .6, "nose/nose-volume-decr": .5, "mouth/mouth-lowerlip-volume-decr": .7, "mouth/mouth-upperlip-volume-decr": .8, "mouth/mouth-scale-horiz-decr": .25, "chin/chin-triangle": .45, "head/head-invertedtriangular": .35}
def _an(seed, age, muscle, weight, race, det, anime, eyes=1.0, **k): return dict(sex=1, age=age, muscle=muscle, weight=weight, ideal=.8, race=race, clothes="bare", dress=dict(seed=seed), brow=1.8, seed=seed, details={**{a: b * eyes for a, b in _E.items()}, **det}, look=dict(map="man", anime=anime), **k)
PEOPLE.update({
  "kael": _an(71, {"young": 1}, .75, -.55, {"asian": .5, "caucasian": .5}, {"torso/torso-vshape-incr": .5, "stomach/stomach-tone-incr": 1.0, "torso/torso-muscle-pectoral-incr": .4, "torso/torso-muscle-dorsi-incr": .4, "neck/neck-scale-horiz-decr": .1}, dict(skin="#c98f63", shade="#7c4b36", hair="#1d1817", hairHi="#b8743a", eye="#4a4038", style="kael", trousers="#57534c", boots="#3a332b", scar=True, wide=0, base=dict(slitL=.22, slitR=.22, browDnL=.30, browDnR=.30), tag="000021", wraps=True, band=True, belt="#6a5a48")),
  "reiji": _an(72, {"young": 1}, .75, -.5, {"asian": .55, "caucasian": .45}, {"head/head-scale-vert-incr": .25, "cheek/l-cheek-bones-incr": .5, "cheek/l-cheek-inner-decr": .3, "torso/torso-vshape-incr": .5, "stomach/stomach-tone-incr": 1.0, "torso/torso-muscle-dorsi-incr": .5, "eyes/l-eye-height2-incr": .35, "eyes/l-eye-corner2-up": .5}, dict(skin="#dfc0a0", shade="#92694f", hair="#17120f", hairHi="#b06a30", eye="#7f9c74", wide=0, base=dict(slitL=.42, slitR=.42, browDnL=.18, browDnR=.18), style="reiji", trousers="#2c2926", boots="#15120f", tag="000007", belt="#1c1816"), eyes=.85),
  "razen": _an(73, {"young": .8, "old": .2}, 1.0, .95, {"african": .8, "caucasian": .2}, {"chin/chin-triangle": 0, "head/head-invertedtriangular": 0, "head/head-square": .7, "chin/chin-width-incr": .6, "chin/chin-bones-incr": .5, "neck/neck-scale-horiz-incr": .7, "torso/torso-muscle-pectoral-incr": .8, "torso/torso-muscle-dorsi-incr": .8, "torso/torso-scale-horiz-incr": 1.0, "torso/torso-vshape-incr": .5, "torso/torso-scale-depth-incr": .6}, dict(skin="#74462c", shade="#3a2119", hair="#d8cfc0", hairHi="#ffffff", eye="#5a3420", wide=0, base=dict(slitL=.30, slitR=.30, browDnL=.40, browDnR=.40), style="razen", trousers="#5e5a50", boots="#2c2620", tag="000472", tribal=True), eyes=.35),
})

# ---- WHAT WOULD YOU DO #1, the trunk (28/12/2026). Invented people. "you" wears the red coat, the whistler is an old man with a kind face, "brute" carries you ----
_WW = {
  "you": (81, {"head/head-oval": .35, "nose/nose-scale-horiz-decr": .15, "chin/chin-bones-incr": .15, "cheek/l-cheek-bones-incr": .15}, .055, "#ffeee4", ("#2a1b12", "#4e3623", "#5b7466"), dict(cloth=dict(print=None, color="#a5161b"), trim="#7d1015", trousers="#2b3443", art="coat", collarColor="#8f1217"), {"young": 1}),
  "whistler": (82, {"head/head-round": .3, "head/head-age-incr": .5, "nose/nose-scale-vert-incr": .2, "cheek/l-cheek-volume-incr": .25}, .034, "#fff0e6", ("#9a958c", "#d4cfc4", "#6d8a99"), dict(cloth=dict(print=None, color="#4a4236"), trim="#3d362c", trousers="#2a2824", art="denim", collarColor="#5a5142"), {"old": .85, "young": .15}),
  "brute": (83, {"head/head-square": .5, "chin/chin-width-incr": .4, "nose/nose-width2-incr": .3}, .014, "#f4dccb", ("#1a1512", "#2c241e", "#4b4a44"), dict(cloth=dict(print=None, color="#23262a"), trim="#1c1e21", trousers="#1d1f22", art="denim", collarColor="#2b2e32"), {"young": .5, "old": .5}),
}
for _n, (_s, _d, _l, _t, (_a, _b, _i), _k, _age) in _WW.items():
    _c = PEOPLE[_n] = man(_s, _d, dict(len=_l), dict(_k)); _c["look"].update(tone=_t, hairC=_a, brow=_a, iris=_i, hair=dict(root=_a, tip=_b)); _c["race"] = {"caucasian": .9, "asian": .1}; _c["dress"]["sleeve"] = .485; _c["age"] = _age
PEOPLE["brute"].update(muscle=.7, weight=.5)

# OPTION C (31/12/2026): "you" without clothes; the hips stay covered by a shell with foam
PEOPLE["youbare"] = {**PEOPLE["you"], "clothes": "swim"}
