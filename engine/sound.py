"""Sound bed for the story videos: ambience per set, effects per beat, background music. Everything is synthesised here (no samples, no licences).
make_bed(beats, total, out_wav): beats = [{"s3d":…, "dur":…, "t0":…, "sfx":[["arrow", .7], …]}]. mix(voice_wav, bed_wav, out_wav): bed ducks under the voice.
Effects: arrow, impact, bodyfall, whoosh, boom, heartbeat, thunder, step. Times are seconds inside the beat (arrow = the moment it hits)."""
import subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
BACK_DB = -2.0   # ambience + music, a touch softer (Mo, 24/12/2026); effects keep their level


def _f(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)


def _n(d): return int(round(d * SR))
def _t(d): return np.arange(_n(d)) / SR
def _norm(x, p=1.0): return x * p / (np.max(np.abs(x)) + 1e-9)


def _slow(rng, n, rate):   # smooth random curve 0..1
    k = max(4, int(n / SR * rate) + 4); y = rng.random(k); x = np.linspace(0, k - 1, n); i = np.minimum(x.astype(int), k - 2); f = x - i; f = f * f * (3 - 2 * f)
    return y[i] * (1 - f) + y[i + 1] * f


def wind(rng, d, strong=1.0):
    n = _n(d); w = rng.standard_normal(n); g = _slow(rng, n, .45); g2 = _slow(rng, n, .8)
    low = _f(w, 90, 420); mid = _f(w, 380, 900); hi = _f(w, 900, 2600)
    return strong * (low * (.25 + .4 * g) + 1.6 * mid * (.25 + g ** 2) + 1.5 * hi * (.12 + (g * g2) ** 1.5))


def birds(rng, d):
    o = np.zeros(_n(d)); t = .8
    while t < d - .8:
        f0 = rng.uniform(2600, 4200)
        for k in range(rng.integers(2, 5)):
            L = rng.uniform(.06, .13); x = _t(L); s = np.sin(2 * np.pi * (f0 * x + rng.uniform(-6000, 6000) * x * x)) * np.sin(np.pi * x / L) ** 2; i = _n(t + k * .15)
            if i + len(s) < len(o): o[i:i + len(s)] += s * rng.uniform(.4, 1)
        t += rng.uniform(1.6, 4)
    return o


def crickets(rng, d):
    x = _t(d); return np.sin(2 * np.pi * 4300 * x) * (np.maximum(0, np.sin(2 * np.pi * 26 * x)) ** 2) * (np.sin(2 * np.pi * 1.1 * x) > .1) * .5


def fire(rng, d):
    n = _n(d); o = _f(rng.standard_normal(n), 60, 500) * (.35 + .3 * _slow(rng, n, 3)); 
    for _ in range(int(d * 14)):
        L = rng.uniform(.004, .03); i = rng.integers(0, max(1, n - _n(L) - 1)); c = rng.standard_normal(_n(L)) * np.exp(-_t(L) / (L / 5)); o[i:i + len(c)] += c * rng.uniform(.3, 2.2) ** 1.5
    return _f(o, 50, 7000)


def river(rng, d):
    n = _n(d); return _f(rng.standard_normal(n), 350, 3200) * (.6 + .4 * _slow(rng, n, 2)) + .5 * _f(rng.standard_normal(n), 150, 500)


def jungle(rng, d, night=False):
    """Rainforest: layers of insects that swell and fade, far calls that glide, frogs at night."""
    n = _n(d); x = _t(d); o = np.zeros(n)
    for f, a, r in ((3900, .5, 31), (5200, .8, 47), (6700, .45, 58)) if not night else ((2900, .7, 22), (4400, .8, 28), (5600, .4, 39)):
        o += a * (.25 + _slow(rng, n, .35)) * 3.2 * _f(rng.standard_normal(n), f * .93, f * 1.07) *  (.35 + .65 * np.maximum(0, np.sin(2 * np.pi * r * x + rng.random() * 6)) ** 1.5) * .35
    o += .7 * _f(rng.standard_normal(n), 3000, 9000) * (.12 + .25 * _slow(rng, n, .5))
    t = rng.uniform(.2, 1.5)
    while t < d - .7:
        if night:   # frogs
            L, q = .16, rng.integers(2, 6); f0 = rng.uniform(420, 900); y = _t(L); c = np.sin(2 * np.pi * f0 * y) * np.maximum(0, np.sin(2 * np.pi * 62 * y)) * np.sin(np.pi * y / L); st = .24
        else:   # birds that whoop
            L, q = rng.uniform(.16, .34), rng.integers(1, 4); f0 = rng.uniform(900, 2100); y = _t(L); c = np.sin(2 * np.pi * (f0 * y + rng.uniform(-1, 1) * 900 * y * y / L * .5)) * np.sin(np.pi * y / L) ** 1.5; c += .25 * np.sin(4 * np.pi * f0 * y) * np.sin(np.pi * y / L) ** 2; st = L + .1
        for k in range(q):
            i = _n(t + k * st)
            if i + len(c) < n: o[i:i + len(c)] += c * rng.uniform(.5, 1.0)
        t += rng.uniform(1.2, 3.2)
    return o


def rain(rng, d, hard=1.0):
    n = _n(d); o = _f(rng.standard_normal(n), 900, 7500) * (.8 + .25 * _slow(rng, n, 1.5)) + .7 * _f(rng.standard_normal(n), 200, 900)
    y = _t(.03)
    for _ in range(int(d * 45 * hard)):   # big drops on leaves
        i = rng.integers(0, max(1, n - len(y) - 1)); f = rng.uniform(500, 1700); o[i:i + len(y)] += rng.uniform(.8, 2.6) * np.sin(2 * np.pi * f * y) * np.exp(-y / .006)
    return o


def engines(rng, d, rough=0.0):   # propeller airliner from inside: blade tone, beating of the engines, air
    n = _n(d); x = _t(d); o = np.zeros(n)
    for f, a in ((68, 1), (68.7, .9), (136, .6), (137.3, .5), (204, .3), (272, .18), (411, .08)): o += a * np.sin(2 * np.pi * f * x + rng.random() * 6 + rough * 3 * _slow(rng, n, 5))
    return o * (1 - .35 * rough * _slow(rng, n, 6)) + 1.4 * _f(rng.standard_normal(n), 120, 1400) * (.6 + rough * _slow(rng, n, 7)) + rough * _f(rng.standard_normal(n), 600, 3500) * _slow(rng, n, 11) ** 3 * 3


def fallwind(rng, d):   # air past the ears at 200 km/h
    n = _n(d); w = rng.standard_normal(n); g = _slow(rng, n, 5); return 1.6 * _f(w, 70, 380) * (.6 + .5 * g) + 1.3 * _f(w, 380, 1500) * (.5 + .7 * _slow(rng, n, 3)) + .55 * _f(w, 1500, 6000) * (.3 + g ** 2)


def under(rng, d):
    n = _n(d); o = _f(rng.standard_normal(n), 40, 260) * (.6 + .4 * _slow(rng, n, 1)); t = .2
    while t < d - .3:
        y = _t(.09); f = rng.uniform(380, 800); i = _n(t); b = np.sin(2 * np.pi * (f * y + 2600 * y * y)) * np.sin(np.pi * y / .09) ** 2
        if i + len(b) < n: o[i:i + len(b)] += b * rng.uniform(.05, .22)
        t += rng.uniform(.07, .5)
    return o


def fx_thunder(rng):
    x = _t(3.2); n = len(x); cr = _f(rng.standard_normal(n), 500, 6000) * np.exp(-x / .07) * (1 + 2 * (_slow(rng, n, 60) > .7)); lo = _f(rng.standard_normal(n), 35, 220) * np.exp(-x / .95) * (.4 + .8 * _slow(rng, n, 7)) * np.minimum(1, x / .02)
    return _norm(np.tanh(2 * (.55 * _norm(cr) + 1.1 * _norm(lo))))


def fx_drip(rng):   # one drop into still water
    x = _t(.34); f = 900 + 1500 * (x / .34) ** .6; return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / .055) * np.minimum(1, x / .003) + .25 * _f(rng.standard_normal(len(x)), 1500, 6000) * np.exp(-x / .01))


def fx_splash(rng):
    x = _t(1.0); n = len(x); return _norm(_f(rng.standard_normal(n), 350, 5500) * np.exp(-x / .2) * np.minimum(1, x / .015) * (.5 + _slow(rng, n, 30)) + .6 * _f(rng.standard_normal(n), 90, 420) * np.exp(-x / .11))


