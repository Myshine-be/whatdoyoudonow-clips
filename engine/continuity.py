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
