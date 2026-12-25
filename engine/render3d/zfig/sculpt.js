// Sculpted heads and hands: one continuous skin surface from signed distance fields (surface nets), so there are no
// visible balls stuck together. Own code (WhatDoYouDoNow, 24/12/2026). Units: figure units, head pivot as in human.js.
import * as THREE from 'three';
const { sqrt, abs, min, max, exp, hypot, floor, sin, cos, PI } = Math;
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
export const smin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k), smooth = sm;
export const ell = (x, y, z, cx, cy, cz, rx, ry, rz) => { const a = (x - cx) / rx, b = (y - cy) / ry, c = (z - cz) / rz, k0 = sqrt(a * a + b * b + c * c), d = a / rx, e = b / ry, f = c / rz, k1 = sqrt(d * d + e * e + f * f); return k1 < 1e-9 ? -min(rx, ry, rz) : k0 * (k0 - 1) / k1; };
export const cap = (x, y, z, ax, ay, az, bx, by, bz, r0, r1 = r0) => { const px = x - ax, py = y - ay, pz = z - az, dx = bx - ax, dy = by - ay, dz = bz - az, h = cl((px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz)); return hypot(px - dx * h, py - dy * h, pz - dz * h) - mix(r0, r1, h); };
const hsh = (x, y, z) => { const h = sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return h - floor(h); };
export function noise(x, y, z) { const i = floor(x), j = floor(y), k = floor(z), f = sm(x - i), g = sm(y - j), h = sm(z - k);
  return mix(mix(mix(hsh(i, j, k), hsh(i + 1, j, k), f), mix(hsh(i, j + 1, k), hsh(i + 1, j + 1, k), f), g), mix(mix(hsh(i, j, k + 1), hsh(i + 1, j, k + 1), f), mix(hsh(i, j + 1, k + 1), hsh(i + 1, j + 1, k + 1), f), g), h); }
const rng = s => () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), s | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

// naive surface nets -> smooth mesh with normals from the field itself
export function surfaceNets(f, lo, hi, h) {
  const n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / h) + 1), [X, Y, Z] = n, F = new Float32Array(X * Y * Z), I = (i, j, k) => i + X * (j + Y * k);
  const C = 4, at = (i, j, k) => f(lo[0] + i * h, lo[1] + j * h, lo[2] + k * h);   // coarse pass: skip blocks far from the surface
  for (let K = 0; K < Z; K += C) for (let J = 0; J < Y; J += C) for (let L = 0; L < X; L += C) { const c = at(L + 1.5, J + 1.5, K + 1.5), far = abs(c) > h * C * 1.6;
    for (let k = K; k < min(K + C, Z); k++) for (let j = J; j < min(J + C, Y); j++) for (let i = L; i < min(L + C, X); i++) F[I(i, j, k)] = far ? c : at(i, j, k); }
  const V = new Int32Array(X * Y * Z).fill(-1), pos = [], idx = [];
  for (let k = 0; k < Z - 1; k++) for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) {
    let c = 0, x = 0, y = 0, z = 0; const g = [];
    for (let q = 0; q < 8; q++) g.push(F[I(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]);
    for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) { if (a & b) continue; const u = g[a], v = g[a | b]; if ((u < 0) === (v < 0)) continue; const t = u / (u - v); c++; x += (a & 1) + (b === 1 ? t : 0); y += (a >> 1 & 1) + (b === 2 ? t : 0); z += (a >> 2) + (b === 4 ? t : 0); }
    if (c) { V[I(i, j, k)] = pos.length / 3; pos.push(lo[0] + (i + x / c) * h, lo[1] + (j + y / c) * h, lo[2] + (k + z / c) * h); }
  }
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; flip ? idx.push(a, c, b, a, d, c) : idx.push(a, b, c, a, c, d); };
  for (let k = 1; k < Z - 1; k++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) { const s = F[I(i, j, k)] < 0;
    if (s !== F[I(i + 1, j, k)] < 0) quad(V[I(i, j - 1, k - 1)], V[I(i, j, k - 1)], V[I(i, j, k)], V[I(i, j - 1, k)], !s);
    if (s !== F[I(i, j + 1, k)] < 0) quad(V[I(i - 1, j, k - 1)], V[I(i - 1, j, k)], V[I(i, j, k)], V[I(i, j, k - 1)], !s);
    if (s !== F[I(i, j, k + 1)] < 0) quad(V[I(i - 1, j - 1, k)], V[I(i, j - 1, k)], V[I(i, j, k)], V[I(i - 1, j, k)], !s); }
  const nor = new Float32Array(pos.length), e = h * .6;
  for (let i = 0; i < pos.length; i += 3) { const x = pos[i], y = pos[i + 1], z = pos[i + 2]; const a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), c = f(x, y, z + e) - f(x, y, z - e), l = hypot(a, b, c) || 1; nor[i] = a / l; nor[i + 1] = b / l; nor[i + 2] = c / l; }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setIndex(idx); return G;
}
export function paint(G, col) { const p = G.attributes.position, c = new Float32Array(p.count * 3), o = [0, 0, 0]; for (let i = 0; i < p.count; i++) { col(p.getX(i), p.getY(i), p.getZ(i), o); c.set(o, i * 3); } G.setAttribute('color', new THREE.BufferAttribute(c, 3)); return G; }
function morph(G, fns) { const p = G.attributes.position; G.morphTargetsRelative = true; G.morphAttributes.position = fns.map(fn => { const a = new Float32Array(p.count * 3), o = [0, 0, 0]; for (let i = 0; i < p.count; i++) { fn(p.getX(i), p.getY(i), p.getZ(i), o); a.set(o, i * 3); } return new THREE.BufferAttribute(a, 3); }); return G; }

