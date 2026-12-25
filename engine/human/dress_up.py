"""Hair, eyebrows, eyelashes and clothes for a person from build_human.py. Strands follow the scalp, hang down and are pushed out of the body;
clothes are fitted on the body, then relaxed by a small cloth simulation (cloth.c), so the folds are real folds. Our own code, fixed seeds."""
import ctypes, os, scipy.sparse.csgraph, subprocess, numpy as np
from scipy.spatial import cKDTree, Delaunay
HERE = os.path.dirname(os.path.abspath(__file__)); sm = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
def lib():
    so = "/tmp/wdydn_cloth.so"
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(HERE + "/cloth.c"): subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", HERE + "/cloth.c", "-o", so, "-lm"], check=True)
    return ctypes.CDLL(so)
def normals(P, F):
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for c in range(3): np.add.at(N, T[:, c], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def vnoise(p, seed=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); o = 0
    h = lambda a: (np.sin(a[:, 0] * 127.1 + a[:, 1] * 311.7 + a[:, 2] * 74.7 + seed * 19.3) * 43758.5453) % 1
    for c in range(8): d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); o = o + h(i + d) * np.prod(np.where(d, f, 1 - f), 1)
    return o

class Strands:   # centre lines; the shader widens them towards the camera
    def __init__(s): s.P, s.W, s.D, s.ex, s.co, s.n = [], [], [], [], [], 0; s.idx, s.rv, s.side = [], [], []
    def add(s, P, W, width, col, D=None):
        """P strands x points x 3, W bone weights per strand/point, width per strand/point, col per strand (0..1 random, clump)"""
        m, k, _ = P.shape; b = s.n + np.arange(m * k).reshape(m, k); s.P.append(P.reshape(-1, 3)); s.W.append(W.reshape(m * k, -1)); s.D.append(None if D is None else D); s.n += m * k
        t = np.broadcast_to(np.linspace(0, 1, k), (m, k)); base = 2 * sum(len(r) // 2 for r in s.rv); v = base + 2 * np.arange(m * k).reshape(m, k)
        s.rv.append(np.repeat(b.ravel(), 2)); s.ex.append(np.stack([np.tile([-1., 1.], m * k), np.repeat(width.ravel(), 2), np.repeat(t.ravel(), 2), np.repeat(np.broadcast_to(col[:, None], (m, k)).ravel(), 2)], 1))
        a, c = v[:, :-1].ravel(), v[:, 1:].ravel(); s.idx.append(np.concatenate([np.stack([a, a + 1, c], 1), np.stack([a + 1, c + 1, c], 1)]))
    def tangents(s):
        out = []
        for P, e in zip(s.P, s.ex): pass
        return None

def surf(Q, F, box):
    """front surface patch seen from +z: returns f(x, y) -> (triangle vertex ids, barycentric weights)"""
    v = np.unique(F); v = v[(Q[v, 0] > box[0]) & (Q[v, 0] < box[1]) & (Q[v, 1] > box[2]) & (Q[v, 1] < box[3]) & (Q[v, 2] > box[4])]; T = Delaunay(Q[v, :2])
    def f(xy): s = T.find_simplex(xy); b = np.einsum("nij,nj->ni", T.transform[s, :2], xy - T.transform[s, 2]); return v[T.simplices[s]], np.concatenate([b, 1 - b.sum(1, keepdims=True)], 1), s >= 0
    return f

def brows_lashes(Q, F, eyes, X, r, thick=1.0):
    """X: dict morph -> deltas (19158 x 3). returns points (strand, k, 3), widths, colours, morph deltas"""
    out = []; N = normals(Q, F["body"])
    for s, (ex, ey, ez, R) in eyes.items():
        sg = 1 if s == "l" else -1; f = surf(Q, F["body"], (ex - .05, ex + .05, ey + .004, ey + .06, ez - .03)); n = int(620 * thick); u = r.random(n) ** .92; v = r.normal(0, .5, n).clip(-1, 1)
        w = (.0042 * (1 - u) ** .5 + .0012) * (.55 + .45 * sm(u / .12)); x = ex + sg * (-.0205 + .049 * u); y = ey + .0205 + .0075 * np.sin(np.pi * np.clip(u * .72 + .04, 0, 1)) ** 1.3 - .004 * sm((u - .75) / .25) + v * w
        t, b, ok = f(np.stack([x, y], 1)); t, b, u, v = t[ok], b[ok], u[ok], v[ok]; p = np.einsum("ni,nij->nj", b, Q[t]); nn = np.einsum("ni,nij->nj", b, N[t]); up = 1.05 * (1 - sm(u / .4)) - .30 * v - .25 * sm((u - .5) / .5) + .12
        d = np.stack([sg * np.cos(up), np.sin(up), 0 * up], 1); d += r.normal(0, .09, d.shape); d -= nn * (d * nn).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); L = (.0085 + .004 * r.random(len(u))) * (1 - .45 * u); k = np.linspace(0, 1, 5)[None, :, None]
        P = p[:, None] + d[:, None] * L[:, None, None] * k + nn[:, None] * (.0004 + .0016 * np.sin(k * 2.2)); bend = np.array([0, -1., 0]) * .0016 * k ** 2 * (1 - u)[:, None, None]; P = P + bend
        M = {m: np.repeat(np.einsum("ni,nij->nj", b, D[t])[:, None], 5, 1) for m, D in X.items()}; out.append((P, np.broadcast_to(.00015 * (1.15 - np.linspace(0, 1, 5) ** 2 * .85), P.shape[:2]), r.random(len(P)) * .5, M))
        for part, up_ in ((1, 1), (2, 1)):   # both helper strips; the strip above the eye is the upper row
            ids = np.unique(F[f"helper-{s}-eyelashes-{part}"]); c = np.array([ex, ey, ez]); rad = np.linalg.norm(Q[ids] - c, axis=1); upper = Q[ids, 1].mean() > ey; tr = cKDTree(Q[np.unique(F["body"])]); dist = tr.query(Q[ids])[0]
            inn = ids[dist < .0016]; inn = inn[np.argsort(Q[inn, 0])]; m = 95 if upper else 50; xs = np.sort(r.random(m)); q = np.interp(xs, np.linspace(0, 1, len(inn)), np.arange(len(inn))); i0 = np.floor(q).astype(int).clip(0, len(inn) - 2); fr = (q - i0)[:, None]
            root = Q[inn[i0]] * (1 - fr) + Q[inn[i0 + 1]] * fr; o = (root - c) / np.linalg.norm(root - c, axis=1, keepdims=True); lat = (root[:, 0] - ex) / .017; d = o * .75 + np.stack([lat * .55, np.full(m, .12 if upper else -.35), np.full(m, .35)], 1) + r.normal(0, .07, (m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
            edge = 1 - .55 * np.abs(xs * 2 - 1) ** 3; L = (.0074 if upper else .0032) * edge * (.75 + .4 * r.random(m)); k = np.linspace(0, 1, 6)[None, :, None]; P = root[:, None] + d[:, None] * L[:, None, None] * k + np.array([0, 1., .1]) * (.0036 if upper else -.0010) * k ** 2.2 * (L / .0078)[:, None, None]
            M = {mm: np.repeat((D[inn[i0]] * (1 - fr) + D[inn[i0 + 1]] * fr)[:, None], 6, 1) for mm, D in X.items()}; out.append((P, np.broadcast_to((.00016 if upper else .0001) * (1.15 - np.linspace(0, 1, 6)), P.shape[:2]), r.random(m) * .15, M))
    return out

def hairline(Q, eyeY, jitter):
    a = np.abs(np.degrees(np.arctan2(Q[:, 0], Q[:, 2] - .035))); h = np.interp(a, [0, 25, 42, 58, 72, 84, 98, 112, 130, 150, 180], [.074, .073, .068, .052, .016, .000, .030, .016, -.030, -.055, -.060]); return Q[:, 1] > eyeY + h + jitter

def groom(Qb, Nb, tri, W, B, eyeY, o, r):
    """long hair with a parting: roots on the scalp, layered, clumped, hanging, colliding with head, neck, shoulders and clothes"""
    n, L0, part = o.get("n", 13000), o.get("len", .40), o.get("part", .006); ctr = Qb[tri].mean(1); ar = np.linalg.norm(np.cross(Qb[tri[:, 1]] - Qb[tri[:, 0]], Qb[tri[:, 2]] - Qb[tri[:, 0]]), axis=1); sel = hairline(ctr, eyeY, .006 * (vnoise(ctr * 160, 3) - .5) + .003 * (vnoise(ctr * 500, 5) - .5)) & (ctr[:, 1] > eyeY - .07)
    p_ = np.where(sel, ar * (1 + 3.2 * np.exp(-((ctr[:, 0] - part) / .009) ** 2) + 1.0 * np.exp(-((ctr[:, 1] - eyeY - .072) / .012) ** 2) * (ctr[:, 2] > .08)), 0); t = tri[r.choice(len(tri), n, p=p_ / p_.sum())]; b = r.dirichlet([1, 1, 1], n)
    root = np.einsum("ni,nij->nj", b, Qb[t]); nn = np.einsum("ni,nij->nj", b, Nb[t]); K = o.get("points", 24); sk = np.linspace(0, 1, K) ** 1.45;  sd = np.sign(root[:, 0] - part + r.normal(0, .0016, n)); sd[sd == 0] = 1
    nc = o.get("clumps", 620); sk3 = np.concatenate([root * [1, .8, 1], sd[:, None]], 1); cid = cKDTree(sk3[:nc]).query(sk3)[1]; high = sm((root[:, 1] - eyeY + .05) / .15); L = L0 * (.86 + .2 * r.random(n)) * (1 + .05 * vnoise(root * 30, 2)) + .10 * high * np.clip(L0 * 5 - .15, .12, 1); fly = r.random(n) < .022; L[fly] *= .55 + .5 * r.random(fly.sum())
    tree = cKDTree(Qb); back = sm((.03 - root[:, 2]) / .06); d = nn * .10 + np.stack([sd * (.80 - .35 * back) * sm(np.abs(root[:, 0] - part) / .02 + .35), np.full(n, -.05), -.40 - .5 * back], 1); frn = sm((root[:, 2] - .055) / .04); d = d * (1 - frn)[:, None] + np.stack([sd * (.55 + 9 * np.minimum(np.abs(root[:, 0] - part), .05)), np.full(n, .12), np.full(n, -.62)], 1) * frn[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); P = np.zeros((n, K, 3)); P[:, 0] = root - nn * .001; lay = .0022 + .021 * high ** 1.1 * (.35 + .65 * r.random(n)); ph = r.random(n) * 6.28; wav = o.get("wave", .004)
    for i in range(1, K):
        s = sk[i]; st = (L * (sk[i] - sk[i - 1]))[:, None]; q = P[:, i - 1] + d * st
        for _ in range(2):
            dist, j = tree.query(q, k=4); w = 1 / (dist + 1e-4); w /= w.sum(1, keepdims=True); bn = np.einsum("nk,nkj->nj", w, Nb[j]); bp = np.einsum("nk,nkj->nj", w, Qb[j]); bn /= np.linalg.norm(bn, axis=1, keepdims=True); h = ((q - bp) * bn).sum(1); want = lay * sm(i / 2.2) + .0012; q += bn * np.maximum(0, want - h)[:, None]; hug = sm((q[:, 1] - eyeY + .075) / .05) * .9 ; q -= bn * (np.clip(h - want * 1.12, 0, .03) * hug * np.where(fly, .3, 1))[:, None]
        zone = sm((q[:, 2] - .050) / .03) * sm((eyeY + .066 - q[:, 1]) / .025); q[:, 0] += (sd * np.maximum(np.abs(q[:, 0]), .069 + .006 * high) - q[:, 0]) * zone * np.where(fly, .3, .42)
        P[:, i] = q; d2 = q - P[:, i - 1]; d2 /= np.linalg.norm(d2, axis=1, keepdims=True); l_ = L * (sk[i] - sk[i - 1]); gv = (1 - np.exp(-l_ / (.13 - .10 * sm(s * 2.4))))[:, None]; d = d2 * (1 - gv) + np.array([0, -1., 0]) * gv; d[:, 0] += .05 * (1 - s) * sd * (1 - back); d += .05 * np.stack([np.sin(ph + s * 9), 0 * ph, np.cos(ph * 1.7 + s * 8)], 1) * np.where(fly, 1.3, 1)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True)
    tt = sk[None, :, None]; G = P[cid]; offs = (P[:, :1] - G[:, :1]); P = P + (G + offs * (1 - .75 * tt) - P) * (np.where(fly, 0, .55)[:, None, None] * sm(tt * 1.6)); cph = ph[cid][:, None]; amp = wav * sm(tt[..., 0] * 1.4); P[..., 0] += amp * np.sin(cph + tt[..., 0] * 11); P[..., 2] += amp * np.cos(cph * 1.3 + tt[..., 0] * 10); P += r.normal(0, .0006, (n, 1, 3)) * tt
    q = P.reshape(-1, 3); dist, j = tree.query(q); h = ((q - Qb[j]) * Nb[j]).sum(1); q += Nb[j] * np.maximum(0, .0018 - h)[:, None] * (np.tile(np.arange(K), n) > 0)[:, None]; P = q.reshape(n, K, 3)
    zf_ = ((P[..., 2] > .055) & (np.abs(P[..., 0]) < .064) & (P[..., 1] < eyeY + .050) & (P[..., 1] > eyeY - .16)).any(1); zf2 = ((P[..., 2] > .02) & (np.abs(P[..., 0]) < .052) & (P[..., 1] < eyeY - .10)).any(1); good = ~(zf_ | zf2) | (fly & (r.random(n) < .25) & ~zf2); P, fly, cid = P[good], fly[good], cid[good]; n = len(P)
    # the head carries the hair; below the chin the shoulders take over
    k = sm((B["neck"][1, 3] + .075 - P[..., 1]) / .16); return P, k, np.broadcast_to(.00036 * (1.05 - .75 * np.linspace(0, 1, K) ** 4), (n, K)) * np.where(fly, .7, 1)[:, None], .75 * r.random(n) * .4 + .6 * r.random(nc)[cid]

def biggest(f):
    """keep the largest connected piece of cloth"""
    import scipy.sparse as sp; n = f.max() + 1; a = np.concatenate([f[:, 0], f[:, 1], f[:, 2]]); b = np.concatenate([f[:, 1], f[:, 2], f[:, 3]]); c = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)[1]; k = c[f[:, 0]]; return f[k == np.bincount(k).argmax()]
