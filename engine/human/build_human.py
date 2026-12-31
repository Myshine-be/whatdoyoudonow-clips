"""CharacterFactory: builds one anatomical person (a single continuous skin with eyelids, lips, nostrils, ears, hands, feet, teeth and tongue)
from the MakeHuman base mesh and its shape targets. All code here is our own; the mesh, targets and weights are MakeHuman assets (CC0 1.0).
Source files (not in this repo): $WDYDN_MH with base.obj, default_weights.mhw, targets.npz (github.com/makehumancommunity/makehuman, makehuman/data).
Usage: python3 engine/human/build_human.py juliane [...]   -> engine/render3d/people/<name>.json + .bin
"""
import json, os, sys, numpy as np, scipy.sparse as sp
import dress_up
HERE = os.path.dirname(os.path.abspath(__file__)); MH = os.environ.get("WDYDN_MH", "/home/claude/mh"); OUT = os.path.join(HERE, "..", "render3d", "people")
BONES = ["pelvis", "chest", "neck", "head"] + [s + j for s in "lr" for j in ("Sh", "El", "Wr", "Hip", "Kn", "An")] + [f"{s}F{f}{k}" for s in "lr" for f in range(1, 6) for k in range(1, 4)]
BI = {b: i for i, b in enumerate(BONES)}
UNITS = {"blinkL": "eye-left-closure", "blinkR": "eye-right-closure", "wideL": "eye-left-opened-up", "wideR": "eye-right-opened-up", "slitL": "eye-left-slit", "slitR": "eye-right-slit",
  "browDnL": "eyebrows-left-down", "browDnR": "eyebrows-right-down", "browOutL": "eyebrows-left-extern-up", "browOutR": "eyebrows-right-extern-up", "browInL": "eyebrows-left-inner-up", "browInR": "eyebrows-right-inner-up", "browUpL": "eyebrows-left-up", "browUpR": "eyebrows-right-up",
  "jaw": "mouth-open", "smile": "mouth-corner-puller", "frown": "mouth-depression", "lowerDown": "mouth-depression-retraction", "upperUp": "mouth-elevation", "press": "mouth-compression", "pucker": "mouth-pursing", "funnel": "mouth-protusion", "stretch": "mouth-retraction", "part": "mouth-parling",
  "sneerL": "nose-left-elevation", "sneerR": "nose-right-elevation", "flareL": "nose-left-dilatation", "flareR": "nose-right-dilatation", "neckTense": "neck-platysma"}

def load():
    V, F, T, FT, g = [], {}, [], {}, ""
    for l in open(f"{MH}/base.obj"):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("vt "): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith("g "): g = l.split()[1]
        elif l.startswith("f "):
            c = [x.split("/") for x in l.split()[1:]]; F.setdefault(g, []).append([int(x[0]) - 1 for x in c]); FT.setdefault(g, []).append([int(x[1]) - 1 for x in c])
    return np.array(V), {k: np.array(v) for k, v in F.items()}, np.array(T), {k: np.array(v) for k, v in FT.items()}
Z = None
def target(name):
    global Z
    if Z is None: p = f"{MH}/targets.npz"; Z = np.load(p if os.path.exists(p) else f"{MH}/w/makehuman/data/targets.npz")
    d = np.zeros((19158, 3)); d[Z[f"targets/{name}.index"]] = Z[f"targets/{name}.vector"].astype(float) * 1e-3; return d

def shape(V, c):
    """c: sex 0 woman..1 man, young/old/child weights, muscle, weight (-1..1), race dict, breast, details {target: weight}"""
    P = V.copy(); sx = c.get("sex", 0); age = {"young": 1.0, **c.get("age", {})}; s = sum(age.values())
    for sn, sw in (("female", 1 - sx), ("male", sx)):
        if sw <= 0: continue
        for a, aw in age.items():
            w = sw * aw / s
            if w <= 0: continue
            for r, rw in c.get("race", {"caucasian": 1}).items(): P += w * rw * target(f"macrodetails/{r}-{sn}-{a}")
            m, f = c.get("muscle", 0), c.get("weight", 0); u = lambda mm, ww: target(f"macrodetails/universal-{sn}-{a}-{mm}muscle-{ww}weight")
            P += w * ((1 - abs(m)) * u("average", "average") + abs(m) * u("max" if m > 0 else "min", "average"))
            if f: P += w * abs(f) * (u("average", "max" if f > 0 else "min") - u("average", "average"))
            pr = c.get("ideal", .5)
            if a != "baby": P += w * pr * target(f"macrodetails/proportions/{sn}-{a}-averagemuscle-averageweight-idealproportions")
            if sn == "female" and a != "child" and c.get("flat"): P += w * c["flat"] * target(f"breast/female-{a}-averagemuscle-averageweight-mincup-maxfirmness")
    for k, w in c.get("details", {}).items(): P += w * target(k) if "/l-" not in k else w * (target(k) + target(k.replace("/l-", "/r-")))
    return P

