import * as THREE from 'three';
import { materials } from './materials.js';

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
  const im = new THREE.InstancedMesh(cone, mat, n), q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), nn = new THREE.Vector3(), col = new THREE.Color();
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
  head.add(sph(0.018, M.skin, [0, 0.083, 0.104], [0.85, 2.0, 1.15]));
  head.add(sph(0.019, M.skin, [0, 0.064, 0.111], [1.25, 0.95, 1.1]));
  head.add(sph(0.009, M.skin, [-0.012, 0.064, 0.1], [1, 0.8, 1]));
  head.add(sph(0.009, M.skin, [0.012, 0.064, 0.1], [1, 0.8, 1]));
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
  const hairG = new THREE.SphereGeometry(0.106, 48, 24, 0, Math.PI * 2, 0, 1.45);
  const hair = new THREE.Mesh(hairG, M.hair);
  hair.scale.set(0.9, 1.1, 1.02); hair.position.set(0, 0.103, -0.006); hair.rotation.x = -0.42;
  if (hairStyle !== 'bald') head.add(hair);
  if (hairStyle === 'quiff') { const quiff = sph(0.07, M.hair, [0.01, 0.19, 0.035], [1.1, 0.55, 0.9]); quiff.rotation.z = -0.2; head.add(quiff); }
  if (hairStyle === 'long') { const back = sph(0.1, M.hair, [0, 0.07, -0.03], [0.95, 1.15, 0.9]); head.add(back); }
  if (hairStyle !== 'bald') { for (const s of [-1, 1]) head.add(sph(0.02, M.hair, [s * 0.083, 0.118, -0.002], [0.32, 1.3, 0.9]));
    const hs = strands(hair, M.hair, {n: hairStyle === 'messy' || hairStyle === 'long' ? 2200 : 900, len: hairStyle === 'long' ? [0.008, 0.02] : [0.003, 0.009], rad: 0.003, droop: hairStyle === 'long' ? 1.2 : 0.5, seed: 21, comb: [0, 0, -0.4]}); hs && head.add(hs); }
  // beard: goatee (original) / full / stubble / none
  if (beard === 'goatee') jaw.add(sph(0.02, M.beard, [0, -0.055, 0.088], [1.0, 1.1, 0.45]));
  if (beard === 'full') {
    const bG = new THREE.SphereGeometry(0.074, 40, 20, -0.35, Math.PI + 0.7, Math.PI * 0.42, Math.PI * 0.5);
    const bm = new THREE.Mesh(bG, M.beard); bm.scale.set(1.2, 1.08, 1.18); bm.position.set(0, -0.016, 0.026); jaw.add(bm);
    const bs = strands(bm, M.beard, {n: 3500, len: [0.003, 0.009], rad: 0.003, droop: 1.6, seed: 33}); bs && jaw.add(bs);
    for (const s of [-1, 1]) { const sb = sph(0.026, M.beard, [s * 0.07, 0.06, 0.03], [0.45, 1.25, 0.8]); head.add(sb); const ss = strands(sb, M.beard, {n: 500, len: [0.003, 0.007], rad: 0.003, droop: 1.2, seed: 40 + s}); ss && head.add(ss); }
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
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.118, 40, 20, 0, Math.PI * 2, 0, 1.5), M.fur); cap.scale.set(0.95, 1.05, 1.02); cap.position.set(0, 0.125, -0.008); head.add(cap);
    const fs = strands(cap, M.fur, {n: 5000, len: [0.003, 0.008], rad: 0.0035, droop: 1.3, seed: 77, comb: [0, 0, -0.5]}); fs && head.add(fs);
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
    for (const s of [-1, 1]) parts['lid' + s].rotation.x = 0.25 + v * 0.9;
  }
  return { head, jaw, setMouth };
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
export function makeHuman(outfit = 'plate', opts = {}) {
  // per-character colours: clone the shared materials that change
  const M = Object.assign({}, materials());
  const tint = (k, c) => { if (c == null) return; M[k] = M[k].clone(); M[k].color = new THREE.Color(c); };
  tint('skin', opts.skin); tint('hair', opts.hair); tint('beard', opts.beard ?? opts.hair); tint('fur', opts.fur); tint('felt', opts.felt);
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
  const H = buildHead(M, { helmet: knight, hood: outfit === 'archer', beard: opts.beardStyle || 'goatee', hairStyle: opts.hairStyle || 'quiff', hat: opts.hat || 'none', age: opts.age || 0, brow: opts.brow ?? 0.12 });
  H.head.position.y = 0.085; neck.add(H.head);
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
    wr.add(fist(M, handMat, s));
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

  const armor = {};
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
    const lo = torsoShell(-0.3, 0.2, (y) => 0.018 + Math.max(0, -y) * 0.12, { ridge: 0.004 }); spine.add(new THREE.Mesh(lo, M.buckskin));
    const upG = torsoShell(0.18, 0.5, 0.018); upG.translate(0, -0.2, 0); chest.add(new THREE.Mesh(upG, M.buckskin));
    const fringeM = M.buckskin.clone(); fringeM.color.multiplyScalar(0.85);
    for (let i = 0; i < 26; i++) {   // fringe hem
      const a = (i / 26) * Math.PI * 2, rr = torsoR(-0.3) + 0.018 + 0.036;
      const f = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.06, 0.003), fringeM);
      f.position.set(Math.sin(a) * rr * TORSO_SX, -0.33, Math.cos(a) * rr * TORSO_SZ); f.rotation.y = a; spine.add(f);
    }
    for (let i = 0; i < 18; i++) {   // fringe across the chest yoke
      const x = -0.15 + i * 0.0176, y = 0.4 - Math.abs(x) * 0.25;
      const f = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.045, 0.003), fringeM); f.position.set(x, y - 0.2 - 0.02, torsoR(y) * TORSO_SZ + 0.022); chest.add(f);
    }
    const yoke = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.004, 4, 30, Math.PI * 0.9), M.leather); yoke.position.set(0, 0.24, 0.1); yoke.rotation.set(0.35, 0, Math.PI * 1.05); chest.add(yoke);
    for (const s of [1, -1]) {   // sleeve fringe + seam
      const k = s > 0 ? 'l' : 'r';
      for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.04, 0.008), fringeM); f.position.set(s * 0.058, -0.03 - i * 0.025, 0); f.rotation.z = s * 0.4; j[k + 'Sh'].add(f); }
      for (let i = 0; i < 7; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.035, 0.008), fringeM); f.position.set(s * 0.05, -0.03 - i * 0.025, 0); f.rotation.z = s * 0.4; j[k + 'El'].add(f); }
      const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.03, 24), M.leather); cuff.position.y = -0.24; j[k + 'El'].add(cuff);
      // loose sleeves and leggings with cloth folds, so limbs are not bare tubes
      const tube = (par, r0, r1, len, y, mat, folds) => { const tb = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, len, 28, 1, true), mat); tb.material = mat; tb.position.y = y; par.add(tb);
        const dk = mat.clone(); dk.color.multiplyScalar(.9); for (let f = 0; f < folds; f++) { const fy = y + len / 2 - (f + .7) * len / (folds + .4); const rr = r0 + (r1 - r0) * ((y + len / 2 - fy) / len); const tr = new THREE.Mesh(new THREE.TorusGeometry(rr - .001, .0032, 6, 24), dk); tr.scale.set(1, 1, .7); tr.rotation.set(Math.PI / 2 + (f % 2 ? .25 : -.2), 0, 0); tr.position.y = fy; par.add(tr); } };
      tube(j[k + 'Sh'], 0.066, 0.06, 0.25, -0.13, M.buckskin, 3); tube(j[k + 'El'], 0.058, 0.052, 0.2, -0.11, M.buckskin, 3);
      tube(j[k + 'Hip'], 0.09, 0.075, 0.36, -0.19, M.leatherDark, 3); tube(j[k + 'Kn'], 0.07, 0.06, 0.36, -0.2, M.leatherDark, 3);
      const gart = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.006, 6, 20), M.leather); gart.rotation.x = Math.PI / 2; gart.position.y = -0.05; j[k + 'Kn'].add(gart);
      for (let i = 0; i < 6; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.05, 0.008), fringeM); f.position.set(s * 0.075, -0.06 - i * 0.045, 0); j[k + 'Hip'].add(f); }   // legging fringe
      const moc = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.05, 0.06, 20), M.leather); moc.position.y = 0.01; j[k + 'An'].add(moc);
    }
    spine.add(rim(-0.02, 0.03, 0.012, M.leather));   // belt
    const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.03, 0.008), M.rivet); buckle.position.set(0, -0.02, torsoR(-0.02) * TORSO_SZ + 0.045); spine.add(buckle);
    const sheath = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.14, 0.018), M.leather); sheath.position.set(-0.13, -0.09, 0.09); sheath.rotation.z = 0.2; spine.add(sheath);
    const hilt = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.01, 0.06, 10), M.woodDark); hilt.position.set(-0.115, 0.005, 0.09); hilt.rotation.z = 0.2; spine.add(hilt);
    const strap = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.008, 6, 40, Math.PI * 0.75), M.leather); strap.position.set(0, 0.12, 0.0); strap.rotation.set(0, 0.0, -0.75); strap.scale.z = 0.62; chest.add(strap);
    const pouch = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.08, 0.03), M.leather); pouch.position.set(0.17, -0.06, 0.06); spine.add(pouch);
  }
  if (outfit === 'archer') {
    const g = torsoShell(-0.3, 0.5, (y) => 0.025 + Math.max(0, -y) * 0.15);
    spine.add(new THREE.Mesh(g, M.cloth));
    spine.add(rim(0.0, 0.03, 0.02, M.leather));
    for (const s of [1, -1]) { const k = s > 0 ? 'l' : 'r'; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.047, 0.14, 24), M.leather); b.position.y = -0.17; j[k + 'El'].add(b); }
  }
  shadowAll(root);

  const human = {
    root, j, armor, setMouth: H.setMouth,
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