def fx_wings(rng):   # heavy wing beats, three of them
    o = np.zeros(_n(1.5)); y = _t(.3)
    for k, g in enumerate((1, .85, .6)): i = _n(.38 * k); o[i:i + len(y)] += g * _f(rng.standard_normal(len(y)), 110, 1300) * np.sin(np.pi * y / .3) ** 2.2
    return _norm(o)


def fx_plane(rng):   # small search plane passes overhead (1.7 s until it is above you)
    d = 3.6; x = _t(d); u = (x - 1.7) / .9; f = 98 * (1 + .055 * -np.tanh(u)); ph = 2 * np.pi * np.cumsum(f) / SR; o = sum(np.sin(ph * h + h) / h ** .8 for h in range(1, 12)); o = _f(o, 80, 2400) + .8 * _f(rng.standard_normal(len(x)), 150, 1400)
    return _norm(o / (1 + 1.4 * u * u) * np.minimum(1, x / .3) * np.minimum(1, (d - x) / .8))


def fx_rip(rng):   # the plane breaks: metal tears, then a low blow
    x = _t(2.0); n = len(x); a = _f(rng.standard_normal(n), 300, 5200) * (_slow(rng, n, 38) ** 2.5) * np.exp(-x / .5) * np.minimum(1, x / .03); f = 210 - 90 * x / 2 + 40 * np.sin(2 * np.pi * 9 * x); g = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 6 * np.exp(-x / .45)
    b = np.sin(2 * np.pi * 41 * x) * np.exp(-x / .5); return _norm(np.tanh(2.2 * (_norm(a) + .5 * _f(g, 250, 3000) + .8 * b)))


def fx_leaves(rng):   # through leaves and small branches
    x = _t(.8); n = len(x); return _norm(_f(rng.standard_normal(n), 1300, 8000) * np.sin(np.pi * x / .8) * _slow(rng, n, 26) ** 2)


def fx_burn(rng):   # sting: the fuel hisses in the wound
    x = _t(1.3); n = len(x); return _norm(_f(rng.standard_normal(n), 2600, 10000) * np.exp(-x / .4) * np.minimum(1, x / .05) * (.6 + .6 * _slow(rng, n, 40)))


def fx_pour(rng):
    x = _t(1.2); n = len(x); o = _f(rng.standard_normal(n), 500, 2600) * .4 * _slow(rng, n, 14); y = _t(.06)
    for _ in range(26): i = rng.integers(0, n - len(y)); f = rng.uniform(420, 1100); o[i:i + len(y)] += np.sin(2 * np.pi * (f * y + 3500 * y * y)) * np.sin(np.pi * y / .06) ** 2 * .5
    return _norm(o * np.sin(np.pi * x / 1.2) ** .5)


def fx_bags(rng):   # luggage tumbles out of the racks
    o = np.zeros(_n(1.6))
    for k in range(6): h = fx_bodyfall(rng); i = _n(rng.uniform(0, .85)); o[i:i + len(h)] += h[:len(o) - i] * rng.uniform(.35, 1)
    return _norm(o)


def fx_arrow(rng):   # flies past the ear, then hits: the hit is at 0.55 s
    d = .55; x = _t(d); e = (x / d) ** 3; air = _f(rng.standard_normal(len(x)), 1100, 5200) * e; flut = np.sin(2 * np.pi * 47 * x) * .35 + .65
    hit = fx_impact(rng); o = np.zeros(len(x) + len(hit)); o[:len(x)] = _norm(air * flut, .75); o[len(x):] += hit
    return o, d


def fx_impact(rng):
    x = _t(.55); th = np.sin(2 * np.pi * (62 * x + 70 * .05 * (1 - np.exp(-x / .05)))) * np.exp(-x / .11); cr = _f(rng.standard_normal(len(x)), 700, 3800) * np.exp(-x / .016); kn = _f(rng.standard_normal(len(x)), 160, 620) * np.exp(-x / .05)
    sh = np.sin(2 * np.pi * 188 * x) * np.exp(-x / .09) * (1 + .6 * np.sin(2 * np.pi * 31 * x)) * .25   # the shaft trembles
    return _norm(np.tanh(1.6 * (.8 * th + 1.2 * _norm(cr) + 1.3 * _norm(kn) + 1.6 * sh)))


def fx_bodyfall(rng):
    x = _t(.7); a = np.sin(2 * np.pi * (48 * x + 3 * (1 - np.exp(-x / .04)))) * np.exp(-x / .12); b = _f(rng.standard_normal(len(x)), 90, 700) * np.exp(-x / .07); c = _f(rng.standard_normal(len(x)), 1500, 6000) * np.exp(-x / .18) * .35
    o = _norm(np.tanh(1.5 * (.8 * a + 1.3 * _norm(b) + _norm(c) * .6))); j = _n(.13); o[j:] += .45 * o[:-j]; return _norm(o)


def fx_boom(rng):
    x = _t(2.4); return _norm(np.sin(2 * np.pi * (46 * x + 4 * (1 - np.exp(-x / .08)))) * np.exp(-x / .6) + .35 * _f(rng.standard_normal(len(x)), 60, 260) * np.exp(-x / .35) + .3 * np.sin(2 * np.pi * 92 * x) * np.exp(-x / .4))


def fx_whoosh(rng):
    x = _t(.7); return _norm(_f(rng.standard_normal(len(x)), 300, 2400) * np.sin(np.pi * x / .7) ** 3)


def fx_heart(rng):
    o = np.zeros(_n(1.0)); x = _t(.22); k = np.sin(2 * np.pi * (52 * x + 2 * (1 - np.exp(-x / .03)))) * np.exp(-x / .06) + .7 * np.sin(2 * np.pi * 156 * x) * np.exp(-x / .04) + .35 * np.sin(2 * np.pi * 310 * x) * np.exp(-x / .025)
    o[:len(k)] += k; i = _n(.27); o[i:i + len(k)] += .7 * k; return _norm(o)


def fx_bang(rng):   # the tank bursts: heard through the metal of the ship
    x = _t(2.6); n = len(x); b = np.sin(2 * np.pi * (38 * x + 5 * (1 - np.exp(-x / .06)))) * np.exp(-x / .5) + .7 * _f(rng.standard_normal(n), 60, 900) * np.exp(-x / .09); m = sum(np.sin(2 * np.pi * f * x + f) * np.exp(-x / t) * a for f, a, t in ((93, .5, .9), (171, .4, .7), (263, .25, .5), (418, .16, .35))); r = _f(rng.standard_normal(n), 200, 2600) * np.exp(-x / .7) * _slow(rng, n, 22) ** 3
    return _norm(np.tanh(2.2 * (_norm(b) + .6 * m + .5 * _norm(r))))


def fx_alarm(rng):   # master alarm: two tones, eight times a second changing
    x = _t(1.7); f = np.where((x * 2.5) % 1 < .5, 750, 2000) * 1.0; f = _f(f - 1375, None, 60) + 1375; o = np.sin(2 * np.pi * np.cumsum(f) / SR); return _norm(_f(o + .25 * np.sign(o), 500, 5000) * np.minimum(1, np.minimum(x / .01, (1.7 - x) / .25)))


def fx_switch(rng):   # toggle switch: two tiny clicks
    x = _t(.12); o = np.zeros(len(x)); y = _t(.03)
    for i, g in ((0, .6), (_n(.035), 1)): o[i:i + len(y)] += g * (_f(rng.standard_normal(len(y)), 1500, 8000) * np.exp(-y / .003) + .6 * np.sin(2 * np.pi * 2300 * y) * np.exp(-y / .006))
    return _norm(o)


def fx_powerdown(rng):
    x = _t(1.8); f = 40 + 260 * np.exp(-x / .6); return _norm(sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 5)) * np.exp(-x / .8))


def fx_powerup(rng):
    x = _t(1.8); f = 60 + 260 * (1 - np.exp(-x / .6)); return _norm(sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 5)) * np.minimum(1, x / .8) * np.minimum(1, (1.8 - x) / .5))


def fx_static(rng):   # radio noise with a beep in front
    x = _t(1.5); n = len(x); o = _f(rng.standard_normal(n), 700, 2900) * (.5 + .7 * _slow(rng, n, 30)) * np.minimum(1, np.minimum(x / .02, (1.5 - x) / .3)); y = _t(.16); o = _norm(o, .6); o[:len(y)] = .8 * np.sin(2 * np.pi * 2525 * y) * np.minimum(1, np.minimum(y, .16 - y) / .01); return _norm(o)