def simulate(P, F, pin, Qb, Nb, gap, ease=(1.0, 1.0), steps=260, g=2.2e-5, seed=1):
    """F quads. ease = extra cloth (across, along)"""
    E = {}
    for q in F:
        for c in range(4): a, b = q[c], q[(c + 1) % 4]; E[(min(a, b), max(a, b))] = (c % 2, .95)
        E[(min(q[0], q[2]), max(q[0], q[2]))] = (2, .35); E[(min(q[1], q[3]), max(q[1], q[3]))] = (2, .35)
    nb = {}
    for (a, b), (k, _) in list(E.items()):
        if k < 2: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    for v, L in nb.items():   # bending: do not fold sharply
        if len(L) == 4:
            D = P[L] - P[v]; D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; i, j = min(((i, j) for i in range(4) for j in range(i)), key=lambda t: D[t[0]] @ D[t[1]]); E.setdefault((min(L[i], L[j]), max(L[i], L[j])), (3, .12))
    e = np.array(list(E), np.int32); kind = np.array([v[0] for v in E.values()]); st = np.array([v[1] for v in E.values()], np.float32); d = P[e[:, 1]] - P[e[:, 0]]; L = np.linalg.norm(d, axis=1); horiz = np.abs(d[:, 1]) < .7 * L; L = L * np.where(horiz, ease[0], ease[1]); perm = np.random.default_rng(seed).permutation(len(e)); e, st, L = e[perm], st[perm], L[perm].astype(np.float32)
    x = np.ascontiguousarray(P + (np.random.default_rng(seed).normal(0, .0015, P.shape)) * ~pin[:, None], np.float32); v = np.zeros_like(x); im = np.where(pin, 0, 1).astype(np.float32); tree = cKDTree(Qb); C = lib(); ptr = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); f, i_ = ctypes.c_float, ctypes.c_int; bp, bn = Qb.astype(np.float32), Nb.astype(np.float32); gp = np.broadcast_to(gap, len(P)).astype(np.float32).copy()
    for _ in range(steps // 5): near = tree.query(x)[1].astype(np.int32); C.relax(len(x), ptr(x, f), ptr(v, f), ptr(im, f), len(e), ptr(e, i_), ptr(L, f), ptr(st, f), 0, ptr(near, i_), ptr(bp, f), ptr(bn, f), ptr(gp, f), 5, f(g))
    return x.astype(float)

def loops(F):
    E = {}
    for q in F:
        for c in range(4): a, b = q[c], q[(c + 1) % 4]; E[(a, b)] = 1
    nx = {a: b for (a, b) in E if (b, a) not in E}; out = []
    while nx:
        a = next(iter(nx)); L = [a]
        while nx.get(L[-1]) is not None:
            b = nx.pop(L[-1])
            if b == a: break
            L.append(b)
        out.append(L) if len(L) > 8 else None
        nx.pop(L[-1], None) if L[-1] in nx else None
    return out
def tube(P, W, r, k=8, up=None):
    """closed ring of cloth (piping, collar edge, belt edge)"""
    n = len(P); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); c = P.mean(0); a = P - c; a -= t * (a * t).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(t, a); an = np.arange(k) / k * 2 * np.pi
    V = (P[:, None] + r * (a[:, None] * np.cos(an)[None, :, None] + b[:, None] * np.sin(an)[None, :, None] * (up or 1))).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(k), indexing="ij"); f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j], -1).reshape(-1, 4)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return V, f, np.repeat(W, k, 0), np.stack([np.repeat(L, k), np.tile(np.arange(k) / k * 6.28 * r, n)], 1)

