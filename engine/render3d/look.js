// LOOK v3 — "keyword passes" for scene3d.html (see engine/LOOK.md). Only active when spec.look is true
// (or ?look=1 / WDYDN_LOOK=1). With look off nothing here runs, so old shots stay byte-identical.
// Passes: Procedural Texture + Tile Color Variation, Ambient Occlusion (contact), PBR/IBL (sky environment),
// Water Shader (ripples + fresnel), Instanced Foliage (wind), Particle System (dust / fireflies / snow / embers),
// Volumetric Light (god rays), Soft Shadows, Bloom + Color Grading + Vignette + Film Grain.
import * as THREE from 'three';
import {moviePost, makeWater} from './movie.js';
import {inkPost} from './anime.js';

const NOISE = `
float lk_h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float lk_n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(lk_h(i),lk_h(i+vec3(1,0,0)),f.x),mix(lk_h(i+vec3(0,1,0)),lk_h(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(lk_h(i+vec3(0,0,1)),lk_h(i+vec3(1,0,1)),f.x),mix(lk_h(i+vec3(0,1,1)),lk_h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float lk_f2(vec3 p){return lk_n(p)*.62+lk_n(p*2.7+1.7)*.32;}
float lk_fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*lk_n(p);p*=2.03;a*=.5;}return s;}`;

let S = null, QL = {sub: 1, bokeh: 0, shadow: 4096};  // per-shot state, quality (director.js)
export const setQuality = q => { QL = q; };
const time = {value: 0}, rimCol = {value: new THREE.Color('#ffe0b8')}, sunDir = {value: new THREE.Vector3(0, 1, 0)}, sunCol = {value: new THREE.Color('#fff')};

// ---------- movie-look snippets (25/12/2026) ----------
// Wind Simulation on trees and bushes: a slow push for the whole crown, a quick flutter for the leaves
// Plants in large numbers (instanced): each plant bends from its own foot, leaves flutter, and people push it aside (it swings back behind them)
export const actors = {value: Array.from({length: 6}, () => new THREE.Vector4(0, -99, 0, 0))}, gust = {value: 1};
const WIND = `#include <begin_vertex>
  #ifdef USE_INSTANCING
  { mat4 im = modelMatrix * instanceMatrix; vec4 wp = im * vec4(transformed, 1.); vec3 rt = im[3].xyz, dv = wp.xyz - rt; float L = length(dv), up = max(0., dv.y), b = clamp(L * .55, 0., 1.6), ph = rt.x * .7 + rt.z * .9, g = (sin(lkTime * .9 + wp.x * .13 + wp.z * .09) * .6 + sin(lkTime * 1.9 + ph) * .4) * lkGust;
    vec3 wd = vec3(.060, -.018, .034) * b * b * (g + .35 * lkGust) + vec3(sin(lkTime * 4.6 + ph * 5. + L * 5.), sin(lkTime * 5.7 + ph * 3. + L * 6.), cos(lkTime * 4.1 + ph * 4.)) * .012 * b * lkGust;
    for (int i = 0; i < 6; i++) { vec4 a = lkAct[i]; if (a.w <= 0.) continue; vec2 d = wp.xz - a.xz; float q = length(d), dy = wp.y - a.y; if (q < a.w && dy > -.3 && dy < 2.3) { float k = 1. - q / a.w; k = k * k * (3. - 2. * k) * smoothstep(.04, .45, L); wd += vec3(d.x, 0., d.y) / max(q, .05) * k * a.w * .62; wd.y -= k * min(up, .5) * .55; } }
    mat3 m3 = mat3(im); transformed += (transpose(m3) * wd) / vec3(dot(m3[0], m3[0]), dot(m3[1], m3[1]), dot(m3[2], m3[2])); }
  #else
  { vec4 wp = modelMatrix * vec4(transformed, 1.); float hk = clamp((wp.y - .4) * .22, 0., 1.4), g = sin(lkTime * .9 + wp.x * .13 + wp.z * .09) * .6 + sin(lkTime * 1.7 + wp.x * .31) * .4;
    vec3 wd = vec3(.055, .012, .03) * hk * (g + .5) + vec3(sin(lkTime * 5.3 + wp.x * 3.1 + wp.y * 4.), sin(lkTime * 6.1 + wp.z * 3.7), cos(lkTime * 4.7 + wp.y * 3.)) * .011 * hk; transformed += (transpose(mat3(modelMatrix)) * wd) / dot(modelMatrix[0].xyz, modelMatrix[0].xyz); }
  #endif`;
// Subsurface Scattering: the sun shines through leaves and canvas when it stands behind them
const THIN = k => `
    { float bk = pow(max(0., dot(-Vw, lkSun)), 2.) * .8 + .2 * max(0., -dot(normalize(lkN), lkSun)); totalEmissiveRadiance += pow(diffuseColor.rgb, vec3(.8)) * vec3(1.05, 1.1, .55) * lkSunC * bk * ${k.toFixed(2)}; }`;
const SKIN = `
    { float wr = dot(normalize(lkN), lkSun); totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .28, .16) * lkSunC * smoothstep(-.45, .05, wr) * (1. - smoothstep(.05, .5, wr)) * .13; }`;   // red glow where light turns into shadow
// Weathering: rain streaks, worn dirt at the foot, green moss on top and in damp spots
const OLD = (outside, gy) => `
    { vec3 on = normalize(lkN); float ver = 1. - abs(on.y), st = lk_n(vec3(lkW.x * 7., lkW.y * .55, lkW.z * 7.)) * lk_n(vec3(lkW.x * 2.3, lkW.y * .3, lkW.z * 2.3)); diffuseColor.rgb *= 1. - ver * smoothstep(.22, .6, st) * .34;
      float wear = smoothstep(.62, .8, lk_f2(lkW * 2.7 + 5.)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 1.28 + .015, wear * .5);
      ${outside ? `float foot = 1. - smoothstep(.05, 1.1, lkW.y - ${gy.toFixed(2)} + .5 * lk_n(lkW * 1.7)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .066, .04), foot * .42);
      float moss = smoothstep(.5, .68, lk_f2(lkW * 1.5 + 9.) + .22 * on.y + .1 * foot); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.09, .125, .03) * (.7 + .7 * fine), moss * .55);` : ''} }`;
