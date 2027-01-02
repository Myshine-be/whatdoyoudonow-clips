// Natural motion for the detailed figures (`_z` kinds). Everything is a pure function of t, so stills and
// partial renders match a full render. Units are figure units (the root is scaled, normally 1.3).
//  - feet are planted with leg IK: walk phase comes from the distance travelled, so feet do not slide
//  - standing: breathing, weight shift, small head movement, blinking
//  - rifle: held with BOTH hands (arm IK); `aim` puts the butt in the shoulder and the cheek on the stock
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a, b) => Math.min(b, Math.max(a, x));
const sm = x => { x = cl(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10); }, mix = (a, b, k) => a + (b - a) * k;
const THIGH = .44, SHIN = .45, UP = .30, FORE = .335, ANK = .066, HIPY = -.06, HIPX = .095;
export const STAND = new Set(['idle', 'look', 'look_down', 'aim', 'carry_rifle', 'point', 'wave', 'scream', 'raise', 'stop', 'guard', 'hold_hands', 'flashlight']);
export const GAIT = new Set(['walk', 'run', 'limp', 'sneak']);

// ankle target (x, y, z) in root space -> hip, knee, ankle; pitch = foot pitch (+ = toes down), out = toe-out
function leg(j, k, x, y, z, pitch = 0, out = 0, splay = 0) {   // splay: knee swings outward around the hip-ankle line
  const s = k === 'l' ? 1 : -1, P = j.pelvis; P.updateMatrix();
  const hipW = V(s * HIPX, HIPY, 0).applyMatrix4(P.matrix), d = V(x, y, z).sub(hipW).applyQuaternion(P.quaternion.clone().invert());
  const L = cl(d.length(), .3, THIGH + SHIN - .003), roll = Math.atan2(d.x, -d.y), dn = Math.hypot(d.x, d.y);
  const a = Math.acos(cl((THIGH * THIGH + L * L - SHIN * SHIN) / (2 * THIGH * L), -1, 1)), kn = Math.PI - Math.acos(cl((THIGH * THIGH + SHIN * SHIN - L * L) / (2 * THIGH * SHIN), -1, 1));
  const th = -(Math.atan2(d.z, dn) + a);
  j[k + 'Hip'].rotation.set(th, 0, roll, 'ZXY'); j[k + 'Kn'].rotation.set(kn, 0, 0);
  j[k + 'An'].rotation.set(-(th + kn) - P.rotation.x + pitch, s * out, -roll - P.rotation.z, 'YXZ');
  if (splay) j[k + 'Hip'].quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(d.normalize(), s * splay));
}
const WR = .27, PALM = V(0, -.066, .021);
const hand = (j, k, pose) => { const f = j[k + 'Wr'].userData.hand; f && f(pose); };
// wrist to a chest-space point with elbow pole; returns the forearm direction (chest space)
function reach(j, k, T, pole) {
  const sh = j[k + 'Sh'], d = T.clone().sub(sh.position), L = cl(d.length(), .1, UP + WR - .003); d.normalize(); const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize();
  const ca = cl((UP * UP + L * L - WR * WR) / (2 * UP * L), -1, 1), u = d.clone().multiplyScalar(ca).addScaledVector(p, Math.sqrt(1 - ca * ca)).normalize(), f = d.clone().multiplyScalar(L).addScaledVector(u, -UP).normalize();
  const y = u.clone().negate(), z = f.clone().addScaledVector(u, -f.dot(u)).normalize(), x = y.clone().cross(z);
  sh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); j[k + 'El'].rotation.set(-Math.acos(cl(u.dot(f), -1, 1)), 0, 0); return f;
}
const basis = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
// place the hand: obj = world point that lies in the palm, q(forearm) -> hand orientation in chest space
function place(j, k, obj, orient, pole, off = PALM) {
  const T = j.chest.worldToLocal(obj.clone()), o = off.clone(); let W = T.clone().add(V(0, .05, -.03)), q, f;
  for (let i = 0; i < 4; i++) { f = reach(j, k, W, pole); q = orient(f); W = T.clone().sub(o.clone().applyQuaternion(q)); }
  reach(j, k, W, pole); const e = j[k + 'Sh'].quaternion.clone().multiply(j[k + 'El'].quaternion); j[k + 'Wr'].quaternion.copy(e.invert().multiply(q));
}
// close the fingers around a bar (world direction ax pointing to the thumb side)
function grip(j, k, obj, ax, pole, pose = 'grip') {
  const A = ax.clone().transformDirection(j.chest.matrixWorld.clone().invert()), sx = k === 'r' ? -1 : 1;
  place(j, k, obj, f => { const x = A.clone().multiplyScalar(sx), y = f.clone().addScaledVector(A, -f.dot(A)).normalize().negate(); return basis(x, y, x.clone().cross(y)); }, pole); hand(j, k, pose);
}
// flat hand on a surface: fingers to dir, palm to nrm (root directions)
function flat(j, k, obj, dir, nrm, pole, pose = 'flat') {
  const inv = j.chest.matrixWorld.clone().invert(), m = j.root.matrixWorld, D = dir.clone().transformDirection(m).transformDirection(inv), N = nrm.clone().transformDirection(m).transformDirection(inv);
  place(j, k, obj, () => { const y = D.clone().negate(), z = N.clone().addScaledVector(y, -N.dot(y)).normalize(); return basis(y.clone().cross(z), y, z); }, pole, V(0, -.05, .012)); hand(j, k, pose);
}
const JN = ['spine', 'chest', 'neck', 'head', 'lSh', 'lEl', 'lWr', 'rSh', 'rEl', 'rWr', 'lHip', 'lKn', 'lAn', 'rHip', 'rKn', 'rAn', 'pelvis'];
const grab = j => ({ p: j.pelvis.position.clone(), q: JN.map(n => j[n].quaternion.clone()) }), blend = (j, a, b, k) => { j.pelvis.position.lerpVectors(a.p, b.p, k); JN.forEach((n, i) => j[n].quaternion.slerpQuaternions(a.q[i], b.q[i], k)); };
const DOWN = V(0, -1, 0), FWD = V(0, 0, 1);