def weights():
    W = np.zeros((19158, len(BONES))); src = json.load(open(f"{MH}/default_weights.mhw"))["weights"]
    def split(b):
        s = "l" if b.endswith(".L") else "r"; n = b.split(".")[0]
        T = {"root": {"pelvis": 1}, "pelvis": {"pelvis": 1}, "spine05": {"pelvis": 1}, "spine04": {"pelvis": .6, "chest": .4}, "spine03": {"pelvis": .18, "chest": .82}, "spine02": {"chest": 1}, "spine01": {"chest": 1}, "breast": {"chest": 1},
          "clavicle": {"chest": .92, s + "Sh": .08}, "shoulder01": {"chest": .62, s + "Sh": .38}, "neck01": {"chest": .72, "neck": .28}, "neck02": {"chest": .38, "neck": .62}, "neck03": {"neck": .8, "head": .2},
          "upperarm01": {"chest": .1, s + "Sh": .9}, "upperarm02": {s + "Sh": 1}, "lowerarm01": {s + "El": 1}, "lowerarm02": {s + "El": .5, s + "Wr": .5}, "wrist": {s + "Wr": 1}, "upperleg01": {"pelvis": .12, s + "Hip": .88}, "upperleg02": {s + "Hip": 1}, "lowerleg01": {s + "Kn": 1}, "lowerleg02": {s + "Kn": 1}, "foot": {s + "An": 1}}
        if n in T: return T[n]
        if n.startswith("metacarpal"): return {s + "Wr": 1}
        if n.startswith("toe"): return {s + "An": 1}
        if n.startswith("finger"): return {f"{s}F{n[6]}{n[8]}": 1}
        return {"head": 1}
    for b, L in src.items():
        L = np.array(L); i = L[:, 0].astype(int)
        for t, k in split(b).items(): W[i, BI[t]] += k * L[:, 1]
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)

def frame(d, z, o):   # local -Y along d, Z as close as possible to z
    y = -d / np.linalg.norm(d); z = z - y * (z @ y); z /= np.linalg.norm(z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z), y, z, o; return M

