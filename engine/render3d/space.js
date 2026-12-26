// TRUE STORY #5 Apollo 13 (1970) for `"look": true` shots (Scout 25/12/2026, own code, additive: nothing else changes).
// Set `space` (black sky, stars, Earth, Moon), prop `apollo` (Odyssey CSM docked to Aquarius LM; `blown`, `vent`, `lm`, `csm`),
// set `mission_control` (Houston, 1970: rows of grey consoles, wall screens), set `lm_inside` (the cold lifeboat cabin, two men standing),
// props `mailbox` (the CO2 fix: square canister + cardboard + bag + grey tape + hose), `canister` (`round: true` = LM type), `console70`.
// Hardware is built in metres; the world is 1.3x that (same as medieval.js).
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const std = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .6, ...o }); m.userData.noWeather = true; return m; };
const sh = m => { m.castShadow = m.receiveShadow = true; return m; };
const add = (par, g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const q = sh(new THREE.Mesh(g, m)); q.position.set(x, y, z); q.rotation.set(rx, ry, rz); par.add(q); return q; };
const tex = (w, h, f, rep) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const cache = {}, once = (k, f) => cache[k] ||= f();
const F = Math.PI / 2;

// ---------- textures ----------
const foilTex = () => once('foil', () => tex(512, 512, (g, w, h) => { const r = rng(7); g.fillStyle = '#b8862a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { const x = r() * w, y = r() * h, s = 10 + r() * 60; g.fillStyle = `rgba(${r() < .5 ? '255,226,140' : '90,56,14'},${.08 + r() * .22})`; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s, y + (r() - .5) * s * .6); g.lineTo(x + s * (.3 + r() * .5), y + s * (.4 + r() * .5)); g.fill(); } g.strokeStyle = 'rgba(60,40,10,.35)'; for (let i = 0; i < 40; i++) { g.lineWidth = 1 + r() * 2; g.beginPath(); g.moveTo(r() * w, r() * h); g.lineTo(r() * w, r() * h); g.stroke(); } }));
const panelTex = (lit) => once('panel' + lit, () => tex(512, 512, (g, w, h) => { const r = rng(11); g.fillStyle = '#5d6660'; g.fillRect(0, 0, w, h); for (let by = 0; by < 4; by++) for (let bx = 0; bx < 4; bx++) { const x0 = bx * 128 + 6, y0 = by * 128 + 6; g.fillStyle = '#6c756f'; g.fillRect(x0, y0, 116, 116); g.strokeStyle = '#2e3330'; g.lineWidth = 3; g.strokeRect(x0, y0, 116, 116); g.fillStyle = '#e8e6da'; g.font = '9px monospace'; for (let k = 0; k < 3; k++) g.fillText(['CO2', 'O2 FLOW', 'BUS B', 'CABIN', 'H2O', 'ECS', 'PWR', 'SUIT', 'GLY', 'DES', 'ASC', 'RCS'][(bx + by * 4 + k) % 12], x0 + 8 + k * 34, y0 + 14);
  for (let k = 0; k < 8; k++) { const x = x0 + 14 + (k % 4) * 27, y = y0 + 40 + Math.floor(k / 4) * 38; g.fillStyle = '#1b1d1c'; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.strokeStyle = '#c9c9c0'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 6, y - 11); g.stroke(); }
  if ((bx + by) % 3 === 0) { g.fillStyle = '#161a18'; g.fillRect(x0 + 20, y0 + 92, 76, 18); g.fillStyle = lit ? '#ffb347' : '#6a5a3a'; g.font = 'bold 13px monospace'; g.fillText((r() * 99).toFixed(1), x0 + 32, y0 + 106); } else { g.fillStyle = '#1e2120'; g.beginPath(); g.arc(x0 + 58, y0 + 100, 14, 0, 7); g.fill(); g.strokeStyle = '#e8e2c0'; g.lineWidth = 2; g.beginPath(); g.moveTo(x0 + 58, y0 + 100); g.lineTo(x0 + 58 + 10 * Math.cos(r() * 6), y0 + 100 + 10 * Math.sin(r() * 6)); g.stroke(); }
  if (lit && r() < .4) { g.fillStyle = r() < .5 ? '#ff4a2a' : '#ffd23a'; g.fillRect(x0 + 96, y0 + 8, 12, 8); } } }));
const screenTex = (seed, kind) => tex(256, 192, (g, w, h) => { const r = rng(seed); g.fillStyle = '#071410'; g.fillRect(0, 0, w, h); g.fillStyle = kind ? '#9cf2c8' : '#e8f4ff'; g.font = '12px monospace'; for (let i = 0; i < 12; i++) { let s = ''; for (let k = 0; k < 18; k++) s += r() < .2 ? ' ' : '0123456789:.-+ABCDEFOXY'[Math.floor(r() * 23)]; g.globalAlpha = .55 + r() * .45; g.fillText(s, 10, 18 + i * 14); } g.globalAlpha = 1; });
const earthTex = () => once('earth', () => tex(1024, 512, (g, w, h) => { const r = rng(21); const grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, '#1b3f7a'); grd.addColorStop(.5, '#1f5aa0'); grd.addColorStop(1, '#1b3f7a'); g.fillStyle = grd; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26; i++) { const x = r() * w, y = h * (.2 + r() * .6), R = 30 + r() * 80; g.fillStyle = r() < .6 ? '#6a7a3e' : '#a08a5a'; g.beginPath(); for (let a = 0; a < 6.3; a += .3) { const q = R * (.6 + r() * .5); g.lineTo(x + Math.cos(a) * q * 1.4, y + Math.sin(a) * q * .8); } g.fill(); }
  g.fillStyle = '#f4f6fa'; g.fillRect(0, 0, w, 26); g.fillRect(0, h - 30, w, 30);
  for (let i = 0; i < 260; i++) { const x = r() * w, y = r() * h, R = 8 + r() * 40; g.fillStyle = `rgba(255,255,255,${.25 + r() * .45})`; g.beginPath(); g.ellipse(x, y, R * 2.2, R * .5, (r() - .5) * .5, 0, 7); g.fill(); } }));
