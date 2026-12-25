"""Several pictures inside one sentence (Mo, 25/12/2026: "show what you talk about").
beat["cuts"] = [{"at": "hammer", "s3d": {...}}, ...]: from the moment that word is said the picture changes. "at" may also be a share 0-1.
beat["s3d"] is the first picture. The voice and captions do not change."""
import re
FPS = 30
def expand(b, words, dur):
    n = lambda w: re.sub(r"[^\w']", "", w).lower(); T, S, i = [0.0], [b["s3d"]], 0
    for c in b.get("cuts") or []:
        at = c["at"]
        if isinstance(at, str):
            k = next((q for q in range(i, len(words)) if n(words[q]["w"]) == n(at)), None)
            if k is None: raise SystemExit(f"cut word not found: {at!r} in {b['text']!r}")
            i, t = k + 1, words[k]["s"] - .1
        else: t = at * dur
        t = round(max(T[-1] + .4, t) * FPS) / FPS
        if t > dur - .4: raise SystemExit(f"cut too late: {at!r} in {b['text']!r} ({t:.2f} of {dur:.2f})")
        T.append(t); S.append(c["s3d"])
    return [{"s3d": s, "dur": (T[k + 1] if k + 1 < len(T) else dur) - T[k]} for k, s in enumerate(S)]
