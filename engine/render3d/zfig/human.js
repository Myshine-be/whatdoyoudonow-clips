import * as THREE from 'three';
import { materials } from './materials.js';
import { groom, sculptHead, sculptHand } from './sculpt.js';

// ---------- torso profile (radius by height in spine space) ----------
const KEYS = [
  [-0.16, 0.150], [-0.08, 0.165], [0.0, 0.160], [0.10, 0.148], [0.20, 0.160],
  [0.30, 0.178], [0.40, 0.188], [0.46, 0.180], [0.51, 0.150], [0.55, 0.100], [0.58, 0.055],
];
export function torsoR(y) {
  if (y <= KEYS[0][0]) return KEYS[0][1];
  for (let i = 0; i < KEYS.length - 1; i++) {
    const [y0, r0] = KEYS[i], [y1, r1] = KEYS[i + 1];
    if (y <= y1) {
      const t = (y - y0) / (y1 - y0);
      const s = t * t * (3 - 2 * t);
      return r0 + (r1 - r0) * s;
    }
  }
  return KEYS[KEYS.length - 1][1];
}
export const TORSO_SX = 1.13, TORSO_SZ = 0.66;

// Lathe shell following the torso. offset(y) can be number or function.
export function torsoShell(y0, y1, offset, { ridge = 0, segs = 72, rows = 40, flare = 0 } = {}) {
  const pts = [];
  for (let i = 0; i <= rows; i++) {
    const y = y0 + (y1 - y0) * (i / rows);
    const off = typeof offset === 'function' ? offset(y) : offset;
    const f = flare ? flare * Math.max(0, (y0 + 0.12 - y) / 0.12) ** 2 : 0;
    pts.push(new THREE.Vector2(torsoR(y) + off + f, y));
  }
  const g = new THREE.LatheGeometry(pts, segs, Math.PI, Math.PI * 2);
  g.scale(TORSO_SX, 1, TORSO_SZ);
  if (ridge) {
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i), y = p.getY(i);
      if (z > 0) {
        const k = Math.exp(-((x / 0.045) ** 2)) * Math.min(1, z / 0.08);
        const yk = Math.min(1, Math.max(0, (y - y0) / 0.1)) * Math.min(1, Math.max(0, (y1 - y) / 0.08));
        p.setZ(i, z + ridge * k * yk);
      }
    }
  }
  g.computeVertexNormals();
  return g;
}

// thick rim along the edge of a shell at height y
function rim(y, offset, tube, mat) {
  const r = torsoR(y) + offset;
  const g = new THREE.TorusGeometry(r, tube, 8, 72);
  g.rotateX(Math.PI / 2);
  g.scale(TORSO_SX, 1, TORSO_SZ);
  const m = new THREE.Mesh(g, mat);
  m.position.y = y;
  return m;
}

function cap(r, len, mat, seg = 20) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 8, seg), mat);
  m.position.y = -len / 2;
  m.castShadow = m.receiveShadow = true;
  return m;
}
function sph(r, mat, pos = [0, 0, 0], scl = [1, 1, 1], seg = 32) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75)), mat);
  m.position.set(...pos); m.scale.set(...scl);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
// strands grown on a mesh surface (hair, beard, fur hat) — one InstancedMesh per surface
function strands(mesh, mat, { n = 600, len = [0.008, 0.016], rad = 0.0022, droop = 0.4, seed = 5, filter = null, comb = [0, 0, 0] } = {}) {
  const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry, P = g.attributes.position;
  let s1 = seed >>> 0; const r = () => { s1 = (s1 + 0x6D2B79F5) >>> 0; let t = s1; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const tris = [], acc = []; let tot = 0; const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), m = new THREE.Vector3();
  for (let i = 0; i < P.count; i += 3) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); c.fromBufferAttribute(P, i + 2);
    m.copy(a).add(b).add(c).divideScalar(3); if (filter && !filter(m)) continue;
    tot += b.clone().sub(a).cross(c.clone().sub(a)).length() / 2; tris.push(i); acc.push(tot); }
  if (!tris.length) return null;
  const cone = new THREE.ConeGeometry(0.5, 1, 3, 1); cone.translate(0, 0.5, 0);
  const sm = mat.clone(); sm.userData = { ...mat.userData, noRim: true }; sm.color.multiplyScalar(0.8); sm.roughness = 1;   // no light rim on single hairs (looked like dandruff)
  const im = new THREE.InstancedMesh(cone, sm, n), q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), nn = new THREE.Vector3(), col = new THREE.Color();
  const sc = mesh.scale;
  for (let k = 0; k < n; k++) {
    const x = r() * tot; let lo = 0, hi = acc.length - 1; while (lo < hi) { const mid = (lo + hi) >> 1; if (acc[mid] < x) lo = mid + 1; else hi = mid; }
    const i = tris[lo]; a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); c.fromBufferAttribute(P, i + 2);
    let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
    p.copy(a).addScaledVector(b.clone().sub(a), u).addScaledVector(c.clone().sub(a), v);
    nn.copy(b).sub(a).cross(c.clone().sub(a)).normalize(); nn.multiply(sc).normalize();
    nn.x += (r() - 0.5) * 0.6 + comb[0]; nn.y -= droop * r() - comb[1]; nn.z += (r() - 0.5) * 0.6 + comb[2]; nn.normalize();
    q.setFromUnitVectors(up, nn);
    const L = len[0] + r() * (len[1] - len[0]);
    M4.compose(p.clone().multiply(sc).applyQuaternion(mesh.quaternion).add(mesh.position), q, new THREE.Vector3(rad, L, rad)); im.setMatrixAt(k, M4);
    col.setScalar(0.88 + r() * 0.2); im.setColorAt(k, col);
  }
  im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; return im;
}

// cloth folds: push vertices in/out with soft noise so sleeves, legs and shirts are not perfect tubes
function wrinkle(geo, amp = 0.006, seed = 1, freqY = 28, freqA = 5, drape = false) {
  const p = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const a = Math.atan2(v.x, v.z), rr = Math.hypot(v.x, v.z); if (rr < 1e-4) continue;
    const w = drape ? Math.sin(a * freqA * 2 + Math.sin(v.y * 9 + seed) * 1.2 + seed) * 0.6 + (vnoise(a * 3, v.y * 14, 0, seed) - 0.5) * 0.8
      : Math.sin(v.y * freqY + Math.sin(a * freqA + seed) * 2.2 + seed) * 0.6 + Math.sin(v.y * freqY * 2.3 + a * 3 + seed * 1.7) * 0.4;
    const k = 1 + (w * amp) / rr; p.setX(i, v.x * k); p.setZ(i, v.z * k);
  }
  geo.computeVertexNormals(); return geo;
}

function vhash(x, y, z, s) { const h = Math.sin(x * 127.1 + y * 311.7 + z * 74.7 + s * 19.3) * 43758.5453; return h - Math.floor(h); }
function vnoise(x, y, z, s) { const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), xf = x - xi, yf = y - yi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf), w = zf * zf * (3 - 2 * zf), L = (a, b, t) => a + (b - a) * t;
  return L(L(L(vhash(xi, yi, zi, s), vhash(xi + 1, yi, zi, s), u), L(vhash(xi, yi + 1, zi, s), vhash(xi + 1, yi + 1, zi, s), u), v),
           L(L(vhash(xi, yi, zi + 1, s), vhash(xi + 1, yi, zi + 1, s), u), L(vhash(xi, yi + 1, zi + 1, s), vhash(xi + 1, yi + 1, zi + 1, s), u), v), w); }
// lumpy hair/beard/fur volumes: clumps along the normal instead of spiky strands
function lumpy(geo, amp = 0.006, freq = 90, seed = 1, streak = 3) {
  geo.computeVertexNormals(); const p = geo.attributes.position, n = geo.attributes.normal, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    // value noise, stretched downwards (streak) so clumps hang like hair; two octaves
    const w = (vnoise(v.x * freq, v.y * freq / streak * 2, v.z * freq, seed) - 0.5) * 1.4 + (vnoise(v.x * freq * 2.7, v.y * freq * 2.7 / streak * 2, v.z * freq * 2.7, seed + 9) - 0.5) * 0.6;
    p.setXYZ(i, v.x + n.getX(i) * w * amp, v.y + n.getY(i) * w * amp, v.z + n.getZ(i) * w * amp);
  }
  geo.computeVertexNormals(); return geo;
}

function shadowAll(o) { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); }