def fx_tape(rng):   # a strip pulled off the roll
    x = _t(.75); n = len(x); p = np.maximum(0, np.sin(2 * np.pi * np.cumsum(70 + 90 * x / .75) / SR)) ** 4; return _norm(_f(rng.standard_normal(n), 900, 7500) * (.35 + p) * np.sin(np.pi * x / .75) ** .6)


def fx_engine(rng):   # rocket engine felt through the walls
    x = _t(3.2); n = len(x); return _norm(np.tanh(1.8 * _norm(_f(rng.standard_normal(n), 32, 170) + .25 * _f(rng.standard_normal(n), 170, 900))) * np.minimum(1, x / .35) * np.minimum(1, (3.2 - x) / .9))


def shiphum(rng, d, p=1.0):   # fans and pumps of a small ship
    x = _t(d); n = len(x); return p * (sum(np.sin(2 * np.pi * f * x + f) * a for f, a in ((60, .5), (120, .4), (400, .16), (800, .05))) * (.9 + .1 * _slow(rng, n, .7)) + .9 * _f(rng.standard_normal(n), 180, 1700) * .5) + .12 * _f(rng.standard_normal(n), 60, 400)


def roomtone(rng, d):   # control room: air, faint typing
    n = _n(d); o = _f(rng.standard_normal(n), 90, 900); y = _t(.02); k = np.zeros(n)
    for _ in range(int(d * 5)): i = rng.integers(0, max(1, n - len(y))); k[i:i + len(y)] += _f(rng.standard_normal(len(y)), 1800, 7000)[:n - i] * np.exp(-y / .004) * rng.uniform(.3, 1)
    return _norm(o) * .5 + _norm(k + 1e-9 * rng.standard_normal(n)) * .35


def reentry(rng, d):
    n = _n(d); w = rng.standard_normal(n); return _norm(_f(w, 35, 260)) * .8 + _norm(_f(w, 260, 1900) * (.4 + .9 * _slow(rng, n, 9))) * .5


def fx_step(rng, ground="gravel"):
    L = .2; x = _t(L); lo, hi, dc = {"snow": (700, 4500, .06), "grass": (1200, 6000, .045)}.get(ground, (500, 5000, .035)); s = _f(rng.standard_normal(len(x)), lo, hi) * np.exp(-x / dc) * np.minimum(1, x / .008)
    return _norm(s * (.4 + (rng.random(len(x)) > .6)) + .5 * np.sin(2 * np.pi * 75 * x) * np.exp(-x / .03))


def fx_clash(rng):   # sword on sword / shield: inharmonic steel ring + a short hit
    y = _t(1.1); o = np.zeros(len(y)); b = rng.uniform(.9, 1.12)
    for f, a, d in ((1180, .5, .16), (2210, .8, .24), (3340, .7, .2), (4470, .5, .13), (5930, .35, .09), (7400, .2, .06)): o += a * np.sin(2 * np.pi * f * b * y * (1 + rng.uniform(-.01, .01)) + rng.random() * 6) * np.exp(-y / d)
    h = _f(rng.standard_normal(len(y)), 900, 7000) * np.exp(-y / .012); return _norm((o * .3 + h * .9) * np.minimum(1, y / .0008))


def fx_hoof(rng, soft=1.0):   # one hoof on turf: low thud + a little earth
    y = _t(.2); return _norm(np.sin(2 * np.pi * (72 * y + 1.5 * (1 - np.exp(-y / .02)))) * np.exp(-y / .042) + .45 * soft * _f(rng.standard_normal(len(y)), 250, 1500) * np.exp(-y / .028))


def fx_creak(rng):   # big wooden beam under load
    y = _t(1.2); f = 95 + 60 * np.sin(2 * np.pi * .7 * y) + 25 * np.sin(2 * np.pi * 3.1 * y); ph = np.cumsum(f) / SR; p = np.maximum(0, np.sin(2 * np.pi * ph)) ** 14; return _norm(_f(p * (1 + .6 * rng.standard_normal(len(y))), 180, 2600) * np.sin(np.pi * y / 1.2) ** .7)


def fx_anvil(rng):   # hammer on an anvil: hard hit, long clear ring
    y = _t(1.6); o = sum(a * np.sin(2 * np.pi * f * y + rng.random() * 6) * np.exp(-y / d) for f, a, d in ((1420, .6, .5), (2960, 1, .42), (4310, .6, .25), (6120, .35, .14))); return _norm(o * .5 + _f(rng.standard_normal(len(y)), 700, 6000) * np.exp(-y / .01))


def fx_coins(rng):   # a handful of silver coins on wood
    o = np.zeros(_n(1.3)); y = _t(.28)
    for k in range(17): i = _n(rng.random() ** 1.5 * .9); f = rng.uniform(3600, 7800); o[i:i + len(y)] += rng.uniform(.3, 1) * (np.sin(2 * np.pi * f * y) + .5 * np.sin(2 * np.pi * f * 1.53 * y)) * np.exp(-y / rng.uniform(.03, .08))
    return _norm(o)


# ---- WHAT WOULD YOU DO #1, the trunk (own sounds, own tune) ----
def fx_whistle6(rng):   # an old man whistles: our own tune, five notes and then nothing (the sixth never comes)
    N = [(76, .34), (79, .34), (81, .60), (79, .30), (74, .85)]; T = sum(d for _, d in N) + .5; x = _t(T); f = np.zeros(len(x)); a = np.zeros(len(x)); t0 = .02
    for m, d in N:
        k = (x >= t0) & (x < t0 + d); u = x[k] - t0; f0 = 440 * 2 ** ((m - 69) / 12); f[k] = f0 * (1 - .035 * np.exp(-u / .035)); a[k] = np.minimum(1, u / .045) * np.minimum(1, np.maximum(0, d - u) / .07) * (.8 + .2 * np.sin(np.pi * u / d)); t0 += d
    f = np.where(f == 0, 600, f) * (1 + .010 * np.sin(2 * np.pi * 5.4 * x) * np.minimum(1, x / .5)); p = 2 * np.pi * np.cumsum(f) / SR; br = _f(rng.standard_normal(len(x)), 900, 5200)
    o = a * (np.sin(p) + .07 * np.sin(2 * p) + .02 * np.sin(3 * p)) + .045 * a * br / (np.abs(br).max() + 1e-9) * 3; e = _n(.09); r = o.copy(); r[e:] += .22 * o[:-e]; return _norm(r)
def fx_thump(rng):   # taped fists against sheet metal, from inside
    x = _t(.5); o = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-x / .02)) / SR) * np.exp(-x / .07); return _norm(o + sum(np.sin(2 * np.pi * f * x + f) * np.exp(-x / d) * a for f, d, a in ((212, .11, .5), (347, .08, .35), (521, .06, .25), (890, .04, .15))) + .5 * _f(rng.standard_normal(len(x)), 200, 2600) * np.exp(-x / .012))
def fx_railbump(rng):   # two axles over the tracks, felt in the boot
    o = np.zeros(_n(1.0))
    for t0, g in ((0, 1), (.10, .8), (.30, .95), (.40, .75)): q = fx_thump(rng) * g; i = _n(t0); e = min(len(o), i + len(q)); o[i:e] += q[:e - i]
    return _norm(np.tanh(1.6 * o))
def fx_crossing(rng):   # bell of a level crossing, passing by
    x = _t(1.7); o = np.zeros(len(x))
    for k in range(7): u = x - k * .24; o += (u > 0) * np.exp(-np.maximum(0, u) / .10) * sum(np.sin(2 * np.pi * f * u) * a for f, a in ((742, 1), (1494, .6), (2260, .35), (3120, .2)))
    return _norm(o * np.exp(-((x - .55) / .75) ** 2))
def fx_churchbell(rng):
    x = _t(3.6); return _norm(sum(np.sin(2 * np.pi * f * x + q) * np.exp(-x / d) * a for f, d, a, q in ((196, 2.2, .7, 0), (392, 1.7, 1, 1), (466, 1.3, .6, 2), (588, 1.0, .5, 3), (784, .8, .45, 1), (1176, .45, .3, 2), (1571, .3, .2, 0))) * np.minimum(1, x / .002))