THIGH, SHIN, UP, FORE, ANK = .44, .45, .30, .27, .066
def rig(P, F, W):
    """fit the limb lengths to our animation skeleton and give every bone its rest frame (figure metres, feet on 0)"""
    J = lambda n: P[np.unique(F["joint-" + n])].mean(0)
    k = (THIGH + SHIN) / (np.linalg.norm(J("l-knee") - J("l-upper-leg")) + np.linalg.norm(J("l-ankle") - J("l-knee"))); P = P * k
    fw = np.array([0, 0, 1.]); B = {}; tgt = {}
    hipY = (J("l-upper-leg")[1] + J("r-upper-leg")[1]) / 2; pel = np.array([0, hipY + .06, 0.])
    for n, o in (("pelvis", pel), ("chest", pel + [0, .2, 0]), ("neck", np.array([0, J("neck")[1] + .012, J("neck")[2]])), ("head", J("head") * [0, 1, 1] - [0, .02, 0])): M = np.eye(4); M[:3, 3] = o; B[n] = M
    A = {}   # axial stretch per bone
    for s, sg in (("l", 1), ("r", -1)):
        q = [J(f"{s}-{n}") for n in ("shoulder", "elbow", "hand")]; g = [J(f"{s}-{n}") for n in ("upper-leg", "knee", "ankle")]
        for n, a, b, L in ((s + "Sh", q[0], q[1], UP), (s + "El", q[1], q[2], FORE), (s + "Hip", g[0], g[1], THIGH), (s + "Kn", g[1], g[2], SHIN)): B[n] = frame(b - a, fw, a); A[n] = L / np.linalg.norm(b - a)
        kn = [J(f"{s}-finger-{f}-1") for f in range(1, 6)]; mid = (kn[2] + kn[3]) / 2 - q[2]; across = kn[1] - kn[4]; nrm = np.cross(mid, across) * sg; nrm = nrm if nrm @ (J(f"{s}-finger-3-3") - J(f"{s}-finger-3-1") * 1.0 - mid * 0 ) > -1 else nrm
        B[s + "Wr"] = frame(mid, nrm, q[2]); toe = J(f"{s}-foot-1") if f"joint-{s}-foot-1" in F else g[2] + fw; t = (toe - g[2]) * [1, 0, 1]; B[s + "An"] = frame(np.array([0, -1., 0]), t, g[2])
        for f in range(1, 6):
            p = [J(f"{s}-finger-{f}-{i}") for i in range(1, 5)]
            for i in range(3): B[f"{s}F{f}{i+1}"] = frame(p[i + 1] - p[i], nrm if f > 1 else nrm + .0 * across, p[i])
    # stretch the limbs: every vertex moves with its bones, bones scaled along their own axis
    new = {n: B[n].copy() for n in B}
    for s in "lr":
        for ch in ((s + "Sh", s + "El", s + "Wr"), (s + "Hip", s + "Kn", s + "An")):
            for a, b in ((ch[0], ch[1]), (ch[1], ch[2])): new[b][:3, 3] = new[a][:3, 3] - new[a][:3, 1] * np.linalg.norm(B[b][:3, 3] - B[a][:3, 3]) * A[a]
        for f in range(1, 6):
            for i in range(1, 4): new[f"{s}F{f}{i}"][:3, 3] += new[s + "Wr"][:3, 3] - B[s + "Wr"][:3, 3]
    Q = np.zeros_like(P)
    for n in BONES:
        S = np.eye(4); S[1, 1] = A.get(n, 1); X = new[n] @ S @ np.linalg.inv(B[n]); Q += W[:, [BI[n]]] * (P @ X[:3, :3].T + X[:3, 3])
    y0 = Q[:13380, 1].min(); Q[:, 1] -= y0
    for n in BONES: new[n][1, 3] -= y0
    f = ANK / ((new["lAn"][1, 3] + new["rAn"][1, 3]) / 2)
    return Q, new, k, f

def subdivide(F, n):
    """Catmull-Clark as a sparse matrix, so shape changes (morphs) and weights follow exactly"""
    E, ei = {}, 0; fe = np.zeros_like(F)
    for i, q in enumerate(F):
        for c in range(4):
            a, b = q[c], q[(c + 1) % 4]; key = (min(a, b), max(a, b))
            if key not in E: E[key] = [ei, []]; ei += 1
            fe[i, c] = E[key][0]; E[key][1].append(i)
    m = len(F); R, C, D = [], [], []; add = lambda r, c, d: (R.append(r), C.append(c), D.append(d))
    for i, q in enumerate(F):
        for v in q: add(n + ei + i, v, .25)
    ne = np.zeros(n); nf = np.zeros(n); bd = [[] for _ in range(n)]
    for (a, b), (e, fs) in E.items():
        if len(fs) == 2:
            for v in (a, b): add(n + e, v, .25)
            for f in fs:
                for v in F[f]: add(n + e, v, .0625)
        else:
            for v in (a, b): add(n + e, v, .5)
            bd[a].append(b); bd[b].append(a)
        ne[a] += 1; ne[b] += 1
    for q in F:
        for v in q: nf[v] += 1
    for (a, b), _ in E.items():
        for v, o in ((a, b), (b, a)):
            if not bd[v]: N = ne[v]; add(v, v, 1 / N / N); add(v, o, 1 / N / N)
    for q in F:
        for v in q:
            if not bd[v]:
                for o in q: add(v, o, .25 / nf[v] / nf[v])
    for v in range(n):
        if bd[v]: add(v, v, .75); [add(v, o, .125) for o in bd[v][:2]]
        elif ne[v]: add(v, v, (ne[v] - 3) / ne[v]); 
        else: add(v, v, 1)
    S = sp.csr_matrix((D, (R, C)), shape=(n + ei + m, n)); S = sp.diags(1 / np.asarray(S.sum(1)).ravel()) @ S
    Q = np.array([[q[c], n + fe[i, c], n + ei + i, n + fe[i, (c - 1) % 4]] for i, q in enumerate(F) for c in range(4)]); return S, Q
def subuv(T, FT):
    a = T[FT]; m = a.mean(1); return np.stack([np.stack([a[:, c], (a[:, c] + a[:, (c + 1) % 4]) / 2, m, (a[:, c] + a[:, (c - 1) % 4]) / 2], 1) for c in range(4)], 1).reshape(-1, 4, 2)

