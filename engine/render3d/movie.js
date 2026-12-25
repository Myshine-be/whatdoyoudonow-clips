// MOVIE LOOK — the passes from Mo's 15-keyword list (25/12/2026) that look.js did not have yet (own code). On by default for every
// `"look"` shot; `"look": {"movie": false}` switches them off. See engine/LOOK.md.
//   Ambient Occlusion + Global Illumination (screen-space, coloured bounce light), Volumetric Light (real beams through the shadow map),
//   Water Refraction + Caustics + reflection, Fractal Branching.
import * as THREE from 'three';

export const NOISE = `
float lk_h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float lk_n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(lk_h(i),lk_h(i+vec3(1,0,0)),f.x),mix(lk_h(i+vec3(0,1,0)),lk_h(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(lk_h(i+vec3(0,0,1)),lk_h(i+vec3(1,0,1)),f.x),mix(lk_h(i+vec3(0,1,1)),lk_h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float lk_f2(vec3 p){return lk_n(p)*.62+lk_n(p*2.7+1.7)*.32;}
float lk_fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*lk_n(p);p*=2.03;a*=.5;}return s;}
float lk_caustic(vec2 p, float t){ vec2 w = vec2(lk_n(vec3(p*.7, t*.35)), lk_n(vec3(p.yx*.7+7., t*.3))) * 1.6; p += w;     // Caustics: thin bright folds that drift
  float a = 1. - abs(2.*lk_n(vec3(p*1.35, t*.55)) - 1.), b = 1. - abs(2.*lk_n(vec3(p*1.9 + 11., t*.6 + 4.)) - 1.); return pow(a, 7.) + .7 * pow(b, 8.) ; }`;

const FSV = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const VIEWPOS = `uniform sampler2D dep; uniform mat4 invP; vec3 vp(vec2 u){ vec4 q = invP * vec4(vec3(u, texture2D(dep, u).x) * 2. - 1., 1.); return q.xyz / q.w; }`;