def fx_gravelroad(rng):
    x = _t(2.4); o = _f(rng.standard_normal(len(x)), 700, 7000) * .25
    for _ in range(420): i = int(rng.uniform(0, len(x) - 900)); u = np.arange(700) / SR; o[i:i + 700] += rng.uniform(.2, 1) ** 2 * np.sin(2 * np.pi * rng.uniform(900, 4200) * u) * np.exp(-u / .0022)
    return _norm(o * np.minimum(1, x / .12) * np.minimum(1, (2.4 - x) / .5))
def fx_caraway(rng):   # the car goes past
    x = _t(1.6); n_ = rng.standard_normal(len(x)); return _norm((_f(n_, 90, 700) + .7 * _f(n_, 700, 4500)) * np.exp(-((x - .55) / .33) ** 2))
def fx_glowring(rng):   # the handle: a thin glass tone, hope
    x = _t(2.4); return _norm(sum(np.sin(2 * np.pi * f * x) * np.exp(-x / d) * a for f, d, a in ((1318, 1.3, 1), (1976, 1.0, .5), (2637, .7, .35), (3951, .4, .15))) * np.minimum(1, x / .02))
def boot(rng, d, hard=1.0):   # inside the boot: the road through the floor, a loose bolt
    n = _n(d); x = _t(d); o = _f(rng.standard_normal(n), 35, 190) * (1 + .25 * np.sin(2 * np.pi * .7 * x)) + .10 * _f(rng.standard_normal(n), 190, 900); o /= o.std() + 1e-9
    h = 62 * (1 + .01 * np.sin(2 * np.pi * .23 * x)); p = 2 * np.pi * np.cumsum(h) / SR; o += .55 * (np.sin(p) + .6 * np.sin(2 * p) + .35 * np.sin(3 * p) + .2 * np.sin(5 * p))
    for _ in range(int(3 * d)): i = int(rng.uniform(0, max(1, n - 1500))); u = np.arange(1200) / SR; q = np.sin(2 * np.pi * rng.uniform(1400, 2600) * u) * np.exp(-u / .006) * rng.uniform(.3, 1.1); e = min(n, i + 1200); o[i:e] += q[:e - i]
    return o
def lidrain(rng, d, hard=1.0):   # rain on the steel lid right above your face: a soft roar and single drops that ring in the metal
    n = _n(d); o = .75 * _f(rng.standard_normal(n), 380, 3200) * (.8 + .3 * _slow(rng, n, 1.2)) + .4 * _f(rng.standard_normal(n), 120, 420); u = np.arange(1500) / SR
    for _ in range(int(d * 34 * hard)): i = int(rng.uniform(0, max(1, n - 1501))); f = rng.uniform(420, 1500); q = rng.uniform(.3, 2.2) * (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 2.31 * u)) * np.exp(-u / rng.uniform(.003, .010)); e = min(n, i + 1500); o[i:e] += q[:e - i]
    return o
def wipers(rng, d, T=1.35):   # rubber over glass, twice per turn
    n = _n(d); x = _t(d); k = np.abs(np.sin(np.pi * x / (T / 2))) ** 1.5; return _f(rng.standard_normal(n), 260, 1500) * k * (1 + .5 * np.sin(2 * np.pi * 38 * x) * k)
def fx_caroff(rng):   # the engine shakes and dies, metal ticks while it cools
    x = _t(1.9); f = 62 * np.exp(-np.maximum(0, x - .15) * 1.6) + 6; o = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 4.5)) * np.minimum(1, (.85 - np.minimum(x, .85)) / .5) + .5 * _f(rng.standard_normal(len(x)), 100, 900) * np.exp(-x / .25)
    for t0 in (1.05, 1.32, 1.7): u = np.arange(1200) / SR; i = _n(t0); o[i:i + 1200] += .35 * np.sin(2 * np.pi * 2600 * u) * np.exp(-u / .004)
    return _norm(o)
def fx_cardoor(rng):   # latch, a dry hinge, the door against its stop
    x = _t(1.0); o = .30 * _f(rng.standard_normal(len(x)), 300, 1400) * np.exp(-((x - .35) / .16) ** 2)
    for t0, f, g, dc in ((0, 900, 1, .012), (.035, 420, .8, .03), (.62, 130, .9, .05)): u = x[:_n(.3)]; i = _n(t0); q = (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 1.9 * u)) * np.exp(-u / dc) + .5 * _f(rng.standard_normal(len(u)), 200, 3000) * np.exp(-u / (dc * .6)); e = min(len(o), i + len(q)); o[i:e] += g * q[:e - i]
    k = .12 * np.sin(2 * np.pi * np.cumsum(640 + 180 * np.sin(2 * np.pi * 3 * x)) / SR) * np.exp(-((x - .33) / .13) ** 2); return _norm(o + k)
def fx_keylock(rng):   # a key grinds in pin by pin, then the bolt turns
    x = _t(1.0); o = np.zeros(len(x))
    for t0, f, g in [(.02 + i * .055, 2300 + 260 * i, .45) for i in range(5)] + [(.52, 700, 1.0), (.60, 320, .9)]: u = x[:_n(.12)]; i = _n(t0); o[i:i + len(u)] += g * (np.sin(2 * np.pi * f * u) * np.exp(-u / .008) + .6 * _f(rng.standard_normal(len(u)), 1000, 7000) * np.exp(-u / .004))
    return _norm(o + .10 * _f(rng.standard_normal(len(x)), 1500, 6000) * np.exp(-((x - .16) / .12) ** 2))
def fx_nails(rng):   # finger nails over scratched steel
    x = _t(.9); return _norm(_f(rng.standard_normal(len(x)), 1800, 6500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 46 * x))) * np.sin(np.pi * x / .9) ** 1.5 + .25 * np.sin(2 * np.pi * (1500 + 300 * x) * x) * np.sin(np.pi * x / .9) ** 2)
def fx_tick(rng):   # one second
    u = _t(.10); return _norm(np.sin(2 * np.pi * 1900 * u) * np.exp(-u / .006) + .7 * np.sin(2 * np.pi * 640 * u) * np.exp(-u / .014))
def fx_gravelstep(rng):   # one slow boot on wet gravel
    x = _t(.5); o = .35 * _f(rng.standard_normal(len(x)), 500, 5000) * (np.exp(-((x - .07) / .035) ** 2) + .7 * np.exp(-((x - .24) / .05) ** 2)); 
    for _ in range(26): i = int(rng.uniform(.02, .33) * SR); u = np.arange(500) / SR; o[i:i + 500] += rng.uniform(.1, .5) * np.sin(2 * np.pi * rng.uniform(900, 4200) * u) * np.exp(-u / .002)
    return _norm(o + .5 * np.sin(2 * np.pi * 70 * x) * np.exp(-((x - .06) / .03) ** 2))
def fx_clatter(rng):   # tools and a tin roll and knock together
    o = np.zeros(_n(1.1))
    for _ in range(9):
        i = int(rng.random() ** 1.4 * SR * .75); u = np.arange(5200) / SR; f = rng.uniform(900, 3400); q = rng.uniform(.25, 1) * sum(np.sin(2 * np.pi * f * m * u) * a for m, a in ((1, 1), (1.62, .6), (2.41, .4), (3.77, .2))) * np.exp(-u / rng.uniform(.008, .035)); e = min(len(o), i + 5200); o[i:e] += q[:e - i]
    return _norm(o)
def roadside(rng, d):   # tyres on asphalt
    n = _n(d); q = rng.standard_normal(n); return _f(q, 60, 260) * 1.3 + .8 * _f(q, 500, 3200)
# ---- WHAT WOULD YOU DO #2, the shower ----
def _hits(n, L, rng):   # (time, freq, gain, decay) -> dry knocks
    o = np.zeros(_n(n))
    for t0, f, g, dc in L: u = _t(.35); i = _n(t0); q = (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 2.3 * u)) * np.exp(-u / dc) + .5 * _f(rng.standard_normal(len(u)), 200, 3200) * np.exp(-u / (dc * .5)); e = min(len(o), i + len(q)); o[i:e] += g * q[:e - i]
    return o
def fx_frontdoor(rng): return _norm(_hits(.9, [(.0, 96, 1, .07), (.02, 210, .6, .04), (.10, 1500, .30, .008), (.13, 900, .28, .010)], rng))   # wood into its frame, then the latch
def fx_softknock(rng): return _norm(_hits(1.0, [(.02, 205, .8, .022), (.22, 215, .7, .022), (.44, 200, .9, .024)], rng))
def fx_board(rng):   # one old floorboard
    x = _t(.7); f = 190 + 120 * x + 26 * np.sin(2 * np.pi * 9 * x); return _norm(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * _f(rng.standard_normal(len(x)), 300, 1500) * np.sin(np.pi * x / .7) ** 1.4 + .4 * np.sin(2 * np.pi * 82 * x) * np.exp(-x / .06))
