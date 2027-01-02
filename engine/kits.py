"""SOUND KITS (Mo, 29/12/2026: "you use the same background sound every time; make new sound that fits every episode, situation, scenario").
Each episode owns ONE kit: its own instruments, scale, chords, rhythm, room and its own way to hit. Never use the kit of another episode (check() stops the build).
score.json per part: {"kit": "trunk", "bpm": 84, "root": 33, "plan": [...]}; the cues are the ones of score.py (hold pulse drive chase drop lift sad sneak, +hit +rise).
New story = new kit: choose instruments that belong to the time and place of the story, write a motif of its own, run `python3 engine/kits.py <kit>` for a sound test."""
import json, glob, os, sys
import numpy as np
from scipy.signal import fftconvolve
from score import SR, _n, _t, hz, _norm, _f, saw, once, drum, swell, piano
rg = np.random.default_rng
def env(x, a, d): return np.minimum(1, x / a) * np.exp(-x / d)
def bell(f, parts, T, seed=1): x = _t(T); r = rg(seed); return _norm(sum(np.sin(2 * np.pi * f * m * x + r.random() * 6) * a * np.exp(-x / (T * k)) for m, a, k in parts) * np.minimum(1, x / .0015))
# ---- melodic: f(midi, seconds) ----
def musicbox(m, d=1.6): return once(("mb", m), lambda: _norm(bell(hz(m), ((1, 1, .28), (2.01, .35, .16), (4.1, .30, .08), (6.8, .16, .05)), 1.8, int(m)) + .12 * _f(rg(int(m)).standard_normal(_n(1.8)), 3000, 9000) * np.exp(-_t(1.8) / .004)))
def marimba(m, d=.8): return once(("ma", m), lambda: bell(hz(m), ((1, 1, .22), (3.98, .28, .07), (9.2, .10, .03)), 1.0, int(m)))
def tongue(m, d=1.6): return once(("to", m), lambda: bell(hz(m), ((1, 1, .35), (2.0, .30, .22), (3.01, .18, .12), (5.1, .06, .05)), 2.0, int(m)))
def tubular(m, d=3): return once(("tu", m), lambda: bell(hz(m), ((.5, .3, .5), (1, .8, .4), (1.19, .5, .3), (1.5, .4, .25), (2, .6, .3), (2.66, .3, .15), (4.1, .2, .08)), 3.4, int(m)))
def glass(m, d=2.0):
    def f():
        x = _t(d); r = rg(int(m)); vib = 1 + .003 * np.sin(2 * np.pi * 4.6 * x + r.random() * 6); p = 2 * np.pi * np.cumsum(hz(m) * vib) / SR; return _norm((np.sin(p) + .18 * np.sin(2 * p) + .30 * np.sin(2.76 * p) * np.exp(-x / .4) + .10 * _f(r.standard_normal(len(x)), hz(m) * .97, hz(m) * 1.03)) * np.sin(np.pi * np.minimum(1, x / d)) ** .7)
    return once(("gl", m, round(d, 2)), f)
def ks(m, d=1.4, bright=.5, body=(180, 420), seed=0):   # plucked string (Karplus-Strong)
    def f():
        N = _n(d); r = rg(int(m) + seed); P = max(2, int(SR / hz(m))); b = _f(r.standard_normal(P * 4), None, 1500 + 7000 * bright)[-P:]; o = np.zeros(N + P); o[:P] = b; g = .994 if m < 55 else .989
        for i in range(P, N + P, P): e = min(i + P, N + P); q = o[i - P:e - P]; o[i:e] = g * (.5 * q + .5 * np.concatenate([[o[i - P - 1] if i > P else 0], q[:-1]]))
        o = o[:N]; return _norm((o + .8 * _f(o, *body)) * np.minimum(1, (d - _t(d)[:N]) / .06))
    return once(("ks", m, d, bright, seed), f)
def nylon(m, d=1.3): return ks(m, 1.3, .30)
def upright(m, d=1.1): return ks(m, 1.1, .12, (70, 260), 5)
def banjo(m, d=.7): return ks(m, .7, .9, (500, 1400), 9)
def reed(m, d=.5):   # accordion / bandoneon: two reeds a hair apart, bellows
    def f():
        x = _t(d); r = rg(int(m)); o = np.zeros(len(x))
        for de in (-.07, .07, 12.02): o += saw(hz(m + de), x, r.random() * 6, top=6500) * (.45 if de > 1 else 1)
        o = _f(o, 180, 3400) + .5 * _f(o, 700, 1500); return _norm(o * np.minimum(1, x / .035) * np.minimum(1, (d - x) / .05) * (.85 + .15 * np.sin(2 * np.pi * 5.6 * x)))
    return once(("re", m, round(d, 2)), f)