function liePose(h, T, br, X) {   // on the back, head to -z; hurt: one knee up, a hand pressed on the ribs, heavy breathing
  const j = h.j, flatOut = X.act === 'carried', c = X.c || {};
  j.pelvis.position.set(0, .128, -.25); j.pelvis.rotation.set(-Math.PI / 2, 0, 0, 'XYZ'); j.chest.rotation.set(-.03 + .03 * br, 0, .03 * Math.sin(T * .4), 'YXZ');
  j.neck.rotation.set((flatOut ? .22 : .12) + .015 * br, .28 * Math.sin(T * .33 + 1) + (c.turn || 0), .1 * Math.sin(T * .27), 'YXZ');
  leg(j, 'r', -.13, .075, .685, -1.25, .35); flatOut ? leg(j, 'l', .12, .075, .68, -1.3, .3) : leg(j, 'l', .15, .07, .34 + .012 * Math.sin(T * .7), 0, .15);
  h.root.updateWorldMatrix(true, true); const W = (x, y, z) => h.root.localToWorld(V(x, y, z));
  flat(j, 'l', W(.05, .262 + .008 * br, -.52), V(-.85, -.1, -.45), DOWN, V(.8, -.2, .3), 'relax');
  flatOut ? flat(j, 'r', W(-.06, .262 + .008 * br, -.42), V(.9, -.1, -.3), DOWN, V(-.8, -.2, .3), 'relax') : flat(j, 'r', W(-.45, .03, -.33), V(-.35, 0, .93), DOWN, V(-.9, 0, .2), 'claw');
}
function prone(h, T, br) {
  const j = h.j; j.pelvis.position.set(0, .125, .2); j.pelvis.rotation.set(Math.PI / 2, 0, 0, 'XYZ'); j.chest.rotation.set(-.08 + .02 * br, 0, .05, 'YXZ'); j.neck.rotation.set(-.12, 1.05, 0, 'YXZ');
  leg(j, 'r', -.12, .05, -.62, 1.35, .2); leg(j, 'l', .2, .05, -.5, 1.3, .3, 1.2); h.root.updateWorldMatrix(true, true); const W = (x, y, z) => h.root.localToWorld(V(x, y, z));
  flat(j, 'r', W(-.3, .028, 1.08), V(.3, 0, .95), DOWN, V(-1, 0, 0), 'claw'); flat(j, 'l', W(.36, .028, .62), V(-.3, 0, .95), DOWN, V(1, -.2, 0), 'claw');
}
// belly crawl: the hands dig in and stay put while the body is dragged past them; the wounded right leg just trails
function crawlPose(h, T, br, X) {
  const j = h.j, stride = .52, ph = (X.dist == null ? X.t * .32 : X.dist / X.scale) / stride + X.seed * .37, w = ph * Math.PI * 2, st = .66;
  j.pelvis.position.set(.018 * Math.sin(w), .148 + .008 * Math.sin(2 * w), 0); j.pelvis.rotation.set(Math.PI / 2 - .03, .1 * Math.sin(w), .11 * Math.sin(w), 'XYZ');
  j.chest.rotation.set(-.36 + .03 * Math.sin(2 * w + .5) + .015 * br, -.12 * Math.sin(w), .14 * Math.sin(w), 'YXZ'); j.neck.rotation.set(-.62 + .16 * Math.sin(w * 1 + .8) * .6, .12 * Math.sin(w * .5), -.06 * Math.sin(w), 'YXZ');
  leg(j, 'r', -.13 + .02 * Math.sin(w), .052, -.86, 1.38, .15);
  const lq = ((ph + .15) % 1 + 1) % 1, lz = lq < .55 ? mix(-.52, -.52 - stride * .55 * .95, lq / .55) : mix(-.8, -.52, sm((lq - .55) / .45)); leg(j, 'l', .24, .055 + (lq > .55 ? .03 * Math.sin(Math.PI * (lq - .55) / .45) : 0), lz, 1.2, .45, 1.35);
  h.root.updateWorldMatrix(true, true); const W = (x, y, z) => h.root.localToWorld(V(x, y, z));
  for (const [k, off, s] of [['r', 0, -1], ['l', .5, 1]]) { const q = ((ph + off) % 1 + 1) % 1, z0 = .92, z1 = z0 - stride * st; let z, y = .026, x = .24; if (q < st) z = mix(z0, z1, q / st); else { const v = (q - st) / (1 - st); z = mix(z1, z0, sm(v)); y += .1 * Math.sin(Math.PI * v); x += .07 * Math.sin(Math.PI * v); }
    flat(j, k, W(s * x, y, z), V(-s * .18, q > st ? -.25 : 0, 1), DOWN, V(s * 1, -.25, -.35), 'claw'); }
}
// on hands and knees like a dog (comedy, 2/1/2027): act 'crawl' with c.dog = { up: look up more (rad), turn, low: 0..1 chest down, bark: [t, t, ...], wag: 1, walk: 1, sit: 1 }
function dogPose(h, T, br, X) {
  const j = h.j, D = X.c.dog === true ? {} : X.c.dog, lo = D.low || 0, t = X.t; let b = 0; for (const q of D.bark || []) { const u = (t - q) / .32; if (u > 0 && u < 1) b = Math.max(b, Math.sin(Math.PI * u) ** 1.5); }
  const wg = D.wag ? .16 * Math.sin(t * 13) : 0, w = (D.walk || 0) * t * 6.5, P = Math.PI / 2 - .10 + .16 * lo; j.pelvis.position.set(.25 * wg, .505, -.02 * b); j.pelvis.rotation.set(P, wg * .6, wg, 'XYZ');
  j.chest.rotation.set(-.10 + .14 * lo + .02 * br - .10 * b, -wg * .5, -wg * .6, 'YXZ'); j.neck.rotation.set(-.62 - .5 * (D.up || 0) - .22 * b, .5 * (D.turn || 0), D.tilt ? .5 * D.tilt : 0, 'YXZ'); j.head.rotation.set(-.55 - .5 * (D.up || 0) - .16 * b, .5 * (D.turn || 0), D.tilt ? .5 * D.tilt : 0, 'YXZ');
  for (const [k, s] of [['r', -1], ['l', 1]]) { const q = .16 * Math.sin(w + (s > 0 ? Math.PI : 0)) * (D.walk ? 1 : 0); j[k + 'Hip'].rotation.set(-P + q, 0, s * .07 - wg); j[k + 'Kn'].rotation.set(1.50, 0, 0); j[k + 'An'].rotation.set(1.05, 0, 0); }
  h.root.updateWorldMatrix(true, true); for (const [k, s] of [['r', -1], ['l', 1]]) { const q = D.walk ? Math.sin(w + (s > 0 ? 0 : Math.PI)) : 0; flat(j, k, h.root.localToWorld(V(s * (.17 + .05 * lo), .028 + .05 * Math.max(0, q), .53 + .06 * q + .10 * lo)), V(-s * .12, 0, 1), DOWN, V(s * .7, -.1, -.7), 'flat'); }
}
function crouchPose(h, T, br) {
  const j = h.j; j.pelvis.position.set(.012 * Math.sin(T * .6), .44 + .004 * br, -.1); j.pelvis.rotation.set(.25, 0, 0, 'YXZ'); j.chest.rotation.set(.3 + .012 * br, .06 * Math.sin(T * .4), 0, 'YXZ'); j.neck.rotation.set(-.12 + .03 * Math.sin(T * .9), .1 * Math.sin(T * .5), 0, 'YXZ');
  leg(j, 'l', .15, ANK, .2, 0, .25); leg(j, 'r', -.14, ANK + .05, -.32, .85, .1, .15); h.root.updateWorldMatrix(true, true);
  flat(j, 'l', j.lKn.localToWorld(V(-.01, .05, .085)), V(-.3, -.3, .9), DOWN, V(1, -.4, -.3), 'relax'); flat(j, 'r', h.root.localToWorld(V(-.2, .42, .3)), V(.2, -.6, .75), DOWN, V(-1, -.3, -.4), 'relax');
}
// palm to a world point; pole = elbow direction in chest space
function arm(j, k, world, pole) {
  const sh = j[k + 'Sh'], T = j.chest.worldToLocal(world.clone()), S = sh.position.clone(), d = T.clone().sub(S), L = cl(d.length(), .12, UP + FORE - .004);
  d.normalize(); const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize();
  const ca = cl((UP * UP + L * L - FORE * FORE) / (2 * UP * L), -1, 1), u = d.clone().multiplyScalar(ca).addScaledVector(p, Math.sqrt(1 - ca * ca)).normalize();
  const f = d.clone().multiplyScalar(L).addScaledVector(u, -UP).normalize(), y = u.clone().negate(), z = f.clone().addScaledVector(u, -f.dot(u)).normalize(), x = y.clone().cross(z);
  sh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); j[k + 'El'].rotation.set(-Math.acos(cl(u.dot(f), -1, 1)), 0, 0);
}
function gaitPose(j, act, ph, stride, t) {   // ph in cycles, stride in figure units
  const run = act === 'run', limp = act === 'limp', sneak = act === 'sneak', st = run ? .36 : .62, w = ph * Math.PI * 2, A = cl(stride / 1.2, .3, 1.15);
  // walking = vaulting over a straight leg: highest mid-stance, lowest when both feet are down
  const low = .868 - Math.sqrt(.884 * .884 - Math.pow(stride * st / 2 * .92, 2)), bob = run ? .045 * Math.cos(2 * w + .9) : -Math.max(.006, low) * (.5 + .5 * Math.cos(2 * w - .5));
  j.pelvis.position.set((run ? .012 : .024) * Math.sin(w + .5), (run ? .95 + .06 - .075 : ANK - HIPY + .868) - (sneak ? .16 : 0) + bob + (limp ? -.03 * Math.max(0, Math.sin(w)) : 0), 0);
  j.pelvis.rotation.set(run ? .1 : .03, -.13 * A * Math.cos(w), .035 * A * Math.sin(w + .4) + (limp ? .05 * Math.sin(w) : 0), 'YXZ');
  for (const [k, off, s] of [['r', 0, -1], ['l', .5, 1]]) {
    const q = ((ph + off) % 1 + 1) % 1, half = stride * st / 2; let z, y = ANK, pitch = 0;
    if (q < st) { const v = q / st; z = mix(half * .92, -half * 1.08, v); const e = sm((v - .62) / .38); y += e * (run ? .12 : .085) * A; pitch = e * .62 * A - (1 - sm(v / .16)) * (run ? .05 : .28) * A; }
    else { const v = (q - st) / (1 - st), e = sm(v), lf = Math.sin(Math.PI * Math.pow(v, .8)); z = mix(-half * 1.08, half * .92, e);
      y += mix((run ? .12 : .085) * A, 0, sm(v / .8)) + lf * (run ? .24 : limp && k === 'l' ? .015 : .075) * A; pitch = mix(.62, -.28, sm(v * 1.15)) * A * (run ? .8 : 1); }
    leg(j, k, s * (run ? .055 : .08), y, z, pitch, .1);
  }
  const c = Math.cos(w), cL = Math.cos(w - .5), amp = run ? .75 : .42 * A;   // right foot forward at w=0 -> right arm back; elbow follows a bit later
  j.chest.rotation.set((run ? .2 : sneak ? .42 : limp ? .2 : .05) + .015 * Math.cos(2 * w), .24 * A * c, -.02 * Math.sin(w + .4), 'YXZ');
  j.neck.rotation.set(-(run ? .22 : sneak ? .3 : .05), -.1 * A * c + .04 * Math.sin(t * .7), 0, 'YXZ');
  for (const [k, sg, s] of [['r', 1, -1], ['l', -1, 1]]) {
    j[k + 'Sh'].rotation.set(sg * amp * c + (run ? .15 : .04), 0, s * (run ? .2 : .13), 'YXZ');
    j[k + 'El'].rotation.set(run ? -1.45 + sg * .25 * cL : -.32 + sg * .2 * cL * A, 0, 0); j[k + 'Wr'].rotation.set(sg * .12 * cL, -s * 1.25, 0, 'YXZ');
  }
}
// one knee down (the right one), the other foot flat; the head stays up unless c.bow
function kneelPose(h, T, br, c) {
  const j = h.j; j.pelvis.position.set(0, .56 + .003 * br, -.02); j.pelvis.rotation.set(.04, 0, 0, 'YXZ'); j.chest.rotation.set((c.bow ? .3 : .1) + .012 * br, .03 * Math.sin(T * .4), 0, 'YXZ'); j.neck.rotation.set((c.bow ? .35 : -.18) + .02 * Math.sin(T * .7), .05 * Math.sin(T * .5), 0, 'YXZ');
  leg(j, 'l', .14, ANK, .36, 0, .2); leg(j, 'r', -.13, .1, -.47, 1.25, .05); h.root.updateWorldMatrix(true, true);
  flat(j, 'l', j.lKn.localToWorld(V(-.01, .05, .085)), V(-.35, -.2, .9), DOWN, V(1, -.4, -.3), 'relax'); flat(j, 'r', h.root.localToWorld(V(-.12, .62, .26)), V(.4, -.3, .85), DOWN, V(-1, -.3, -.4), 'relax');
}
// in the saddle: X.ride = {seat, feet: [right, left], rein (world points), pitch, ph, run}
function ridePose(h, T, br, X) {
  const j = h.j, R = X.ride, S = h.root.worldToLocal(R.seat.clone()), w = R.ph * Math.PI * 2, run = R.run, k = R.gait ? 1 : 0;
  j.pelvis.position.copy(S).add(V(0, .085 + (run ? .035 * Math.sin(w - .4) : 0), 0)); j.pelvis.rotation.set(R.pitch * .35 + (run ? .16 : 0) + .02 * k * Math.sin(w), 0, .02 * k * Math.sin(w * .5), 'YXZ');
  const lean = X.act === 'charge' ? .3 : run ? .16 : .03; j.chest.rotation.set(j.chest.rotation.x * .4 + lean - .05 * k * Math.sin(w + .8) + .012 * br, j.chest.rotation.y * .6 + .03 * Math.sin(T * .5), 0, 'YXZ'); j.neck.rotation.set(j.neck.rotation.x - lean * .75, j.neck.rotation.y, j.neck.rotation.z, 'YXZ');
  for (const [k2, i, s] of [['r', 0, -1], ['l', 1, 1]]) { const f = h.root.worldToLocal(R.feet[i].clone()); leg(j, k2, f.x, f.y + ANK, f.z - .03, -.12, .32, .62); }
  h.root.updateWorldMatrix(true, true); const q = new THREE.Vector3(1, 0, 0).transformDirection(h.root.matrixWorld);
  grip(j, 'l', R.rein.clone(), q.clone(), V(.75, -.6, -.2)); if (!X.weapon) grip(j, 'r', R.rein.clone().addScaledVector(q, -.075), q.clone().negate(), V(-.75, -.6, -.2));
}
// sword, lance and shield: the weapon gets a place and a direction, then the hand closes around it (chest space)
const QZ = d => new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), d.clone().normalize());
function weapon(h, X, T, br) {
  const j = h.j, W = X.weapon, c = X.c || {}, act = X.act, t = X.t, L = c.holds === 'lance'; if (W.parent !== h.root) h.root.add(W); h.root.updateWorldMatrix(true, true);
  let p = V(-.3, .06, .24), d = V(.05, .55, .85), pole = V(-.8, -.5, -.3), free = false;
  if (act === 'raise') { const k = sm(t / .55); p.lerp(V(-.27, .66 + .01 * br, .1), k); d.lerp(V(-.1, .97, .22), k); pole = V(-.9, .1, .1); }
  else if (act === 'charge') { p = V(-.27, .14, .2); d = V(.13, -.06 + .02 * Math.sin(T * 6), 1); }
  else if (act === 'guard') { p = V(-.27, .15 + .01 * br, .3); d = V(.18, .9, .42); }
  else if (act === 'strike') { const q = (t * .85 + (c.phase || 0)) % 1, a = q < .45 ? sm(q / .45) : q < .62 ? 1 - sm((q - .45) / .17) * 1.0 : 0, b = q >= .45 && q < .62 ? sm((q - .45) / .17) : q >= .62 ? 1 - sm((q - .62) / .38) : 0; p = V(-.27 + .16 * b, .12 + .46 * a - .02 * b, .28 - .16 * a + .2 * b); d = V(.1 + .5 * b, .75 + .2 * a - 1.15 * b, .5 - 1.0 * a + .7 * b); j.chest.rotation.y += -.28 * a + .3 * b; j.chest.rotation.x += .16 * b - .06 * a; h.root.updateWorldMatrix(true, true); }
  else if (act === 'kneel' || c.plant) { free = true; const y = act === 'kneel' ? .8 : .93; W.position.set(0, y, .34); W.quaternion.copy(QZ(V(0, -1, .03))); }
  else if (L && !X.ride) { free = true; W.position.set(-.4, 1.12, .2); W.quaternion.copy(QZ(V(.02, 1, -.03))); }
  else if (L) { p = V(-.33, .08, .22); d = V(-.05, 1, .12); }
  else if (['idle', 'look', 'look_down', 'walk', 'run'].includes(act)) { p = V(-.31, -.17, .2); d = V(.05, act === 'run' ? .5 : -.42, .9); }
  if (c.aim) d = V(...c.aim);
  if (!free) { const m = j.chest.matrixWorld, inv = h.root.matrixWorld.clone().invert(); W.position.copy(p.applyMatrix4(m).applyMatrix4(inv)); const D = act === 'charge' ? d : d.transformDirection(m).transformDirection(inv); W.quaternion.copy(QZ(D)); }
  // roll the blade so its flat side faces sideways
  W.updateWorldMatrix(true, true); const ax = V(0, 0, 1).transformDirection(W.matrixWorld); grip(j, 'r', W.localToWorld(V(0, 0, act === 'charge' ? 0 : -.005)), ax, pole);
  if (free && !L) grip(j, 'l', W.localToWorld(V(0, 0, -.05)), ax, V(.8, -.5, -.3));
}
function shieldArm(h, X) {
  const j = h.j, S = X.shield, act = X.act, up = ['guard', 'strike', 'charge', 'raise'].includes(act) || X.ride; if (S.parent !== j.chest) j.chest.add(S);
  S.position.set(up ? .15 : .33, up ? .1 : -.1, up ? .4 : .16); S.rotation.set(up ? -.06 : 0, up ? .38 : 1.15, up ? .04 : 0, 'YXZ'); h.root.updateWorldMatrix(true, true);
  grip(j, 'l', S.localToWorld(V(0, .07, -.075)), V(1, 0, 0).transformDirection(S.matrixWorld), V(.8, -.6, -.2));
}
// ctx: {t, act, seed, dist (world units travelled, or null), speed (world units/s), scale, rifle}
export function moveZ(h, c, X) {
  const RE = { push_through: 'walk', treat: 'sit', wake: 'lie', stumble: 'idle' }[X.act]; if (RE) X = { ...X, act: RE };   // acts of motionplus.js build on these
  const j = h.j, {t, act, seed, scale} = X, moving = X.speed > .15 && !['crawl', 'slide', 'climb', 'fall', 'lie', 'lie_face', 'hang', 'sit', 'carried', 'crouch', 'bearer_front', 'bearer_back'].includes(act);
  const T = t + seed * 3.7, br = Math.sin(T * 1.75) + .22 * Math.sin(T * 3.5 + .6), scared = act === 'scream' ? 2.2 : act === 'aim' ? 1.5 : 1;
  for (const k of ['rAn', 'lAn']) j[k].rotation.set(0, 0, 0); j.rWr.rotation.set(0, 1.25, 0, 'YXZ'); j.lWr.rotation.set(0, -1.25, 0, 'YXZ'); hand(j, 'r', act === 'run' ? 'fist' : 'relax'); hand(j, 'l', act === 'run' ? 'fist' : 'relax');
  const FLOOR = !X.ride && { kneel: 1, lie: 1, lie_face: 1, crawl: 1, fall: 1, crouch: 1, carried: 1 }[act]; if (FLOOR && X.g) { X.g.rotation.x = 0; X.g.position.y = X.y0; }
  const bearer = act === 'bearer_front' ? -1 : act === 'bearer_back' ? 1 : 0;
  if (X.ride) ridePose(h, T, br, X); else if (FLOOR) { const pant = Math.sin(T * 2.6) + .25 * Math.sin(T * 5.2);
    if (act === 'crawl') (X.c && X.c.dog ? dogPose : crawlPose)(h, T, pant, X); else if (act === 'kneel') kneelPose(h, T, br, X.c || {}); else if (act === 'crouch') crouchPose(h, T, br); else if (act === 'lie_face') prone(h, T, pant);
    else if (act === 'fall') {   // knocked over: arms fly up, the hips drop, the back hits the ground and the body settles
      const k = cl(t / .72, 0, 1), st = Math.sin(Math.PI * k); j.pelvis.position.set(0, .95, 0); j.pelvis.rotation.set(0, 0, 0); leg(j, 'l', .12, ANK, .06); leg(j, 'r', -.12, ANK, -.04); const a = grab(j); liePose(h, T, pant, X); const b = grab(j);
      blend(j, a, b, k * k * (1.6 - .6 * k)); j.pelvis.position.y += .1 * st * (1 - k) + .035 * Math.max(0, Math.sin((t - .72) * 13)) * Math.exp(-Math.max(0, t - .72) * 7) * (t > .72);
      const fl = Math.min(1, 1.6 * st); for (const [n, s] of [['r', -1], ['l', 1]]) { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-2.1 - .3 * s, 0, s * .9)); j[n + 'Sh'].quaternion.slerp(q, fl); j[n + 'El'].rotation.x = mix(j[n + 'El'].rotation.x, -.5, fl); j[n + 'Hip'].rotation.x -= .5 * st * (s > 0 ? 1 : .6); } j.neck.rotation.x += .5 * st; if (st > .2) { hand(j, 'r', 'flat'); hand(j, 'l', 'flat'); }
    } else liePose(h, T, pant, X);
  } else if (GAIT.has(act) || moving || bearer) {
    const g = GAIT.has(act) ? act : 'walk', v = (X.dist == null ? (g === 'run' ? 3.6 : g === 'walk' ? 1.45 : .8) * (c.speed || 1) : X.speed) / scale;
    const stride = cl(v * (g === 'run' ? .68 : 1.08), .3, g === 'run' ? 2.3 : 1.28);
    gaitPose(j, g, (X.dist == null ? t * v : X.dist / scale) / stride + seed * .37, stride, T);
    if (bearer) { j.chest.rotation.x += .1; h.root.updateWorldMatrix(true, true); for (const [k, s] of [['r', -1], ['l', 1]]) grip(j, k, h.root.localToWorld(V(s * .258, .815, bearer * .03)), FWD.clone().transformDirection(h.root.matrixWorld), V(s * .5, -.2, -.8)); }
  } else if (STAND.has(act)) {
    const sw = Math.sin(T * .62) + .35 * Math.sin(T * 1.13 + 1), aim = act === 'aim';
    const held = X.c && X.c.holds && !['rifle', 'crutch'].includes(X.c.holds) ? X.c.holds : null, loose = ['idle', 'look', 'look_down'].includes(act) && !X.rifle, sd = [...String((X.c && X.c.id) || 'a')].reduce((a, q) => (a * 31 + q.charCodeAt(0)) % 997, 7), wt = loose ? ((X.c && X.c.calm) ?? 1) * Math.tanh(2.6 * Math.sin(T * .55 + seed + sd)) : 0;   // which leg carries the weight
    j.pelvis.position.set(.02 * sw + .034 * wt, .95 + .06 - .022 - .008 * Math.abs(wt) + .003 * br, aim ? -.03 : .006 * Math.sin(T * .8)); j.pelvis.rotation.set(0, (aim ? -.35 : .05 * Math.sin(T * .45) - .1 * wt), -.03 * sw - .055 * wt, 'YXZ');
    const cr = j.chest.rotation, nr = j.neck.rotation;   // keep what the act asked for, add life on top
    cr.set(cr.x + .012 * br * scared, cr.y - .04 * Math.sin(T * .45 - .4), cr.z + .038 * sw + .075 * wt, 'YXZ');
    nr.set(nr.x - .01 * br + .025 * Math.sin(T * .9), nr.y + .05 * Math.sin(T * .53 + 2), nr.z - .012 * sw + .02 * Math.sin(T * .37), 'YXZ');
    if (aim) { leg(j, 'l', .1, ANK, .2, 0, .1); leg(j, 'r', -.13, ANK, -.2, 0, .6); } else { leg(j, 'l', .115 + .03 * Math.max(0, -wt), ANK, .045 + .07 * Math.max(0, -wt), 0, .28 + .2 * Math.max(0, -wt)); leg(j, 'r', -.115 - .03 * Math.max(0, wt), ANK, -.03 + .11 * Math.max(0, wt), 0, .3 + .2 * Math.max(0, wt)); }
    if (['idle', 'look', 'look_down'].includes(act)) for (const [k, s] of [['r', -1], ['l', 1]]) {
      j[k + 'Sh'].rotation.set(-.05 + .03 * Math.sin(T * .62 + s), 0, s * (.12 + .01 * br), 'YXZ'); j[k + 'El'].rotation.set(-.3 - .04 * Math.sin(T * .7 + s), 0, 0); j[k + 'Wr'].rotation.set(-.08, -s * 1.2, 0, 'YXZ');
      if (held && k === 'r') { hand(j, 'r', 'grip'); const bow = held === 'bow'; j.rSh.rotation.set(bow ? -.32 : -.5, bow ? 0 : .15, bow ? -.3 : -.22, 'YXZ'); j.rEl.rotation.set(bow ? -.5 : -1.25, 0, 0); j.rWr.rotation.set(bow ? .82 : .1, 0, 0, 'YXZ'); }   // something in the right hand: hold it up, do not wave it
      else if (loose && X.c && X.c.show) { if (X.c.show === k) { const u = .5 + .5 * Math.sin(T * .8); j[k + 'Sh'].rotation.set(-.62 - .05 * u, -s * .5, s * .06, 'YXZ'); j[k + 'El'].rotation.set(-1.45 - .07 * u, 0, 0); j[k + 'Wr'].rotation.set(-.15, -s * (.5 + .25 * u), 0, 'YXZ'); } }   // show:'r' = this hand held up in front of the chest, the other one hangs
      else if (loose && s === (held ? 1 : sd % 2 ? 1 : -1)) { const u = .5 + .5 * Math.tanh(3 * Math.sin(T * .38 + 1 + sd * 1.7)); j[k + 'Sh'].rotation.x -= .22 * u; j[k + 'Sh'].rotation.y = -s * .85 * u; j[k + 'Sh'].rotation.z += s * .1 * u; j[k + 'El'].rotation.x -= .85 * u; } }   // hand to the belt and back
  } else {
    if (act === 'sit') j.pelvis.position.y += .06;
    j.chest.rotation.x += .014 * br; j.neck.rotation.x -= .008 * br; j.neck.rotation.y += .05 * Math.sin(T * .53 + 2);
  }
  if (h.breathe) h.breathe(br * scared);
  if (act === 'sit') {   // forearms on the knees, hands near the fire
    j.chest.rotation.x += c.upright ? -.06 : .3; j.neck.rotation.x -= c.upright ? .02 : .15; if (c.tilt) j.neck.rotation.x += c.tilt; if (c.turn) j.neck.rotation.y += c.turn; h.root.updateWorldMatrix(true, true);
    if (c.upright) for (const [k, s] of [['r', -1], ['l', 1]]) { const w = c.grip ? .012 * Math.sin(T * 23 + s) : 0; arm(j, k, j[k + 'Kn'].localToWorld(c.grip ? V(s * .155, .2 + w, -.19) : V(s * .0, c.person ? .152 : .1, -.13)), V(s * .9, -.3, -.6)); }
    else for (const [k, s] of [['r', -1], ['l', 1]]) arm(j, k, j[k + 'Kn'].localToWorld(V(s * (c.apart ? .17 : .025), c.apart ? -.02 : .085, .1 + .006 * Math.sin(T * .8 + s))), V(s * .8, -.3, -.5));
  }
  if (X.weapon) weapon(h, X, T, br); if (X.shield) shieldArm(h, X);
  if (X.staff) staff(h, X);
  if (h.skirt && h.skirt.mesh && act !== 'sit') drape(h);
  if (X.rifle) rifle(h, X, T, br, moving);
  const bt = (T + seed) % 3.4, blink = bt < .16 ? Math.sin(Math.PI * bt / .16) : 0; h.setBlink && h.setBlink(blink);
  if (X.c && X.c.float && STAND.has(act)) { const q = Math.sin(T * .5 + seed); for (const [k, s] of [['r', -1], ['l', 1]]) { j[k + 'Hip'].rotation.set(-.42 + .05 * q * s, 0, s * .10); j[k + 'Kn'].rotation.set(.85 - .06 * q * s, 0, 0); j[k + 'An'].rotation.set(.35, 0, 0); if (['idle', 'look', 'look_down'].includes(act) && !X.c.show) { j[k + 'Sh'].rotation.set(-.52 + .05 * q * s, 0, s * .26, 'YXZ'); j[k + 'El'].rotation.set(-1.02 + .06 * q, 0, 0); } } }   // no weight: the body hangs half folded, arms drift up
  if (X.c && X.c.reach) { h.root.updateWorldMatrix(true, true); for (const [k, s] of [['r', -1], ['l', 1]]) { const g = X.c.reach[k]; if (!g) continue; const q = V(...g); if (X.c.reach.hit) q.y -= X.c.reach.hit * Math.abs(Math.sin(t * 9.5 + .6)) ** .7; if (X.c.reach.to?.[k]) q.lerp(V(...X.c.reach.to[k]), sm((t - (X.c.reach.to.at || 0)) / (X.c.reach.to.dur || .8))); if (X.c.reach.tug) { const g_ = X.c.reach.tug, s_ = Math.sin(t * (g_[3] || 7)) + .35 * Math.sin(t * (g_[3] || 7) * 2.3); q.x += g_[0] * s_; q.y += g_[1] * s_; q.z += g_[2] * s_; } const u = X.c.reach.at == null ? 1 : sm((t - X.c.reach.at) / .5), w0 = j[k + 'Wr'].getWorldPosition(V()); arm(j, k, w0.lerp(q, u), V(s * .8, -.6, -.2)); hand(j, k, X.c.reach.pose || 'relax'); } }   // hand to a point in the world
  if (X.c && X.c.kick != null) { const u = sm((t - X.c.kick) / .13), b = X.c.kickTo || [-1.15, 1.5, -1.45, .35]; for (const [k, s] of [['r', -1], ['l', 1]]) { j[k + 'Hip'].rotation.set(b[0] + (b[2] - b[0]) * u, 0, s * (b[4] ?? .06)); j[k + 'Kn'].rotation.set(b[1] + (b[3] - b[1]) * u, 0, 0); j[k + 'An'].rotation.set(-.15, 0, 0); } }   // both boots against the lid
  if (X.c && X.c.hold === 'shoulder') { h.root.updateWorldMatrix(true, true); arm(j, 'l', j.chest.localToWorld(V(-.115, .235, .115)), V(.75, -.75, .25)); hand(j, 'l', 'claw'); }   // presses the other hand on a broken collarbone
  if (h.face) {   // expression: from the act, or c.mood = pain | fear | angry | sad | dead | sleep
    const m = (X.c && X.c.mood) || ({ scream: 'scream', fall: 'scream', crawl: 'pain', lie: 'hurt', carried: 'hurt', limp: 'pain', aim: 'aim', run: 'fear' }[act] || 'calm'), pant = .5 + .5 * Math.sin(T * 2.6), n = Math.floor(T * .9), rnd = a => { const q = Math.sin(a * 91.7 + seed * 7) * 4375.5; return q - Math.floor(q); };
    const F = { calm: { brow: .05 * Math.sin(T * .4), pain: 0, squint: .05, grim: 0, wide: 0 }, pain: { brow: -.35, pain: .75, squint: .35 + .2 * pant, grim: .8, wide: 0, jaw: .1 + .22 * pant }, hurt: { brow: -.1, pain: .5, squint: .3, grim: .4, wide: 0, jaw: .06 + .14 * pant }, scream: { brow: .3, pain: 1, squint: .1, grim: 0, wide: 1, jaw: .95 },
      fear: { brow: .8, pain: .7, squint: 0, grim: .3, wide: 1, jaw: .16 + .1 * pant }, angry: { brow: -1, pain: 0, squint: .4, grim: .9, wide: 0 }, aim: { brow: -.8, pain: 0, squint: .5, grim: .5, wide: 0, jaw: 0 }, sad: { brow: -.1, pain: .8, squint: .1, grim: .7, wide: 0 }, sleep: { blink: 1, brow: 0, pain: .15, squint: 0, grim: .1, wide: 0, jaw: .08 }, dead: { blink: .8, brow: 0, pain: 0, squint: 0, grim: 0, wide: 0, jaw: .2 } }[m] || {};
    const e = act === 'fall' && t > 1.1 ? { ...F, jaw: .25 + .2 * pant, wide: 0, squint: .6, grim: .6 } : F, tk = X.c && X.c.talk; if (tk) delete e.jaw;
    h.face.set({ ...e, gx: act === 'aim' ? 0 : .3 * (rnd(n) - .5), gy: act === 'crawl' ? -.12 : .12 * (rnd(n + 5) - .4) });
  }
}
// shirt hem: pushed outward by the thighs instead of legs poking through
function drape(h) {
  const S = h.skirt, P = S.mesh.geometry.attributes.position, j = h.j; S.base ||= P.array.slice(); S.fb ||= S.fringe.map(f => f.position.clone());
  h.root.updateWorldMatrix(true, true); const R = .121;
  const legs = ['r', 'l'].map(k => { const a = j.spine.worldToLocal(j[k + 'Hip'].getWorldPosition(V())), b = j.spine.worldToLocal(j[k + 'Kn'].getWorldPosition(V())); return {a, d: b.sub(a)}; }).filter(l => l.d.y < -.15);
  const grow = (x, y, z) => { const r = Math.hypot(x, z) || 1e-4, nx = x / r, nz = z / r; let o = r;
    for (const {a, d} of legs) { const u = cl((y - a.y) / d.y, 0, 1), cx = a.x + d.x * u, cz = a.z + d.z * u, m = nx * cx + nz * cz, q = R * R - cx * cx - cz * cz + m * m; if (q > 0 && m > 0) o = Math.max(o, m + Math.sqrt(q)); }
    return 1 + (o / r - 1) * sm((-.02 - y) / .1); };
  for (let i = 0; i < P.count; i++) { const x = S.base[i * 3], y = S.base[i * 3 + 1], z = S.base[i * 3 + 2]; if (y > -.02) continue; const k = grow(x, y, z); P.setXYZ(i, x * k, y, z * k); }
  P.needsUpdate = true; S.mesh.geometry.computeVertexNormals();
  S.fringe.forEach((f, i) => { const b = S.fb[i], k = grow(b.x, -.3, b.z); f.position.set(b.x * k, b.y, b.z * k); });
}
const Q = (dir, up) => { const z = V(...dir).normalize(), x = V(...up).cross(z).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, z.clone().cross(x), z)); };
const PORT = Q([.66, .68, .1], [-.5, .5, .7]);
function rifle(h, X, T, br, moving) {
  const j = h.j, R = X.rifle, k = X.act === 'aim' ? sm(X.t / .65) : 0;
  if (R.parent !== h.root) h.root.add(R);
  if (k) { j.chest.rotation.y -= .3 * k; j.chest.rotation.x += .07 * k; j.neck.rotation.set(.1 * k, .62 * k, -.16 * k, 'YXZ'); }
  h.root.updateWorldMatrix(true, true);
  const toRoot = o => h.root.worldToLocal(o), qRoot = h.root.getWorldQuaternion(new THREE.Quaternion()).invert(), qChest = qRoot.multiply(j.chest.getWorldQuaternion(new THREE.Quaternion()));
  // port arms: diagonal across the chest; aimed: butt plate in the right shoulder, barrel level with a little breathing sway
  const p0 = toRoot(j.chest.localToWorld(V(-.02, .02, .265))), q0 = qChest.multiply(PORT);
  const pitch = (X.pitch || 0) + .006 * br, q1 = new THREE.Quaternion().setFromEuler(new THREE.Euler(-pitch, .004 * Math.sin(T * 1.3), 0, 'YXZ'));
  const butt = toRoot(j.chest.localToWorld(V(-.135, .3, .085))), p1 = butt.clone().sub(V(0, -.098, -.552).applyQuaternion(q1));
  R.position.lerpVectors(p0, p1, k); R.quaternion.slerpQuaternions(q0, q1, k); R.scale.setScalar(1); R.updateWorldMatrix(true, true);
  const ax = V(0, 0, 1).transformDirection(R.matrixWorld); if (X.act === 'crouch' || !['lie', 'fall', 'crawl', 'lie_face'].includes(X.act)) { grip(j, 'r', R.localToWorld(V(0, -.03, -.17)), ax, V(-.75, -.6, -.1)); grip(j, 'l', R.localToWorld(V(0, -.012, mix(.2, .16, k))), ax, V(.45, -.9, 0)); }
}

// walking stick: planted like a foot, together with the bad leg
function staff(h, X) {
  const j = h.j, S = X.staff; if (S.parent !== h.root) h.root.add(S); const v = X.speed / X.scale, stride = cl((v || .6) * 1.08, .3, 1.28), ph = (X.dist == null ? X.t * .6 : X.dist / X.scale) / stride + X.seed * .37, q = ((ph + .5) % 1 + 1) % 1, half = stride * .31;
  const z = q < .62 ? mix(half, -half, q / .62) : mix(-half, half, sm((q - .62) / .38)), y = q < .62 ? 0 : .06 * Math.sin(Math.PI * (q - .62) / .38), a = V(-.33, y, z + .14), b = V(-.27, .98, .2 + z * .25), d = b.clone().sub(a).normalize();
  S.position.copy(a); S.quaternion.setFromUnitVectors(V(0, 1, 0), d); S.scale.setScalar(1); h.root.updateWorldMatrix(true, true); grip(j, 'r', S.localToWorld(V(0, .94, 0)), V(0, 1, 0).transformDirection(S.matrixWorld), V(-.8, -.4, -.4));
}

export { leg, arm, flat, hand, grip, place, reach };