def fx_latch(rng): return _norm(_hits(.35, [(.0, 2300, .8, .006), (.045, 1250, 1, .010)], rng))
def fx_handle(rng):   # spring of a door handle, down and back
    x = _t(.8); return _norm(.4 * _f(rng.standard_normal(len(x)), 1400, 4600) * (np.exp(-((x - .16) / .09) ** 2) + .6 * np.exp(-((x - .55) / .08) ** 2)) + _hits(.8, [(.26, 640, .7, .014), (.64, 520, .5, .014)], rng))
def fx_tap(rng):   # a tap squeaks shut and the water dies
    x = _t(.9); return _norm(.35 * np.sin(2 * np.pi * np.cumsum(1150 + 260 * np.sin(2 * np.pi * 2.2 * x)) / SR) * np.exp(-((x - .16) / .09) ** 2) + .8 * _f(rng.standard_normal(len(x)), 900, 8000) * np.clip(1 - x / .55, 0, 1) ** 2)
def fx_keysbowl(rng):   # keys into a china bowl
    x = _t(1.3); o = _hits(1.3, [(.0, 1480, .9, .16), (.05, 2360, .5, .10), (.11, 1510, .4, .12)], rng); k = fx_keys(rng); o[:len(k)] += .45 * k * np.exp(-_t(1.2)[:len(k)] / .20); return _norm(o)
def fx_phonebuzz(rng):   # a phone on a blanket: buzz and a small tune of its own
    x = _t(1.1); g = (np.sin(2 * np.pi * 1.6 * x) > -.2).astype(float); o = .7 * np.tanh(3 * np.sin(2 * np.pi * 168 * x)) * _f(g, None, 40)
    for i, m in enumerate((76, 79, 83, 79)): u = _t(.24); j = _n(.05 + i * .13); o[j:j + len(u)] += .5 * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * u) * np.exp(-u / .09)
    return _norm(o)
def fx_keytone(rng): x = _t(.26); return _norm((np.sin(2 * np.pi * 770 * x) + np.sin(2 * np.pi * 1336 * x)) * np.minimum(1, x / .004) * np.minimum(1, (.26 - x) / .01))   # one button of a phone
def fx_chainrattle(rng):
    o = np.zeros(_n(.9)); y = _t(.16)
    for k in range(22): i = _n(rng.random() ** 1.6 * .7); f = rng.uniform(1500, 4800); q = rng.uniform(.3, 1) * (np.sin(2 * np.pi * f * y) + .5 * np.sin(2 * np.pi * f * 1.7 * y)) * np.exp(-y / rng.uniform(.01, .05)); e = min(len(o), i + len(q)); o[i:e] += q[:e - i]
    return _norm(o + .6 * _hits(.9, [(.0, 120, 1, .05), (.18, 110, .7, .05)], rng))
def fx_doorburst(rng):   # a door leaves its frame: one blow, splinters, the leaf on the floor
    x = _t(1.8); o = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-x / .04)) / SR)) * np.exp(-x / .16) + .9 * _f(rng.standard_normal(len(x)), 300, 6000) * np.exp(-x / .07) + _hits(1.8, [(.62, 74, 1.0, .12), (.66, 130, .6, .07)] + [(rng.uniform(.03, .5), rng.uniform(500, 2400), rng.uniform(.1, .35), .012) for _ in range(16)], rng); return _norm(o)
def fx_floorstep(rng): return _norm(_hits(.5, [(.0, 84, 1, .035), (.012, 330, .35, .012), (.13, 120, .45, .025)], rng) + .10 * _f(rng.standard_normal(_n(.5)), 300, 1200) * np.exp(-_t(.5) / .05))   # a shoe on floorboards
# ---- OPTION C (comedy) ----
def _wav(name):   # own recordings made with our voice service, engine/fx/*.wav, 48 kHz mono
    import os
    w = wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx", name + ".wav")); return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
def fx_screama(rng): return _norm(_wav("scream_a"))
def fx_screamb(rng): return _norm(_wav("scream_b"))
def fx_slip(rng):   # a foot leaves the floor: a wet squeak, then a slide whistle upwards
    x = _t(.75); f = 520 + 1500 * np.clip((x - .10) / .55, 0, 1) ** 1.4; w = np.sin(2 * np.pi * np.cumsum(f + 14 * np.sin(2 * np.pi * 11 * x)) / SR); return _norm((w + .22 * np.sin(4 * np.pi * np.cumsum(f) / SR) + .10 * _f(rng.standard_normal(len(x)), 900, 5000)) * np.minimum(1, np.clip(x - .08, 0, 1) / .03) * np.clip((.75 - x) / .12, 0, 1) + .7 * np.sin(2 * np.pi * np.cumsum(1700 - 5200 * x) / SR) * np.exp(-((x - .04) / .025) ** 2))
def fx_skid(rng):   # skin and soap over a wooden floor: squeaks that jump, water under it
    x = _t(1.7); st = _slow(rng, len(x), 7); f = 620 + 700 * st; g = np.clip(_slow(rng, len(x), 9) * 1.9 - .55, 0, 1); q = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)); return _norm((.55 * _f(q, 400, 3600) * g + .55 * _f(rng.standard_normal(len(x)), 500, 5200)) * np.minimum(1, x / .06) * np.clip((1.7 - x) / .3, 0, 1))
def fx_strike(rng):   # a ball into ten pins
    L = [(.0, 70, 1.3, .10), (.0, 420, .8, .03)] + [(float(.02 + .75 * rng.random() ** 2.2), float(rng.uniform(780, 1750)), float(rng.uniform(.3, .95)), float(rng.uniform(.018, .045))) for _ in range(34)]; return _norm(np.tanh(1.4 * _hits(1.5, L, rng)))
def fx_duck(rng):   # rubber duck: in and out
    x = _t(.55); o = np.zeros(len(x))
    for a, b, f0, f1, g in ((.0, .20, 900, 1350, 1), (.27, .50, 1250, 760, .7)): u = np.clip((x - a) / (b - a), 0, 1); m = (x > a) & (x < b); o += g * m * np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u + 40 * np.sin(2 * np.pi * 31 * x)) / SR)) * np.sin(np.pi * u) ** .5
    return _norm(_f(o, 500, 5200))
def fx_wail(rng):   # police siren outside, far
    x = _t(2.6); f = 760 + 420 * np.sin(2 * np.pi * .75 * x - 1.3); return _norm(_f(np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2200) * np.minimum(1, x / .25) * np.clip((2.6 - x) / .8, 0, 1))
def fx_wind(rng):   # the wind of a duel, a paper rolls by
    x = _t(2.2); w = rng.standard_normal(len(x)); return _norm((_f(w, 380, 640) + .5 * _f(w, 900, 1300) * _slow(rng, len(x), 2)) * np.sin(np.pi * x / 2.2) ** 1.2)
FX = {"screama": fx_screama, "screamb": fx_screamb, "slip": fx_slip, "skid": fx_skid, "strike": fx_strike, "duck": fx_duck, "wail": fx_wail, "duelwind": fx_wind, "floorstep": fx_floorstep, "frontdoor": fx_frontdoor, "softknock": fx_softknock, "board": fx_board, "latch": fx_latch, "handle": fx_handle, "tap": fx_tap, "keysbowl": fx_keysbowl, "phonebuzz": fx_phonebuzz, "keytone": fx_keytone, "chainrattle": fx_chainrattle, "doorburst": fx_doorburst, "caroff": fx_caroff, "cardoor": fx_cardoor, "keylock": fx_keylock, "nails": fx_nails, "tick": fx_tick, "gravelstep": fx_gravelstep, "clatter": fx_clatter, "whistle6": fx_whistle6, "thump": fx_thump, "railbump": fx_railbump, "crossing": fx_crossing, "churchbell": fx_churchbell, "gravelroad": fx_gravelroad, "caraway": fx_caraway, "glowring": fx_glowring, "bang": fx_bang, "alarm": fx_alarm, "switch": fx_switch, "powerdown": fx_powerdown, "powerup": fx_powerup, "static": fx_static, "tape": fx_tape, "engine": fx_engine, "thunder": fx_thunder, "drip": fx_drip, "splash": fx_splash, "wings": fx_wings, "plane": fx_plane, "rip": fx_rip, "leaves": fx_leaves, "burn": fx_burn, "pour": fx_pour, "bags": fx_bags, "anvil": fx_anvil, "coins": fx_coins, "clash": fx_clash, "hoof": fx_hoof, "creak": fx_creak, "impact": fx_impact, "bodyfall": fx_bodyfall, "boom": fx_boom, "whoosh": fx_whoosh, "heartbeat": fx_heart, "step": fx_step}
def fx_breath(rng):   # one heavy breath in, held, and out again
    x = _t(2.6); n = len(x); w = rng.standard_normal(n); g = lambda a, b, p=1: np.where((x > a) & (x < b), np.sin(np.pi * np.clip((x - a) / (b - a), 0, 1)) ** p, 0)
    i = (_f(w, 700, 5200) + .5 * _f(w, 300, 900)) * g(0, .75, .8); o = (_f(w, 260, 2100) + .25 * _f(w, 2100, 5000)) * g(1.5, 2.6, .7); return _norm(_norm(i) * .8 + _norm(o))