def organ(m, d=.5):   # small tonewheel organ
    def f(): x = _t(d); return _norm(sum(np.sin(2 * np.pi * hz(m) * h * x * (1 + .0008 * np.sin(2 * np.pi * 6.4 * x))) * a for h, a in ((.5, .6), (1, 1), (1.5, .5), (2, .5), (3, .35), (4, .22))) * np.minimum(1, x / .006) * np.minimum(1, (d - x) / .03) + .25 * _f(rg(int(m)).standard_normal(len(x)), 1200, 4000) * np.exp(-x / .004))
    return once(("or", m, round(d, 2)), f)
def flute(m, d=1.2):   # wooden flute, breathy
    def f(): x = _t(d); r = rg(int(m)); p = 2 * np.pi * np.cumsum(hz(m) * (1 + .006 * np.sin(2 * np.pi * 5 * x) * np.minimum(1, x / .4) - .02 * np.exp(-x / .04))) / SR; return _norm((np.sin(p) + .22 * np.sin(2 * p) + .10 * np.sin(3 * p) + .5 * _f(r.standard_normal(len(x)), hz(m) * .8, hz(m) * 2.6)) * np.minimum(1, x / .07) * np.minimum(1, (d - x) / .18))
    return once(("fl", m, round(d, 2)), f)
def cello(m, d=1.0):
    def f(): x = _t(d); r = rg(int(m)); o = saw(hz(m), x + .0007 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x / .3) / max(1, hz(m) / 110), 1, top=5000); return _norm((_f(o, 80, 1300) + .5 * _f(o, 1300, 2600) + .12 * _f(r.standard_normal(len(x)), 1500, 5000)) * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .09))
    return once(("ce", m, round(d, 2)), f)
def grit(m, d=.3):   # distorted low synth
    def f(): x = _t(.3); return _norm(np.tanh(4 * _f(saw(hz(m), x) + saw(hz(m) * 1.01, x, 2), 40, 900)) * np.minimum(1, x / .003) * np.exp(-x / .10))
    return once(("gr", m), f)