// ---------- head ----------
function buildHead(M, { helmet = false, hood = false, beard = 'goatee', hairStyle = 'quiff', hat = 'none', age = 0, brow = 0.12 } = {}) {
  const head = new THREE.Group();
  const jaw = new THREE.Group(); jaw.position.set(0, 0.06, 0.0); head.add(jaw);
  const parts = {};
  if (helmet) {
    const h = sph(0.128, M.steel, [0, 0.1, 0], [0.92, 1.12, 1.02], 48);
    head.add(h);
    // visor slit + face plate
    const plate = new THREE.Mesh(new THREE.SphereGeometry(0.131, 48, 24, -0.9, 1.8, 0.9, 1.3), M.steelDark);
    plate.scale.set(0.92, 1.12, 1.04); plate.position.y = 0.1; head.add(plate);
    const slit = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.012, 0.03), M.mouth);
    slit.position.set(0, 0.12, 0.128); head.add(slit);
    const crest = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.05, 0.26), M.steel);
    crest.position.set(0, 0.235, -0.01); head.add(crest);
    for (let i = 0; i < 7; i++) { // breaths holes
      const d = sph(0.005, M.mouth, [-0.04 + i * 0.013, 0.06, 0.135]); head.add(d);
    }
    shadowAll(head);
    return { head, jaw, setMouth() {} };
  }
  const brow_ = brow;
  const skull = sph(0.1, M.skin, [0, 0.095, 0], [0.88, 1.1, 1.0], 48); head.add(skull);
  if (age > 0.45) for (let i = 0; i < 3; i++) { const w = new THREE.Mesh(new THREE.CapsuleGeometry(0.0013, 0.05 - i * 0.008, 4, 6), M.skinShade); w.rotation.z = Math.PI / 2; w.position.set(0, 0.152 + i * 0.012, 0.083 - i * 0.006); head.add(w); }  // forehead lines
  const cheeks = sph(0.08, M.skin, [0, 0.06, 0.022], [1.05, 0.85, 1.0], 40); head.add(cheeks);
  const chin = sph(0.05, M.skin, [0, -0.04, 0.06], [1.0, 0.9, 0.85], 32); jaw.add(chin);
  const jawM = sph(0.07, M.skin, [0, -0.02, 0.02], [1.08, 0.75, 1.0], 32); jaw.add(jawM);
  // nose
  head.add(sph(0.0135, M.skin, [0, 0.084, 0.1], [0.8, 2.1, 1.1]));
  head.add(sph(0.0135, M.skin, [0, 0.066, 0.104], [1.2, 0.95, 1.05]));
  head.add(sph(0.0075, M.skin, [-0.011, 0.064, 0.097], [1, 0.8, 1]));
  head.add(sph(0.0075, M.skin, [0.011, 0.064, 0.097], [1, 0.8, 1]));
  for (const s of [-1, 1]) head.add(sph(0.0028, M.mouth, [s * 0.0062, 0.0605, 0.1035], [1.3, 0.7, 1]));   // nostrils
  // eyes
  for (const s of [-1, 1]) {
    head.add(sph(0.0158, M.eyeWhite, [s * 0.035, 0.11, 0.079]));
    head.add(sph(0.0085, M.iris, [s * 0.035, 0.11, 0.0915], [1, 1, 0.5])); head.add(sph(0.0042, M.mouth, [s * 0.035, 0.11, 0.0948], [1, 1, 0.4]));
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.0168, 24, 12, 0, Math.PI * 2, 0, 1.25), M.skin);
    lid.position.set(s * 0.035, 0.11, 0.079); lid.rotation.x = 0.25; head.add(lid);
    parts['lid' + s] = lid;
    const brow = new THREE.Mesh(new THREE.CapsuleGeometry(0.0042, 0.032, 4, 8), M.hair);
    brow.scale.z = 0.6; brow.scale.x = 1.25; brow.rotation.z = Math.PI / 2 + s * brow_; brow.position.set(s * 0.036, 0.134, 0.093); head.add(brow);
    // eyelashes along the upper lid, a lower lid, a catchlight in the eye
    const lash = new THREE.Mesh(new THREE.TorusGeometry(0.0166, 0.0016, 4, 18, Math.PI * 0.95), M.mouth);
    lash.position.set(s * 0.035, 0.111, 0.08); lash.rotation.set(-0.35, 0, Math.PI * 0.025); head.add(lash);
    const low = new THREE.Mesh(new THREE.TorusGeometry(0.0158, 0.0032, 6, 18, Math.PI * 0.8), M.skin);
    low.position.set(s * 0.035, 0.108, 0.08); low.rotation.set(0.25, 0, Math.PI * 1.1); head.add(low);
    head.add(sph(0.0022, M.catch, [s * 0.035 + 0.004, 0.1135, 0.0965]));
    // ear: shell + darker inner bowl
    head.add(sph(0.012, M.skinShade, [s * 0.091, 0.098, -0.001], [0.3, 0.75, 0.55]));
    if (age > 0.3) { const bag = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.0018, 4, 14, Math.PI * 0.7), M.skinShade); bag.position.set(s * 0.035, 0.1, 0.083); bag.rotation.set(0.5, 0, Math.PI * 1.15); head.add(bag); }
    // nasolabial fold: nose wing to mouth corner
    const fold = new THREE.Mesh(new THREE.CapsuleGeometry(0.0028, 0.03, 4, 6), M.skinShade);
    fold.position.set(s * 0.026, 0.05, 0.094); fold.rotation.z = s * 0.35; fold.rotation.x = -0.2; head.add(fold);
    parts['brow' + s] = brow;
    head.add(sph(0.024, M.skin, [s * 0.087, 0.098, -0.005], [0.38, 1, 0.7]));
  }
  // hair (cap) + sideburns
  const hairG = lumpy(new THREE.SphereGeometry(0.106, 80, 40, 0, Math.PI * 2, 0, 1.45), 0.0028, 170, 2, 6);
  const hair = new THREE.Mesh(hairG, M.hair);
  hair.scale.set(0.9, 1.1, 1.02); hair.position.set(0, 0.103, -0.006); hair.rotation.x = -0.42;
  if (hairStyle !== 'bald') head.add(hair);
  if (hairStyle === 'quiff') { const quiff = sph(0.07, M.hair, [0.01, 0.19, 0.035], [1.1, 0.55, 0.9]); quiff.rotation.z = -0.2; head.add(quiff); }
  if (hairStyle === 'long') { const back = sph(0.1, M.hair, [0, 0.07, -0.03], [0.95, 1.15, 0.9]); head.add(back); }
  if (hairStyle !== 'bald') { for (const s of [-1, 1]) head.add(sph(0.02, M.hair, [s * 0.083, 0.118, -0.002], [0.32, 1.3, 0.9]));
    const hs = strands(hair, M.hair, {n: hairStyle === 'messy' || hairStyle === 'long' ? 700 : 300, len: hairStyle === 'long' ? [0.006, 0.014] : [0.002, 0.006], rad: 0.0024, droop: hairStyle === 'long' ? 1.2 : 0.5, seed: 21, comb: [0, 0, -0.4]}); hs && head.add(hs); }
  // beard: goatee (original) / full / stubble / none
  if (beard === 'goatee') jaw.add(sph(0.02, M.beard, [0, -0.055, 0.088], [1.0, 1.1, 0.45]));
  if (beard === 'full') {
    const bG = lumpy(new THREE.SphereGeometry(0.074, 72, 40, -0.35, Math.PI + 0.7, Math.PI * 0.42, Math.PI * 0.5), 0.0045, 150, 3, 5);
    const bm = new THREE.Mesh(bG, M.beard); bm.scale.set(1.2, 1.08, 1.18); bm.position.set(0, -0.016, 0.026); jaw.add(bm);
    const bs = strands(bm, M.beard, {n: 900, len: [0.002, 0.005], rad: 0.002, droop: 2, seed: 33}); bs && jaw.add(bs);
    for (const s of [-1, 1]) { const sb = new THREE.Mesh(lumpy(new THREE.SphereGeometry(0.026, 32, 24), 0.003, 220, s, 5), M.beard); sb.position.set(s * 0.07, 0.06, 0.03); sb.scale.set(0.45, 1.25, 0.8); head.add(sb); }
  }
  const mst = new THREE.Mesh(new THREE.CapsuleGeometry(beard === 'full' ? 0.009 : 0.0055, beard === 'full' ? 0.05 : 0.042, 4, 8), M.beard);
  mst.scale.z = 0.6; mst.rotation.z = Math.PI / 2; mst.position.set(0, 0.043, 0.104); if (beard !== 'none' && beard !== 'stubble') head.add(mst);
  if (beard === 'full') { const ms = strands(mst, M.beard, {n: 300, len: [0.003, 0.007], rad: 0.0028, droop: 1.6, seed: 9}); ms && head.add(ms); }
  parts.mst = mst;
  // stubble shell on jaw
  const stub = sph(0.071, M.beard, [0, -0.02, 0.022], [1.09, 0.76, 1.01], 32);
  stub.material = M.beard.clone(); stub.material.transparent = true; stub.material.opacity = beard === 'stubble' ? 0.38 : 0.2;
  if (beard !== 'none') jaw.add(stub);
  // mouth
  const mouth = sph(0.02, M.mouth, [0, 0.026, 0.097], [1.1, 0.1, 0.45]); head.add(mouth);
  const lipU = sph(0.02, M.lip, [0, 0.031, 0.099], [1.1, 0.16, 0.42]); head.add(lipU);
  const lipL = sph(0.019, M.lip, [0, 0.019, 0.096], [1.0, 0.2, 0.42]); jaw.add(lipL); lipL.position.y -= 0.06;
  const teeth = sph(0.016, M.teeth, [0, 0.03, 0.093], [1.2, 0.3, 0.4]); head.add(teeth);
  if (hat === 'fur') {   // fur cap with strands
    const cap = new THREE.Mesh(lumpy(new THREE.SphereGeometry(0.118, 96, 48, 0, Math.PI * 2, 0, 1.5), 0.005, 120, 7, 4), M.fur); cap.scale.set(0.95, 1.05, 1.02); cap.position.set(0, 0.125, -0.008); head.add(cap);
    const fs = strands(cap, M.fur, {n: 1500, len: [0.002, 0.005], rad: 0.0022, droop: 1.4, seed: 77, comb: [0, 0, -0.5]}); fs && head.add(fs);
  }
  if (hat === 'brim') {
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.1, 0.09, 40), M.felt); crown.position.set(0, 0.215, -0.005); head.add(crown);
    const top = sph(0.088, M.felt, [0, 0.26, -0.005], [1, 0.25, 1]); head.add(top);
    const brimM = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.008, 48), M.felt); brimM.position.set(0, 0.175, -0.005); brimM.rotation.x = -0.08; head.add(brimM);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.101, 0.101, 0.018, 40, 1, true), M.leather); band.position.set(0, 0.185, -0.005); head.add(band);
  }
  if (hood) {
    const hd = new THREE.Mesh(new THREE.SphereGeometry(0.135, 48, 24, 0, Math.PI * 2, 0, 2.0), M.cloth);
    hd.scale.set(0.95, 1.12, 1.08); hd.position.set(0, 0.095, -0.025); hd.rotation.x = -0.75; head.add(hd);
  }
  shadowAll(head);
  function setMouth(v) {
    jaw.rotation.x = v * 0.22;
    mouth.scale.set(1.1 + v * 0.4, 0.1 + v * 1.7, 0.45);
    mouth.position.y = 0.026 - v * 0.012;
    teeth.visible = v > 0.15; teeth.position.y = 0.03 + v * 0.002;
    lipU.position.y = 0.032 + v * 0.004;
    parts.mst.position.y = 0.043 + v * 0.004;
    parts['brow-1'].position.y = parts['brow1'].position.y = 0.136 - v * 0.006;
    parts['brow-1'].rotation.z = Math.PI / 2 - 0.18 - v * 0.25;
    parts['brow1'].rotation.z = Math.PI / 2 + 0.18 + v * 0.25;
    lidBase = 0.25 + v * 0.9; for (const s of [-1, 1]) parts['lid' + s].rotation.x = lidBase;
  }
  let lidBase = 0.25;
  const setBlink = (b) => { for (const s of [-1, 1]) parts['lid' + s].rotation.x = lidBase + (1.5 - lidBase) * b; };
  return { head, jaw, setMouth, setBlink };
}