# ---- Alcatraz ----
def fx_keys(rng):   # a guard's key ring
    o = np.zeros(_n(1.2)); y = _t(.22)
    for k in range(13): i = _n(rng.choice([.05, .42, .78]) + rng.random() * .13); f = rng.uniform(2700, 6900); o[i:i + len(y)] += rng.uniform(.3, 1) * (np.sin(2 * np.pi * f * y) + .6 * np.sin(2 * np.pi * f * 1.41 * y)) * np.exp(-y / rng.uniform(.02, .07))
    return _norm(o)


def fx_clang(rng):   # heavy iron falls on concrete, rings on
    y = _t(2.4); o = sum(a * np.sin(2 * np.pi * f * y + rng.random() * 6) * np.exp(-y / d) for f, a, d in ((183, .9, .7), (311, 1, .9), (527, .8, .6), (846, .6, .45), (1390, .5, .3), (2240, .35, .2))); r = np.zeros(len(y)); j = _n(.31); r[j:] = .4 * o[:len(y) - j]
    return _norm(np.tanh(1.3 * (o + r)) * .7 + _f(rng.standard_normal(len(y)), 200, 5000) * np.exp(-y / .02))


def fx_scrape(rng):   # a spoon in old concrete
    x = _t(1.3); n = len(x); return _norm(_f(rng.standard_normal(n), 1300, 6500) * np.maximum(0, np.sin(2 * np.pi * 1.6 * x)) ** 1.5 * (.6 + .6 * (_slow(rng, n, 60) > .55)))


def fx_drill(rng):   # a vacuum cleaner motor with a bit
    x = _t(1.9); n = len(x); f = 190 + 25 * np.sin(2 * np.pi * .9 * x) - 40 * np.minimum(1, x / .3); ph = 2 * np.pi * np.cumsum(f) / SR; o = np.tanh(2 * (np.sin(ph) + .7 * np.sin(2 * ph) + .6 * np.sin(5.02 * ph))) + .5 * _f(rng.standard_normal(n), 1500, 6000); return _norm(o * np.minimum(1, np.minimum(x / .12, (1.9 - x) / .25)))


def fx_accordion(rng):   # four bars of an own little waltz
    o = np.zeros(_n(3.0)); reed = lambda m, y: sum(np.sin(2 * np.pi * 440 * 2 ** ((m + d - 69) / 12) * h * y) / h ** 1.15 for d in (-.06, .07) for h in range(1, 9))
    for k, (L, H) in enumerate((((50,), 74), ((62, 65, 69), 77), ((62, 65, 69), 76), ((45,), 73), ((61, 64, 67), 76), ((61, 64, 67), 74))):
        i = _n(k * .46); y = _t(.44); e = np.minimum(1, np.minimum(y / .03, (.44 - y) / .06)); o[i:i + len(y)] += e * (sum(reed(m, y) for m in L) * .4 + reed(H, y))
    return _norm(_f(o, 140, 5200))


def fx_siren(rng):   # hand siren that climbs
    x = _t(3.4); f = 260 + 520 * np.sin(np.pi * np.minimum(1, x / 2.6) / 2) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR; return _norm(sum(np.sin(ph * h) / h for h in (1, 2, 3, 4, 5)) * np.minimum(1, np.minimum(x / .3, (3.4 - x) / .7)))


def fx_chopper(rng):
    x = _t(3.0); n = len(x); p = np.maximum(0, np.sin(2 * np.pi * 11.5 * x)) ** 5; return _norm((_f(rng.standard_normal(n), 60, 700) * (.25 + 1.5 * p)) * np.sin(np.pi * x / 3.0) ** .5)


def fx_foghorn(rng):
    x = _t(2.4); return _norm(sum(np.sin(2 * np.pi * 118 * h * x) / h ** 1.2 for h in (1, 2, 3, 4)) * np.minimum(1, np.minimum(x / .18, (2.4 - x) / .5)))


def fx_paper(rng):   # an envelope torn open
    x = _t(.7); n = len(x); return _norm(_f(rng.standard_normal(n), 1800, 9000) * (.2 + (_slow(rng, n, 90) > .5)) * np.sin(np.pi * x / .7) ** .7)


def fx_flapdoor(rng):   # a plastic dog flap: push, then it swings out, tap by tap
    y = _hits(1.1, [(.0, 420, .7, .018), (.0, 1900, .35, .006), (.20, 380, .55, .016), (.205, 1700, .25, .006), (.37, 400, .36, .015), (.50, 390, .22, .014), (.60, 410, .12, .012)], rng); return _norm(y + .05 * _f(rng.standard_normal(len(y)), 900, 4200) * np.exp(-_t(1.1) * 7))
def fx_growl(rng):   # a man who tries to growl
    x = _t(1.1); f0 = 74 + 9 * np.sin(2 * np.pi * 2.1 * x) - 10 * x; ph = 2 * np.pi * np.cumsum(f0) / SR; v = sum(np.sin(k * ph) / k ** .8 for k in range(1, 26)); v = _f(v, 120, 1500) * (1 + .7 * np.sin(2 * np.pi * 27 * x)); return _norm((v + .25 * _f(rng.standard_normal(len(x)), 300, 2400)) * np.minimum(1, x / .12) * np.minimum(1, (1.1 - x) / .25))
def fx_bark(rng):   # one dog, two barks
    y = np.zeros(_n(.8))
    for t0, g in ((.0, 1), (.30, .8)):
        d = .17; x = _t(d); f = 420 * np.exp(-x * 5) + 190; ph = 2 * np.pi * np.cumsum(f) / SR; v = sum(np.sin(k * ph + .3 * k) / k ** .7 for k in range(1, 18)); v = _f(v, 350, 2600) + .9 * _f(rng.standard_normal(len(x)), 500, 3000); e = np.minimum(1, x / .008) * np.exp(-x * 17); i = _n(t0); y[i:i + len(x)] += g * v * e
    return _norm(y)
def fx_crunch(rng):   # teeth in a hard biscuit
    y = np.zeros(_n(.9))
    for b in (.0, .30, .58):
        for _ in range(26):
            i = _n(b + rng.random() * .13); d = .004 + .012 * rng.random(); n = _n(d); q = _f(rng.standard_normal(n + 400), 900, 6500)[200:200 + n] * np.exp(-np.arange(n) / n * 4); y[i:i + n] += q[:max(0, len(y) - i)] * (.4 + rng.random())
    return _norm(y)
def fx_skitter(rng):   # a biscuit slides over planks
    x = _t(.62); y = _f(rng.standard_normal(len(x)), 700, 3800) * np.exp(-x * 4.5) * (1 + .8 * np.sin(2 * np.pi * 21 * x)) * .5; k = _hits(.62, [(.0, 900, .8, .01), (.17, 820, .5, .01), (.33, 860, .35, .01), (.50, 700, .6, .014)], rng); return _norm(y + k)
def fx_squeeze(rng):   # a small bellows blows air into rubber
    x = _t(1.3); n = len(x); return _norm(_f(rng.standard_normal(n), 350, 2600) * np.sin(np.pi * x / 1.3) ** .8 + .25 * _norm(sum(np.sin(2 * np.pi * f * x) for f in (466, 587))) * np.sin(np.pi * x / 1.3) ** 3)