def subp(m, d=.4): return once(("su", m), lambda: _norm(np.tanh(2.2 * np.sin(2 * np.pi * hz(m) * _t(.45)) * env(_t(.45), .005, .16)) + .3 * np.sin(4 * np.pi * hz(m) * _t(.45)) * env(_t(.45), .005, .08)))
# ---- percussion ----
def P(k, v=0): return once(("pc", k, v), lambda: _p(k, v))
def _p(k, v):
    r = rg(v + 17); w = lambda d: r.standard_normal(_n(d))
    if k == "drop": x = _t(.42); f0 = (620, 780, 540)[v % 3]; return _norm(np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.minimum(1, x / .05) ** 2) / SR) * np.exp(-x / .055) * np.minimum(1, x / .002) + .25 * np.sin(2 * np.pi * 2100 * x) * np.exp(-x / .012))
    if k == "pipe": f = (148, 196, 171)[v % 3]; return _norm(bell(f, ((1, 1, .16), (2.71, .7, .09), (5.2, .4, .05), (8.6, .2, .03)), .9, v) + .3 * _f(w(.9), 200, 2200) * np.exp(-_t(.9) / .008))
    if k == "string": x = _t(3.0); return _norm(sum(np.sin(2 * np.pi * 32.7 * h * np.sqrt(1 + .0005 * h * h) * x + h) / h ** .7 * np.exp(-x * (.5 + .22 * h)) for h in range(1, 22)) + .5 * _f(w(3.0), 60, 900) * np.exp(-x / .04))
    if k == "clank": f = (412, 538, 303)[v % 3]; return _norm(bell(f, ((1, 1, .10), (1.52, .8, .08), (2.74, .7, .06), (4.17, .5, .04), (6.33, .3, .03)), 1.1, v) + .4 * _f(w(1.1), 800, 6000) * np.exp(-_t(1.1) / .006))
    if k == "bars": return _norm(sum(np.roll(np.pad(_p("clank", i % 3), (0, _n(.3))), _n(.055 * i)) * (.9 ** i) for i in range(4)))   # a tin cup along the bars
    if k == "knock": x = _t(.25); return _norm(np.sin(2 * np.pi * (230 + 40 * v) * x) * np.exp(-x / .022) + .5 * np.sin(2 * np.pi * 610 * x) * np.exp(-x / .010) + .4 * _f(w(.25), 300, 2500) * np.exp(-x / .005))
    if k == "tyre": x = _t(.16); return _norm(_f(w(.16), 90, 700) * np.exp(-x / .03) + .4 * np.sin(2 * np.pi * 74 * x) * np.exp(-x / .04))   # a joint in the road
    if k == "clap": x = _t(.22); return _norm(_f(w(.22), 900, 3600) * sum(np.where(x > t0, np.exp(-(x - t0) / .008), 0) for t0 in (0, .011, .022)) + _f(w(.22), 900, 3000) * np.where(x > .024, np.exp(-(x - .024) / .05), 0) * .6)
    if k == "frame": x = _t(.7); return _norm(np.sin(2 * np.pi * np.cumsum(78 + 34 * np.exp(-x / .03)) / SR) * np.exp(-x / .20) + .35 * _f(w(.7), 200, 1400) * np.exp(-x / .025))
    if k == "crack": x = _t(1.6); o = np.zeros(len(x));   # ice breaking
    if k == "crack":
        for _ in range(26): i = int(r.random() ** 2.2 * _n(.9)); q = _t(.10); f0 = r.uniform(500, 3800); o[i:i + len(q)] += r.uniform(.2, 1) * np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * np.exp(-q / .004))) / SR) * np.exp(-q / .012)
        return _norm(o + .5 * np.sin(2 * np.pi * 61 * x) * np.exp(-x / .25))
    if k == "heart": x = _t(.7); g = lambda t0: np.where(x > t0, np.sin(2 * np.pi * 54 * (x - t0)) * np.exp(-np.maximum(0, x - t0) / .055), 0); return _norm(np.tanh(2.5 * (g(0) + .7 * g(.24))))
    if k == "stomp": x = _t(.5); return _norm(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(58 + 80 * np.exp(-x / .015)) / SR) * np.exp(-x / .11)) + .3 * _f(w(.5), 150, 1800) * np.exp(-x / .03))
    if k == "snare": x = _t(.24); return _norm(.5 * np.sin(2 * np.pi * 190 * x) * np.exp(-x / .03) + _f(w(.24), 1400, 8000) * np.exp(-x / .055))
    if k == "geiger": x = _t(.03); return _norm(_f(w(.03), 2000, 12000) * np.exp(-x / .0016))
    if k == "scrape": x = _t(1.3); return _norm(_f(w(1.3), 700, 3200) * np.sin(np.pi * x / 1.3) ** 2 * (1 + .8 * np.sign(np.sin(2 * np.pi * (34 + 22 * x) * x))) + .3 * np.sin(2 * np.pi * (880 + 140 * x) * x) * np.sin(np.pi * x / 1.3) ** 2)
    if k == "foghorn": x = _t(2.6); return _norm(_f(sum(saw(hz(m), x, m, top=1500) for m in (34, 41, 34.1)), 60, 800) * np.minimum(1, x / .18) * np.minimum(1, (2.6 - x) / .9) + .1 * _f(w(2.6), 200, 900) * np.minimum(1, x / .2) * np.minimum(1, (2.6 - x) / .8))
    if k == "slam": x = _t(1.8); return _norm(np.tanh(2 * (np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-x / .02)) / SR) * np.exp(-x / .22))) + .6 * np.pad(_p("clank", 2), (0, _n(1.8) - _n(1.1))) + .5 * _f(w(1.8), 200, 2600) * np.exp(-x / .05))   # steel door / boot lid
    if k == "reverse": q = np.pad(_p("snare", 1), (0, _n(.3)))[::-1]; return _norm(_f(w(1.4), 500, 5000) * (_t(1.4) / 1.4) ** 3)
    if k == "gust": x = _t(3.0); return _norm(_f(w(3.0), 350, 1400) * np.sin(np.pi * x / 3.0) ** 2)
    if k == "orch": x = _t(1.4); return _norm(sum(saw(hz(m), x, m, top=6000) for m in (38, 50, 53, 56, 62, 65)) * np.minimum(1, x / .008) * np.exp(-x / .22) + 1.5 * _f(w(1.4), 200, 4000) * np.exp(-x / .02))   # short tutti stab
    return drum(k, v)