const moonTex = () => once('moon', () => tex(1024, 512, (g, w, h) => { const r = rng(33); g.fillStyle = '#8e8c88'; g.fillRect(0, 0, w, h); for (let i = 0; i < 14; i++) { g.fillStyle = 'rgba(70,70,74,.45)'; g.beginPath(); g.ellipse(r() * w, h * (.25 + r() * .5), 40 + r() * 110, 30 + r() * 60, r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 700; i++) { const x = r() * w, y = r() * h, R = 1.5 + Math.pow(r(), 3) * 26; g.strokeStyle = 'rgba(40,40,40,.16)'; g.lineWidth = Math.max(1, R * .12); g.beginPath(); g.arc(x, y, R, 0, 7); g.stroke(); g.strokeStyle = 'rgba(220,218,210,.16)'; g.beginPath(); g.arc(x - R * .15, y - R * .15, R, 2.5, 5); g.stroke(); } }));

// ---------- set: space ----------
export function space(scene, spec, updaters) {
  scene.fog = null; scene.background = new THREE.Color('#000000');
  scene.traverse(o => { if (o.isMesh && o.geometry?.parameters?.radius === 400) o.visible = false; if (o.isPoints) o.visible = false; if (o.isMesh && o.geometry?.type === 'CircleGeometry') o.visible = false;
    if (o.isHemisphereLight) { o.intensity = .25; o.color.set('#8aa0c8'); o.groundColor.set('#000'); } else if (o.isAmbientLight) o.intensity = .08; else if (o.isDirectionalLight) { o.intensity = 3.2; o.color.set('#fff8ec'); } });
  const r = rng(spec.seed || 5), pts = [], col = [];
  for (let i = 0; i < 4000; i++) { const u = r() * 2 - 1, a = r() * 6.283, s = Math.sqrt(1 - u * u); pts.push(s * Math.cos(a) * 900, u * 900, s * Math.sin(a) * 900); const b = .35 + Math.pow(r(), 3) * .65; col.push(b, b, b * (.9 + r() * .2)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  const st = new THREE.Points(g, new THREE.PointsMaterial({ size: 1.4, sizeAttenuation: false, vertexColors: true, fog: false, toneMapped: false })); st.userData.noLook = true; scene.add(st);
  const ball = (t, at, rad, rot, atmo) => { const m = new THREE.Mesh(new THREE.SphereGeometry(rad, 96, 64), new THREE.MeshStandardMaterial({ map: t, roughness: 1, metalness: 0 })); m.material.userData.noWeather = true; m.receiveShadow = false; m.position.set(...at); m.rotation.y = rot; scene.add(m);
    if (atmo) { const a = new THREE.Mesh(new THREE.SphereGeometry(rad * 1.035, 64, 48), new THREE.MeshBasicMaterial({ color: '#6ab0ff', transparent: true, opacity: .18, side: THREE.BackSide, fog: false })); a.position.copy(m.position); scene.add(a); } return m; };
  const E = spec.earth === false ? null : spec.earth || [-120, 60, -620, 38], Mo = spec.moon === false ? null : spec.moon || [260, -40, -380, 120];
  if (E) { const e = ball(earthTex(), E.slice(0, 3), E[3], .6, true); updaters.push(t => { e.rotation.y = .6 + t * .01; }); }
  if (Mo) { const m = ball(moonTex(), Mo.slice(0, 3), Mo[3], 2.2, false); m.rotation.x = 1.3; }   // no pole toward the camera
}

// ---------- prop: apollo (bow = +z = the CM nose / docking side; LM beyond it) ----------
export function apollo(p = {}, updaters = []) {
  const G = new THREE.Group(), S = new THREE.Group(); S.scale.setScalar(1.3); G.add(S);
  const white = std({ color: '#e9e9e4', roughness: .35, metalness: .2 }), silver = std({ color: '#d4d7dc', roughness: .32, metalness: .35 }), dark = std({ color: '#2a2c30', roughness: .5, metalness: .5 }),
    bell = std({ color: '#3a3836', roughness: .45, metalness: .6, side: THREE.DoubleSide }), foil = std({ map: foilTex(), roughness: .32, metalness: .55 }), grey = std({ color: '#8a8c88', roughness: .55, metalness: .4 }), black = std({ color: '#141414', roughness: .7 });
  // Service module: cylinder r 1.95, z -7.5..0
  if (p.csm !== false) {
    if (p.sm !== false) { const sm = add(S, new THREE.CylinderGeometry(1.95, 1.95, 7.4, 64, 1, true), silver, 0, 0, -3.7, F, 0, 0);
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; add(S, new THREE.BoxGeometry(.05, .05, 7.4), white, Math.cos(a) * 1.96, Math.sin(a) * 1.96, -3.7); }   // bay seams
    for (const z of [-.05, -7.38]) add(S, new THREE.CylinderGeometry(1.97, 1.97, .1, 64), white, 0, 0, z, F, 0, 0);
    add(S, new THREE.CircleGeometry(1.95, 64), dark, 0, 0, -7.4, 0, Math.PI, 0);
    // radiator stripes + RCS quads (4 at 45°)
    for (let i = 0; i < 4; i++) { const a = i * F + Math.PI / 4, q = new THREE.Group(); q.position.set(Math.cos(a) * 2.02, Math.sin(a) * 2.02, -1.4); q.rotation.z = a; S.add(q); add(q, new THREE.BoxGeometry(.25, .55, .55), white); for (const [dx, dy, dz] of [[.18, 0, .32], [.18, 0, -.32], [.18, .32, 0], [.18, -.32, 0]]) add(q, new THREE.ConeGeometry(.06, .2, 16, 1, true), dark, dx, dy, dz, dz ? (dz > 0 ? F : -F) : 0, 0, dy ? (dy > 0 ? 0 : Math.PI) : 0); }
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + .13; add(S, new THREE.BoxGeometry(.02, .22, 5.2), white, Math.cos(a) * 1.955, Math.sin(a) * 1.955, -4.4, 0, 0, a + F); }
    // SPS engine bell
    const b = add(S, new THREE.CylinderGeometry(.5, 1.25, 2.8, 48, 1, true), bell, 0, 0, -8.9, F, 0, 0);
    add(S, new THREE.CylinderGeometry(.55, .55, .5, 32), dark, 0, 0, -7.55, F, 0, 0);
    // high-gain antenna on a boom
    const hg = new THREE.Group(); hg.position.set(0, -1.95, -7.1); S.add(hg); add(hg, new THREE.CylinderGeometry(.04, .04, 1.6), grey, 0, -.8, 0); for (const [x, y] of [[-.3, -1.7], [.3, -1.7], [-.3, -2.2], [.3, -2.2]]) { add(hg, new THREE.SphereGeometry(.38, 24, 12, 0, 6.3, 0, 1.1), white, x, y, -.2, -F, 0, 0); }
    // BAY 4 blown out (the explosion): panel missing, shelves with tanks and fuel cells, scorched edges
    if (p.blown) { sm.material = silver.clone(); sm.material.userData.noWeather = true; const ang = (p.bay ?? 0) * Math.PI / 180;   // bay centre angle (0 = +x side)
      const geo = new THREE.CylinderGeometry(1.95, 1.95, 7.4, 64, 1, true, F - ang - .5, 1.0); // hide that section: overlay dark interior
      const hole = new THREE.Group(); hole.rotation.z = ang; S.add(hole);
      // cut by drawing the outer skin as two pieces: we draw a dark inner wall + shelves; the cylinder skin above is replaced with a ring segment
      sm.visible = false; add(S, new THREE.CylinderGeometry(1.95, 1.95, 7.4, 64, 1, true, F + ang + .55, Math.PI * 2 - 1.1), silver, 0, 0, -3.7, F, 0, 0);
      add(hole, new THREE.BoxGeometry(.04, 1.7, 7.3), std({ color: '#3a3430', roughness: .9 }), .9, 0, -3.7);
      for (const z of [-1.6, -3.7, -5.8]) add(hole, new THREE.BoxGeometry(1.05, 1.75, .06), std({ color: '#5a524a', roughness: .8 }), 1.4, 0, z);
      for (const [z, rr] of [[-2.6, .5], [-4.7, .5]]) { add(hole, new THREE.SphereGeometry(rr, 32, 20), std({ color: '#d8d0c0', metalness: .5, roughness: .4 }), 1.35, .3, z); add(hole, new THREE.SphereGeometry(rr * .9, 32, 20), std({ color: '#2a2622', roughness: .9 }), 1.4, -.55, z); }   // O2 tank 1 + the blackened shelf of tank 2
      for (let i = 0; i < 3; i++) add(hole, new THREE.CylinderGeometry(.28, .28, 1, 24), std({ color: '#7a7a78', metalness: .6, roughness: .4 }), 1.3, .55 - i * .55, -6.6, 0, 0, F);   // fuel cells
      const r = rng(4); for (let i = 0; i < 30; i++) { const a = (r() - .5) * 1.1, z = -r() * 7.4; const w = add(hole, new THREE.BoxGeometry(.015, .03 + r() * .06, .1 + r() * .25), std({ color: r() < .5 ? '#2a2420' : '#8a8478', metalness: .4 }), Math.cos(a) * 1.96, Math.sin(a) * 1.96, z, r(), r(), r()); }   // torn skin + wires
      for (let i = 0; i < 26; i++) { const a = (r() - .5) * 1.25, z = -r() * 7.4; { const sc = add(hole, new THREE.CircleGeometry(.1 + r() * .18, 10), std({ color: '#1a1614', roughness: 1, transparent: true, opacity: .7, side: THREE.DoubleSide }), Math.cos(a) * 1.97, Math.sin(a) * 1.97, z); sc.lookAt(Math.cos(a) * 9, Math.sin(a) * 9, z); } }   // scorch
    }
    }
    // command module (cone) z 0..3.2, heat shield at z=0
    if (p.cm !== false) { const cm = add(S, new THREE.CylinderGeometry(.42, 1.96, 3.2, 64, 1, true), std({ color: '#dfe1e4', roughness: .25, metalness: .45 }), 0, 0, 1.6, F, 0, 0);
    add(S, new THREE.CylinderGeometry(1.98, 1.98, .18, 64), std({ color: '#b07a3a', roughness: .6, metalness: .3 }), 0, 0, .05, F, 0, 0);
    add(S, new THREE.CylinderGeometry(.42, .5, .35, 32), white, 0, 0, 3.35, F, 0, 0);   // forward tunnel / probe
    for (const a of [.6, -.6, Math.PI - .6, Math.PI + .6]) { const w = add(S, new THREE.CircleGeometry(.17, 20), std({ color: '#0d1218', roughness: .05, metalness: .9 }), Math.cos(a) * 1.35, Math.sin(a) * 1.35, 1.2); w.lookAt(V(Math.cos(a) * 9, Math.sin(a) * 9, 1.2 + 3.4)); w.position.multiplyScalar(1); }   // windows
    add(S, new THREE.BoxGeometry(.5, .02, .8), black, 0, 1.25, 1.35, -.53, 0, 0); }
  }
  // LM Aquarius docked ahead (+z), upside-down: ascent stage at the CM tunnel
  if (p.lm !== false) {
    const L = new THREE.Group(); L.position.z = p.csm === false ? 0 : 3.55; S.add(L);
    add(L, new THREE.CylinderGeometry(.45, .45, .5, 24), grey, 0, 0, .25, F, 0, 0);   // docking tunnel
    // ascent stage: faceted grey cabin
    const asc = new THREE.Group(); asc.position.z = 1.9; L.add(asc);
    add(asc, new THREE.CylinderGeometry(1.45, 1.55, 2.4, 8, 1), std({ color: '#9a9c98', roughness: .45, metalness: .55, flatShading: true }), 0, 0, 0, F, 0, 0);
    add(asc, new THREE.BoxGeometry(1.4, 1.2, 1.3), std({ color: '#3a3a38', roughness: .7, metalness: .2 }), 0, 1.4, .2);   // black blanket front face
    for (const s of [-1, 1]) { const w = add(asc, new THREE.CircleGeometry(.3, 3), std({ color: '#101820', roughness: .05, metalness: .9 }), s * .4, 2.01, .45, -F, 0, s * .2); }   // triangular windows (front face points -y? +y)
    add(asc, new THREE.BoxGeometry(.9, .05, .9), foil, 0, -1.55, 0);
    add(asc, new THREE.SphereGeometry(.5, 24, 12, 0, 6.3, 0, 1.2), white, 1.2, -1.1, -.6, 0, 0, -1);   // rendezvous antenna dish
    for (const [x, y] of [[1.5, 1.5], [-1.5, 1.5], [1.5, -1.5], [-1.5, -1.5]]) { const q = new THREE.Group(); q.position.set(x * .78, y * .78, .4); asc.add(q); add(q, new THREE.BoxGeometry(.3, .3, .3), foil); }   // RCS quads
    // descent stage: gold foil octagon box + folded legs
    const des = new THREE.Group(); des.position.z = 4.1; L.add(des);
    add(des, new THREE.CylinderGeometry(2.1, 2.1, 1.7, 8), foil, 0, 0, 0, F, Math.PI / 8, 0);
    add(des, new THREE.CylinderGeometry(1.1, 1.1, .3, 8), std({ color: '#1e1e1c', metalness: .3, roughness: .8 }), 0, 0, .95, F, 0, 0);
    if (p.burn) { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } }, vertexShader: 'varying float k; varying vec3 n, w; void main(){ k = uv.y; vec4 q = modelViewMatrix * vec4(position,1.); n = normalize(normalMatrix * normal); w = -normalize(q.xyz); gl_Position = projectionMatrix * q; }', fragmentShader: 'varying float k; varying vec3 n, w; uniform float t; void main(){ float e = pow(abs(dot(n, w)), 1.6); float a = pow(k, 2.4) * e * (.85 + .15 * sin(t * 41.)); gl_FragColor = vec4(mix(vec3(.35,.5,1.), vec3(1.6,1.3,1.1), pow(k, 5.)) * a * .8, 1.); }' }); m.userData = { own: true, zfig: true }; for (const [r1, L_] of [[2.6, 9], [1.3, 6]]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.62, r1, L_, 48, 1, true), m); c.rotation.x = -F; c.position.z = 1.1 + L_ / 2; c.userData.noLook = true; des.add(c); } const l = new THREE.PointLight('#cfdcff', 60, 20, 1.4); l.position.z = 2.2; des.add(l); updaters.push(t => { m.uniforms.t.value = t; }); add(des, new THREE.CylinderGeometry(.4, .75, .9, 32, 1, true), bell, 0, 0, 1.2, -F, 0, 0); }   // the engine of the lander burns
    for (let i = 0; i < 4; i++) { const a = i * F + Math.PI / 4, q = new THREE.Group(); q.rotation.z = a; des.add(q);
      add(q, new THREE.CylinderGeometry(.08, .08, 2.6, 12), foil, 2.35, 0, .2, F * .15, 0, 0); add(q, new THREE.CylinderGeometry(.05, .05, 1.6, 10), silver, 2.0, 0, -.6, .9, 0, F); add(q, new THREE.CylinderGeometry(.45, .3, .12, 24), foil, 2.5, 0, 1.5, F, 0, 0); }
  }
  // venting oxygen: a white cloud streaming out of bay 4
  if (p.vent) { const r = rng(9), N = 900, pos = new Float32Array(N * 3), base = [], ang = (p.bay ?? 0) * Math.PI / 180; for (let i = 0; i < N; i++) base.push([r(), r() - .5, r() - .5, r()]);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pt = new THREE.Points(g, new THREE.PointsMaterial({ color: '#f2f6ff', size: 4.2, transparent: true, opacity: .075, depthWrite: false, sizeAttenuation: true, map: once('puff', () => tex(64, 64, (q) => { const k = q.createRadialGradient(32, 32, 0, 32, 32, 32); k.addColorStop(0, 'rgba(255,255,255,1)'); k.addColorStop(1, 'rgba(255,255,255,0)'); q.fillStyle = k; q.fillRect(0, 0, 64, 64); })) })); pt.frustumCulled = false; S.add(pt);
    const up = t => { for (let i = 0; i < N; i++) { const [a, b, c, d] = base[i], k = (a + t * .35 * (p.vent === true ? 1 : p.vent)) % 1, rad = 2 + k * 9, spread = .2 + k * 2.4; const x = rad, y = b * spread * 2, z = -3.7 + c * 5 + d * k * 3; pos[i * 3] = x * Math.cos(ang) - y * Math.sin(ang); pos[i * 3 + 1] = x * Math.sin(ang) + y * Math.cos(ang); pos[i * 3 + 2] = z; } g.attributes.position.needsUpdate = true; }; up(0); updaters.push(up); }
  if (p.tilt) S.rotation.x = -p.tilt * Math.PI / 180;   // nose up: the long ship fills a tall picture
  if (p.tumble) updaters.push(t => { S.rotation.z = t * .05 * p.tumble; S.rotation.x = -(p.tilt || 0) * Math.PI / 180 + Math.sin(t * .3) * .02 * p.tumble; });
  return G;
}

