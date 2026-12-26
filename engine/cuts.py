"""Several pictures inside one sentence (Mo, 25/12/2026: "show what you talk about").
beat["cuts"] = [{"at": "hammer", "s3d": {...}}, ...]: from the moment that word is said the picture changes. "at" may also be a share 0-1.
beat["s3d"] is the first picture. The voice and captions do not change."""
import os, re
def movie_look(b):
    """Every new 3D shot gets the movie look with the 15 keywords (Mo, 25/12/2026). Only WDYDN_OLD_LOOK=1 or "look": false leaves it out."""
    if os.environ.get("WDYDN_OLD_LOOK"): return
    for s in [b.get("s3d")] + [c["s3d"] for c in b.get("cuts") or []]:
        if s and "look" not in s: s["look"] = True
FPS = 30
def sfx(lst, b, words, dur):
    """["coins", "@pay", .2] = .2 s after the picture that starts at the word "pay" (moves along when the voice changes)."""
    out = []
    for x in lst or []:
        if isinstance(x[1], str):
            ks = [str(c["at"]) for c in b.get("cuts") or []]; T, t = [0.0], 0.0
            for q in expand(b, words, dur): t += q["dur"]; T.append(t)
            x = [x[0], round(moment(x[1], b, words, dur, ks, T) + (x[2] if len(x) > 2 else 0), 3), *x[3:]]
        out.append(x)
    return out
def moment(at, b, words, dur, ks=None, T=None):
    """Seconds inside the beat at which "@word" starts: the picture that starts there, otherwise the spoken word itself."""
    if ks is None:
        ks = [str(c["at"]) for c in b.get("cuts") or []]; T, t = [0.0], 0.0
        for q in expand(b, words, dur): t += q["dur"]; T.append(t)
    w = at.lstrip("@")
    if w in ks: return T[ks.index(w) + 1]
    n = lambda q: re.sub(r"[^\w']", "", q).lower(); k = next((q for q in words if n(w) in [n(z) for z in q["w"].split()]), None)
    if k is None: raise SystemExit(f"sound word not found: {at!r} in {b['text']!r}")
    return k["s"]
def expand(b, words, dur):
    n = lambda w: re.sub(r"[^\w']", "", w).lower(); T, S, i = [0.0], [b["s3d"]], 0
    for c in b.get("cuts") or []:
        at = c["at"]
        if isinstance(at, str):
            k = next((q for q in range(i, len(words)) if n(at) in [n(x) for x in words[q]["w"].split()]), None)   # the voice sometimes joins two words ("You close")
            if k is None: raise SystemExit(f"cut word not found: {at!r} in {b['text']!r}")
            i, t = k + 1, words[k]["s"] - .1
        else: t = at * dur
        t = round(max(T[-1] + .4, t) * FPS) / FPS
        if t > dur - .4: raise SystemExit(f"cut too late: {at!r} in {b['text']!r} ({t:.2f} of {dur:.2f})")
        T.append(t); S.append(c["s3d"])
    return [{"s3d": s, "dur": (T[k + 1] if k + 1 < len(T) else dur) - T[k]} for k, s in enumerate(S)]