# ---- beds: f(list of midi, seconds, seed) -> stereo ----
def bed_strings(ms, d, s): from score import pad; return pad(ms, d, 1200, s) * 4
def _st(fn, ms, d, s): return np.stack([sum(fn(m, d, rg(s * 31 + c * 7 + i)) for i, m in enumerate(ms)) for c in (0, 1)]) / len(ms) ** .5
def bed_choir(ms, d, s):   # wordless voices
    def v(m, d, r): x = _t(d); o = sum(saw(hz(m + r.normal(0, .10)), x + .0009 * np.sin(2 * np.pi * r.uniform(4.6, 5.8) * x + r.random() * 6) * 110 / hz(m), r.random() * 6, top=4500) for _ in range(3)); return _f(o, 420, 760) + .55 * _f(o, 950, 1300) + .18 * _f(o, 2400, 3000)
    return _st(v, ms, d, s) * .75
def bed_drone(ms, d, s):   # one low note that breathes, dirty
    def v(m, d, r): x = _t(d); return np.tanh(1.5 * _f(saw(hz(m), x, r.random() * 6, top=1800) + saw(hz(m) * (1.004 + .002 * r.random()), x, 1, top=1800), 50, 520)) * (.75 + .25 * np.sin(2 * np.pi * .31 * x + r.random() * 6)) + .10 * _f(r.standard_normal(len(x)), 200, 700)
    return _st(v, ms[:2], d, s) * .8
def bed_reeds(ms, d, s): return _st(lambda m, d, r: reed(m, round(d, 2)) * (.8 + .2 * np.sin(2 * np.pi * .4 * _t(d)[:len(reed(m, round(d, 2)))])), ms, d, s) * .5
def bed_glass(ms, d, s): return _st(lambda m, d, r: glass(m + 12, round(d, 2)), ms[1:] or ms, d, s) * .55
def bed_tape(ms, d, s): return _st(lambda m, d, r: _f(organ(m, round(d, 2)) * (1 + .1 * np.sin(2 * np.pi * .8 * _t(d)[:len(organ(m, round(d, 2)))])), None, 1200), ms, d, s) * .55
def lowstring(m, d=2.2):   # one string deep in a piano, struck with a soft hammer, damped slowly
    def f(): x = _t(2.4); r = rg(int(m)); o = sum(np.sin(2 * np.pi * hz(m) * k * np.sqrt(1 + .0004 * k * k) * x + r.random() * 6) * (.9 / k ** .8) * np.exp(-x * (.7 + .32 * k)) for k in range(1, 15)); return _norm(np.tanh(1.3 * o) * np.minimum(1, x / .004) + .10 * _f(r.standard_normal(len(x)), 90, 700) * np.exp(-x / .02))
    return once(("ls", m), f)
def wetglass(m, d=2.0): return once(("wg", m, round(d, 2)), lambda: _norm(glass(m, max(1.2, round(d, 2))) * .8))
def bed_pipes(ms, d, s):   # air in the pipes: a hollow tone that leans, water far away in the wall
    def v(m, d, r): x = _t(d); w = r.standard_normal(len(x)); return .9 * _f(w, hz(m) * .985, hz(m) * 1.015) * (.7 + .3 * np.sin(2 * np.pi * .23 * x + r.random() * 6)) / (np.std(_f(w, hz(m) * .985, hz(m) * 1.015)) + 1e-9) * .3 + .05 * np.sin(2 * np.pi * hz(m) * x + .8 * np.sin(2 * np.pi * .17 * x)) + .03 * _f(w, 1800, 5200)
    return _st(v, ms, d, s) * .8
def bed_none(ms, d, s): return np.zeros((2, _n(d)))
def lips(m, d=1.0):   # a man whistles with a slow shake; every note is reached from just below
    def f(): x = _t(max(.35, round(d, 2) + .25)); r = rg(int(m)); T = len(x) / SR; p = hz(m) * (1 - .05 * np.exp(-x / .035) + .006 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, x / .25)); w = np.sin(2 * np.pi * np.cumsum(p) / SR); return _norm((w + .05 * np.sin(4 * np.pi * np.cumsum(p) / SR) + .22 * _f(r.standard_normal(len(x)), hz(m) * .93, hz(m) * 1.07)) * np.minimum(1, x / .03) * np.clip((T - x) / .14, 0, 1))
    return once(("lp", m, round(d, 2)), f)