export function moviePost(renderer, W, H) {
  const hw = W >> 1, hh = H >> 1, rt = (w, h) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false });
  const dRT = new THREE.WebGLRenderTarget(hw, hh); dRT.depthTexture = new THREE.DepthTexture(hw, hh); dRT.depthTexture.type = THREE.FloatType;
  const g0 = rt(hw, hh), g1 = rt(hw, hh), v0 = rt(hw, hh), v1 = rt(hw, hh), lit = rt(W, H);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.Camera();
  const mat = (u, f) => new THREE.ShaderMaterial({ toneMapped: false, depthTest: false, depthWrite: false, vertexShader: FSV, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])) });
  const common = { dep: null, invP: new THREE.Matrix4() };
  // Ambient Occlusion (a) + Global Illumination (rgb): what the neighbours block, and the light colour they throw back
  const aogi = mat({ ...common, src: null, P: new THREE.Matrix4(), R: 1.1 }, `${VIEWPOS} uniform sampler2D src; uniform mat4 P; uniform float R; varying vec2 vUv;
    float h1(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
    void main(){ vec3 p = vp(vUv); if (-p.z > 90.) { gl_FragColor = vec4(0.,0.,0.,1.); return; }
      vec2 px = 1. / vec2(textureSize(dep, 0)); vec3 l = vp(vUv - vec2(px.x,0.)), r = vp(vUv + vec2(px.x,0.)), d = vp(vUv - vec2(0.,px.y)), u = vp(vUv + vec2(0.,px.y));
      vec3 dx = abs(r.z-p.z) < abs(p.z-l.z) ? r-p : p-l, dy = abs(u.z-p.z) < abs(p.z-d.z) ? u-p : p-d; vec3 n = normalize(cross(dx, dy));
      float rad = min(.22, R * P[1][1] * .5 / -p.z), asp = P[0][0] / P[1][1], a0 = h1(gl_FragCoord.xy) * 6.2832, ao = 0.; vec3 gi = vec3(0.);
      for (int i = 0; i < 22; i++) { float k = (float(i) + .5) / 22., a = a0 + float(i) * 2.39996; vec2 o = vec2(cos(a) * asp, sin(a)) * rad * k * sqrt(k); vec2 su = vUv + o; if (su.x < 0. || su.x > 1. || su.y < 0. || su.y > 1.) continue;
        vec3 s = vp(su), v = s - p; float dd = length(v) + 1e-4; float c = max(0., dot(n, v / dd) - .12), f = 1. - smoothstep(R * .35, R * 1.25, dd); ao += c * f;
        gi += min(texture2D(src, su).rgb, vec3(3.)) * c * (1. - smoothstep(R * .6, R * 2.6, dd)); }
      gl_FragColor = vec4(gi / 22. * 3.2, clamp(1. - ao / 22. * 5.2, 0., 1.)); }`);
  // depth-aware blur, shared by both half-size passes
  const blur = mat({ ...common, src: null, dir: new THREE.Vector2(), tol: .25 }, `${VIEWPOS} uniform sampler2D src; uniform vec2 dir; uniform float tol; varying vec2 vUv; void main(){ float z = vp(vUv).z; vec4 s = vec4(0.); float w = 0.;
      for (int i = -4; i <= 4; i++) { vec2 u = vUv + dir * float(i); float k = exp(-float(i*i) / 9.) * exp(-abs(vp(u).z - z) / (tol * max(1., -z * .12))); s += texture2D(src, u) * k; w += k; } gl_FragColor = s / max(w, 1e-4); }`);
  // Volumetric Light: walk along the view ray, ask the sun's shadow map at every step whether the air there is lit
  const vol = mat({ ...common, sm: null, SM: new THREE.Matrix4(), V: new THREE.Matrix4(), eye: new THREE.Vector3(), sd: new THREE.Vector3(), col: new THREE.Color(), t: 0, far: 26, gob: 1 }, `#include <packing>
    ${VIEWPOS} uniform sampler2D sm; uniform mat4 SM, V; uniform vec3 eye, sd, col; uniform float t, far, gob; varying vec2 vUv; ${NOISE}
    float h1(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
    void main(){ vec3 q = (V * vec4(vp(vUv), 1.)).xyz, r = q - eye; float L = min(length(r), far); vec3 d = normalize(r); float ds = L / 36., s = ds * h1(gl_FragCoord.xy), a = 0.;
      vec3 sx = normalize(cross(sd, vec3(0.,1.,.01))), sy = cross(sx, sd);
      for (int i = 0; i < 36; i++) { vec3 p = eye + d * s; vec4 c = SM * vec4(p, 1.); vec3 k = c.xyz / c.w; float o = 1.;
        if (k.x > 0. && k.x < 1. && k.y > 0. && k.y < 1. && k.z < 1.) o = step(k.z - .0015, unpackRGBAToDepth(texture2D(sm, k.xy)));
        float g = smoothstep(.56, .74, lk_n(vec3(dot(p, sx) * .3 + 3., dot(p, sy) * .3, t * .04)) * .8 + .2 * lk_n(vec3(dot(p, sx) * 1.1, dot(p, sy) * 1.1, 2.)));                       // gaps in leaves and clouds above the shot
        a += o * mix(1., g * 2.2, gob) * ds * exp(-max(0., p.y) * .09) * (.75 + .5 * lk_n(p * .8 + vec3(t * .12, 0., 0.))); s += ds; }
      float m = dot(d, sd), ph = .32 + .95 * pow(max(0., m * .5 + .5), 5.); gl_FragColor = vec4(col * a * ph, 1.); }`);
  const mix = mat({ src: null, gi: null, vl: null, aoK: .9, giK: 1, vK: 1, haze: 0, dbg: 0 }, `uniform sampler2D src, gi, vl; uniform float aoK, giK, vK, dbg; varying vec2 vUv; void main(){ vec4 c = texture2D(src, vUv), g = texture2D(gi, vUv);
      if (!(c.r + c.g + c.b >= 0. && c.r + c.g + c.b < 1000.)) c = texture2D(src, vUv + vec2(.002, 0.)); float l = dot(c.rgb, vec3(.2126,.7152,.0722)); vec3 alb = clamp(c.rgb / (l + .12), 0., 1.6);
      float ao = mix(1., g.a, aoK); vec3 a3 = mix(vec3(ao), vec3(1.), clamp(c.rgb * .25, 0., .25) * (1. - ao));
      vec3 o = c.rgb * a3 + g.rgb * alb * giK; o += texture2D(vl, vUv).rgb * vK; if (dbg > .5) o = dbg > 2.5 ? texture2D(vl, vUv).rgb * vK : dbg > 1.5 ? g.rgb * 3. : vec3(g.a); gl_FragColor = vec4(o, 1.); }`);
  const pass = (m, out) => { quad.material = m; renderer.setRenderTarget(out); renderer.render(qs, qc); };
  const two = (a, b, tol) => { for (const [s, d, x, y] of [[a, b, 1, 0], [b, a, 0, 1]]) { const U = blur.uniforms; U.src.value = s.texture; U.dir.value.set(x / hw, y / hh); U.tol.value = tol; pass(blur, d); } };
  return { dRT, lit, run(main, scene, cam, t, K) {
    for (const m of [aogi, blur, vol]) { m.uniforms.dep.value = dRT.depthTexture; m.uniforms.invP.value.copy(cam.projectionMatrixInverse); }
    aogi.uniforms.src.value = main.texture; aogi.uniforms.P.value.copy(cam.projectionMatrix); pass(aogi, g0); two(g0, g1, .25);
    const s = K.sun, on = K.vol > 0 && s && s.castShadow && s.shadow.map; if (on) { const U = vol.uniforms; U.sm.value = s.shadow.map.texture; U.SM.value.copy(s.shadow.matrix); U.V.value.copy(cam.matrixWorld); U.eye.value.copy(cam.position);
      U.sd.value.copy(s.position).sub(s.target.position).normalize(); U.col.value.copy(s.color); U.t.value = t; U.gob.value = K.gobo; U.far.value = K.volFar; pass(vol, v0); two(v0, v1, 1.2); } else { renderer.setRenderTarget(v0); renderer.clear(); }
    const U = mix.uniforms; U.src.value = main.texture; U.gi.value = g0.texture; U.vl.value = v0.texture; U.aoK.value = K.ao; U.giK.value = K.gi; U.vK.value = K.vol; U.dbg.value = K.dbg || 0; pass(mix, lit); return lit; } };
}