// ---------------- the face ----------------
const EX = .0325, EY = .1, EZ = .0765, ER = .0145, MY = .0285;
function headField(o) {
  const age = o.age || 0, w = o.width || 1, gaunt = o.gaunt || 0, nose = o.nose || 1;
  return (x0, y, z) => {
    const s = x0 < 0 ? -1 : 1, x = abs(x0) / w;
    let d = ell(x, y, z, 0, .125, -.012, .079, .086, .099);
    d = smin(d, ell(x, y, z, 0, .062, .026, .062, .085, .06), .03);
    d = smin(d, ell(x, y, z, 0, .012, .03, .05, .036, .05), .025);
    d = smin(d, cap(x, y, z, .06, .045, -.004, .02, -.006, .064, .013), .022);
    d = smin(d, ell(x, y, z, 0, -.006, .073, .021, .018, .017), .014);
    if (age < 0) { d = smin(d, ell(x, y, z, .039, .06, .046, .034, .034, .036), .03); d = smin(d, ell(x, y, z, 0, .158, .03, .07, .05, .062), .03); }   // children and young women: round cheeks and forehead, no hard cheekbone
    else d = smin(d, ell(x, y, z, .046, .079, .057, .021, .012, .02), .014);                       // cheekbone
    d = smin(d, ell(x, y, z, .034, .046, .062, .019, .021, .016 - .008 * gaunt), .02);
    d = smin(d, ell(x, y, z, 0, .034, .078, .027, .021, .0165), .014);                         // muzzle
    d = smin(d, cap(x, y, z, .013, .1215, .084, .05, .121, .062, .0095, .008), .012);          // brow ridge
    d = smin(d, ell(x, y, z, EX + .001, .0815, .0795, .017, .0085, .0125), .01);                // flesh under the eye
    d = smax(d, -ell(x, y, z, EX, EY + .0015, .099, .0185, .0118, .02), .009);                  // eye socket
    d = smin(d, cap(x, y, z, 0, .113, .083, 0, .07, .109, .0068, .0088 * nose), .009);          // nose
    d = smin(d, ell(x, y, z, 0, .0655, .1105, .0098 * nose, .0088, .0095), .005);
    d = smin(d, ell(x, y, z, .0108 * nose, .0625, .1, .0072, .0066, .0095), .005);
    d = smax(d, -ell(x, y, z, .0056, .0555, .1045, .0032, .004, .0045), .003);                   // nostril
    d = smin(d, min(cap(x, y, z, 0, .0325, .0965, .0085, .0338, .0948, .0042), cap(x, y, z, .0085, .0338, .0948, .0205, .029, .0855, .0042, .0022)), .0035);   // upper lip with cupid's bow
    d = smin(d, min(cap(x, y, z, 0, .0228, .0952, .009, .0236, .0932, .0052), cap(x, y, z, .009, .0236, .0932, .0195, .0282, .0855, .0052, .0022)), .0035);    // lower lip
    d = smax(d, -ell(x, y, z, 0, MY, .088, .0205, .0024, .0185), .0016);                          // mouth
    const groove = (a, wd, dp) => { d += dp * exp(-(a / wd) * (a / wd)); };
    groove(cap(x, y, z, .0165, .061, .1, .03, .028, .083, 0), .0042, age < 0 ? .0004 : .0022 + .0016 * age);          // nasolabial fold
    groove(cap(x, y, z, .012, .092, .092, .036, .083, .08, 0), .0035, Math.max(0, .0012 * age + .0004));          // bag under the eye
    if (age > .3 && x < .045) for (let i = 0; i < 3; i++) groove(abs(y - (.144 + i * .013 + .002 * sin(x * 160 + i))), .0026, .0013 * age * sm((.045 - x) / .012));
    if (age > .3) for (let i = -1; i < 2; i++) groove(cap(x, y, z, .053, .1 + i * .003, .064, .066, .1 + i * .011, .045, 0), .0022, .0012 * age);   // crow's feet
    groove(cap(x, y, z, .005, .118, .097, .0045, .132, .093, 0), .0025, .0011 * Math.max(0, age));                 // frown line
    d = smin(d, ell(x, y, z, .084, .089, -.01, .0085, .028, .0175), .007);                              // ear
    d = smax(d, -ell(x, y, z, .0945, .093, -.006, .0072, .0165, .0095), .005);
    d = smin(d, cap(x, y, z, 0, .02, -.02, 0, -.1, -.018, .043, .046), .025);                              // neck
    return d + (noise(x0 * 55, y * 55, z * 55) - .5) * .0011;                                               // life is not symmetric
  };
}
// mouth opens: everything below the lip line turns around the jaw hinge
function jawMove(x, y, z, o) {
  const ax = abs(x), wd = mix(.0012, .03, sm((ax - .017) / .022)), w = sm((MY + wd * .5 - y) / wd) * sm((z + .012) / .05) * (1 - sm((-.034 - y) / .04));
  const a = .34 * w, dy = y - .055, dz = z + .004, c = cos(a), s = sin(a); o[0] = -x * .06 * w; o[1] = dy * c - dz * s - dy; o[2] = dy * s + dz * c - dz;
}
const grim = (x, y, z, o) => { const ax = abs(x), g = exp(-(((ax - .021) / .012) ** 2 + ((y - .029) / .012) ** 2)) * sm((z - .05) / .02); o[0] = 0; o[1] = -.0055 * g; o[2] = 0; };
const wince = (x, y, z, o) => { const ax = abs(x), c = exp(-(((ax - .036) / .018) ** 2 + ((y - .075) / .014) ** 2)) * sm((z - .03) / .03), b = exp(-(((ax - .012) / .016) ** 2 + ((y - .122) / .012) ** 2)) * sm((z - .05) / .02); o[0] = -Math.sign(x) * .003 * b; o[1] = .007 * c - .004 * b; o[2] = .003 * c + .002 * b; };
const MORPHS = [jawMove, grim, wince];