m3, M3, dim, sus, phr = [0, 3, 7], [0, 4, 7], [0, 3, 6], [0, 5, 7], [0, 1, 7]
# perc lists: (step of the bar, sound, gain, pan). "steps" = eighths in a bar. motif: (step in 2 bars, scale note or None)
KITS = {
 # WHAT WOULD YOU DO #1: seams in the road, a broken music box that plays his whistle and never the last note, steel
 "trunk": dict(steps=8, swing=0, room=(.35, 1800), low=subp, lead=musicbox, up=36, bed=bed_drone, chords=[(0, m3), (0, dim), (1, M3), (0, m3)], motif=[(0, 7), (2, 10), (4, 12), (7, 10), (9, 5)], bass=[0, None, None, 0, None, None, 1, None],
   pulse=[(0, "tyre", .55, -.15), (1, "tyre", .38, .15), (4, "heart", .55, 0)], drive=[(0, "tyre", .6, -.2), (1, "tyre", .45, .2), (3, "knock", .30, .3), (4, "stomp", .5, 0), (6, "clank", .10, -.4)], chase=[(0, "stomp", .75, 0), (2, "clank", .22, .4), (3, "stomp", .5, 0), (4, "snare", .34, .1), (6, "stomp", .6, 0), (7, "knock", .4, -.3)], hit=[("slam", .95, 0)], rise="scrape"),
 # WHAT WOULD YOU DO #2, the shower: a drop that falls in time, warm pipes that knock in the wall, one low piano string, wet glass
 "shower": dict(steps=8, swing=0, room=(1.1, 5200), low=lowstring, lead=wetglass, up=24, bed=bed_pipes, chords=[(0, m3), (0, phr), (-2, M3), (0, dim)], motif=[(0, 12), (3, 13), (6, 12), (11, 7)], bass=[0, None, None, None, None, None, 0, None],
   pulse=[(0, "drop", .34, -.25), (3, "drop", .20, .35), (4, "heart", .55, 0)], drive=[(0, "pipe", .30, -.3), (0, "heart", .6, 0), (2, "drop", .24, .3), (3, "pipe", .16, .3), (4, "heart", .5, 0), (6, "drop", .20, -.4)], chase=[(0, "stomp", .72, 0), (1, "drop", .24, .4), (2, "pipe", .34, .3), (3, "stomp", .5, 0), (4, "snare", .26, 0), (5, "pipe", .26, -.3), (6, "stomp", .6, 0), (7, "drop", .26, -.4)], hit=[("string", 1.0, 0), ("slam", .55, 0)], rise="reverse"),
 # OPTION C (comedy): a duel at high noon in a hallway: a lonely whistle, one nylon bass string, boots and spurs; the chase gallops
 "optionc": dict(steps=8, swing=0, room=(1.3, 4200), low=nylon, lead=lips, up=36, bed=bed_strings, chords=[(0, m3), (-4, M3), (-2, M3), (0, m3)], motif=[(0, 7), (1, 12), (2, 14), (3, 15), (6, 14), (8, 10), (11, 12), (13, 7)], bass=[0, None, 0, 7, 0, None, 7, None],
   pulse=[(0, "stomp", .40, 0), (3, "clank", .05, .4), (4, "clap", .10, -.3)], drive=[(0, "stomp", .55, 0), (2, "snap", .16, .3), (3, "stomp", .30, 0), (4, "clap", .24, -.2), (6, "snap", .18, .3)], chase=[(0, "stomp", .7, 0), (2, "knock", .32, .3), (3, "knock", .26, -.3), (4, "snare", .32, 0), (6, "knock", .32, .3), (7, "knock", .26, -.3)], hit=[("stomp", .9, 0), ("string", .6, 0)], rise="reverse"),
 # THE DOG DOOR (comedy): a tiptoe on the upright bass, a plucked guitar that asks questions, knocks on wood like paws on a floor
 "dogdoor": dict(steps=8, swing=.16, room=(.35, 5200), low=upright, lead=nylon, up=24, bed=bed_reeds, chords=[(0, m3), (5, M3), (0, m3), (7, M3)], motif=[(0, 12), (2, 15), (3, 16), (5, 19), (8, 18), (10, 15), (11, 12), (14, 7)], bass=[0, None, 7, None, 3, None, 6, 7],
   pulse=[(0, "knock", .24, -.2), (3, "knock", .16, .3), (4, "snap", .16, .2)], drive=[(0, "stomp", .40, 0), (2, "knock", .26, .3), (3, "knock", .20, -.3), (4, "clap", .22, 0), (6, "snap", .2, .3)], chase=[(0, "stomp", .6, 0), (1, "knock", .24, .3), (2, "snare", .24, 0), (3, "knock", .24, -.3), (4, "stomp", .5, 0), (6, "snare", .3, .1), (7, "knock", .28, .3)], hit=[("stomp", .8, 0), ("knock", .5, .2)], rise="reverse"),
 # Alcatraz 1962: accordion of the music hour, upright bass, tin cup on the bars, fog horn
 "alcatraz": dict(steps=6, swing=0, room=(.9, 2600), low=upright, lead=reed, up=24, bed=bed_reeds, chords=[(0, m3), (5, m3), (7, M3), (0, m3)], motif=[(0, 12), (2, 15), (3, 14), (5, 12), (6, 11), (9, 7)], bass=[0, None, None, 7, None, None],
   pulse=[(0, "brush", .22, .2), (2, "snap", .20, -.3), (3, "brush", .22, .2), (5, "snap", .22, -.3)], drive=[(0, "stomp", .45, 0), (2, "brush", .26, .3), (3, "clank", .16, -.3), (5, "brush", .26, .3)], chase=[(0, "stomp", .7, 0), (1, "snare", .20, .2), (2, "snare", .26, .2), (3, "stomp", .55, 0), (4, "snare", .22, -.2), (5, "bars", .22, -.4)], hit=[("foghorn", .75, 0), ("slam", .6, 0)], rise="reverse"),
 # Banco Rio, Buenos Aires 2006: bandoneon, nylon guitar and hand claps in a tango step
 "bancorio": dict(steps=8, swing=0, room=(.45, 3600), low=upright, lead=nylon, up=24, bed=bed_reeds, chords=[(0, m3), (-4, M3), (5, m3), (7, M3)], motif=[(0, 12), (3, 11), (4, 12), (6, 15), (8, 14), (11, 12), (12, 11), (14, 7)], bass=[0, None, None, 0, 7, None, 0, None],
   pulse=[(0, "knock", .30, -.2), (3, "knock", .26, .2), (4, "clap", .16, .3), (6, "knock", .24, -.2)], drive=[(0, "stomp", .5, 0), (3, "stomp", .4, 0), (4, "clap", .30, .3), (6, "stomp", .42, 0), (7, "clap", .18, -.3)], chase=[(0, "stomp", .7, 0), (2, "clap", .28, .3), (3, "stomp", .6, 0), (4, "snare", .34, 0), (6, "stomp", .6, 0), (6, "clap", .3, -.3), (7, "clap", .22, .3)], hit=[("orch", .8, 0), ("stomp", .8, 0)], rise="reverse"),
 # Dyatlov Pass 1959: bowed glass, a far choir, wind, a frame drum, ice that cracks
 "dyatlov": dict(steps=6, swing=0, room=(1.7, 4200), low=cello, lead=flute, up=36, bed=bed_choir, chords=[(0, m3), (1, M3), (0, m3), (-2, M3)], motif=[(0, 7), (3, 8), (6, 3), (10, 0)], bass=[0, None, None, None, None, None],
   pulse=[(0, "frame", .42, 0), (4, "geiger", .10, .4)], drive=[(0, "frame", .6, 0), (3, "frame", .38, .15), (4, "frame", .30, -.15)], chase=[(0, "frame", .85, 0), (1, "frame", .35, .3), (2, "frame", .40, -.3), (3, "frame", .7, 0), (5, "frame", .5, .2)], hit=[("crack", .85, 0), ("frame", .9, 0)], rise="gust"),
 # machines, laboratories, signals
 "signal": dict(steps=7, swing=0, room=(.6, 5200), low=grit, lead=organ, up=24, bed=bed_tape, chords=[(0, sus), (0, m3), (3, sus), (-2, sus)], motif=[(0, 12), (2, 7), (3, 14), (5, 10), (7, 12), (10, 5)], bass=[0, None, 0, None, 12, None, None],
   pulse=[(0, "geiger", .30, -.3), (2, "geiger", .22, .3), (3, "geiger", .26, 0), (5, "geiger", .22, .4)], drive=[(0, "kick", .55, 0), (2, "geiger", .3, .3), (3, "snare", .22, 0), (5, "kick", .4, 0)], chase=[(0, "kick", .7, 0), (1, "hat", .14, .3), (2, "snare", .3, 0), (4, "kick", .6, 0), (5, "snare", .34, 0), (6, "hat", .16, -.3)], hit=[("orch", .6, 0), ("clank", .4, 0)], rise="scrape"),
 # frontier, desert, outlaws
 "frontier": dict(steps=8, swing=.12, room=(.8, 3800), low=upright, lead=banjo, up=24, bed=bed_strings, chords=[(0, m3), (-2, M3), (3, M3), (0, sus)], motif=[(0, 12), (1, 10), (2, 7), (4, 12), (6, 15), (8, 14), (10, 10), (12, 7)], bass=[0, None, None, None, 7, None, None, None],
   pulse=[(0, "stomp", .4, 0), (4, "clap", .18, .2)], drive=[(0, "stomp", .55, 0), (3, "stomp", .3, 0), (4, "clap", .3, .2), (6, "knock", .22, -.3)], chase=[(0, "stomp", .7, 0), (2, "knock", .32, .3), (3, "knock", .24, -.3), (4, "snare", .34, 0), (6, "knock", .3, .3), (7, "knock", .24, -.3)], hit=[("stomp", .9, 0), ("orch", .5, 0)], rise="gust"),
}