def corner(Q, UV, w):   # one render vertex per (point, uv)
    k = np.concatenate([Q.reshape(-1, 1), np.round(UV.reshape(-1, 2) * 1e5)], 1).astype(np.int64); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel().reshape(-1, 4)
    return u[:, 0], UV.reshape(-1, 2)[i], np.concatenate([inv[:, [0, 1, 2]], inv[:, [0, 2, 3]]])

class Pack:
    def __init__(s): s.b, s.o = [], 0
    def put(s, a): a = np.ascontiguousarray(a); r = [s.o, int(a.size), a.dtype.str[1:]]; b = a.tobytes(); b += b"\0" * (-len(b) % 4); s.b.append(b); s.o += len(b); return r
def top4(W):
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w /= w.sum(1, keepdims=True); return i.astype(np.uint8), np.round(w * 65535).astype(np.uint16)

def covered(Q, B, W, F, kind):
    """skin under the clothes does not exist in the model: only head, neck, arms (from the sleeve) and lower legs are kept"""
    if kind == "swim": return np.ones(len(F), bool)   # the whole skin; a shell round the hips (part "trousers") covers it
    if kind == "bare": arm = sum(W[:, BI[s + j]] for s in "lr" for j in ("Sh", "El", "Wr")) + sum(W[:, BI[f"{s}F{f}{k}"]] for s in "lr" for f in range(1, 6) for k in (1, 2, 3)); return ((Q[:, 1] > B["lHip"][1, 3] + .035) | (arm > .5))[F].all(1)   # bare chest, trousers
    top = B["neck"][1, 3]; lim = W[:, [BI[s + j] for s in "lr" for j in ("Sh",)]]; keep = np.zeros(len(Q), bool)
    keep |= (W[:, BI["head"]] + W[:, BI["neck"]] > .3) | (np.linalg.norm(Q - [0, top - .018, .004], axis=1) < .142)
    for s in "lr":
        a = np.linalg.inv(B[s + "Sh"]); t = -(Q @ a[1, :3] + a[1, 3]); arm = W[:, [BI[s + "Sh"], BI[s + "El"], BI[s + "Wr"]] + [BI[f"{s}F{f}{k}"] for f in range(1, 6) for k in (1, 2, 3)]].sum(1); keep |= (arm > .8) & (t > {"dress": .075, "man": .17}[kind])
        keep |= Q[:, 1] < B[s + "Kn"][1, 3] + {"dress": .13, "man": -9}[kind]
    return keep[F].all(1)