// Noise Displacement for the ground close by: bumps and hollows that catch the light
const BUMP = `#include <normal_fragment_maps>
  { vec3 q = lkW * vec3(1., 0., 1.); float e = .05, h0 = lk_f2(q * .55) * 1.6 + lk_n(q * 4.7) * .16, hx = lk_f2((q + vec3(e,0.,0.)) * .55) * 1.6 + lk_n((q + vec3(e,0.,0.)) * 4.7) * .16, hz = lk_f2((q + vec3(0.,0.,e)) * .55) * 1.6 + lk_n((q + vec3(0.,0.,e)) * 4.7) * .16;
    vec3 gn = normalize(vec3((h0 - hx) / e * .3, 1., (h0 - hz) / e * .3)); if (lkN.y > .9) normal = normalize((viewMatrix * vec4(gn, 0.)).xyz); }`;

// ---------- material passes ----------
function surfacePass(m, opt) {
  const key_ = JSON.stringify(opt); if (m.userData.lk === key_) return; m.userData.lk = key_; const fol = m.userData.foliage, mv = opt.movie, thin = mv && (fol || m.userData.thin), old = mv && opt.old && !fol && m.metalness < .2;
  const water = opt.water;
  m.onBeforeCompile = sh => {
    sh.uniforms.lkTime = time; sh.uniforms.lkRim = rimCol; sh.uniforms.lkSun = sunDir; sh.uniforms.lkSunC = sunCol; sh.uniforms.lkAct = actors; sh.uniforms.lkGust = gust;
    if (mv && fol) sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float lkTime, lkGust; uniform vec4 lkAct[6];').replace('#include <begin_vertex>', WIND);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 lkW; varying vec3 lkN;')
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
  { vec4 lp = vec4(transformed,1.);
  #ifdef USE_INSTANCING
    lp = instanceMatrix * lp;
  #endif
    lkW = (modelMatrix * lp).xyz; lkN = normalize(mat3(modelMatrix) * objectNormal); }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float lkTime; uniform vec3 lkRim, lkSun, lkSunC; varying vec3 lkW; varying vec3 lkN;' + NOISE)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  { vec3 Vw = normalize(cameraPosition - lkW); float fr = pow(1. - max(dot(Vw, normalize(lkN)), 0.), 3.);   // Rim Light (fresnel edge)
    totalEmissiveRadiance += lkRim * fr * ${opt.rim.toFixed(2)};
    totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .38, .26) * ${opt.sss.toFixed(2)};${thin ? THIN(m.userData.thin ? .3 : .5) : ''}${mv && opt.sss ? SKIN : ''} }`)   // Subsurface Skin: warm light bleeding through
      .replace('#include <color_fragment>', `#include <color_fragment>
  { float fine = lk_fbm(lkW * ${opt.fine.toFixed(2)});            // Procedural Texture (grain, grit, weave)
    float broad = lk_n(lkW * .07 + 3.1);                          // Tile Color Variation (patches)
    diffuseColor.rgb *= mix(${(1 - opt.amp).toFixed(2)}, ${(1 + opt.amp * .7).toFixed(2)}, fine);
    diffuseColor.rgb *= mix(vec3(.9,.95,.88), vec3(1.08,1.03,.96), broad);
    float up = abs(lkN.y);                                        // Ambient Occlusion: contact darkening at the ground
    diffuseColor.rgb *= 1. - (1. - smoothstep(0., .45, lkW.y - ${opt.groundY.toFixed(2)})) * (1. - up) * .38;${old ? OLD(opt.outside, opt.groundY) : ''} }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  roughnessFactor = clamp(roughnessFactor * mix(.82, 1.08, lk_n(lkW * 5.)), .04, 1.);`);
    if (mv && opt.big && opt.outside) sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_maps>', BUMP);
    if (water) sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  { vec2 q = lkW.xz; float t = lkTime;                            // Water Shader: moving ripples
    float e = .08; float h0 = lk_fbm(vec3(q*1.3 + vec2(t*.35, t*.12), t*.2));
    float hx = lk_fbm(vec3((q+vec2(e,0.))*1.3 + vec2(t*.35, t*.12), t*.2));
    float hz = lk_fbm(vec3((q+vec2(0.,e))*1.3 + vec2(t*.35, t*.12), t*.2));
    vec3 wn = normalize(vec3((h0-hx)*2.2, 1., (h0-hz)*2.2));
    normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }`);
  };
  if (m.userData.foliage) { const o = m.onBeforeCompile; m.onBeforeCompile = sh => { o(sh); if (mv) sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n{ float nd = distance(cameraPosition, lkW); if (nd < 1.5 && smoothstep(.75, 1.5, nd) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard; }'); sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\n normal *= faceDirection;\n#endif'); }; }   // leaves: soft crown shading from both sides
  m.customProgramCacheKey = () => 'lk' + (water ? 'w' : '') + (m.userData.foliage ? 'f' : '') + (mv ? 'm' : '') + (thin ? 't' : '') + (old ? 'o' : '') + (m.userData.thin ? 'T' : '') + (opt.big ? 'b' : '') + (opt.outside ? 'x' : '') + opt.fine + opt.amp + '_' + opt.rim + '_' + opt.sss;
  if (water) { m.roughness = .06; m.metalness = .15; m.envMapIntensity = 1.4; }
  else m.envMapIntensity = opt.env;
  m.needsUpdate = true;
}