def dress(Q, F, W, B, BI, Qb, Nb, Wb, subdivide, o):
    """fitted bodice with short sleeves, waistband, A-line skirt to the knee; returns parts: name -> (points, quads, weights, uv, ex)"""
    top = B["neck"][1, 3]; T = F["helper-tights"]; ids = np.unique(T); arm = np.zeros(len(Q)); ta = np.full(len(Q), -1.)
    for s in "lr":
        I = np.linalg.inv(B[s + "Sh"]); w = W[:, BI[s + "Sh"]] + W[:, BI[s + "El"]] + W[:, BI[s + "Wr"]]; m = w > .5; arm[m] = w[m]; ta[m] = -(Q[m] @ I[1, :3] + I[1, 3])
    leg = sum(W[:, BI[s + j]] for s in "lr" for j in ("Hip", "Kn", "An")); ys = np.arange(B["pelvis"][1, 3] + .06, B["chest"][1, 3] + .12, .005); tor = ids[(arm[ids] < .4)]
    wd = [np.ptp(Q[tor[np.abs(Q[tor, 1] - y) < .02], 0]) for y in ys]; yw = ys[int(np.argmin(wd))]; keep = np.zeros(len(Q), bool); keep[ids] = True
    SL = o.get('sleeve', .15); nc_ = np.array([0, top - .018, .004]); RN = o.get('neck', .108); nr = lambda P: np.linalg.norm((P - nc_) * [1, 1.0, 1], axis=1); keep &= (Q[:, 1] > yw - .035) & (nr(Q) > RN - .016) & (Q[:, 1] < top + .02) & ~((Q[:, 1] > top - .06) & (np.hypot(Q[:, 0], Q[:, 2]) < .098)) & ((arm < .5) | (ta < SL + .022)) & (leg < .5); f = biggest(T[keep[T].all(1)]); ids = np.unique(f); mp = -np.ones(len(Q), int); mp[ids] = np.arange(len(ids)); f = mp[f]; P, w = Q[ids], W[ids]; A = arm[ids]; TA = ta[ids]
    for _ in range(2): S, f = subdivide(f, len(P)); P, w, A, TA = S @ P, S @ w, S @ A, S @ TA
    g = nr(P); c = g < RN; P[c] = nc_ + (P[c] - nc_) * (RN / np.maximum(g[c], .05))[:, None]; P[:, 1] = np.maximum(P[:, 1], yw - .006)
    for sd_ in "lr":
        ax = B[sd_ + "Sh"][:3, 1]; m_ = (A > .5) & (TA > SL) & (P[:, 0] * (1 if sd_ == "l" else -1) > 0); P[m_] += ax * (TA[m_] - SL)[:, None]
    N = normals(P, f); N[~np.isfinite(N)] = 0; P = P + N * .004; al = sm((A - .45) / .3); pin = (P[:, 1] < yw + .008) | ((N[:, 1] > .62) & (A < .6)); lp = loops(f); neck = max(lp, key=lambda L: P[L, 1].mean()); pin[neck] = True
    gap = .0045 + .004 * sm((A - .5) / .4); P0 = P.copy(); P = simulate(P, f, pin, Qb, Nb, gap, ease=(o.get("ease", 1.07), 1.05), steps=300, g=1.6e-5)
    ang = np.arctan2(P0[:, 0], P0[:, 2]); uv = np.stack([ang * .15, P0[:, 1]], 1)
    for s, sg in (("l", 1), ("r", -1)):
        I = np.linalg.inv(B[s + "Sh"]); q = P0 @ I[:3, :3].T + I[:3, 3]; m = (al > .5) & (P0[:, 0] * sg > 0); uv[m] = np.stack([np.arctan2(q[m, 0], q[m, 2]) * .058 + 1.3 * sg, -q[m, 1]], 1)
    out = {"bodice": (P, f, w, uv, np.zeros(len(P)))}; pv, pf, pw, pu, pn = [], [], [], [], 0
    for L in lp:
        if P[L, 1].mean() < yw + .02: continue
        r = .0042 if L is neck else .0026; V, g, ww, u = tube(P[L], w[L], r, up=1.5 if L is neck else 1); pv.append(V); pf.append(g + pn); pw.append(ww); pu.append(u); pn += len(V)
    # skirt
    n, m = o.get("around", 168), o.get("down", 64); th = np.arange(n) / n * 2 * np.pi; hem = B["lKn"][1, 3] - o.get("below_knee", .02); yy = np.linspace(yw + .004, hem, m); zc = Q[tor[np.abs(Q[tor, 1] - yw) < .02], 2]; zc = (zc.max() + zc.min()) / 2; allp = Qb[(np.abs(Qb[:, 0]) < .3)]; ab = Wb[:, [i for b, i in BI.items() if b[1:] in ("Sh", "El", "Wr") or b[1] == "F"]].sum(1) < .15; allp = Qb[ab]
    dirs = np.stack([np.sin(th), np.cos(th)], 1); R = []
    for y in yy: q = allp[np.abs(allp[:, 1] - y) < .012][:, [0, 2]] - [0, zc]; h = (q @ dirs.T).max(0); R.append(h)   # support function = tight belt round the body
    R = np.array(R); r0 = np.zeros_like(R)
    for i in range(m):   # support function -> radius
        c = np.cos(th[:, None] - th[None]); r0[i] = np.where(c > .2, R[i][None] / np.maximum(c, .2), 9).min(1)
    run = np.maximum.accumulate(r0, 0); dep = (yw - yy)[:, None]; rad = np.maximum(run + .007, r0[:1] + .005 + o.get("flare", .24) * np.maximum(dep, 0) ** 1.05); rad *= 1 + .05 * sm(dep / .3) * np.cos(9 * th + 1.3 * np.sin(2 * th))[None]
    P = np.stack([rad * np.sin(th), np.repeat(yy[:, None], n, 1), zc + rad * np.cos(th)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); f = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n], -1).reshape(-1, 4); pin = np.arange(n * m) < 2 * n; Qs, Ns = Qb[ab], Nb[ab]; uvS = np.stack([np.tile(np.arange(n) / n * .95, m), np.repeat(yw - yy, n)], 1); d = np.repeat(yw - yy, n)
    P = simulate(P, f, pin, Qs, Ns, .006, ease=(o.get("full", 1.10), 1.0), steps=420, g=2.6e-5, seed=4); f = np.vstack([f]); x = P[:, 0]; lgk = .9 * sm((d - .06) / .30); side = sm((x + .05) / .10); w = np.zeros((len(P), W.shape[1])); w[:, BI["pelvis"]] = 1 - lgk; w[:, BI["lHip"]] = lgk * side; w[:, BI["rHip"]] = lgk * (1 - side); kn = sm((d - (yw - B["lKn"][1, 3] - .10)) / .16) * .35
    for s in "lr": q = w[:, BI[s + "Hip"]] * kn; w[:, BI[s + "Kn"]] = q; w[:, BI[s + "Hip"]] -= q
    ws = w.copy(); top_ = sm((d - .0) / .05); tr = cKDTree(Qb).query(P)[1]; w = Wb[tr] * (1 - top_)[:, None] + ws * top_[:, None]; out["skirt"] = (P, f, w, uvS, d / d.max())
    # waistband: covers the seam between bodice and skirt
    yb = np.linspace(yw - .016, yw + .018, 7); prof = np.array([.004, .0085, .0095, .0095, .0095, .0085, .004]); bp = out['bodice'][0]; bp = bp[np.abs(bp[:, 1] - yw) < .016][:, [0, 2]] - [0, zc]; rb = np.maximum(r0[0], np.hypot(P[:n, 0], P[:n, 2] - zc)); bin_ = np.round(np.arctan2(bp[:, 0], bp[:, 1]) / (2 * np.pi) * n).astype(int) % n; hb = np.zeros(n); np.maximum.at(hb, bin_, np.hypot(bp[:, 0], bp[:, 1])); hb = np.max([np.roll(hb, k) for k in range(-4, 5)], 0); rb = np.maximum(rb, hb); rb = sum(np.roll(rb, k) for k in range(-5, 6)) / 11 + .001; V = np.stack([(rb[None] + prof[:, None]) * np.sin(th), np.repeat(yb[:, None], n, 1), zc + (rb[None] + prof[:, None]) * np.cos(th)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(6), np.arange(n), indexing="ij"); g = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4)
    ww = Wb[cKDTree(Qb).query(V)[1]]; pv.append(V); pf.append(g + pn); pw.append(ww); pu.append(np.stack([np.tile(th * .13, 7), np.repeat(yb, n)], 1)); pn += len(V)
    out["trim"] = (np.vstack(pv), np.vstack(pf), np.vstack(pw), np.vstack(pu), np.zeros(pn)); return out, yw