function fist(M, mat, side) {
  const g = new THREE.Group();
  g.add(sph(0.045, mat, [0, -0.055, 0.005], [0.85, 1.05, 0.62]));
  for (let i = 0; i < 4; i++) g.add(sph(0.014, mat, [-0.027 + i * 0.018, -0.1, 0.022], [1, 1, 1.2]));
  const th = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.03, 4, 8), mat);
  th.position.set(side * -0.03, -0.06, 0.03); th.rotation.set(0.6, 0, side * 0.5); g.add(th);
  shadowAll(g);
  return g;
}

// ---------- full character ----------
// outfit: 'vest' | 'chainmail' | 'plate' | 'knight' | 'archer'
const furC = new Map();
function furStripes(a, b) {
  const key = a + b; if (furC.has(key)) return furC.get(key); const mk = (n, c0, c1) => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'), w = 1024 / n; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? c1 : c0; g.fillRect(i * w, 0, w + 1, 512); }
    for (let i = 0; i < 26000; i++) { const x = r() * 1024, y = r() * 512, l = 8 + r() * 16; g.strokeStyle = r() < .5 ? `rgba(20,10,4,${.1 + r() * .16})` : `rgba(255,236,205,${.05 + r() * .12})`; g.lineWidth = .7 + r(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 5, y + l); g.stroke(); }
    if (n > 1) for (let i = 0; i < n; i++) for (let y = 0; y < 512; y += 15) { g.strokeStyle = 'rgba(38,22,10,.85)'; g.lineWidth = 2; g.beginPath(); g.moveTo(i * w - 5, y + 4); g.lineTo(i * w + 5, y); g.stroke(); }   // sinew stitches between the strips
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 3, roughness: 1 }); };
  const o = { coat: mk(16, a, b), sleeve: mk(6, a, b), legs: mk(1, '#8a6f50', '#8a6f50') }; furC.set(key, o); return o;
}
export function makeHuman(outfit = 'plate', opts = {}) {
  // per-character colours: clone the shared materials that change
  const M = Object.assign({}, materials());
  const tint = (k, c) => { if (c == null) return; M[k] = M[k].clone(); M[k].color = new THREE.Color(c); };
  tint('skin', opts.skin); tint('hair', opts.hair); tint('beard', opts.beard ?? opts.hair); tint('fur', opts.fur); tint('felt', opts.felt);
  if (opts.uniform) { M.buckskin = M.cloth; M.leatherDark = M.cloth; }   // wool coat instead of buckskin
  if (opts.hide) { const f = furStripes(opts.hide[0], opts.hide[1]); M.buckskin = f.coat; M.furSleeve = f.sleeve; M.leatherDark = f.legs; }   // Copper Age: coat of light and dark goat/sheep hide strips, fur side out
  if (opts.modern) M.leatherDark = M.cloth;
  if (opts.wool) M.buckskin = M.cloth;   // blanket coat (capote) instead of buckskin
  const MD = opts.medieval;   // 12th-century people (True Story #3, Scout 24/12/2026): mail or a wool tunic instead of buckskin
  if (MD) { if (MD.mail) { M.buckskin = mailMat(M, 1); M.leatherDark = mailMat(M, 1); } else { M.buckskin = M.cloth.clone(); M.buckskin.color = new THREE.Color(MD.tunic || '#4a6a3a'); M.leatherDark = M.cloth.clone(); M.leatherDark.color = new THREE.Color(MD.hose || '#4a3a2a'); } }
  tint('buckskin', opts.shirt); tint('leatherDark', opts.legs); tint('cloth', opts.cloth);
  if (opts.skin != null) { M.skinShade = M.skinShade.clone(); M.skinShade.color = new THREE.Color(opts.skin).multiplyScalar(0.78); }
  const knight = outfit === 'knight', frontier = outfit === 'frontier';
  const limbMat = knight ? M.steel : frontier ? M.buckskin : (outfit === 'archer' ? M.clothGrey : M.cloth);
  const legMat = knight ? M.steel : frontier ? M.leatherDark : M.cloth;
  const handMat = knight ? M.steelDark : M.skin;
  const thick = knight ? 0.014 : 0;

  const root = new THREE.Group();
  const pelvis = new THREE.Group(); pelvis.position.y = 0.95; root.add(pelvis);
  const spine = new THREE.Group(); pelvis.add(spine);
  const chest = new THREE.Group(); chest.position.y = 0.2; spine.add(chest); // upper spine pivot
  const j = { root, pelvis, spine, chest };

  // body: lower torso on spine, upper torso on chest (both lathe pieces)
  const bodyMat = knight ? M.steel : frontier ? M.buckskin : (outfit === 'archer' ? M.cloth : M.cloth);
  const lower = new THREE.Mesh(torsoShell(-0.18, 0.2, 0), bodyMat); spine.add(lower);
  const upperG = torsoShell(0.18, 0.58, 0); upperG.translate(0, -0.2, 0);
  const upper = new THREE.Mesh(upperG, bodyMat); chest.add(upper);

  // neck + head
  const neck = new THREE.Group(); neck.position.y = 0.36; chest.add(neck);
  const neckM = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.055, 0.12, 24), knight ? M.steelDark : M.skin);
  neckM.position.y = 0.04; neck.add(neckM);
  const SH = frontier ? sculptHead({ skin: opts.skin, hair: opts.hair, beard: opts.beard ?? opts.hair, beardStyle: opts.beardStyle || 'none', hairStyle: MD && (MD.head === 'coif' || MD.head === 'helm') ? 'bald' : opts.hairStyle || 'messy', hat: opts.hat || 'none', fur: opts.fur, age: opts.age || 0, eyes: opts.eyes, width: opts.width, nose: opts.nose, gaunt: opts.gaunt, dirt: opts.dirt }, M) : null;
  const H = SH ? { head: SH.head, setMouth: v => SH.set({ jaw: v }), setBlink: b => SH.set({ blink: b }) } : buildHead(M, { helmet: knight, hood: outfit === 'archer', beard: opts.beardStyle || 'goatee', hairStyle: opts.hairStyle || 'quiff', hat: opts.hat || 'none', age: opts.age || 0, brow: opts.brow ?? 0.12 });
  H.head.position.y = 0.085; neck.add(H.head);
  if (MD) medievalHead(H.head, MD, M);
  j.neck = neck; j.head = H.head;

  // arms
  for (const s of [1, -1]) {
    const k = s > 0 ? 'l' : 'r';
    const sh = new THREE.Group(); sh.position.set(s * 0.205, 0.26, -0.005); chest.add(sh);
    sh.add(sph(0.062 + thick, limbMat, [0, -0.01, 0]));
    sh.add(cap(0.052 + thick, 0.24, limbMat));
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    el.add(sph(0.046 + thick, limbMat));
    el.add(cap(0.043 + thick, 0.21, limbMat));
    const wr = new THREE.Group(); wr.position.y = -0.27; el.add(wr);
    if (frontier) { const hs = {}; wr.userData.hand = (pose) => { for (const q in hs) hs[q].visible = q === pose; if (!hs[pose]) { hs[pose] = sculptHand(pose, s, opts.skin ?? '#d9a07c'); wr.add(hs[pose]); } }; wr.userData.hand('relax'); }
    else wr.add(fist(M, handMat, s));
    j[k + 'Sh'] = sh; j[k + 'El'] = el; j[k + 'Wr'] = wr;
    // legs
    const hip = new THREE.Group(); hip.position.set(s * 0.095, -0.06, 0); pelvis.add(hip);
    hip.add(cap(0.078 + thick, 0.34, legMat));
    const kn = new THREE.Group(); kn.position.y = -0.44; hip.add(kn);
    kn.add(sph(0.06 + thick, legMat));
    kn.add(cap(0.056 + thick, 0.36, legMat));
    const an = new THREE.Group(); an.position.y = -0.45; kn.add(an);
    const footMat = knight ? M.steel : frontier ? M.leather : (outfit === 'archer' ? M.cloth : M.skin);
    const ank = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.045, 0.11, 20), footMat); ank.position.y = 0.0; an.add(ank);
    if (!knight) { const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.05, 20), legMat); cuff.position.y = 0.045; an.add(cuff); }
    const foot = sph(0.05, footMat, [0, -0.035, 0.05], [0.95, 0.62, 2.3]); an.add(foot);
    if (!knight && !frontier && outfit !== 'archer') for (let t = 0; t < 5; t++) an.add(sph(0.011 - t * 0.0008, M.skin, [s * (-0.03 + t * 0.014), -0.055, 0.155 - t * 0.008]));
    j[k + 'Hip'] = hip; j[k + 'Kn'] = kn; j[k + 'An'] = an;
  }

  const armor = {}, shirt = [], skirt = { mesh: null, fringe: [] };
  // ----- outfits -----
  if (outfit === 'vest') {
    const g = torsoShell(0.02, 0.5, (y) => 0.022 + 0.01 * Math.max(0, (0.1 - y) / 0.1), { ridge: 0.006 });
    g.translate(0, -0.2, 0);
    const v = new THREE.Mesh(g, M.steel); chest.add(v); armor.plate = v;
    const lo = torsoShell(-0.14, 0.2, 0.026); spine.add(new THREE.Mesh(lo, M.steel));
    spine.add(rim(-0.14, 0.026, 0.006, M.leather));
    // buckle straps down the front
    for (let i = 0; i < 4; i++) {
      const y = 0.0 + i * 0.1;
      const st = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.016, 0.01), M.leather);
      st.position.set(0.018, y - 0.2 + 0.05, torsoR(y + 0.05) * TORSO_SZ + 0.022);
      if (y + 0.05 <= 0.2) { st.position.y = y + 0.05; spine.add(st); } else chest.add(st);
      const bk = new THREE.Mesh(new THREE.TorusGeometry(0.012, 0.0035, 6, 16), M.rivet);
      bk.position.copy(st.position); bk.position.x = -0.025; bk.position.z += 0.006; (st.parent).add(bk);
    }
    // center split line
    const split = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.62, 0.006), M.mouth);
    split.position.set(0, 0.12, 0.128); spine.add(split);
    // spiky leather shoulder trim
    for (const s of [1, -1]) for (let i = 0; i < 6; i++) {
      const c = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.055, 4), M.leather);
      const a = i / 5;
      c.position.set(s * (0.08 + a * 0.13), 0.3 - a * 0.04, 0.02 - a * 0.03);
      c.rotation.set(-0.3, 0, -s * (0.2 + a * 0.9)); chest.add(c);
    }
    const vr = rim(0.5, 0.022, 0.008, M.leather); vr.position.y = 0.3; chest.add(vr);
  }
  if (outfit === 'chainmail') {
    const g = torsoShell(-0.26, 0.54, (y) => 0.028 + Math.max(0, (0.0 - y)) * 0.12, {});
    const cm = new THREE.Mesh(g, M.chainmail); spine.add(cm); armor.plate = cm;
    for (const s of [1, -1]) {
      const k = s > 0 ? 'l' : 'r';
      const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.078, 0.092, 0.24, 40, 1, true), M.chainmail);
      sl.material = M.chainmail; sl.position.y = -0.08; j[k + 'Sh'].add(sl);
      j[k + 'Sh'].add(sph(0.083, M.chainmail, [0, -0.0, 0], [1, 0.9, 1]));
    }
  }
  if (outfit === 'plate' || knight) {
    const g = torsoShell(-0.02, 0.52, (y) => 0.034 + 0.015 * Math.sin(Math.max(0, Math.min(1, (y - 0.02) / 0.45)) * Math.PI), { ridge: 0.022 });
    g.translate(0, -0.2, 0);
    const bp = new THREE.Mesh(g, M.steel); chest.add(bp); armor.plate = bp;
    const r1 = rim(0.52, 0.036, 0.01, M.steel); r1.position.y = 0.32; chest.add(r1);
    // faulds (stepped bands)
    for (let i = 0; i < 3; i++) {
      const y0 = 0.08 - i * 0.075;
      const f = new THREE.Mesh(torsoShell(y0 - 0.085, y0 + 0.02, 0.05 + i * 0.008, { rows: 6 }), M.steel);
      spine.add(f);
      spine.add(rim(y0 - 0.085, 0.05 + i * 0.008, 0.005, M.steelDark));
    }
    // gorget
    const gor = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.12, 0.07, 40, 1, true), M.steel);
    gor.position.y = 0.355; gor.scale.z = 0.85; chest.add(gor);
    // pauldrons (layered caps)
    for (const s of [1, -1]) {
      const k = s > 0 ? 'l' : 'r';
      for (let i = 0; i < 4; i++) {
        const pg = new THREE.SphereGeometry(0.098 + i * 0.005, 40, 10, 0, Math.PI * 2, i * 0.34, 0.5);
        const p = new THREE.Mesh(pg, i % 2 ? M.steelDark : M.steel);
        p.material = p.material.clone(); p.material.side = THREE.DoubleSide;
        p.position.set(s * 0.012, 0.0, 0); p.scale.set(1.08, 0.95, 1.05); p.rotation.z = -s * 0.42;
        j[k + 'Sh'].add(p);
      }
      // rerebrace + vambrace + couter
      const rb = new THREE.Mesh(new THREE.CylinderGeometry(0.063, 0.058, 0.16, 32), M.steel); rb.position.y = -0.17; j[k + 'Sh'].add(rb);
      const vb = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.05, 0.18, 32), M.steel); vb.position.y = -0.13; j[k + 'El'].add(vb);
      const cp = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 12, 0, Math.PI * 2, 0, 1.4), M.steel);
      cp.rotation.x = Math.PI / 2 + 0.6; cp.position.set(0, 0, -0.01); j[k + 'El'].add(cp);
    }
    if (knight) for (const s of [1, -1]) {
      const k = s > 0 ? 'l' : 'r';
      const kc = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 12, 0, Math.PI * 2, 0, 1.3), M.steelDark);
      kc.rotation.x = Math.PI / 2 - 0.4; kc.position.z = 0.02; j[k + 'Kn'].add(kc);
      const gr = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.3, 32), M.steelBright); gr.position.y = -0.2; j[k + 'Kn'].add(gr);
    }
  }
  if (frontier) {   // 1820s fur trapper: buckskin hunting shirt with fringe, belt + knife, shot-pouch strap, leggings, moccasins
    const lo = wrinkle(torsoShell(-0.3, 0.14, (y) => 0.022 + Math.max(0, -y) * 0.2, { ridge: 0.004, segs: 96, rows: 50 }), 0.003, 3, 22, 7, true); skirt.mesh = new THREE.Mesh(lo, M.buckskin); skirt.mesh.frustumCulled = false; spine.add(skirt.mesh);
    const upG = wrinkle(torsoShell(0.1, 0.565, 0.028, { segs: 96, rows: 48 }), 0.0018, 5, 26, 6, true); upG.translate(0, -0.2, 0); const upM = new THREE.Mesh(upG, M.buckskin); chest.add(upM); shirt.push(upM);
    // V-neck opening with criss-cross lacing
    const vn = new THREE.Mesh(new THREE.PlaneGeometry(0.034, 0.085), M.skinShade); vn.position.set(0, 0.29, torsoR(0.49) * TORSO_SZ + 0.0235); vn.rotation.x = -0.35; chest.add(vn);
    for (let i = 0; i < 5; i++) for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.0028, 0.003), M.leather); l.position.set(0, 0.255 + i * 0.016, torsoR(0.455 + i * 0.016) * TORSO_SZ + 0.025); l.scale.x = 0.8; l.rotation.set(-0.35, 0, sx * 0.45); l.userData.deco = 1; chest.add(l); }
    // kerchief at the neck
    const ker = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.018, 8, 28), M.kerchief); ker.rotation.x = Math.PI / 2; ker.position.set(0, 0.372, 0.008); ker.scale.set(1.12, 1.0, 1.1); chest.add(ker);
    const knot = sph(0.016, M.kerchief, [0.02, 0.33, 0.065], [1.2, 0.9, 0.8]); chest.add(knot);
    const tail = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.06, 4), M.kerchief); tail.position.set(0.025, 0.295, 0.07); tail.rotation.set(0.3, 0, Math.PI + 0.3); chest.add(tail);
    // side seams with stitches
    for (const sx of [-1, 1]) for (let i = 0; i < 16; i++) { const y = -0.26 + i * 0.045; const st = new THREE.Mesh(new THREE.BoxGeometry(0.0026, 0.01, 0.0026), M.stitch);
      const rr = torsoR(y) + 0.023 + Math.max(0, -y) * 0.12; st.position.set(sx * rr * TORSO_SX, y < 0.2 ? y : y - 0.2, 0); (y < 0.2 ? spine : chest).add(st); }
    // powder horn on a strap (right hip) — the trapper's signature kit
    const hornG = new THREE.Group(); hornG.position.set(-0.17, -0.12, 0.06); hornG.rotation.set(0.2, 0.3, 1.2); spine.add(hornG);
    const hc = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.05, 0.03, 0), new THREE.Vector3(0.11, 0.025, 0.01), new THREE.Vector3(0.16, -0.01, 0.015)]);
    const hornGeo = new THREE.TubeGeometry(hc, 24, 0.028, 16, false); const hp = hornGeo.attributes.position;
    for (let i = 0; i < hp.count; i++) { const u = Math.floor(i / 17) / 24, k = 1 - u * 0.82; const c = hc.getPoint(u); hp.setXYZ(i, c.x + (hp.getX(i) - c.x) * k, c.y + (hp.getY(i) - c.y) * k, c.z + (hp.getZ(i) - c.z) * k); }
    hornGeo.computeVertexNormals(); hornG.add(new THREE.Mesh(hornGeo, M.horn));
    const plug = new THREE.Mesh(new THREE.CylinderGeometry(0.029, 0.029, 0.012, 20), M.woodDark); plug.rotation.z = Math.PI / 2; plug.position.x = -0.004; hornG.add(plug);
    const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.006, 0.02, 10), M.brass); spout.rotation.z = Math.PI / 2; spout.position.set(0.168, -0.012, 0.016); hornG.add(spout);
    for (const bx of [0.03, 0.1]) { const bnd = new THREE.Mesh(new THREE.TorusGeometry(0.026 - bx * 0.12, 0.002, 6, 20), M.brass); bnd.rotation.y = Math.PI / 2; bnd.position.set(bx, 0.02, 0.003); hornG.add(bnd); }
    const hstrap = new THREE.Mesh(new THREE.TorusGeometry(0.21, 0.006, 6, 40, Math.PI * 0.75), M.leather); hstrap.position.set(0, 0.12, 0.0); hstrap.rotation.set(0, 0, 0.75 + Math.PI); hstrap.scale.z = 0.62; chest.add(hstrap);
    // possibles bag (left hip) with flap, fringe and a brass button
    const bag = new THREE.Group(); bag.position.set(0.18, -0.1, 0.05); bag.rotation.y = -0.5; spine.add(bag);
    const bb = new THREE.Mesh(wrinkle(new THREE.BoxGeometry(0.11, 0.1, 0.035, 6, 6, 2), 0.0015, 2, 60, 3), M.buckskin); bag.add(bb);
    const flap = new THREE.Mesh(new THREE.BoxGeometry(0.115, 0.055, 0.006), M.leather); flap.position.set(0, 0.025, 0.021); bag.add(flap);
    bag.add(sph(0.006, M.brass, [0, 0.0, 0.026]));
    for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.035, 0.003), M.buckskin); f.position.set(-0.048 + i * 0.012, -0.065, 0.0); bag.add(f); }
    const fringeM = M.buckskin.clone(); fringeM.color.multiplyScalar(0.85);
    for (let i = 0; i < 26; i++) {   // fringe hem
      const a = (i / 26) * Math.PI * 2, rr = torsoR(-0.3) + 0.018 + 0.062;
      const f = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.06, 0.003), fringeM);
      f.position.set(Math.sin(a) * rr * TORSO_SX, -0.33, Math.cos(a) * rr * TORSO_SZ); f.rotation.y = a; spine.add(f); skirt.fringe.push(f);
    }
    for (let i = 0; i < 22; i++) {   // stitched yoke seam
      const x = -0.15 + i * 0.0143, y = 0.42 - Math.abs(x) * 0.25;
      const st = new THREE.Mesh(new THREE.BoxGeometry(0.007, 0.0025, 0.0025), M.stitch); st.position.set(x, y - 0.2, torsoR(y) * TORSO_SZ * (1 - (x / 0.2) ** 2 * 0.25) + 0.024); chest.add(st);
    }
    const yoke = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.004, 4, 30, Math.PI * 0.9), M.leather); yoke.position.set(0, 0.24, 0.1); yoke.rotation.set(0.35, 0, Math.PI * 1.05); yoke.userData.deco = 1; chest.add(yoke);
    for (const s of [1, -1]) {   // sleeve fringe + seam
      const k = s > 0 ? 'l' : 'r';
      for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.04, 0.008), fringeM); f.position.set(s * 0.058, -0.03 - i * 0.025, 0); f.rotation.z = s * 0.4; j[k + 'Sh'].add(f); }
      for (let i = 0; i < 7; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.035, 0.008), fringeM); f.position.set(s * 0.05, -0.03 - i * 0.025, 0); f.rotation.z = s * 0.4; j[k + 'El'].add(f); }
      const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.0625, 0.0615, 0.034, 32), M.leather); cuff.position.y = -0.215; j[k + 'El'].add(cuff);
      // loose sleeves and leggings with cloth folds, so limbs are not bare tubes
      const tube = (par, r0, r1, len, y, mat, folds) => { const tb = new THREE.Mesh(wrinkle(new THREE.CylinderGeometry(r0, r1, len, 40, 30, true), 0.0055, folds * 1.7 + s, 34, 4), mat); tb.material = mat; tb.position.y = y; par.add(tb); return tb; };
      const shc = new THREE.Mesh(wrinkle(new THREE.SphereGeometry(0.079, 32, 24), 0.0025, s + 4, 34, 4), M.buckskin); shc.position.set(-s * 0.008, -0.004, 0); shc.scale.set(1, 1, 0.98); j[k + 'Sh'].add(shc);
      j[k + 'El'].add(new THREE.Mesh(wrinkle(new THREE.SphereGeometry(0.0665, 28, 20), 0.003, s + 7, 40, 4), M.buckskin));
      tube(j[k + 'Sh'], 0.074, 0.064, 0.27, -0.145, M.buckskin, 3); tube(j[k + 'El'], 0.064, 0.058, 0.21, -0.11, M.buckskin, 4);
      // quillwork band on the upper sleeve (red/white/blue-black stripes), stitched shoulder seam
      [0xb83a2a, 0xe8e0cc, 0x22304a, 0xe8e0cc, 0xb83a2a].forEach((cHex, qi) => { const qm = M.bead.clone(); qm.color = new THREE.Color(cHex); const q = new THREE.Mesh(new THREE.CylinderGeometry(0.0735, 0.0735, 0.007, 32, 1, true), qm); q.position.y = -0.03 - qi * 0.007; j[k + 'Sh'].add(q); });
      for (let i = 0; i < 12; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.0025, 0.008, 0.0025), M.stitch); st.position.set(0, -0.05 - i * 0.016, -0.072); j[k + 'Sh'].add(st); }
      // knee patch with stitches
      const patch = new THREE.Mesh(new THREE.SphereGeometry(0.074, 20, 10, -0.7, 1.4, 1.2, 0.75), M.leather); patch.position.y = 0.0; patch.userData.deco = 1; j[k + 'Kn'].add(patch);
      tube(j[k + 'Hip'], 0.092, 0.078, 0.37, -0.19, M.leatherDark, 3); tube(j[k + 'Kn'], 0.073, 0.062, 0.37, -0.2, M.leatherDark, 4);
      const gart = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.006, 6, 20), M.leather); gart.rotation.x = Math.PI / 2; gart.position.y = -0.05; gart.userData.deco = 1; j[k + 'Kn'].add(gart);
      for (let i = 0; i < 6; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.05, 0.008), fringeM); f.position.set(s * 0.075, -0.06 - i * 0.045, 0); j[k + 'Hip'].add(f); }   // legging fringe
      const moc = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.05, 0.06, 20), M.leather); moc.position.y = 0.01; j[k + 'An'].add(moc);
    }
    spine.add(rim(-0.02, 0.03, 0.012, M.leather));   // belt
    const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.03, 0.008), M.rivet); buckle.position.set(0, -0.02, torsoR(-0.02) * TORSO_SZ + 0.045); spine.add(buckle);
    const sheath = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.14, 0.018), M.leather); sheath.position.set(-0.13, -0.09, 0.09); sheath.rotation.z = 0.2; spine.add(sheath);
    const hilt = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.01, 0.06, 10), M.woodDark); hilt.position.set(-0.115, 0.005, 0.09); hilt.rotation.z = 0.2; spine.add(hilt);
    const strap = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.008, 6, 40, Math.PI * 0.75), M.leather); strap.position.set(0, 0.12, 0.0); strap.rotation.set(0, 0.0, -0.75); strap.scale.z = 0.62; chest.add(strap);
    const pouch = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.08, 0.03), M.leather); pouch.position.set(0.17, -0.06, 0.06); spine.add(pouch);
    if (opts.wool) { for (const o of [...skirt.fringe, yoke]) o.visible = false; skirt.fringe.length = 0; root.traverse(o => { if (o.isMesh && (o.material === fringeM || (o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.height === 0.007) || (o.material === M.stitch && o.parent === chest))) o.visible = false; }); }
    for (const k of ['l', 'r']) {   // closed sleeve ends, one trouser leg over the knee (no doll joints)
      const cd = new THREE.Mesh(new THREE.CircleGeometry(0.0605, 28), new THREE.MeshStandardMaterial({ color: '#1a130d', roughness: 1, side: THREE.DoubleSide })); cd.rotation.x = Math.PI / 2; cd.position.y = opts.hide ? -0.206 : -0.224; j[k + 'El'].add(cd);
      if (opts.uniform) continue;
      const kn2 = new THREE.Mesh(wrinkle(new THREE.SphereGeometry(0.0795, 36, 28), 0.0028, 9, 30, 4), M.leatherDark); kn2.scale.set(1, 1.5, 1.02); j[k + 'Kn'].add(kn2);
      const up = new THREE.Mesh(wrinkle(new THREE.CylinderGeometry(0.094, 0.0795, 0.4, 44, 34, true), 0.004, 3, 30, 4), M.leatherDark); up.position.y = -0.2; j[k + 'Hip'].add(up);
      const t2 = new THREE.Mesh(wrinkle(new THREE.CylinderGeometry(0.0792, 0.07, 0.4, 44, 34, true), 0.004, 5, 30, 4), M.leatherDark); t2.position.y = -0.2; j[k + 'Kn'].add(t2);
    }
    if (opts.hide || opts.modern) {   // no trapper kit
      for (const o of [hornG, bag, knot, ker, tail, vn, hstrap, yoke, buckle, ...(opts.modern ? [sheath, hilt, strap, pouch] : []), ...skirt.fringe]) o.visible = false; skirt.fringe.length = 0;
      root.traverse(o => { if (o.isMesh && (o.userData.deco || o.material === fringeM || o.material === M.stitch || (o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.height === 0.007))) o.visible = false; });
    }
    if (opts.modern) {   // hiker, 1991: zipped jacket with collar, backpack with straps
      const co = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.08, 0.06, 40, 3, true, 0.2, Math.PI * 2 - 0.4), M.buckskin.clone()); co.material.side = THREE.DoubleSide; co.position.set(0, 0.378, 0.004); chest.add(co);
      const zip = new THREE.MeshStandardMaterial({ color: '#c8c8c4', metalness: .6, roughness: .4 }); for (let i = 0; i < 34; i++) { const y = 0.53 - i * 0.021, up = y > 0.17, b = new THREE.Mesh(new THREE.BoxGeometry(0.007, 0.012, 0.004), zip); b.position.set(0, up ? y - 0.2 : y, torsoR(y) * TORSO_SZ + 0.0295 + Math.max(0, -y) * 0.13); (up ? chest : spine).add(b); }
      const pm = new THREE.MeshStandardMaterial({ color: opts.pack || '#2f4a6a', roughness: .9 }), pk = new THREE.Mesh(wrinkle(new THREE.CapsuleGeometry(0.13, 0.22, 8, 24), 0.004, 3, 24, 5), pm); pk.scale.set(1.05, 1, 0.62); pk.position.set(0, 0.1, -0.2); chest.add(pk); const lid = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.16, 6, 18), pm); lid.rotation.z = Math.PI / 2; lid.position.set(0, 0.31, -0.19); chest.add(lid);
      for (const sx of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[.09, .3, -.13], [.1, .385, -.02], [.1, .33, .1], [.105, .18, .15], [.14, .02, .08], [.13, -.02, -.1]].map(p => new THREE.Vector3(p[0] * sx, p[1], p[2]))); const t = new THREE.Mesh(new THREE.TubeGeometry(c, 40, 0.014, 6), pm); t.visible = !opts.nopack; chest.add(t); }
      if (opts.nopack) pk.visible = lid.visible = false;   // Apollo 13 crew / controllers (Scout 25/12/2026): jacket or coverall without a backpack
    }
    if (opts.hide) {   // Ötzi's kit: real fur on the coat, grass-stuffed shoes, belt pouch, flint dagger, quiver of deer hide with unfinished shafts
      const lc = new THREE.Color(opts.hide[0]), dc = new THREE.Color(opts.hide[1]), at = n => (x, y, z, C) => { C.copy(Math.floor((Math.atan2(x, z) / (Math.PI * 2) + 1) * n) % 2 ? dc : lc); }, hm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }); Object.assign(hm.userData, { noRim: true, hair: true, zfig: true });
      const fur = (par, src, n, num, len, pos) => { const g = groom(src, { n: num, len, rad: .0012, seed: num % 97, col: '#ffffff', lift: .3, dir: (x, y, z, d) => { d[0] = 0; d[1] = -1; d[2] = 0; }, colAt: at(n) }); const m = new THREE.Mesh(g, hm); if (pos) m.position.copy(pos); par.add(m); };
      fur(chest, upM.geometry, 16, 14000, [.014, .026]); fur(spine, skirt.mesh.geometry, 16, 13000, [.016, .03]);
      for (const k of ['l', 'r']) for (const seg of ['Sh', 'El']) for (const o of [...j[k + seg].children]) if (o.isMesh && o.material === M.buckskin && o.geometry.type === 'CylinderGeometry' && o.visible) { o.material = M.furSleeve; if (o.geometry.parameters.openEnded) fur(j[k + seg], o.geometry, 6, 3000, [.012, .022], o.position); }
      root.traverse(o => { if (o.isMesh && o.material === M.leather && o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.height === 0.034) o.visible = false; });   // fur edge instead of a cuff
      const gr = new THREE.MeshStandardMaterial({ color: '#b59a5c', roughness: 1 }); for (const k of ['l', 'r']) { for (let i = 0; i < 46; i++) { const a = i * 2.4, b = new THREE.Mesh(new THREE.CylinderGeometry(.0012, .0016, .05 + (i % 5) * .008, 4), gr); b.position.set(Math.sin(a) * .054, .045, Math.cos(a) * .054); b.rotation.set(Math.cos(a) * .5, 0, -Math.sin(a) * .5); j[k + 'An'].add(b); }
        for (let i = 0; i < 4; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(.0535, .003, 5, 24), M.stitch); t.rotation.x = Math.PI / 2 + (i % 2 ? .25 : -.25); t.position.y = -.005 + i * .014; j[k + 'An'].add(t); } }
      const q = new THREE.Group(); q.visible = !opts.noQuiver; q.position.set(-.03, .12, -.185); q.rotation.z = .42; chest.add(q); q.add(new THREE.Mesh(wrinkle(new THREE.CylinderGeometry(.052, .042, .5, 28, 12), .003, 2, 22, 5), M.leather)); for (let i = 0; i < 12; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(.0042, .0042, .3, 6), M.woodDark); s.position.set(Math.sin(i * 2.4) * .032 * Math.sqrt(i / 12 + .1), .33 + (i % 4) * .015, Math.cos(i * 2.4) * .032 * Math.sqrt(i / 12 + .1)); q.add(s); if (i < 2) for (let f = 0; f < 3; f++) { const v = new THREE.Mesh(new THREE.BoxGeometry(.001, .07, .016), M.linen); v.position.copy(s.position); v.position.y += .11; v.rotation.y = f * 2.1; q.add(v); } }
      const chin = new THREE.Mesh(new THREE.TorusGeometry(.098, .003, 6, 40, Math.PI), M.leather); chin.rotation.set(0, Math.PI / 2, 0); chin.rotation.z = Math.PI; chin.scale.set(.72, 1.18, 1); chin.position.set(0, .115, .018); chin.rotation.set(0, 0, Math.PI); H.head.add(chin);
    }
    if (opts.uniform) {   // US infantry coat, 1824: dark blue wool, stand collar, white-metal buttons, white cross belts, no fringe or trapper kit
      for (const o of [hornG, bag, knot, ker, tail, vn, sheath, hilt, strap, hstrap, pouch, ...skirt.fringe]) o.visible = false; skirt.fringe.length = 0;
      root.traverse(o => { if (o.isMesh && (o.userData.deco || o.material === fringeM || o.material === M.stitch || (o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.height === 0.007))) o.visible = false; });
      const white = M.linen.clone(); white.color = new THREE.Color('#e9e4d6'); const met = new THREE.MeshPhysicalMaterial({ color: '#e4e1d6', metalness: 0.25, roughness: 0.3, clearcoat: 0.8 }); met.userData.zfig = true;
      const co = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.074, 0.062, 40, 3, true, 0.12, Math.PI * 2 - 0.24), M.buckskin.clone()); co.material.side = THREE.DoubleSide; co.position.set(0, 0.383, 0.004); co.scale.z = 1.02; chest.add(co);
      for (const y of [0.413, 0.355]) { const t = new THREE.Mesh(new THREE.TorusGeometry(y > .4 ? 0.0665 : 0.0745, 0.0028, 6, 40, Math.PI * 2 - 0.3), white); t.rotation.set(Math.PI / 2, 0, Math.PI / 2 + 0.15); t.position.set(0, y, 0.004); chest.add(t); }
      const fr = y => torsoR(y) * TORSO_SZ + 0.0285;
      for (let i = 0; i < 9; i++) { const y = 0.51 - i * 0.056, b = new THREE.Mesh(new THREE.SphereGeometry(0.0088, 14, 10), met); b.scale.setScalar(1.25); b.scale.z = 0.7; const up = y > 0.17; b.position.set(0, up ? y - 0.2 : y, fr(y) + 0.003); (up ? chest : spine).add(b); }
      const pl = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.36, 0.004), M.stitch); pl.position.set(0.016, 0.14, fr(0.34) + 0.001); chest.add(pl); pl.visible = false;
      for (const sx of [-1, 1]) { const pts = []; for (let i = 0; i <= 28; i++) { const a = i / 28, y = 0.555 - a * 0.555, x = sx * (0.115 - a * 0.25), R = torsoR(y) + 0.036, q = Math.min(0.97, Math.abs(x) / (R * TORSO_SX)); pts.push([x, y, Math.sqrt(1 - q * q) * R * TORSO_SZ + 0.003 + (sx > 0 ? 0.004 : 0)]); }
        const w = 0.021, pos = [], ix = []; pts.forEach(([x, y, z], i) => { pos.push(x - w * 0.92, y - sx * w * 0.42 - 0.2, z, x + w * 0.92, y + sx * w * 0.42 - 0.2, z); if (i) { const b = i * 2; ix.push(b - 2, b, b - 1, b - 1, b, b + 1); } });
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(pos.flatMap((v, i) => i % 3 === 2 ? [] : [v * 4]), 2)); g.setIndex(ix); g.computeVertexNormals(); const bm = white.clone(); bm.side = THREE.DoubleSide; chest.add(new THREE.Mesh(g, bm)); }
      const pt = new THREE.Mesh(new THREE.SphereGeometry(0.024, 20, 12), met); pt.scale.set(0.8, 1.05, 0.25); pt.position.set(-0.006, 0.075, fr(0.275) + 0.014); chest.add(pt);
      const cb = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.1, 0.05), M.leather); cb.position.set(-0.15, -0.09, -0.1); cb.rotation.y = 0.5; spine.add(cb);
      for (const k of ['l', 'r']) { // straight wool trousers over the knee, black shoes
        const kn2 = new THREE.Mesh(new THREE.SphereGeometry(0.0785, 28, 20), M.leatherDark); kn2.scale.set(1, 1.25, 1); j[k + 'Kn'].add(kn2); const t2 = new THREE.Mesh(wrinkle(new THREE.CylinderGeometry(0.079, 0.07, 0.42, 40, 30, true), 0.0035, 5, 30, 4), M.leatherDark); t2.position.y = -0.205; j[k + 'Kn'].add(t2);
        const c = new THREE.Mesh(new THREE.CylinderGeometry(0.0645, 0.0635, 0.045, 32), M.buckskin); c.position.y = -0.19; j[k + 'El'].add(c); for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.005, 10, 8), met); b.position.set((k === 'l' ? 1 : -1) * 0.063, -0.175 - i * 0.014, 0); j[k + 'El'].add(b); } }
    }
    if (MD) medievalBody(MD, M, j, spine, chest, skirt, root, shirt, [hornG, bag, knot, ker, tail, vn, sheath, hilt, strap, hstrap, pouch, yoke, buckle, ...skirt.fringe], fringeM);
  }
  if (outfit === 'archer') {
    const g = torsoShell(-0.3, 0.5, (y) => 0.025 + Math.max(0, -y) * 0.15);
    spine.add(new THREE.Mesh(g, M.cloth));
    spine.add(rim(0.0, 0.03, 0.02, M.leather));
    for (const s of [1, -1]) { const k = s > 0 ? 'l' : 'r'; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.047, 0.14, 24), M.leather); b.position.y = -0.17; j[k + 'El'].add(b); }
  }
  shadowAll(root);

  const human = {
    root, j, armor, skirt, face: SH, setMouth: H.setMouth, setBlink: H.setBlink,
    breathe(b) { upper.scale.set(1 + .008 * b, 1, 1 + .022 * b); for (const o of shirt) o.scale.set(1 + .008 * b, 1, 1 + .022 * b); },
    // pose: { joint: [x,y,z] }, all others reset to rest
    setPose(p = {}) {
      for (const k of ['pelvis', 'spine', 'chest', 'neck', 'head', 'lSh', 'lEl', 'lWr', 'rSh', 'rEl', 'rWr', 'lHip', 'lKn', 'lAn', 'rHip', 'rKn', 'rAn']) {
        const v = p[k] || [0, 0, 0];
        j[k].rotation.set(v[0], v[1], v[2], 'YXZ');
      }
      j.pelvis.position.y = 0.95 + (p.drop || 0);
    },
  };
  human.setPose({});
  H.setMouth(0);
  return human;
}

