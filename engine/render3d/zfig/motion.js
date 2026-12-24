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
function leg(j, k, x, y, z, pitch = 0, out = 0) {
  const s = k === 'l' ? 1 : -1, P = j.pelvis; P.updateMatrix();
  const hipW = V(s * HIPX, HIPY, 0).applyMatrix4(P.matrix), d = V(x, y, z).sub(hipW).applyQuaternion(P.quaternion.clone().invert());
  const L = cl(d.length(), .3, THIGH + SHIN - .003), roll = Math.atan2(d.x, -d.y), dn = Math.hypot(d.x, d.y);
  const a = Math.acos(cl((THIGH * THIGH + L * L - SHIN * SHIN) / (2 * THIGH * L), -1, 1)), kn = Math.PI - Math.acos(cl((THIGH * THIGH + SHIN * SHIN - L * L) / (2 * THIGH * SHIN), -1, 1));
  const th = -(Math.atan2(d.z, dn) + a);
  j[k + 'Hip'].rotation.set(th, 0, roll, 'ZXY'); j[k + 'Kn'].rotation.set(kn, 0, 0);
  j[k + 'An'].rotation.set(-(th + kn) - P.rotation.x + pitch, s * out, -roll - P.rotation.z, 'YXZ');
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
    j[k + 'El'].rotation.set(run ? -1.45 + sg * .25 * cL : -.32 + sg * .2 * cL * A, 0, 0); j[k + 'Wr'].rotation.set(sg * .12 * cL, 0, 0);
  }
}
// ctx: {t, act, seed, dist (world units travelled, or null), speed (world units/s), scale, rifle}
export function moveZ(h, c, X) {
  const j = h.j, {t, act, seed, scale} = X, moving = X.speed > .15 && !['crawl', 'slide', 'climb', 'fall', 'lie', 'lie_face', 'hang', 'sit'].includes(act);
  const T = t + seed * 3.7, br = Math.sin(T * 1.75) + .22 * Math.sin(T * 3.5 + .6), scared = act === 'scream' ? 2.2 : act === 'aim' ? 1.5 : 1;
  for (const k of ['rWr', 'lWr', 'rAn', 'lAn']) j[k].rotation.set(0, 0, 0);
  if (GAIT.has(act) || moving) {
    const g = GAIT.has(act) ? act : 'walk', v = (X.dist == null ? (g === 'run' ? 3.6 : g === 'walk' ? 1.45 : .8) * (c.speed || 1) : X.speed) / scale;
    const stride = cl(v * (g === 'run' ? .68 : 1.08), .3, g === 'run' ? 2.3 : 1.28);
    gaitPose(j, g, (X.dist == null ? t * v : X.dist / scale) / stride + seed * .37, stride, T);
  } else if (STAND.has(act)) {
    const sw = Math.sin(T * .62) + .35 * Math.sin(T * 1.13 + 1), aim = act === 'aim';
    j.pelvis.position.set(.02 * sw, .95 + .06 - .022 + .003 * br, aim ? -.03 : .006 * Math.sin(T * .8)); j.pelvis.rotation.set(0, (aim ? -.35 : .05 * Math.sin(T * .45)), -.03 * sw, 'YXZ');
    const cr = j.chest.rotation, nr = j.neck.rotation;   // keep what the act asked for, add life on top
    cr.set(cr.x + .012 * br * scared, cr.y - .04 * Math.sin(T * .45 - .4), cr.z + .038 * sw, 'YXZ');
    nr.set(nr.x - .01 * br + .025 * Math.sin(T * .9), nr.y + .05 * Math.sin(T * .53 + 2), nr.z - .012 * sw + .02 * Math.sin(T * .37), 'YXZ');
    if (aim) { leg(j, 'l', .1, ANK, .2, 0, .1); leg(j, 'r', -.13, ANK, -.2, 0, .6); } else { leg(j, 'l', .115, ANK, .045, 0, .28); leg(j, 'r', -.115, ANK, -.03, 0, .3); }
    if (['idle', 'look', 'look_down'].includes(act)) for (const [k, s] of [['r', -1], ['l', 1]]) {
      j[k + 'Sh'].rotation.set(-.05 + .03 * Math.sin(T * .62 + s), 0, s * (.12 + .01 * br), 'YXZ'); j[k + 'El'].rotation.set(-.3 - .04 * Math.sin(T * .7 + s), 0, 0); j[k + 'Wr'].rotation.set(-.08, s * -.2, 0); }
  } else {
    if (act === 'sit') j.pelvis.position.y += .06;
    j.chest.rotation.x += .014 * br; j.neck.rotation.x -= .008 * br; j.neck.rotation.y += .05 * Math.sin(T * .53 + 2);
  }
  if (h.breathe) h.breathe(br * scared);
  if (act === 'sit') {   // forearms on the knees, hands near the fire
    j.chest.rotation.x += .3; j.neck.rotation.x -= .15; h.root.updateWorldMatrix(true, true);
    for (const [k, s] of [['r', -1], ['l', 1]]) arm(j, k, j[k + 'Kn'].localToWorld(V(s * -.03, .085, .1 + .006 * Math.sin(T * .8 + s))), V(s * .8, -.3, -.5));
  }
  if (h.skirt && h.skirt.mesh && act !== 'sit') drape(h);
  if (X.rifle) rifle(h, X, T, br, moving);
  const bt = (T + seed) % 3.4, blink = bt < .16 ? Math.sin(Math.PI * bt / .16) : 0; h.setBlink && h.setBlink(blink);
}
// shirt hem: pushed outward by the thighs instead of legs poking through
function drape(h) {
  const S = h.skirt, P = S.mesh.geometry.attributes.position, j = h.j; S.base ||= P.array.slice(); S.fb ||= S.fringe.map(f => f.position.clone());
  h.root.updateWorldMatrix(true, true); const R = .104;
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
  arm(j, 'r', R.localToWorld(V(-.012, -.045, -.17)), V(-.75, -.6, -.1)); arm(j, 'l', R.localToWorld(V(.0, -.035, mix(.2, .16, k))), V(.45, -.9, 0));
}
