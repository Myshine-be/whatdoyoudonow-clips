"""CHANNEL STATS: which videos beat the channel's own median (skill content-studio, 31/12/2026).
Input: the saved JSON of Metricool getAnalyticsDataByMetrics, one per network ({"headers":[{"columns":[..]}],"rows":[..]}).
python3 engine/channel_stats.py tiktok=<file> instagram=<file> facebook=<file> youtube=<file>
Needed ids: TKPO02,05,06,07,08,09,10,13,14 | IGRE02,03,07,10,12,21,23,24,30 | FBRE02,05,08,10,13 | YTVP02,17,06,08,09"""
import json, re, statistics as st, sys
SER = [("Silent City", "silent city|thesilentcity|zombie|60 days|follow it"), ("Trunk", "trunk|wrong name|whistl"), ("Shower", "shower|chain on your|in the shower"), ("Option C", "option c"), ("Marshal", "marshal|castle wall|hedge|medieval"), ("Juliane", "juliane|caiman|one shoe|candy|two miles|ninety-two|2 miles|jungle"), ("Apollo", "apollo"), ("Ötzi", "ötzi|otzi|arrow|5,300|axe"), ("Glass", "glass|grizzly|crawled|left him for dead|wait for him to die|his rifle")]
COL = {"tiktok": dict(t="TKPO02", x="TKPO05", v="TKPO07", dur="TKPO06", tot="TKPO14", com="TKPO09", sh="TKPO10", li="TKPO08"), "instagram": dict(t="IGRE02", x="IGRE03", v="IGRE23", w="IGRE24", skip="IGRE30", com="IGRE07", sh="IGRE21", li="IGRE10", sa="IGRE12"),
       "facebook": dict(t="FBRE02", x="FBRE05", v="FBRE10", w="FBRE13", li="FBRE08"), "youtube": dict(t="YTVP02", x="YTVP17", v="YTVP06", w="YTVP08", li="YTVP09")}
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def load(net, f):
    d = json.load(open(f)); c = d["headers"][0]["columns"]; out = []
    for r in d["rows"]:
        q = dict(zip(c, r)); o = {k: q.get(i) for k, i in COL[net].items()}; o = {k: (v if k in "tx" else num(v)) for k, v in o.items()}; o["v"] = o["v"] or 0
        if net == "tiktok": o["w"] = (o["tot"] or 0) / max(1, o["v"])
        if net == "youtube" and "#shorts" not in o["x"].lower(): continue
        o["s"] = next((n for n, p in SER if re.search(p, o["x"].lower())), "other"); out.append(o)
    return out
if __name__ == "__main__":
    for a in sys.argv[1:]:
        net, f = a.split("=", 1); R = load(net, f); m = st.median(o["v"] for o in R); print(f"\n== {net}: {len(R)} videos, median {m:.0f} views, x3 = {3 * m:.0f}")
        G = {}
        for o in R: G.setdefault(o["s"], []).append(o)
        med = lambda L, k: (lambda q: round(st.median(q), 1) if q else None)([o[k] for o in L if o.get(k) is not None])
        for s, L in sorted(G.items(), key=lambda q: -st.median(o["v"] for o in q[1])): print(f"  {s:12} n={len(L):2} median {st.median(o['v'] for o in L):6.0f} views  watch {med(L, 'w')} s  skip {med(L, 'skip')}  comments {sum(o.get('com') or 0 for o in L):.0f}  shares {sum(o.get('sh') or 0 for o in L):.0f}  likes/1000 {1000 * sum(o['li'] or 0 for o in L) / max(1, sum(o['v'] for o in L)):.1f}")
        for o in sorted(R, key=lambda o: -o["v"])[:6]: print(f"   {'x%.1f' % (o['v'] / max(1, m)):>6} {o['v']:6.0f}  {o['t'][4:8]} {o['t'][8:10]}h  {(o['x'].splitlines() or [''])[0][:80]}")
        if net == "instagram":
            q = sorted(R, key=lambda o: o["skip"] or 99); print("  lowest skip:", [(o["skip"], int(o["v"]), o["x"].splitlines()[0][:45]) for o in q[:5]]); print("  highest skip:", [(o["skip"], int(o["v"]), o["x"].splitlines()[0][:45]) for o in q[-5:]])
            xs = [o["skip"] for o in R if o["skip"]]; ys = [o["v"] for o in R if o["skip"]]; print("  correlation skip-views (rank):", round(st.correlation(xs, ys, method="ranked"), 2), " watch-views:", round(st.correlation([o["w"] for o in R], [o["v"] for o in R], method="ranked"), 2))