// ---------- fur (bears, wolves): strands grown on the body surface, they move with the limbs ----------
function furOn(root, opt) {
  const cone = new THREE.ConeGeometry(.5, 1, 3, 1); cone.translate(0, .5, 0);
  const meshes = []; root.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.material && o.material.isMeshStandardMaterial && !o.material.transparent) meshes.push(o); });
  const r = mulberry(opt.seed || 3), up = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), c = new THREE.Color();
  const a = new THREE.Vector3(), b = new THREE.Vector3(), cc = new THREE.Vector3(), n = new THREE.Vector3(), p = new THREE.Vector3(), sc = new THREE.Vector3(), ws = new THREE.Vector3();
  for (const me of meshes) {
    const g = me.geometry.index ? me.geometry.toNonIndexed() : me.geometry, P = g.attributes.position; if (!P) continue;
    const lum = me.material.color.r * .2126 + me.material.color.g * .7152 + me.material.color.b * .0722;
    if (lum < .012 || lum > .45) continue;                                   // eyes, nose, teeth, claws stay bare
    me.getWorldScale(ws); const sAvg = (ws.x + ws.y + ws.z) / 3;
    if (!g.boundingBox) g.computeBoundingBox(); const ext = g.boundingBox.getSize(new THREE.Vector3()).multiplyScalar(sAvg), small = Math.max(ext.x, ext.y, ext.z) < .3;  // snout, ears: short fur
    const tris = [], areas = []; let tot = 0;
    for (let i = 0; i < P.count; i += 3) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); cc.fromBufferAttribute(P, i + 2);
      const ar = b.clone().sub(a).cross(cc.clone().sub(a)).length() / 2 * sAvg * sAvg; tris.push(i); tot += ar; areas.push(tot); }
    const N = Math.min(opt.max || 2500, Math.round(tot * opt.density)); if (N < 20) continue;
    const mat = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: .95, flatShading: true}), im = new THREE.InstancedMesh(cone, mat, N);
    const base = me.material.color;
    for (let k = 0; k < N; k++) {
      const x = r() * tot; let lo = 0, hi = areas.length - 1; while (lo < hi) { const mid = (lo + hi) >> 1; if (areas[mid] < x) lo = mid + 1; else hi = mid; }
      const i = tris[lo]; a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); cc.fromBufferAttribute(P, i + 2);
      let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
      p.copy(a).addScaledVector(b.clone().sub(a), u).addScaledVector(cc.clone().sub(a), v);
      n.copy(b).sub(a).cross(cc.clone().sub(a)).normalize();
      n.x += (r() - .5) * .5; n.z += (r() - .5) * .5 + .45; n.y -= .7; n.normalize();   // lie flat-ish, combed back and down               // strands lie back and droop
      q.setFromUnitVectors(up, n); const L = (opt.len[0] + r() * (opt.len[1] - opt.len[0])) * (small ? .35 : 1) / sAvg, R = opt.rad / sAvg;
      sc.set(R, L, R); m4.compose(p, q, sc); im.setMatrixAt(k, m4);
      c.copy(base).multiplyScalar(.7 + r() * .55); if (r() < .18) c.lerp(new THREE.Color(opt.tip || '#b89a72'), .35); im.setColorAt(k, c);   // grizzled tips
    }
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; me.add(im);
  }
}

// ---------- cloud layers ----------
function clouds(scene, T, timeOfDay) {
  const night = ['night', 'moonlit', 'dark', 'predawn', 'dusk'].includes(timeOfDay);
  const col = new THREE.Color(night ? '#3a4466' : timeOfDay === 'sunset' || timeOfDay === 'sunrise' ? '#ffd2b0' : '#ffffff');
  const sh = new THREE.Color(night ? '#141a30' : timeOfDay === 'sunset' ? '#8a5a7a' : '#a8b8cc');
  for (const [y, sc, op, sp] of [[110, .006, night ? .35 : .8, 1], [150, .0035, night ? .2 : .5, .6]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2400, 2400), new THREE.ShaderMaterial({transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide,
      uniforms: {lkTime: time, col: {value: col}, sh: {value: sh}, sc: {value: sc}, op: {value: op}, sp: {value: sp}},
      vertexShader: 'varying vec3 w; void main(){ w = (modelMatrix * vec4(position,1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(w,1.); }',
      fragmentShader: `uniform float lkTime,sc,op,sp; uniform vec3 col,sh; varying vec3 w; ${NOISE}
        void main(){ vec2 p = w.xz * sc + vec2(lkTime * .004 * sp, lkTime * .0015);
          float d = lk_fbm(vec3(p, 1.7)) * 1.15 + lk_fbm(vec3(p * 3.1, 4.2)) * .35 - .7; d = smoothstep(0., .3, d);
          float fade = 1. - smoothstep(500., 1150., length(w.xz - cameraPosition.xz));          // fade into the horizon
          float lit = lk_fbm(vec3(p * 2. + .3, 9.)); gl_FragColor = vec4(mix(sh, col, lit), d * op * fade); }`}));
    m.rotation.x = -Math.PI / 2; m.position.y = y; m.renderOrder = -1; scene.add(m);
  }
}

// ---------- decals (footprints / paw prints / drag marks / blood) — ONLY what the story says ----------
function decalTex(type) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); x.fillStyle = type === 'blood' ? 'rgba(90,10,8,.85)' : 'rgba(30,20,12,.7)';
  if (type === 'paw') { x.beginPath(); x.ellipse(64, 76, 30, 34, 0, 0, 7); x.fill(); for (let i = 0; i < 5; i++) { x.beginPath(); x.ellipse(28 + i * 18, 34 - Math.sin(i / 4 * Math.PI) * 10, 9, 11, 0, 0, 7); x.fill(); } }
  else if (type === 'boot') { x.beginPath(); x.ellipse(64, 44, 22, 34, 0, 0, 7); x.fill(); x.beginPath(); x.ellipse(64, 102, 16, 20, 0, 0, 7); x.fill(); }
  else if (type === 'drag') { const g = x.createLinearGradient(0, 0, 128, 0); g.addColorStop(0, 'rgba(40,28,16,0)'); g.addColorStop(.5, 'rgba(40,28,16,.6)'); g.addColorStop(1, 'rgba(40,28,16,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }
  else { for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(64 + (Math.random() - .5) * 60, 64 + (Math.random() - .5) * 60, 4 + Math.random() * 12, 0, 7); x.fill(); } }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function decals(scene, list, groundY) {
  for (const d of list) {
    const tex = decalTex(d.type), a = new THREE.Vector3(...d.from), b = new THREE.Vector3(...(d.to || d.from)), dir = b.clone().sub(a), n = d.type === 'drag' || d.type === 'blood' ? 1 : Math.max(1, Math.round(dir.length() / (d.step || .7)));
    const ang = Math.atan2(dir.x, dir.z);
    for (let i = 0; i < n; i++) {
      const s = d.size || (d.type === 'paw' ? .32 : d.type === 'boot' ? .3 : 1), len = d.type === 'drag' ? Math.max(1, dir.length()) : s;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(d.type === 'drag' ? .7 : s * .8, len), new THREE.MeshStandardMaterial({map: tex, transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2}));
      const p = n > 1 ? a.clone().lerp(b, i / (n - 1)) : a.clone().lerp(b, .5); const side = (i % 2 ? 1 : -1) * (d.type === 'drag' ? 0 : .16);
      m.position.set(p.x + Math.cos(ang) * side, groundY + .015, p.z - Math.sin(ang) * side); m.rotation.set(-Math.PI / 2, 0, ang); m.renderOrder = 2; scene.add(m);
    }
  }
}