def jail(rng, d):   # a big stone hall at night: air, far doors, a cough of the pipes
    n = _n(d); o = _norm(_f(rng.standard_normal(n), 55, 420)) * .5; y = _t(1.6)
    for _ in range(max(1, int(d / 4))):
        if n > len(y): i = rng.integers(0, n - len(y)); o[i:i + len(y)] += rng.uniform(.2, .45) * sum(np.sin(2 * np.pi * f * y) * np.exp(-y / .4) for f in (161, 274, 433))
    return o


FX.update({"breath": fx_breath, "keys": fx_keys, "clang": fx_clang, "scrape": fx_scrape, "drill": fx_drill, "accordion": fx_accordion, "siren": fx_siren, "chopper": fx_chopper, "foghorn": fx_foghorn, "paper": fx_paper, "squeeze": fx_squeeze, "flapdoor": fx_flapdoor, "growl": fx_growl, "bark": fx_bark, "crunch": fx_crunch, "skitter": fx_skitter})
GAIN = {"caroff": .5, "cardoor": .6, "keylock": .55, "nails": .30, "tick": .35, "gravelstep": .55, "whistle6": .16, "thump": .55, "railbump": .75, "crossing": .16, "churchbell": .30, "gravelroad": .34, "caraway": .45, "glowring": .13, "breath": .5, "keys": .42, "clang": .95, "scrape": .4, "drill": .3, "accordion": .3, "siren": .34, "chopper": .45, "foghorn": .3, "paper": .5, "squeeze": .45, "bang": 1.0, "alarm": .17, "switch": .4, "powerdown": .4, "powerup": .4, "static": .22, "tape": .4, "engine": .75, "thunder": .75, "drip": .5, "splash": .45, "wings": .55, "plane": .5, "rip": .8, "leaves": .4, "burn": .4, "pour": .35, "bags": .6, "anvil": .4, "coins": .3, "clash": .5, "hoof": .42, "creak": .5, "arrow": .95, "impact": .9, "bodyfall": .8, "boom": .7, "whoosh": .35, "heartbeat": .6, "step": .13}