// ---------- 12th-century people (True Story #3 William Marshal; Scout 24/12/2026) ----------
// opts.medieval = { mail, head: 'coif'|'helm'|'crown'|'hair', surcoat: [dexter, sinister] | colour, lion: colour,
//                   tunic, hose, long: 'knee'|'ankle', cloak: colour, child }
function mailMat(M, k) {   // chain mail with its own (finer) ring repeat
  const m = M.chainmail.clone(); m.map = M._cmTex.color.clone(); m.bumpMap = M._cmTex.bump.clone(); m.metalnessMap = m.bumpMap;
  for (const t of [m.map, m.bumpMap]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(14 * k, 9 * k); t.needsUpdate = true; }
  m.color = new THREE.Color(0x76787e); m.metalness = .3; m.roughness = .55; m.userData.zfig = true; return m;
}
function setRepeat(m, x, y, up) { for (const t of [m.map, m.bumpMap]) if (t) t.repeat.set(x, y); if (up) m.color.multiplyScalar(.62); return m; }   // up: faces the sky (coif, mantle) -> darker so it matches the body mail
function lathe(pts, mat, a = 0) { if (pts[0][1] > pts[pts.length - 1][1]) pts = [...pts].reverse();   // bottom-up profile = normals point outward (look.js rim light needs that)
  const g = new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), 64, a, Math.PI * 2 - 2 * a); const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; return m; }