def teeth(Q, F, X, r):
    """two arches of separate teeth with gums; they move with the jaw (morphs copied from the base mesh)"""
    out = {}
    for nm, g, sg in (("teethUp", "helper-upper-teeth", -1), ("teethLo", "helper-lower-teeth", 1)):
        ids = np.unique(F[g]); q = Q[ids]; lo, hi = q.min(0), q.max(0); hw = (hi[0] - lo[0]) / 2 * (.84 if sg < 0 else .78); zf, zb = hi[2] - .0030, lo[2]; occ = (Q[np.unique(F['helper-lower-teeth']), 1].max() + Q[np.unique(F['helper-upper-teeth']), 1].min()) / 2; yb = occ + (.0070 if sg < 0 else -.0152); zf -= .0030 if sg > 0 else .0004; V, f, col, n = [], [], [], 0
        W = [.0092, .0072, .0080, .0074, .0072, .0098, .0098] if sg < 0 else [.0058, .0064, .0072, .0074, .0076, .0104, .0100]; H = [.0106, .0096, .0102, .0088, .0082, .0074, .0070] if sg < 0 else [.0094, .0094, .0097, .0088, .0082, .0074, .0070]; dep = zf - zb; arc = np.linspace(0, 1.45, 400); C = np.stack([hw * np.sin(arc) ** .95, zf - dep * (1 - np.cos(arc)) * 1.02], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); k_ = L[-1] / (sum(W) * 1.0)
        for side in (1, -1):
            a = 0
            for i, (w, h) in enumerate(zip(W, H)):
                w = w * k_; c = a + w / 2; a += w; p = np.array([np.interp(c, L, C[:, 0]), np.interp(c, L, C[:, 1])]); p2 = np.array([np.interp(c + 1e-3, L, C[:, 0]), np.interp(c + 1e-3, L, C[:, 1])]); t = (p2 - p) / np.linalg.norm(p2 - p); no = np.array([-t[1], t[0]]); no = no if no[1] > 0 or no[0] > 0 else -no; R, S = 14, 18; th = .0055 if i < 3 else .0085; h = h * (.985 + .03 * r.random())
                u = np.linspace(0, 1, R); ph = np.arange(S) / S * 2 * np.pi; wv = (.86 + .14 * np.sin(np.pi * np.minimum(1, u * .9 + .1))) * np.sqrt(np.clip(1 - np.clip((u - .82) / .19, 0, 1) ** 2.4, 0, 1)); tv = (1 - .55 * u ** 1.4 if i < 3 else 1 - .15 * u) * np.sqrt(np.clip(1 - np.clip((u - .85) / .16, 0, 1) ** 2.4, 0, 1)); sq = lambda x: np.sign(x) * np.abs(x) ** .62
                x = sq(np.cos(ph))[None] * (w * .485 * wv)[:, None]; z = sq(np.sin(ph))[None] * (th * .5 * tv)[:, None]; y = yb + sg * (u * h)[:, None] + 0 * x; X_ = side * (p[0] + t[0] * x + no[0] * z); Z_ = p[1] + t[1] * x + no[1] * z; V.append(np.stack([X_, y, Z_], -1).reshape(-1, 3)); a_, b_ = np.meshgrid(np.arange(R - 1), np.arange(S), indexing="ij"); fq = np.stack([a_ * S + b_, a_ * S + (b_ + 1) % S, (a_ + 1) * S + (b_ + 1) % S, (a_ + 1) * S + b_], -1).reshape(-1, 4); fq = fq if side * sg < 0 else fq[:, ::-1]; f.append(fq + n); n += R * S; base = np.array([.90, .85, .74]) - np.array([.0, .02, .05]) * (i / 6); gumk = sm((.16 - u) / .12)[:, None]; col.append(np.repeat(base * (1 if i < 3 else .62 - .13 * (i - 3)) * (1 - .12 * gumk), S, 0))
        # gum: a soft roll along the arch
        cc = np.concatenate([[(-x, z) for x, z in C[::-8]], C[8::8]]); m, S = len(cc), 12; ph = np.arange(S) / S * 2 * np.pi; t = np.gradient(cc, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); no = np.stack([-t[:, 1], t[:, 0]], 1); G = np.stack([cc[:, None, 0] + no[:, None, 0] * np.cos(ph) * .0052, yb - sg * .0030 + np.sin(ph)[None] * .0050 * np.ones((m, 1)), cc[:, None, 1] + no[:, None, 1] * np.cos(ph) * .0052], -1).reshape(-1, 3); a_, b_ = np.meshgrid(np.arange(m - 1), np.arange(S), indexing="ij"); fq = np.stack([a_ * S + b_, a_ * S + (b_ + 1) % S, (a_ + 1) * S + (b_ + 1) % S, (a_ + 1) * S + b_], -1).reshape(-1, 4); f.append(fq + n); f.append(fq[:, ::-1] + n); V.append(G); col.append(np.tile([.17, .05, .05], (len(G), 1))); n += len(G)
        V, f, col = np.vstack(V), np.vstack(f), np.vstack(col); j = cKDTree(q).query(V, k=4); w = 1 / (j[0] + 1e-3); w /= w.sum(1, keepdims=True); out[nm] = (V, f, col, {m_: np.einsum("nk,nkj->nj", w, D[ids][j[1]]) for m_, D in X.items()})
    return out

