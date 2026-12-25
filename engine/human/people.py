"""Who is who: shape recipe per person. Same recipe = same face, hair and clothes in every scene (story continuity).
look = colours for people.js: map (skin texture), tone, iris, hair {root, tip}, brow, cloth {print | color}, trim"""
LATIN = {"asian": .5, "caucasian": .35, "african": .15}
def man(seed, det, hair, look, **k): return dict(sex=1, age={"young": .75, "old": .25}, muscle=.25, weight=-.1, ideal=.3, race=LATIN, clothes="man", dress=dict(seed=seed), hair=dict(n=11000, points=9, clumps=900, wave=.002, part=-.03, **hair), brow=1.35, seed=seed, details=det, look=dict(map="man", hairC="#0d0906", brow="#1c130d", iris="#3a2415", hair=dict(root="#0c0806", tip="#1d1510"), **look), **k)
PEOPLE = {
  "juliane": dict(sex=0, age={"young": .72, "child": .28}, muscle=-.2, weight=-.2, ideal=.5, flat=1, race={"caucasian": 1}, clothes="dress", dress={}, hair=dict(n=13000, len=.40), look=dict(shoes=True), details={
    "head/head-oval": .3, "eyes/l-eye-scale-incr": .25, "nose/nose-scale-horiz-decr": .3, "nose/nose-point-width-decr": .25, "nose/nose-hump-decr": .3, "chin/chin-bones-decr": .2, "mouth/mouth-lowerlip-volume-incr": .15, "eyebrows/eyebrows-trans-up": .1, "cheek/l-cheek-volume-incr": .15, "neck/neck-scale-horiz-decr": .2}),
  "maria": dict(sex=0, age={"young": .7, "old": .3}, muscle=-.1, weight=.1, ideal=.4, flat=.7, race={"caucasian": 1}, clothes="dress", dress=dict(sleeve=.16, below_knee=.05), hair=dict(n=12000, len=.20, wave=.007, part=-.02), seed=5, look=dict(map="mother", iris="#6a5a40", hairC="#2a1c12", hair=dict(root="#33241a", tip="#6a4c34"), cloth=dict(print=None, color="#3f6670"), trim="#e8dcc4"), details={
    "head/head-round": .25, "nose/nose-scale-vert-incr": .15, "chin/chin-width-incr": .15, "mouth/mouth-scale-horiz-incr": .15, "head/head-age-incr": .2}),
  "m1": man(11, {"head/head-square": .4, "nose/nose-width2-incr": .3, "chin/chin-bones-incr": .2}, dict(len=.045), dict(cloth=dict(print=None, color="#b39a6e"), trim="#a48c62")),
  "m2": man(12, {"head/head-round": .45, "nose/nose-scale-horiz-incr": .25, "cheek/l-cheek-bones-incr": .3}, dict(len=.06), dict(cloth=dict(print=None, color="#6f8590"), trim="#647a85")),
  "m3": man(13, {"head/head-rectangular": .4, "nose/nose-hump-incr": .35, "mouth/mouth-scale-horiz-incr": .2}, dict(len=.035), dict(cloth=dict(print=None, color="#9a5238"), trim="#8a4830")),
}