// ---------- foliage ----------
function grass(scene, center, opt) {
  const blade = new THREE.BufferGeometry();
  { const q = [], c = [], w = [.013, .012, .008, 0], z = [0, .05, .17, .38], y = [0, .36, .72, 1], sh = [.55, .8, 1, 1.15], V = (i, e) => { q.push(w[i] * e, y[i], z[i]); c.push(sh[i], sh[i], sh[i]); };   // slim, curved blade: dark at the root, light at the tip
    for (let i = 0; i < 3; i++) { V(i, -1); V(i, 1); V(i + 1, 1); if (i < 2) { V(i, -1); V(i + 1, 1); V(i + 1, -1); } } blade.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); blade.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); }
  blade.setAttribute('normal', new THREE.Float32BufferAttribute(Array.from({length: blade.attributes.position.count * 3}, (_, i) => [0, .92, .38][i % 3]), 3));
  const mat = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: .85, vertexColors: true, side: THREE.DoubleSide});
  mat.onBeforeCompile = sh => {   // Instanced Foliage + wind (secondary motion)
    sh.uniforms.lkTime = time;
    sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\n normal *= faceDirection;\n#endif');
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float lkTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
  { vec3 ip = vec3(instanceMatrix[3][0], 0., instanceMatrix[3][2]);
    float w = sin(lkTime * 1.7 + ip.x * .6 + ip.z * .4) * .5 + sin(lkTime * 3.1 + ip.x * 2.3) * .2;
    transformed.x += w * .18 * position.y * position.y; transformed.z += w * .08 * position.y * position.y; }`);
  };
  const N = opt.count, r = mulberry(opt.seed || 9), im = new THREE.InstancedMesh(blade, mat, N), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
  const base = new THREE.Color(opt.color), tip = new THREE.Color(opt.tip);
  let n = 0;
  for (let i = 0; i < N * 3 && n < N; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * opt.radius, x = center.x + Math.cos(a) * d, z = center.z + Math.sin(a) * d;
    if (opt.skip && opt.skip(x, z)) continue; if (opt.bare.some(b => Math.hypot(x - b[0], z - b[1]) < b[2])) continue;
    const h = opt.h[0] + r() * (opt.h[1] - opt.h[0]);
    q.setFromEuler(new THREE.Euler((r() - .5) * .5, r() * 6.28, (r() - .5) * .5));
    if (opt.eye && Math.hypot(x - opt.eye.x, z - opt.eye.z) < 1.1 && opt.eye.y < 1.6) continue;   // no blades in front of the lens
    m4.compose(new THREE.Vector3(x, opt.y, z), q, new THREE.Vector3(.8 + r() * .9, h * (.7 + .6 * Math.abs(Math.sin(x * 1.3 + Math.sin(z * 1.1) * 2))), .5 + r() * .7)); im.setMatrixAt(n, m4);
    c.copy(base).lerp(tip, r()).multiplyScalar(.75 + r() * .45); im.setColorAt(n, c); n++;
  }
  mat.customProgramCacheKey = () => 'lkgrass';
  im.count = n; im.receiveShadow = true; im.castShadow = false; im.frustumCulled = false; scene.add(im);
}

// ---------- particles ----------
function particles(scene, center, kind) {
  const P = {dust: {n: 360, col: '#fff1cf', size: 6, box: [12, 3.2, 12], drift: [.15, .05, .1], op: .32},
             fireflies: {n: 90, col: '#d8ff8a', size: 9, box: [16, 3, 16], drift: [.25, .2, .25], op: .95},
             snow: {n: 1600, col: '#ffffff', size: 6, box: [18, 10, 18], drift: [1.2, -1.4, .3], op: .85},
             embers: {n: 120, col: '#ffb060', size: 7, box: [3, 5, 3], drift: [.1, .9, .1], op: .9}}[kind];
  const r = mulberry(17), pos = [], seed = [];
  for (let i = 0; i < P.n; i++) { pos.push((r() - .5) * P.box[0], r() * P.box[1], (r() - .5) * P.box[2]); seed.push(r()); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('seed', new THREE.Float32BufferAttribute(seed, 1));
  const mat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {lkTime: time, col: {value: new THREE.Color(P.col)}, size: {value: P.size}, box: {value: new THREE.Vector3(...P.box)}, drift: {value: new THREE.Vector3(...P.drift)}, op: {value: P.op}, ctr: {value: center.clone()}, fly: {value: kind === 'fireflies' ? 1 : 0}},
    vertexShader: `uniform float lkTime,size; uniform vec3 box,drift,ctr; attribute float seed; varying float vA; uniform float fly;
      void main(){ vec3 p = position + drift * lkTime + vec3(sin(lkTime*.7+seed*40.)*.3, sin(lkTime*.9+seed*17.)*.2, cos(lkTime*.6+seed*23.)*.3);
        p.xz = mod(p.xz + box.xz*.5, box.xz) - box.xz*.5; p.y = mod(p.y, box.y); p += ctr;
        vec4 mv = modelViewMatrix * vec4(p,1.); gl_Position = projectionMatrix * mv;
        gl_PointSize = size * (6. / -mv.z) * (.6 + seed);
        vA = fly > .5 ? pow(max(0., sin(lkTime*2. + seed*60.)), 3.) : .55 + .45*sin(lkTime + seed*30.); }`,
    fragmentShader: `uniform vec3 col; uniform float op; varying float vA; void main(){ float d = length(gl_PointCoord-.5); float a = smoothstep(.5, .0, d); gl_FragColor = vec4(col*1.6, a*op*vA); }`});
  const pts = new THREE.Points(g, mat); pts.frustumCulled = false; scene.add(pts);
}

// ---------- god rays ----------
function godRays(scene, center, sunDir, col) {
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const x = cv.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.35, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 64, 256); const hz = x.createLinearGradient(0, 0, 64, 0); hz.addColorStop(0, 'rgba(0,0,0,1)'); hz.addColorStop(.5, 'rgba(0,0,0,0)'); hz.addColorStop(1, 'rgba(0,0,0,1)');
  x.globalCompositeOperation = 'destination-out'; x.fillStyle = hz; x.fillRect(0, 0, 64, 256);
  const tex = new THREE.CanvasTexture(cv), r = mulberry(5), d = sunDir.clone().normalize();
  for (let i = 0; i < 9; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(.9 + r() * 1.6, 26), new THREE.MeshBasicMaterial({map: tex, color: col, transparent: true, opacity: .05 + r() * .06, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false}));
    const off = new THREE.Vector3((r() - .5) * 14, 0, (r() - .5) * 14);
    m.position.copy(center).add(off).add(d.clone().multiplyScalar(9)); m.position.y = Math.max(m.position.y, 4);
    m.lookAt(m.position.clone().add(new THREE.Vector3(-d.z, 0, d.x))); m.rotateZ(Math.atan2(Math.hypot(d.x, d.z), d.y) * (r() < 2 ? 1 : -1));
    m.renderOrder = 5; scene.add(m);
  }
}

// ---------- post: bloom + grade + vignette + grain ----------
const FSV = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
function post(renderer, W, H, opt) {
  const mk = (w, h, s = 0) => new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType, samples: s, depthBuffer: s > 0});
  const MV = opt && moviePost(renderer, W, H); const P = {main: mk(W, H, 4), a: mk(W >> 2, H >> 2), b: mk(W >> 2, H >> 2), c: mk(W >> 3, H >> 3), d: mk(W >> 3, H >> 3), e: mk(W >> 2, H >> 2), f: mk(W >> 2, H >> 2)};
  const dRT = MV ? MV.dRT : new THREE.WebGLRenderTarget(W >> 2, H >> 2); if (!MV) { dRT.depthTexture = new THREE.DepthTexture(W >> 2, H >> 2); dRT.depthTexture.type = THREE.FloatType; }   // depth for Depth of Field
  const out = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H)); let cur = 0, lastT = -1;   // previous frame for Motion Blur
  const acc = opt && QL.sub > 1 ? new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, depthBuffer: false}) : null, dofT = QL.bokeh ? new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, depthBuffer: false}) : null;
  const addm = new THREE.ShaderMaterial({uniforms: {src: {value: null}, k: {value: 1}}, vertexShader: FSV, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, depthTest: false, depthWrite: false, fragmentShader: 'uniform sampler2D src; uniform float k; varying vec2 vUv; void main(){ vec4 c = texture2D(src, vUv); if (!(c.r + c.g + c.b >= 0. && c.r + c.g + c.b < 1000.)) c = vec4(0.); gl_FragColor = vec4(min(c.rgb, vec3(40.)) * k, k); }'});
  // Depth of Field like a real lens: round blur, bright points become discs, the sharp person in front never bleeds into the back
  const bok = dofT && new THREE.ShaderMaterial({uniforms: {src: {value: null}, dep: {value: null}, focus: {value: 5}, frange: {value: 3}, near: {value: .1}, far: {value: 1000}, R: {value: 8}, dof: {value: 1}, res: {value: new THREE.Vector2(W, H)}}, vertexShader: FSV, toneMapped: false, depthTest: false, depthWrite: false, fragmentShader: `#include <packing>
    uniform sampler2D src, dep; uniform float focus, frange, near, far, R, dof; uniform vec2 res; varying vec2 vUv; float Z(vec2 u){ return -perspectiveDepthToViewZ(texture2D(dep, u).x, near, far); } float coc(float z){ return dof * smoothstep(.06, 1., abs(z - focus) / frange); }
    void main(){ float z = Z(vUv), c = coc(z); vec3 s = min(texture2D(src, vUv).rgb, vec3(12.)); float w = 1.; float a0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2832;
      for (int i = 0; i < ${QL.bokeh || 1}; i++) { float k = sqrt((float(i) + .5) / ${(QL.bokeh || 1).toFixed(1)}), a = a0 + float(i) * 2.39996; vec2 u = vUv + vec2(cos(a), sin(a)) * k * R / res; float zi = Z(u), ci = coc(zi); float g = zi > z ? min(ci, c) : ci; float ww = smoothstep(k - .12, k + .12, g); vec3 t = min(texture2D(src, u).rgb, vec3(12.)); ww *= 1. + .35 * smoothstep(1.2, 4., max(t.r, max(t.g, t.b))); s += t * ww; w += ww; } gl_FragColor = vec4(s / w, 1.); }`});
  const copy = new THREE.ShaderMaterial({uniforms: {src: {value: null}}, vertexShader: FSV, toneMapped: false, fragmentShader: 'uniform sampler2D src; varying vec2 vUv; void main(){ vec4 c = texture2D(src, vUv); float s = c.r + c.g + c.b; gl_FragColor = (s >= 0. && s < 1000.) ? c : vec4(0.,0.,0.,1.); }'});
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.Camera();
  const bright = new THREE.ShaderMaterial({uniforms: {src: {value: null}, th: {value: 1}}, vertexShader: FSV, toneMapped: false,
    fragmentShader: 'uniform sampler2D src; uniform float th; varying vec2 vUv; void main(){ vec3 c = texture2D(src, vUv).rgb; if (!(c.r + c.g + c.b >= 0. && c.r + c.g + c.b < 400.)) c = vec3(0.); float l = dot(c, vec3(.2126,.7152,.0722)); gl_FragColor = vec4(c * smoothstep(th, th*2., l), 1.); }'});
  const blur = new THREE.ShaderMaterial({uniforms: {src: {value: null}, dir: {value: new THREE.Vector2()}}, vertexShader: FSV, toneMapped: false,
    fragmentShader: 'uniform sampler2D src; uniform vec2 dir; varying vec2 vUv; void main(){ vec3 s = texture2D(src, vUv).rgb * .227; float w[4]; w[0]=.194; w[1]=.121; w[2]=.054; w[3]=.016; for(int i=1;i<5;i++){ s += (texture2D(src, vUv + dir*float(i)).rgb + texture2D(src, vUv - dir*float(i)).rgb) * w[i-1]; } gl_FragColor = vec4(s, 1.); }'});
  const comp = new THREE.ShaderMaterial({toneMapped: false, vertexShader: FSV,
    uniforms: {src: {value: null}, b1: {value: null}, b2: {value: null}, soft: {value: null}, dep: {value: null}, prev: {value: null}, mb: {value: 0}, focus: {value: 5}, frange: {value: 3}, near: {value: .1}, far: {value: 1000}, dof: {value: 1}, exp: {value: 1}, bloom: {value: .6}, sat: {value: 1.08}, con: {value: 1.06},
      sh: {value: new THREE.Color('#1f3a4a')}, hi: {value: new THREE.Color('#ffd9a8')}, tint: {value: .12}, vig: {value: .32}, grain: {value: .035}, t: {value: 0}, res: {value: new THREE.Vector2(W, H)}},
    fragmentShader: `#include <packing>
      uniform sampler2D src,b1,b2,soft,dep,prev; uniform float mb,focus,frange,near,far,dof; uniform float exp,bloom,sat,con,tint,vig,grain,t; uniform vec3 sh,hi; uniform vec2 res; varying vec2 vUv;
      vec3 aces(vec3 c){ c *= exp / .6; mat3 i = mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777); mat3 o = mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
        c = i * c; vec3 a = c*(c+.0245786)-.000090537; vec3 b = c*(.983729*c+.4329510)+.238081; return clamp(o * (a/b), 0., 1.); }
      float hs(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
      void main(){
        float z = -perspectiveDepthToViewZ(texture2D(dep, vUv).x, near, far);
        float coc = dof * smoothstep(0., 1., abs(z - focus) / frange);                                     // Depth of Field
        vec3 c = mix(texture2D(src, vUv).rgb, texture2D(soft, vUv).rgb, coc);
        if (!(c.r + c.g + c.b >= 0. && c.r + c.g + c.b < 1000.)) c = texture2D(src, vUv + vec2(2. / res.x, 0.)).rgb;     // a broken pixel must not bloom into a rainbow spot
        c += (texture2D(b1, vUv).rgb + texture2D(b2, vUv).rgb * 1.4) * bloom;                               // Bloom
        c = aces(c); c = mix(c * 12.92, 1.055 * pow(c, vec3(1./2.4)) - .055, step(.0031308, c));          // to sRGB, then grade in display space
        float l = dot(c, vec3(.2126,.7152,.0722));
        c = mix(vec3(l), c, sat); c = (c - .5) * con + .5;                                                 // Color Grading
        vec3 sN = sh / max(dot(sh, vec3(.333)), 1e-3), hN = hi / max(dot(hi, vec3(.333)), 1e-3);            // split toning: cool shadows, warm highlights
        c *= mix(vec3(1.), sN, tint * (1. - smoothstep(.05, .5, l))); c *= mix(vec3(1.), hN, tint * smoothstep(.45, 1., l));
        vec2 q = vUv - .5; q.x *= res.x / res.y; c *= 1. - vig * smoothstep(.25, .95, length(q) * 1.25);    // Vignette
        c += (hs(vUv * res + fract(t * 7.13) * 91.) - .5) * grain;                                          // Film Grain
        c = clamp(c, 0., 1.);
        c = mix(c, texture2D(prev, vUv).rgb, mb);                                                          // Motion Blur (frame blend)
        gl_FragColor = vec4(c, 1.); }`});
  const pass = (mat, out) => { quad.material = mat; renderer.setRenderTarget(out); renderer.render(qs, qc); };
  return (scene, cam, t, look) => {
    const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
    if (look.water) look.water.render(renderer, scene, cam, t, W, H);
    let base = P.main; const N = acc && look.pose ? QL.sub : 1;
    if (N > 1) { const ac = renderer.autoClear, cc = new THREE.Color(); renderer.getClearColor(cc); const ca = renderer.getClearAlpha(); renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear(); renderer.setClearColor(cc, ca);
      for (let i = 0; i < N; i++) { const h = (b, n) => { let f = 1, r = 0; while (n > 0) { f /= b; r += f * (n % b); n = Math.floor(n / b); } return r - .5; }; look.pose(t + ((i + .5) / N - .5) * look.shutter); cam.setViewOffset(W, H, h(2, i + 1), h(3, i + 1), W, H); renderer.setRenderTarget(P.main); renderer.render(scene, cam); cam.clearViewOffset(); addm.uniforms.src.value = P.main.texture; addm.uniforms.k.value = 1 / N; renderer.autoClear = false; pass(addm, acc); renderer.autoClear = ac; }
      look.pose(t); base = acc; }
    else { renderer.setRenderTarget(P.main); renderer.render(scene, cam); }
    if (MV || look.dof > 0) { renderer.setRenderTarget(dRT); renderer.render(scene, cam); }
    if (MV) base = MV.run(base, scene, cam, t, look);                                                 // Ambient Occlusion, Global Illumination, Volumetric Light
    const fz = look.focusOf ? look.focusOf(cam) : 5; if (bok && look.dof > 0) { const B = bok.uniforms; B.src.value = base.texture; B.dep.value = dRT.depthTexture; B.focus.value = fz; B.frange.value = Math.max(1.2, fz * 1.25); B.near.value = cam.near; B.far.value = cam.far; B.dof.value = Math.min(1, look.dof * 1.25); B.R.value = H * .0095 * (look.aperture ?? 1); pass(bok, dofT); base = dofT; }
    else if (look.dof > 0) {                       // small depth pass
      copy.uniforms.src.value = base.texture; pass(copy, P.e);
      for (const w of [1, 1.6, 1.3]) { blur.uniforms.src.value = P.e.texture; blur.uniforms.dir.value.set(w / P.e.width, 0); pass(blur, P.f);
        blur.uniforms.src.value = P.f.texture; blur.uniforms.dir.value.set(0, w / P.e.height); pass(blur, P.e); } }
    bright.uniforms.src.value = base.texture; bright.uniforms.th.value = look.th; pass(bright, P.a);
    for (const [x, y] of [[P.a, P.b], [P.c, P.d]]) {
      if (x === P.c) { blur.uniforms.src.value = P.a.texture; blur.uniforms.dir.value.set(0, 0); pass(blur, P.c); }
      for (let k = 0; k < 2; k++) {
        blur.uniforms.src.value = x.texture; blur.uniforms.dir.value.set(1.5 / x.width, 0); pass(blur, y);
        blur.uniforms.src.value = y.texture; blur.uniforms.dir.value.set(0, 1.5 / x.height); pass(blur, x);
      }
    }
    const U = comp.uniforms;
    U.src.value = base.texture; U.b1.value = P.a.texture; U.b2.value = P.c.texture; U.exp.value = look.exp; U.t.value = t;
    U.bloom.value = look.bloom; U.sat.value = look.sat; U.con.value = look.con; U.sh.value.set(look.sh); U.hi.value.set(look.hi); U.tint.value = look.tint; U.vig.value = look.vig; U.grain.value = look.grain;
    const dt = t - lastT; U.prev.value = out[1 - cur].texture; U.mb.value = (dt > 0 && dt < .06) && N < 2 ? look.mb : 0; lastT = t;
    U.soft.value = P.e.texture; U.dep.value = dRT.depthTexture; U.near.value = cam.near; U.far.value = cam.far; U.dof.value = bok ? 0 : look.dof;
    const f = look.focusOf ? look.focusOf(cam) : 5; U.focus.value = f; U.frange.value = Math.max(2.6, f * 1.15);
    pass(comp, out[cur]); if (look.anime) { INK ||= inkPost(renderer, W, H); INK.gbuf(scene, cam); INK.draw(out[cur].texture, null, cam, look.anime); } else { copy.uniforms.src.value = out[cur].texture; pass(copy, null); } cur = 1 - cur;
    renderer.toneMapping = tm;
  };
}

let INK = null;
function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// grade per time of day [threshold, bloom, sat, contrast, shadow tint, highlight tint, tint amount]
const GRADE = {
  day: [1.1, .45, 1.1, 1.06, '#2a4a5e', '#ffe2b8', .14], sunset: [.9, .75, 1.12, 1.08, '#2a2a5a', '#ffc890', .2], sunrise: [.9, .7, 1.1, 1.06, '#2a3a6a', '#ffd2a0', .18],
  dusk: [.8, .8, 1.05, 1.08, '#1a2050', '#ffb0c8', .18], night: [.7, .95, .95, 1.1, '#0e1e40', '#ffd8a0', .2], moonlit: [.75, .9, .95, 1.08, '#102248', '#ffe0b0', .2],
  predawn: [.8, .85, 1.0, 1.08, '#1a2050', '#ffc0a0', .18], polar: [1.2, .4, 1.0, 1.05, '#2a4a6e', '#fff0d8', .12], dark: [.6, 1, .9, 1.1, '#0a1020', '#ffd0a0', .15]};
// Movie look per time of day: ambient occlusion, bounce light, light beams (gobo = how broken up the beams are)
const MOVIE = (t, inside, snow) => ({ao: inside ? .5 : .85, gi: inside ? 1.5 : snow ? .5 : .9, gobo: inside ? 0 : .93, vol: inside ? .05 : {day: .021, sunset: .034, sunrise: .034, dusk: .02, night: .008, moonlit: .02, predawn: .02}[t] ?? .02});
const GRASSY = {downs: 1, wilderness: 1, prairie: 1, farm: 1, fort: 1, bridge: 1};
const WATERC = ['3a6a8a', '5a8aa8', '2a4a6a'];

export function applyLook(scene, renderer, spec, T, sun, center, W, H, cast = {}, cam = null) {
  const L = Object.assign({}, typeof spec.look === 'object' ? spec.look : {});
  const time_ = spec.time || 'sunset', inside = ['room', 'silo_inside', 'barn_inside', 'hallway', 'gallery', 'round_church', 'map', 'mission_control', 'lm_inside', 'cabin', 'underwater', 'odyssey', 'aquarius', 'tunnel', 'gaugeset', 'workshop', 'houston', 'cell', 'block', 'shaft', 'loft', 'evidence'].includes(spec.set);
  // Soft Shadows: sharper map + softer edge, tight frustum around the action
  if (sun && sun.castShadow) { sun.shadow.mapSize.set(QL.shadow || 4096, QL.shadow || 4096); sun.shadow.radius = 4; Object.assign(sun.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14}); sun.shadow.camera.updateProjectionMatrix(); sun.shadow.bias = -.0002; sun.shadow.normalBias = .02; }
  // PBR + image-based light from this shot's own sky
  const sky = scene.children.find(o => o.isMesh && o.material && o.material.isShaderMaterial);
  if (sky) { for (const k of ['top', 'mid', 'bot']) sky.material.uniforms[k]?.value.convertSRGBToLinear();
    const es = new THREE.Scene(); es.add(new THREE.Mesh(sky.geometry, sky.material)); const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(es, .04).texture; pm.dispose(); }
  const groundY = spec.set === 'bridge' ? -14 : 0;
  const movie = L.movie !== false, pools = []; if (sun) { sunDir.value.copy(sun.position).sub(sun.target.position).normalize(); sunCol.value.copy(sun.color).multiplyScalar(Math.min(1.6, sun.intensity * .45)); }
  const onCast = new Set(); for (const c of Object.values(cast)) c.traverse(o => o.material && onCast.add(o.material));
  const hsl = {};
  scene.traverse(o => { if (!o.isMesh && !o.isInstancedMesh) return; const ms = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of ms) { if (!m || !m.isMeshStandardMaterial || m.transparent || m.userData.own) continue;
      const hex = m.color.getHexString(), water = WATERC.includes(hex) && m.roughness <= .25, big = o.geometry?.parameters?.width >= 100;
      if (movie && water && spec.set !== 'map') { if (!pools.includes(o)) pools.push(o); continue; }
      const who = onCast.has(m); m.color.getHSL(hsl); const skin = m.userData.zfig ? !!m.userData.skin : who && hsl.h > .02 && hsl.h < .11 && hsl.s > .2 && hsl.s < .75 && hsl.l > .3 && hsl.l < .85;
      surfacePass(m, {water, fine: big ? 1.6 : who ? 9 : 5.5, amp: big ? .22 : .14, groundY, env: inside ? .25 : .5, rim: who && !m.userData.noRim ? (L.rim ?? (spec.snow ? .16 : .32)) : 0, sss: skin ? .07 : 0, movie: movie && spec.set !== 'map', old: !who && !big && !m.userData.noWeather && !spec.snow && L.weather !== false, big, outside: !inside}); } });
  scene.updateMatrixWorld(true); const water = pools.length && sun ? makeWater(scene, pools, time, sun, {near: center, ...(L.water || {})}) : null;
  rimCol.value.set(T.sun[1] > .8 ? T.sun[0] : '#a8c0ff');
  // Rim Light: a back light opposite the camera so the cast separates from the background
  if (cam && L.rim !== 0) { const bl = new THREE.DirectionalLight(T.sun[1] > .8 ? T.sun[0] : '#b0c4ff', 1.4); const d = center.clone().sub(cam.position).setY(0).normalize();
    bl.position.copy(center).add(d.multiplyScalar(10)).add(new THREE.Vector3(0, 5, 0)); bl.target.position.copy(center); scene.add(bl); scene.add(bl.target); }
  // Fur Shading: real strands on furry animals
  if (L.fur !== false) for (const o of Object.values(cast)) { const k = String(o.userData.c?.kind || ''); if (!o.userData.sculpt && /grizzly|bear|wolf/.test(k)) furOn(o, {density: 9000, max: 4200, len: [.035, .08], rad: .014, tip: k.includes('grizzly') ? '#c8a878' : '#d8d2c8', seed: 7}); }
  // Instanced Foliage
  if (!inside && GRASSY[spec.set] && L.grass !== false && !spec.snow) {
    const g = time_ === 'night' || time_ === 'moonlit' || time_ === 'dusk' ? ['#3a4a2a', '#6a7a44'] : spec.set === 'downs' ? ['#4c6628', '#93a350'] : spec.set === 'prairie' ? ['#7a7a3a', '#d0c47a'] : ['#4a6a2a', '#a8b45a'];
    grass(scene, center, {eye: cam && cam.position, bare: (spec.props || []).filter(p => ['campfire', 'rock', 'log'].includes(p.type)).map(p => [p.at[0], p.at[2], p.type === 'campfire' ? .95 : .4]).concat(L.bare || []), count: L.grassCount ? L.grassCount * 1.5 : 46000, radius: L.grassR || 13, h: L.grassH || (spec.set === 'downs' ? [.09, .25] : [.18, .5]), y: groundY, color: g[0], tip: g[1],
      skip: spec.set === 'wilderness' ? (x => x > 10.8 && x < 25.2) : spec.set === 'fort' ? ((x, z) => x > 22.5 || (z < -4 && z > -36 && Math.abs(x) < 16) || (z >= -4 && Math.abs(x) < 1.7 + .5 * Math.sin(z * 1.3))) : null});
  }
  // Particle System
  const pk = L.particles ?? (spec.set === 'space' ? 'none' : spec.snow || spec.set === 'alps' || spec.set === 'polar' || time_ === 'polar' ? 'snow' : inside ? 'dust' : (time_ === 'night' || time_ === 'moonlit' || time_ === 'dusk') ? (GRASSY[spec.set] ? 'fireflies' : null) : 'dust');
  if (pk && pk !== 'none') particles(scene, center.clone().setY(groundY), pk);
  // Cloud Layers
  if (!inside && L.clouds !== false) clouds(scene, T, time_);
  // Footprints / decals (spec.decals or look.decals)
  const dl = spec.decals || L.decals; if (dl) decals(scene, dl, groundY);
  // Volumetric Light
  if (!inside && ['day', 'sunset', 'sunrise'].includes(time_) && L.rays !== false && (!movie || L.rays)) godRays(scene, center, new THREE.Vector3(...T.sunPos), T.sun[0]);
  const G = GRADE[time_] || GRADE.sunset; focus = center.clone();
  S = {render: post(renderer, W, H, movie), look: {water, sun, ...(spec.set === 'map' ? {ao: .5, gi: .2, vol: 0} : MOVIE(time_, inside, spec.snow)), ...(L.vol != null ? {vol: L.vol} : {}), ...(L.gobo != null ? {gobo: L.gobo} : {}), dbg: L.dbg, volFar: 26, anime: L.anime ? (L.anime === true ? {} : L.anime) : null, th: G[0], bloom: L.flash ? 1.25 : L.bloom ?? G[1], sat: L.flash ? .3 : L.sat ?? G[2] * (movie ? 1.07 : 1), con: L.flash ? 1.16 : G[3] * (movie ? 1.05 : 1), sh: L.flash ? '#3a2a1c' : G[4], hi: L.flash ? '#f2dcb4' : G[5], tint: L.flash ? .5 : G[6], vig: L.flash ? .95 : L.vignette ?? (inside && movie ? .18 : .3), grain: L.grain ?? .03, exp: renderer.toneMappingExposure, dof: L.dof ?? .8, mb: L.motionBlur ?? .35, shut: L.shutter, focusOf: c => c.position.distanceTo(focus)}, noPost: L.post === false};
}

let focus = null; export const setFocus = v => { if (focus) focus.copy(v); };   // focus follows a walking subject
// single hairs are far thinner than a shadow texel: the skin below them casts the shadow (much faster)
export function lightHair(scene) { scene.traverse(o => { if (o.isMesh && o.material && o.material.userData && o.material.userData.noRim && o.geometry.index && o.geometry.attributes.color && o.geometry.index.count > 9000) o.castShadow = false; }); }
export function lookRender(renderer, scene, cam, t, pose = null, shutter = 1 / 60) { time.value = t; if (S.look) { S.look.pose = pose && (x => { pose(x); time.value = x; }); S.look.shutter = S.look.shut ?? shutter; } if (S.noPost) { renderer.setRenderTarget(null); renderer.render(scene, cam); } else S.render(scene, cam, t, S.look); }