def man_clothes(Q, F, W, B, BI, Qb, Nb, Wb, subdivide, o):
    """loose shirt over the trousers (sleeves rolled above the elbow), trousers, boots: all from the body suit of the base mesh, relaxed as cloth"""
    top = B["neck"][1, 3]; T = F["helper-tights"]; arm = np.zeros(len(Q)); ta = np.full(len(Q), -1.); an = B["lAn"][1, 3]; hipy = B["lHip"][1, 3]
    for s in "lr":
        I = np.linalg.inv(B[s + "Sh"]); w = W[:, BI[s + "Sh"]] + W[:, BI[s + "El"]] + W[:, BI[s + "Wr"]]; m = w > .5; arm[m] = w[m]; ta[m] = -(Q[m] @ I[1, :3] + I[1, 3])
    nc_ = np.array([0, top - .012, .004]); RN = o.get("neck", .092); SL = o.get("sleeve", .245); lo = hipy - .02; out = {}; pv, pf, pw, pu, pn = [], [], [], [], 0
    def piece(keep, clamp, pin, off, gap, ease, steps, uvf):
        f = biggest(T[keep[T].all(1)]); ids = np.unique(f); mp = -np.ones(len(Q), int); mp[ids] = np.arange(len(ids)); f = mp[f]; P, w, A, TA = Q[ids], W[ids], arm[ids], ta[ids]
        for _ in range(2): S, f = subdivide(f, len(P)); P, w, A, TA = S @ P, S @ w, S @ A, S @ TA
        P = clamp(P, A, TA); N = normals(P, f); N[~np.isfinite(N)] = 0; P0 = P + N * off(P, A); L = loops(f); P = simulate(P0, f, pin(P0, N, A, L), Qb, Nb, gap(P0, A), ease=ease, steps=steps, g=1.8e-5, seed=int(o.get("seed", 1))); return P, f, w, uvf(P0, A), L
    def cs(P, A, TA):
        g = np.linalg.norm(P - nc_, axis=1); c = g < RN; P[c] = nc_ + (P[c] - nc_) * (RN / np.maximum(g[c], .05))[:, None]; P[:, 1] = np.where(A < .5, np.maximum(P[:, 1], lo), P[:, 1])
        for s in "lr": ax = B[s + "Sh"][:3, 1]; m_ = (A > .5) & (TA > SL) & (P[:, 0] * (1 if s == "l" else -1) > 0); P[m_] += ax * (TA[m_] - SL)[:, None]
        return P
    def ps(P, N, A, L): q = (N[:, 1] > .62) & (A < .6); q[max(L, key=lambda l: P[l, 1].mean())] = True; return q
    cyl = lambda P, A: np.stack([np.arctan2(P[:, 0], P[:, 2]) * .17, P[:, 1]], 1); hang = lambda P: sm((B["chest"][1, 3] - P[:, 1]) / .2)
    leg = sum(W[:, BI[s + j]] for s in "lr" for j in ("Hip", "Kn", "An"))
    P, f, w, uv, L = piece((np.linalg.norm(Q - nc_, axis=1) > RN - .016) & (Q[:, 1] < top + .02) & ~((Q[:, 1] > top - .055) & (np.hypot(Q[:, 0], Q[:, 2]) < .098)) & ((arm > .5) | (Q[:, 1] > lo - .03)) & ((arm < .5) | (ta < SL + .02)), cs, ps, lambda P, A: (.007 + .020 * hang(P) * (A < .5))[:, None], lambda P, A: .006 + .012 * hang(P), (1.09, 1.05), 320, cyl)
    for l in L:   # clean sewn edges
        q = P[l]
        for _ in range(14): q = q * .5 + .25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
        if abs(q[:, 0].mean()) < .03 and q[:, 1].mean() > top - .1:   # neckline: one clean curve
            a = np.arctan2(q[:, 0], q[:, 2] - .004); F_ = np.stack([np.ones_like(a), np.cos(a), np.cos(2 * a), np.cos(3 * a)], 1); r_ = np.hypot(q[:, 0], q[:, 2] - .004); rr, yy = (F_ @ np.linalg.lstsq(F_, v, rcond=None)[0] for v in (r_, q[:, 1])); q = np.stack([np.sin(a) * rr, yy, np.cos(a) * rr + .004], 1)
        P[l] = q
    out["bodice"] = (P, f, w, uv, np.zeros(len(P)))
    for l in L: r = .0050 if P[l, 1].mean() > top - .1 else .0030; V, g, ww, u = tube(P[l], w[l], r, up=2.4 if r > .004 else 1); pv.append(V); pf.append(g + pn); pw.append(ww); pu.append(u); pn += len(V)
    out["trim"] = (np.vstack(pv), np.vstack(pf), np.vstack(pw), np.vstack(pu), np.zeros(pn))
    ct = lambda P, A, TA: np.stack([P[:, 0], np.clip(P[:, 1], an + .012, hipy + .10), P[:, 2]], 1)
    P, f, w, uv, L = piece((arm < .3) & (Q[:, 1] < hipy + .13) & (Q[:, 1] > an - .015), ct, lambda P, N, A, L: P[:, 1] > hipy + .05, lambda P, A: np.full((len(P), 1), .010), lambda P, A: .0075 + 0 * A, (1.09, 1.07), 320, lambda P, A: np.stack([np.arctan2(P[:, 0] - np.sign(P[:, 0]) * .1, P[:, 2]) * .08, P[:, 1]], 1)); out["trousers"] = (P, f, w, uv, np.zeros(len(P)))
    keep = Q[:, 1] < an + .05; f = T[keep[T].all(1)]; ids = np.unique(f); mp = -np.ones(len(Q), int); mp[ids] = np.arange(len(ids)); f = mp[f]; P, w = Q[ids], W[ids]
    for _ in range(2): S, f = subdivide(f, len(P)); P, w = S @ P, S @ w
    N = normals(P, f); P = P + N * .007; sole = P[:, 1] < .012; P[:, 1] = np.where(sole, -.012, P[:, 1]); out["boots"] = (P, f, w, np.stack([P[:, 0] + P[:, 2], P[:, 1]], 1), np.zeros(len(P))); return out, 0