// combed hair: real tapered, bent strands merged in one mesh, so it can follow the jaw
export function groom(G, { n, len, rad = .0011, dir, mask, col, seed = 1, morphs = null, lift = .35, colAt = null }) {
  const P = G.attributes.position, N = G.attributes.normal, ix = G.index.array, r = rng(seed), acc = [], tri = []; let tot = 0;
  const A = i => [P.getX(i), P.getY(i), P.getZ(i)];
  for (let i = 0; i < ix.length; i += 3) { const a = A(ix[i]), b = A(ix[i + 1]), c = A(ix[i + 2]); if (mask && !mask((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3)) continue;
    const u = [0, 1, 2].map(k => b[k] - a[k]), v = [0, 1, 2].map(k => c[k] - a[k]); tot += hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2; acc.push(tot); tri.push(i); }
  const pos = [], nor = [], cc = [], idx = [], root = [], C = new THREE.Color(col), d = [0, 0, 0]; if (!tri.length) return null;
  for (let q = 0; q < n; q++) {
    const t = r() * tot; let lo = 0, hi = acc.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; acc[m] < t ? lo = m + 1 : hi = m; }
    const i = tri[lo]; let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const a = ix[i], b = ix[i + 1], c = ix[i + 2], w = 1 - u - v;
    const p = [0, 1, 2].map(k => P.array[a * 3 + k] * w + P.array[b * 3 + k] * u + P.array[c * 3 + k] * v), m = [0, 1, 2].map(k => N.array[a * 3 + k] * w + N.array[b * 3 + k] * u + N.array[c * 3 + k] * v);
    dir(p[0], p[1], p[2], d); const dn = d[0] * m[0] + d[1] * m[1] + d[2] * m[2], fq = colAt ? 16 : 130, cn = noise(p[0] * fq, p[1] * fq * .5, p[2] * fq), cm = noise(p[0] * fq + 40, p[1] * fq * .5, p[2] * fq); if (colAt) colAt(p[0], p[1], p[2], C);
    let T = [0, 1, 2].map(k => d[k] - m[k] * dn), l = hypot(...T) || 1; T = T.map((e, k) => e / l + m[k] * lift + (k === 0 ? (cn - .5) * .9 : k === 2 ? (cm - .5) * .7 : 0) + (r() - .5) * .22); l = hypot(...T); T = T.map(e => e / l);
    const L = mix(len[0], len[1], r()) * (.7 + .6 * cn), sd = [m[1] * T[2] - m[2] * T[1], m[2] * T[0] - m[0] * T[2], m[0] * T[1] - m[1] * T[0]]; l = hypot(...sd) || 1; for (let k = 0; k < 3; k++) sd[k] /= l;
    const sag = -.25 * L, sh = (.62 + .5 * r()) * (.75 + .5 * cn), bi = pos.length / 3;
    for (const [f, wd, bend] of [[-.08, 1, 0], [.55, .85, .35], [1, .12, 1]]) for (const s of (f === 1 ? [0] : [-1, 1])) {
      for (let k = 0; k < 3; k++) pos.push(p[k] + T[k] * L * f - m[k] * bend * L * .22 * (lift > .3 ? 1 : .3) + sd[k] * s * rad * wd + (k === 1 ? sag * bend * .3 : 0)); nor.push(...m.map((e, k) => e * .8 + sd[k] * s * .6)); const g = sh * mix(.55, 1.12, max(0, f)); const gt = colAt && f === 1 ? 1.45 : 1; cc.push(C.r * g * gt, C.g * g * gt, C.b * g * gt); root.push(...p); }
    idx.push(bi, bi + 1, bi + 2, bi + 1, bi + 3, bi + 2, bi + 2, bi + 3, bi + 4, bi, bi + 2, bi + 1, bi + 1, bi + 2, bi + 3, bi + 2, bi + 4, bi + 3);   // both sides, normals always outward
  }
  const H = new THREE.BufferGeometry(); H.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); H.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); H.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3)); H.setIndex(idx);
  if (morphs) { H.morphTargetsRelative = true; H.morphAttributes.position = morphs.map(fn => { const a = new Float32Array(root.length), o = [0, 0, 0]; for (let i = 0; i < root.length; i += 3) { fn(root[i], root[i + 1], root[i + 2], o); a.set(o, i); } return new THREE.BufferAttribute(a, 3); }); }
  return H;
}
function irisTex(col) { const c = document.createElement('canvas'); c.width = 256; c.height = 128; const g = c.getContext('2d'), r = rng(3), b = new THREE.Color(col); const S = (k, a = 1) => { const q = b.clone().multiplyScalar(k); return `rgba(${min(255, q.r * 255) | 0},${min(255, q.g * 255) | 0},${min(255, q.b * 255) | 0},${a})`; };
  g.fillStyle = S(1); g.fillRect(0, 0, 256, 128); for (let i = 0; i < 420; i++) { g.strokeStyle = S(.5 + r() * 1.9, .5); g.lineWidth = .6 + r(); const x = r() * 256; g.beginPath(); g.moveTo(x, 40 + r() * 10); g.lineTo(x + (r() - .5) * 8, 118); g.stroke(); }
  g.fillStyle = '#050404'; g.fillRect(0, 0, 256, 46); const k = g.createLinearGradient(0, 98, 0, 128); k.addColorStop(0, 'rgba(15,10,8,0)'); k.addColorStop(1, 'rgba(15,10,8,.95)'); g.fillStyle = k; g.fillRect(0, 98, 256, 30);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; return t; }

