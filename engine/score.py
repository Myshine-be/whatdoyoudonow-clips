"""Film score that follows the story (Mo, 26/12/2026: "always the same monotone sound; make tension: upbeat, cymbals"). Everything is synthesised here: no samples, no licences.
episodes/<x>/score.json: {"<part>": {"bpm": 112, "root": 38, "style": "space"|"heist"|"chase", "plan": [[<beat>, "@word"|seconds, "<cue>"], ...]}}
A cue starts a new piece of music at that exact moment, so the music turns with the picture:
  hold   one low note, clock ticks            pulse  bass pulse, ticks, soft shaker        drive  + string ostinato, light drums
  chase  + war drums, cymbals, brass          drop   silence with a ringing tail           lift   warm chords that open up (hope)
  sad    slow chords, single piano notes      sneak  plucked bass, brushes, finger snaps
"+hit" after a cue = drum, cymbal and brass on that moment; "+rise" = a reversed cymbal and a climbing tone lead into it ("chase+rise+hit")."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
_n = lambda d: int(round(d * SR)); _t = lambda d: np.arange(_n(d)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); _norm = lambda x, p=1.0: x * p / (np.max(np.abs(x)) + 1e-9)
def _f(x, lo=None, hi=None, o=2):
    s = butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo, "high", fs=SR, output="sos") if lo else butter(o, hi, "low", fs=SR, output="sos"); return sosfilt(s, x)
def saw(f, x, ph=0.0, top=9000): return sum(np.sin(2 * np.pi * f * h * x + ph * h) / h for h in range(1, max(2, min(40, int(top / f)))))
_C = {}
def once(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]

# ---- instruments (one note each, mono) ----
def spicc(m, v=0): return once(("sp", m, v), lambda: _spicc(m, v))      # short bowed strings, a small section
def _spicc(m, v):
    r = np.random.default_rng(int(m) * 7 + v); x = _t(.34); o = np.zeros(len(x))
    for _ in range(5): o += saw(hz(m + r.normal(0, .07)), x, r.random() * 6)
    b = _f(r.standard_normal(len(x)), 1800, 6500) * np.exp(-x / .018); return _norm(_f(o, 110, 3600) * np.minimum(1, x / .009) * np.exp(-x / .095) + .9 * b)
def bass(m): return once(("ba", m), lambda: _bass(m))                    # analogue bass, filter closes
def _bass(m):
    x = _t(.32); f = hz(m); o = saw(f, x, top=3500) + saw(f * 1.006, x, 1, top=3500) + 1.2 * np.sin(2 * np.pi * f / 2 * x); a = _f(o, None, 1700); c = _f(o, None, 420); k = np.exp(-x / .07); return _norm(np.tanh(1.3 * (a * k + c * (1 - k))) * np.minimum(1, x / .004) * np.minimum(1, (.32 - x) / .06))
def pluck(m): return once(("pl", m), lambda: _pluck(m))                  # double bass, plucked
def _pluck(m):
    r = np.random.default_rng(int(m)); x = _t(.75); f = hz(m) * (1 + .012 * np.exp(-x / .03)); ph = 2 * np.pi * np.cumsum(f) / SR; o = sum(np.sin(ph * h) * np.exp(-x * (3.2 + 2.4 * h)) / h ** .9 for h in range(1, 9)); return _norm(o * np.minimum(1, x / .003) + .5 * _f(r.standard_normal(len(x)), 300, 1800) * np.exp(-x / .012))
def arp(m): return once(("ar", m), lambda: _arp(m))                      # soft synth note
def _arp(m):
    x = _t(.42); o = saw(hz(m), x, top=7000) + saw(hz(m) * 1.004, x, 2, top=7000); return _norm((_f(o, 150, 2600) * np.exp(-x / .06) + .5 * _f(o, 150, 900) * np.exp(-x / .14)) * np.minimum(1, x / .004))
def piano(m, d=3.0): return once(("pi", m, d), lambda: _piano(m, d))
def _piano(m, d):
    r = np.random.default_rng(int(m)); x = _t(d); f = hz(m); o = np.zeros(len(x))
    for de in (-.012, .01): o += sum(np.sin(2 * np.pi * f * 2 ** (de / 12) * h * np.sqrt(1 + .0004 * h * h) * x + r.random() * 6) * np.exp(-x * (.75 + .42 * h)) / h ** 1.35 for h in range(1, 12) if f * h < 9000)
    return _norm(o * np.minimum(1, x / .003) * np.minimum(1, (d - x) / .2) + .25 * _f(r.standard_normal(len(x)), 200, 1500) * np.exp(-x / .015))
def drum(k="big", v=0): return once(("dr", k, v), lambda: _drum(k, v))
def _drum(k, v):
    r = np.random.default_rng(v + 3)
    if k == "big":   # war drum
        x = _t(1.3); f = 52 + 62 * np.exp(-x / .035); o = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / .3) + .45 * np.sin(2 * np.pi * 1.62 * np.cumsum(f) / SR) * np.exp(-x / .14); return _norm(np.tanh(1.9 * (o + .55 * _f(r.standard_normal(len(x)), 120, 2200) * np.exp(-x / .028))))
    if k == "tom": x = _t(.6); f = 96 + 60 * np.exp(-x / .03); return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / .15) + .4 * _f(r.standard_normal(len(x)), 300, 3500) * np.exp(-x / .02))
    if k == "kick": x = _t(.35); f = 48 + 110 * np.exp(-x / .018); return _norm(np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / .1)))
    if k == "rim": x = _t(.09); return _norm(np.sin(2 * np.pi * 1720 * x) * np.exp(-x / .008) + .5 * np.sin(2 * np.pi * 880 * x) * np.exp(-x / .014) + .5 * _f(r.standard_normal(len(x)), 2000, 8000) * np.exp(-x / .005))
    if k == "tick": x = _t(.06); return _norm(np.sin(2 * np.pi * (3100 if v else 2500) * x) * np.exp(-x / .004) + .5 * _f(r.standard_normal(len(x)), 3000, 11000) * np.exp(-x / .0025))
    if k == "shaker": x = _t(.11); return _norm(_f(r.standard_normal(len(x)), 5200, 13000) * np.sin(np.pi * np.minimum(1, x / .11)) ** 1.6)
    if k == "hat": x = _t(.09); return _norm(_f(r.standard_normal(len(x)), 7200) * np.exp(-x / .02))
    if k == "brush": x = _t(.22); return _norm(_f(r.standard_normal(len(x)), 1800, 9000) * np.exp(-x / .05) * np.minimum(1, x / .012))
    if k == "snap": x = _t(.16); return _norm(_f(r.standard_normal(len(x)), 1500, 4200) * (np.exp(-x / .012) + .6 * np.exp(-np.abs(x - .013) / .005)) + .3 * np.sin(2 * np.pi * 2300 * x) * np.exp(-x / .01))
def cymbal(d=3.4, v=0): return once(("cy", d, v), lambda: _cym(d, v))    # crash: hundreds of inharmonic partials + air
def _cym(d, v):
    r = np.random.default_rng(40 + v); x = _t(d); o = np.zeros(len(x))
    for _ in range(90): f = 320 * 2 ** (r.random() * 5.2); o += np.sin(2 * np.pi * f * x + r.random() * 6) * np.exp(-x / (d * (.10 + .30 * r.random()) * (1.2 if f < 6000 else .7))) * r.uniform(.3, 1)
    w = r.standard_normal(len(x)); a = _f(w, 3200, 15000); return _norm(_f(_norm(o) * .75 + _norm(a * (np.exp(-x / (d * .16)) + .25 * np.exp(-x / .03))), 420) * np.minimum(1, x / .002) * np.minimum(1, (d - x) / .3))
def swell(d): return once(("sw", round(d, 2)), lambda: _swell(d))        # cymbal roll that grows, stops dead
def _swell(d): c = _cym(max(d, 1.2) * 1.25, 9)[:_n(d)][::-1]; x = _t(d)[:len(c)]; return _norm(c * (x / d) ** 1.3)
def riser(d, m):   # climbing tone with noise
    x = _t(d); f = hz(m) * 2 ** (1.0 * (x / d) ** 1.6); ph = 2 * np.pi * np.cumsum(f) / SR; o = sum(np.sin(ph * h * q) / h for h in range(1, 9) for q in (1, 1.006)); r = np.random.default_rng(5); return _norm(_f(o, 200, 3800) * (x / d) ** 2 * (.7 + .3 * np.sin(2 * np.pi * (4 * x + 6 * x * x / d)))) + .35 * _norm(_f(r.standard_normal(len(x)), 900, 7000) * (x / d) ** 2.5)
def braam(m): return once(("br", m), lambda: _braam(m))                  # low brass stab
def _braam(m):
    x = _t(2.6); r = np.random.default_rng(int(m)); o = np.zeros(len(x))
    for q in (m, m + 7, m + 12, m - 12):
        for _ in range(3): o += saw(hz(q + r.normal(0, .05)), x, r.random() * 6, top=5000) * (.7 if q > m else 1)
    b = _f(o, None, 420); a = _f(o, None, 2100); k = np.minimum(1, x / .05) * np.exp(-x / .55); return _norm(np.tanh(.35 * (b + a * k)) * np.minimum(1, x / .03) * np.exp(-x / .9) * np.minimum(1, (2.6 - x) / .3))
def pad(ms, d, bright=1500, seed=0):   # sustained strings, stereo
    x = _t(d); r = np.random.default_rng(seed); out = []
    for ch in (0, 1):
        o = np.zeros(len(x))
        for m in ms:
            for _ in range(3): o += saw(hz(m + r.normal(0, .06)) , x + .0006 * np.sin(2 * np.pi * r.uniform(4.2, 5.4) * x + r.random() * 6), r.random() * 6, top=4200) * (.8 if m < 55 else .55)
        out.append(_f(o, 70, bright))
    return np.stack(out) / (6 * len(ms) ** .5)

MIN = [0, 3, 7]; CHORDS = {"space": [(0, MIN), (-4, [0, 4, 7]), (3, [0, 4, 7]), (-2, [0, 4, 7])], "heist": [(0, MIN), (0, [0, 3, 8]), (5, MIN), (-5, [0, 4, 7])], "chase": [(0, MIN), (-4, [0, 4, 7]), (5, MIN), (-5, [0, 4, 10])]}
RIFF = {"space": [0, 7, 12, 15, 12, 7, 12, 19], "heist": [0, 3, 7, 8, 7, 3, 2, 3], "chase": [0, 0, 12, 0, 3, 0, 7, 8]}


def master(c):
    """Most people listen on a phone, which plays nothing below ~200 Hz: less sub, more middle, and overtones of the bass so the pulse stays audible there."""
    lo = _f(c, 32, 170); hi = c - _f(c, None, 170); h = _f(np.tanh(5 * lo), 230, 1500); return .42 * lo + 1.75 * hi + .20 * h + .55 * _f(hi, 1500, 6000)


def make(total, plan, bpm=112, root=38, style="space", seed=3):
    """plan = [(t, "cue+rise+hit"), ...] in seconds, first one at 0. Returns stereo, peak about 1."""
    r = np.random.default_rng(seed); N = _n(total) + _n(3); dry = np.zeros((2, N)); wet = np.zeros((2, N)); q = 60 / bpm; plan = sorted(plan); RH = ("pulse", "drive", "chase", "lift", "sneak", "hold")
    for k in range(1, len(plan)):   # without a hit the music flows on: the change waits for the nearest eighth, so nothing stumbles
        (a, x), (b, y) = plan[k - 1], plan[k]
        if x.split("+")[0] in RH and y.split("+")[0] in RH and "hit" not in y: plan[k] = (a + round((b - a) / (q / 2)) * q / 2, y)
    def put(s, t, g, pan=0.0, w=.3):
        i = _n(t); s = s if s.ndim == 2 else np.stack([s * (1 - pan), s * (1 + pan)])
        if i < 0: s = s[:, -i:]; i = 0
        e = min(N, i + s.shape[1])
        if e > i: dry[:, i:e] += s[:, :e - i] * g; wet[:, i:e] += s[:, :e - i] * g * w
    bars = 0; riff = RIFF[style]; CH = CHORDS[style]
    for k, (t0, cue) in enumerate(plan):
        t1 = plan[k + 1][0] if k + 1 < len(plan) else total; name, *opt = cue.split("+"); L = t1 - t0; nxt = plan[k + 1][1] if k + 1 < len(plan) else ""
        if "hit" in opt: put(drum("big"), t0, .95, 0, .5); put(cymbal(3.6, k % 3), t0, .42, r.uniform(-.2, .2), .4); put(braam(root), t0, .55, 0, .5)
        if "rise" in opt:
            d = min(2.4, max(.8, t0 - (plan[k - 1][0] if k else 0) - .1), max(.3, t0)); put(swell(d), t0 - d, .42, 0, .3); put(riser(d, root + 24), t0 - d, .13, 0, .5)
        end = t1 - (.12 if "rise" in nxt else 0); beats8 = q / 2; j = 0
        if name in ("hold", "pulse", "drive", "chase", "sad", "lift", "sneak"):   # chords under it
            c = 0; blen = 4 * q * (1 if name in ("chase", "lift") else 2)
            while c * blen < L - .05:
                deg, sh = CH[(bars + c) % 4] if name not in ("hold", "sneak") else CH[0]; d = min(blen + .5, L - c * blen + .5); up = {"lift": 24, "sad": 24}.get(name, 12); ms = [root + deg] + [root + deg + up + i for i in sh] + ([root + deg + up + 12] if name == "lift" else []); x = _t(d)
                p = pad(ms, d, {"hold": 700, "pulse": 900, "drive": 1300, "chase": 1900, "lift": 2600, "sad": 1700, "sneak": 700}[name], seed + k * 9 + c); a = min(1.2 if name in ("sad", "lift", "hold") else .25, d / 3); env = np.minimum(1, x / a) * np.minimum(1, (d - x) / .5); sw = np.linspace(.6, 1.15, len(x)) if name in ("lift", "drive") else 1
                put(p * env * sw, t0 + c * blen, {"hold": .34, "pulse": .26, "drive": .30, "chase": .36, "lift": .55, "sad": .5, "sneak": .16}[name], 0, .5); c += 1
            nb = max(1, c)
        while t0 + j * beats8 < end - .03:   # the grid in eighths starts again at every cue
            t = t0 + j * beats8; bar, s = divmod(j, 8); deg, sh = CH[(bars + bar // (1 if name in ("chase", "lift") else 2)) % 4]; tones = [0, 0, 12, sh[1], 0, sh[2], 12, sh[1]] if bar % 2 == 0 else [0, sh[1], sh[2], 0, 12, sh[2], sh[1], 0]; grow = min(1, .55 + .45 * (t - t0) / max(1.5, min(L, 6))); hum = r.uniform(.86, 1.0)
            if name == "hold":
                if s % 2 == 0: put(drum("tick", s % 4 // 2), t, .16 * hum, .25 if s % 4 else -.25, .35)
                if s == 0: put(piano(root + 12 + (0 if bar % 2 == 0 else 1), 3.0), t, .24, 0, .6)
            elif name in ("pulse", "drive", "chase"):
                hi = {"pulse": .7, "drive": .9, "chase": 1.0}[name]; put(bass(root + (deg if name != "pulse" else (0 if bar % 4 < 2 else deg)) + (12 if s in (3, 6) and name != "pulse" else 0)), t, .34 * hi * (1 if s % 2 == 0 else .72) * hum, 0, .06)
                put(drum("tick", s % 2) if name == "pulse" else drum("hat"), t, (.15 if name == "pulse" else .11) * hum * (1 if s % 2 else .7), .3 if s % 2 else -.3, .2)
                if name == "pulse" and s in (0, 4): put(drum("kick"), t, .34 * hum, 0, .15)
                if style == "space" and name != "chase":
                    for z in (0, 1): put(arp(root + 24 + riff[(2 * j + z) % 8]), t + z * beats8 / 2, .17 * grow * hi * hum, -.45 + .9 * ((2 * j + z) % 4) / 3, .5)
                if name in ("drive", "chase"):
                    for z in (0, 1): put(spicc(root + 24 + deg % 12 + tones[(2 * j + z) % 8], z), t + z * beats8 / 2, (.17 if name == "drive" else .21) * grow * (1.15 if z == 0 else .75) * hum, -.3, .35)
                    if name == "chase" and s % 2 == 0: put(spicc(root + 36 + deg % 12 + (sh[2] if s % 4 else sh[1]), 2), t, .13 * hum, .4, .4)
                    put(drum("shaker"), t + beats8 / 2, .07 * hum, .35, .15)
                if name == "drive":
                    if s in (0, 3, 6) : put(drum("tom", s), t, .30 * hum * grow, -.1, .35)
                    if s == 4: put(drum("rim"), t, .16 * hum, .2, .4)
                if name == "chase":
                    pat = {0: ("big", .62), 3: ("tom", .42), 4: ("big", .40), 6: ("big", .48), 7: ("tom", .40)}
                    if s in pat: put(drum(pat[s][0], s), t, pat[s][1] * hum, -.12 if s % 2 else .1, .4)
                    if bar % 4 == 3 and s >= 4: put(drum("tom", 5), t + beats8 / 2, .34 * hum, .25, .35)
                    if s == 0 and bar % 2 == 0: put(cymbal(2.4, bar % 3), t, .17, .25, .3)
            elif name == "sneak":
                walk = [0, None, 7, None, 3, 5, 7, None] if bar % 2 == 0 else [8, None, 7, None, 3, 2, -1, None]
                if walk[s] is not None: put(pluck(root + walk[s]), t, .50 * hum, 0, .18)
                put(drum("brush"), t + (beats8 * .16 if s % 2 else 0), (.12 if s % 4 == 2 else .06) * hum, .25, .2)
                if s in (2, 6): put(drum("snap"), t, .26 * hum, -.3, .5)
                if s == 0 and bar % 2 == 1: put(arp(root + 36 + 3), t, .10, .4, .8); put(arp(root + 36 + 2), t + beats8, .08, .4, .8)
            elif name == "sad":
                if s % 4 == 0: put(piano(root + 36 + deg % 12 + (sh + [12])[(bar * 2 + s // 4) % 4], 3.0), t, .26 * hum, -.15, .7)
            elif name == "lift":
                put(arp(root + 36 + deg % 12 + [0, 7, 12, 7][s % 4]), t, .13 * grow * hum, -.4 + .8 * (s % 2), .5)
                if s == 0: put(drum("big"), t, .34 * grow, 0, .5)
                if s == 0 and bar % 2 == 0: put(swell(min(1.6, 4 * q)), t + 8 * q - min(1.6, 4 * q), .16, 0, .3) if t + 8 * q < end else None
            j += 1
        if name in ("pulse", "drive", "chase", "sad", "lift"): bars += nb   # the next piece goes on with the next chord
        if name == "drop": put(piano(root + 12, 3.0), t0 + .02, .30, 0, .9); put(_f(np.sin(2 * np.pi * hz(root - 12) * _t(min(3, L + .5))) * np.exp(-_t(min(3, L + .5)) / 1.1), None, 200), t0, .4, 0, .2)
    ir = np.random.default_rng(1).standard_normal((2, _n(2.4))) * np.exp(-_t(2.4) / .55); ir = np.stack([_f(c, 220, 5200) for c in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    o = dry + .55 * np.stack([fftconvolve(wet[i], ir[i])[:N] for i in (0, 1)]); o = np.stack([master(c) for c in o])[:, :_n(total)]
    e = np.sqrt(np.convolve((o ** 2).mean(0)[::48], np.ones(700) / 700, "same")) + 1e-5; g = (e / np.percentile(e, 85)) ** -.32; g = np.interp(np.arange(o.shape[1]), np.arange(len(e)) * 48, np.minimum(g, 2.2)); return np.tanh(o * g * .9)   # quiet passages come closer, the big moments stay big