// ---------- room helpers ----------
const room = (scene, w, d, h, wall, floor, ceil) => { const R = new THREE.Group(); scene.add(R);
  add(R, new THREE.PlaneGeometry(w, d), std({ color: floor, roughness: .95 }), 0, 0, 0, -F); add(R, new THREE.PlaneGeometry(w, d), std({ color: ceil, roughness: .9 }), 0, h, 0, F);
  for (const [x, z, ry, L] of [[0, -d / 2, 0, w], [0, d / 2, Math.PI, w], [-w / 2, 0, F, d], [w / 2, 0, -F, d]]) add(R, new THREE.PlaneGeometry(L, h), std({ color: wall, roughness: .9 }), x, h / 2, z, 0, ry, 0); return R; };

// a 1970 console: grey desk, sloped panel, two small screens, buttons. Front (operator side) = +z. Width 2.6 (world units).
export function console70(p = {}) { const G = new THREE.Group(), w = p.w || 2.6, grey = std({ color: '#7d8287', roughness: .55, metalness: .25 }), dk = std({ color: '#3a3e44', roughness: .6 }), top = std({ color: '#c8c6bc', roughness: .5 });
  add(G, new THREE.BoxGeometry(w, .95, .9), grey, 0, .475, 0); add(G, new THREE.BoxGeometry(w + .04, .05, 1.05), top, 0, .97, .08);
  const hood = add(G, new THREE.BoxGeometry(w, .8, .6), grey, 0, 1.4, -.2, -.25, 0, 0);
  for (let i = 0; i < Math.max(1, Math.round(w / 1.3)); i++) { const x = (i - (Math.round(w / 1.3) - 1) / 2) * 1.25, s = new THREE.Mesh(new THREE.PlaneGeometry(.52, .4), new THREE.MeshBasicMaterial({ map: screenTex((p.seed || 1) * 7 + i, i % 2), toneMapped: false })); s.position.set(x, 1.45, .115); s.rotation.x = -.25; G.add(s); add(G, new THREE.BoxGeometry(.62, .5, .02), dk, x, 1.45, .1, -.25, 0, 0); }
  const keys = new THREE.Mesh(new THREE.PlaneGeometry(w * .9, .5), std({ map: panelTex(true), roughness: .5 })); keys.rotation.x = -F + .2; keys.position.set(0, 1.0, .25); G.add(keys);
  for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.BoxGeometry(.07, .04, .03), new THREE.MeshBasicMaterial({ color: ['#ff4030', '#ffd040', '#60ff90'][i % 3], toneMapped: false })); l.position.set(-w / 2 + .3 + i * .18, 1.78, -.05); l.rotation.x = -.25; G.add(l); }
  if (p.headset !== false) add(G, new THREE.TorusGeometry(.09, .015, 8, 20, Math.PI), dk, w / 2 - .3, 1.0, .3, -F, 0, 0);
  if (p.ashtray) add(G, new THREE.CylinderGeometry(.09, .07, .04, 20), std({ color: '#8a8a88', metalness: .7, roughness: .3 }), -w / 2 + .3, 1.01, .3);
  return G; }

