// FACIAL ANIMATION SYSTEM (system 2 of 7): 29 muscles -> controls -> moods; blending, talking, breathing, blinking, small eye jumps.
// c.mood = name | c.moods = [[seconds, name, strength?], ..] | c.face = {brow_raise: .5, ..} on top | c.talk | c.gaze = [x, y] or [[s, x, y], ..]
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
export const rnd = a => { const q = Math.sin(a * 91.7) * 4375.5; return q - Math.floor(q); }, vn = (t, s) => { const i = Math.floor(t), f = sm(t - i); return rnd(i + s * 13.1) * (1 - f) + rnd(i + 1 + s * 13.1) * f; };
const both = (o) => { const r = {}; for (const k in o) if (k.endsWith('_')) { r[k.slice(0, -1) + 'L'] = o[k]; r[k.slice(0, -1) + 'R'] = o[k] * .94 + .02; } else r[k] = o[k]; return r; };   // never perfectly symmetric
export const CONTROLS = { squint: { slit_: 1 }, blink: { blink_: .92 }, jaw_open: { jaw: .8 }, lip_press: { press: .8 }, brow_raise: { browUp_: .9 }, brow_lower: { browDn_: .9 }, cheek_raise: { slit_: .4, smile: .3 }, nostril: { flare_: 1 }, eyes_wide: { wide_: .8 }, brow_worry: { browIn_: .9 }, snarl: { sneer_: .7, upperUp: .3 }, pucker: { pucker: .8 }, smile: { smile: .7 }, frown: { frown: .7 } };
export const MOODS = Object.fromEntries(Object.entries({
  neutral: {}, fear: { browIn_: .85, browUp_: .32, wide_: .6, stretch: .06, jaw: .22, neckTense: .15, flare_: .4 }, scream: { browIn_: .78, browDn_: .25, slit_: .2, jaw: .72, upperUp: .10, funnel: .12, neckTense: .25, flare_: .6, sneer_: .12 },
  pain: { browDn_: .72, browIn_: .52, slit_: .8, sneer_: .36, upperUp: .12, stretch: .2, jaw: .14, neckTense: .4 }, hurt: { browIn_: .62, browDn_: .3, slit_: .45, stretch: .08, jaw: .12 }, sad: { browIn_: .8, frown: .5, slit_: .2, press: .12 }, cry: { browIn_: 1, browDn_: .2, slit_: .6, frown: .6, lowerDown: .2, jaw: .10, flare_: .5 },
  exhausted: { browIn_: .28, blink_: .33, frown: .10, jaw: .11 }, determined: { browDn_: .52, slit_: .35, press: .45 }, confused: { browDnL: .45, browUpR: .55, browOutR: .4, slitL: .2, part: .06 }, surprise: { browUp_: .8, wide_: .7, jaw: .32, funnel: .08 }, relief: { smile: .32, browIn_: .35, slit_: .2, jaw: .08 },
  smile: { smile: .55, slit_: .25, part: .12 }, focus: { browDn_: .3, slit_: .3 }, whistle: { funnel: .32, jaw: 0, press: .12, slit_: .18, browUp_: .12 }, sleep: { blink_: 1, part: .06 }, disgust: { sneer_: .6, browDn_: .5, slit_: .45, upperUp: .25, frown: .25 }, hope: { browUp_: .35, browIn_: .4, wide_: .3, jaw: .08, smile: .12 }, dazed: { blink_: .22, browUp_: .12, jaw: .12 },
}).map(([k, v]) => [k, both(v)]));
const ACT = { scream: 'scream', fall: 'scream', crawl: 'pain', lie: 'hurt', carried: 'hurt', limp: 'pain', aim: 'focus', run: 'fear', swim: 'exhausted', drink: 'relief', treat: 'pain', climb: 'determined' }, ALIAS = { calm: 'neutral', angry: 'determined', dead: 'sleep' };
export function faceAt(T, t, c, seed = 0) {
  const act = c.act || 'idle', seq = c.moods || [[0, c.mood || ACT[act] || 'neutral']], M = {}; let k0 = 0; while (k0 + 1 < seq.length && seq[k0 + 1][0] <= t) k0++;
  const add = (nm, k) => { const q = MOODS[ALIAS[nm] || nm]; if (!q) throw new Error('unknown mood ' + nm); for (const x in q) M[x] = (M[x] || 0) + q[x] * k; };
  // every muscle group arrives at its own moment: eyes first, brows next, mouth last
  const lag = (x) => /wide|blink|slit/.test(x) ? 0 : /brow/.test(x) ? .05 : .11, cur = {}, mix_ = (nm, w) => { const q = MOODS[ALIAS[nm] || nm]; if (!q) throw new Error('unknown mood ' + nm); for (const x in q) cur[x] = (cur[x] || 0) + q[x] * w(x); };
  const at = seq[k0], str = at[2] ?? 1, f = x => k0 ? sm((t - at[0] - lag(x)) / .26) : 1; mix_(at[1], x => f(x) * str * (.9 + .16 * vn(T * 1.3, 1))); if (k0) mix_(seq[k0 - 1][1], x => (1 - f(x)) * (seq[k0 - 1][2] ?? 1)); Object.assign(M, cur);
  for (const k in c.face_ || {}) { const q = both(CONTROLS[k] || {}); for (const x in q) M[x] = (M[x] || 0) + q[x] * c.face_[k]; }
  for (const x in c.muscles || {}) M[x] = Math.max(M[x] || 0, c.muscles[x]);   // e.g. a swollen eye: {blinkR: .8}
  const mood = at[1], pant = .5 + .5 * Math.sin(T * (mood === 'scream' ? 7 : mood === 'fear' || mood === 'pain' || mood === 'cry' ? 4.2 : mood === 'exhausted' ? 3 : 2.2));
  M.jaw = (M.jaw || 0) * (mood === 'scream' ? .82 + .18 * pant + .06 * Math.sin(T * 31) : .55 + .75 * pant); M.flareL = (M.flareL || 0) + .22 * pant; M.flareR = (M.flareR || 0) + .22 * pant;
  for (const [x, s, a] of [['browInL', 3, .16], ['browInR', 4, .16], ['browDnL', 5, .10], ['browDnR', 6, .10], ['press', 8, .10], ['stretch', 9, .06], ['smile', 14, .06]]) M[x] = Math.max(0, (M[x] || 0) + a * (vn(T * 1.7, s) - .35));
  if (mood === 'cry') { const q = .12 * Math.sin(T * 13) * vn(T * 2, 21); M.lowerDown = (M.lowerDown || 0) + q; M.frown += q; }
  if (c.talk && (c.talk === true || (t >= c.talk[0] && t <= c.talk[1]))) { const sy = T * 6.2, a = Math.max(0, Math.sin(sy * Math.PI)) * (.55 + .45 * vn(sy, 11)), pause = vn(T * .8, 12) > .24 ? 1 : 0, w = vn(sy * .7, 13); M.jaw = (M.jaw || 0) + .34 * a * pause; M.funnel = (M.funnel || 0) + .5 * Math.max(0, w - .6) * pause; M.stretch = (M.stretch || 0) + .5 * Math.max(0, .4 - w) * pause; M.lowerDown = (M.lowerDown || 0) + .25 * a * pause; M.upperUp = (M.upperUp || 0) + .12 * a * pause; }
  const B = T + (c.blinkAt || 0), bn = Math.floor(B / 2.7), bt = B - bn * 2.7 - .5 - 1.4 * rnd(bn + seed), bl = c.blink !== false && bt > 0 && bt < .22 ? Math.sin(Math.PI * Math.min(1, bt / .22) ** .7) : 0, sn = Math.floor(T * 1.4 + .6 * Math.sin(T));
  let g = c.gaze || [0, 0]; if (Array.isArray(g[0])) { let i = 0; while (i + 1 < g.length && g[i + 1][0] <= t) i++; const k = i ? sm((t - g[i][0]) / .09) : 1, p = g[Math.max(0, i - 1)]; g = [p[1] + (g[i][1] - p[1]) * k, p[2] + (g[i][2] - p[2]) * k]; }
  const quiet = mood === 'dazed' ? .3 : 1, gx = g[0] + .16 * quiet * (rnd(sn + seed) - .5) + .012 * Math.sin(T * 23), gy = g[1] + .10 * quiet * (rnd(sn + 5 + seed) - .5);
  for (const s of 'LR') { M['blink' + s] = Math.min(.92, (M['blink' + s] || 0) * (1 - bl) + bl * .92 + Math.max(0, -gy) * .7 * (1 - bl)); M['wide' + s] = bl > .3 ? 0 : (M['wide' + s] || 0) + Math.max(0, gy) * .5; }
  for (const k in M) M[k] = cl(M[k], 0, 1.05); return { m: M, gaze: [gx, gy] };
}