def build(name, c):
    V, F, T, FT = load(); W = weights(); P = shape(V, c); X0 = {k: target("expression/units/caucasian/" + u) for k, u in UNITS.items()}; ti, li = np.unique(F["helper-tongue"]), np.unique(F["helper-lower-teeth"])
    for k_ in ('jaw',): X0[k_][ti] = X0[k_][li].mean(0) * .92   # the tongue lies on the lower jaw
   
    Q, B, k, foot = rig(P, F, W); pk = Pack(); J = {"name": name, "bones": BONES, "bind": {n: [round(float(x), 6) for x in B[n].T.ravel()] for n in BONES}, "foot": foot, "look": c.get("look", {}), "clothes": c.get("clothes", "dress"), "parts": {}, "k": k}
    def part(nm, faces, uvs, lvl, ex=True):
        ids = np.unique(faces); mp = -np.ones(19158, int); mp[ids] = np.arange(len(ids)); f = mp[faces]; S = sp.identity(len(ids), format="csr"); uv = T[uvs]
        for _ in range(lvl): S2, f = subdivide(f, S.shape[0]); S = S2 @ S; uv = subuv(uv.reshape(-1, 2), np.arange(uv.shape[0] * 4).reshape(-1, 4))
        pos, w = S @ Q[ids], S @ W[ids]; vi, vuv, tri = corner(f, uv, w); bi, bw = top4(w)
        o = dict(n=len(pos), pos=pk.put(pos.astype(np.float32)), bi=pk.put(bi), bw=pk.put(bw), rv=pk.put(vi.astype(np.uint32)), uv=pk.put(vuv.astype(np.float32)), idx=pk.put(tri.astype(np.uint32)), morphs={})
        if ex:
            for m, d in X0.items():
                e = S @ (d[ids] * k); s = np.where(np.abs(e).max(1) > 2e-5)[0]
                if len(s): o["morphs"][m] = [pk.put(s.astype(np.uint32)), pk.put(np.round(e[s] * 5e5).clip(-32767, 32767).astype(np.int16))]
        J["parts"][nm] = o; return pos
    kf = covered(Q, B, W, F["body"], c.get("clothes", "dress")); body = part("body", F["body"][kf], FT["body"][kf], 1); part("tongue", F["helper-tongue"], FT["helper-tongue"], 1)
    r = np.random.default_rng(c.get("seed", 1)); fb = F["body"]; S1, f1 = subdivide(fb, 19158); Qb, Wb = S1 @ Q, S1 @ W; use = np.unique(f1); mp = np.zeros(len(Qb), int); mp[use] = np.arange(len(use)); Qb, Wb, f1 = Qb[use], Wb[use], mp[f1]; Nb = dress_up.normals(Qb, f1); eyes = {}
    for s in "lr": e = Q[np.unique(F[f"helper-{s}-eye"])]; eyes[s] = [*((e.max(0) + e.min(0)) / 2), (e.max(0) - e.min(0)).max() / 2]
    def strands(nm, P, W4, wd, col, M=None):
        m, K, _ = P.shape; t = np.gradient(P, axis=1).reshape(-1, 3); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; bi, bw = top4(W4)
        o = dict(n=m * K, strands=[m, K], q0=P.reshape(-1, 3).min(0).tolist(), q1=np.ptp(P.reshape(-1, 3), axis=0).tolist(), pos=pk.put(np.round((P.reshape(-1, 3) - P.reshape(-1, 3).min(0)) / np.ptp(P.reshape(-1, 3), axis=0) * 65535).astype(np.uint16)), nor=pk.put(np.round(t * 127).astype(np.int8)), ch=pk.put(np.round(W4[:, BI["chest"]] * 255).astype(np.uint8)), wd=pk.put((np.broadcast_to(wd, (m, K)).reshape(-1) * 5e7).round().astype(np.uint16)), sc=pk.put((col * 255).astype(np.uint8)), morphs={})   # ribbons are made when loading
        for k_, D in (M or {}).items():
            D = D.reshape(-1, 3); i = np.where(np.abs(D).max(1) > 2e-5)[0]
            if len(i): o["morphs"][k_] = [pk.put(i.astype(np.uint32)), pk.put(np.round(D[i] * 5e5).clip(-32767, 32767).astype(np.int16))]
        J["parts"][nm] = o
    P0 = J["parts"]["body"]; ey = (eyes["l"][1] + eyes["r"][1]) / 2; bp = np.frombuffer(b"".join(pk.b), "<f4", P0["pos"][1], P0["pos"][0]).reshape(-1, 3); jit = lambda p: .007 * (dress_up.vnoise(p * 160, 3) - .5); mask = sum(dress_up.hairline(bp, ey + o_, jit(bp)).astype(np.float32) for o_ in (0, .003, .006)) / 3 * (bp[:, 1] > ey - .08); rv0 = np.frombuffer(b"".join(pk.b), "<u4", P0["rv"][1], P0["rv"][0]); lt = Q[np.unique(np.concatenate([F["helper-lower-teeth"], F["helper-upper-teeth"]]))]; mc = lt.mean(0); ix0 = np.frombuffer(b"".join(pk.b), "<u4", P0["idx"][1], P0["idx"][0]).reshape(-1, 3); bn = dress_up.normals(bp, rv0[ix0]); inn = (np.linalg.norm((bp - mc) * [1, 1, .8], axis=1) < .075) & (((bp - mc) * bn).sum(1) < .0010) & (bp[:, 2] < mc[2] + .034) & (np.abs(bp[:, 0]) < .055) & (np.abs(bp[:, 1] - mc[1]) < .042); mask = np.where(inn, -1, mask); P0["ex"] = pk.put(mask[rv0].astype(np.float32))
    XM = {m: d * k for m, d in X0.items()}; bl = dress_up.brows_lashes(Q, F, eyes, XM, r, c.get("brow", 1))
    for nm, sel in (("brow", (0, 3)), ("lash", (1, 2, 4, 5))):
        for g, i in enumerate(sel): P_, wd, col, M = bl[i]; h = np.zeros((P_.shape[0] * P_.shape[1], len(BONES))); h[:, BI["head"]] = 1; strands(nm + str(g), P_, h, wd, col, M)
    for nm, (P_, f_, col_, M) in dress_up.teeth(Q, F, XM, r).items():
        w_ = np.zeros((len(P_), len(BONES))); w_[:, BI["head"]] = 1; bi, bw = top4(w_); o = dict(n=len(P_), pos=pk.put(P_.astype(np.float32)), bi=pk.put(bi), bw=pk.put(bw), col=pk.put(col_.astype(np.float32)), idx=pk.put(np.concatenate([f_[:, [0, 1, 2]], f_[:, [0, 2, 3]]]).astype(np.uint32)), morphs={}); J["parts"][nm] = o
        for k_, D in M.items():
            i = np.where(np.abs(D).max(1) > 2e-5)[0]
            if len(i): o["morphs"][k_] = [pk.put(i.astype(np.uint32)), pk.put(np.round(D[i] * 5e5).clip(-32767, 32767).astype(np.int16))]
    lt = Q[np.unique(F["helper-lower-teeth"])]; J["mouth"] = np.round(lt.mean(0), 5).tolist(); cb, cn, cw = Qb, Nb, Wb
    if c.get("dress") is not None:
        parts, yw = (dress_up.man_clothes if c["clothes"] in ("man", "bare", "swim") else dress_up.dress)(Q, F, W, B, BI, Qb, Nb, Wb, subdivide, c["dress"])
        bod_ = parts["bodice"]
        if c["clothes"] == "bare": parts = {k_: v_ for k_, v_ in parts.items() if k_ not in ("bodice", "trim")}
        if c["clothes"] == "swim":   # only a tight shell round hips and upper thighs, 1.4 cm off the skin; the scene lays foam on it
            hy = B["lHip"][1, 3]; ar_ = sum(Wb[:, BI[s + j]] for s in "lr" for j in ("Sh", "El", "Wr")); k_ = (Qb[:, 1] < hy + .085) & (Qb[:, 1] > hy - .150) & (np.abs(Qb[:, 0]) < .30) & (ar_ < .2); fk = f1[k_[f1].all(1)]; ids = np.unique(fk); mp = np.zeros(len(Qb), int); mp[ids] = np.arange(len(ids)); parts = {"trousers": ((Qb + Nb * .014)[ids], mp[fk], Wb[ids], Qb[ids][:, :2], np.zeros(len(ids)))}
        for nm, (P_, f_, w_, uv_, ex_) in parts.items():
            bi, bw = top4(w_); J["parts"][nm] = dict(n=len(P_), pos=pk.put(P_.astype(np.float32)), bi=pk.put(bi), bw=pk.put(bw), uv=pk.put(uv_.astype(np.float32)), ex=pk.put(ex_.astype(np.float32)), idx=pk.put(np.concatenate([f_[:, [0, 1, 2]], f_[:, [0, 2, 3]]]).astype(np.uint32)), morphs={})
        P_, f_, w_ = bod_[:3]
        if c["clothes"] not in ("bare", "swim"): cb, cn, cw = np.vstack([Qb, P_]), np.vstack([Nb, dress_up.normals(P_, f_)]), np.vstack([Wb, w_])
    if c.get("hair") is not None:
        P_, k_, wd, col = dress_up.groom(cb, cn, np.concatenate([f1[:, [0, 1, 2]], f1[:, [0, 2, 3]]]), cw, B, (eyes["l"][1] + eyes["r"][1]) / 2, c["hair"], r); h = np.zeros((P_.shape[0] * P_.shape[1], len(BONES))); h[:, BI["head"]] = 1 - k_.ravel(); h[:, BI["chest"]] = k_.ravel(); strands("hair", P_, h, wd, col)
    for s in "lr": e = Q[np.unique(F[f"helper-{s}-eye"])]; J[s + "Eye"] = [*(np.round((e.max(0) + e.min(0)) / 2, 6).tolist()), round(float((e.max(0) - e.min(0)).max() / 2), 6)]
    J["height"] = float(body[:, 1].max()); os.makedirs(OUT, exist_ok=True); open(f"{OUT}/{name}.bin", "wb").write(b"".join(pk.b)); json.dump(J, open(f"{OUT}/{name}.json", "w"), separators=(",", ":"))
    print(name, "points", {n: p["n"] for n, p in J["parts"].items()}, "MB", round(pk.o / 1e6, 1), "height", round(J["height"], 3), "k", round(k, 4), "foot", round(foot, 3), "eye", J["lEye"], "chest", B["chest"][:3, 3].round(3), "neck", B["neck"][:3, 3].round(3), "head", B["head"][:3, 3].round(3), "sh", B["lSh"][:3, 3].round(3), "hip", B["lHip"][:3, 3].round(3))
    return Q, B, J

if __name__ == "__main__":
    from people import PEOPLE
    for n in sys.argv[1:] or PEOPLE: build(n, PEOPLE[n])