// ---------- set: mission_control (Houston, 1970). Operators stand/sit at z = row z + 1.0 facing -z (face 180). Rows at z 0 (front), 3, 6 (back, raised). Wall screens at z -7. ----------
export function missionControl(scene, spec, updaters) {
  scene.fog = new THREE.Fog('#10141a', 18, 60);
  scene.traverse(o => { if (o.isHemisphereLight) { o.intensity = .9; o.color.set('#dfe6ee'); o.groundColor.set('#3a3a40'); } else if (o.isDirectionalLight) { o.intensity = .6; o.color.set('#f4f0e6'); } });
  room(scene, 30, 26, 6.5, '#5e646a', '#4a4e58', '#2a2c30');
  for (let i = 0; i < 4; i++) { const L = new THREE.PointLight('#f2efe6', 12, 22, 1.6); L.position.set(-9 + i * 6, 6, 1); scene.add(L); add(scene, new THREE.BoxGeometry(2.4, .06, .5), new THREE.MeshBasicMaterial({ color: '#fffaf0' }), -9 + i * 6, 6.45, 1); }
  // big wall screens
  const big = tex(1024, 512, (g, w, h) => { g.fillStyle = '#04101e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#1e5a8a'; g.lineWidth = 1; for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.fillStyle = '#3a8a5a'; g.beginPath(); g.arc(170, 300, 70, 0, 7); g.fill(); g.fillStyle = '#c8c8c0'; g.beginPath(); g.arc(840, 220, 42, 0, 7); g.fill();
    g.strokeStyle = '#ffd040'; g.lineWidth = 5; g.beginPath(); g.moveTo(230, 260); g.bezierCurveTo(500, 120, 760, 100, 880, 190); g.bezierCurveTo(930, 260, 860, 300, 800, 290); g.bezierCurveTo(600, 330, 400, 380, 235, 335); g.stroke();
    g.fillStyle = '#ff5a3a'; g.beginPath(); g.arc(560, 150, 9, 0, 7); g.fill(); g.fillStyle = '#ffffff'; g.font = 'bold 30px monospace'; g.fillText('EARTH', 120, 410); g.fillText('MOON', 800, 300); g.font = '22px monospace'; g.fillStyle = '#9cf2c8'; g.fillText('GET 055:54:53', 40, 50); g.fillText('FREE RETURN', 760, 50); });
  const wallS = (x, w2, m) => { const s = new THREE.Mesh(new THREE.PlaneGeometry(w2, w2 * .5), new THREE.MeshBasicMaterial({ map: m, toneMapped: false })); s.position.set(x, 3.6, -12.9); scene.add(s); add(scene, new THREE.BoxGeometry(w2 + .3, w2 * .5 + .3, .1), std({ color: '#1a1c20' }), x, 3.6, -12.98); };
  wallS(0, 9, big); wallS(-8.2, 5, screenTex(91, 1)); wallS(8.2, 5, screenTex(92, 0));
  // tiers + consoles
  const rows = spec.rows ?? [[0, 0], [3, .3], [6, .6]];
  rows.forEach(([z, y], k) => { if (y) add(scene, new THREE.BoxGeometry(28, y, 3), std({ color: '#4a4e58', roughness: .95 }), 0, y / 2, z + .6); for (let i = -2; i <= 2; i++) { const c = console70({ w: 2.6, seed: k * 10 + i + 3, ashtray: (i + k) % 2 === 0 }); c.position.set(i * 2.75, y, z); scene.add(c); } });
  // a few chairs behind the front row
  for (let i = -2; i <= 2; i += 2) { const ch = new THREE.Group(); ch.position.set(i * 2.75 + .6, rows[0][1], rows[0][0] + 1.4); scene.add(ch); add(ch, new THREE.BoxGeometry(.6, .1, .6), std({ color: '#2a2a2e' }), 0, .6, 0); add(ch, new THREE.BoxGeometry(.6, .7, .08), std({ color: '#2a2a2e' }), 0, 1.0, .3); add(ch, new THREE.CylinderGeometry(.04, .04, .55, 10), std({ color: '#888', metalness: .8 }), 0, .3, 0); }
}