function wrinkleMesh(m) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(x, z), k = 1 + .045 * Math.max(0, (.12 - y) / .28) * Math.sin(a * 15 + y * 9); p.setX(i, x * k); p.setZ(i, z * k); } m.geometry.computeVertexNormals(); return m; }
function medievalHead(head, MD, M) {
  if (MD.child) head.scale.setScalar(1.42);   // children: bigger head for the body
  if (MD.head === 'coif' || MD.head === 'helm') {   // mail hood: closed over the skull, open from the brows to under the chin
    const cm = setRepeat(mailMat(M, 1), 12, 5, 1), g = new THREE.Group(); g.position.z = -.012; g.scale.set(1, 1, 1.18); head.add(g);
    g.add(lathe([[0, .226], [.05, .22], [.084, .203], [.1, .175], [.107, .14], [.108, .128]], cm));
    g.add(lathe([[.108, .13], [.104, .09], [.097, .05], [.09, .012], [.086, -.03]], setRepeat(mailMat(M, 1), 10, 3), .56));
    g.add(lathe([[.086, -.03], [.088, -.06], [.096, -.1]], setRepeat(mailMat(M, 1), 10, 1, 1)));   // closed under the chin
    const edge = new THREE.MeshStandardMaterial({ color: '#5a5c60', metalness: .8, roughness: .45 }); edge.userData.zfig = true;
    for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[.108, .13], [.104, .09], [.097, .05], [.09, .012], [.086, -.03]].map(([r, y]) => new THREE.Vector3(s * r * Math.sin(.56), y, r * Math.cos(.56))));
      const t = new THREE.Mesh(new THREE.TubeGeometry(c, 30, .003, 6), edge); g.add(t); }
    const ch = new THREE.Mesh(new THREE.TorusGeometry(.086, .003, 6, 40, 2 * .56), edge); ch.rotation.set(Math.PI / 2, 0, Math.PI / 2 - .56); ch.position.y = -.03; g.add(ch);
    const br = new THREE.Mesh(new THREE.TorusGeometry(.108, .003, 6, 40, 2 * .56), edge); br.rotation.set(Math.PI / 2, 0, Math.PI / 2 - .56); br.position.y = .13; g.add(br);
  }
  if (MD.head === 'helm') {   // conical nasal helmet over the coif
    const st = M.steel.clone(), g = new THREE.Group(); st.color = new THREE.Color(0xb0b4ba); st.roughness = .5; st.metalness = .75; g.position.z = -.012; g.scale.set(1, 1, 1.18); head.add(g);
    g.add(lathe([[.117, .132], [.116, .16], [.106, .195], [.084, .228], [.05, .255], [.015, .27], [0, .272]], st));
    const band = new THREE.Mesh(new THREE.TorusGeometry(.118, .006, 8, 56), M.steelDark); band.rotation.x = Math.PI / 2; band.position.y = .138; g.add(band);
    const ridge = new THREE.Mesh(new THREE.TorusGeometry(.12, .0035, 6, 40, Math.PI * .62), M.steelDark); ridge.rotation.set(0, Math.PI / 2, Math.PI * .19); ridge.position.y = .135; g.add(ridge);
    const nasal = new THREE.Mesh(new THREE.BoxGeometry(.02, .085, .007), st); nasal.position.set(0, .1, .116); nasal.rotation.x = .12; nasal.scale.z = 1 / 1.18; g.add(nasal);
  }
  if (MD.veil) {   // linen veil over the hair, down to the shoulders (12th-century lady)
    const vm = M.cloth.clone(); vm.color = new THREE.Color(MD.veil === true ? '#d9d0bd' : MD.veil); vm.side = THREE.DoubleSide; vm.userData.zfig = true; const g = new THREE.Group(); g.position.z = -.014; g.scale.set(1, 1, 1.2); head.add(g);
    g.add(lathe([[0, .243], [.05, .237], [.09, .217], [.111, .186], [.119, .15]], vm)); g.add(wrinkleMesh(lathe([[.119, .152], [.12, .1], [.118, .05], [.121, 0], [.136, -.05], [.168, -.1], [.19, -.16]], vm, .74)));
  }
  if (MD.head === 'crown') {   // gold circlet with small leaves
    const gold = M.brass.clone(); gold.color = new THREE.Color('#dcaa3c'); gold.metalness = .4; gold.roughness = .32; gold.userData.zfig = true; const g = new THREE.Group(), q = MD.veil ? 1.32 : 1.13; g.position.set(0, MD.veil ? .176 : .17, -.012); g.scale.set(q, 1.25, q); g.rotation.x = -.08; head.add(g);
    const c = new THREE.Mesh(new THREE.CylinderGeometry(.094, .092, .022, 48, 1, true), gold); c.scale.z = 1.17; c.material = gold.clone(); c.material.side = THREE.DoubleSide; g.add(c);
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, f = new THREE.Mesh(new THREE.ConeGeometry(.01, .016, 3), gold); f.scale.z = .5; f.position.set(Math.sin(a) * .094, .024, Math.cos(a) * .094 * 1.17); g.add(f); }
    for (let i = 0; i < 4; i++) { const a = (i / 4 + .125) * Math.PI * 2, gem = new THREE.Mesh(new THREE.SphereGeometry(.007, 10, 8), new THREE.MeshStandardMaterial({ color: i % 2 ? '#2a5ad0' : '#c02a2a', roughness: .2 })); gem.position.set(Math.sin(a) * .097, 0, Math.cos(a) * .097 * 1.17); g.add(gem); }
  }
}
function heraldry(MD, lion) {   // per pale (dexter = wearer's right = -x = left half of the texture), optional red lion rampant facing dexter
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d'), [d, s] = Array.isArray(MD.surcoat) ? MD.surcoat : [MD.surcoat, MD.surcoat];
  x.fillStyle = d; x.fillRect(0, 0, 512, 512); x.fillStyle = s; x.fillRect(512, 0, 512, 512);
  for (let i = 0; i < 4000; i++) { x.fillStyle = `rgba(0,0,0,${Math.random() * .05})`; x.fillRect(Math.random() * 1024, Math.random() * 512, 2, 6); }   // weave
  if (lion) { x.save(); x.translate(512, 290); x.scale(.62 * 1.25, 1.25); const red = MD.lion || '#b3261e'; x.fillStyle = x.strokeStyle = red; x.lineCap = x.lineJoin = 'round';   // canvas x is stretched ~1.6x on the body
    const P = pts => { x.beginPath(); x.moveTo(...pts[0]); for (const p of pts.slice(1)) x.lineTo(...p); x.closePath(); x.fill(); };
    const S = (w, a, b, c) => { x.lineWidth = w; x.beginPath(); x.moveTo(...a); x.quadraticCurveTo(...b, ...c); x.stroke(); };
    P([[-28, -55], [10, -62], [38, -20], [42, 35], [20, 55], [-8, 45], [-14, 5], [-34, -25]]);                          // body, upright
    const mane = []; for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2, r = i % 2 ? 30 : 40; mane.push([-30 + Math.cos(a) * r, -80 + Math.sin(a) * r]); } P(mane);   // ragged mane
    P([[-52, -92], [-92, -88], [-94, -74], [-60, -68]]); P([[-84, -70], [-96, -56], [-70, -64]]);                       // muzzle + open jaw, facing dexter
    x.fillStyle = '#f3e2a8'; x.beginPath(); x.arc(-44, -88, 4, 0, 7); x.fill(); x.fillStyle = red;                      // eye
    S(16, [-20, -45], [-60, -62], [-84, -96]); S(15, [-12, -18], [-58, -26], [-86, -44]);                               // forelegs raised
    for (const [cx, cy, a] of [[-84, -96, -2.2], [-86, -44, -2.8]]) for (let k = -1; k <= 1; k++) S(5, [cx, cy], [cx + Math.cos(a + k * .5) * 10, cy + Math.sin(a + k * .5) * 10], [cx + Math.cos(a + k * .5) * 18, cy + Math.sin(a + k * .5) * 18]);   // claws
    S(18, [22, 40], [-12, 70], [-36, 96]); S(18, [34, 40], [38, 80], [14, 118]); S(10, [-36, 96], [-46, 100], [-56, 98]); S(10, [14, 118], [4, 124], [-8, 122]);   // hind legs + paws
    S(9, [40, 30], [100, 20], [82, -50]); x.lineWidth = 9; x.beginPath(); x.moveTo(82, -50); x.quadraticCurveTo(70, -80, 96, -88); x.stroke(); P([[96, -88], [84, -106], [110, -100], [104, -80]]);   // tail curled up, tuft
    x.restore(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function medievalBody(MD, M, j, spine, chest, skirt, root, shirt, kit, fringeM) {
  for (const o of kit) if (o) o.visible = false; skirt.fringe.length = 0;
  root.traverse(o => { if (o.isMesh && (o.userData.deco || o.material === fringeM || o.material === M.stitch || (o.geometry.type === 'CylinderGeometry' && o.geometry.parameters.height === 0.007))) o.visible = false; });
  if (MD.mail) { const limbMail = setRepeat(mailMat(M, 1), 5, 3); for (const k of ['lSh', 'lEl', 'rSh', 'rEl', 'lHip', 'lKn', 'rHip', 'rKn']) for (const o of j[k].children) if (o.isMesh && o.material === M.buckskin || o.material === M.leatherDark) o.material = limbMail; }   // rings at the same size as on the body
  const longY = MD.long === 'ankle' ? -.86 : MD.long === 'short' ? -.36 : -.5;
  const fab = M.cloth, coat = MD.surcoat ? (() => { const m = fab.clone(); m.color = new THREE.Color('#ffffff'); m.map = heraldry(MD, false); return m; })() : M.buckskin;
  // long skirt (hauberk/tunic/surcoat) that the thighs push out (motion.js drape uses skirt.mesh)
  const off = MD.surcoat ? .046 : .032, lo = wrinkle(torsoShell(longY, .14, y => off + Math.max(0, -y) * (MD.long === 'ankle' ? .17 : .2), { segs: 96, rows: 60 }), .0035, 4, 18, 6, true);
  if (skirt.mesh) skirt.mesh.visible = false; skirt.mesh = new THREE.Mesh(lo, coat); skirt.mesh.frustumCulled = false; spine.add(skirt.mesh); skirt.base = null;
  if (MD.mail && MD.surcoat) {   // mail hem showing below the surcoat? no: the hauberk is shorter. Mail mantle from the coif + sleeveless surcoat on the chest
    const up = torsoShell(.1, .515, .044, { segs: 96, rows: 40 }); up.translate(0, -.2, 0); const um = fab.clone(); um.color = new THREE.Color('#ffffff'); um.map = heraldry(MD, true); const u = new THREE.Mesh(up, um); chest.add(u); shirt.push(u);
  }
  if (MD.head === 'coif' || MD.head === 'helm') { const cm = setRepeat(mailMat(M, 1), 16, 3, 1);
    const m = lathe([[.07, .47], [.082, .43], [.11, .385], [.2, .345], [.25, .315], [.262, .28], [.258, .262]], cm); m.scale.set(1, 1, .72); chest.add(m); }
  // belt over the outer layer, sword on the left hip
  spine.add(rim(-0.02, off + .012, .011, M.leather));
  if (MD.sword) { const sc = new THREE.Group(); sc.position.set(.2, -.08, .02); sc.rotation.set(.25, 0, -.18); spine.add(sc);
    const sh = new THREE.Mesh(new THREE.BoxGeometry(.05, .72, .022), M.leather); sh.position.y = -.38; sc.add(sh);
    const gd = new THREE.Mesh(new THREE.BoxGeometry(.2, .022, .028), M.steelDark); sc.add(gd); const gr = new THREE.Mesh(new THREE.CylinderGeometry(.015, .015, .1, 10), M.leather); gr.position.y = .06; sc.add(gr);
    const pm = new THREE.Mesh(new THREE.SphereGeometry(.026, 14, 10), M.brass); pm.scale.set(1, 1, .55); pm.position.y = .125; sc.add(pm); }
  if (MD.cloak) {   // cloak over the back, fastened at the right shoulder
    const cl = M.cloth.clone(); cl.color = new THREE.Color(MD.cloak); cl.side = THREE.DoubleSide;
    const g = new THREE.LatheGeometry([[.085, .475], [.14, .445], [.215, .392], [.252, .33], [.262, .2], [.25, 0], [.255, -.4], [.27, (MD.long === 'ankle' ? -.95 : -.75)]].map(([r, y]) => new THREE.Vector2(r, y)), 72, Math.PI * .62, Math.PI * .76);
    wrinkle(g, .006, 7, 6, 7, true); const m = new THREE.Mesh(g, cl); m.scale.set(1.12, 1, .78); m.position.z = -.012; m.castShadow = m.receiveShadow = true; chest.add(m);
    const br = new THREE.Mesh(new THREE.SphereGeometry(.018, 16, 12), M.brass); br.scale.z = .5; br.position.set(-.13, .37, .085); chest.add(br); }
}

// Kentucky/Hawken-style flintlock long rifle, built along +z (muzzle) like scene3d PROPS.rifle (metres)
export function makeLongRifle() {
  const M = materials(), g = new THREE.Group();
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.0125, 0.0135, 1.02, 8), M.iron); barrel.rotation.x = Math.PI / 2; barrel.position.set(0, 0.012, 0.36); g.add(barrel);
  const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.004, 12), M.mouth); bore.rotation.x = Math.PI / 2; bore.position.set(0, 0.012, 0.871); g.add(bore);
  const fore = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.026, 0.86), M.wood); fore.position.set(0, -0.006, 0.3); g.add(fore);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.84, 8), M.woodDark); rod.rotation.x = Math.PI / 2; rod.position.set(0, -0.024, 0.34); g.add(rod);
  const nose = new THREE.Mesh(new THREE.BoxGeometry(0.031, 0.027, 0.02), M.brass); nose.position.set(0, -0.006, 0.735); g.add(nose);
  const fs = new THREE.Mesh(new THREE.BoxGeometry(0.002, 0.008, 0.012), M.brass); fs.position.set(0, 0.029, 0.84); g.add(fs);
  const rs = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.007, 0.005), M.iron); rs.position.set(0, 0.027, 0.06); g.add(rs);
  // butt stock: drop at the comb, crescent butt plate
  const sh = new THREE.Shape(); sh.moveTo(0, 0.01); sh.lineTo(-0.16, 0.0); sh.quadraticCurveTo(-0.33, -0.03, -0.42, -0.04); sh.lineTo(-0.43, -0.16); sh.quadraticCurveTo(-0.3, -0.1, -0.16, -0.06); sh.lineTo(0, -0.03); sh.closePath();
  const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.036, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 3, curveSegments: 16 }); sg.translate(0, 0, -0.018); sg.rotateY(-Math.PI / 2);
  const stock = new THREE.Mesh(sg, M.wood); stock.position.set(0, 0, -0.12); g.add(stock);
  const bp = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.13, 0.008), M.brass); bp.position.set(0, -0.098, -0.552); bp.rotation.x = 0.08; g.add(bp);
  const patch = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.05, 0.12), M.brass); patch.position.set(0.026, -0.07, -0.43); g.add(patch);
  // lock: plate, cock with flint, frizzen, pan
  const lock = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.026, 0.12), M.iron); lock.position.set(0.02, 0.0, -0.08); g.add(lock);
  const cock = new THREE.Mesh(new THREE.TorusGeometry(0.014, 0.004, 6, 12, Math.PI * 1.2), M.iron); cock.position.set(0.024, 0.02, -0.11); cock.rotation.y = Math.PI / 2; g.add(cock);
  const flint = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.006, 0.012), M.clothGrey); flint.position.set(0.024, 0.032, -0.098); g.add(flint);
  const friz = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.024, 0.008), M.iron); friz.position.set(0.024, 0.02, -0.07); friz.rotation.x = -0.25; g.add(friz);
  // trigger + brass guard
  const trig = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.022, 0.004), M.iron); trig.position.set(0, -0.042, -0.1); trig.rotation.x = 0.3; g.add(trig);
  const guard = new THREE.Mesh(new THREE.TorusGeometry(0.024, 0.003, 6, 20, Math.PI), M.brass); guard.position.set(0, -0.032, -0.1); guard.rotation.set(Math.PI, Math.PI / 2, 0); g.add(guard);
  shadowAll(g); return g;
}

