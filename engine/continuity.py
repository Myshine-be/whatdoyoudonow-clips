"""ContinuityManager: one person, one state line. The look of a person (dirt, wear, wetness, one shoe) follows from the story day,
so every shot inherits the state of the shot before it. Identity (face, body, hair, dress) is fixed in engine/human/people.py.
    T = Track("juliane", {1: dict(dirt=.35, tear=.4), 10: dict(dirt=.85, tear=1)}); T.apply(episode_beats, [None, None, .., 1, 2, 4, 8, 10, 11])"""
class Track:
    def __init__(s, person, keys): s.person, s.keys = person, dict(sorted(keys.items()))
    def at(s, day):
        K = list(s.keys)
        if day <= K[0]: return dict(s.keys[K[0]])
        for a, b in zip(K, K[1:]):
            if day <= b:
                f = (day - a) / (b - a); A, B = s.keys[a], s.keys[b]; return {k: round(A.get(k, 0) + (B[k] - A.get(k, 0)) * f, 3) if isinstance(B[k], (int, float)) and not isinstance(B[k], bool) else A.get(k, B[k]) for k in B}
        return dict(s.keys[K[-1]])
    def apply(s, beats, days):
        assert len(beats) == len(days), (len(beats), len(days)); last = 0
        for b, d in zip(beats, days):
            if d is None: continue
            assert d >= last, "the story runs forward: a later beat cannot have an earlier day"; last = d
            def walk(x):
                if isinstance(x, list): [walk(y) for y in x]
                elif isinstance(x, dict):
                    if x.get("person") == s.person and not (x.get("state") or {}).get("hairUp"): x["state"] = {**(x.get("state") or {}), **s.at(d)}
                    [walk(y) for y in x.values()]
            walk(b)
        return beats


def check(beats, order=("predawn", "sunrise", "day", "sunset", "dusk", "moonlit", "night")):
    """Finds breaks in the story before anything is rendered. Returns a list of sentences; empty = fine.
    - same id = same person, same size and same clothes in every shot   - dirt and wear never go down unless the beat says "clean": true
    - a lost shoe stays lost   - a camera preset must aim at somebody who is in the shot"""
    out, who, last = [], {}, {}
    def shots(b): yield b["s3d"]; yield from (c["s3d"] for c in b.get("cuts", []) if isinstance(c, dict) and "s3d" in c)
    for i, b in enumerate(beats):
        for k, s in enumerate(shots(b)):
            n = f"beat {i} shot {k}"; ids = [c.get("id") or c.get("kind") for c in s.get("cast", [])]; on = s.get("cam", {}).get("on")
            if s.get("cam", {}).get("preset") and isinstance(on, str) and on not in ids: out.append(f"{n}: camera aims at '{on}', who is not in the shot")
            for c in s.get("cast", []):
                if not c.get("person"): continue
                key = c.get("id"); st = c.get("state") or {}; sig = (c["person"], c.get("scale", 1))
                if who.setdefault(key, sig) != sig: out.append(f"{n}: '{key}' changes from {who[key]} to {sig}")
                p = last.get(c["person"], {})
                if not b.get("clean"):
                    for q in ("dirt", "tear"):
                        if st.get(q, 0) < p.get(q, 0) - .15 and not s.get("flashback"): out.append(f"{n}: {q} of {c['person']} drops from {p[q]} to {st.get(q, 0)}")
                    if p.get("oneShoe") and not st.get("oneShoe") and not s.get("flashback"): out.append(f"{n}: the lost shoe of {c['person']} is back")
                if not s.get("flashback"): last[c["person"]] = {**p, **st}
    return out