// ---------- set: lm_inside (Aquarius, cold and dim). Two men stand side by side at x ±.7, z 0, facing -z (face 180) toward the front panel + triangular windows at z -1.6. ----------
export function lmInside(scene, spec) {
  scene.fog = null; scene.background = new THREE.Color('#05070a');
  scene.traverse(o => { if (o.isHemisphereLight) { o.intensity = .55; o.color.set('#9ab4d8'); o.groundColor.set('#2a2c30'); } else if (o.isDirectionalLight) { o.intensity = .9; o.color.set('#cfe0ff'); } else if (o.isAmbientLight) o.intensity = .15; });
  const P = std({ map: panelTex(spec.power !== false), roughness: .55 }), wallM = std({ color: '#7a7e78', roughness: .8 });
  add(scene, new THREE.PlaneGeometry(4.6, 4.6), std({ color: '#5a5e5a', roughness: .9 }), 0, 0, 0, -F);
  add(scene, new THREE.PlaneGeometry(4.6, 4.6), std({ color: '#4a4e4c', roughness: .9 }), 0, 3.6, 0, F);
  // front wall with two triangular windows (cut-outs: frame + dark glass with stars behind)
  const front = new THREE.Group(); front.position.z = -1.6; scene.add(front);
  for (const s of [-1, 1]) { const tri = new THREE.Shape(); tri.moveTo(s * .25, 3.25); tri.lineTo(s * 1.55, 3.25); tri.lineTo(s * .25, 2.05); tri.closePath(); const gl = new THREE.Mesh(new THREE.ShapeGeometry(tri), new THREE.MeshStandardMaterial({ color: '#0a1220', roughness: .05, metalness: .2, transparent: true, opacity: .55 })); gl.position.z = .02; front.add(gl);
    const fr = new THREE.Mesh(new THREE.ShapeGeometry(tri), std({ color: '#2a2c2c' })); fr.position.z = -.4; fr.scale.setScalar(1.08); front.add(fr);
    if (spec.frost !== false) { const fz = new THREE.Mesh(new THREE.ShapeGeometry(tri), new THREE.MeshStandardMaterial({ map: once('frost', () => tex(256, 256, (g, w, h) => { const r = rng(3); g.clearRect(0, 0, w, h); for (let i = 0; i < 500; i++) { const x = r() * w, y = r() * h, k = Math.min(x, w - x, y, h - y) / w; g.strokeStyle = `rgba(230,240,255,${Math.max(0, .5 - k * 2.2)})`; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 22, y + (r() - .5) * 22); g.stroke(); } })), transparent: true, depthWrite: false })); fz.position.z = .04; fz.scale.set(1, 1, 1); front.add(fz); } }
  const wall = new THREE.Shape(); wall.moveTo(-2.3, 0); wall.lineTo(2.3, 0); wall.lineTo(2.3, 3.6); wall.lineTo(-2.3, 3.6); wall.closePath(); for (const s of [-1, 1]) { const h = new THREE.Path(); h.moveTo(s * .25, 3.25); h.lineTo(s * .25, 2.05); h.lineTo(s * 1.55, 3.25); h.closePath(); if (s < 0) { const h2 = new THREE.Path(); h2.moveTo(-.25, 3.25); h2.lineTo(-1.55, 3.25); h2.lineTo(-.25, 2.05); h2.closePath(); wall.holes.push(h2); } else wall.holes.push(h); }
  add(front, new THREE.ShapeGeometry(wall), wallM, 0, 0, 0);
  const stars = new THREE.Group(); stars.position.z = -6; front.add(stars); { const r = rng(8), pts = []; for (let i = 0; i < 300; i++) pts.push((r() - .5) * 14, 1 + r() * 7, -r() * 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); stars.add(new THREE.Points(g, new THREE.PointsMaterial({ color: '#e8eeff', size: 1.3, sizeAttenuation: false, toneMapped: false }))); }
  // panels: front console below the windows (sloped), side walls full of switches
  add(front, new THREE.BoxGeometry(3.6, 1.3, .5), std({ color: '#6a6e6a' }), 0, 1.1, .25);
  const fp = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 1.1), P); fp.position.set(0, 1.25, .52); fp.rotation.x = -.2; front.add(fp);
  const mid = new THREE.Mesh(new THREE.PlaneGeometry(.42, 1.6), P); mid.position.set(0, 2.6, .03); front.add(mid);
  for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.4), P); sw.position.set(s * 2.0, 1.9, .2); sw.rotation.y = -s * F; scene.add(sw); add(scene, new THREE.PlaneGeometry(4.6, 3.6), wallM, s * 2.3, 1.8, 0, 0, -s * F, 0); }
  add(scene, new THREE.PlaneGeometry(4.6, 3.6), wallM, 0, 1.8, 2.2, 0, Math.PI, 0);
  { const bw = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.2), P); bw.position.set(0, 2.1, 2.18); bw.rotation.y = Math.PI; scene.add(bw); add(scene, new THREE.CylinderGeometry(.5, .5, .1, 32), std({ color: '#5a5e5a' }), 0, 3.55, .6); }   // aft bulkhead (ECS) + overhead hatch
  // light: cold blue from the windows + a dim warm instrument glow
  const w = new THREE.SpotLight('#bcd4ff', spec.sunin ?? 14, 9, .7, .6, 1.2); w.position.set(0, 3.3, -2.4); w.target.position.set(0, 1.4, 1); scene.add(w, w.target);
  const ins = new THREE.PointLight('#ffb070', spec.power === false ? .8 : 1.6, 4, 1.8); ins.position.set(0, 1.5, -.9); scene.add(ins);
  // breath / frost particles are added by the look (particles: 'dust'); hanging checklist + the mailbox hose come as props
}