// ---------- water: a real bed under the surface, bent by the ripples (Refraction), with moving sun patterns (Caustics) and a mirror of the scene ----------
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export function makeWater(scene, meshes, time, sun, opt = {}) {
  const depth = opt.depth ?? .75, bed = new THREE.Scene(), r = rng(12), waterY = new THREE.Vector3().setFromMatrixPosition(meshes[0].matrixWorld).y, box = new THREE.Box3(); meshes.forEach(m => box.expandByObject(m));
  const c = opt.near || box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()), X = [Math.max(box.min.x - 1, c.x - 40), Math.min(box.max.x + 1, c.x + 40)], Z = [Math.max(box.min.z - 1, c.z - 40), Math.min(box.max.z + 1, c.z + 40)];
  bed.environment = scene.environment; bed.background = new THREE.Color(opt.deep || '#1c5a55'); const sl = sun.clone(); sl.castShadow = false; bed.add(sl, sl.target); sl.position.copy(sun.position); sl.target.position.copy(sun.target.position); bed.add(new THREE.HemisphereLight('#bfe6e0', '#4a5a48', 1.3));
  const under = m => { m.onBeforeCompile = sh => { sh.uniforms.lkTime = time; sh.uniforms.wy = { value: waterY }; sh.uniforms.deep = { value: new THREE.Color(opt.deep || '#1c5a55') }; sh.uniforms.clar = { value: opt.clear ?? .62 };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 lkW;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 lp = vec4(transformed,1.);\n#ifdef USE_INSTANCING\n lp = instanceMatrix * lp;\n#endif\n lkW = (modelMatrix * lp).xyz; }');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float lkTime, wy, clar; uniform vec3 deep; varying vec3 lkW;' + NOISE).replace('#include <opaque_fragment>', `{ float dd = max(0., wy - lkW.y); outgoingLight *= .42 + .75 * lk_caustic(lkW.xz * 1.25, lkTime) * exp(-dd * .5);
          float path = dd * 1.9 / max(.25, normalize(cameraPosition - lkW).y); outgoingLight = mix(deep * .8, outgoingLight * vec3(.8, 1.02, .96), exp(-path * clar)); }\n#include <opaque_fragment>`); }; m.customProgramCacheKey = () => 'under'; return m; };
  const n = 150, g = new THREE.PlaneGeometry(X[1] - X[0], Z[1] - Z[0], n, n); g.rotateX(-Math.PI / 2); const p = g.attributes.position, cx = (X[0] + X[1]) / 2, cz = (Z[0] + Z[1]) / 2, col = [];
  const H = (x, z) => { const e = Math.min(1, Math.min(x - box.min.x, box.max.x - x, z - box.min.z, box.max.z - z) / Math.max(1.2, Math.min(size.x, size.z) * .3)); return waterY - .06 - depth * Math.max(0, e) * (.8 + .2 * Math.sin(x * 1.1 + z * .7)) + .05 * Math.sin(x * 3.1) * Math.cos(z * 2.7); };   // Noise Displacement of the bed
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + cz; p.setY(i, H(x, z)); const k = .75 + .35 * r(); col.push(.62 * k, .56 * k, .42 * k); } g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const b = new THREE.Mesh(g, under(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }))); b.position.set(cx, 0, cz); bed.add(b);
  const st = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), under(new THREE.MeshStandardMaterial({ roughness: .9 })), 1500), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), cc = new THREE.Color();
  for (let i = 0; i < 1500; i++) { const x = X[0] + r() * (X[1] - X[0]), z = Z[0] + r() * (Z[1] - Z[0]), s = .04 + .22 * r() ** 4; q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, 0)); m4.compose(new THREE.Vector3(x, H(x, z) + s * .1, z), q, new THREE.Vector3(s * 1.3, s * .7, s)); st.setMatrixAt(i, m4); st.setColorAt(i, cc.set(['#8c8474', '#6f7468', '#a3947a', '#5d625e'][i & 3]).multiplyScalar(.7 + r() * .6)); } bed.add(st);
  const ups = []; if (opt.fish) { const f = new THREE.SphereGeometry(1, 20, 12), a = f.attributes.position; for (let i = 0; i < a.count; i++) { const z = a.getZ(i), u = (z + 1) / 2; let w = Math.pow(Math.sin(Math.PI * Math.min(1, .12 + u * .86)), .8); if (u < .16) w = .12; a.setXYZ(i, a.getX(i) * .14 * w, a.getY(i) * .2 * w * (u < .16 ? 2.6 : 1), z * .8); } f.computeVertexNormals();
    for (let i = 0; i < opt.fish; i++) { const m = new THREE.Mesh(f, under(new THREE.MeshStandardMaterial({ color: ['#6d6a50', '#7f7a5c', '#8a6b46'][i % 3], roughness: .35 }))), s = .22 + r() * .14, R = .8 + r() * 2, x0 = c.x + (r() - .5) * 5, z0 = c.z + (r() - .5) * 6, w = (.25 + r() * .25) * (i & 1 ? 1 : -1), ph = r() * 6; m.scale.setScalar(s); bed.add(m); ups.push(t => { const A = ph + t * w, x = x0 + Math.cos(A) * R, z = z0 + Math.sin(A) * R * 1.6; m.position.set(x, Math.max(H(x, z) + .1, waterY - depth * .45), z); m.rotation.y = Math.atan2(-Math.sin(A) * w, Math.cos(A) * 1.6 * w) + .22 * Math.sin(t * 7 + ph); }); } }
  // surface
  const U = { lkTime: time, refr: { value: null }, refl: { value: null }, res: { value: new THREE.Vector2() }, sd: { value: sun.position.clone().sub(sun.target.position).normalize() }, sc: { value: sun.color.clone().multiplyScalar(Math.min(4, sun.intensity)) }, rip: { value: opt.ripple ?? 1 }, flow: { value: new THREE.Vector2(...(opt.flow || [.1, .3])) }, bmin: { value: box.min }, bmax: { value: box.max } };
  const sm = new THREE.ShaderMaterial({ uniforms: U, toneMapped: false, vertexShader: 'varying vec3 w; void main(){ w = (modelMatrix * vec4(position,1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(w,1.); }',
    fragmentShader: `uniform sampler2D refr, refl; uniform vec2 res, flow; uniform float lkTime, rip; uniform vec3 sd, sc, bmin, bmax; varying vec3 w; ${NOISE}
      float hh(vec2 p){ p -= flow * lkTime; return lk_n(vec3(p * 1.7, lkTime * .5)) + .5 * lk_n(vec3(p * 4.1 + 3., lkTime * .8)) + .22 * lk_n(vec3(p * 9.3, lkTime * 1.1)); }
      void main(){ vec3 V = cameraPosition - w; float D = length(V); V /= D; float e = .04, h = hh(w.xz), k = rip * .075 / (1. + D * .03); vec3 n = normalize(vec3(-(hh(w.xz + vec2(e,0.)) - h) / e * k, 1., -(hh(w.xz + vec2(0.,e)) - h) / e * k));
        vec2 u = gl_FragCoord.xy / res; float s = .16 / (1. + D * .12); vec3 a = texture2D(refr, clamp(u + n.xz * s, .001, .999)).rgb, b = texture2D(refl, clamp(vec2(1. - u.x, u.y) + vec2(-n.x, n.z) * s * 1.5, .001, .999)).rgb;
        float f = .02 + .98 * pow(1. - max(0., dot(n, V)), 5.); vec3 c = mix(a, b, clamp(f, 0., .85)); vec3 hv = normalize(V + sd); c += sc * pow(max(0., dot(n, hv)), 900.) * .5;
        float ed = min(min(w.x - bmin.x, bmax.x - w.x), min(w.z - bmin.z, bmax.z - w.z)); c += vec3(.5) * smoothstep(.35, .0, ed + .18 * lk_n(vec3(w.xz * 5., lkTime * .6)) - .05) * .35;   // thin foam line at the bank
        gl_FragColor = vec4(c, 1.); }` });
  meshes.forEach(m => { m.material = sm; m.userData.water = true; });
  return { waterY, render(renderer, scene, cam, t, W, H) {
    if (!this.a) { this.a = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 2 }); this.b = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { type: THREE.HalfFloatType, samples: 2 }); this.mc = new THREE.PerspectiveCamera(); }
    ups.forEach(f => f(t)); meshes.forEach(m => m.visible = false);
    renderer.setRenderTarget(this.a); renderer.render(bed, cam);
    const mc = this.mc, dir = new THREE.Vector3(), e = cam.position; cam.getWorldDirection(dir); mc.copy(cam); mc.position.set(e.x, 2 * waterY - e.y, e.z); mc.up.set(0, 1, 0); mc.lookAt(e.x + dir.x, 2 * waterY - e.y - dir.y, e.z + dir.z); mc.updateMatrixWorld();   // mirror camera
    const cl = renderer.clippingPlanes; renderer.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -waterY - .02)]; renderer.setRenderTarget(this.b); renderer.render(scene, mc); renderer.clippingPlanes = cl;
    meshes.forEach(m => m.visible = true); U.refr.value = this.a.texture; U.refl.value = this.b.texture; U.res.value.set(W, H); } };
}