const cache = new Map();
// o: {skin, hair, beard, beardStyle, hairStyle, hat, fur, felt, age, eyes, width, nose, gaunt}
export function sculptHead(o, M) {
  const key = JSON.stringify(o), f = headField(o), skin = new THREE.Color(o.skin ?? '#d9a07c'), lin = c => new THREE.Color(c);
  let K = cache.get(key);
  if (!K) {
    const G = surfaceNets(f, [-.104, -.098, -.122], [.104, .222, .13], .0027);
    const lip = lin('#a4574a'), red = lin('#c4614a'), dark = lin('#7a4632'), stub = lin(o.beard || '#4a3626');
    paint(G, (x, y, z, c) => { const ax = abs(x), e = (cx, cy, cz, r) => exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (r * r))); const q = skin.clone(), n = noise(x * 90, y * 90, z * 90), n2 = noise(x * 28 + 5, y * 28, z * 28);
      q.lerp(red, .34 * e(0, .066, .112, .014) + .3 * e(.046, .068, .072, .02) + .3 * e(.09, .09, -.01, .025)); q.lerp(dark, ((o.age || 0) < 0 ? .12 : .42) * e(EX, EY + .002, .085, .02) + .16 * e(0, .02, .084, .012));
      const lp = min(cap(ax, y, z, 0, .0325, .0965, .0205, .029, .0855, .0052, .0022), cap(ax, y, z, 0, .0228, .0952, .0195, .0282, .0855, .006, .0022)); q.lerp(lip, .72 * sm((.0016 - lp) / .002));
      if (abs(y - MY) < .0045 && z < .0925 && ax < .021) q.lerp(lin('#2a0d0b'), sm((.0925 - z) / .004));                                   // inside of the mouth
      if (o.beardStyle !== 'none') q.lerp(stub, (o.beardStyle === 'stubble' ? .42 : .3) * beardMask(ax, y, z, 1.25) * (.6 + .5 * n));
      q.multiplyScalar(.86 + .2 * n + .1 * n2 - (o.dirt ?? .25) * .35 * sm((n2 - .5) * 3)); c[0] = q.r; c[1] = q.g; c[2] = q.b; });
    morph(G, MORPHS); K = { G }; cache.set(key, K);
    if (o.beardStyle === 'full') {
      const B = surfaceNets((x, y, z) => { const m = beardMask(abs(x), y, z), dn = sm((.03 - y) / .06); return f(x, y, z) - (m * (.0075 + .011 * dn) - (1 - m) * .025) * (.72 + .55 * noise(x * 75, y * 38, z * 75)); }, [-.104, -.075, -.03], [.104, .11, .13], .0032);
      K.beard = groom(B, { n: 9000, len: [.011, .021], rad: .00085, seed: 33, col: o.beard, morphs: MORPHS, mask: (x, y, z) => beardMask(abs(x), y, z) > .45, dir: (x, y, z, d) => { const mu = z > .078 && y > MY + .003; d[0] = x * (mu ? 22 : z > .03 ? 2 : -2); d[1] = -1; d[2] = mu ? 0 : .28; } });
      paint(B, (x, y, z, c) => { const q = lin(o.beard).multiplyScalar(.5 + .2 * noise(x * 160, y * 70, z * 160)); c[0] = q.r; c[1] = q.g; c[2] = q.b; }); K.beardBase = morph(B, MORPHS); }
    if (o.hairStyle !== 'bald') {
      const long = o.hairStyle === 'long', hm = (x, y, z) => { const ax = abs(x), line = z > .02 ? .152 + .02 * sm((z - .06) / .03) - .03 * sm((ax - .045) / .03) : long ? -.03 : .035, side = z > -.004 && z < .03 && ax > .06 ? .068 : line; return sm((y - side) / .006) * (ax > .07 && y < .122 && z > -.03 && z < .012 ? 0 : 1); };
      const H = surfaceNets((x, y, z) => { const m = hm(x, y, z); return f(x, y, z) - (m * (o.hat === 'none' || !o.hat ? .011 : .0045) + (long && y < .08 ? m * .009 : 0) - (1 - m) * .025) * (.75 + .5 * noise(x * 60, y * 40, z * 60)); }, [-.112, -.05, -.13], [.112, .232, .12], .0036);
      K.hair = groom(H, { n: long ? 8000 : 6000, len: long ? [.022, .042] : [.012, .024], rad: .0009, seed: 21, col: o.hair, lift: .07, mask: (x, y, z) => hm(x, y, z) > .5, dir: (x, y, z, d) => { const up = sm((y - .13) / .06); d[0] = x * (y > .1 ? 4 : -1.5); d[1] = mix(-1, .1, up); d[2] = mix(-.25, -1, up); } });
      paint(H, (x, y, z, c) => { const q = lin(o.hair).multiplyScalar(.5); c[0] = q.r; c[1] = q.g; c[2] = q.b; }); K.hairBase = H; }
    if (o.hat === 'fur') {
      const cf = (x, y, z) => { const c = smax(ell(x, y, z, 0, .148, -.012, .1, .092, .117), .139 - .1 * (z + .1) * 0 - y - .025 * sm((-z) / .08), .012); return smin(c, hypot(hypot(x / .093, (z + .01) / .11) * .1 - .1, y - .147 + .012 * sm(-z / .08)) - .0165, .01) + (noise(x * 45, y * 45, z * 45) - .5) * .01; };
      const H = surfaceNets(cf, [-.135, .08, -.15], [.135, .27, .14], .0042);
      K.fur = groom(H, { n: 14000, len: [.011, .021], rad: .001, seed: 77, col: o.fur || '#5a3e26', lift: .55, dir: (x, y, z, d) => { d[0] = x * 5; d[1] = -.7; d[2] = -.5; } });
      paint(H, (x, y, z, c) => { const q = lin(o.fur || '#5a3e26').multiplyScalar(.55); c[0] = q.r; c[1] = q.g; c[2] = q.b; }); K.furBase = H; }
    const brow = new THREE.CatmullRomCurve3([[.0125, .1195, .0945], [.024, .1245, .0935], [.037, .1255, .0865], [.052, .119, .0715]].map(p => new THREE.Vector3(...p)));
    const bg = new THREE.TubeGeometry(brow, 24, .0026, 6); K.brow = groom(bg, { n: 420, len: [.006, .0105], rad: .0006, seed: 5, col: o.beard && o.beardStyle === 'full' ? o.beard : o.hair || '#3a2618', lift: .3, dir: (x, y, z, d) => { d[0] = 1; d[1] = .25; d[2] = -.4; } });
  }
  const head = new THREE.Group(), std = (x = {}) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, ...x }), tag = (m, u) => { Object.assign(m.userData, { zfig: true }, u); return m; };
  const sk = tag(new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .56, sheen: .4, sheenColor: new THREE.Color('#ffc8b0'), sheenRoughness: .5, clearcoat: .06, side: THREE.DoubleSide }), { skin: true }), hm = tag(std({ roughness: .72 }), { noRim: true, hair: true }), hb = tag(std({ roughness: .95 }), { noRim: true, hair: true });
  const add = (g, m) => { if (!g) return null; const me = new THREE.Mesh(g, m); head.add(me); return me; }, face = add(K.G, sk), movers = [face, add(K.beard, hm), add(K.beardBase, hb)].filter(Boolean);
  add(K.hair, hm); add(K.hairBase, hb); add(K.fur, hm); add(K.furBase, hb);
  const teethM = tag(new THREE.MeshStandardMaterial({ color: '#d8cbb0', roughness: .4 })), arch = (r, h, y, z, par) => { const t = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 24, 1, true, -.9, 1.8), teethM); t.position.set(0, y, z); par.add(t); return t; };
  arch(.0165, .006, MY + .0034, .0728, head); const lowT = arch(.0155, .005, MY - .0042, .0722, head), lowY = lowT.position.clone(), jo = [0, 0, 0];
  const E = {}, lidC = skin.clone().lerp(new THREE.Color('#8a4a36'), .22);
  for (const s of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(s * EX * (o.width || 1), EY, EZ); head.add(g); const ball = new THREE.Group(); g.add(ball);
    ball.add(new THREE.Mesh(new THREE.SphereGeometry(ER, 32, 24), tag(new THREE.MeshPhysicalMaterial({ color: '#e9e0d6', roughness: .22, clearcoat: 1, clearcoatRoughness: .05 }))));
    const ir = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.012, 40, 12, 0, PI * 2, 0, .5), tag(new THREE.MeshPhysicalMaterial({ map: irisTex(o.eyes || '#6a7f8a'), roughness: .12, clearcoat: 1, clearcoatRoughness: .02 }))); ir.rotation.x = PI / 2; ball.add(ir);
    const cat = new THREE.Mesh(new THREE.SphereGeometry(.0014, 8, 6), M.catch); cat.position.set(.0035, .0048, ER * .93); g.add(cat);
    const mk = up => { const L = new THREE.Group(); g.add(L); const lm = tag(new THREE.MeshPhysicalMaterial({ color: lidC, roughness: .7, side: THREE.DoubleSide }), { noRim: true });
      const d = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.055, 36, 14, 0, PI * 2, up ? 0 : PI / 2, PI / 2), lm); L.add(d); const edge = new THREE.Mesh(new THREE.TorusGeometry(ER * 1.055, .0011, 6, 28, PI), up ? M.mouth : lm); edge.rotation.x = PI / 2; L.add(edge); return L; };
    const bw = new THREE.Group(); const bm = new THREE.Mesh(K.brow, hm); if (s < 0) bm.scale.x = -1; bw.add(bm); head.add(bw); E[s] = { ball, up: mk(true), lo: mk(false), bw };
  }
  if (o.hat === 'brim') { const felt = M.felt; const add2 = (g, y, rx = 0) => { const m = new THREE.Mesh(g, felt); m.position.set(0, y, -.01); m.rotation.x = rx; head.add(m); return m; };
    const pr = [[0, .098], [.03, .1], [.058, .094], [.074, .078], [.08, .05], [.087, .012], [.094, .002], [.12, -.002], [.155, .001], [.19, .01], [.193, .013], [.19, .0155], [.155, .006], [.12, .003], [.09, .007]].map(([r, y]) => new THREE.Vector2(r, y));
    const g = new THREE.LatheGeometry(pr, 72), p = g.attributes.position; for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const r = hypot(x, z), a = Math.atan2(x, z); if (r > .1) y += (.018 * sin(a * 2 + 1.2) + .012 * sin(a * 3 + .4) - .012 * cos(a * 2)) * sm((r - .1) / .09); if (y > .07) y -= .022 * exp(-((x / .02) ** 2)) * sm((r < .08 ? 1 : 0)); p.setXYZ(i, x * 1.02, y + (noise(x * 40, y * 40, z * 40) - .5) * .004, z * 1.16); } g.computeVertexNormals(); add2(g, .152, -.07);
    const bd = new THREE.Mesh(new THREE.CylinderGeometry(.0855, .0905, .019, 48, 1, true), M.leather); bd.scale.z = 1.16; bd.position.set(0, .176, -.0115); bd.rotation.x = -.07; head.add(bd); }
  if (o.hat === 'none' && o.balding) { }
  if (o.hat === 'shako') {   // US infantry leather cap, 1820s: black, slightly wider at the top, visor, white cord, metal plate
    const lea = tag(new THREE.MeshPhysicalMaterial({ color: '#16140f', roughness: .42, clearcoat: .35, clearcoatRoughness: .4 })), met = tag(new THREE.MeshStandardMaterial({ color: '#d8d6cc', metalness: .9, roughness: .35 })), wh = tag(new THREE.MeshStandardMaterial({ color: '#e6e0d0', roughness: .9 })), h = new THREE.Group(); h.position.set(0, .15, -.012); h.rotation.x = -.06; head.add(h);
    const b = new THREE.Mesh(new THREE.LatheGeometry([[.0895, 0], [.0905, .012], [.088, .05], [.093, .11], [.106, .158], [.107, .163], [.09, .166], [0, .163]].map(p => new THREE.Vector2(...p)), 56), lea); b.scale.z = 1.17; h.add(b);
    const vs = new THREE.CylinderGeometry(.09, .118, .014, 40, 1, true, -1.05, 2.1), v = new THREE.Mesh(vs, lea.clone()); v.material.side = THREE.DoubleSide; v.scale.z = 1.3; v.position.y = .002; h.add(v);
    for (const [y, r] of [[.014, .0915], [.15, .1055]]) { const t = new THREE.Mesh(new THREE.TorusGeometry(r, .0022, 6, 56), y > .1 ? wh : lea); t.rotation.x = PI / 2; t.scale.y = 1.17; t.position.y = y; h.add(t); }
    const pl = new THREE.Mesh(new THREE.CylinderGeometry(.0955, .092, .05, 16, 1, true, -.24, .48), met); pl.material.side = THREE.DoubleSide; pl.scale.z = 1.18; pl.position.y = .078; h.add(pl);
    const c = new THREE.CatmullRomCurve3([-1.5, -.8, 0, .8, 1.5].map(a => new THREE.Vector3(sin(a) * .108, .135 - .055 * cos(a), cos(a) * .127))), cd = new THREE.Mesh(new THREE.TubeGeometry(c, 40, .0034, 6), wh); h.add(cd); const pm = new THREE.Mesh(new THREE.SphereGeometry(.017, 16, 12), wh); pm.position.set(0, .172, .112); pm.scale.y = 1.5; h.add(pm); }
  head.traverse(q => { if (q.isMesh) { q.castShadow = true; q.receiveShadow = true; q.frustumCulled = false; } });
  const S = { jaw: 0, brow: 0, pain: 0, squint: 0, blink: 0, grim: 0, gx: 0, gy: 0, wide: 0 };
  const apply = () => {
    for (const m of movers) { m.morphTargetInfluences[0] = S.jaw * .8 - .07; m.morphTargetInfluences[1] = S.grim; m.morphTargetInfluences[2] = max(S.squint, S.pain * .8); }
    jawMove(0, MY - .006, .09, jo); lowT.position.y = lowY.y + jo[1] * S.jaw * .8; lowT.position.z = lowY.z + jo[2] * S.jaw * .4;
    for (const s of [-1, 1]) { const e = E[s], sq = cl(S.squint + S.pain * .55), op = mix(mix(.36, .5, S.wide), .16, sq), ol = mix(mix(.3, .36, S.wide), .1, sq);
      e.ball.rotation.set(S.gy, S.gx, 0); e.up.rotation.x = mix(-op + S.gy * .5, .28, S.blink); e.up.rotation.z = -s * .1 * (1 + S.pain); e.lo.rotation.x = mix(ol + S.gy * .3, .2, S.blink); e.lo.rotation.z = -s * .06;
      e.bw.position.set(-s * .0025 * max(0, -S.brow), .0055 * S.brow + .001 - .002 * sq, .0004); const tilt = s * (.2 * min(0, S.brow) + .28 * S.pain); const px = s * .03; e.bw.rotation.z = -tilt; e.bw.position.x += px - (px * cos(-tilt) - .122 * sin(-tilt)); e.bw.position.y += .122 - (px * sin(-tilt) + .122 * cos(-tilt)); }
  };
  apply();
  return { head, set(v) { Object.assign(S, v); apply(); }, state: S };
}
function beardMask(ax, y, z, grow = 1) {   // 1 where a full beard grows: jaw, chin, sideburns, moustache; lips free
  const cheek = z > .05 ? mix(.022, .05, sm((ax - .02) / .02)) + .012 * sm((z - .05) / .02) * sm((ax - .024) / .012) : mix(.056, .088, sm((.045 - z) / .035));
  let m = sm((cheek * grow - y) / .008) * sm((y + .058) / .02) * sm((z + .012) / .012); if (ax < .021 && y > .0175 && z > .07) m *= sm((.0195 - y) / .003);
  return max(m, sm((y - .0365) / .003) * sm((.0535 - y) / .005) * sm((.034 - ax) / .006) * sm((z - .068) / .006), sm((ax - .0215) / .003) * sm((.0405 - ax) / .006) * sm((.05 - y) / .006) * sm((y - .01) / .006) * sm((z - .055) / .01));
}