// ---------- props: CO2 canisters + the "mailbox" ----------
export function canister(p = {}) { const G = new THREE.Group(), m = std({ color: p.round ? '#9a9a96' : '#4a4c4e', metalness: .6, roughness: .4 });
  if (p.round) { add(G, new THREE.CylinderGeometry(.16, .16, .3, 32), m, 0, .15, 0); add(G, new THREE.TorusGeometry(.16, .012, 8, 32), std({ color: '#2a2a2a' }), 0, .3, 0, F, 0, 0); }
  else { add(G, new THREE.BoxGeometry(.28, .28, .28), m, 0, .14, 0); add(G, new THREE.BoxGeometry(.2, .01, .2), std({ color: '#222' }), 0, .285, 0); for (const s of [-1, 1]) add(G, new THREE.BoxGeometry(.04, .03, .12), std({ color: '#2a2a2a' }), s * .16, .2, 0); }
  G.scale.setScalar(1.3); return G; }
export function mailbox(p = {}) { const G = new THREE.Group(), S = new THREE.Group(); S.scale.setScalar(1.3); G.add(S);
  add(S, new THREE.BoxGeometry(.28, .28, .28), std({ color: '#4a4c4e', metalness: .6, roughness: .4 }), 0, .14, 0);
  const card = add(S, new THREE.CylinderGeometry(.16, .16, .3, 24, 1, true, 0, Math.PI), std({ color: '#d8ccb0', roughness: .95, side: THREE.DoubleSide }), 0, .29, 0, 0, 0, F);   // cue card arch over the top
  const bag = add(S, new THREE.BoxGeometry(.32, .3, .32, 6, 6, 6), std({ color: '#eef2f4', roughness: .25, transparent: true, opacity: .28, side: THREE.DoubleSide, depthWrite: false }), 0, .3, 0); { const q = bag.geometry.attributes.position, r = rng(2); for (let i = 0; i < q.count; i++) q.setXYZ(i, q.getX(i) * (1 + (r() - .5) * .08), q.getY(i), q.getZ(i) * (1 + (r() - .5) * .08)); bag.geometry.computeVertexNormals(); }
  const tape = std({ color: '#8f9294', roughness: .7, metalness: .15 });
  for (const y of [.05, .23]) add(S, new THREE.BoxGeometry(.3, .045, .3), tape, 0, y, 0);
  for (let i = 0; i < 4; i++) add(S, new THREE.BoxGeometry(.045, .01, .4), tape, 0, .42, 0, 0, i * Math.PI / 4, 0);
  const hc = new THREE.CatmullRomCurve3([V(.12, .4, .05), V(.3, .55, .1), V(.55, .5, .05), V(.8, .3, 0), V(1.1, .25, -.1)]); add(S, new THREE.TubeGeometry(hc, 40, .035, 12), std({ color: p.hose || '#b03a2a', roughness: .6 }));   // the red LM suit hose
  return G; }