def make(total, plan, kit="trunk", bpm=100, root=36, style=None, seed=3, **over):
    K = {**(KITS[kit] if isinstance(kit, str) else kit), **over}; r = rg(seed); N = _n(total) + _n(4); dry = np.zeros((2, N)); wet = np.zeros((2, N)); st = 30 / bpm; S = K["steps"]; plan = sorted(plan)
    def put(s, t, g, pan=0.0, w=.3):
        i = _n(t); s = s if s.ndim == 2 else np.stack([s * (1 - pan), s * (1 + pan)])
        if i < 0: s = s[:, -i:]; i = 0
        e = min(N, i + s.shape[1])
        if e > i: dry[:, i:e] += s[:, :e - i] * g; wet[:, i:e] += s[:, :e - i] * g * w
    flow = ("hold", "pulse", "drive", "chase", "lift", "sad", "sneak"); bar0 = 0
    for k in range(1, len(plan)):
        (a, x), (b, y) = plan[k - 1], plan[k]
        if x.split("+")[0] in flow and y.split("+")[0] in flow and "hit" not in y: plan[k] = (a + max(1, round((b - a) / st)) * st, y)
    for k, (t0, cue) in enumerate(plan):
        t1 = plan[k + 1][0] if k + 1 < len(plan) else total; name, *opt = cue.split("+"); L = t1 - t0; nxt = plan[k + 1][1] if k + 1 < len(plan) else ""
        if "hit" in opt:
            for nme, g, p in K["hit"]: put(P(nme, k % 3), t0, g, p, .5)
        if "rise" in opt: q = P(K["rise"]); d = min(len(q) / SR, max(.35, t0 - (plan[k - 1][0] if k else 0))); q = q[-_n(d):] * np.linspace(0, 1, _n(d)) ** 1.2 if K["rise"] != "gust" else q[:_n(d)]; put(q, t0 - len(q) / SR, .34, 0, .4)
        end = t1 - (.10 if "rise" in nxt else 0)
        if name == "none": continue   # only the place itself
        if name == "drop": put(K["lead"](root + K["up"] + K["motif"][-1][1], 1.4), t0 + .05, .22, 0, 1.1); continue
        lvl = {"hold": .30, "pulse": .30, "drive": .34, "chase": .36, "lift": .46, "sad": .44, "sneak": .20}[name]; blen = S * st * (1 if name in ("chase", "lift") else 2); c = 0
        while c * blen < L - .05:   # the bed
            deg, sh = K["chords"][(bar0 + c) % len(K["chords"])] if name not in ("hold", "sneak") else K["chords"][0]
            if name == "lift": sh = M3
            d = round(min(blen + .4, L - c * blen + .4), 2); ms = [root + deg + 12] + [root + deg + (24 if name in ("lift", "sad") else 12) + i for i in sh]; x = _t(d); b = K["bed"](ms, d, seed + 11 * k + c); x = x[:b.shape[1]]; put(b / (np.abs(b).max() + 1e-6) * np.minimum(1, x / min(.9 if name in ("hold", "sad", "lift") else .12, d / 3)) * np.minimum(1, (d - x) / .4), t0 + c * blen, lvl, 0, .5); c += 1
        j = 0
        while t0 + j * st < end - .03:
            bar, s = divmod(j, S); t = t0 + j * st + (K["swing"] * st if s % 2 else 0); deg, sh = K["chords"][(bar0 + bar // (1 if name in ("chase", "lift") else 2)) % len(K["chords"])]; hum = r.uniform(.85, 1); deg = 0 if name in ("hold", "sneak") else deg; two = j % (2 * S)
            if name in ("pulse", "drive", "chase"):
                for q, nme, g, p in K[name]:
                    if q == s: put(P(nme, bar % 3), t, g * hum, p, .28)
                b = K["bass"][s]
                if b is not None: put(K["low"](root + deg + b + (12 if name == "chase" and bar % 2 else 0), st * 1.8), t, {"pulse": .34, "drive": .42, "chase": .46}[name] * hum, 0, .1)
                if name == "chase" and s % 2 == 1: put(K["low"](root + deg + 12 + sh[s % 3], st), t, .20 * hum, .1, .1)
            mot = [m for q, m in K["motif"] if q == two]
            if mot and name in ("pulse", "drive", "chase", "sneak", "sad", "lift") or (mot and name == "hold" and two == K["motif"][(bar // 2) % len(K["motif"])][0]):
                m = mot[0]; up = K["up"] + (0 if name != "chase" else 0); g = {"hold": .20, "pulse": .15, "drive": .20, "chase": .22, "sneak": .26, "sad": .30, "lift": .26}[name]; put(K["lead"](root + up + deg + m, st * (2.6 if name in ("sad", "hold", "lift") else 1.4)), t, g * hum, -.25 if s % 2 else .25, .7)
            if name == "sneak" and K["bass"][s] is not None: put(K["low"](root + K["bass"][s], st * 1.6), t, .40 * hum, 0, .15)
            if name in ("sneak", "hold") and s in (0, S // 2) : put(P(K["pulse"][0][1], bar % 3), t, .18 * hum, .2, .5)
            if name == "lift" and s == 0: put(P(K["drive"][0][1]), t, .30, 0, .4)
            j += 1
        bar0 += max(1, c)
    T, top = K["room"]; n = _n(max(.6, T * 2.6)); ir = rg(1).standard_normal((2, n)) * np.exp(-np.arange(n) / SR / (T * .42)); ir = np.stack([_f(q, 220, top) for q in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); o = dry + .6 * np.stack([fftconvolve(wet[i], ir[i])[:N] for i in (0, 1)])
    from score import master
    o = np.stack([master(q) for q in o])[:, :_n(total)]; e = np.sqrt(np.convolve((o ** 2).mean(0)[::48], np.ones(700) / 700, "same")) + 1e-5; g = (e / np.percentile(e, 85)) ** -.12; g = np.interp(np.arange(o.shape[1]), np.arange(len(e)) * 48, np.minimum(g, 1.5)); return np.tanh(o * g * .9 / (np.percentile(np.abs(o * g), 99.5) + 1e-9) * .8)

def check(score_json):
    """One kit per episode: stops the build when another episode already uses this kit."""
    me = os.path.dirname(os.path.abspath(score_json)); base = lambda p: "-".join(os.path.basename(p).split("-")[:1]); mine = {q.get("kit") for q in json.load(open(score_json)).values()} - {None}
    for f in glob.glob(os.path.join(os.path.dirname(me), "*", "score.json")):
        d = os.path.dirname(os.path.abspath(f))
        if base(d) == base(me): continue
        both = mine & ({q.get("kit") for q in json.load(open(f)).values()} - {None})
        if both: raise SystemExit(f"music: kit {both} already belongs to {os.path.basename(d)}. Make a new one in engine/kits.py (Mo, 29/12/2026)")

if __name__ == "__main__":
    import wave
    for k in sys.argv[1:] or KITS:
        o = make(24, [(0, "hold+hit"), (4, "pulse"), (8, "drive+rise"), (12, "chase+rise+hit"), (17, "drop"), (18.5, "sad"), (21.5, "lift+rise")], k); assert np.isfinite(o).all()
        w = wave.open(f"/tmp/kit_{k}.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1).T * 32000).astype("<i2").tobytes()); print(k, round(float(np.sqrt((o ** 2).mean())), 3))