// ---------------- hands ----------------
// local frame: wrist at 0, fingers to -y, palm faces +z, thumb to -x (right hand); side>0 mirrors to a left hand
const CURL = { relax: [.35, .5, .3, .0], grip: [1.15, 1.35, .8, 1], fist: [1.45, 1.6, 1, 1], flat: [.06, .1, .06, 0], claw: [.35, .85, .75, .3] };
export function sculptHand(pose, side, skinHex) {
  const key = 'hand' + pose + side + skinHex; let G = cache.get(key);
  if (!G) {
    const [a0, a1, a2, th] = CURL[pose], segs = [], nails = [], spread = pose === 'flat' || pose === 'claw' ? .13 : .045;
    [[-.0275, -.084, .036, .0088], [-.0095, -.088, .041, .009], [.0085, -.086, .038, .0085], [.0255, -.08, .03, .0075]].forEach(([x, y, l, r], i) => { let p = [x, y, .001], a = 0; const sp = (i - 1.4) * spread; [[a0, 1], [a1, .66], [a2, .52]].forEach(([da, lk], n) => { a += da * (1 + .06 * i); const L = l * lk, q = [p[0] + sin(sp) * cos(a) * L, p[1] - cos(a) * L, p[2] + sin(a) * L], r0 = r * (1 - n * .09); segs.push([p, q, r0, r0 * .92]); if (n === 2) nails.push([q[0], q[1] + cos(a) * L * .2 , q[2] - sin(a) * L * .2, -sin(a), -cos(a)]); p = q; }); });
    const t0 = [-.028, -.022, .008], t1 = th ? [-.044, -.052, .03] : [-.052, -.05, .02], t2 = th ? [-.026, -.071, .048] : [-.058, -.078, .03], t3 = th ? [-.004, -.077, .054] : [-.056, -.099, .037]; segs.push([t0, t1, .0135, .0105], [t1, t2, .0102, .009], [t2, t3, .009, .0076]);
    const box = (x, y, z) => { const qx = max(abs(x) - .025, 0), qy = max(abs(y + .047) - .03, 0), qz = max(abs(z) - .001, 0); return hypot(qx, qy, qz) - .0125; };
    const f = (x, y, z) => { let d = smin(box(x, y, z), cap(x, y, z, 0, .03, 0, 0, -.02, 0, .0225, .023), .02); let fd = 1; for (const [a, b, r0, r1] of segs) fd = smin(fd, cap(x, y, z, ...a, ...b, r0, r1), .0025); d = smin(d, fd, .008); for (let i = 0; i < 4; i++) d = smin(d, ell(x, y, z, -.0275 + i * .0178, -.083 + abs(i - 1.2) * .002, -.0065, .0075, .008, .006), .006); return d + (noise(x * 120, y * 120, z * 120) - .5) * .0008; };
    G = surfaceNets(f, [-.082, -.205, -.03], [.055, .034, .098], .0025);
    const sk = new THREE.Color(skinHex), red = new THREE.Color('#b8614c'), nail = new THREE.Color('#e2b8a0'), dk = new THREE.Color('#5a3a28');
    paint(G, (x, y, z, c) => { const q = sk.clone(), n = noise(x * 100, y * 100, z * 100); let k = 0; for (const [a, b] of segs) k = max(k, exp(-((hypot(x - b[0], y - b[1], z - b[2]) / .009) ** 2))); q.lerp(red, .28 * k); for (const [nx, ny, nz, oy, oz] of nails) { const d = hypot(x - nx, y - ny - oy * -.006, z - nz + (-oz) * -.0); if (hypot(x - nx, y - ny + .0, z - nz) < .009 && (y - ny) * -oy * -1 + (z - nz) * oz > .0045) q.lerp(nail, .7); } q.lerp(dk, .22 * sm((n - .45) * 3)); c[0] = q.r; c[1] = q.g; c[2] = q.b; });
    if (side > 0) { G.scale(-1, 1, 1); const ix = G.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; } const nn = G.attributes.normal; G.computeVertexNormals(); }
    cache.set(key, G);
  }
  const m = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .6, sheen: .3, sheenColor: new THREE.Color('#ffc8b0') }); Object.assign(m.userData, { zfig: true, skin: true }); const me = new THREE.Mesh(G, m); me.castShadow = me.receiveShadow = true; me.frustumCulled = false; return me;
}