// ---------- Fractal Branching: every branch splits like the one before, leaves grow at the ends ----------
const cache = {};
export function fractalTree(v = 0, { bare = false, far = false, h = 2.1, r0 = .27, depth = 5 } = {}) {
  const key = [v, bare, far, depth].join(); if (cache[key]) return cache[key];
  const r = rng(400 + v * 17), pos = [], nor = [], uv = [], ix = [], tips = [], UP = new THREE.Vector3(0, 1, 0), D = far ? Math.min(4, depth) : depth;
  const tube = (a, b, ra, rb, seg) => { const d = b.clone().sub(a).normalize(), x = new THREE.Vector3(1, 0, .3).cross(d).normalize(), y = d.clone().cross(x), o = pos.length / 3, L = a.distanceTo(b); for (const [c, R, w] of [[a, ra, 0], [b, rb, L]]) for (let i = 0; i <= seg; i++) { const q = i / seg * Math.PI * 2, n = x.clone().multiplyScalar(Math.cos(q)).addScaledVector(y, Math.sin(q)); pos.push(c.x + n.x * R, c.y + n.y * R, c.z + n.z * R); nor.push(n.x, n.y, n.z); uv.push(i / seg * 2, w * .6); } for (let i = 0; i < seg; i++) { const k = o + i, m = k + seg + 1; ix.push(k, k + 1, m, k + 1, m + 1, m); } };
  const grow = (a, d, L, R, lv) => { let p = a, q = d.clone(), rad = R; const n = lv === 0 ? 4 : 3; for (let i = 0; i < n; i++) { q.add(new THREE.Vector3(r() - .5, (r() - .3) * .5, r() - .5).multiplyScalar(lv ? .34 : .12)).normalize(); const e = p.clone().addScaledVector(q, L / n), r2 = rad * (lv ? .84 : .9); tube(p.clone().addScaledVector(q, -rad * .55), e, lv === 0 && i === 0 ? rad * 1.45 : rad, r2, Math.max(4, 9 - lv * (far ? 2 : 1))); p = e; rad = r2; if (lv >= D - 2) tips.push([p.clone(), q.clone()]); }
    if (lv >= D - 1) return; const k = lv === 0 ? 4 : lv < 3 ? 3 : 2, a0 = r() * 6.28; for (let i = 0; i < k; i++) { const s = new THREE.Vector3(Math.cos(a0 + i * 6.283 / k + (r() - .5) * .7), 0, Math.sin(a0 + i * 6.283 / k + (r() - .5) * .7)), nd = q.clone().multiplyScalar(lv === 0 ? .75 : .9).add(s.multiplyScalar(.75 + r() * .35)).add(UP.clone().multiplyScalar(.12)).normalize(); grow(p, nd, L * (.62 + r() * .16), rad * (.62 + r() * .1), lv + 1); } };
  grow(new THREE.Vector3(0, -.05, 0), UP.clone(), h, r0, 0);
  const G = (P, N, Uv, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(Uv, 2)); g.setIndex(I); return g; };
  const wood = G(pos, nor, uv, ix); let leaves = null;
  if (!bare) { const P = [], N = [], Uv = [], I = [], mid = new THREE.Vector3(); tips.forEach(t => mid.add(t[0])); mid.multiplyScalar(1 / tips.length); mid.y -= .9; const per = far ? 2 : 4; for (const [t, d] of tips) for (let k = 0; k < per; k++) { const w = (far ? .56 : .36) * (.75 + r() * .6), c = t.clone().add(new THREE.Vector3(r() - .5, r() - .5, r() - .5).multiplyScalar(.8)), x = new THREE.Vector3(r() - .5, r() - .5, r() - .5).normalize(), y = x.clone().cross(new THREE.Vector3(r() - .5, r() + .2, r() - .5)).normalize(), n = c.clone().sub(mid).normalize().add(new THREE.Vector3(0, .3, 0)).normalize(), o = P.length / 3; for (const [e, f] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(c.x + (x.x * e + y.x * f) * w, c.y + (x.y * e + y.y * f) * w, c.z + (x.z * e + y.z * f) * w); N.push(n.x, n.y, n.z); Uv.push(e / 2 + .5, f / 2 + .5); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); } leaves = G(P, N, Uv, I); }
  return cache[key] = { wood, leaves, tips: tips.length };
}
