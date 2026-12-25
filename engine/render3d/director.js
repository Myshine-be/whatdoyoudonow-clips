// CINEMATIC DIRECTOR (system 6 of 7): named camera shots for vertical 9:16 video, real lenses, smooth moves, handheld, rack focus, reveal.
// A preset is translated to plain numbers (from, to, look, lookTo, fov) BEFORE the world is built, so plants in the way are cleared as before.
//   cam: {preset: 'close_up', on: 'j', side: 25, up: 5, mm: 85, move: 'dolly_in', amount: 1, hand: .5, rack: {to: 'mom' | [x,y,z], at: .5}, frame: 1.2, top: .36}
// side = degrees round the person (0 = in front of the face, 90 = her left, 180 = behind); up = degrees above eye height; frame = metres of picture height.
const D2R = Math.PI / 180, add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => add(a, b, -1), len = a => Math.hypot(...a), mix = (a, b, k) => a + (b - a) * k, mix3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
export const lens = mm => 2 * Math.atan(18 / mm) / D2R;   // full-frame camera held upright: 36 mm picture height
export const SHOTS = {
  establishing: { frame: 16, mm: 24, up: 12, side: 30, top: .5, move: 'dolly_in', hand: 0 },
  wide:         { frame: 5.4, mm: 35, up: 4, side: 25, top: .42, move: 'dolly_in', hand: .15 },
  full:         { frame: 3.1, mm: 40, up: 3, side: 22, top: .30, move: 'dolly_in', hand: .2 },
  medium:       { frame: 1.75, mm: 50, up: 2, side: 22, top: .33, move: 'dolly_in', hand: .25 },
  close_up:     { frame: .82, mm: 85, up: 1, side: 20, top: .43, move: 'dolly_in', hand: .3 },
  extreme:      { frame: .34, mm: 100, up: 0, side: 14, top: .47, move: 'dolly_in', hand: .25 },
  over_shoulder:{ frame: 2.3, mm: 45, up: 9, side: 158, top: .46, move: 'dolly_in', hand: .3 },
  low_angle:    { frame: 2.7, mm: 28, up: -24, side: 24, top: .34, move: 'crane_up', hand: .2 },
  high_angle:   { frame: 4.2, mm: 35, up: 48, side: 30, top: .45, move: 'crane_down', hand: .1 },
  top_down:     { frame: 4.6, mm: 35, up: 86, side: 0, top: .5, move: 'crane_up', hand: 0 },
  tracking:     { frame: 3.0, mm: 40, up: 4, side: 38, top: .32, move: 'track', hand: .45 },
  dolly:        { frame: 2.4, mm: 45, up: 2, side: 90, top: .36, move: 'slide', hand: .1 },
  handheld:     { frame: 1.9, mm: 32, up: 1, side: 18, top: .36, move: 'dolly_in', hand: 1.4 },
  reveal:       { frame: 3.4, mm: 35, up: 5, side: 30, top: .38, move: 'reveal', hand: .1 },
  pov:          { frame: 3.0, mm: 26, move: 'dolly_in', hand: .8 },
};
// eye height above the feet per act, in figure metres (figure = 1.72 to the eyes)
const EYE = { sit: 1.37, lie: .24, lie_face: .2, carried: .24, crawl: .56, kneel: 1.28, crouch: .98, drink: .62, swim: .22, wake: .52, push_through: 1.66, treat: 1.33, climb: 1.68, fall: 1.1 };
export function eye(c, end = false) { const s = 1.3 * (c.scale || 1) * (c.zscale || 1), p = end && c.to ? c.to : c.at || [0, 0, 0], f = facing(c), h = (EYE[c.act] ?? 1.70), fw = c.act === 'crawl' ? .62 : c.act === 'lie' ? -.78 : c.act === 'wake' ? -.42 : c.act === 'swim' ? .62 : .08; return [p[0] + Math.sin(f) * fw * s, p[1] + h * s, p[2] + Math.cos(f) * fw * s]; }
export const facing = c => c.face !== undefined ? c.face * D2R : c.to ? Math.atan2(c.to[0] - (c.at || [0, 0, 0])[0], c.to[2] - (c.at || [0, 0, 0])[2]) : 0;
export function resolve(spec) {
  const q = spec.cam; if (!q || !q.preset) return spec; const S = SHOTS[q.preset]; if (!S) throw new Error('unknown camera preset ' + q.preset + ' (use ' + Object.keys(SHOTS).join(', ') + ')');
  const P = { ...S, ...q }, who = (spec.cast || []).find(c => (c.id || c.kind) === q.on), e0 = who ? eye(who) : Array.isArray(q.on) ? q.on : [0, 1.2, 0], e1 = who ? eye(who, true) : e0, face = (who ? facing(who) : (q.face || 0) * D2R) + (who && who.turn && (q.frame || S.frame) < 2 && q.preset !== 'pov' ? who.turn * .8 : 0), amt = P.amount ?? 1, fov = lens(P.mm), dist = P.frame / (2 * Math.tan(fov * D2R / 2)), a = face + P.side * D2R, el = P.up * D2R;
  if (who && P.frame < 1.2) { who.calm ??= .12; if (who.act === 'look') who.act = 'idle'; if (P.frame < .9) who.blink ??= false; }   // close-ups: she keeps her weight still, so the face stays in the frame
  const dir = [Math.sin(a) * Math.cos(el), Math.sin(el), Math.cos(a) * Math.cos(el)], right = [Math.cos(a), 0, -Math.sin(a)], drop = (.5 - P.top) * P.frame, aim = e => [e[0], e[1] - drop, e[2]], travel = P.move === 'track' || q.follow;
  if (q.preset === 'pov') { const f = [Math.sin(face), 0, Math.cos(face)], to = Array.isArray(q.look) ? q.look : add(add(e0, f, 6), [0, -.6, 0]); return { ...spec, cam: { ...q, fov, from: add(e0, f, .12), to: add(add(e1, f, .12), sub(to, e0).map(v => v / len(sub(to, e0))), .5 * amt), look: to, lookTo: q.lookTo || to, hand: P.hand, frame: 3, focus: to } }; }
  let l0 = aim(e0), l1 = aim(e1), A = add(travel || !who || !who.to ? l0 : mix3(l0, l1, .45), dir, dist), B = travel ? add(l1, dir, dist) : [...A];
  const m = P.move, k = .16 * amt; if (m === 'dolly_in') B = mix3(B, l1, k); else if (m === 'dolly_out') A = mix3(A, l0, k); else if (m === 'slide') { A = add(A, right, -.32 * P.frame * amt); B = add(B, right, .32 * P.frame * amt); } else if (m === 'crane_up') A = add(A, [0, -.22 * P.frame * amt, 0]); else if (m === 'crane_down') A = add(A, [0, .25 * P.frame * amt, 0]);
  else if (m === 'orbit') { const r = (s) => { const b = a + s * .28 * amt; return [Math.sin(b) * Math.cos(el), Math.sin(el), Math.cos(b) * Math.cos(el)]; }; A = add(l0, r(-1), dist); B = add(l1, r(1), dist); } else if (m === 'reveal') { A = add(A, right, -.85 * P.frame * amt); l0 = add(l0, right, -.62 * P.frame * amt); }
  const floor = q.floor ?? .12; A[1] = Math.max(A[1], floor + ((who && who.at) || [0, 0, 0])[1]); B[1] = Math.max(B[1], floor + ((who && who.at) || [0, 0, 0])[1]);
  return { ...spec, cam: { ...q, fov, from: A, to: B, look: l0, lookTo: l1, hand: P.hand, frame: P.frame, move: m, on: q.on } };
}
// smooth curve through points: cam.path = [[x,y,z], ..]
export function curve(P, k) { const n = P.length - 1, x = Math.min(n - 1e-6, Math.max(0, k * n)), i = Math.floor(x), t = x - i, p = j => P[Math.min(n, Math.max(0, j))]; return [0, 1, 2].map(c => { const a = p(i - 1)[c], b = p(i)[c], d = p(i + 1)[c], e = p(i + 2)[c]; return .5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t * t * t); }); }
const vn = (t, s) => { const i = Math.floor(t), f = t - i, h = n => { const q = Math.sin(n * 91.7 + s * 47.3) * 4375.5; return q - Math.floor(q); }, u = f * f * f * (f * (f * 6 - 15) + 10); return h(i) * (1 - u) + h(i + 1) * u - .5; };
// an operator breathing and correcting: slow drift + small tremor, scaled with the size of the picture. returns [x, y, roll]
export function handheld(t, amount, frame = 2) { const s = amount * frame * .022, n = (r, q) => vn(t * r, q); return [s * (1.6 * n(.55, 1) + .55 * n(1.9, 2) + .14 * n(6.5, 3)), s * (1.3 * n(.6, 4) + .6 * n(2.1, 5) + .16 * n(7.1, 6)), amount * .012 * (1.2 * n(.45, 7) + .4 * n(1.7, 8))]; }
// ---- quality: preview (fast check) / production (default) / cinematic (every picture = several moments of the shutter, real motion blur, finest edges) ----
export const QUALITY = {
  preview:    { sub: 1, bokeh: 0, shadow: 2048, mb: 0 },
  production: { sub: 2, bokeh: 28, shadow: 4096, mb: 0 },
  cinematic:  { sub: 5, bokeh: 56, shadow: 8192, mb: 0 },
};
export const shutter = 1 / 60;   // half of 1/30 s: the classic film shutter
export const pickQuality = (spec, url) => { const n = (spec.quality && (spec.quality.preset || spec.quality)) || url || 'production'; return { name: typeof n === 'string' ? n : 'production', ...(QUALITY[n] || QUALITY.production), ...(typeof spec.quality === 'object' ? spec.quality : {}) }; };
