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


FX = {"anvil": fx_anvil, "coins": fx_coins, "clash": fx_clash, "hoof": fx_hoof, "creak": fx_creak, "impact": fx_impact, "bodyfall": fx_bodyfall, "boom": fx_boom, "whoosh": fx_whoosh, "heartbeat": fx_heart, "step": fx_step}
GAIN = {"anvil": .4, "coins": .3, "clash": .5, "hoof": .42, "creak": .5, "arrow": .95, "impact": .9, "bodyfall": .8, "boom": .7, "whoosh": .35, "heartbeat": .6, "step": .13}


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
    if st in ("gallery", "round_church"): o += rms(_f(rng.standard_normal(len(o)), 90, 500), -38)
    elif st in ("alps", "pack_ice", "southern_ocean") or s.get("snow"): o += rms(wind(rng, d), -22)
    else:
        o += rms(wind(rng, d, .6), -31)
        if tm == "night": o += rms(crickets(rng, d) + 1e-9 * rng.standard_normal(len(o)), -40)
        elif tm in ("day", "dawn", "sunrise"): o += rms(birds(rng, d) + 1e-9 * rng.standard_normal(len(o)), -36)
    if "campfire" in pr or "fire" in pr : o += rms(fire(rng, d), -24)
    if any(q in pr for q in ("river", "stream", "water")): o += rms(river(rng, d), -26)
    return o


def make_bed(beats, total, out, seed=7):
    rng = np.random.default_rng(seed); n = _n(total); bed = np.zeros((2, n)); fx = np.zeros((2, n)); X = .25
    def put(name, t, g=None, pan=0.0):
        s, pre = fx_arrow(rng) if name == "arrow" else (FX[name](rng), 0); i = _n(t) - _n(pre)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); g = GAIN[name] if g is None else g
        if e > i: fx[0, i:e] += s[:e - i] * g * (1 - pan); fx[1, i:e] += s[:e - i] * g * (1 + pan)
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
            gr = "snow" if s.get("snow") else "grass" if s.get("set") in ("wilderness", "downs") else "gravel"; t0 = .15
            while t0 < b["dur"] - .15:
                st = fx_step(rng, gr); i = _n(b["t0"] + t0); e = min(n, i + len(st)); fx[:, i:e] += st[:e - i] * GAIN["step"] * rng.uniform(.7, 1); t0 += .56
    fx = _reverb(rng, fx, 1.4, .16); mu = music(rng, total)
    o = (bed + mu * 10 ** (-2 / 20) * .55) * 10 ** (BACK_DB / 20) + fx * .8; o *= np.minimum(1, (total - _t(total)[:n]) / .9).clip(0, 1)
    o = np.tanh(o * 1.1) / 1.1; w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1).T * 32000).astype("<i2").tobytes()); w.close()


def mix(voice, bed, out, total):
    """Voice stays in front: the bed goes down ~6 dB while somebody speaks, then everything to -14 LUFS."""
    fc = ("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][k];[1:a]aformat=channel_layouts=stereo[b];[b][k]sidechaincompress=threshold=0.03:ratio=2.2:attack=25:release=420[d];"
          f"[v][d]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", bed, "-filter_complex", fc, "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)