// blend two pose objects
export function lerpPose(a, b, t) {
  const o = {};
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  for (const k of keys) {
    if (k === 'drop') { o.drop = (a.drop || 0) + ((b.drop || 0) - (a.drop || 0)) * t; continue; }
    const va = a[k] || [0, 0, 0], vb = b[k] || [0, 0, 0];
    o[k] = [0, 1, 2].map(i => va[i] + (vb[i] - va[i]) * t);
  }
  return o;
}

// standalone armor pieces for the stands in the last shot
export function standArmor(kind) {
  const M = materials();
  const g = new THREE.Group();
  let target;
  if (kind === 'plate') {
    const bp = new THREE.Mesh(torsoShell(-0.02, 0.52, (y) => 0.034 + 0.015 * Math.sin(Math.max(0, Math.min(1, (y - 0.02) / 0.45)) * Math.PI), { ridge: 0.022 }), M.steel);
    bp.material = M.steel.clone(); bp.material.side = THREE.DoubleSide;
    g.add(bp); target = bp;
    const r1 = rim(0.52, 0.036, 0.01, M.steel); g.add(r1);
    const r0 = rim(-0.02, 0.034, 0.012, M.steelDark); g.add(r0);
    for (let i = 0; i < 2; i++) {
      const y0 = -0.02 - i * 0.07;
      const f = new THREE.Mesh(torsoShell(y0 - 0.08, y0 + 0.01, 0.05 + i * 0.008, { rows: 6 }), M.steel);
      f.material = M.steel.clone(); f.material.side = THREE.DoubleSide; g.add(f);
      g.add(rim(y0 - 0.08, 0.05 + i * 0.008, 0.006, M.leather));
    }
    for (const s of [1, -1]) {
      const sh = new THREE.Group(); sh.position.set(s * 0.215, 0.46, 0); g.add(sh);
      for (let i = 0; i < 4; i++) {
        const p = new THREE.Mesh(new THREE.SphereGeometry(0.1 + i * 0.005, 40, 10, 0, Math.PI * 2, i * 0.34, 0.5), i % 2 ? M.steelDark : M.steel);
        p.material = p.material.clone(); p.material.side = THREE.DoubleSide;
        p.position.set(s * 0.012, 0, 0); p.scale.set(1.08, 0.95, 1.05); p.rotation.z = -s * 0.42; sh.add(p);
      }
    }
    // rivets
    for (let i = 0; i < 10; i++) {
      const a = (i / 9 - 0.5) * 2.0;
      const r = sph(0.007, M.steelDark, [Math.sin(a) * torsoR(0.5) * TORSO_SX * 1.12, 0.5, Math.cos(a) * torsoR(0.5) * TORSO_SZ * 1.25]);
      g.add(r);
    }
  } else {
    const cm = new THREE.Mesh(torsoShell(-0.26, 0.54, (y) => 0.028 + Math.max(0, (0.0 - y)) * 0.12), M.chainmail);
    cm.material = M.chainmail.clone(); cm.material.side = THREE.DoubleSide;
    g.add(cm); target = cm;
    for (const s of [1, -1]) {
      const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.24, 40, 1, true), cm.material);
      sl.position.set(s * 0.25, 0.36, 0); sl.rotation.z = s * 0.35; g.add(sl);
      g.add(sph(0.085, cm.material, [s * 0.215, 0.46, 0], [1, 0.9, 1]));
    }
  }
  shadowAll(g);
  return { group: g, target };
}