def _reverb(rng, x, d=2.6, wet=.35):
    ir = rng.standard_normal((2, _n(d))) * np.exp(-_t(d) / (d / 5)); ir = np.stack([_f(c, 180, 5200) for c in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    return np.stack([x[i] + wet * fftconvolve(x[i], ir[i])[:x.shape[1]] for i in (0, 1)])


def music(rng, total, bar=6.0):
    """Dark, slow film bed in D minor: pad chords, a low pulse, a sparse plucked motif. Quiet on purpose."""
    n = _n(total); o = np.zeros((2, n)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    CH = [[50, 57, 62, 65], [46, 53, 62, 65], [43, 55, 58, 62], [45, 52, 57, 64]]; MO = [[74, 77, 76], [74, 70, 72], [70, 74, 67], [69, 73, 76]]
    k = 0
    while k * bar < total:
        L = bar + 2.2; x = _t(L); env = np.minimum(1, x / 1.6) * np.minimum(1, np.maximum(0, (L - x)) / 2.2); i = _n(k * bar); chord = CH[k % 4]
        for ch in (0, 1):
            p = np.zeros(len(x))
            for m in chord + [chord[2] + 12, chord[3] + 12]:
                for det in (-.07, .06):
                    f = hz(m + det * (1 if ch else -1)); ph = rng.random() * 6.28; p += sum(np.sin(2 * np.pi * f * h * x + ph * h) / h ** 1.6 for h in (1, 2, 3, 4, 5)) * (.55 if m < 52 else .6 if m < 67 else .5)
            p = _f(p * (1 + .12 * np.sin(2 * np.pi * .23 * x + ch)), 90, 3200) * env; e = min(n, i + len(p)); o[ch, i:e] += p[:e - i] * .11
        for b in range(4):   # low pulse
            j = i + _n(b * bar / 4); y = _t(.5); q = np.sin(2 * np.pi * (58 * y + 1.6 * (1 - np.exp(-y / .03)))) * np.exp(-y / .12) + .5 * np.sin(2 * np.pi * 174 * y) * np.exp(-y / .07); e = min(n, j + len(q))
            if j < n: o[:, j:e] += q[:e - j] * (.34 if b == 0 else .16)
        if k % 2:
            for a, m in enumerate(MO[k % 4]):   # plucked notes with a pan
                j = i + _n(.75 + a * bar / 4); y = _t(2.2); f = hz(m); q = sum(np.sin(2 * np.pi * f * h * y) * np.exp(-y * (1.6 + 1.5 * h)) / h for h in (1, 2, 3, 4)) * np.minimum(1, y / .004); e = min(n, j + len(q)); pan = .35 + .3 * (a % 2)
                if j < n: o[0, j:e] += q[:e - j] * .17 * (1 - pan) * 2; o[1, j:e] += q[:e - j] * .17 * pan * 2
        k += 1
    o = _reverb(rng, o); f = np.minimum(1, .45 + _t(total) / .8); return o * f


def _amb(rng, s, d, extra=()):
    st, tm, pr = s.get("set", ""), s.get("time", "day"), [p.get("type") for p in s.get("props", [])] + list(extra); tm = "night" if tm == "moonlit" else tm; o = np.zeros(_n(d))
    def rms(x, db): return x * 10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    if st in NEWSETS:
        lvl = s.get("amb_db", 0); J = s.get("jungle") or {}
        if st == "map": o += rms(engines(rng, d), -36)
        elif st == "cabin": h = s.get("cabin") or {}; calm = (h.get("flash") or [0])[0] > 5; o += rms(engines(rng, d, 0 if calm else 1), -31 if calm else -23) + (0 if calm else rms(rain(rng, d, .3), -33))
        elif st == "storm": o += rms(engines(rng, d, .7), -29) + rms(rain(rng, d, .2), -28) + rms(wind(rng, d), -26) + (rms(fire(rng, d), -26) if (s.get("storm") or {}).get("hit", 9) < 2 else 0)
        elif st == "freefall":
            if (s.get("fall") or {}).get("spin", 1): o += rms(fallwind(rng, d), -20)
            else: o += rms(wind(rng, d, .6), -29) + rms(jungle(rng, d), -36)
        elif st in ("odyssey", "aquarius", "tunnel", "gaugeset"):
            k = s.get("ship") or {}; p = k.get("power", 1); fire_ = k.get("window") == "fire"; o += rms(shiphum(rng, d, max(.05, p)), -30 if p > .5 else -34 if p > .1 else -41) + (rms(reentry(rng, d), -19) if fire_ else 0)
        elif st in ("houston", "workshop"): o += rms(roomtone(rng, d), -34)
        elif st in ("orbit", "lunar"): o += rms(_f(rng.standard_normal(len(o)), 40, 180), -39)
        elif st == "entry": o += rms(reentry(rng, d), -17 if (s.get("entry") or {}).get("heat", 1) > .3 else -32)
        elif st == "chutes": o += rms(wind(rng, d, .8), -25)
        elif st == "splash": o += rms(river(rng, d), -28) + rms(wind(rng, d, .6), -30)
        elif st in ("cell", "block", "shaft", "loft", "evidence"): o += rms(jail(rng, d), {"shaft": -33, "loft": -32, "evidence": -38}.get(st, -31))
        elif st in ("roof", "outside"): o += rms(wind(rng, d, .8), -27) + rms(river(rng, d), -38)
        elif st in ("shore", "bay", "rock"): o += rms(river(rng, d), -28) + rms(wind(rng, d, .7), -28)
        elif st == "underwater": o += rms(under(rng, d), -22)
        elif st == "trunk": o += rms(boot(rng, d), -60 if (s.get("trunk") or {}).get("still") else -27) + (rms(lidrain(rng, d), -30) if (s.get("trunk") or {}).get("rain", True) else 0)
        elif st == "bath":   # tiles: hard short room; the shower itself, or only the fan
            b_ = s.get("bath") or {}; w_ = b_.get("water", 0); n_ = len(o); W_ = _f(rng.standard_normal(n_), 500, 9000) + .5 * _f(rng.standard_normal(n_), 120, 700); e_ = np.ones(n_) * (0 if isinstance(w_, list) else float(bool(w_)))
            if isinstance(w_, list):
                x_ = np.arange(n_) / SR
                for a_, v_ in w_: e_ = np.where(x_ >= a_, v_, e_)
                e_ = _f(e_, None, 6) if n_ > 200 else e_
            o += rms(W_, -25) * np.clip(e_, 0, 1) + rms(_f(rng.standard_normal(n_), 90, 420), -47)
        elif st == "home":   # a house at night: the fridge, rain on the window, the TV behind the wall
            h_ = s.get("home") or {}; n_ = len(o); x_ = np.arange(n_) / SR; o += rms(np.sin(2 * np.pi * 100 * x_) + .5 * np.sin(2 * np.pi * 150 * x_), -54) + rms(rain(rng, d, .3), -44)
            if h_.get("tvI"): o += rms(_f(rng.standard_normal(n_), 250, 2600) * (.4 + .6 * _f(np.abs(rng.standard_normal(n_)), None, 5)), -41) * (np.where(x_ < h_["tv"][0], 1, 0) if isinstance(h_.get("tv"), list) else 1)
        elif st == "cellar":   # a deep room: one hum of the bulb, water in a corner, far rain
            o += rms(_f(rng.standard_normal(len(o)), 40, 220), -46) + rms(np.sin(2 * np.pi * 120 * np.arange(len(o)) / SR) + .4 * np.sin(2 * np.pi * 240 * np.arange(len(o)) / SR), -56) + rms(rain(rng, d, .1), -52)
        elif st == "shop": o += rms(roomtone(rng, d), -46) + (rms(rain(rng, d, .3), -46) if (s.get("shop") or {}).get("rain") else 0)
        elif st == "gas": g_ = s.get("gas") or {}; i_ = g_.get("inside"); o += rms(np.sin(2 * np.pi * 120 * np.arange(len(o)) / SR) + .3 * rng.standard_normal(len(o)), -48) + (rms(rain(rng, d, .8), -44 if i_ else -30) if g_.get("rain", True) else 0)
        elif st == "nightroad":
            r_ = s.get("road") or {}; still = r_.get("speed", 20) < 1; wet = r_.get("rain", True)
            if r_.get("inside"): o += rms(boot(rng, d), -60 if still else -31) + rms(wind(rng, d, .4), -40) + ((rms(lidrain(rng, d, .7), -33) + rms(wipers(rng, d), -37)) if wet else 0)
            else: o += rms(roadside(rng, d), -60 if still else -29) + rms(wind(rng, d, .6), -34) + (rms(rain(rng, d, 1.4), -28) if wet else rms(crickets(rng, d) + 1e-9 * rng.standard_normal(len(o)), -44))
        else:
            nt = tm == "night"; o += rms(jungle(rng, d, nt), -36 if s.get("rain") else -33) + rms(wind(rng, d, .5), -37)
            if s.get("rain"): o += rms(rain(rng, d, s["rain"]), -25 if s["rain"] > 1 else -29)
            if J.get("river"): o += rms(river(rng, d), -28)
            elif J.get("stream"): o += rms(river(rng, d), -32)
        return o * 10 ** (lvl / 20)
    if st in ("gallery", "round_church"): o += rms(_f(rng.standard_normal(len(o)), 90, 500), -38)
    elif st in ("alps", "pack_ice", "southern_ocean") or s.get("snow"): o += rms(wind(rng, d), -22)
    else:
        o += rms(wind(rng, d, .6), -31)
        if tm == "night": o += rms(crickets(rng, d) + 1e-9 * rng.standard_normal(len(o)), -40)
        elif tm in ("day", "dawn", "sunrise"): o += rms(birds(rng, d) + 1e-9 * rng.standard_normal(len(o)), -36)
    if "campfire" in pr or "fire" in pr : o += rms(fire(rng, d), -24)
    if any(q in pr for q in ("river", "stream", "water")): o += rms(river(rng, d), -26)
    return o


NEWSETS = ("map", "bath", "home", "cellar", "shop", "gas", "cabin", "storm", "freefall", "underwater", "jungle", "odyssey", "aquarius", "tunnel", "gaugeset", "houston", "workshop", "orbit", "lunar", "entry", "chutes", "splash", "cell", "block", "shaft", "loft", "roof", "outside", "shore", "bay", "rock", "evidence", "trunk", "nightroad")   # ambience follows every picture (a cut from the cabin to the sky changes the sound too)


SCORE_DB = -17.0   # film score under the voice (rms of the loud half)


def make_bed(beats, total, out, seed=7, score_=None):
    rng = np.random.default_rng(seed); n = _n(total); bed = np.zeros((2, n)); fx = np.zeros((2, n)); X = .25
    def put(name, t, g=None, pan=0.0):
        s, pre = fx_arrow(rng) if name == "arrow" else (FX[name](rng), 0); i = _n(t) - _n(pre)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); g = GAIN[name] if g is None else g
        if e > i: fx[0, i:e] += s[:e - i] * g * (1 - pan); fx[1, i:e] += s[:e - i] * g * (1 + pan)
    split = any((q.get("s3d") or {}).get("set") in ("jungle", "bath", "home", "trunk", "nightroad", "cellar", "shop", "gas", "cabin", "freefall", "odyssey", "aquarius", "houston", "orbit") for b in beats for q in [b])
    amb = []
    for b in beats:
        if not split: amb.append(b); continue
        t0 = b["t0"]
        for q in b.get("sub") or [b]: amb.append({**{k: v for k, v in b.items() if k in ("amb", "nosteps")}, "s3d": q["s3d"], "dur": q["dur"], "t0": t0}); t0 += q["dur"]
    if split:   # effects once per beat, ambience and steps per picture
        for b in beats:
            for name, at, *g in b.get("sfx", []): put(name, b["t0"] + at, *g)
        beats = amb; X = .12
    for b in beats:
        d, s = b["dur"] + 2 * X, b["s3d"]; a = np.stack([_amb(rng, s, d, b.get("amb", ())), _amb(rng, s, d, b.get("amb", ()))]); m = a.mean(0); a = .55 * a + .45 * m; t = _t(d); a = a * np.minimum(1, np.minimum(t if b["t0"] > 0 else t + 9, d - t) / (2 * X)); i = _n(b["t0"] - X); j = max(0, -i); e = min(n, i + a.shape[1])
        bed[:, i + j:e] += a[:, j:e - i]
        for name, at, *g in b.get("sfx", []): put(name, b["t0"] + at, *g)
        for q, c in enumerate([c for c in s.get("cast", []) if str(c.get("kind", "")).startswith("horse") and c.get("act") in ("run", "walk", "trot")][:3]):   # hooves follow the gait
            run = c["act"] == "run"; per = .54 if run else 1.17; pat = (0, .12, .5, .62) if run else (0, .25, .5, .75); t0 = .05 + .13 * q
            while t0 < b["dur"]:
                for ph in pat:
                    if t0 + ph * per < b["dur"]: put("hoof", b["t0"] + t0 + ph * per, GAIN["hoof"] * (1 if run else .4) * (.6 if q else 1) * rng.uniform(.75, 1.1), rng.uniform(-.25, .25))
                t0 += per
        w = [c for c in s.get("cast", []) if c.get("act") == "walk" and not str(c.get("kind", "")).startswith("horse")]
        if w and not b.get("nosteps"):
            gr = "snow" if s.get("snow") else "grass" if s.get("set") in ("wilderness", "downs", "jungle") else "gravel"; t0 = .15
            while t0 < b["dur"] - .15:
                st = fx_step(rng, gr); i = _n(b["t0"] + t0); e = min(n, i + len(st)); fx[:, i:e] += st[:e - i] * GAIN["step"] * rng.uniform(.7, 1); t0 += .56
    fx = _reverb(rng, fx, 1.4, .16)
    if score_:   # music that turns with the picture (engine/score.py); the hum of the room steps back
        import score, kits
        mu = (kits if score_.get('kit') else score).make(total, **score_); e = np.sqrt(np.convolve((mu ** 2).mean(0)[::48], np.ones(400) / 400, "same")); mu *= 10 ** (SCORE_DB / 20) / (np.percentile(e, 80) + 1e-9); o = bed * 10 ** ((BACK_DB - 5) / 20) + mu + fx * .7
    else: mu = music(rng, total); o = (bed + mu * 10 ** (-2 / 20) * .55) * 10 ** (BACK_DB / 20) + fx * .8
    o *= np.minimum(1, (total - _t(total)[:n]) / .9).clip(0, 1)
    o = np.tanh(o * 1.1) / 1.1; w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1).T * 32000).astype("<i2").tobytes()); w.close()


def mix(voice, bed, out, total):
    """Voice stays in front: the bed goes down ~6 dB while somebody speaks, then everything to -14 LUFS."""
    fc = ("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][k];[1:a]aformat=channel_layouts=stereo[b];[b][k]sidechaincompress=threshold=0.03:ratio=2.2:attack=25:release=420[d];"
          f"[v][d]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", bed, "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)
