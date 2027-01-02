// WhatDoYouDoNow scene renderer.
// A scene is a JSON spec; draw(t) renders it at beat-progress t (0..1) and absolute seconds s.
// Canvas: viewBox 1920x1088 (rendered into the 16:9 panel). Ground line ~ y 900.
(function () {
  const W = 1920, H = 1088, GROUND = 900;
  const C = {
    ink: '#1d1f24', hero_hoodie: '#8a8f98', hero_cap: '#2f3d5c', skin: '#f4f1ea',
    pack: '#8a6a45', creature: '#5d6470', creature_dark: '#3c424c', blood: '#c0262d',
    yellow: '#f5c842', white: '#ffffff', road: '#4a4b55', building: '#3f3b55'
  };

  // ---------- helpers ----------
  function rng(seed) { let a = (seed | 0) + 0x6D2B79F5; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const lerp = (a, b, k) => a + (b - a) * k;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = { linear: k => k, in: k => k * k, out: k => 1 - (1 - k) * (1 - k), inout: k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2 };
  function mix(c1, c2, k) { const p = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); const a = p(c1), b = p(c2); return '#' + a.map((v, i) => Math.round(lerp(v, b[i], k)).toString(16).padStart(2, '0')).join(''); }
  const shade = (c, k) => k < 0 ? mix(c, '#000000', -k) : mix(c, '#ffffff', k);
  const g = (tf, inner, extra = '') => `<g transform="${tf}" ${extra}>${inner}</g>`;
  let _id = 0; const uid = p => p + (++_id);

  // ---------- skies ----------
  const SKIES = {
    day: ['#a9c6d8', '#e4ecef', null], overcast: ['#8f9aa3', '#c9cfd2', null],
    dusk: ['#5a3a3a', '#c27a52', '#e8a36a'], sunset: ['#3b2b4a', '#d0704a', '#f2b061'],
    dawn: ['#6c7d98', '#e9c9a2', '#f6dfb8'], night: ['#0c1220', '#1d2a40', null],
    darknight: ['#05070c', '#0e1420', null], storm: ['#3a4048', '#6b737b', null],
    interior: ['#2b2a33', '#3a3946', null], black: ['#000000', '#08090c', null],
    red: ['#2a0a0c', '#6b1a1c', '#a02a28']
  };
  function sky(p) {
    const s = Array.isArray(p.sky) ? p.sky : (SKIES[p.sky || 'day'] || SKIES.day);
    const id = uid('sky'), gid = uid('glow');
    let out = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s[0]}"/><stop offset="1" stop-color="${s[1]}"/></linearGradient>
      <radialGradient id="${gid}" cx="${p.glowX || 0.5}" cy="${p.glowY || 0.75}" r="0.6"><stop offset="0" stop-color="${s[2] || s[1]}" stop-opacity="${s[2] ? 0.85 : 0.35}"/><stop offset="1" stop-color="${s[2] || s[1]}" stop-opacity="0"/></radialGradient></defs>
      <rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="url(#${id})"/><rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="url(#${gid})"/>`;
    return out;
  }
  function stars(p, S) { const r = rng(p.seed || 7); let o = ''; for (let i = 0; i < (p.count || 130); i++) { const x = -300 + r() * (W + 600), y = -200 + r() * 800, a = 0.3 + 0.7 * Math.abs(Math.sin(S * (0.5 + r()) + i)); o += `<circle cx="${x}" cy="${y}" r="${1 + r() * 2.2}" fill="#fff" opacity="${a.toFixed(2)}"/>`; } return o; }
  function sun(p, S) { const r = p.r || 70, c = p.color || C.yellow; let rays = ''; if (p.rays !== false) for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + S * 0.15; rays += `<line x1="${Math.cos(a) * (r + 18)}" y1="${Math.sin(a) * (r + 18)}" x2="${Math.cos(a) * (r + 48)}" y2="${Math.sin(a) * (r + 48)}" stroke="${c}" stroke-width="8" stroke-linecap="round"/>`; }
    const sg = uid('sg'); return `<defs><radialGradient id="${sg}"><stop offset="0" stop-color="${c}" stop-opacity=".35"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient></defs><circle r="${r * 3}" fill="url(#${sg})"/>${rays}<circle r="${r}" fill="${c}"/>`; }
  function moon(p) { const r = p.r || 55; return `<circle r="${r * 2.4}" fill="#dfe6f0" opacity="0.08"/><circle r="${r}" fill="#e8ecf2"/><circle cx="${-r * .3}" cy="${-r * .2}" r="${r * .18}" fill="#cfd6e0"/><circle cx="${r * .35}" cy="${r * .3}" r="${r * .12}" fill="#cfd6e0"/>`; }
  function cloud(p) { const c = p.color || '#ffffff', o = p.opacity || 0.85, s = p.w || 260; return `<g opacity="${o}" fill="${c}"><ellipse cx="0" cy="0" rx="${s * .5}" ry="${s * .16}"/><circle cx="${-s * .18}" cy="${-s * .1}" r="${s * .16}"/><circle cx="${s * .08}" cy="${-s * .16}" r="${s * .21}"/><circle cx="${s * .28}" cy="${-s * .05}" r="${s * .13}"/></g>`; }

  // ---------- city ----------
  function skyline(p) {
    const r = rng(p.seed || 3), col = p.color || C.building, base = p.base || GROUND; let x = -320, o = '';
    const minH = p.minH || 180, maxH = p.maxH || 480;
    while (x < W + 320) {
      const w = 110 + r() * 150, h = minH + r() * (maxH - minH), gap = 8 + r() * 22;
      const bc = shade(col, (r() - .5) * 0.12);
      o += `<rect x="${x}" y="${base - h}" width="${w}" height="${h}" fill="${bc}"/>`;
      if (r() < .25) o += `<rect x="${x + w * .4}" y="${base - h - 40}" width="6" height="40" fill="${bc}"/>`;
      if (p.windows) { const lit = p.windows === 'lit'; for (let wy = base - h + 24; wy < base - 30; wy += 38) for (let wx = x + 14; wx < x + w - 24; wx += 30) { if (r() < .55) o += `<rect x="${wx}" y="${wy}" width="14" height="20" fill="${lit && r() < .3 ? '#f3d27a' : shade(bc, -0.25)}" opacity="0.9"/>`; } }
      x += w + gap;
    }
    return o;
  }
  function ground(p) {
    const col = p.color || C.road, y = p.y || GROUND; let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${col}"/>`;
    if (p.sidewalk !== false) o += `<rect x="-400" y="${y}" width="${W + 800}" height="14" fill="${shade(col, .12)}"/>`;
    if (p.markings) for (let x = -360; x < W + 400; x += 220) o += `<rect x="${x}" y="${y + 105}" width="120" height="10" fill="#d8d8d0" opacity="0.6"/>`;
    if (p.ash) { const r = rng(p.seed || 9); for (let i = 0; i < 26; i++) o += `<ellipse cx="${r() * W}" cy="${y + 30 + r() * (H - y - 40)}" rx="${30 + r() * 80}" ry="${8 + r() * 14}" fill="#2a2a2e" opacity="${0.25 + r() * 0.3}"/>`; }
    if (p.grass) o += `<rect x="-50" y="${y}" width="${W + 100}" height="18" fill="#6f8a55"/>`;
    return o;
  }
  // varied detailed houses
  function house(p) {
    const r = rng(p.seed || 1), style = p.style || ['gable', 'brick', 'siding', 'garage', 'cottage'][Math.floor(r() * 5)];
    const pal = ['#e9dcc0', '#c9d6c4', '#d8c1a6', '#c7cfd8', '#e6d3b3', '#b9c4b0'];
    const wall = p.color || (style === 'brick' ? '#b5553f' : pal[Math.floor(r() * pal.length)]);
    const roof = p.roof || ['#4b4f5c', '#3d5a4a', '#6b3f32', '#5a5148'][Math.floor(r() * 4)];
    const w = p.w || 360, h = p.h || 230, boarded = p.boarded, dark = p.dark;
    let o = '';
    if (style === 'garage') {
      o += `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wall}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<polygon points="${-w / 2 - 20},${-h} 0,${-h - 90} ${w / 2 + 20},${-h}" fill="${roof}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<rect x="${-w * .42}" y="${-h * .62}" width="${w * .46}" height="${h * .62}" fill="#d7d2c8" stroke="${C.ink}" stroke-width="3"/>`;
      for (let i = 1; i < 5; i++) o += `<line x1="${-w * .42}" y1="${-h * .62 + i * h * .124}" x2="${w * .04}" y2="${-h * .62 + i * h * .124}" stroke="#a9a397" stroke-width="2"/>`;
      o += door(w * .22, 0, wall, r) + win(w * .22, -h * .78, 46, 52, dark, boarded);
    } else {
      o += `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wall}" stroke="${C.ink}" stroke-width="3"/>`;
      if (style === 'brick') for (let y = -h + 14; y < 0; y += 16) for (let x = -w / 2 + ((y / 16) % 2 ? 0 : 14); x < w / 2 - 10; x += 28) o += `<rect x="${x}" y="${y}" width="24" height="12" fill="none" stroke="${shade(wall, -0.18)}" stroke-width="1.5"/>`;
      if (style === 'siding') for (let y = -h + 12; y < 0; y += 14) o += `<line x1="${-w / 2}" y1="${y}" x2="${w / 2}" y2="${y}" stroke="${shade(wall, -0.1)}" stroke-width="2"/>`;
      const rh = style === 'cottage' ? 150 : style === 'gable' ? 120 : 80;
      o += `<polygon points="${-w / 2 - 24},${-h} 0,${-h - rh} ${w / 2 + 24},${-h}" fill="${roof}" stroke="${C.ink}" stroke-width="3"/>`;
      if (style === 'gable' || style === 'cottage') o += win(0, -h - rh * .42, 44, 40, dark, boarded);
      if (r() < .5) o += `<rect x="${w * .22}" y="${-h - rh * .8}" width="34" height="70" fill="${shade(wall, -0.3)}" stroke="${C.ink}" stroke-width="3"/>`;
      o += door(0, 0, wall, r) + win(-w * .3, -h * .6, 70, 66, dark, boarded) + win(w * .3, -h * .6, 70, 66, dark, boarded);
      if (r() < .6) o += `<rect x="${-w * .3 - 46}" y="${-h * .6 + 40}" width="92" height="12" fill="${shade(wall, -0.3)}"/>`;
    }
    if (p.bush !== false) o += `<ellipse cx="${-w / 2 + 30}" cy="-14" rx="40" ry="24" fill="#5d7a4b" stroke="${C.ink}" stroke-width="2"/><ellipse cx="${w / 2 - 34}" cy="-12" rx="30" ry="20" fill="#6a8755" stroke="${C.ink}" stroke-width="2"/>`;
    return o;
  }
  function win(x, y, w, h, dark, boarded) {
    let o = `<rect x="${x - w / 2}" y="${y - h / 2}" width="${w}" height="${h}" fill="${dark ? '#1c1f26' : '#9fb4c4'}" stroke="${C.ink}" stroke-width="3"/><line x1="${x}" y1="${y - h / 2}" x2="${x}" y2="${y + h / 2}" stroke="${C.ink}" stroke-width="2"/><line x1="${x - w / 2}" y1="${y}" x2="${x + w / 2}" y2="${y}" stroke="${C.ink}" stroke-width="2"/>`;
    if (boarded) o += `<rect x="${x - w / 2 - 6}" y="${y - 12}" width="${w + 12}" height="12" fill="#9b7a52" stroke="${C.ink}" stroke-width="2" transform="rotate(-8 ${x} ${y})"/><rect x="${x - w / 2 - 6}" y="${y + 6}" width="${w + 12}" height="12" fill="#a8875e" stroke="${C.ink}" stroke-width="2" transform="rotate(6 ${x} ${y})"/>`;
    return o;
  }
  function door(x, y, wall, r) { const dc = ['#7a3b2e', '#2f4a5e', '#4b5d3a', '#5b4636'][Math.floor(r() * 4)]; return `<rect x="${x - 28}" y="${y - 96}" width="56" height="96" fill="${dc}" stroke="${C.ink}" stroke-width="3"/><circle cx="${x + 16}" cy="${y - 48}" r="4" fill="#d9c27a"/>`; }
  function tower(p) {
    const w = p.w || 380, h = p.h || 760, col = p.color || '#15161b'; let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${col}" stroke="#000" stroke-width="3"/>`;
    for (let y = -h + 20; y < -150; y += 34) for (let x = -w / 2 + 16; x < w / 2 - 20; x += 30) o += `<rect x="${x}" y="${y}" width="20" height="24" fill="${p.lit && (x * y) % 7 === 0 ? '#f3d27a' : '#262833'}"/>`;
    o += `<rect x="${-w / 2 - 10}" y="${-h - 14}" width="${w + 20}" height="16" fill="#0c0d10"/><rect x="${-4}" y="${-h - 70}" width="8" height="56" fill="#0c0d10"/>`;
    o += `<rect x="-78" y="-170" width="156" height="170" fill="#3d4450" stroke="#000" stroke-width="3"/><rect x="-66" y="-158" width="64" height="158" fill="#59616e"/><rect x="2" y="-158" width="64" height="158" fill="#59616e"/><rect x="-12" y="-100" width="4" height="40" fill="#cfd3d8"/><rect x="8" y="-100" width="4" height="40" fill="#cfd3d8"/>`;
    return o;
  }
  function tree(p) { const r = rng(p.seed || 4), s = p.size || 1, dead = p.dead; let o = `<rect x="-12" y="${-180 * s}" width="24" height="${180 * s}" fill="#5b4433" stroke="${C.ink}" stroke-width="2"/>`;
    if (dead) { o += `<path d="M0 ${-150 * s} L-70 ${-260 * s} M0 ${-120 * s} L80 ${-230 * s} M-40 ${-210 * s} L-90 ${-215 * s}" stroke="#5b4433" stroke-width="10" stroke-linecap="round" fill="none"/>`; return o; }
    const cols = ['#4f6e42', '#5d7d4b', '#456239']; for (let i = 0; i < 5; i++) o += `<circle cx="${(r() - .5) * 140 * s}" cy="${(-220 - r() * 90) * s}" r="${(60 + r() * 40) * s}" fill="${cols[i % 3]}" stroke="${C.ink}" stroke-width="2"/>`; return o; }
  function fence(p) { const w = p.w || 400; let o = `<rect x="${-w / 2}" y="-70" width="${w}" height="8" fill="#8b6c4a"/><rect x="${-w / 2}" y="-36" width="${w}" height="8" fill="#8b6c4a"/>`; for (let x = -w / 2; x <= w / 2; x += 40) o += `<rect x="${x - 6}" y="-96" width="12" height="96" fill="#a5835d" stroke="${C.ink}" stroke-width="2"/>`; return o; }
  function barricade(p) { const r = rng(p.seed || 5), w = p.w || 420; let o = ''; for (let i = 0; i < 9; i++) { const x = -w / 2 + r() * w, y = -20 - r() * 110, a = (r() - .5) * 60; o += `<rect x="${x - 70}" y="${y}" width="140" height="18" fill="${['#8b6c4a', '#6f5a44', '#9b8a72'][i % 3]}" stroke="${C.ink}" stroke-width="2" transform="rotate(${a} ${x} ${y})"/>`; } o += `<rect x="${-w / 2}" y="-60" width="90" height="60" fill="#4a5059" stroke="${C.ink}" stroke-width="2"/><rect x="${w / 2 - 110}" y="-74" width="110" height="74" fill="#6b4a3a" stroke="${C.ink}" stroke-width="2"/>`; return o; }

  // ---------- interiors ----------
  function room(p) {
    const r = rng(p.seed || 11), wall = p.wall || '#5b5f6b', floor = p.floor || '#6b5644', dark = p.dark;
    let o = `<rect width="${W}" height="${GROUND}" fill="${wall}"/><rect y="${GROUND}" width="${W}" height="${H - GROUND}" fill="${floor}"/>`;
    for (let x = 0; x < W; x += 120) o += `<line x1="${x}" y1="${GROUND}" x2="${x - 60}" y2="${H}" stroke="${shade(floor, -0.15)}" stroke-width="2"/>`;
    o += `<rect y="${GROUND - 18}" width="${W}" height="18" fill="${shade(wall, -0.25)}"/>`;
    // window
    o += `<g transform="translate(${p.windowX || 1450} 260)"><rect x="-170" y="0" width="340" height="300" fill="${p.windowSky || (dark ? '#141b2a' : '#a9c6d8')}" stroke="#2b2b2b" stroke-width="8"/><line x1="0" y1="0" x2="0" y2="300" stroke="#2b2b2b" stroke-width="6"/><line x1="-170" y1="150" x2="170" y2="150" stroke="#2b2b2b" stroke-width="6"/><rect x="-200" y="-20" width="70" height="350" fill="#7b4b4b" opacity=".9"/><rect x="130" y="-20" width="70" height="350" fill="#7b4b4b" opacity=".9"/></g>`;
    const items = p.items || ['sofa', 'lamp', 'shelf', 'rug', 'picture', 'table'];
    if (items.includes('picture')) o += `<rect x="330" y="260" width="180" height="130" fill="#d9c9a8" stroke="#3a2e22" stroke-width="10"/><path d="M345 370 L400 310 L440 350 L470 320 L495 370 Z" fill="#6f8a55"/>`;
    if (items.includes('shelf')) { o += `<rect x="760" y="360" width="300" height="540" fill="#6b4f39" stroke="${C.ink}" stroke-width="3"/>`; for (let y = 420; y < 900; y += 110) { o += `<rect x="770" y="${y}" width="280" height="10" fill="#4e3929"/>`; let bx = 780; while (bx < 1030) { const bw = 14 + r() * 18, bh = 50 + r() * 40; o += `<rect x="${bx}" y="${y - bh}" width="${bw}" height="${bh}" fill="${['#8c3b32', '#2f4a5e', '#c9a14a', '#4b5d3a', '#7a6a8a'][Math.floor(r() * 5)]}"/>`; bx += bw + 3; } } }
    if (items.includes('rug')) o += `<ellipse cx="560" cy="${GROUND + 110}" rx="380" ry="60" fill="#8a4a3c" opacity=".85"/><ellipse cx="560" cy="${GROUND + 110}" rx="320" ry="45" fill="none" stroke="#d9b36a" stroke-width="4" opacity=".7"/>`;
    if (items.includes('sofa')) o += `<g transform="translate(560 ${GROUND + 40})"><rect x="-300" y="-170" width="600" height="110" rx="20" fill="#4f6577" stroke="${C.ink}" stroke-width="3"/><rect x="-320" y="-90" width="640" height="90" rx="18" fill="#5c7487" stroke="${C.ink}" stroke-width="3"/><rect x="-340" y="-130" width="60" height="130" rx="16" fill="#4f6577" stroke="${C.ink}" stroke-width="3"/><rect x="280" y="-130" width="60" height="130" rx="16" fill="#4f6577" stroke="${C.ink}" stroke-width="3"/></g>`;
    if (items.includes('lamp')) o += `<g transform="translate(180 ${GROUND})"><rect x="-5" y="-330" width="10" height="330" fill="#2b2b2b"/><polygon points="-60,-330 60,-330 38,-420 -38,-420" fill="#e9dcc0" stroke="${C.ink}" stroke-width="3"/><ellipse cx="0" cy="-4" rx="50" ry="10" fill="#2b2b2b"/></g>`;
    if (items.includes('table')) o += `<g transform="translate(1250 ${GROUND + 60})"><rect x="-150" y="-120" width="300" height="20" fill="#7a5a40" stroke="${C.ink}" stroke-width="3"/><rect x="-130" y="-100" width="14" height="100" fill="#6b4f39"/><rect x="116" y="-100" width="14" height="100" fill="#6b4f39"/><rect x="-60" y="-160" width="40" height="40" fill="#c9cdd2" stroke="${C.ink}" stroke-width="2"/><rect x="20" y="-150" width="70" height="30" fill="#d8c48a" stroke="${C.ink}" stroke-width="2"/></g>`;
    if (dark) o += `<rect width="${W}" height="${H}" fill="#000" opacity="0.55"/>`;
    return o;
  }
  function stairwell(p) {
    const wall = p.wall || '#4a4d57', dark = p.dark; let o = `<rect width="${W}" height="${H}" fill="${wall}"/>`;
    for (let i = 0; i < 9; i++) { const x = 200 + i * 150, y = 980 - i * 95; o += `<rect x="${x}" y="${y}" width="${W}" height="${H}" fill="${shade(wall, -0.08 - i * 0.012)}" stroke="#25272d" stroke-width="3"/>`; }
    o += `<path d="M180 860 L1500 60" stroke="#9aa0a8" stroke-width="10"/>`; for (let i = 0; i < 10; i++) o += `<line x1="${250 + i * 140}" y1="${820 - i * 85}" x2="${250 + i * 140}" y2="${900 - i * 95}" stroke="#9aa0a8" stroke-width="5"/>`;
    if (p.floorNumber) o += `<rect x="1580" y="180" width="170" height="120" fill="#2a2c33" stroke="#c9ccd2" stroke-width="4"/><text x="1665" y="270" font-family="Anton" font-size="84" fill="#e6e6e6" text-anchor="middle">${p.floorNumber}</text>`;
    if (dark) o += `<rect width="${W}" height="${H}" fill="#000" opacity="0.6"/>`;
    return o;
  }
  function rooftop(p) { let o = `<rect y="${GROUND - 40}" width="${W}" height="${H}" fill="#55585f"/><rect y="${GROUND - 70}" width="${W}" height="30" fill="#6a6d74"/>`; o += `<rect x="1300" y="${GROUND - 230}" width="220" height="160" fill="#7a7d84" stroke="${C.ink}" stroke-width="3"/><rect x="1360" y="${GROUND - 200}" width="100" height="130" fill="#4a4d55"/>`; if (p.solar) for (let i = 0; i < 3; i++) o += `<g transform="translate(${300 + i * 230} ${GROUND - 120}) skewX(-18)"><rect width="200" height="90" fill="#1f3a66" stroke="#c9ccd2" stroke-width="4"/><line x1="100" y1="0" x2="100" y2="90" stroke="#c9ccd2" stroke-width="2"/><line x1="0" y1="45" x2="200" y2="45" stroke="#c9ccd2" stroke-width="2"/></g>`; return o; }

  // ---------- characters ----------
  function hero(p, S) {
    const pose = p.pose || 'stand', f = p.facing === 'left' ? -1 : 1, sp = p.speed || (pose === 'run' ? 9 : 5);
    let la = 0, ra = 0, bob = 0, ll = 0, rl = 0, lean = 0;
    if (pose === 'walk' || pose === 'run') { const a = Math.sin(S * sp) * (pose === 'run' ? 34 : 22); ll = a; rl = -a; la = -a * .9; ra = a * .9; bob = Math.abs(Math.sin(S * sp)) * (pose === 'run' ? -10 : -5); lean = pose === 'run' ? 10 : 2; }
    if (pose === 'scared') { la = -150; ra = 150; bob = Math.sin(S * 30) * 1.5; }
    if (pose === 'point') ra = 90;
    if (pose === 'hold') ra = 60;
    if (pose === 'crouch') { bob = 40; }
    if (pose === 'sit') { bob = 46; la = 20; ra = 40; }
    if (pose === 'raise') { ra = 140; }
    const leg = (a, x) => `<line x1="${x}" y1="0" x2="${x + Math.sin(a * Math.PI / 180) * 92}" y2="${Math.cos(a * Math.PI / 180) * 92}" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
    const arm = a => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * 70}" y2="${Math.cos(a * Math.PI / 180) * 70}" stroke="${C.ink}" stroke-width="7" stroke-linecap="round"/>`;
    let held = '';
    if (p.item) held = g(`translate(${Math.sin(ra * Math.PI / 180) * 70} ${Math.cos(ra * Math.PI / 180) * 70 + 4}) scale(.55)`, item({ kind: p.item }, S));
    let beam = '';
    if (p.flashlight) beam = `<polygon points="30,-140 ${f > 0 ? 900 : 900} ${-260} 900 ${40}" fill="#fff3b0" opacity="0.22"/>`;
    const body = `
      ${beam}
      <g transform="translate(0 ${bob}) rotate(${lean})">
        ${pose === 'sit' ? `<g><rect x="-50" y="4" width="110" height="14" fill="#6b4f39" stroke="${C.ink}" stroke-width="3"/><rect x="-46" y="18" width="10" height="28" fill="#5b4433"/><rect x="44" y="18" width="10" height="28" fill="#5b4433"/><rect x="-58" y="-110" width="12" height="128" fill="#6b4f39" stroke="${C.ink}" stroke-width="2"/></g>` : ''}
        ${pose === 'crouch' ? leg(54, 8) + leg(-54, -8) : pose === 'sit' ? leg(80, -8) + leg(70, 8) : leg(ll, -8) + leg(rl, 8)}
        <rect x="-44" y="-150" width="30" height="78" rx="8" fill="${C.pack}" stroke="${C.ink}" stroke-width="4"/>
        <rect x="-26" y="-160" width="52" height="162" rx="12" fill="${C.hero_hoodie}" stroke="${C.ink}" stroke-width="4" transform="translate(0 ${pose === 'crouch' ? 0 : 0})"/>
        <g transform="translate(0 -140)">${arm(la)}</g>
        <g transform="translate(6 -140)">${arm(ra)}${''}</g>
        <g transform="translate(0 -140)">${held}</g>
        <g transform="translate(0 -205)">
          <circle r="46" fill="${C.skin}" stroke="${C.ink}" stroke-width="4"/>
          <path d="M-47 -4 A47 47 0 0 1 47 -4 Z" fill="${C.hero_cap}" stroke="${C.ink}" stroke-width="4"/>
          <rect x="22" y="-12" width="48" height="12" rx="6" fill="${C.hero_cap}" stroke="${C.ink}" stroke-width="3"/>
          <circle cx="24" cy="10" r="5" fill="${C.ink}"/>
          ${pose === 'scared' ? `<ellipse cx="30" cy="32" rx="7" ry="9" fill="${C.ink}"/>` : `<line x1="18" y1="30" x2="34" y2="30" stroke="${C.ink}" stroke-width="3" stroke-linecap="round"/>`}
        </g>
      </g>`;
    return `<g transform="translate(0 -92) scale(${f} 1)">${body}</g>`;
  }
  function creature(p, S) {
    const pose = p.pose || 'stand', f = p.facing === 'left' ? -1 : 1, ph = (p.phase || 0), sp = p.speed || 4;
    const col = p.color || C.creature, dk = shade(col, -0.35);
    let ll = 0, rl = 0, la = 25, ra = -10, bob = 0, hunch = 18;
    if (pose === 'walk' || pose === 'run') { const a = Math.sin(S * sp + ph) * (pose === 'run' ? 32 : 18); ll = a; rl = -a; la = 30 + a * .6; ra = 30 - a * .6; bob = -Math.abs(Math.sin(S * sp + ph)) * 6; hunch = pose === 'run' ? 32 : 20; }
    if (pose === 'scream') { la = 160; ra = -160; hunch = -6; bob = Math.sin(S * 40 + ph) * 2; }
    if (pose === 'sleep') { return `<g transform="scale(${f} 1)"><ellipse cx="0" cy="-26" rx="90" ry="28" fill="${col}" stroke="${C.ink}" stroke-width="3"/><circle cx="80" cy="-40" r="30" fill="${col}" stroke="${C.ink}" stroke-width="3"/><path d="M-60 -10 Q-30 ${-4 + Math.sin(S * 2 + ph) * 3} 0 -10" stroke="${dk}" stroke-width="4" fill="none"/></g>`; }
    if (pose === 'dead') { return `<g transform="scale(${f} 1)"><ellipse cx="0" cy="-12" rx="85" ry="16" fill="${C.creature_dark}" stroke="${C.ink}" stroke-width="3"/><circle cx="85" cy="-18" r="22" fill="${C.creature_dark}" stroke="${C.ink}" stroke-width="3"/><line x1="-40" y1="-8" x2="-90" y2="10" stroke="${C.ink}" stroke-width="7"/><line x1="20" y1="-8" x2="60" y2="12" stroke="${C.ink}" stroke-width="7"/></g>`; }
    if (pose === 'crawl') { const a = Math.sin(S * sp + ph) * 14; return `<g transform="scale(${f} 1)"><ellipse cx="0" cy="-60" rx="80" ry="26" fill="${col}" stroke="${C.ink}" stroke-width="3"/><circle cx="90" cy="-66" r="30" fill="${col}" stroke="${C.ink}" stroke-width="3"/><line x1="50" y1="-50" x2="${70 + a}" y2="0" stroke="${col}" stroke-width="10" stroke-linecap="round"/><line x1="-50" y1="-50" x2="${-70 - a}" y2="0" stroke="${col}" stroke-width="10" stroke-linecap="round"/>${p.mouth ? `<ellipse cx="108" cy="-58" rx="9" ry="12" fill="#1a0a0a"/>` : ''}</g>`; }
    const lim = (a, len, w) => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * len}" y2="${Math.cos(a * Math.PI / 180) * len}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    return `<g transform="scale(${f} 1)"><g transform="translate(0 ${bob})">
      <g transform="translate(-8 -100)">${lim(ll, 100, 13)}</g><g transform="translate(8 -100)">${lim(rl, 100, 13)}</g>
      <g transform="rotate(${hunch} 0 -100)">
        <path d="M-24 -100 Q-30 -200 0 -215 Q30 -200 24 -100 Z" fill="${col}" stroke="${C.ink}" stroke-width="3"/>
        <g transform="translate(-2 -195)">${lim(la, 105, 11)}</g><g transform="translate(6 -195)">${lim(ra, 105, 11)}</g>
        <g transform="translate(6 -252)"><ellipse rx="34" ry="40" fill="${col}" stroke="${C.ink}" stroke-width="3"/>
          <path d="M8 -6 Q22 -10 30 -2" stroke="${dk}" stroke-width="4" fill="none"/>
          ${pose === 'scream' ? `<ellipse cx="14" cy="14" rx="13" ry="20" fill="#1a0a0a"/>` : `<path d="M4 18 Q16 24 28 16" stroke="${dk}" stroke-width="4" fill="none"/>`}
        </g>
      </g></g></g>`;
  }
  function horde(p, S) {
    const r = rng(p.seed || 21), n = p.count || 30, x0 = p.x0 ?? 0, x1 = p.x1 ?? W, y0 = p.y0 ?? GROUND - 40, y1 = p.y1 ?? GROUND + 140;
    const list = []; for (let i = 0; i < n; i++) list.push({ x: lerp(x0, x1, r()), y: lerp(y0, y1, r()), ph: r() * 6, f: r() < .5 ? 'left' : 'right' });
    list.sort((a, b) => a.y - b.y);
    return list.map(c => { const s = (p.size || .55) * (0.75 + (c.y - y0) / (y1 - y0 + 1) * 0.4); return g(`translate(${c.x} ${c.y}) scale(${s})`, creature({ pose: p.pose || 'walk', facing: p.facing || c.f, phase: c.ph, color: shade(C.creature, (r() - .5) * .2) }, S)); }).join('');
  }

  // ---------- vehicles & items ----------
  function car(p, S) {
    const col = p.color || '#f2f2f0', wreck = p.wreck, spin = (p.moving ? S * 12 : 0) * 57.3, f = p.facing === 'left' ? -1 : 1;
    const wheel = x => `<g transform="translate(${x} -34) rotate(${spin})"><circle r="38" fill="#2a2b30"/><circle r="20" fill="#c9ccd2"/><line x1="-18" y1="0" x2="18" y2="0" stroke="#7a7d84" stroke-width="4"/><line x1="0" y1="-18" x2="0" y2="18" stroke="#7a7d84" stroke-width="4"/></g>`;
    const body = wreck ? '#8a6a55' : col;
    let o = `<ellipse cx="0" cy="-2" rx="230" ry="14" fill="#000" opacity=".18"/>
      <path d="M-230 -40 L-230 -100 Q-220 -125 -150 -130 L-90 -195 Q-70 -210 40 -210 Q80 -208 120 -150 L200 -138 Q236 -130 236 -90 L236 -40 Z" fill="${body}" stroke="${C.ink}" stroke-width="4"/>
      <path d="M-80 -140 L-60 -190 L25 -192 L25 -140 Z" fill="#2c3340"/><path d="M40 -192 Q74 -190 104 -148 L40 -142 Z" fill="#2c3340"/>
      <line x1="-90" y1="-95" x2="-50" y2="-95" stroke="${shade(body, -0.3)}" stroke-width="4"/><line x1="40" y1="-95" x2="80" y2="-95" stroke="${shade(body, -0.3)}" stroke-width="4"/>
      <rect x="216" y="-112" width="22" height="14" rx="4" fill="#d93a3a"/><rect x="-236" y="-108" width="24" height="14" rx="4" fill="#fff4c4"/>`;
    if (wreck) o += `<path d="M-60 -180 L-20 -150 L-50 -130" stroke="#e8e8e8" stroke-width="3" fill="none"/><circle cx="120" cy="-70" r="14" fill="#5b3f30"/><circle cx="-150" cy="-60" r="18" fill="#5b3f30"/>`;
    if (p.headlights) o += `<polygon points="-236,-102 -900,-200 -900,40" fill="#fff3b0" opacity=".25"/>`;
    o += wheel(-140) + wheel(140);
    return `<g transform="scale(${-f} 1)">${o}</g>`;
  }
  function item(p, S = 0) {
    const k = p.kind;
    switch (k) {
      case 'fuel_can': return `<path d="M-50 0 L-50 -120 L20 -120 L50 -90 L50 0 Z" fill="#c8322c" stroke="${C.ink}" stroke-width="4"/><rect x="-30" y="-150" width="40" height="34" rx="6" fill="none" stroke="${C.ink}" stroke-width="8"/><rect x="30" y="-132" width="14" height="22" fill="#2b2b2b"/><rect x="-36" y="-80" width="70" height="40" fill="#e8d36a" opacity=".85"/>`;
      case 'flare': { const fl = 0.8 + 0.2 * Math.sin(S * 30); return `<rect x="-10" y="-100" width="20" height="100" rx="4" fill="#d1302b" stroke="${C.ink}" stroke-width="3"/><circle cx="0" cy="-108" r="${40 * fl}" fill="#ff5a3a" opacity=".35"/><circle cx="0" cy="-108" r="${16 * fl}" fill="#ffd27a"/>`; }
      case 'flares_box': return `<rect x="-70" y="-160" width="140" height="160" rx="10" fill="#f2f2f0" stroke="${C.ink}" stroke-width="4"/>${[-36, -12, 12].map(x => `<rect x="${x}" y="-120" width="18" height="70" fill="#c8322c" stroke="${C.ink}" stroke-width="2"/>`).join('')}<text x="0" y="-24" font-family="Poppins" font-weight="700" font-size="16" text-anchor="middle" fill="${C.ink}">ROAD FLARES</text>`;
      case 'lighter': return `<rect x="-18" y="-70" width="36" height="70" rx="6" fill="#2f6fd0" stroke="${C.ink}" stroke-width="3"/><rect x="-14" y="-84" width="28" height="16" fill="#c9ccd2" stroke="${C.ink}" stroke-width="2"/>`;
      case 'flashlight': return `<rect x="-60" y="-20" width="100" height="30" rx="8" fill="#2b2b2b"/><rect x="40" y="-28" width="30" height="46" rx="6" fill="#3d3d3d"/><circle cx="70" cy="-5" r="14" fill="#fff6c8"/>`;
      case 'oil_bottle': return `<rect x="-34" y="-130" width="68" height="130" rx="10" fill="#c9a14a" stroke="${C.ink}" stroke-width="3"/><rect x="-14" y="-160" width="28" height="32" fill="#2b2b2b"/><rect x="-26" y="-90" width="52" height="40" fill="#f2f2f0"/><text x="0" y="-64" font-family="Poppins" font-weight="700" font-size="16" text-anchor="middle" fill="${C.ink}">OIL</text>`;
      case 'work_lamp': return `<line x1="0" y1="-150" x2="-50" y2="0" stroke="#4a4a4a" stroke-width="5"/><line x1="0" y1="-150" x2="50" y2="0" stroke="#4a4a4a" stroke-width="5"/><line x1="0" y1="-150" x2="0" y2="0" stroke="#4a4a4a" stroke-width="5"/><g transform="translate(0 -170) rotate(-20)"><rect x="-34" y="-26" width="68" height="52" rx="6" fill="#e8b628" stroke="${C.ink}" stroke-width="3"/><rect x="-24" y="-16" width="48" height="32" fill="${p.on ? '#fffbe0' : '#e9e2c4'}"/></g>${p.on ? `<polygon points="10,-180 700,-420 700,60" fill="#fff6c8" opacity=".22"/>` : ''}`;
      case 'rc_car': return `<rect x="-60" y="-40" width="120" height="30" rx="8" fill="#2f6fd0" stroke="${C.ink}" stroke-width="3"/><rect x="-20" y="-62" width="40" height="24" rx="6" fill="#1f2a3a"/><circle cx="-36" cy="-8" r="14" fill="#222"/><circle cx="36" cy="-8" r="14" fill="#222"/><rect x="-4" y="-80" width="8" height="20" fill="#c9ccd2"/>${p.speaker ? `<path d="M70 -50 q14 10 0 20 M84 -60 q24 20 0 40" stroke="#f5c842" stroke-width="4" fill="none"/>` : ''}`;
      case 'backpack': return `<rect x="-50" y="-120" width="100" height="120" rx="20" fill="${C.pack}" stroke="${C.ink}" stroke-width="4"/><rect x="-34" y="-70" width="68" height="40" rx="8" fill="${shade(C.pack, -0.15)}" stroke="${C.ink}" stroke-width="3"/>`;
      case 'water': return `<rect x="-22" y="-110" width="44" height="110" rx="10" fill="#9fd0ea" stroke="${C.ink}" stroke-width="3" opacity=".9"/><rect x="-12" y="-128" width="24" height="20" fill="#2f6fd0"/>`;
      case 'can_food': return `<rect x="-36" y="-80" width="72" height="80" rx="6" fill="#c9ccd2" stroke="${C.ink}" stroke-width="3"/><rect x="-36" y="-60" width="72" height="40" fill="#c8322c"/>`;
      case 'battery': return `<rect x="-70" y="-90" width="140" height="90" rx="8" fill="#2b2d33" stroke="${C.ink}" stroke-width="3"/><rect x="-50" y="-104" width="22" height="14" fill="#c8322c"/><rect x="28" y="-104" width="22" height="14" fill="#c9ccd2"/><path d="M-6 -70 L-20 -40 L0 -40 L-10 -14 L20 -50 L0 -50 L10 -70 Z" fill="#f5c842"/>`;
      case 'radio': return `<rect x="-80" y="-90" width="160" height="90" rx="10" fill="#4a4d55" stroke="${C.ink}" stroke-width="3"/><circle cx="-36" cy="-45" r="26" fill="#2b2b2b"/><rect x="10" y="-70" width="56" height="20" fill="#9fd0a0"/><line x1="60" y1="-90" x2="90" y2="-170" stroke="#c9ccd2" stroke-width="5"/>`;
      case 'map': return `<polygon points="-90,-120 -30,-100 30,-120 90,-100 90,0 30,-20 -30,0 -90,-20" fill="#e9dcb0" stroke="${C.ink}" stroke-width="3"/><path d="M-70 -60 Q-20 -90 20 -50 T70 -70" stroke="#c8322c" stroke-width="4" fill="none" stroke-dasharray="8 6"/>`;
      case 'crowbar': return `<path d="M-90 0 L80 -140 Q96 -152 100 -130" stroke="#8a2a2a" stroke-width="12" fill="none" stroke-linecap="round"/>`;
      case 'rope': return `<ellipse rx="60" ry="22" cy="-22" fill="none" stroke="#c9a36a" stroke-width="10"/><ellipse rx="44" ry="16" cy="-22" fill="none" stroke="#b08a52" stroke-width="8"/>`;
      case 'solar_panel': return `<g transform="skewX(-15)"><rect x="-100" y="-90" width="200" height="90" fill="#1f3a66" stroke="#c9ccd2" stroke-width="4"/><line x1="0" y1="-90" x2="0" y2="0" stroke="#c9ccd2" stroke-width="2"/><line x1="-100" y1="-45" x2="100" y2="-45" stroke="#c9ccd2" stroke-width="2"/></g>`;
      case 'speaker': return `<rect x="-50" y="-110" width="100" height="110" rx="10" fill="#2b2b2b" stroke="${C.ink}" stroke-width="3"/><circle cx="0" cy="-70" r="18" fill="#555"/><circle cx="0" cy="-30" r="12" fill="#555"/>`;
      case 'knife': return `<g transform="scale(1.15)">${knife({ kr: -20 })}</g>`;
      case 'blood_drops': return [[-30, -10, 10], [10, -4, 14], [40, -16, 8], [-5, -30, 6]].map(([x, y, r]) => `<ellipse cx="${x}" cy="${y}" rx="${r * 1.4}" ry="${r}" fill="${C.blood}"/>`).join('');
      default: return `<rect x="-40" y="-80" width="80" height="80" fill="#888"/>`;
    }
  }
  function fire(p, S) {
    const s = p.size || 1; let o = `<ellipse cx="0" cy="0" rx="${120 * s}" ry="${20 * s}" fill="#ff7a2a" opacity=".3"/>`;
    for (let i = 0; i < 6; i++) { const ph = i * 1.7, h = (160 + 50 * Math.sin(S * 9 + ph)) * s, x = (i - 2.5) * 36 * s; o += `<path d="M${x - 30 * s} 0 Q${x - 20 * s} ${-h * .5} ${x + Math.sin(S * 7 + ph) * 12} ${-h} Q${x + 20 * s} ${-h * .5} ${x + 30 * s} 0 Z" fill="${i % 2 ? '#ff8c2a' : '#ffb63a'}" opacity=".92"/>`; }
    o += `<path d="M${-60 * s} 0 Q0 ${-90 * s} ${60 * s} 0 Z" fill="#ffe27a"/>`;
    if (p.glow !== false) { const gid = uid('fg'); o = `<defs><radialGradient id="${gid}"><stop offset="0" stop-color="#ff8a3a" stop-opacity=".35"/><stop offset="1" stop-color="#ff8a3a" stop-opacity="0"/></radialGradient></defs><circle r="${420 * s}" cy="${-80 * s}" fill="url(#${gid})"/>` + o; }
    return o;
  }
  function smoke(p, S) { let o = ''; for (let i = 0; i < 7; i++) { const k = ((S * 0.25 + i / 7) % 1); o += `<circle cx="${Math.sin(i * 2 + S) * 30 + k * 60}" cy="${-k * 500}" r="${40 + k * 90}" fill="#3a3a3e" opacity="${(0.45 * (1 - k)).toFixed(2)}"/>`; } return o; }
  function nest(p, S) {
    const r = rng(p.seed || 31), n = p.count || 7; let o = `<path d="M-420 0 Q-300 -60 -150 -30 Q0 -80 160 -30 Q300 -70 420 0 Z" fill="#3a2a2e" opacity=".9"/>`;
    for (let i = 0; i < n; i++) { const x = -330 + i * (660 / (n - 1)) + (r() - .5) * 30, h = 110 + r() * 60, pulse = 1 + 0.03 * Math.sin(S * 2.4 + i); const torn = p.torn && i === Math.floor(n / 2);
      o += `<g transform="translate(${x} -10) scale(${pulse})"><path d="M-46 0 Q-60 ${-h * .7} 0 ${-h} Q60 ${-h * .7} 46 0 Z" fill="${torn ? '#4a2f35' : '#8a6b70'}" stroke="#2a1a1e" stroke-width="3" opacity=".95"/>${torn ? `<path d="M-20 ${-h * .6} L0 ${-h * .35} L18 ${-h * .62}" stroke="#1a0a0a" stroke-width="6" fill="none"/>` : `<ellipse cx="-12" cy="${-h * .6}" rx="10" ry="18" fill="#b8999d" opacity=".6"/>`}</g>`; }
    for (let i = 0; i < 6; i++) o += `<path d="M${-380 + i * 150} -10 Q${-340 + i * 150} ${20 + r() * 20} ${-300 + i * 150} 0" stroke="#6b5257" stroke-width="5" fill="none" opacity=".8"/>`;
    return o;
  }
  function arm_closeup(p) { return `<rect x="-1000" y="-70" width="560" height="140" fill="#2f4ea0"/><path d="M-450 -70 L250 -50 Q300 -48 300 0 Q300 48 250 50 L-450 70 Z" fill="#f2d5bd" stroke="${C.ink}" stroke-width="4"/>
    <g transform="translate(330 0)"><rect x="-40" y="-70" width="150" height="140" rx="50" fill="#f2d5bd" stroke="${C.ink}" stroke-width="4"/>${[-50, -16, 18].map(y => `<rect x="80" y="${y}" width="70" height="30" rx="15" fill="#f2d5bd" stroke="${C.ink}" stroke-width="3"/>`).join('')}</g>
    ${p.wound ? `<path d="M-120 -16 L40 14" stroke="${p.healed ? '#d65a5a' : C.blood}" stroke-width="${p.healed ? 4 : 9}" stroke-linecap="round"/>` : ''}`; }
  function footprints(p) { let o = ''; for (let i = 0; i < (p.count || 8); i++) o += `<ellipse cx="${i * 70}" cy="${(i % 2) * 22}" rx="16" ry="9" fill="${p.color || '#3a1a1c'}" opacity="${0.9 - i * 0.08}"/>`; return o; }
  function puddle(p) { return `<ellipse rx="${p.w || 160}" ry="${(p.w || 160) * .18}" fill="${p.color || '#2a2016'}" opacity=".8"/><ellipse cx="-30" cy="-4" rx="${(p.w || 160) * .4}" ry="5" fill="#fff" opacity=".18"/>`; }
  function bigtext(p) { return `<text x="0" y="0" font-family="${p.font || 'Anton'}" font-size="${p.size || 150}" fill="${p.color || '#ffffff'}" text-anchor="middle" stroke="#000" stroke-width="${p.stroke ?? 8}" paint-order="stroke" letter-spacing="2">${esc(p.text || '')}</text>`; }
  function clockface(p) { const h = (p.hour || 3) % 12, m = p.minute || 0; const ha = (h + m / 60) * 30, ma = m * 6; return `<circle r="150" fill="#f2f2f0" stroke="${C.ink}" stroke-width="10"/>${Array.from({ length: 12 }, (_, i) => `<line x1="0" y1="-128" x2="0" y2="-110" stroke="${C.ink}" stroke-width="6" transform="rotate(${i * 30})"/>`).join('')}<line x1="0" y1="0" x2="0" y2="-80" stroke="${C.ink}" stroke-width="12" stroke-linecap="round" transform="rotate(${ha})"/><line x1="0" y1="0" x2="0" y2="-120" stroke="${C.ink}" stroke-width="7" stroke-linecap="round" transform="rotate(${ma})"/><circle r="10" fill="${C.ink}"/>`; }
  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
  function rect(p) { return `<rect x="${p.x0 || 0}" y="${p.y0 || 0}" width="${p.w || W}" height="${p.h || H}" rx="${p.rx || 0}" fill="${p.color || '#000'}" opacity="${p.opacity ?? 1}"/>`; }

  // ---------- Ep6+ assets ----------
  function daywalker(p, S) {
    // the newborn: small, smooth grey, no eyes/nose/mouth. poses: stand, walk, run, raise, climb
    const pose = p.pose || 'stand', f = p.facing === 'left' ? -1 : 1, sp = p.speed || 6, col = p.color || '#a3a7ae', dk = shade(col, -0.25);
    let ll = 0, rl = 0, la = -12, ra = 12, bob = 0, lean = 0;
    if (pose === 'walk' || pose === 'run') { const a = Math.sin(S * sp) * (pose === 'run' ? 34 : 20); ll = a; rl = -a; la = -a; ra = a; bob = -Math.abs(Math.sin(S * sp)) * 5; lean = pose === 'run' ? 12 : 3; }
    if (pose === 'raise') ra = 135 - Math.sin(S * 1.2) * 4;
    if (pose === 'raise_left') la = -170;
    if (pose === 'point') ra = 92;
    if (pose === 'hold') ra = 62;
    if (pose === 'cut') ra = 86 + Math.sin(S * 8) * 22;
    const held = p.item ? g(`translate(${14 + Math.sin(ra * Math.PI / 180) * 74} ${-140 + Math.cos(ra * Math.PI / 180) * 74}) scale(.5)`, item({ kind: p.item }, S)) : '';
    const lim = (a, len, w) => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * len}" y2="${Math.cos(a * Math.PI / 180) * len}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    const lim2 = (a, len, w) => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * len}" y2="${Math.cos(a * Math.PI / 180) * len}" stroke="${C.ink}" stroke-width="${w + 5}" stroke-linecap="round"/>` + lim(a, len, w);
    return `<g transform="scale(${f} 1)"><g transform="translate(0 ${bob}) rotate(${lean} 0 -70)">
      <g transform="translate(-7 -70)">${lim2(ll, 70, 11)}</g><g transform="translate(7 -70)">${lim2(rl, 70, 11)}</g>
      <path d="M-22 -70 Q-26 -150 0 -158 Q26 -150 22 -70 Z" fill="${col}" stroke="${C.ink}" stroke-width="3"/>
      <g transform="translate(-14 -140)">${lim2(la, 74, 9)}</g><g transform="translate(14 -140)">${lim2(ra, 74, 9)}</g>
      ${held}<g transform="translate(0 -196) rotate(${p.tilt || 0})"><ellipse rx="34" ry="40" fill="${col}" stroke="${C.ink}" stroke-width="3"/><ellipse cx="-10" cy="-14" rx="9" ry="12" fill="#fff" opacity=".18"/><path d="M-14 22 Q0 26 14 22" stroke="${dk}" stroke-width="2" fill="none" opacity=".5"/></g>
    </g></g>`;
  }
  function block(p) {
    // concrete apartment block (the fortress): 10 floors
    const floors = p.floors || 10, w = p.w || 420, fh = p.fh || 62, h = floors * fh + 40, col = p.color || '#8d9096';
    let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${col}" stroke="${C.ink}" stroke-width="3"/>`;
    for (let i = 0; i < floors; i++) { const y = -40 - (i + 1) * fh; o += `<line x1="${-w / 2}" y1="${y + fh}" x2="${w / 2}" y2="${y + fh}" stroke="${shade(col, -0.15)}" stroke-width="2"/>`;
      for (let k = 0; k < 4; k++) { const x = -w / 2 + 30 + k * ((w - 60) / 4); const lit = p.litTop && i === floors - 1 && k === 3; o += `<rect x="${x}" y="${y + 14}" width="${(w - 60) / 4 - 26}" height="${fh - 26}" fill="${lit ? '#f3d27a' : (p.dark ? '#20232a' : '#5f6f80')}" stroke="${C.ink}" stroke-width="2"/>`; } }
    o += `<rect x="-60" y="-110" width="120" height="110" fill="#3d4450" stroke="${C.ink}" stroke-width="3"/><path d="M-50 -100 L-10 -60 L-40 -40 L0 -10" stroke="#cfd3d8" stroke-width="2" fill="none"/>`;
    o += `<rect x="${w / 2 - 120}" y="${-h - 30}" width="100" height="30" fill="#1f3a66" stroke="#c9ccd2" stroke-width="3" transform="skewX(-15)"/><line x1="${-w / 2 + 40}" y1="${-h}" x2="${-w / 2 + 40}" y2="${-h - 60}" stroke="#555" stroke-width="4"/>`;
    if (p.ladder) o += `<g stroke="#b08a52" stroke-width="4">${[0, 1].map(k => `<line x1="${w / 2 + 6 + k * 24}" y1="${-h + fh * 1.2}" x2="${w / 2 + 6 + k * 24}" y2="${-p.ladderTo || -260}"/>`).join('')}${Array.from({ length: 22 }, (_, i) => { const y = -h + fh * 1.2 + i * ((h - fh * 1.2 - (p.ladderTo || 260)) / 21); return `<line x1="${w / 2 + 6}" y1="${y}" x2="${w / 2 + 30}" y2="${y}"/>`; }).join('')}</g>`;
    return o;
  }
  function garage(p) {
    const w = p.w || 520, h = p.h || 260; let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="#7d7f84" stroke="${C.ink}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) { const y = -h + 20 + i * (h / 3); o += `<rect x="${-w / 2 + 16}" y="${y}" width="${w - 32}" height="${h / 3 - 46}" fill="#2a2c31"/><rect x="${-w / 2}" y="${y + h / 3 - 26}" width="${w}" height="14" fill="#9a9ca1"/>`; }
    o += `<rect x="${-w / 2 - 6}" y="${-h - 18}" width="${w + 12}" height="18" fill="#9a9ca1" stroke="${C.ink}" stroke-width="2"/>`; return o;
  }
  function river(p, S) { const y = p.y0 || 940, col = p.color || '#6b5a3e'; let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${col}"/>`; for (let i = 0; i < 9; i++) { const yy = y + 20 + i * 16, off = (S * 30 + i * 90) % 240; o += `<path d="M${-240 + off} ${yy} ${Array.from({ length: 12 }, (_, k) => `q60 -6 120 0`).join(' ')}" stroke="#fff" stroke-width="2" fill="none" opacity=".12"/>`; } return o; }
  function field(p) { const y = p.y || GROUND, r = rng(p.seed || 41); let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${p.color || '#8a8a52'}"/>`; for (let i = 0; i < 14; i++) o += `<line x1="${-200 + i * 170}" y1="${H}" x2="${W / 2 + (i - 7) * 40}" y2="${y}" stroke="${shade(p.color || '#8a8a52', -0.2)}" stroke-width="5"/>`; for (let i = 0; i < 40; i++) o += `<line x1="${r() * W}" y1="${y + r() * (H - y)}" x2="${r() * W + 4}" y2="${y + r() * (H - y) - 14}" stroke="#6f7040" stroke-width="3"/>`; return o; }
  function mud_drawing(p) {
    // a building with N floors and a figure on the roof, scratched into mud (close-up)
    const n = p.floors || 10; let o = `<rect x="-1400" y="-900" width="2800" height="1800" fill="${p.mud || '#5a4632'}"/>`;
    const r = rng(7); for (let i = 0; i < 140; i++) o += `<circle cx="${(r() - .5) * 2600}" cy="${(r() - .5) * 1700}" r="${2 + r() * 8}" fill="#3e2f20" opacity=".5"/>`;
    const st = `stroke="#2a1d12" stroke-width="10" stroke-linecap="round" fill="none"`;
    o += `<path d="M-200 380 L-208 -250 L214 -262 L206 380" ${st}/><path d="M-230 -250 L236 -264" ${st}/>`;
    for (let i = 1; i < n; i++) { const y = 380 - i * 63; o += `<path d="M-204 ${y} L210 ${y - 5}" stroke="#2a1d12" stroke-width="5" stroke-linecap="round" opacity=".8"/>`;
      for (let k = 0; k < 4; k++) { const x = -175 + k * 98; o += `<rect x="${x}" y="${y + 14}" width="54" height="32" fill="none" stroke="#2a1d12" stroke-width="5" opacity=".85"/>`; } }
    o += `<path d="M-34 380 L-34 320 L36 320 L36 380" ${st}/>`;
    o += `<circle cx="20" cy="-325" r="24" ${st}/><path d="M20 -301 L20 -268 M-8 -292 L48 -288 M20 -268 L4 -258 M20 -268 L36 -258" ${st}/>`;
    o += `<path d="M260 200 q30 -20 60 0 M300 260 q30 -20 60 0" stroke="#2a1d12" stroke-width="6" fill="none" opacity=".6"/>`;
    return o;
  }
  function notebook(p) {
    const lines = p.lines || []; let o = `<rect x="-520" y="-330" width="1040" height="660" rx="16" fill="#3a2f28"/><rect x="-500" y="-310" width="490" height="620" fill="#f2ecd9"/><rect x="10" y="-310" width="490" height="620" fill="#f6f0de"/><line x1="0" y1="-310" x2="0" y2="310" stroke="#8a7a60" stroke-width="6"/>`;
    for (let y = -250; y < 300; y += 44) o += `<line x1="-480" y1="${y}" x2="-30" y2="${y}" stroke="#b9c8d8" stroke-width="2"/><line x1="30" y1="${y}" x2="480" y2="${y}" stroke="#b9c8d8" stroke-width="2"/>`;
    lines.forEach((l, i) => { const left = i < 6; o += `<text x="${left ? -470 : 40}" y="${-262 + (left ? i : i - 6) * 88}" font-family="Poppins" font-weight="700" font-size="34" fill="${l.red ? '#b3261e' : '#22252b'}">${esc(l.t || l)}</text>`; });
    return o;
  }
  function window_closeup(p, S) {
    let o = `<rect x="-960" y="-544" width="1920" height="1088" fill="${p.wall || '#4a4d57'}"/><rect x="-520" y="-420" width="1040" height="760" fill="${p.sky || '#1a2233'}" stroke="#2b2b2b" stroke-width="26"/><line x1="0" y1="-420" x2="0" y2="340" stroke="#2b2b2b" stroke-width="16"/>`;
    o += `<path d="M-440 -380 L-300 -240 M-200 -380 L-60 -240" stroke="#fff" stroke-width="6" opacity=".07"/>`;
    if (p.hand) o += `<g transform="translate(220 -60) rotate(-8)" fill="#8f949b" opacity=".75"><ellipse rx="60" ry="72"/>${[-44, -16, 12, 40].map((x, i) => `<rect x="${x - 10}" y="${-150 - (i === 1 || i === 2 ? 20 : 0)}" width="20" height="100" rx="10"/>`).join('')}<rect x="54" y="-40" width="18" height="70" rx="9" transform="rotate(40 60 0)"/></g>`;
    if (p.beam) o += `<circle r="${380 + Math.sin(S * 20) * 6}" fill="#fff6c8" opacity=".18"/>`;
    return o;
  }
  function barrel(p) { const c = p.color || '#2f5fa8'; let o = `<rect x="-60" y="-170" width="120" height="170" rx="14" fill="${c}" stroke="${C.ink}" stroke-width="3"/><rect x="-60" y="-120" width="120" height="8" fill="${shade(c, -0.25)}"/><rect x="-60" y="-56" width="120" height="8" fill="${shade(c, -0.25)}"/>`; o += p.open ? `<ellipse cx="0" cy="-170" rx="58" ry="12" fill="#1b2a40"/>` : `<ellipse cx="0" cy="-170" rx="60" ry="12" fill="${shade(c, .1)}" stroke="${C.ink}" stroke-width="2"/>`; return o; }
  function lid(p) { return `<ellipse rx="60" ry="14" fill="${shade(p.color || '#2f5fa8', .1)}" stroke="${C.ink}" stroke-width="2"/>`; }
  function beacon(p, S) { const on = Math.sin(S * (p.speed || 5) + (p.phase || 0)) > 0.2; return on ? `<circle r="70" fill="${p.color || '#fff3b0'}" opacity=".18"/><circle r="22" fill="${p.color || '#fff3b0'}" opacity=".45"/><circle r="9" fill="#fff"/>` : `<circle r="5" fill="#666"/>`; }
  function radio_glow(p, S) { return `<circle r="${170 + Math.sin(S * 14) * 10}" fill="#9fd0a0" opacity="${0.08 + 0.06 * Math.abs(Math.sin(S * 9))}"/>` + item({ kind: 'radio' }, S); }

  // ---------- Ep7+ assets ----------
  function rope_ladder(p) { // hanging rope ladder, top at (0,0), length h
    const h = p.h || 500, w = p.w || 46, n = Math.max(2, Math.round(h / Math.max(44, w * .75))); let o = `<g stroke="#b08a52" stroke-width="${p.sw || 6}" stroke-linecap="round"><line x1="${-w / 2}" y1="0" x2="${-w / 2}" y2="${h}"/><line x1="${w / 2}" y1="0" x2="${w / 2}" y2="${h}"/>`;
    for (let i = 1; i <= n; i++) o += `<line x1="${-w / 2}" y1="${i * h / (n + .5)}" x2="${w / 2}" y2="${i * h / (n + .5)}" stroke="#c9a36a"/>`; return o + '</g>'; }
  function silo(p) { // tall windowless concrete farm silo
    const w = p.w || 250, h = p.h || 640, col = p.color || '#a3a49f'; let o = `<path d="M${-w / 2} ${-h} Q${-w / 2} ${-h - 110} 0 ${-h - 120} Q${w / 2} ${-h - 110} ${w / 2} ${-h} Z" fill="${shade(col, -0.22)}" stroke="${C.ink}" stroke-width="4"/><rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${col}" stroke="${C.ink}" stroke-width="4"/><rect x="${w * .2}" y="${-h + 2}" width="${w * .3 - 2}" height="${h - 4}" fill="#000" opacity=".14"/>`;
    for (let y = -h + 50; y < -10; y += 58) o += `<rect x="${-w / 2 - 4}" y="${y}" width="${w + 8}" height="8" fill="${shade(col, -0.3)}"/>`;
    const r = rng(p.seed || 3); for (let i = 0; i < 9; i++) { const x = (r() - .5) * w * .85, y = -r() * h; o += `<path d="M${x} ${y} l${8 - r() * 16} ${40 + r() * 50}" stroke="#6d5a48" stroke-width="5" opacity=".35"/>`; }
    o += `<rect x="-26" y="${-h - 128}" width="52" height="16" fill="#3d4450" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.ladder) o += `<g transform="translate(${-w * .22} ${-h - 70})">${rope_ladder({ h: h + 50, w: 34, sw: 5 })}</g>`;
    return o; }
  function barn(p) { const w = p.w || 520, h = p.h || 250, col = p.color || '#8f3b30'; let o = `<polygon points="${-w / 2},0 ${-w / 2},${-h} ${-w * .3},${-h - 120} 0,${-h - 170} ${w * .3},${-h - 120} ${w / 2},${-h} ${w / 2},0" fill="${col}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -w / 2 + 26; x < w / 2; x += 26) o += `<line x1="${x}" y1="-4" x2="${x}" y2="${-h}" stroke="${shade(col, -0.2)}" stroke-width="3"/>`;
    o += `<path d="M${-w / 2 - 18} ${-h + 8} L${-w * .3} ${-h - 124} L0 ${-h - 176} L${w * .3} ${-h - 124} L${w / 2 + 18} ${-h + 8}" fill="none" stroke="#4b4f5c" stroke-width="16" stroke-linejoin="round"/><rect x="-85" y="-185" width="170" height="185" fill="#2a1a18" stroke="#e9dcc0" stroke-width="8"/><path d="M-85 0 L0 -185" stroke="#e9dcc0" stroke-width="7"/><rect x="-32" y="${-h - 100}" width="64" height="60" fill="#1c1f26" stroke="#e9dcc0" stroke-width="6"/>`; return o; }
  function bridge(p) { const w = p.w || 1500; let o = ''; for (const x of [-w * .33, 0, w * .33]) o += `<rect x="${x - 24}" y="0" width="48" height="260" fill="#6d6a66" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<g stroke="#7a4a34" stroke-width="14" fill="none"><path d="M${-w / 2} -190 L${w / 2} -190"/>`; const n = 8, d = w / n; for (let i = 0; i <= n; i++) o += `<path d="M${-w / 2 + i * d} 0 L${-w / 2 + i * d} -190"/>`; for (let i = 0; i < n; i++) o += `<path d="M${-w / 2 + i * d} ${i % 2 ? -190 : 0} L${-w / 2 + (i + 1) * d} ${i % 2 ? 0 : -190}" stroke-width="8"/>`; o += '</g>';
    for (let x = -w / 2, i = 0; x < w / 2; x += 46, i++) if (![6, 7, 15, 22].includes(i)) o += `<rect x="${x}" y="-12" width="42" height="20" fill="${i % 3 ? '#8b6c4a' : '#6f5a44'}" stroke="${C.ink}" stroke-width="2"/>`; return o; }
  function silo_top(p) { // standing on the dome: dome fills the lower part, farmland far below
    let o = `<ellipse cx="960" cy="1560" rx="1250" ry="700" fill="${p.color || '#7f807c'}" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = -5; i <= 5; i++) o += `<path d="M960 860 Q${960 + i * 130} 900 ${960 + i * 260} 1400" stroke="#62635f" stroke-width="5" fill="none"/>`;
    if (p.hatch !== false) o += `<g transform="translate(${p.hatchX || 960} 905)"><ellipse rx="150" ry="34" fill="#0b0b0e" stroke="#3d4450" stroke-width="12"/><path d="M-150 -6 Q-190 -120 -120 -165 L60 -175 Q110 -130 100 -26" fill="#5b636e" stroke="${C.ink}" stroke-width="4" opacity=".95"/></g>`; return o; }
  function silo_inside(p, S) { // hundreds of sacs on a round wall, light beam from the hatch
    let o = `<rect width="${W}" height="${H}" fill="#17151a"/>`; for (let i = 0; i < 10; i++) o += `<path d="M0 ${i * 120 - 20} Q960 ${i * 120 + 70} 1920 ${i * 120 - 20}" stroke="#2a272f" stroke-width="10" fill="none"/>`;
    const r = rng(p.seed || 17);
    for (let row = 0; row < 7; row++) for (let i = 0; i < 15; i++) { const x = 20 + i * 135 + (row % 2) * 60 + (r() - .5) * 20, y = 70 + row * 165 + Math.sin(Math.PI * x / W) * 60, ph = r() * 6, pu = 1 + .035 * Math.sin(S * (p.awake ? 9 : 2.4) + ph), glow = .35 + .35 * Math.sin(S * (p.awake ? 6 : 2.4) + ph), a = p.awake ? Math.sin(S * 11 + ph) * 5 : 0;
      o += `<g transform="translate(${x} ${y}) rotate(${a}) scale(${pu})"><path d="M0 -66 L0 -90" stroke="#5a4449" stroke-width="7"/><path d="M0 -70 Q54 -20 36 46 Q0 78 -36 46 Q-54 -20 0 -70 Z" fill="#84666b" stroke="#2a1a1e" stroke-width="3"/><ellipse cx="0" cy="-16" rx="15" ry="18" fill="#a3a7ae"/><path d="M-15 8 Q0 -2 15 8 L12 44 Q0 54 -12 44 Z" fill="#a3a7ae"/><circle cx="0" cy="20" r="8" fill="#ff4a3a" opacity="${glow.toFixed(2)}"/></g>`; }
    if (p.beam !== false) o += `<polygon points="820,-60 1100,-60 1420,1100 500,1100" fill="#fff3c4" opacity="${p.beamOp || .24}"/>`; return o; }
  function sac_closeup(p, S) { const pu = 1 + .02 * Math.sin(S * 3); return `<g transform="scale(${pu})"><path d="M0 -430 L0 -600" stroke="#5a4449" stroke-width="34"/><path d="M0 -440 Q330 -160 230 280 Q0 460 -230 280 Q-330 -160 0 -440 Z" fill="#93757a" stroke="#2a1a1e" stroke-width="8"/><ellipse cx="0" cy="-110" rx="96" ry="114" fill="#a9adb4" stroke="#5b5f66" stroke-width="4"/><path d="M-90 30 Q0 -20 90 30 L76 250 Q0 310 -76 250 Z" fill="#a9adb4" stroke="#5b5f66" stroke-width="4"/><path d="M-84 60 Q-120 180 -30 190 M84 60 Q120 180 30 190" stroke="#a9adb4" stroke-width="26" fill="none" stroke-linecap="round"/><circle cx="0" cy="110" r="${34 + 6 * Math.sin(S * 5)}" fill="#ff4a3a" opacity=".55"/><path d="M-150 -180 Q-200 0 -150 180" stroke="#fff" stroke-width="14" opacity=".14" fill="none"/><path d="M60 -330 Q130 -200 190 -60 M-60 -330 Q-110 -250 -140 -190" stroke="#6b4a50" stroke-width="7" fill="none"/></g>`; }
  function talker(p, S) { // the speaking creature: almost black, glowing veins, huge eyes with pupils, pointed ears
    const f = p.facing === 'left' ? -1 : 1, col = p.color || '#1f2228', b = Math.sin(S * 1.6) * 3, v = (.5 + .3 * Math.sin(S * 2.2)).toFixed(2);
    const L = (x1, y1, x2, y2, w) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#4a4f5c" stroke-width="${w + 4}" stroke-linecap="round"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    let o = L(-12, -150, -18, 0, 15) + L(12, -150, 18, 0, 15) + `<g transform="translate(0 ${b})">` + L(-26, -300, -62, -120, 11) + L(26, -300, 62, -120, 11);
    for (const s of [-1, 1]) for (const k of [-10, 0, 10]) o += `<line x1="${s * 62}" y1="-120" x2="${s * 64 + k}" y2="-66" stroke="${col}" stroke-width="5" stroke-linecap="round"/>`;
    o += `<path d="M-26 -140 Q-40 -310 0 -330 Q40 -310 26 -140 Z" fill="${col}" stroke="#4a4f5c" stroke-width="3"/><path d="M-12 -170 L-4 -220 L-14 -270 M10 -160 L4 -230 L16 -290" stroke="#ff5a3a" stroke-width="3" fill="none" opacity="${v}"/>
      <path d="M-44 -404 L-112 -428 L-46 -372 Z M44 -404 L112 -428 L46 -372 Z" fill="${col}" stroke="#4a4f5c" stroke-width="3"/><path d="M-50 -410 Q-52 -486 0 -488 Q52 -486 50 -410 Q46 -336 0 -326 Q-46 -336 -50 -410 Z" fill="${col}" stroke="#4a4f5c" stroke-width="3"/>
      <path d="M-8 -484 L-14 -456 L-4 -436 M18 -482 L26 -452 L16 -440 M-44 -372 L-30 -358 M44 -376 L32 -356" stroke="#ff5a3a" stroke-width="3" fill="none" opacity="${v}"/>
      <circle cx="-22" cy="-404" r="21" fill="#f4f1dc"/><circle cx="23" cy="-404" r="21" fill="#f4f1dc"/><circle cx="-20" cy="-402" r="6" fill="#000"/><circle cx="25" cy="-402" r="6" fill="#000"/><path d="M-3 -372 L-5 -366 M5 -372 L7 -366" stroke="#000" stroke-width="3"/><path d="M-22 -348 L-8 -351 L8 -347 L24 -351" stroke="#59606e" stroke-width="4" fill="none"/></g>`;
    return `<g transform="scale(${f} 1)">${o}</g>`; }
  function knife(p) { return `<g transform="rotate(${p.kr || 0})"><path d="M0 -8 L104 -8 Q134 -4 146 12 L0 12 Z" fill="#dfe3e8" stroke="${C.ink}" stroke-width="3"/><rect x="-74" y="-12" width="76" height="27" rx="8" fill="#5b3a28" stroke="${C.ink}" stroke-width="3"/><circle cx="-54" cy="1" r="4" fill="#c9a14a"/><circle cx="-26" cy="1" r="4" fill="#c9a14a"/></g>`; }
  function rope_closeup(p, S) { // window sill with the two ladder ropes; cut: 0,1,2; knife:true = sawing
    const cut = p.cut || 0, k = p.knife ? Math.sin(S * 14) * 50 : 0, sh = p.tight ? Math.sin(S * 22) * 7 : 0; let o = `<rect x="-960" y="-544" width="1920" height="1088" fill="${p.bg || '#0b101c'}"/><rect x="-960" y="-544" width="1920" height="300" fill="${p.wall || '#3a3d46'}"/><rect x="-960" y="-260" width="1920" height="44" fill="#6b6e75" stroke="${C.ink}" stroke-width="4"/>`;
    const rope = (x, isCut) => { const end = isCut ? -20 : 560; let q = `<line x1="${x}" y1="-300" x2="${x + (isCut ? 0 : sh)}" y2="${end}" stroke="#8d6c3e" stroke-width="40" stroke-linecap="${isCut ? 'butt' : 'round'}"/>`; for (let y = -290; y < end - 10; y += 30) q += `<line x1="${x - 18}" y1="${y + 16}" x2="${x + 18}" y2="${y}" stroke="#c9a36a" stroke-width="9"/>`; if (isCut) for (let i = -2; i <= 2; i++) q += `<line x1="${x + i * 8}" y1="${end - 4}" x2="${x + i * 15}" y2="${end + 34}" stroke="#c9a36a" stroke-width="5"/>`; return q + `<circle cx="${x}" cy="-300" r="40" fill="#b08a52" stroke="${C.ink}" stroke-width="4"/>`; };
    o += rope(-260, cut >= 1) + rope(260, cut >= 2); if (cut === 0) for (const y of [120, 360]) o += `<rect x="${-280 + sh}" y="${y}" width="560" height="30" rx="10" fill="#a5835d" stroke="${C.ink}" stroke-width="4"/>`;
    if (cut === 1) o += `<g transform="rotate(38 260 60)"><rect x="-240" y="120" width="520" height="30" rx="10" fill="#a5835d" stroke="${C.ink}" stroke-width="4"/></g>`;
    if (p.knife) { const x = cut >= 1 ? 260 : -260; o += `<g transform="translate(${x - 110 + k} 10) scale(2.1)">${knife({})}</g>`; o += `<g transform="translate(${x - 330 + k} 14)"><rect x="-420" y="-46" width="360" height="100" rx="30" fill="${C.hero_hoodie}" stroke="${C.ink}" stroke-width="5"/><rect x="-80" y="-56" width="180" height="116" rx="46" fill="${p.gray ? '#a3a7ae' : '#f2d5bd'}" stroke="${C.ink}" stroke-width="5"/></g>`; } return o; }
  function photo(p, S) { // old printed photo: you in front of your old house
    return `<g><rect x="-520" y="-370" width="1040" height="760" fill="#f6f2e6" stroke="${C.ink}" stroke-width="4"/><svg x="-480" y="-330" width="960" height="610" viewBox="0 0 960 610"><rect width="960" height="610" fill="#bcd6df"/><circle cx="840" cy="90" r="48" fill="#f5c842"/><g transform="translate(150 190)">${cloud({ w: 220 })}</g><rect y="470" width="960" height="140" fill="#7f9a62"/><g transform="translate(560 480) scale(1.25)">${house({ seed: 5, style: 'gable', color: '#ece3b4', roof: '#6b3f32' })}</g><g transform="translate(240 580) scale(1.25)">${hero({ pose: p.pose || 'stand' }, 0)}</g></svg>${p.crease !== false ? `<path d="M-520 -90 L520 -40" stroke="#b9ad93" stroke-width="4" opacity=".7"/><path d="M400 -370 L520 -250 L520 -370 Z" fill="#d9d0b8"/>` : ''}${p.smudge ? `<g transform="translate(-400 260) scale(.62) rotate(-20)" fill="#6b6f76" opacity=".6"><ellipse rx="50" ry="62"/>${[-40, -14, 12, 38].map(x => `<rect x="${x - 9}" y="-140" width="18" height="90" rx="9"/>`).join('')}</g>` : ''}</g>`; }
  function photo_row(p) { // framed photos lying on the floor in a straight line
    const cols = ['#a9c6d8', '#d8c1a6', '#c4d2b4', '#d9c27a', '#c7cfd8', '#e0b7a4']; let o = ''; const n = p.n || 6; for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 270, big = .3 + i * .052; o += `<g transform="translate(${x} 0)"><rect x="-112" y="-145" width="224" height="290" fill="#5b4433" stroke="${C.ink}" stroke-width="5"/><rect x="-92" y="-125" width="184" height="250" fill="${cols[i % 6]}"/><rect x="-92" y="70" width="184" height="55" fill="#7f9a62"/><g transform="translate(${i > 3 ? -34 : 0} 112) scale(${big})">${hero({}, 0)}</g>${i > 3 ? `<g transform="translate(46 112) scale(${big * .95})"><line x1="-10" y1="-90" x2="-10" y2="0" stroke="${C.ink}" stroke-width="7"/><line x1="10" y1="-90" x2="10" y2="0" stroke="${C.ink}" stroke-width="7"/><rect x="-28" y="-250" width="56" height="165" rx="12" fill="${i === 4 ? '#b5553f' : '#4b5d3a'}" stroke="${C.ink}" stroke-width="4"/><circle cy="-295" r="46" fill="${C.skin}" stroke="${C.ink}" stroke-width="4"/></g>` : ''}<path d="M-92 -125 L-20 -125 L-92 -30 Z" fill="#fff" opacity=".2"/></g>`; } return o; }
  function handprints(p) { const r = rng(p.seed || 4), n = p.count || 6, dx = p.dx || 170; let o = ''; for (let i = 0; i < n; i++) o += `<g transform="translate(${i * dx} ${(r() - .5) * 130}) rotate(${(r() - .5) * 50}) scale(${p.s || .5})" fill="${p.color || '#33363c'}" opacity="${(.8 - i * .05).toFixed(2)}"><ellipse rx="52" ry="62"/>${[-40, -14, 12, 38].map((x, k) => `<rect x="${x - 9}" y="${-135 - (k === 1 || k === 2 ? 18 : 0)}" width="18" height="90" rx="9"/>`).join('')}<rect x="48" y="-36" width="16" height="62" rx="8" transform="rotate(40 54 0)"/></g>`; return o; }
  function coal_map(p) { // charcoal map on the living-room wall. step: 1 building, 2 +river, 3 +circles, 4 +line
    const st = p.step || 4, s = `stroke="#1b1a1c" stroke-linecap="round" fill="none"`; let o = `<rect x="-1400" y="-900" width="2800" height="1800" fill="${p.wall || '#cfc3a6'}"/>`; for (let x = -1380; x < 1400; x += 90) o += `<line x1="${x}" y1="-900" x2="${x}" y2="900" stroke="#c2b594" stroke-width="10"/>`;
    o += `<path d="M-640 180 L-646 -230 L-470 -236 L-474 184 Z" ${s} stroke-width="14"/>`; for (let i = 1; i < 10; i++) o += `<path d="M-640 ${180 - i * 41} L-474 ${178 - i * 41}" ${s} stroke-width="6"/>`; o += `<circle cx="-556" cy="-290" r="20" ${s} stroke-width="10"/><path d="M-556 -270 L-556 -238" ${s} stroke-width="10"/>`;
    if (st >= 2) o += `<path d="M60 -440 Q170 -250 80 -60 T120 420" ${s} stroke-width="16"/><path d="M130 -440 Q240 -250 150 -60 T190 420" ${s} stroke-width="16"/>`;
    if (st >= 3) o += `<circle cx="-240" cy="-280" r="66" ${s} stroke-width="14"/><circle cx="-170" cy="290" r="66" ${s} stroke-width="14"/><circle cx="560" cy="60" r="92" fill="#1b1a1c"/><circle cx="560" cy="60" r="112" ${s} stroke-width="10"/>`;
    if (st >= 4) o += `<path d="M-440 60 L60 10 M170 6 L440 46" stroke="#8d1f1b" stroke-width="18" stroke-dasharray="46 26" stroke-linecap="round" fill="none"/><path d="M92 -50 L138 70 M120 -62 L166 58" ${s} stroke-width="9"/>`;
    return o; }
  function bed(p, S) { const b = Math.sin(S * 2) * 5; let o = `<rect x="-360" y="-300" width="40" height="300" fill="#5b4433" stroke="${C.ink}" stroke-width="4"/><rect x="330" y="-190" width="34" height="190" fill="#5b4433" stroke="${C.ink}" stroke-width="4"/><rect x="-340" y="-130" width="690" height="80" fill="#e6e0d2" stroke="${C.ink}" stroke-width="4"/><rect x="-316" y="-178" width="180" height="60" rx="24" fill="#f7f4ea" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.sleeper) o += `<g transform="translate(-200 -186)"><ellipse rx="64" ry="46" fill="${C.creature}" stroke="${C.ink}" stroke-width="4"/>${p.awake ? `<ellipse cx="-8" cy="-10" rx="13" ry="11" fill="#fff"/><ellipse cx="28" cy="-10" rx="13" ry="11" fill="#fff"/>` : `<path d="M-20 -8 q12 8 24 0 M16 -8 q12 8 24 0" stroke="#2b2f37" stroke-width="5" fill="none"/>`}${p.awake ? `<ellipse cx="12" cy="20" rx="15" ry="11" fill="#1a0a0a"/>` : `<path d="M-8 20 Q10 14 30 21" stroke="#2b2f37" stroke-width="5" fill="none"/>`}</g>`;
    o += `<path d="M-150 -60 L-150 ${p.sleeper ? -170 - b : -140} Q80 ${p.sleeper ? -270 - b : -155} 340 -140 L350 -40 L-150 -40 Z" fill="#4f6577" stroke="${C.ink}" stroke-width="4"/>`; if (p.sleeper) { o += `<line x1="-130" y1="-176" x2="-250" y2="-136" stroke="${C.creature}" stroke-width="16" stroke-linecap="round"/>`; for (let i = 0; i < 4; i++) o += `<line x1="-250" y1="-136" x2="${-312 + i * 9}" y2="${-146 + i * 17}" stroke="${C.creature}" stroke-width="7" stroke-linecap="round"/>`; } return o; }
  function nightstand(p) { return `<rect x="-80" y="-150" width="160" height="150" fill="#7a5a40" stroke="${C.ink}" stroke-width="4"/><rect x="${-66 - (p.open ? 10 : 0)}" y="${-132}" width="${132 + (p.open ? 20 : 0)}" height="50" fill="${p.open ? '#2a1d14' : '#8b6c4a'}" stroke="${C.ink}" stroke-width="4"/>${p.open ? `<rect x="-80" y="-98" width="160" height="44" fill="#8b6c4a" stroke="${C.ink}" stroke-width="4"/>` : ''}<circle cx="0" cy="${p.open ? -76 : -107}" r="7" fill="#d9c27a"/><rect x="-66" y="-46" width="132" height="34" fill="#8b6c4a" stroke="${C.ink}" stroke-width="3"/>`; }
  function curtains(p) { const c = p.color || '#7b4b4b'; let o = `<rect x="-220" y="-26" width="440" height="372" fill="${c}"/>`; for (let x = -200; x < 220; x += 34) o += `<line x1="${x}" y1="-20" x2="${x + 4}" y2="344" stroke="${shade(c, -0.22)}" stroke-width="7"/>`; return o + `<rect x="-236" y="-38" width="472" height="14" rx="7" fill="#3a2e22"/>`; }
  function house_stairs(p) { // wooden stairs going up to the right, n steps; mark = highlighted step
    const n = p.n || 13, sw = 92, sh = 56; let o = ''; for (let i = 0; i < n; i++) o += `<rect x="${i * sw}" y="${-(i + 1) * sh}" width="${(n - i) * sw + 500}" height="${sh + 2}" fill="${shade('#7a5a40', -i * .012)}" stroke="${C.ink}" stroke-width="3"/><rect x="${i * sw - 8}" y="${-(i + 1) * sh - 4}" width="${sw + 10}" height="12" fill="${p.mark === i + 1 ? '#d65a5a' : '#a5835d'}" stroke="${C.ink}" stroke-width="2"/>`;
    o += `<path d="M30 ${-sh - 190} L${n * sw} ${-n * sh - 190}" stroke="#5b4433" stroke-width="16" stroke-linecap="round"/>`; for (let i = 0; i < n; i++) o += `<line x1="${i * sw + 46}" y1="${-(i + 1) * sh}" x2="${i * sw + 46}" y2="${-(i + 1) * sh - 186}" stroke="#8b6c4a" stroke-width="8"/>`; return o; }
  function doorway(p) { // open front door seen from inside the hallway: bright daylight outside
    const gid = uid('dw'); return `<defs><radialGradient id="${gid}"><stop offset="0" stop-color="#fff6d0" stop-opacity=".5"/><stop offset="1" stop-color="#fff6d0" stop-opacity="0"/></radialGradient></defs><rect x="-170" y="-560" width="340" height="560" fill="${p.out || '#dfeaf0'}" stroke="#3a2e22" stroke-width="18"/><rect x="-160" y="-120" width="320" height="120" fill="#8fa873"/><rect x="-60" y="-120" width="120" height="120" fill="#c9c2b0"/><polygon points="170,-566 300,-610 300,40 170,0" fill="${p.door || '#7a3b2e'}" stroke="${C.ink}" stroke-width="4"/><circle cx="282" cy="-270" r="9" fill="#d9c27a"/><circle r="620" cy="-280" fill="url(#${gid})"/><polygon points="-170,0 170,0 420,190 -420,190" fill="#fff3c4" opacity=".28"/>`; }


  // ---------- Stories assets (stories/ — medieval / other eras). Added for the nightly STORIES run. ----------
  // person: villager of any era. outfit props: tunic, legs, hair, hat (none|hood|coif|crown|monk|helmet|cap|straw), dress, beard, skin, sick, pose, facing, item, bound
  function person(p, S) {
    const pose = p.pose || 'stand', f = p.facing === 'left' ? -1 : 1, sp = p.speed || (pose === 'run' ? 9 : 5);
    const tun = p.tunic || '#8a6a45', legc = p.legs || '#5b4a3a', hair = p.hair || '#4a3324', skin = p.sick ? '#d9dcc0' : (p.skin || '#f1d9bf');
    const dress = !!p.dress || p.hat === 'monk';
    if (pose === 'lie') return g('translate(0 -48) rotate(-90)', person(Object.assign({}, p, { pose: 'stand', facing: 'right' }), 0));
    let la = 0, ra = 0, bob = 0, ll = 0, rl = 0, lean = 0;
    if (pose === 'walk' || pose === 'run') { const a = Math.sin(S * sp) * (pose === 'run' ? 34 : 22); ll = a; rl = -a; la = -a * .9; ra = a * .9; bob = Math.abs(Math.sin(S * sp)) * (pose === 'run' ? -10 : -5); lean = pose === 'run' ? 10 : 2; }
    if (pose === 'scared') { la = -135; ra = 135; bob = Math.sin(S * 30) * 1.5; }
    if (pose === 'point') ra = 90;
    if (pose === 'hold') ra = 60;
    if (pose === 'raise') ra = 140;
    if (pose === 'cheer') { la = -135; ra = 135; bob = -Math.abs(Math.sin(S * 6)) * 10; }
    if (pose === 'cough') { ra = 165; lean = 8; bob = Math.abs(Math.sin(S * 14)) * 3; }
    if (pose === 'crouch') bob = 40;
    if (pose === 'kneel') { bob = 46; la = 20; ra = 30; }
    if (pose === 'sit') { bob = 52; la = 25; ra = 35; }
    if (pose === 'pull') { la = 85; ra = 95; lean = 18; ll = -26 + Math.sin(S * 3) * 4; rl = 24 - Math.sin(S * 3) * 4; bob = Math.abs(Math.sin(S * 3)) * 3; }
    if (pose === 'sleepwalk') { const a = Math.sin(S * 2.4) * 13; ll = a; rl = -a; la = 82; ra = 94; bob = Math.abs(Math.sin(S * 2.4)) * -3; }
    if (pose === 'dig') { const k = Math.sin(S * 3.2); ra = 58 + k * 26; la = 34 + k * 26; lean = 12 - k * 6; bob = 4; }
    if (p.bound) { la = 25; ra = -25; }
    const leg = (a, x) => `<line x1="${x}" y1="0" x2="${x + Math.sin(a * Math.PI / 180) * 92}" y2="${Math.cos(a * Math.PI / 180) * 92}" stroke="${legc}" stroke-width="12" stroke-linecap="round"/><line x1="${x}" y1="0" x2="${x + Math.sin(a * Math.PI / 180) * 92}" y2="${Math.cos(a * Math.PI / 180) * 92}" stroke="${C.ink}" stroke-width="3" stroke-linecap="round" opacity=".0"/>`;
    const arm = a => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * 72}" y2="${Math.cos(a * Math.PI / 180) * 72}" stroke="${C.ink}" stroke-width="15" stroke-linecap="round"/><line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * 64}" y2="${Math.cos(a * Math.PI / 180) * 64}" stroke="${tun}" stroke-width="9" stroke-linecap="round"/><circle cx="${Math.sin(a * Math.PI / 180) * 72}" cy="${Math.cos(a * Math.PI / 180) * 72}" r="8" fill="${skin}" stroke="${C.ink}" stroke-width="3"/>${p.chains ? `<circle cx="${Math.sin(a * Math.PI / 180) * 58}" cy="${Math.cos(a * Math.PI / 180) * 58}" r="10" fill="none" stroke="#4a4d54" stroke-width="8"/><path d="M${Math.sin(a * Math.PI / 180) * 58} ${Math.cos(a * Math.PI / 180) * 58 + 10} q8 20 0 40 q-8 20 0 40" stroke="#4a4d54" stroke-width="5" fill="none"/>` : ''}${p.rings ? `<circle cx="${Math.sin(a * Math.PI / 180) * 72}" cy="${Math.cos(a * Math.PI / 180) * 72}" r="5" fill="#e3b93a" stroke="${C.ink}" stroke-width="2"/>` : ''}`;
    let held = '';
    if (p.item) { const hx = Math.sin(ra * Math.PI / 180) * 72, hy = Math.cos(ra * Math.PI / 180) * 72; held = g(`translate(${hx} ${hy})`, handheld(p.item, S)); }
    let legs = '';
    if (pose === 'kneel') legs = `<line x1="-8" y1="0" x2="-8" y2="46" stroke="${legc}" stroke-width="12" stroke-linecap="round"/><line x1="-8" y1="46" x2="-70" y2="46" stroke="${legc}" stroke-width="12" stroke-linecap="round"/><line x1="10" y1="0" x2="40" y2="40" stroke="${legc}" stroke-width="12" stroke-linecap="round"/><line x1="40" y1="40" x2="40" y2="46" stroke="${legc}" stroke-width="12" stroke-linecap="round"/>`;
    else if (pose === 'sit') legs = `<line x1="-8" y1="0" x2="70" y2="40" stroke="${legc}" stroke-width="12" stroke-linecap="round"/><line x1="8" y1="0" x2="84" y2="34" stroke="${legc}" stroke-width="12" stroke-linecap="round"/>`;
    else if (pose === 'crouch') legs = leg(54, 8) + leg(-54, -8);
    else if (!dress) legs = leg(ll, -8) + leg(rl, 8);
    else legs = `<ellipse cx="${-14 + ll * .3}" cy="2" rx="16" ry="7" fill="#3a2a20"/><ellipse cx="${16 + rl * .3}" cy="2" rx="16" ry="7" fill="#3a2a20"/>`;
    const bodyH = dress ? 240 : 162;
    const torso = dress
      ? `<path d="M-26 -160 L26 -160 L${50} ${-2} L${-50} ${-2} Z" fill="${tun}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>`
      : `<path d="M-26 -160 L26 -160 L38 6 L-38 6 Z" fill="${tun}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/><rect x="-33" y="-84" width="66" height="10" fill="${p.belt || '#3a2a20'}"/>`;
    const deco = p.hat === 'crown' ? `<path d="M-26 -160 L26 -160 L40 -40 L-40 -40 Z" fill="none" stroke="#d9b23a" stroke-width="5"/>` : '';
    let head = `<circle r="44" fill="${skin}" stroke="${C.ink}" stroke-width="4"/>`;
    const hat = p.hat || 'none';
    if (hat === 'none' || hat === 'crown' || hat === 'straw') head += `<path d="M-46 0 A46 46 0 0 1 46 0 L46 -6 Q30 -18 14 -14 Q-10 -6 -46 6 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.longHair) head += `<path d="M-44 -6 Q-58 40 -36 70 L-20 30 Z" fill="${hair}" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'hood') head = `<path d="M-60 40 Q-62 -62 0 -62 Q62 -62 60 40 Z" fill="${p.hoodColor || tun}" stroke="${C.ink}" stroke-width="4"/><circle cx="6" r="38" fill="${skin}" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'coif') head += `<path d="M-48 14 Q-50 -54 0 -52 Q50 -54 48 14 L36 12 Q34 -34 0 -36 Q-34 -34 -36 12 Z" fill="#efe9dc" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'crown') head += `<path d="M-34 -30 L-34 -66 L-18 -48 L0 -72 L18 -48 L34 -66 L34 -30 Z" fill="#e3b93a" stroke="${C.ink}" stroke-width="4"/>`;
    if (hat === 'monk') head += `<path d="M-46 -2 A46 46 0 0 1 -30 -34 L30 -34 A46 46 0 0 1 46 -2 L40 -2 Q0 -18 -40 -2 Z" fill="${hair}" stroke="${C.ink}" stroke-width="3"/><path d="M-56 30 Q-62 66 0 70 Q62 66 56 30 Q30 52 0 52 Q-30 52 -56 30 Z" fill="${tun}" stroke="${C.ink}" stroke-width="4"/>`;
    if (hat === 'helmet') head += `<path d="M-50 -2 A50 50 0 0 1 50 -2 Z" fill="#9aa1a9" stroke="${C.ink}" stroke-width="4"/><rect x="-66" y="-6" width="132" height="10" rx="5" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'cap') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${p.capColor || '#7a2f2f'}" stroke="${C.ink}" stroke-width="4"/><path d="M20 -40 Q50 -70 40 -30" fill="${p.capColor || '#7a2f2f'}" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'straw') head += `<ellipse cy="-24" rx="70" ry="14" fill="#d9bf6a" stroke="${C.ink}" stroke-width="3"/><path d="M-36 -26 Q-30 -64 0 -64 Q30 -64 36 -26 Z" fill="#d9bf6a" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'bowler') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><ellipse cy="-22" rx="60" ry="11" fill="${p.capColor || '#2a2a30'}" stroke="${C.ink}" stroke-width="3"/><path d="M-36 -24 Q-36 -74 0 -74 Q36 -74 36 -24 Z" fill="${p.capColor || '#2a2a30'}" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'bonnet') head += `<path d="M-54 22 Q-60 -62 4 -60 Q56 -56 58 -6 L40 -4 Q36 -40 0 -42 Q-36 -40 -38 22 Z" fill="${p.capColor || '#c9b48a'}" stroke="${C.ink}" stroke-width="3"/><path d="M-30 30 L-46 70" stroke="${p.capColor || '#c9b48a'}" stroke-width="6"/>`;
    if (hat === 'fireman') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><path d="M-70 -14 Q0 -4 80 -20 L70 -30 Q0 -20 -64 -26 Z" fill="${p.capColor || '#2a2a30'}" stroke="${C.ink}" stroke-width="3"/><path d="M-38 -24 Q-36 -78 0 -78 Q38 -78 38 -24 Z" fill="${p.capColor || '#2a2a30'}" stroke="${C.ink}" stroke-width="3"/><rect x="18" y="-66" width="26" height="30" rx="4" fill="#c9a03a" stroke="${C.ink}" stroke-width="2"/>`;
    if (hat === 'beanie' || hat === 'headlamp') head += `<path d="M-48 -4 A48 50 0 0 1 48 -4 Z" fill="${p.capColor || '#a5423a'}" stroke="${C.ink}" stroke-width="4"/><rect x="-52" y="-16" width="104" height="18" rx="9" fill="${shade(p.capColor || '#a5423a', -.2)}" stroke="${C.ink}" stroke-width="3"/>${hat === 'headlamp' ? `<circle cx="42" cy="-10" r="60" fill="#fff2b0" opacity=".17"/><circle cx="42" cy="-10" r="13" fill="#fff6c8" stroke="${C.ink}" stroke-width="4"/>` : ''}`;
    if (hat === 'astro') head += `<circle r="64" fill="${p.visor || '#bfe0f5'}" opacity=".28" stroke="${C.ink}" stroke-width="5"/><path d="M-40 -36 Q-10 -56 20 -52" stroke="#fff" stroke-width="7" opacity=".7" fill="none" stroke-linecap="round"/><path d="M-60 26 Q0 74 60 26" fill="none" stroke="${p.capColor || '#e8e4dc'}" stroke-width="12"/>`;
    if (hat === 'police') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><path d="M-50 -14 Q-64 -62 0 -66 Q64 -62 50 -14 Z" fill="#26324e" stroke="${C.ink}" stroke-width="4"/><path d="M-48 -18 H50 L74 -4 Q30 -2 -46 -4 Z" fill="#141a2a" stroke="${C.ink}" stroke-width="3"/><circle cx="16" cy="-40" r="9" fill="#e3b93a" stroke="${C.ink}" stroke-width="2"/>`;
    if (hat === 'viking') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><path d="M-50 -10 Q-50 -66 0 -68 Q50 -66 50 -10 Z" fill="#8a9098" stroke="${C.ink}" stroke-width="4"/><rect x="-52" y="-18" width="104" height="12" rx="5" fill="#6f757d" stroke="${C.ink}" stroke-width="3"/><rect x="36" y="-14" width="9" height="36" rx="3" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/>`;
    if (hat === 'officer') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><path d="M-48 -16 Q-56 -58 0 -60 Q56 -58 48 -16 Z" fill="${p.capColor || '#1e2638'}" stroke="${C.ink}" stroke-width="4"/><path d="M-46 -18 H48 L72 -6 Q30 -4 -46 -6 Z" fill="#11141c" stroke="${C.ink}" stroke-width="3"/><circle cx="16" cy="-38" r="8" fill="#e3b93a" stroke="${C.ink}" stroke-width="2"/>`;
    if (hat === 'wig') head += `<path d="M-48 34 L-50 -6 A50 50 0 0 1 50 -10 Q40 -22 14 -18 Q-6 -14 -10 0 L-6 34 Z" fill="${p.hair && p.hair !== '#4a3324' ? p.hair : '#14100c'}" stroke="${C.ink}" stroke-width="4"/>`;
    if (hat === 'headband') head += `<path d="M-46 0 A46 46 0 0 1 46 0 L46 -6 Q30 -18 14 -14 Q-10 -6 -46 6 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><rect x="-47" y="-14" width="94" height="12" rx="5" fill="${p.capColor || '#f1ece0'}" stroke="${C.ink}" stroke-width="2"/>`;
    if (hat === 'nemes') head += `<path d="M-56 70 L-60 -10 Q-56 -60 0 -60 Q56 -60 52 -16 Q30 -20 12 -16 Q-6 -10 -8 10 L-12 70 Z" fill="#e3b93a" stroke="${C.ink}" stroke-width="4"/>${[-44, -30, -16].map(x => `<line x1="${x}" y1="-40" x2="${x - 4}" y2="66" stroke="#2f5aa0" stroke-width="6"/>`).join('')}<rect x="-54" y="-24" width="108" height="10" fill="#2f5aa0"/>`;
    if (hat === 'campaign') head += `<path d="M-46 -4 A46 46 0 0 1 46 -4 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/><ellipse cy="-22" rx="78" ry="13" fill="${p.capColor || '#8a7a4a'}" stroke="${C.ink}" stroke-width="3"/><path d="M-36 -24 L-26 -64 Q-12 -74 -4 -66 L0 -78 L4 -66 Q12 -74 26 -64 L36 -24 Z" fill="${p.capColor || '#8a7a4a'}" stroke="${C.ink}" stroke-width="3"/><rect x="-38" y="-34" width="76" height="8" fill="#3a2a20"/>`;
    if (hat === 'scarf') head += `<path d="M-52 24 Q-58 -60 2 -58 Q60 -56 54 6 L40 4 Q38 -36 0 -38 Q-36 -36 -38 24 Z" fill="${p.capColor || '#7a6a8a'}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.beard) head += `<path d="M-30 14 Q-26 62 10 64 Q40 60 44 14 Q20 30 -30 14 Z" fill="${p.beardColor || hair}" stroke="${C.ink}" stroke-width="3"/>`;
    const eyes = pose === 'scared' || p.shock ? `<circle cx="22" cy="2" r="7" fill="#fff" stroke="${C.ink}" stroke-width="2"/><circle cx="23" cy="2" r="3" fill="${C.ink}"/>` : (p.eyesClosed ? `<line x1="16" y1="6" x2="30" y2="6" stroke="${C.ink}" stroke-width="3"/>` : `<circle cx="24" cy="4" r="5" fill="${C.ink}"/>`);
    const brow = p.angry ? `<line x1="10" y1="-14" x2="34" y2="-6" stroke="${C.ink}" stroke-width="4" stroke-linecap="round"/>` : '';
    const mouth = pose === 'scared' || pose === 'cough' || p.shout ? `<ellipse cx="30" cy="28" rx="7" ry="9" fill="${C.ink}"/>` : p.smile ? `<path d="M16 24 Q27 34 38 24" stroke="${C.ink}" stroke-width="3" fill="none" stroke-linecap="round"/>` : `<line x1="18" y1="28" x2="34" y2="28" stroke="${C.ink}" stroke-width="3" stroke-linecap="round"/>`;
    if (p.glasses) head += `<circle cx="24" cy="3" r="14" fill="#dfeef5" stroke="${C.ink}" stroke-width="4"/><line x1="10" y1="2" x2="-38" y2="-2" stroke="${C.ink}" stroke-width="4"/>`;
    const spots = p.sick ? `<circle cx="-14" cy="40" r="6" fill="#5a3a4a"/><circle cx="6" cy="44" r="4" fill="#5a3a4a"/><circle cx="-26" cy="20" r="4" fill="#5a3a4a"/>` : '';
    const rope = p.bound ? `<path d="M-38 -110 L38 -110 M-38 -96 L38 -96" stroke="#c9a36a" stroke-width="7" stroke-linecap="round"/>` : '';
    const body = `
      <g transform="translate(0 ${bob}) rotate(${lean})">
        ${legs}
        ${p.cape ? `<path d="M-24 -158 L-70 -10 L-10 -20 Z" fill="${p.cape}" stroke="${C.ink}" stroke-width="4"/>` : ''}
        ${p.suit ? `<rect x="-62" y="-170" width="40" height="120" rx="10" fill="${p.packColor || '#d8dcde'}" stroke="${C.ink}" stroke-width="4"/>` : ''}
        ${Math.abs(la) > 100 ? '' : `<g transform="translate(-4 -140)">${arm(la)}</g>`}
        ${torso}${p.kilt ? `<path d="M-35 -86 L35 -86 L46 -6 L-46 -6 Z" fill="${p.kiltColor || '#f1ece0'}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/><path d="M8 -84 L22 -8" stroke="#c9c2b0" stroke-width="4"/><rect x="-36" y="-90" width="72" height="9" fill="${p.belt || '#c9a03a'}"/>` : ''}${p.collar ? `<path d="M-30 -160 Q0 -112 30 -160 L22 -160 Q0 -126 -22 -160 Z" fill="#2f7aa0" stroke="${C.ink}" stroke-width="3"/><path d="M-34 -158 Q0 -96 34 -158" stroke="#d9b23a" stroke-width="7" fill="none"/>` : ''}${p.toga ? `<path d="M-26 -160 L6 -160 L40 4 L-4 4 Z" fill="${p.togaColor || '#f4f0e6'}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>${p.stripe ? `<path d="M6 -160 L40 4" stroke="${p.stripe}" stroke-width="9"/>` : ''}` : ''}${deco}${rope}${p.lifejacket ? `<rect x="-34" y="-158" width="68" height="96" rx="10" fill="#efe9dc" stroke="${C.ink}" stroke-width="4"/><line x1="-34" y1="-126" x2="34" y2="-126" stroke="#9a9488" stroke-width="3"/><line x1="-34" y1="-96" x2="34" y2="-96" stroke="#9a9488" stroke-width="3"/>` : ''}
        ${Math.abs(ra) > 100 ? '' : `<g transform="translate(4 -140)">${arm(ra)}${held}</g>`}
        <g transform="translate(0 -202)">${head}${eyes}${brow}${mouth}${spots}</g>
        ${Math.abs(la) > 100 ? `<g transform="translate(-4 -140)">${arm(la)}</g>` : ''}${Math.abs(ra) > 100 ? `<g transform="translate(4 -140)">${arm(ra)}${held}</g>` : ''}
      </g>`;
    return `<g transform="translate(0 -92) scale(${f} 1)">${body}</g>`;
  }
  function handheld(k, S) {
    switch (k) {
      case 'torch': { const fl = 1 + .15 * Math.sin(S * 20); return `<line x1="0" y1="20" x2="0" y2="-90" stroke="#5b4433" stroke-width="10" stroke-linecap="round"/><g transform="translate(0 -95) scale(${.28 * fl})">${fire({ size: 1, glow: true }, S)}</g>`; }
      case 'pole': return `<line x1="-20" y1="20" x2="300" y2="-30" stroke="#7a5a3a" stroke-width="10" stroke-linecap="round"/><g transform="translate(300 -10)"><rect x="-30" y="-20" width="60" height="44" rx="6" fill="#a8763e" stroke="${C.ink}" stroke-width="3"/></g>`;
      case 'sword': return `<rect x="-4" y="-130" width="10" height="120" fill="#c9ccd2" stroke="${C.ink}" stroke-width="2"/><rect x="-22" y="-14" width="44" height="8" fill="#8a6a2a"/><rect x="-3" y="-8" width="8" height="24" fill="#5b4433"/>`;
      case 'staff': return `<line x1="0" y1="90" x2="0" y2="-150" stroke="#6b4f39" stroke-width="10" stroke-linecap="round"/>`;
      case 'bowl': return `<path d="M-30 -10 Q0 26 30 -10 Z" fill="#9a7048" stroke="${C.ink}" stroke-width="3"/><ellipse cy="-10" rx="30" ry="6" fill="#cfe6f0" stroke="${C.ink}" stroke-width="2"/>`;
      case 'cloth': return `<path d="M-10 -6 L30 -10 L34 40 L-8 46 Z" fill="#efe9dc" stroke="${C.ink}" stroke-width="3"/>`;
      case 'candle': { const fl = 1 + .2 * Math.sin(S * 18); return `<rect x="-7" y="-46" width="14" height="46" fill="#efe6c8" stroke="${C.ink}" stroke-width="2"/><ellipse cy="-58" rx="${6 * fl}" ry="${12 * fl}" fill="#ffcf5a"/><circle cy="-56" r="40" fill="#ffcf5a" opacity=".18"/>`; }
      case 'rat': return `<g transform="scale(.6) translate(0 30)">${rat({}, S)}</g>`;
      case 'cloak': return `<path d="M-10 0 Q40 -10 60 20 L50 110 Q10 120 -20 104 Z" fill="#a52a2a" stroke="${C.ink}" stroke-width="3"/>`;
      case 'soap': return `<rect x="-24" y="-18" width="48" height="30" rx="8" fill="#efe2b8" stroke="${C.ink}" stroke-width="3"/>`;
      case 'scroll': return `<rect x="-6" y="-40" width="60" height="70" fill="#efe2b8" stroke="${C.ink}" stroke-width="3"/><line x1="4" y1="-24" x2="44" y2="-24" stroke="#8a7a5a" stroke-width="3"/><line x1="4" y1="-10" x2="44" y2="-10" stroke="#8a7a5a" stroke-width="3"/><line x1="4" y1="4" x2="36" y2="4" stroke="#8a7a5a" stroke-width="3"/>`;
      case 'bucket': return `<path d="M-26 -10 L26 -10 L20 44 L-20 44 Z" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/><path d="M-26 -10 Q0 -40 26 -10" stroke="${C.ink}" stroke-width="3" fill="none"/>`;
      case 'shovel': return g('rotate(-34)', `<line x1="0" y1="-120" x2="0" y2="110" stroke="#a5835d" stroke-width="12" stroke-linecap="round"/><rect x="-26" y="-134" width="52" height="16" rx="8" fill="#6b4f39" stroke="${C.ink}" stroke-width="3"/><path d="M-30 104 H30 V160 Q26 194 0 206 Q-26 194 -30 160 Z" fill="#9aa1a9" stroke="${C.ink}" stroke-width="4"/>`);
      case 'torchlight': return `<polygon points="30,-14 560,-150 560,150 30,14" fill="#fff2b0" opacity=".26"/><rect x="-26" y="-12" width="50" height="24" rx="6" fill="#33363c" stroke="${C.ink}" stroke-width="3"/><rect x="22" y="-17" width="16" height="34" rx="4" fill="#d9a13a" stroke="${C.ink}" stroke-width="3"/>`;
      case 'torchdown': return g('rotate(40)', handheld('torchlight', S));
      case 'binoculars': return `<rect x="-14" y="-24" width="56" height="20" rx="6" fill="#26282e" stroke="${C.ink}" stroke-width="3"/><rect x="-14" y="0" width="56" height="20" rx="6" fill="#33363c" stroke="${C.ink}" stroke-width="3"/>`;
      case 'crowbar': return `<path d="M-10 60 L30 -110 Q40 -140 66 -128" stroke="#a5423a" stroke-width="13" fill="none" stroke-linecap="round"/>`;
      case 'mug': return `<rect x="-20" y="-36" width="42" height="46" rx="6" fill="#f4f0e6" stroke="${C.ink}" stroke-width="3"/>`;
      case 'letter': return `<rect x="-10" y="-50" width="80" height="56" fill="#fbf8ee" stroke="${C.ink}" stroke-width="3"/><path d="M-10 -50 L30 -20 L70 -50" stroke="${C.ink}" stroke-width="3" fill="none"/>`;
      case 'notepad': return `<rect x="-10" y="-58" width="64" height="78" rx="4" fill="#f6f0de" stroke="${C.ink}" stroke-width="4"/><path d="M2 -36 H42 M2 -20 H42 M2 -4 H32" stroke="#8a9ab0" stroke-width="4"/>`;
      case 'rifle': return g('rotate(-58)', `<rect x="-8" y="-150" width="12" height="200" rx="4" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="-5" y="-210" width="6" height="70" fill="#5a5e64" stroke="${C.ink}" stroke-width="2"/>`);
      case 'broom': return g('rotate(-30)', `<line x1="0" y1="-130" x2="0" y2="90" stroke="#a5835d" stroke-width="10" stroke-linecap="round"/><path d="M-30 90 L30 90 L44 160 L-44 160 Z" fill="#d9bf6a" stroke="${C.ink}" stroke-width="3"/>`);
      case 'wetsack': return g('translate(10 10)', `<rect x="-90" y="-70" width="180" height="80" rx="26" fill="#7a2a36" stroke="${C.ink}" stroke-width="4"/><ellipse cx="${(-40 + Math.sin(S * 5) * 4).toFixed(1)}" cy="${(24 + (S * 90) % 60).toFixed(1)}" rx="6" ry="9" fill="#8a1a2a"/>`);
      case 'milkcan': return g('translate(0 60) scale(.42)', milk_can({}, S));
      case 'sack': return g('translate(10 10)', `<rect x="-90" y="-70" width="180" height="70" rx="30" fill="#c4b693" stroke="${C.ink}" stroke-width="4"/>`);
      case 'wrench': return g('rotate(-20)', `<rect x="-6" y="-70" width="12" height="90" rx="5" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/><path d="M-18 -70 a18 18 0 1 1 36 0 l-8 0 l0 -14 l-20 0 l0 14 Z" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/>`);
      case 'tablet': return `<rect x="-34" y="-46" width="68" height="90" rx="8" fill="#2a2c32" stroke="${C.ink}" stroke-width="3"/><rect x="-27" y="-38" width="54" height="74" fill="#5fb0d8"/>`;
      case 'brush': return g('rotate(-40)', `<line x1="0" y1="20" x2="0" y2="-110" stroke="#c9ced2" stroke-width="9" stroke-linecap="round"/><rect x="-40" y="-140" width="80" height="34" rx="6" fill="#f5c842" stroke="${C.ink}" stroke-width="3"/>`);
      case 'patch': return `<rect x="-36" y="-36" width="72" height="72" rx="6" fill="#c9ced2" stroke="${C.ink}" stroke-width="3"/><path d="M-26 -10 H26 M-26 10 H26" stroke="#8a9098" stroke-width="4"/>`;
      case 'phone': return `<rect x="-14" y="-26" width="28" height="50" rx="5" fill="#1f2530" stroke="${C.ink}" stroke-width="2"/><rect x="-10" y="-21" width="20" height="38" fill="#7fb0d8"/>`;
      case 'lantern': return g('translate(0 46)', lantern({}, S));
      case 'egg': return `<ellipse cx="8" cy="-8" rx="22" ry="28" fill="#eef0de" stroke="${C.ink}" stroke-width="3"/>`;
      case 'bundle': return `<path d="M-10 -10 Q30 -40 70 -6 Q80 40 40 56 Q-10 60 -16 20 Z" fill="#c9b48a" stroke="${C.ink}" stroke-width="3"/><path d="M20 -24 Q30 -46 44 -26" stroke="${C.ink}" stroke-width="3" fill="none"/>`;
      case 'blanket': return `<path d="M-14 -16 Q30 -34 74 -14 L86 120 Q40 136 -8 122 Z" fill="#3f4f66" stroke="${C.ink}" stroke-width="3"/><path d="M14 -10 L20 118 M46 -14 L58 124" stroke="#2f3d52" stroke-width="4"/><circle cx="40" cy="132" r="5" fill="#9fc8da"/>`;
      case 'hose': return `<rect x="-6" y="-60" width="16" height="70" fill="#c9a03a" stroke="${C.ink}" stroke-width="2"/><path d="M2 10 Q-40 80 -10 160" stroke="#5b4433" stroke-width="14" fill="none"/>`;
      case 'needle': return `<line x1="-6" y1="-50" x2="6" y2="10" stroke="#c9ced2" stroke-width="5" stroke-linecap="round"/><circle cx="-5" cy="-46" r="4" fill="none" stroke="#c9ced2" stroke-width="2"/>`;
      case 'stone': return `<path d="M-24 -10 Q-20 -40 6 -40 Q32 -36 30 -8 Q24 16 0 14 Q-26 12 -24 -10 Z" fill="#2a2a30" stroke="${C.ink}" stroke-width="3"/>`;
      case 'oar': return `<line x1="-40" y1="-160" x2="40" y2="200" stroke="#8a6a45" stroke-width="12" stroke-linecap="round"/><path d="M30 160 L60 160 L64 260 L40 270 Z" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/>`;
      case 'axe': return `<line x1="0" y1="40" x2="0" y2="-110" stroke="#6b4f39" stroke-width="10" stroke-linecap="round"/><path d="M0 -110 Q40 -120 46 -80 Q30 -70 0 -76 Z" fill="#9aa1a9" stroke="${C.ink}" stroke-width="3"/>`;
      case 'shield': return `<circle cx="10" cy="0" r="56" fill="${'#a8322c'}" stroke="${C.ink}" stroke-width="4"/><circle cx="10" cy="0" r="14" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/>`;
      case 'cup': return `<path d="M-24 -40 L24 -40 L18 10 L-18 10 Z" fill="#7a5236" stroke="${C.ink}" stroke-width="3"/><ellipse cy="-40" rx="24" ry="6" fill="#5d8aa6" stroke="${C.ink}" stroke-width="2"/>`;
      case 'knife': return `<rect x="-4" y="-70" width="10" height="56" fill="#c9ccd2" stroke="${C.ink}" stroke-width="2"/><rect x="-6" y="-14" width="14" height="30" fill="#5b4433"/>`;
      case 'jar': return `<path d="M-30 -60 Q-52 -14 -28 30 L28 30 Q52 -14 30 -60 Z" fill="#b5653a" stroke="${C.ink}" stroke-width="3"/><rect x="-18" y="-76" width="36" height="20" fill="#9a5230" stroke="${C.ink}" stroke-width="3"/>`;
      case 'chisel': return `<line x1="-6" y1="20" x2="30" y2="-60" stroke="#b87333" stroke-width="9" stroke-linecap="round"/>`;
      case 'beam': return `<line x1="-120" y1="60" x2="260" y2="-90" stroke="#7a5236" stroke-width="18" stroke-linecap="round"/>`;
      case 'spear': return `<line x1="0" y1="90" x2="0" y2="-200" stroke="#6b4f39" stroke-width="9" stroke-linecap="round"/><path d="M-12 -196 L0 -240 L12 -196 Z" fill="#b87333" stroke="${C.ink}" stroke-width="3"/>`;
      case 'knotrope': return `<ellipse cx="20" cy="10" rx="46" ry="30" fill="none" stroke="#c9a36a" stroke-width="10"/><ellipse cx="20" cy="10" rx="30" ry="18" fill="none" stroke="#a8844a" stroke-width="8"/>`;
      case 'copperknife': return `<path d="M0 -8 L70 -4 Q84 0 70 4 L0 8 Z" fill="#b87333" stroke="${C.ink}" stroke-width="3"/><rect x="-34" y="-9" width="36" height="18" rx="5" fill="#5b4433"/>`;
      case 'rod': return `<line x1="-10" y1="30" x2="40" y2="-130" stroke="#8a6a45" stroke-width="8" stroke-linecap="round"/>`;
      case 'flask': return g('translate(10 20) scale(.45)', flask({}));
      case 'honeyjar': return g('translate(14 40) scale(.42)', honey_jar({}));
      case 'coinbag': return `<path d="M-14 -20 Q-40 30 0 44 Q40 30 14 -20 Z" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/><path d="M-16 -22 L16 -22" stroke="${C.ink}" stroke-width="4"/>`;
      case 'amphora': return g('translate(0 60) scale(.4)', amphora({}));
      default: return '';
    }
  }
  // cottage: medieval wattle-and-daub house with thatched roof. seed, w, h, wall, thatch, dark, door ('open'|'shut'|'boarded'), smoke
  function cottage(p, S) {
    const r = rng(p.seed || 3), w = p.w || 380, h = p.h || 190;
    const walls = ['#e6d8b4', '#dccca2', '#e9dfc6', '#d3c29a'], wall = p.wall || walls[Math.floor(r() * walls.length)];
    const th = p.thatch || ['#b99a52', '#a88a48', '#c2a35e'][Math.floor(r() * 3)], beam = '#5b4433';
    const rh = 150 + r() * 40;
    let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wall}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="${-w / 2}" y="${-h}" width="14" height="${h}" fill="${beam}"/><rect x="${w / 2 - 14}" y="${-h}" width="14" height="${h}" fill="${beam}"/><rect x="${-w / 2}" y="${-h * .55}" width="${w}" height="10" fill="${beam}"/>`;
    if (r() < .6) o += `<line x1="${-w / 2 + 14}" y1="${-h * .55}" x2="${-w * .18}" y2="${-h}" stroke="${beam}" stroke-width="10"/><line x1="${w / 2 - 14}" y1="${-h * .55}" x2="${w * .18}" y2="${-h}" stroke="${beam}" stroke-width="10"/>`;
    const dx = (r() - .5) * w * .3;
    const dc = p.dark ? '#1a140f' : '#6b4f39';
    if (p.door === 'open') o += `<rect x="${dx - 38}" y="-130" width="76" height="130" fill="#1a140f" stroke="${C.ink}" stroke-width="4"/>${p.lit ? `<rect x="${dx - 30}" y="-122" width="60" height="122" fill="#f2b46a" opacity=".7"/>` : ''}`;
    else o += `<rect x="${dx - 38}" y="-130" width="76" height="130" fill="${dc}" stroke="${C.ink}" stroke-width="4"/><line x1="${dx}" y1="-130" x2="${dx}" y2="0" stroke="${C.ink}" stroke-width="2"/>`;
    if (p.door === 'boarded') o += `<line x1="${dx - 50}" y1="-110" x2="${dx + 50}" y2="-40" stroke="#8a6a45" stroke-width="14"/><line x1="${dx + 50}" y1="-110" x2="${dx - 50}" y2="-40" stroke="#8a6a45" stroke-width="14"/>`;
    if (p.mark) o += `<path d="M${dx - 24} -100 L${dx + 24} -52 M${dx + 24} -100 L${dx - 24} -52" stroke="#e8e4da" stroke-width="10" stroke-linecap="round"/>`;
    const wx = dx < 0 ? w * .26 : -w * .26;
    o += `<rect x="${wx - 30}" y="${-h * .5 + 16}" width="60" height="46" fill="${p.lit ? '#f2b46a' : '#2a2018'}" stroke="${C.ink}" stroke-width="4"/><line x1="${wx}" y1="${-h * .5 + 16}" x2="${wx}" y2="${-h * .5 + 62}" stroke="${beam}" stroke-width="5"/>`;
    // thatch roof with rounded eaves
    o += `<path d="M${-w / 2 - 44} ${-h + 18} Q${-w / 2 - 30} ${-h - 10} ${-w * .18} ${-h - rh} L${w * .18} ${-h - rh} Q${w / 2 + 30} ${-h - 10} ${w / 2 + 44} ${-h + 18} Z" fill="${th}" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/>`;
    for (let i = 0; i < 9; i++) { const x = -w / 2 + i * w / 8; o += `<line x1="${x * .55}" y1="${-h - rh + 14}" x2="${x}" y2="${-h + 6}" stroke="${shade(th, -0.18)}" stroke-width="3"/>`; }
    o += `<path d="M${-w * .18} ${-h - rh} L${w * .18} ${-h - rh}" stroke="${shade(th, -0.3)}" stroke-width="14" stroke-linecap="round"/>`;
    if (p.smoke) { for (let i = 0; i < 4; i++) { const k = ((S * .25 + i / 4) % 1); o += `<circle cx="${w * .1 + Math.sin(k * 6 + i) * 16}" cy="${-h - rh - 20 - k * 200}" r="${18 + k * 34}" fill="#cfcac0" opacity="${(.5 * (1 - k)).toFixed(2)}"/>`; } }
    return o;
  }
  // church: small stone parish church with square bell tower. bell (swinging), w
  function church(p, S) {
    const st = p.color || '#b8b2a4', w = p.w || 520, sh = shade(st, -0.15);
    let o = `<rect x="${-w / 2}" y="-220" width="${w}" height="220" fill="${st}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${-w / 2 - 20},-220 ${-w * .1},-340 ${w / 2 + 20},-220" fill="#5a5148" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -w / 2 + 70; x < w / 2 - 40; x += 110) o += `<path d="M${x - 20} -90 L${x - 20} -150 Q${x} -180 ${x + 20} -150 L${x + 20} -90 Z" fill="#3a3a48" stroke="${C.ink}" stroke-width="3"/>`;
    // tower on the left
    const tx = -w / 2 - 70;
    o += `<rect x="${tx - 80}" y="-460" width="160" height="460" fill="${sh}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = tx - 80; x < tx + 80; x += 40) o += `<rect x="${x}" y="-490" width="24" height="32" fill="${sh}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M${tx - 34} -330 L${tx - 34} -400 Q${tx} -436 ${tx + 34} -400 L${tx + 34} -330 Z" fill="#1d1f24"/>`;
    const sw = p.bell ? Math.sin(S * 4) * 22 : 0;
    o += g(`translate(${tx} -396) rotate(${sw})`, `<path d="M-22 0 Q-22 -26 0 -28 Q22 -26 22 0 L28 54 L-28 54 Z" fill="#c9a23a" stroke="${C.ink}" stroke-width="3" transform="translate(0 0)"/>`);
    o += `<path d="M${tx - 30} 0 L${tx - 30} -90 Q${tx} -130 ${tx + 30} -90 L${tx + 30} 0 Z" fill="#5b4433" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<line x1="${-w * .1}" y1="-340" x2="${-w * .1}" y2="-400" stroke="${C.ink}" stroke-width="7"/><line x1="${-w * .1 - 20}" y1="-380" x2="${-w * .1 + 20}" y2="-380" stroke="${C.ink}" stroke-width="7"/>`;
    return o;
  }
  // manor: the lord's stone hall with a round tower and banner. banner color, lit
  function manor(p, S) {
    const st = p.color || '#a9a296', w = p.w || 700, bn = p.banner || '#2f4f8a';
    let o = `<rect x="${-w / 2}" y="-300" width="${w}" height="300" fill="${st}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -w / 2; x < w / 2; x += 50) o += `<rect x="${x}" y="-336" width="30" height="38" fill="${st}" stroke="${C.ink}" stroke-width="3"/>`;
    for (let y = -280; y < 0; y += 40) for (let x = -w / 2 + ((y / 40) % 2 ? 0 : 30); x < w / 2 - 20; x += 60) o += `<rect x="${x}" y="${y}" width="56" height="36" fill="none" stroke="${shade(st, -0.12)}" stroke-width="2"/>`;
    for (const x of [-w * .28, w * .28]) o += `<path d="M${x - 22} -170 L${x - 22} -230 Q${x} -256 ${x + 22} -230 L${x + 22} -170 Z" fill="${p.lit ? '#f2b46a' : '#2a2630'}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M-60 0 L-60 -140 Q0 -200 60 -140 L60 0 Z" fill="#5b4433" stroke="${C.ink}" stroke-width="4"/>`;
    const tx = w / 2 + 40;
    o += `<rect x="${tx - 90}" y="-520" width="180" height="520" fill="${shade(st, -0.08)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${tx - 110},-520 ${tx},-660 ${tx + 110},-520" fill="#4a4f5c" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="${tx - 16}" y="-420" width="32" height="60" fill="${p.lit ? '#f2b46a' : '#2a2630'}" stroke="${C.ink}" stroke-width="3"/>`;
    const wave = Math.sin(S * 4) * 10;
    o += `<line x1="${tx}" y1="-660" x2="${tx}" y2="-780" stroke="${C.ink}" stroke-width="6"/><path d="M${tx} -776 Q${tx + 50} ${-790 + wave} ${tx + 110} -770 L${tx + 110} -716 Q${tx + 50} ${-736 + wave} ${tx} -722 Z" fill="${bn}" stroke="${C.ink}" stroke-width="3"/>`;
    return o;
  }
  function well(p) { return `<ellipse cy="-4" rx="110" ry="24" fill="#6f6a60"/><rect x="-110" y="-110" width="220" height="106" fill="#9a9488" stroke="${C.ink}" stroke-width="4"/>${[-110, -56, -2, 52].map((x, i) => `<rect x="${x + (i % 2) * 8}" y="-110" width="50" height="34" fill="none" stroke="#7a756b" stroke-width="2"/>`).join('')}<ellipse cy="-110" rx="110" ry="22" fill="#2a2620" stroke="${C.ink}" stroke-width="4"/><rect x="-100" y="-300" width="16" height="190" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="84" y="-300" width="16" height="190" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><polygon points="-140,-290 0,-370 140,-290" fill="#7a5a3a" stroke="${C.ink}" stroke-width="4"/><line x1="0" y1="-290" x2="0" y2="-170" stroke="#c9a36a" stroke-width="4"/><g transform="translate(0 -150)">${handheld('bucket', 0)}</g>`; }
  // cauldron: iron pot over a fire, steam rising. fire:false for cold pot
  function cauldron(p, S) {
    let o = '';
    if (p.fire !== false) o += g('translate(0 0) scale(.55)', fire({ size: 1 }, S));
    o += `<line x1="-120" y1="0" x2="-80" y2="-230" stroke="#3a2a20" stroke-width="10"/><line x1="120" y1="0" x2="80" y2="-230" stroke="#3a2a20" stroke-width="10"/><line x1="-90" y1="-226" x2="90" y2="-226" stroke="#3a2a20" stroke-width="10"/>`;
    o += `<path d="M-100 -150 Q-100 -40 0 -40 Q100 -40 100 -150 Z" fill="#2b2b30" stroke="${C.ink}" stroke-width="4"/><ellipse cy="-150" rx="104" ry="20" fill="#3a3a42" stroke="${C.ink}" stroke-width="4"/><ellipse cy="-150" rx="86" ry="13" fill="${p.liquid || '#b9d3dc'}"/>`;
    if (p.steam !== false) for (let i = 0; i < 5; i++) { const k = ((S * .4 + i / 5) % 1); o += `<circle cx="${(i - 2) * 30 + Math.sin(k * 7 + i) * 14}" cy="${-170 - k * 220}" r="${14 + k * 30}" fill="#f2f2ee" opacity="${(.55 * (1 - k)).toFixed(2)}"/>`; }
    return o;
  }
  function rat(p, S) { const t = Math.sin(S * 8) * 6; const c = p.color || '#5a524c'; return `<path d="M-70 -20 Q-130 ${-30 + t} -160 ${-10 + t}" stroke="#b58f86" stroke-width="5" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="-30" rx="70" ry="34" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M50 -50 Q100 -36 96 -22 Q70 -10 40 -14 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><circle cx="40" cy="-60" r="16" fill="#b58f86" stroke="${C.ink}" stroke-width="3"/><circle cx="70" cy="-38" r="5" fill="#d02a2a"/><circle cx="96" cy="-24" r="5" fill="#d98a9a"/><line x1="-30" y1="0" x2="-34" y2="-6" stroke="${C.ink}" stroke-width="5"/><line x1="30" y1="0" x2="28" y2="-6" stroke="${C.ink}" stroke-width="5"/>`; }
  function rats(p, S) { const r = rng(p.seed || 5); let o = ''; for (let i = 0; i < (p.count || 6); i++) { const x = (p.x0 ?? -400) + r() * ((p.x1 ?? 400) - (p.x0 ?? -400)), y = r() * (p.dy || 60), s = (p.size || .5) * (0.8 + r() * .4), d = (r() < .5 ? -1 : 1); o += `<g transform="translate(${x + Math.sin(S * 2 + i) * 20} ${y}) scale(${s * d} ${s})">${rat(p, S + i)}</g>`; } return o; }
  // fleas: tiny dark dots jumping (use on cloak/close-ups)
  function fleas(p, S) { const r = rng(p.seed || 9); let o = ''; for (let i = 0; i < (p.count || 30); i++) { const x = (r() - .5) * (p.w || 400), y = (r() - .5) * (p.h || 200), j = Math.max(0, Math.sin(S * (3 + r() * 4) + i * 2)) * 18; o += `<ellipse cx="${x}" cy="${y - j}" rx="5" ry="4" fill="#2a1c14"/>`; } return o; }
  // handcart: two-wheeled wooden cart with sacks
  function cart(p, S) { const c = p.color || '#8a6a45'; const sp = p.moving ? S * 3 : 0; return `<rect x="-200" y="-150" width="340" height="70" fill="${c}" stroke="${C.ink}" stroke-width="4"/><line x1="140" y1="-120" x2="300" y2="-80" stroke="#5b4433" stroke-width="12" stroke-linecap="round"/>${p.load !== false ? `<ellipse cx="-110" cy="-170" rx="70" ry="40" fill="#cdbb8a" stroke="${C.ink}" stroke-width="3"/><ellipse cx="10" cy="-176" rx="70" ry="44" fill="#d8c79a" stroke="${C.ink}" stroke-width="3"/>${p.cloak ? `<path d="M-60 -200 Q0 -230 80 -190 L90 -150 L-70 -150 Z" fill="#a52a2a" stroke="${C.ink}" stroke-width="3"/>` : ''}` : ''}<g transform="translate(-30 -60) rotate(${sp * 57})"><circle r="58" fill="none" stroke="#5b4433" stroke-width="12"/>${[0, 45, 90, 135].map(a => `<line x1="${Math.cos(a * Math.PI / 180) * -56}" y1="${Math.sin(a * Math.PI / 180) * -56}" x2="${Math.cos(a * Math.PI / 180) * 56}" y2="${Math.sin(a * Math.PI / 180) * 56}" stroke="#5b4433" stroke-width="6"/>`).join('')}<circle r="12" fill="#3a2a20"/></g>`; }
  // ship: medieval cog with one square sail, on water line y=0. sail color, flag
  function ship(p, S) { const bob = Math.sin(S * 1.6) * 6, rl = Math.sin(S * 1.2) * 1.5; const sl = p.sail || '#e8dcc0'; return g(`translate(0 ${bob}) rotate(${rl})`, `<path d="M-300 -110 L300 -110 L250 0 L-250 0 Z" fill="#6b4a32" stroke="${C.ink}" stroke-width="5"/><rect x="-300" y="-150" width="90" height="40" fill="#6b4a32" stroke="${C.ink}" stroke-width="4"/><rect x="210" y="-150" width="90" height="40" fill="#6b4a32" stroke="${C.ink}" stroke-width="4"/>${[-200, -100, 0, 100, 200].map(x => `<line x1="${x}" y1="-108" x2="${x * .85}" y2="-4" stroke="#4a3020" stroke-width="3"/>`).join('')}<line x1="0" y1="-110" x2="0" y2="-560" stroke="#4a3020" stroke-width="14"/><path d="M-170 -520 Q0 -470 170 -520 L170 -220 Q0 -190 -170 -220 Z" fill="${sl}" stroke="${C.ink}" stroke-width="4"/>${p.cross ? `<path d="M0 -480 L0 -240 M-90 -370 L90 -370" stroke="#a52a2a" stroke-width="20"/>` : ''}<line x1="0" y1="-560" x2="70" y2="-545" stroke="${p.flag || '#a52a2a'}" stroke-width="18"/>`); }
  function sea(p, S) { const y = p.top ?? 820, c = p.color || '#3f6b86'; let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${c}"/>`; for (let i = 0; i < 18; i++) { const x = ((i * 173 + S * 30) % (W + 400)) - 200, yy = y + 30 + (i * 53) % (H - y); o += `<path d="M${x} ${yy} q20 -10 40 0 q20 10 40 0" stroke="${shade(c, .25)}" stroke-width="4" fill="none"/>`; } return o; }
  // palisade wall + gate. open (0..1)
  function palisade(p) { const w = p.w || 1400, op = p.open || 0; let o = ''; for (let x = -w / 2; x < w / 2; x += 46) { if (Math.abs(x) < 120) continue; const h = 260 + ((x * 7) % 30); o += `<path d="M${x} 0 L${x} ${-h} L${x + 21} ${-h - 30} L${x + 42} ${-h} L${x + 42} 0 Z" fill="#7a5a3a" stroke="${C.ink}" stroke-width="3"/>`; } o += `<rect x="-130" y="-330" width="20" height="330" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="110" y="-330" width="20" height="330" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="-140" y="-350" width="280" height="26" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/>`; const gw = 110 * (1 - op); o += `<rect x="-110" y="-300" width="${gw}" height="300" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/><rect x="${110 - gw}" y="-300" width="${gw}" height="300" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/>`; return o; }
  // hut_in: inside a medieval peasant hut (full frame): timber walls, straw floor, hearth, straw bed. dark, fire, bed (pallet with person lying?), window light
  function hut_in(p, S) {
    const dark = p.dark ? .5 : 0, wall = p.wall || '#8a7458';
    let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -200; x < W + 200; x += 260) o += `<rect x="${x}" y="-100" width="26" height="1100" fill="#4a3826"/>`;
    o += `<rect x="-400" y="120" width="${W + 800}" height="24" fill="#4a3826"/>`;
    o += `<rect x="-400" y="860" width="${W + 800}" height="400" fill="#b39a5a"/>`;
    const r = rng(p.seed || 4); for (let i = 0; i < 70; i++) { const x = r() * W, y = 870 + r() * 220; o += `<line x1="${x}" y1="${y}" x2="${x + 20 + r() * 20}" y2="${y - 4 - r() * 8}" stroke="#8d7840" stroke-width="3"/>`; }
    if (p.window !== false) o += `<rect x="${p.windowX || 1450}" y="320" width="160" height="130" fill="${p.windowSky || '#cfe2ea'}" stroke="#3a2a1c" stroke-width="10"/><line x1="${(p.windowX || 1450) + 80}" y1="320" x2="${(p.windowX || 1450) + 80}" y2="450" stroke="#3a2a1c" stroke-width="8"/>`;
    if (p.hearth !== false) { const hx = p.hearthX || 420; o += `<ellipse cx="${hx}" cy="930" rx="170" ry="40" fill="#5a5048" stroke="${C.ink}" stroke-width="3"/>`; if (p.fire !== false) o += g(`translate(${hx} 925) scale(.6)`, fire({ size: 1 }, S)); }
    if (p.bed) o += `<rect x="1080" y="880" width="520" height="70" rx="20" fill="#cdb878" stroke="${C.ink}" stroke-width="4"/><rect x="1100" y="868" width="480" height="30" rx="12" fill="#8a7a5a" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.items) { if (p.items.includes('table')) o += `<rect x="760" y="760" width="300" height="22" fill="#6b4f39" stroke="${C.ink}" stroke-width="3"/><rect x="780" y="782" width="16" height="110" fill="#5b4433"/><rect x="1024" y="782" width="16" height="110" fill="#5b4433"/><path d="M820 760 Q840 730 870 760 Z" fill="#9a7048" stroke="${C.ink}" stroke-width="2"/>`; if (p.items.includes('herbs')) for (let i = 0; i < 5; i++) o += `<line x1="${600 + i * 70}" y1="144" x2="${600 + i * 70}" y2="220" stroke="#5b4433" stroke-width="3"/><ellipse cx="${600 + i * 70}" cy="234" rx="18" ry="30" fill="${['#6f8a4a', '#8a9a5a', '#7a6a3a'][i % 3]}" stroke="${C.ink}" stroke-width="2"/>`; }
    if (dark) o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05060c" opacity="${dark}"/>`;
    return o;
  }
  // hall_in: inside the lord's great hall (full frame): stone walls, banners, long table, chair/throne at throneX
  function hall_in(p, S) {
    const st = p.color || '#8f897d'; let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${st}"/>`;
    for (let y = -40; y < 880; y += 60) for (let x = -400 + ((y / 60) % 2 ? 0 : 50); x < W + 400; x += 100) o += `<rect x="${x}" y="${y}" width="96" height="56" fill="none" stroke="${shade(st, -0.14)}" stroke-width="3"/>`;
    o += `<rect x="-400" y="880" width="${W + 800}" height="400" fill="#5a4a3a"/>`;
    for (const x of (p.banners || [380, 1540])) o += `<rect x="${x - 70}" y="120" width="140" height="360" fill="${p.banner || '#2f4f8a'}" stroke="${C.ink}" stroke-width="4"/><path d="M${x - 70} 480 L${x} 430 L${x + 70} 480" fill="${st}"/><circle cx="${x}" cy="260" r="40" fill="#e3b93a" stroke="${C.ink}" stroke-width="3"/>`;
    for (const x of [140, 960, 1780]) { const fl = 1 + .15 * Math.sin(S * 14 + x); o += `<rect x="${x - 8}" y="380" width="16" height="70" fill="#5b4433"/><ellipse cx="${x}" cy="${370}" rx="${16 * fl}" ry="${30 * fl}" fill="#ffb63a"/><circle cx="${x}" cy="370" r="90" fill="#ffb63a" opacity=".12"/>`; }
    if (p.throne !== false) { const tx = p.throneX || 960; o += `<rect x="${tx - 110}" y="560" width="220" height="340" rx="16" fill="#6b3a2a" stroke="${C.ink}" stroke-width="5"/><rect x="${tx - 80}" y="600" width="160" height="220" fill="#8a2f2f" stroke="${C.ink}" stroke-width="3"/>`; }
    if (p.table) o += `<rect x="200" y="780" width="1520" height="30" fill="#6b4f39" stroke="${C.ink}" stroke-width="4"/><rect x="240" y="810" width="20" height="90" fill="#5b4433"/><rect x="1660" y="810" width="20" height="90" fill="#5b4433"/>`;
    return o;
  }
  // wound_closeup: a leg with a cut (infected/red or clean/bandaged). infected, bandage, clean
  function wound_closeup(p) {
    const skin = p.skin || '#f1d9bf';
    let o = `<rect x="-900" y="-150" width="1800" height="300" rx="140" fill="${skin}" stroke="${C.ink}" stroke-width="6"/>`;
    if (p.bandage) o += `<rect x="-230" y="-156" width="460" height="312" fill="#f2efe6" stroke="${C.ink}" stroke-width="5"/>${[-150, -50, 50, 150].map(x => `<line x1="${x}" y1="-156" x2="${x + 40}" y2="156" stroke="#d8d2c2" stroke-width="5"/>`).join('')}`;
    else { if (p.infected) o += `<ellipse rx="330" ry="120" fill="#d2605a" opacity=".55"/><ellipse rx="220" ry="80" fill="#b83a3a" opacity=".6"/>`; o += `<path d="M-180 10 Q-60 -30 60 6 T180 -10" stroke="${p.infected ? '#5a1a1a' : '#a03030'}" stroke-width="22" fill="none" stroke-linecap="round"/>`; if (p.infected) o += `<ellipse cx="-40" cy="20" rx="26" ry="14" fill="#e3d27a"/><ellipse cx="90" cy="0" rx="18" ry="10" fill="#e3d27a"/>`; }
    return o;
  }
  // hands_wash: two hands over a wooden basin with water (close-up). soap
  function hands_wash(p, S) { const m = Math.sin(S * 6) * 14; const sk = p.skin || '#f1d9bf'; return `<ellipse cy="120" rx="420" ry="80" fill="#6b4f39" stroke="${C.ink}" stroke-width="6"/><ellipse cy="100" rx="380" ry="56" fill="#9fc8da"/><g transform="translate(${-90 + m} -10) rotate(20)"><rect x="-70" y="-60" width="140" height="120" rx="50" fill="${sk}" stroke="${C.ink}" stroke-width="5"/><rect x="-60" y="-260" width="110" height="210" fill="#8a6a45" stroke="${C.ink}" stroke-width="5"/></g><g transform="translate(${90 - m} -10) rotate(-20)"><rect x="-70" y="-60" width="140" height="120" rx="50" fill="${sk}" stroke="${C.ink}" stroke-width="5"/><rect x="-50" y="-260" width="110" height="210" fill="#8a6a45" stroke="${C.ink}" stroke-width="5"/></g>${p.soap ? [[-40, -40], [30, -70], [70, -20], [-80, 10], [0, 20]].map(([x, y], i) => `<circle cx="${x}" cy="${y - Math.abs(Math.sin(S * 3 + i)) * 20}" r="${14 + i * 2}" fill="#fff" opacity=".85" stroke="#cfe2ea" stroke-width="2"/>`).join('') : ''}`; }
  // hill_barn: lonely wooden barn on a hill (quarantine barn). burning
  function hill_barn(p, S) { let o = `<path d="M-600 40 Q0 -140 600 40 Z" fill="${p.hill || '#7a8a4a'}"/><g transform="translate(0 -70)"><rect x="-170" y="-200" width="340" height="200" fill="#7a5a3a" stroke="${C.ink}" stroke-width="4"/>${[-120, -60, 0, 60, 120].map(x => `<line x1="${x}" y1="-200" x2="${x}" y2="0" stroke="#5b4433" stroke-width="4"/>`).join('')}<polygon points="-200,-200 0,-320 200,-200" fill="#5a4030" stroke="${C.ink}" stroke-width="4"/><rect x="-50" y="-130" width="100" height="130" fill="#2a2018" stroke="${C.ink}" stroke-width="4"/>`; if (p.burning) o += g('translate(-60 -150) scale(1.1)', fire({ size: 1.2 }, S)) + g('translate(80 -230) scale(.9)', fire({ size: 1 }, S + 1)) + `<g opacity=".7">${[0, 1, 2, 3].map(i => { const k = ((S * .3 + i / 4) % 1); return `<circle cx="${Math.sin(k * 5 + i) * 40}" cy="${-340 - k * 300}" r="${40 + k * 70}" fill="#3a3540" opacity="${(1 - k).toFixed(2)}"/>`; }).join('')}</g>`; return o + '</g>'; }
  // crowd of villagers (many persons). count, seed, x0, x1, y0, y1, pose, size, item (e.g. torch), facing
  function crowd(p, S) { const r = rng(p.seed || 11); const tun = ['#8a6a45', '#6b7a4a', '#7a4a3a', '#5a6a7a', '#9a8a6a', '#6a4a5a', '#a0793f']; const hairs = ['#4a3324', '#2a1d14', '#8a5a2a', '#b9a37a', '#3a2a20']; const skins = ['#f1d9bf', '#e6c2a0', '#d4a983', '#f4e1cc', '#b98a64']; let list = []; for (let i = 0; i < (p.count || 10); i++) { const female = r() < .45; list.push({ x: (p.x0 ?? 200) + r() * ((p.x1 ?? 1700) - (p.x0 ?? 200)), y: (p.y0 ?? 900) + r() * ((p.y1 ?? 960) - (p.y0 ?? 900)), tunic: tun[Math.floor(r() * tun.length)], hair: hairs[Math.floor(r() * hairs.length)], skin: skins[Math.floor(r() * skins.length)], dress: female, hat: female ? (r() < .6 ? 'coif' : 'none') : (r() < .3 ? 'hood' : r() < .2 ? 'straw' : 'none'), beard: !female && r() < .4, longHair: female && r() < .3, ph: r() * 10, it: p.item && r() < (p.itemShare ?? .5) ? p.item : null }); } list.sort((a, b) => a.y - b.y); return list.map(q => g(`translate(${q.x} ${q.y}) scale(${(p.size || .8) * (0.85 + (q.y - (p.y0 ?? 900)) / 600)})`, person({ pose: p.pose || 'stand', facing: p.facing || (q.x < 960 ? 'right' : 'left'), tunic: q.tunic, hair: q.hair, skin: q.skin, dress: q.dress, hat: q.hat, beard: q.beard, longHair: q.longHair, item: q.it, angry: p.angry, shout: p.shout && Math.sin(S * 3 + q.ph) > 0, smile: p.smile }, S + q.ph))).join(''); }
  // grave_crosses: row of small wooden crosses (distant graveyard). count
  function crosses(p) { const r = rng(p.seed || 2); let o = ''; for (let i = 0; i < (p.count || 8); i++) { const x = (i - (p.count || 8) / 2) * (p.dx || 90) + r() * 20, h = 70 + r() * 30; o += `<g transform="translate(${x} 0) rotate(${(r() - .5) * 10})"><rect x="-7" y="${-h}" width="14" height="${h}" fill="#6b4f39" stroke="${C.ink}" stroke-width="2"/><rect x="-28" y="${-h + 18}" width="56" height="12" fill="#6b4f39" stroke="${C.ink}" stroke-width="2"/></g><ellipse cx="${x}" cy="4" rx="50" ry="10" fill="#5a4a30"/>`; } return o; }
  // hills: rolling green countryside (full-frame background band). color, top (horizon y)
  function hills(p) { const y = p.top || 760, c = p.color || '#8aa35a'; return `<path d="M-400 ${y} Q200 ${y - 140} 700 ${y - 40} T1500 ${y - 80} T2400 ${y - 20} L2400 1400 L-400 1400 Z" fill="${shade(c, -0.12)}"/><path d="M-400 ${y + 80} Q400 ${y - 40} 1000 ${y + 40} T2400 ${y + 20} L2400 1400 L-400 1400 Z" fill="${c}"/>`; }
  // calendar page / parchment with big text lines (centre)
  function parchment(p) { const w = p.w || 900, h = p.h || 560; return `<g transform="rotate(${p.tilt ?? -2})"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="18" fill="#efe2b8" stroke="${C.ink}" stroke-width="6"/>${(p.lines || []).map((l, i) => `<text x="0" y="${-h / 2 + 130 + i * (p.lh || 120)}" font-family="${p.font || 'Anton'}" font-size="${p.size || 96}" fill="${l.red ? '#a52a2a' : '#3a2a1c'}" text-anchor="middle" letter-spacing="2">${esc(l.t || l)}</text>`).join('')}</g>`; }

  // ===== Stories assets: 1871 city (story 002, Great Chicago Fire) =====
  // flame tongues helper (local, does not touch fire())
  function _flames(w, h, S, seed, n) { const r = rng(seed || 5); let o = ''; n = n || Math.max(4, Math.round(w / 60)); for (let i = 0; i < n; i++) { const x = -w / 2 + (i + .5) * w / n + (r() - .5) * 20, ph = r() * 6, hh = h * (.6 + .4 * r()) * (1 + .18 * Math.sin(S * 8 + ph)), ww = w / n * .9; o += `<path d="M${x - ww} 0 Q${x - ww * .6} ${-hh * .55} ${x + Math.sin(S * 6 + ph) * ww * .3} ${-hh} Q${x + ww * .6} ${-hh * .55} ${x + ww} 0 Z" fill="${i % 2 ? '#ff8c2a' : '#ffb63a'}" opacity=".93"/>`; } for (let i = 0; i < n; i += 2) { const x = -w / 2 + (i + .5) * w / n; o += `<path d="M${x - 24} 0 Q${x} ${-h * .35 * (1 + .2 * Math.sin(S * 11 + i))} ${x + 24} 0 Z" fill="#ffe27a"/>`; } return o; }
  // storefronts: row of 1870s wooden shops with false fronts on a plank sidewalk (feet at y=0). seed, count, dark, burning (0..1), lit, signs
  function storefronts(p, S) {
    const r = rng(p.seed || 3), n = p.count || 5, bw = p.bw || 340; let o = '', x = -n * bw / 2;
    const sg0 = (p.seed || 3) * 7;
    const walls = ['#b8946a', '#9a7a58', '#c7a77a', '#8a6a4a', '#a88a62', '#7f8a7a', '#a0705a'], signs = p.signs || ['DRY GOODS', 'HARDWARE', 'SALOON', 'BAKERY', 'LUMBER', 'HOTEL', 'GROCER', 'TAILOR', 'FEED STORE', 'DRUGS'];
    for (let i = 0; i < n; i++) {
      const w = bw - 10 - r() * 30, h = 330 + r() * 170, wall = p.dark ? shade(walls[Math.floor(r() * walls.length)], -0.55) : walls[Math.floor(r() * walls.length)], brick = r() < .25;
      const wc = brick ? (p.dark ? '#4a2a22' : '#a5523e') : wall, sg = signs[(sg0 + i * 3) % signs.length];
      o += `<rect x="${x}" y="${-h}" width="${w}" height="${h}" fill="${wc}" stroke="${C.ink}" stroke-width="4"/>`;
      if (!brick) for (let yy = -h + 22; yy < -10; yy += 22) o += `<line x1="${x + 4}" y1="${yy}" x2="${x + w - 4}" y2="${yy}" stroke="${shade(wc, -0.15)}" stroke-width="2"/>`;
      o += `<rect x="${x - 6}" y="${-h - 14}" width="${w + 12}" height="18" fill="${shade(wc, -0.25)}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<rect x="${x + 20}" y="${-h + 24}" width="${w - 40}" height="46" fill="${p.dark ? '#2a2620' : '#efe2b8'}" stroke="${C.ink}" stroke-width="3"/><text x="${x + w / 2}" y="${-h + 58}" font-family="Anton" font-size="30" fill="${p.dark ? '#6a5a40' : '#3a2a1c'}" text-anchor="middle">${sg}</text>`;
      const lit = p.lit && r() < .6, wcol = lit ? '#f3d27a' : (p.dark ? '#141820' : '#5a6e7a');
      for (let k = 0; k < 2; k++) o += `<rect x="${x + 30 + k * (w - 60) / 2}" y="${-h + 100}" width="${(w - 60) / 2 - 20}" height="70" fill="${wcol}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<rect x="${x + 22}" y="-190" width="${w * .42}" height="120" fill="${wcol}" stroke="${C.ink}" stroke-width="3"/><rect x="${x + w * .58}" y="-200" width="${w * .3}" height="200" fill="${shade(wc, -0.35)}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<path d="M${x - 4} -210 L${x + w + 4} -210 L${x + w + 14} -184 L${x - 14} -184 Z" fill="${['#7a2f2f', '#2f4f5a', '#5a4a2a', '#3f5a3a'][i % 4]}" stroke="${C.ink}" stroke-width="3"/>`;
      if (p.burning) { const b = p.burning; o += g(`translate(${x + w / 2} ${-h - 10})`, _flames(w * 1.1, 260 * b, S, i + 3)); if (b > .4) o += g(`translate(${x + w * .3} -100)`, _flames(w * .35, 110 * b, S, i + 9, 3)); }
      x += bw;
    }
    o += `<rect x="${-n * bw / 2 - 60}" y="0" width="${n * bw + 120}" height="26" fill="${p.dark ? '#3a2e22' : '#8a6a45'}" stroke="${C.ink}" stroke-width="3"/>`;
    for (let xx = -n * bw / 2 - 60; xx < n * bw / 2 + 60; xx += 46) o += `<line x1="${xx}" y1="0" x2="${xx}" y2="26" stroke="${C.ink}" stroke-width="2" opacity=".5"/>`;
    return o;
  }
  // plank_street: full-frame dirt road with wooden plank sidewalk at the top edge. y, color, dark
  function plank_street(p) { const y = p.y || GROUND, c = p.color || (p.dark ? '#3a3028' : '#8a7454'); let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${c}"/><rect x="-400" y="${y}" width="${W + 800}" height="34" fill="${p.dark ? '#4a3a2a' : '#a07a50'}"/>`; for (let x = -400; x < W + 400; x += 52) o += `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 34}" stroke="${C.ink}" stroke-width="2" opacity=".45"/>`; for (let i = 0; i < 10; i++) o += `<line x1="${-300 + i * 260}" y1="${y + 90 + (i % 3) * 40}" x2="${-180 + i * 260}" y2="${y + 92 + (i % 3) * 40}" stroke="${shade(c, -0.2)}" stroke-width="5" stroke-linecap="round"/>`; return o; }
  // firestorm: full-frame wall of fire along the horizon + red glow. top (y of the flame base), h (flame height), color
  function firestorm(p, S) { const y = p.top ?? 760, h = p.h || 380; const gid = uid('fs'); let o = `<defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff6a1a" stop-opacity="0"/><stop offset=".55" stop-color="#ff7a2a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb04a" stop-opacity=".85"/></linearGradient></defs><rect x="-400" y="${y - h * 2.2}" width="${W + 800}" height="${h * 2.2}" fill="url(#${gid})"/>`; o += g(`translate(${W / 2} ${y})`, _flames(W + 800, h, S, p.seed || 7, 26)); o += `<rect x="-400" y="${y - 4}" width="${W + 800}" height="${H - y + 404}" fill="${p.ground || '#2a1a12'}"/>`; return o; }
  // embers: full-frame drifting sparks. count, seed, dir (1 = blow right, -1 = left), y0, y1
  function embers(p, S) { const r = rng(p.seed || 13), d = p.dir ?? 1; let o = ''; for (let i = 0; i < (p.count || 60); i++) { const sp = 80 + r() * 160, x0 = r() * (W + 600) - 300, y0 = (p.y0 ?? 0) + r() * ((p.y1 ?? H) - (p.y0 ?? 0)); const x = ((x0 + d * S * sp) % (W + 600) + (W + 600)) % (W + 600) - 300, y = y0 - ((S * sp * .4 + i * 37) % 260) + Math.sin(S * 3 + i) * 12, s = 3 + r() * 6; o += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${s.toFixed(1)}" fill="${r() < .5 ? '#ffb63a' : '#ff6a1a'}" opacity="${(.5 + .5 * Math.abs(Math.sin(S * 7 + i))).toFixed(2)}"/>`; } return o; }
  // courthouse: stone building with a domed cupola + bell. bell (swing), burning (0..1), fallen (cupola gone)
  function courthouse(p, S) {
    const wc = p.color || '#c9bfa6'; let o = `<rect x="-520" y="-300" width="1040" height="300" fill="${wc}" stroke="${C.ink}" stroke-width="5"/><rect x="-560" y="-330" width="1120" height="34" fill="${shade(wc, -0.15)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 8; i++) { const x = -470 + i * 128; o += `<rect x="${x}" y="-260" width="64" height="100" rx="30" fill="${p.lit ? '#f3d27a' : '#3a4450'}" stroke="${C.ink}" stroke-width="3"/><rect x="${x}" y="-130" width="64" height="90" fill="${p.lit ? '#f3d27a' : '#3a4450'}" stroke="${C.ink}" stroke-width="3"/>`; }
    o += `<rect x="-150" y="-430" width="300" height="100" fill="${shade(wc, .05)}" stroke="${C.ink}" stroke-width="4"/><polygon points="-190,-430 0,-500 190,-430" fill="${shade(wc, -0.1)}" stroke="${C.ink}" stroke-width="4"/>`;
    if (!p.fallen) { const sw = p.bell ? Math.sin(S * 5) * 18 : 0; o += `<rect x="-80" y="-640" width="160" height="150" fill="${shade(wc, .08)}" stroke="${C.ink}" stroke-width="4"/><rect x="-50" y="-620" width="100" height="110" rx="46" fill="#2a2a30" stroke="${C.ink}" stroke-width="3"/>`;
      o += g(`translate(0 -615) rotate(${sw})`, `<path d="M-30 70 Q-30 10 0 6 Q30 10 30 70 Z" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/><circle cy="76" r="8" fill="#8a6a2a"/>`);
      o += `<path d="M-100 -640 Q-100 -760 0 -770 Q100 -760 100 -640 Z" fill="#6f8a8a" stroke="${C.ink}" stroke-width="4"/><line x1="0" y1="-770" x2="0" y2="-820" stroke="${C.ink}" stroke-width="6"/>`; }
    else o += `<path d="M-90 -500 L-60 -560 L-20 -520 L20 -575 L60 -530 L90 -500 Z" fill="#2a2a2e" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.burning) { const b = p.burning; o += g('translate(0 -500)', _flames(360, 320 * b, S, 4)); o += g('translate(-330 -330)', _flames(300, 200 * b, S, 8)); o += g('translate(330 -330)', _flames(300, 220 * b, S, 12)); }
    o += `<rect x="-120" y="-150" width="240" height="150" fill="${shade(wc, -0.35)}" stroke="${C.ink}" stroke-width="4"/>${[-90, -30, 30, 90].map(x => `<rect x="${x - 12}" y="-150" width="24" height="150" fill="${shade(wc, .1)}" stroke="${C.ink}" stroke-width="3"/>`).join('')}<rect x="-560" y="-10" width="1120" height="20" fill="${shade(wc, -0.2)}" stroke="${C.ink}" stroke-width="3"/>`;
    return o;
  }
  // water_tower: the 1869 limestone Gothic water tower (feet at y=0). color, glow (fire light)
  function water_tower(p) {
    const wc = p.color || '#d9c88f', dk = shade(wc, -0.2); let o = '';
    o += `<rect x="-200" y="-260" width="400" height="260" fill="${wc}" stroke="${C.ink}" stroke-width="5"/>`;
    for (const x of [-200, 200]) o += `<rect x="${x - 34}" y="-330" width="68" height="330" fill="${dk}" stroke="${C.ink}" stroke-width="4"/><polygon points="${x - 40},-330 ${x},-400 ${x + 40},-330" fill="${dk}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M-60 0 L-60 -130 Q0 -190 60 -130 L60 0 Z" fill="#3a3020" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-90" y="-760" width="180" height="500" fill="${wc}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let yy = -700; yy < -300; yy += 110) o += `<path d="M-24 ${yy + 70} L-24 ${yy + 10} Q0 ${yy - 14} 24 ${yy + 10} L24 ${yy + 70} Z" fill="#3a3020" stroke="${C.ink}" stroke-width="3"/>`;
    for (const x of [-90, 90]) o += `<rect x="${x - 22}" y="-800" width="44" height="540" fill="${dk}" stroke="${C.ink}" stroke-width="3"/><polygon points="${x - 26},-800 ${x},-860 ${x + 26},-800" fill="${dk}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-60" y="-900" width="120" height="140" fill="${shade(wc, .05)}" stroke="${C.ink}" stroke-width="4"/><path d="M-36 -790 L-36 -850 Q0 -880 36 -850 L36 -790 Z" fill="#3a3020" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<polygon points="-66,-900 0,-1060 66,-900" fill="${dk}" stroke="${C.ink}" stroke-width="4"/><line x1="0" y1="-1060" x2="0" y2="-1100" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.glow) o += `<rect x="-240" y="-1100" width="480" height="1100" fill="#ff7a2a" opacity="${p.glow}"/>`;
    return o;
  }
  // waterworks: brick pumping station with tall chimney (feet at y=0). burning (0..1), dark
  function waterworks(p, S) {
    const wc = p.dark ? '#5a3a30' : '#a5523e'; let o = `<rect x="-470" y="-280" width="940" height="280" fill="${wc}" stroke="${C.ink}" stroke-width="5"/><polygon points="-500,-280 0,-400 500,-280" fill="#4a4f5c" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 6; i++) o += `<rect x="${-410 + i * 140}" y="-230" width="70" height="140" rx="30" fill="${p.dark ? '#1a1c22' : '#3a4450'}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="330" y="-760" width="90" height="480" fill="${shade(wc, -0.1)}" stroke="${C.ink}" stroke-width="4"/><rect x="320" y="-780" width="110" height="26" fill="${shade(wc, -0.25)}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-80" y="-120" width="160" height="120" fill="#2a2018" stroke="${C.ink}" stroke-width="4"/><rect x="-200" y="-450" width="400" height="56" fill="#efe2b8" stroke="${C.ink}" stroke-width="3" opacity="0"/>`;
    if (p.burning) { const b = p.burning; o += g('translate(-200 -330)', _flames(420, 260 * b, S, 21)); o += g('translate(180 -330)', _flames(360, 230 * b, S, 27)); }
    return o;
  }
  // horse: simple flat horse standing on y=0, facing right. color, run
  function horse(p, S) {
    const c = p.color || '#6b4a32', mn = shade(c, -0.35), run = p.run, a = run ? Math.sin(S * 10) * 28 : 0;
    const leg = (x, ph) => { const k = run ? Math.sin(S * 10 + ph) * 26 : 0; return `<line x1="${x}" y1="-150" x2="${x + Math.sin(k * Math.PI / 180) * 150}" y2="0" stroke="${c}" stroke-width="20" stroke-linecap="round"/><line x1="${x}" y1="-150" x2="${x + Math.sin(k * Math.PI / 180) * 150}" y2="0" stroke="${C.ink}" stroke-width="3" opacity=".25"/>`; };
    return g(`translate(0 ${run ? -Math.abs(Math.sin(S * 10)) * 10 : 0})`, `${leg(-110, 0)}${leg(-80, 2)}${leg(90, 1)}${leg(120, 3)}<ellipse cx="0" cy="-200" rx="170" ry="70" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M110 -230 L190 -360 L240 -350 L180 -200 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M180 -370 L300 -330 L290 -290 L190 -310 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><circle cx="235" cy="-340" r="6" fill="${C.ink}"/><path d="M196 -372 L204 -400 L216 -368 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><path d="M120 -240 Q150 -330 190 -370 L176 -300 Z" fill="${mn}"/><path d="M-170 -220 Q-230 ${-180 + a * .5} -210 -100 L-190 -110 Q-200 -170 -160 -200 Z" fill="${mn}"/>`);
  }
  // steamer: horse-drawn steam fire engine (feet at y=0), engine faces right. horse (default true), run, smoke
  function steamer(p, S) {
    const sp = p.run ? S * 4 : 0; const wheel = (x, r) => g(`translate(${x} ${-r}) rotate(${sp * 57})`, `<circle r="${r}" fill="none" stroke="#3a2a20" stroke-width="10"/>${[0, 45, 90, 135].map(a => `<line x1="${Math.cos(a * Math.PI / 180) * -r}" y1="${Math.sin(a * Math.PI / 180) * -r}" x2="${Math.cos(a * Math.PI / 180) * r}" y2="${Math.sin(a * Math.PI / 180) * r}" stroke="#3a2a20" stroke-width="5"/>`).join('')}<circle r="12" fill="#c9a03a"/>`);
    let o = '';
    if (p.smoke !== false) o += g('translate(-140 -470)', smoke({}, S));
    o += `<rect x="-300" y="-200" width="420" height="40" fill="#a52a2a" stroke="${C.ink}" stroke-width="4"/><rect x="-190" y="-430" width="100" height="240" rx="40" fill="#c9a03a" stroke="${C.ink}" stroke-width="4"/><rect x="-160" y="-480" width="40" height="60" fill="#3a3a40" stroke="${C.ink}" stroke-width="3"/><rect x="-60" y="-300" width="140" height="100" fill="#a52a2a" stroke="${C.ink}" stroke-width="4"/><circle cx="10" cy="-320" r="30" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/>`;
    o += wheel(-200, 90) + wheel(40, 70) + `<line x1="110" y1="-170" x2="${p.horse === false ? 260 : 300}" y2="-150" stroke="#5b4433" stroke-width="10"/>`;
    if (p.horse !== false) o += g('translate(430 0) scale(.85)', horse({ color: p.horseColor || '#e9e2d4', run: p.run }, S));
    return o;
  }
  // lamppost: gas street lamp (feet at y=0). lit
  function lamppost(p) { return `<rect x="-8" y="-330" width="16" height="330" fill="#2a2e34" stroke="${C.ink}" stroke-width="2"/><rect x="-22" y="-20" width="44" height="20" fill="#2a2e34"/><path d="M-30 -330 L30 -330 L22 -390 L-22 -390 Z" fill="${p.lit ? '#f3d27a' : '#5a6470'}" stroke="${C.ink}" stroke-width="3"/><polygon points="-34,-390 0,-414 34,-390" fill="#2a2e34" stroke="${C.ink}" stroke-width="3"/>${p.lit ? '<circle cy="-360" r="90" fill="#f3d27a" opacity=".2"/>' : ''}`; }
  // lantern: kerosene lantern (sits on y=0). lit, tipped
  function lantern(p, S) { const fl = 1 + .15 * Math.sin(S * 16); const body = `<rect x="-26" y="-12" width="52" height="12" fill="#3a3a40" stroke="${C.ink}" stroke-width="3"/><path d="M-22 -12 L-22 -70 L22 -70 L22 -12 Z" fill="${p.lit !== false ? '#fbe6a0' : '#c9d2d8'}" stroke="${C.ink}" stroke-width="3" opacity=".9"/>${p.lit !== false ? `<ellipse cy="-36" rx="${7 * fl}" ry="${14 * fl}" fill="#ff9a2a"/>` : ''}<rect x="-26" y="-84" width="52" height="14" fill="#3a3a40" stroke="${C.ink}" stroke-width="3"/><path d="M-16 -84 Q0 -120 16 -84" stroke="${C.ink}" stroke-width="4" fill="none"/>${p.lit !== false ? '<circle cy="-40" r="70" fill="#ffcf5a" opacity=".2"/>' : ''}`; return p.tipped ? g('rotate(80) translate(0 -26)', body) : body; }
  // cow: flat dairy cow standing on y=0, facing right
  function cow(p, S) { const c = p.color || '#f1ece2', sp = p.spots || '#3a2a20', t = Math.sin(S * 2) * 10; return `${[-110, -70, 80, 120].map(x => `<rect x="${x - 11}" y="-140" width="22" height="140" fill="${c}" stroke="${C.ink}" stroke-width="3"/>`).join('')}<rect x="-170" y="-280" width="340" height="150" rx="50" fill="${c}" stroke="${C.ink}" stroke-width="4"/><ellipse cx="-60" cy="-230" rx="50" ry="34" fill="${sp}"/><ellipse cx="60" cy="-180" rx="38" ry="26" fill="${sp}"/><path d="M-170 -250 Q${-220 + t} -200 -200 -150" stroke="${C.ink}" stroke-width="6" fill="none"/><rect x="150" y="-320" width="110" height="100" rx="36" fill="${c}" stroke="${C.ink}" stroke-width="4"/><rect x="226" y="-266" width="48" height="44" rx="18" fill="#e9b8a8" stroke="${C.ink}" stroke-width="3"/><circle cx="210" cy="-290" r="7" fill="${C.ink}"/><path d="M160 -318 L140 -350 M200 -320 L214 -352" stroke="#d8cdb0" stroke-width="10" stroke-linecap="round"/><ellipse cx="-20" cy="-126" rx="30" ry="14" fill="#e9b8a8" stroke="${C.ink}" stroke-width="3"/>`; }
  // headstone (feet at y=0): seed, cross
  function headstone(p) { const r = rng(p.seed || 3), w = 70 + r() * 40, h = 100 + r() * 60, c = ['#9a9a96', '#8a8e92', '#aaa69a'][Math.floor(r() * 3)]; return g(`rotate(${(r() - .5) * 8})`, p.cross ? `<rect x="-10" y="${-h - 40}" width="20" height="${h + 40}" fill="${c}" stroke="${C.ink}" stroke-width="3"/><rect x="-40" y="${-h - 10}" width="80" height="20" fill="${c}" stroke="${C.ink}" stroke-width="3"/>` : `<path d="M${-w / 2} 0 L${-w / 2} ${-h + w / 2} A${w / 2} ${w / 2} 0 0 1 ${w / 2} ${-h + w / 2} L${w / 2} 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><line x1="${-w / 4}" y1="${-h + w / 2}" x2="${w / 4}" y2="${-h + w / 2}" stroke="${shade(c, -0.3)}" stroke-width="4"/>`); }
  // open_grave: empty grave hole with dirt mound (centre at y=0). w
  function open_grave(p) { const w = p.w || 420; return `<path d="M${w / 2 - 20} -10 Q${w / 2 + 120} -110 ${w / 2 + 240} -6 Z" fill="#5a4030" stroke="${C.ink}" stroke-width="4"/><path d="M${-w / 2} -20 L${w / 2} -20 L${w / 2 - 30} 40 L${-w / 2 + 30} 40 Z" fill="#1e140e" stroke="${C.ink}" stroke-width="4"/><path d="M${-w / 2} -20 L${w / 2} -20" stroke="#7a5a40" stroke-width="8"/>`; }
  // fire_map: simple map of 1871 Chicago (centre 960,544). step 0..4 (burned area grows), you [x,y] marker, labels
  function fire_map(p) {
    const st = p.step || 0; let o = `<rect x="-760" y="-440" width="1520" height="880" rx="18" fill="#efe2b8" stroke="${C.ink}" stroke-width="6"/><rect x="420" y="-430" width="330" height="860" fill="#7fa6bd"/><text x="585" y="-200" font-family="Anton" font-size="48" fill="#2f4f6a" text-anchor="middle" transform="rotate(90 585 -200)">LAKE MICHIGAN</text>`;
    o += `<path d="M420 -60 L-140 -60 Q-200 -60 -230 -110 L-330 -430" stroke="#5f8aa6" stroke-width="34" fill="none"/><path d="M-140 -60 Q-210 -50 -250 20 L-300 430" stroke="#5f8aa6" stroke-width="34" fill="none"/>`;
    const areas = ['', 'M-430 240 L-330 160 L-280 250 L-380 320 Z', 'M-430 240 L-280 60 L-140 -40 L420 -40 L420 300 L-120 320 L-380 320 Z', 'M-430 240 L-280 60 L-180 -110 L-240 -300 L-120 -430 L420 -430 L420 300 L-120 320 L-380 320 Z', 'M-430 240 L-280 60 L-200 -120 L-250 -320 L-180 -430 L420 -430 L420 300 L-120 320 L-380 320 Z'];
    if (st) o += `<path d="${areas[Math.min(st, 4)]}" fill="#d0402a" opacity=".55" stroke="#a52a2a" stroke-width="4"/>`;
    o += `<circle cx="-380" cy="260" r="20" fill="#a52a2a" stroke="${C.ink}" stroke-width="4"/>`;
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 40}" fill="${l.color || '#3a2a1c'}" text-anchor="middle">${esc(l.t)}</text>`;
    if (p.you) o += `<circle cx="${p.you[0]}" cy="${p.you[1]}" r="18" fill="#f5c842" stroke="${C.ink}" stroke-width="5"/><text x="${p.you[0]}" y="${p.you[1] - 34}" font-family="Anton" font-size="40" fill="${C.ink}" text-anchor="middle">YOU</text>`;
    if (p.arrow) o += `<path d="M-330 200 L80 -260" stroke="#a52a2a" stroke-width="14" stroke-dasharray="30 20" fill="none"/><polygon points="100,-285 50,-262 82,-230" fill="#a52a2a"/>`;
    return o;
  }

  // ruins: burned-out walls and chimneys (feet at y=0, spans ~ -1100..1100). seed, count, smoke
  function ruins(p, S) { const r = rng(p.seed || 17), n = p.count || 9; let o = ''; for (let i = 0; i < n; i++) { const x = -1150 + i * 2300 / n + r() * 60, w = 120 + r() * 160, h = 120 + r() * 300, c = r() < .5 ? '#6a4a3e' : '#5a5650'; let d = `M${x} 0 L${x} ${-h}`; const k = 5; for (let j = 1; j <= k; j++) d += ` L${x + w * j / k} ${-h * (.45 + .55 * r())}`; d += ` L${x + w} 0 Z`; o += `<path d="${d}" fill="${c}" stroke="${C.ink}" stroke-width="4"/>`; if (r() < .6) o += `<rect x="${x + w * .3}" y="${-h * .6}" width="${w * .25}" height="${h * .3}" fill="#1d1f24" opacity=".7"/>`; if (r() < .45) o += `<rect x="${x + w + 10}" y="${-h - 80}" width="40" height="${h + 80}" fill="#7a4a3a" stroke="${C.ink}" stroke-width="3"/>`; if (p.smoke) o += g(`translate(${x + w / 2} ${-h * .5}) scale(.6)`, smoke({}, S + i)); } o += `<rect x="-1300" y="-6" width="2600" height="40" fill="#3a3632"/>`; for (let i = 0; i < 30; i++) o += `<ellipse cx="${-1200 + r() * 2400}" cy="${-4 + r() * 10}" rx="${20 + r() * 50}" ry="${6 + r() * 8}" fill="${r() < .5 ? '#4a4440' : '#2a2826'}"/>`; return o; }

  // ---------- Stories assets: modern suburb (story 003, The Neighbor) ----------
  const _nt = (c, n) => n ? mix(c, '#101a2e', n === true ? .58 : n) : c;
  // home: big modern suburban house (feet at y=0, ~640 wide). seed, color, roof, night, lit 'all'|'none'|[0..3] (window indexes), garage, tilt, crack, porch, sign
  function home(p) {
    const r = rng(p.seed || 1), n = p.night, wall = _nt(p.color || ['#d9cdb4', '#b9c8cf', '#c9b0a0', '#c3cbb0', '#e0d6c4'][Math.floor(r() * 5)], n), roof = _nt(p.roof || ['#4b4f5c', '#6b4038', '#3f5a50', '#5a5148'][Math.floor(r() * 4)], n), trim = _nt('#f4f0e6', n);
    const lit = i => p.lit === 'all' || (Array.isArray(p.lit) && p.lit.includes(i)); const w = 640, h = 260; let o = '';
    const wn = (x, y, ww, hh, i) => { const on = lit(i); return `${on ? `<circle cx="${x}" cy="${y}" r="${ww * 1.1}" fill="#f5d98a" opacity=".12"/>` : ''}<rect x="${x - ww / 2 - 8}" y="${y - hh / 2 - 8}" width="${ww + 16}" height="${hh + 16}" fill="${trim}" stroke="${C.ink}" stroke-width="3"/><rect x="${x - ww / 2}" y="${y - hh / 2}" width="${ww}" height="${hh}" fill="${on ? '#f5d98a' : (n ? '#141a26' : '#8fb0c2')}"/><path d="M${x} ${y - hh / 2} V${y + hh / 2} M${x - ww / 2} ${y} H${x + ww / 2}" stroke="${trim}" stroke-width="5"/>`; };
    if (r() < .7) o += `<rect x="150" y="-470" width="52" height="130" fill="${_nt('#8a4a3c', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${-w / 2 - 34},${-h} ${-w / 2 + 70},${-h - 160} ${w / 2 - 70},${-h - 160} ${w / 2 + 34},${-h}" fill="${roof}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 1; i < 4; i++) o += `<line x1="${-w / 2 - 34 + i * 26}" y1="${-h - i * 40}" x2="${w / 2 + 34 - i * 26}" y2="${-h - i * 40}" stroke="${shade(roof, -.2)}" stroke-width="3"/>`;
    o += `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wall}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let y = -h + 20; y < 0; y += 20) o += `<line x1="${-w / 2 + 3}" y1="${y}" x2="${w / 2 - 3}" y2="${y}" stroke="${shade(wall, -.1)}" stroke-width="2"/>`;
    o += `<polygon points="-300,${-h + 6} -170,${-h - 130} -40,${-h + 6}" fill="${shade(wall, -.06)}" stroke="${C.ink}" stroke-width="5"/>` + wn(-170, -h - 40, 56, 52, 2);
    if (p.garage) { o += `<rect x="70" y="-190" width="220" height="190" fill="${trim}" stroke="${C.ink}" stroke-width="4"/>`; for (let i = 1; i < 5; i++) o += `<line x1="70" y1="${-190 + i * 38}" x2="290" y2="${-190 + i * 38}" stroke="${shade(trim, -.25)}" stroke-width="3"/>`; }
    else o += wn(190, -150, 130, 100, 1);
    o += wn(-215, -150, 110, 100, 0);
    o += `<rect x="-86" y="-186" width="92" height="186" fill="${trim}" stroke="${C.ink}" stroke-width="3"/><rect x="-76" y="-176" width="72" height="176" fill="${_nt(p.door || ['#a5423a', '#2f5a6e', '#5b7a4a', '#7a5a3a'][Math.floor(r() * 4)], n)}" stroke="${C.ink}" stroke-width="3"/><circle cx="-18" cy="-86" r="6" fill="#d9c27a"/><rect x="-100" y="-10" width="120" height="14" fill="${_nt('#a9a59a', n)}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.porch) o += `<circle cx="28" cy="-170" r="12" fill="#fbe6a0"/><circle cx="28" cy="-170" r="110" fill="#fbe6a0" opacity=".16"/>`;
    if (p.number) o += `<text x="-40" y="-196" font-family="Anton" font-size="34" fill="${n ? '#e6e2d6' : C.ink}" text-anchor="middle">${esc(p.number)}</text>`;
    if (p.crack) o += `<path d="M300 -250 L262 -200 L286 -160 L246 -110 L268 -60 L236 0" stroke="${C.ink}" stroke-width="7" fill="none"/>`;
    o += `<ellipse cx="-270" cy="-20" rx="56" ry="36" fill="${_nt('#5d7a4b', n)}" stroke="${C.ink}" stroke-width="3"/><ellipse cx="${p.garage ? 40 : 110}" cy="-16" rx="${p.garage ? 28 : 46}" ry="28" fill="${_nt('#6a8755', n)}" stroke="${C.ink}" stroke-width="3"/>`;
    return p.tilt ? g(`rotate(${p.tilt})`, o) : o;
  }
  // lawn: full-frame grass. top (y), night
  function lawn(p) { const y = p.top ?? 860, c = _nt(p.color || '#7f9a5c', p.night), r = rng(p.seed || 5); let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${c}"/>`; for (let i = 0; i < 90; i++) { const x = -350 + r() * (W + 700), yy = y + 18 + r() * (H - y + 60), s = 8 + (yy - y) * .06; o += `<path d="M${x} ${yy} l${-s * .5} ${-s} M${x} ${yy} l${s * .1} ${-s * 1.3} M${x} ${yy} l${s * .7} ${-s}" stroke="${shade(c, i % 2 ? -.18 : .1)}" stroke-width="3" fill="none"/>`; } return o; }
  // suburb_road: full-frame lawn strip + sidewalk + asphalt. top, night
  function suburb_road(p) { const y = p.top ?? 860, n = p.night; let o = lawn({ top: y, night: n, seed: p.seed }); o += `<rect x="-400" y="${y + 50}" width="${W + 800}" height="44" fill="${_nt('#c9c4b8', n)}"/>`; for (let x = -380; x < W + 400; x += 170) o += `<line x1="${x}" y1="${y + 50}" x2="${x - 14}" y2="${y + 94}" stroke="${_nt('#9a968c', n)}" stroke-width="4"/>`; o += `<rect x="-400" y="${y + 94}" width="${W + 800}" height="12" fill="${_nt('#8f8b82', n)}"/><rect x="-400" y="${y + 106}" width="${W + 800}" height="500" fill="${_nt('#5a5d66', n)}"/>`; return o; }
  // plank_fence: tall wooden privacy fence (feet at y=0). w, h, night, gap (x of a missing plank slit)
  function plank_fence(p) { const w = p.w || 2400, h = p.h || 230, n = p.night, r = rng(p.seed || 8), c = _nt('#a57f55', n); let o = ''; for (let x = -w / 2; x < w / 2; x += 52) { if (p.gap !== undefined && Math.abs(x + 26 - p.gap) < 27) continue; o += `<path d="M${x} 0 V${-h + 14} L${x + 25} ${-h - 6} L${x + 50} ${-h + 14} V0 Z" fill="${shade(c, (r() - .5) * .16)}" stroke="${C.ink}" stroke-width="3"/>`; } for (const y of [-h + 44, -50]) o += `<rect x="${-w / 2}" y="${y}" width="${w}" height="12" fill="${shade(c, -.25)}"/>`; return o; }
  // dig_hole: hole in a lawn (centre at y=0). w, ladder, glow, boards (covered)
  function dig_hole(p, S) {
    const w = p.w || 340; if (p.boards) { let o = `<ellipse rx="${w * .56}" ry="34" fill="#3a2c20" opacity=".7"/>`; for (let i = 0; i < 6; i++) o += `<rect x="${-w / 2 + i * w / 6}" y="${-24 + (i % 2) * 4}" width="${w / 6 - 4}" height="50" fill="${_nt(['#a5835d', '#8b6c4a', '#9b7a52'][i % 3], p.night)}" stroke="${C.ink}" stroke-width="3"/>`; return o; }
    let o = `<ellipse rx="${w * .58}" ry="48" fill="${_nt('#6a4f38', p.night)}" stroke="${C.ink}" stroke-width="4"/><ellipse rx="${w * .48}" ry="36" fill="${p.glow ? '#4a3018' : '#120c08'}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.glow) { const gl = uid('dg'), f = .8 + .2 * Math.abs(Math.sin(S * 9)); o += `<ellipse cy="8" rx="${w * .36}" ry="22" fill="#ffc35a" opacity="${.75 * f}"/><defs><linearGradient id="${gl}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffd98a" stop-opacity="${.34 * f}"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></linearGradient></defs><polygon points="${-w * .4},0 ${w * .4},0 ${w * .62},-420 ${-w * .62},-420" fill="url(#${gl})"/>`; }
    if (p.ladder) { o += `<path d="M${-w * .2} 24 L${-w * .24} -130 M${-w * .02} 24 L${-w * .06} -130" stroke="#c9a36a" stroke-width="12" stroke-linecap="round"/>`; for (let i = 0; i < 4; i++) o += `<line x1="${-w * .235 + i * 2}" y1="${-104 + i * 34}" x2="${-w * .055 + i * 2}" y2="${-104 + i * 34}" stroke="#c9a36a" stroke-width="9"/>`; }
    return o;
  }
  // camp_lamp: work light on a tripod with a cone of light (feet at y=0). facing left|right
  function camp_lamp(p, S) { const f = p.facing === 'left' ? -1 : 1; return g(`scale(${f} 1)`, `<path d="M0 -190 L-46 0 M0 -190 L46 0 M0 -190 V0" stroke="#33363c" stroke-width="8" stroke-linecap="round"/><polygon points="30,-222 420,-120 420,60 30,-190" fill="#ffe6a0" opacity="${.2 + .02 * Math.sin(S * 11)}"/><rect x="-34" y="-240" width="68" height="54" rx="8" fill="#d9a13a" stroke="${C.ink}" stroke-width="4"/><rect x="26" y="-234" width="14" height="42" fill="#fff4c4"/>`); }
  // sandbags: pile of heavy bags (feet at y=0). count
  function sandbags(p) { const n = p.count || 6; let o = '', i = 0, row = 0, per = Math.ceil(n / 2); while (i < n) { for (let k = 0; k < per && i < n; k++, i++) o += `<rect x="${(k - per / 2) * 130 + row * 34}" y="${-54 - row * 50}" width="138" height="56" rx="24" fill="${row % 2 ? '#b7a987' : '#c4b693'}" stroke="${C.ink}" stroke-width="4"/><line x1="${(k - per / 2) * 130 + row * 34 + 116}" y1="${-44 - row * 50}" x2="${(k - per / 2) * 130 + row * 34 + 116}" y2="${-10 - row * 50}" stroke="#8a7d60" stroke-width="4"/>`; row++; per = Math.max(1, per - 1); } return o; }
  // beams: stack of wooden beams (feet at y=0)
  function beams(p) { let o = ''; for (let r = 0; r < (p.rows || 3); r++) for (let i = 0; i < 2; i++) o += `<rect x="${-240 + i * 14 + r * 10}" y="${-34 * (r + 1)}" width="460" height="32" fill="${(r + i) % 2 ? '#c49a62' : '#b58a54'}" stroke="${C.ink}" stroke-width="3"/>`; return o; }
  // pickup: old pickup truck (feet at y=0), faces right. color, night, moving, load
  function pickup(p, S) { const c = _nt(p.color || '#5f7f8a', p.night), sp = p.moving ? S * 500 : 0; const wh = x => g(`translate(${x} -44) rotate(${sp})`, `<circle r="46" fill="#24262b"/><circle r="22" fill="#b9bcc2"/><path d="M-20 0 H20 M0 -20 V20" stroke="#6a6d74" stroke-width="5"/>`);
    let o = ''; if (p.load) o += g('translate(-170 -150) scale(.8)', beams({ rows: 2 })); o += `<path d="M-310 -60 V-170 H-40 V-300 Q-36 -316 -10 -316 H110 Q140 -314 160 -280 L200 -180 L290 -166 Q312 -160 312 -130 V-60 Z" fill="${c}" stroke="${C.ink}" stroke-width="5"/><path d="M-14 -290 H100 Q124 -288 136 -262 L166 -190 H-14 Z" fill="${p.night ? '#1a2230' : '#a9c6d8'}" stroke="${C.ink}" stroke-width="4"/><line x1="-40" y1="-170" x2="-40" y2="-62" stroke="${C.ink}" stroke-width="4"/><rect x="10" y="-150" width="40" height="8" fill="${shade(c, -.35)}"/><rect x="292" y="-150" width="22" height="26" rx="5" fill="#fff4c4" stroke="${C.ink}" stroke-width="3"/><rect x="-316" y="-150" width="16" height="30" fill="#c0392f" stroke="${C.ink}" stroke-width="3"/>`; return g(p.facing === 'left' ? 'scale(-1 1)' : '', o + wh(-200) + wh(200)); }
  // police_car (feet at y=0): lights flash. passenger = person props in the back window
  function police_car(p, S) { const b = Math.sin(S * 9) > 0; const wh = x => g(`translate(${x} -42)`, `<circle r="44" fill="#24262b"/><circle r="20" fill="#b9bcc2"/>`);
    let o = `<circle cx="${b ? -40 : 40}" cy="-290" r="240" fill="${b ? '#ff3b3b' : '#3b6bff'}" opacity=".2"/><path d="M-320 -56 V-150 Q-316 -176 -220 -182 L-150 -268 Q-140 -276 60 -276 Q90 -274 150 -186 L290 -170 Q318 -164 318 -130 V-56 Z" fill="#1f2530" stroke="${C.ink}" stroke-width="5"/><path d="M-110 -180 H130 V-58 H-110 Z" fill="#f1f1ec" stroke="${C.ink}" stroke-width="4"/><path d="M-190 -184 L-136 -254 H-24 V-184 Z" fill="#7f93a6" stroke="${C.ink}" stroke-width="4"/><path d="M0 -254 H56 Q74 -252 120 -184 H0 Z" fill="#7f93a6" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.passenger) { const id = uid('pc'); o += `<defs><clipPath id="${id}"><path d="M-190 -184 L-136 -254 H-24 V-184 Z"/></clipPath></defs><g clip-path="url(#${id})">${g('translate(-86 14) scale(.86)', person(p.passenger, S))}</g>`; }
    o += `<text x="10" y="-104" font-family="Anton" font-size="46" fill="#1f2530" text-anchor="middle">POLICE</text><rect x="-60" y="-304" width="60" height="28" rx="6" fill="${b ? '#ff4a4a' : '#7a2222'}" stroke="${C.ink}" stroke-width="3"/><rect x="0" y="-304" width="60" height="28" rx="6" fill="${b ? '#22347a' : '#4a7bff'}" stroke="${C.ink}" stroke-width="3"/><rect x="296" y="-150" width="22" height="24" rx="5" fill="#fff4c4"/>`; return o + wh(-200) + wh(200); }
  // mailbox (feet at y=0): open, letter, number
  function mailbox(p) { return `<rect x="-12" y="-190" width="24" height="190" fill="#8b6c4a" stroke="${C.ink}" stroke-width="4"/><path d="M-90 -190 V-260 Q-88 -304 -50 -306 H70 Q100 -302 100 -260 V-190 Z" fill="#5f7f8a" stroke="${C.ink}" stroke-width="5"/><path d="M-90 -190 V-260 Q-88 -304 -50 -306 Q-14 -302 -12 -260 V-190 Z" fill="${p.open ? '#1a1f28' : '#6f909c'}" stroke="${C.ink}" stroke-width="5"/>${p.letter ? `<g transform="rotate(-8 -60 -240)"><rect x="-130" y="-262" width="100" height="62" fill="#fbf8ee" stroke="${C.ink}" stroke-width="4"/><path d="M-130 -262 L-80 -226 L-30 -262" fill="none" stroke="${C.ink}" stroke-width="3"/></g>` : ''}<rect x="60" y="-350" width="10" height="70" fill="#c0392f"/><rect x="60" y="-350" width="40" height="24" fill="#c0392f" stroke="${C.ink}" stroke-width="3"/>${p.number ? `<text x="46" y="-226" font-family="Anton" font-size="46" fill="#f4f0e6" text-anchor="middle">${esc(p.number)}</text>` : ''}`; }
  // note_paper: white hand-written note (centre 0,0). lines [str|{t,red}], w, h, size, tilt
  function note_paper(p) { const w = p.w || 1000, h = p.h || 620, sz = p.size || 110, ls = p.lines || []; let o = `<rect x="${-w / 2 + 14}" y="${-h / 2 + 18}" width="${w}" height="${h}" fill="#000" opacity=".3"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="#f8f4e6" stroke="${C.ink}" stroke-width="5"/>`; for (let y = -h / 2 + 70; y < h / 2 - 10; y += 60) o += `<line x1="${-w / 2 + 10}" y1="${y}" x2="${w / 2 - 10}" y2="${y}" stroke="#b9c8d8" stroke-width="3"/>`; const lh = p.lh || sz * 1.25; ls.forEach((l, i) => { o += `<text x="0" y="${(i - (ls.length - 1) / 2) * lh + sz * .38}" font-family="Anton" font-size="${sz}" fill="${l.red ? '#b3261e' : '#22252b'}" text-anchor="middle" letter-spacing="3">${esc(l.t || l)}</text>`; }); return g(`rotate(${p.tilt ?? -2})`, o); }
  // envelopes: n white envelopes fanned out (centre 0,0)
  function envelopes(p) { let o = ''; const n = p.n || 6; for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * (p.dx || 190); o += g(`translate(${x} ${Math.abs(i - (n - 1) / 2) * 18}) rotate(${(i - (n - 1) / 2) * 5})`, `<rect x="-150" y="-100" width="300" height="200" fill="#fbf8ee" stroke="${C.ink}" stroke-width="5"/><path d="M-150 -100 L0 20 L150 -100" fill="#efe9d8" stroke="${C.ink}" stroke-width="4"/>`); } return o; }
  // binocs: full-frame binocular mask (draw LAST)
  function binocs() { const id = uid('bn'); return `<defs><mask id="${id}"><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="#fff"/><circle cx="640" cy="544" r="450" fill="#000"/><circle cx="1280" cy="544" r="450" fill="#000"/></mask></defs><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="#05060a" mask="url(#${id})"/><path d="M960 228 A450 450 0 1 0 960 860 A450 450 0 1 0 960 228" fill="none" stroke="#1a1d26" stroke-width="14"/>`; }
  // peephole: full-frame round mask (draw LAST)
  function peephole(p) { const id = uid('ph'), r = p.r || 430; return `<defs><mask id="${id}"><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="#fff"/><circle cx="960" cy="544" r="${r}" fill="#000"/></mask></defs><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="#3a2a20" mask="url(#${id})"/><circle cx="960" cy="544" r="${r + 14}" fill="none" stroke="#b9975a" stroke-width="30"/><circle cx="960" cy="544" r="${r + 30}" fill="none" stroke="${C.ink}" stroke-width="5"/>`; }
  // fence_gap: full-frame dark planks with one slit you look through (draw LAST). x, w
  function fence_gap(p) { const x = p.gx ?? 960, w = p.gw || 520, c = '#3a2c22'; let o = ''; const pl = (a, b) => { for (let k = a; k < b; k += 190) o += `<rect x="${k}" y="-300" width="${Math.min(190, b - k)}" height="${H + 600}" fill="${shade(c, ((k / 190 | 0) % 2) * .06)}" stroke="#15100c" stroke-width="6"/><path d="M${k + 60} -300 Q${k + 80} 300 ${k + 50} 1300" stroke="#2a1f18" stroke-width="5" fill="none"/>`; }; pl(-500, x - w / 2); pl(x + w / 2, W + 500); return o; }
  // bedroom_in: full-frame modern bedroom. night, door 0..1 (open; animProps), bed, bedX, sleeper, awake, picture (tilt deg), crack 0..1, tilt (room lean, deg), time, lamp, glow (light outside), glass, curtains, chair
  function bedroom_in(p, S) {
    const n = p.night, wall = _nt('#8fa3a0', n && !p.lamp ? .5 : 0), fl = _nt('#9a7650', n && !p.lamp ? .5 : 0), tr = _nt('#f1ece0', n && !p.lamp ? .45 : 0); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${wall}"/>`;
    for (let x = -480; x < W + 500; x += 110) o += `<rect x="${x}" y="-500" width="46" height="1400" fill="${shade(wall, -.045)}"/>`;
    o += `<rect x="-500" y="880" width="${W + 1000}" height="800" fill="${fl}"/>`; for (let i = 0; i < 6; i++) o += `<line x1="-500" y1="${912 + i * i * 9 + i * 20}" x2="${W + 500}" y2="${912 + i * i * 9 + i * 20}" stroke="${shade(fl, -.2)}" stroke-width="3"/>`;
    o += `<rect x="-500" y="856" width="${W + 1000}" height="26" fill="${tr}" stroke="${C.ink}" stroke-width="3"/>`;
    const d = clamp(p.door || 0, 0, 1), dw = 250 * (1 - d * .78); // door, hinge on the left
    o += `<rect x="190" y="330" width="290" height="552" fill="${tr}" stroke="${C.ink}" stroke-width="4"/><rect x="210" y="350" width="250" height="530" fill="#07090e"/><path d="M210 350 L${210 + dw} ${350 - d * 26} L${210 + dw} ${880 + d * 40} L210 880 Z" fill="${_nt('#c9b48f', n && !p.lamp ? .45 : 0)}" stroke="${C.ink}" stroke-width="5"/><circle cx="${210 + dw * .86}" cy="630" r="${11 - d * 3}" fill="#d9b24a" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.picture !== undefined) o += g(`translate(680 330) rotate(${p.picture})`, `<rect x="-110" y="0" width="220" height="170" fill="#3a2e22" stroke="${C.ink}" stroke-width="4"/><rect x="-92" y="18" width="184" height="134" fill="#a9c6d8"/><path d="M-92 152 L-30 70 L20 120 L50 90 L92 152 Z" fill="#6f8a55"/><circle cx="54" cy="50" r="16" fill="#f5c842"/>`) + `<circle cx="680" cy="322" r="6" fill="${C.ink}"/>`;
    // window
    o += `<rect x="1430" y="230" width="350" height="360" fill="${tr}" stroke="${C.ink}" stroke-width="5"/><rect x="1450" y="250" width="310" height="320" fill="${n ? '#131c30' : '#a9d0e2'}"/>`; if (p.glow) o += `<rect x="1450" y="430" width="310" height="140" fill="#ffc35a" opacity="${.28 + .08 * Math.sin(S * 8)}"/>`; o += `<path d="M1605 250 V570 M1450 410 H1760" stroke="${tr}" stroke-width="12"/>`;
    const cu = _nt('#a5524a', n && !p.lamp ? .5 : 0); if (p.curtains) o += `<rect x="1420" y="216" width="370" height="400" fill="${cu}" stroke="${C.ink}" stroke-width="4"/>${[0, 1, 2, 3, 4, 5].map(i => `<line x1="${1452 + i * 60}" y1="220" x2="${1450 + i * 60}" y2="612" stroke="${shade(cu, -.25)}" stroke-width="7"/>`).join('')}`; else o += `<path d="M1400 216 H1476 Q1470 420 1410 616 H1396 Z M1810 216 H1734 Q1740 420 1800 616 H1814 Z" fill="${cu}" stroke="${C.ink}" stroke-width="4"/>`; o += `<rect x="1380" y="206" width="450" height="16" rx="8" fill="#3a2e22"/>`;
    if (p.crack) { const k = p.crack; const pts = [[900, -60], [960, 60], [910, 150], [1010, 260], [970, 360], [1070, 470], [1030, 600], [1120, 720], [1090, 880]]; const m = Math.max(2, Math.ceil(pts.length * k)); o += `<path d="M${pts.slice(0, m).map(q => q.join(' ')).join(' L')}" fill="none" stroke="${C.ink}" stroke-width="${8 + 10 * k}" stroke-linejoin="round"/>`; if (k > .5) o += `<path d="M1010 260 L1120 220 L1180 280 M970 360 L860 420 L830 520" fill="none" stroke="${C.ink}" stroke-width="8"/>`; }
    if (p.bed !== false) { const bx = p.bedX ?? 1120, bl = _nt('#4f6f94', n && !p.lamp ? .35 : 0), sh = _nt('#f4f0e6', n && !p.lamp ? .35 : 0), wd = _nt('#6b4a34', n && !p.lamp ? .4 : 0), br = Math.sin(S * 2) * 4; let b = `<rect x="-370" y="-330" width="44" height="330" rx="8" fill="${wd}" stroke="${C.ink}" stroke-width="4"/><rect x="330" y="-200" width="38" height="200" rx="8" fill="${wd}" stroke="${C.ink}" stroke-width="4"/><rect x="-330" y="-150" width="664" height="90" fill="${sh}" stroke="${C.ink}" stroke-width="4"/><rect x="-330" y="-66" width="664" height="34" fill="${wd}" stroke="${C.ink}" stroke-width="4"/><rect x="-314" y="-206" width="190" height="66" rx="28" fill="${sh}" stroke="${C.ink}" stroke-width="4"/>`;
      if (p.sleeper || p.awake) { const sk = _nt('#f1d9bf', n && !p.lamp ? .25 : 0), hr = _nt('#4a3324', n && !p.lamp ? .3 : 0); b += g('translate(-215 -218)', `<circle r="50" fill="${sk}" stroke="${C.ink}" stroke-width="4"/><path d="M-50 10 A50 50 0 0 1 32 -38 Q10 -22 -14 -20 Q-34 -4 -42 26 Z" fill="${hr}" stroke="${C.ink}" stroke-width="4"/>${p.awake ? `<circle cx="16" cy="-6" r="9" fill="#fff" stroke="${C.ink}" stroke-width="2"/><circle cx="18" cy="-8" r="4" fill="${C.ink}"/><circle cx="40" cy="0" r="7" fill="#fff" stroke="${C.ink}" stroke-width="2"/><circle cx="42" cy="-2" r="3" fill="${C.ink}"/><line x1="16" y1="26" x2="34" y2="28" stroke="${C.ink}" stroke-width="4"/>` : `<path d="M8 -4 Q16 4 24 -2 M34 0 Q40 6 46 2" stroke="${C.ink}" stroke-width="4" fill="none"/><path d="M18 24 Q26 28 34 24" stroke="${C.ink}" stroke-width="4" fill="none"/>`}`); b += `<path d="M-170 -150 Q-150 ${-232 + br} -40 ${-222 + br} Q130 ${-226 + br} 260 -196 Q340 -186 340 -90 H-170 Z" fill="${bl}" stroke="${C.ink}" stroke-width="4"/><path d="M-60 ${-216 + br} Q-40 -150 -60 -92 M110 ${-216 + br} Q130 -150 110 -92" stroke="${shade(bl, -.2)}" stroke-width="6" fill="none"/>`; }
      else b += `<path d="M-120 -156 H340 V-90 H-120 Z" fill="${bl}" stroke="${C.ink}" stroke-width="4"/><path d="M-120 -156 L-60 -156 L-90 -90 H-120 Z" fill="${shade(bl, .25)}" stroke="${C.ink}" stroke-width="3"/>`;
      o += g(`translate(${bx} 960)`, b);
      if (p.nightstand !== false) { o += g('translate(620 960)', `<rect x="-80" y="-170" width="160" height="170" fill="${wd}" stroke="${C.ink}" stroke-width="4"/><rect x="-64" y="-150" width="128" height="50" fill="${shade(wd, .12)}" stroke="${C.ink}" stroke-width="3"/><circle cy="-125" r="7" fill="#d9c27a"/>${p.time ? `<rect x="-70" y="-226" width="140" height="56" rx="8" fill="#14161b" stroke="${C.ink}" stroke-width="4"/><text x="0" y="-182" font-family="Anton" font-size="42" fill="#ff5a4a" text-anchor="middle" letter-spacing="3">${esc(p.time)}</text>` : ''}`); }
    }
    if (p.lamp) o += `<circle cx="960" cy="200" r="900" fill="#ffe2a0" opacity=".08"/>`;
    return p.tilt ? g(`rotate(${p.tilt} ${W / 2} ${H / 2})`, o) : o;
  }
  // kitchen_in: full-frame kitchen with a big window. night, crack 0..1, mug, glow, view 'yard'|'none', curtains
  function kitchen_in(p, S) {
    const n = p.night ? .45 : 0, wall = _nt('#d9c49a', n), cab = _nt('#6f8f8a', n), top = _nt('#efe8da', n); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1700" fill="${wall}"/>`;
    for (let y = 470; y < 760; y += 48) for (let x = -480 + ((y / 48 | 0) % 2) * 40; x < W + 500; x += 80) o += `<rect x="${x}" y="${y}" width="76" height="44" fill="${shade(wall, .22)}" stroke="${shade(wall, -.1)}" stroke-width="2"/>`;
    for (const x of [-120, 90, 1530, 1740]) o += `<rect x="${x}" y="60" width="200" height="330" fill="${cab}" stroke="${C.ink}" stroke-width="4"/><rect x="${x + 20}" y="82" width="160" height="286" fill="none" stroke="${shade(cab, -.25)}" stroke-width="4"/><circle cx="${x + 166}" cy="330" r="8" fill="#d9c27a"/>`;
    o += `<rect x="560" y="120" width="800" height="500" fill="${_nt('#f4f0e6', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="584" y="144" width="752" height="452" fill="${p.night ? '#131c30' : '#a9d0e2'}"/>`;
    if (p.curtains) { const cu = _nt('#a5524a', n); o += `<rect x="560" y="130" width="800" height="470" fill="${cu}" stroke="${C.ink}" stroke-width="4"/>`; for (let i = 0; i < 12; i++) o += `<line x1="${594 + i * 66}" y1="134" x2="${590 + i * 66}" y2="596" stroke="${shade(cu, -.25)}" stroke-width="8"/>`; o += `<rect x="530" y="118" width="860" height="18" rx="9" fill="#3a2e22"/>`; }
    else { const id = uid('kw'); o += `<defs><clipPath id="${id}"><rect x="584" y="144" width="752" height="452"/></clipPath></defs><g clip-path="url(#${id})">${g('translate(1000 520) scale(.62)', home({ seed: 4, color: '#9aa38f', roof: '#4b4f5c', night: p.night }))}<rect x="560" y="510" width="820" height="120" fill="${_nt('#7f9a5c', p.night)}"/>${p.glow ? `<circle cx="800" cy="520" r="${130 + 6 * Math.sin(S * 8)}" fill="#ffc35a" opacity=".3"/>` : ''}${g('translate(960 610) scale(.62)', plank_fence({ w: 1500, h: 130, night: p.night }))}</g><path d="M960 144 V596" stroke="${_nt('#f4f0e6', n)}" stroke-width="16"/>`; }
    if (p.crack) { const pts = [[1450, 20], [1420, 130], [1470, 230], [1430, 340], [1490, 450], [1450, 560], [1500, 680], [1470, 760]], m = Math.max(2, Math.ceil(pts.length * p.crack)); o += `<path d="M${pts.slice(0, m).map(q => q.join(' ')).join(' L')}" fill="none" stroke="${C.ink}" stroke-width="10" stroke-linejoin="round"/>`; }
    o += `<rect x="-500" y="760" width="${W + 1000}" height="36" fill="${top}" stroke="${C.ink}" stroke-width="4"/><rect x="-500" y="796" width="${W + 1000}" height="700" fill="${cab}" stroke="${C.ink}" stroke-width="4"/>`; for (let x = -420; x < W + 400; x += 260) o += `<rect x="${x}" y="826" width="230" height="340" fill="none" stroke="${shade(cab, -.25)}" stroke-width="5"/><circle cx="${x + 206}" cy="880" r="9" fill="#d9c27a"/>`;
    o += `<path d="M960 760 V660 Q960 620 1000 620 Q1036 622 1036 660" stroke="#aeb4bb" stroke-width="16" fill="none"/>`;
    if (p.mug) o += g('translate(1230 760)', `<rect x="-34" y="-76" width="68" height="76" rx="8" fill="#b5553f" stroke="${C.ink}" stroke-width="4"/><path d="M34 -60 Q66 -58 62 -34 Q58 -16 34 -18" fill="none" stroke="${C.ink}" stroke-width="7"/>`);
    return o;
  }
  // tunnel_in: full-frame old mine tunnel with new timber frames. light 0..1, signs [text per frame, back to front], lamp, end (dark hole)
  function tunnel_in(p, S) {
    const L = p.light ?? 1, rk = mix('#0c0b0d', '#5a5048', .25 + .55 * L), r = rng(p.seed || 6), id = uid('tn'), fl = .92 + .08 * Math.sin(S * 7); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="${rk}"/>`;
    const fr = [[1, 0], [.72, 1], [.5, 2], [.34, 3]]; const box = k => { const w = 1500 * k, h = 940 * k; return [960 - w / 2, 560 - h * .52, w, h]; };
    for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * H; o += `<path d="M${x} ${y} l${30 + r() * 50} ${(r() - .5) * 40} l${(r() - .5) * 30} ${20 + r() * 30} Z" fill="${shade(rk, (r() - .5) * .22)}"/>`; }
    fr.forEach(([k], i) => { const [x, y, w, h] = box(k); const nk = mix(rk, '#060608', .22 * (i + 1)); o += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${nk}"/>`; for (let j = 0; j < 14; j++) { const xx = x + r() * w, yy = y + r() * h; o += `<path d="M${xx} ${yy} l${40 * k} ${(r() - .5) * 30 * k} l${-20 * k} ${30 * k} Z" fill="${shade(nk, (r() - .5) * .25)}"/>`; }
      const wd = mix('#1c140c', '#c79a5e', (.25 + .75 * L) * (1 - i * .16)), t = 62 * k; o += `<polygon points="${x},${y + h} ${x + w},${y + h} ${960 + w * .36},${y + h * .86} ${960 - w * .36},${y + h * .86}" fill="${mix(nk, '#8a6a48', .25 * L)}"/>`;
      o += `<rect x="${x}" y="${y}" width="${t}" height="${h}" fill="${wd}" stroke="${C.ink}" stroke-width="${5 * k + 1}"/><rect x="${x + w - t}" y="${y}" width="${t}" height="${h}" fill="${wd}" stroke="${C.ink}" stroke-width="${5 * k + 1}"/><rect x="${x - 24 * k}" y="${y - 12 * k}" width="${w + 48 * k}" height="${t * 1.5}" fill="${shade(wd, .06)}" stroke="${C.ink}" stroke-width="${5 * k + 1}"/>`;
      const s = (p.signs || [])[i]; if (s) o += `<text x="960" y="${y + 62 * k}" font-family="Anton" font-size="${70 * k}" fill="#f7f4ea" opacity="${.35 + .65 * L}" text-anchor="middle" letter-spacing="${6 * k}">${esc(s)}</text>`; });
    const [ex, ey, ew, eh] = box(.26); o += `<rect x="${ex}" y="${ey}" width="${ew}" height="${eh}" fill="#050507"/>`;
    if (p.lamp) o += `<defs><radialGradient id="${id}"><stop offset="0" stop-color="#ffd98a" stop-opacity="${.55 * fl}"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient></defs><circle cx="${p.lampX ?? 960}" cy="300" r="760" fill="url(#${id})"/>` + g(`translate(${p.lampX ?? 960} 330)`, `<line y1="-140" y2="-40" stroke="${C.ink}" stroke-width="5"/>${lantern({ lit: true }, S)}`);
    return o;
  }
  // tunnel_wall: full-frame rock wall close-up with timber top (for map / list shots). light
  function tunnel_wall(p) { const r = rng(p.seed || 9), rk = p.color || '#4a423c'; let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="${rk}"/>`; for (let i = 0; i < 110; i++) { const x = -200 + r() * (W + 400), y = -200 + r() * (H + 400); o += `<path d="M${x} ${y} l${50 + r() * 90} ${(r() - .5) * 60} l${(r() - .5) * 60} ${40 + r() * 50} l${-60} ${10} Z" fill="${shade(rk, (r() - .5) * .22)}"/>`; } o += `<rect x="-500" y="-60" width="${W + 1000}" height="110" fill="#a57c4a" stroke="${C.ink}" stroke-width="6"/><rect x="60" y="50" width="100" height="1400" fill="#a57c4a" stroke="${C.ink}" stroke-width="6"/><rect x="1760" y="50" width="100" height="1400" fill="#a57c4a" stroke="${C.ink}" stroke-width="6"/>`; return o; }
  // house_plan: Walter's hand-drawn floor plan (centre 0,0): circle (red ring around the bed), you
  function house_plan(p) { const tx = (x, y, t, s = 46) => `<text x="${x}" y="${y}" font-family="Anton" font-size="${s}" fill="#2a3a5a" text-anchor="middle" letter-spacing="2">${t}</text>`; let o = `<g transform="rotate(-1.5)"><rect x="-600" y="-400" width="1200" height="800" fill="#efe6cc" stroke="${C.ink}" stroke-width="6"/>${[[-580, -380], [580, -380]].map(q => `<circle cx="${q[0]}" cy="${q[1]}" r="12" fill="#b3261e"/>`).join('')}<path d="M-480 -300 H480 V300 H-480 Z M0 -300 V-60 M0 40 V300 M-480 0 H-120 M120 0 H480 M-30 0 H30" fill="none" stroke="#2a3a5a" stroke-width="12"/>${tx(-240, -140, 'KITCHEN')}${tx(-240, 170, 'LIVING ROOM')}${tx(240, -140, 'HALLWAY')}${tx(150, 90, 'BACK ROOM', 40)}<rect x="230" y="120" width="190" height="130" fill="#d8dfe6" stroke="#2a3a5a" stroke-width="8"/><rect x="240" y="136" width="46" height="98" rx="12" fill="#fff" stroke="#2a3a5a" stroke-width="5"/>${tx(350, 204, 'BED', 42)}`; if (p.circle) o += `<path d="M330 66 C470 60 510 160 480 240 C440 320 240 320 196 230 C160 130 220 70 350 72" fill="none" stroke="#c0262d" stroke-width="18" stroke-linecap="round"/>`; return o + '</g>'; }
  // phone_view: full-frame phone screen playing a night video of the bedroom door. door 0..1, time, wave (sound bars), zoomed content
  function phone_view(p, S) { const id = uid('pv'); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="${p.bg || '#4a3a30'}"/><rect x="150" y="90" width="1620" height="880" rx="70" fill="#15171c" stroke="${C.ink}" stroke-width="8"/><defs><clipPath id="${id}"><rect x="220" y="140" width="1480" height="780" rx="20"/></clipPath></defs><g clip-path="url(#${id})">${g(p.sound ? 'translate(-60 -560) scale(1.5)' : 'translate(120 -60) scale(.92)', bedroom_in({ night: true, door: p.door || 0, picture: p.picture ?? 0, bedX: 1180, sleeper: p.sleeper !== false }, S))}<rect x="220" y="140" width="1480" height="780" fill="#3aff9a" opacity=".09"/>`; for (let y = 140; y < 920; y += 12) o += `<line x1="220" y1="${y}" x2="1700" y2="${y}" stroke="#000" stroke-width="2" opacity=".16"/>`; o += `</g>`; if (Math.sin(S * 5) > -.3) o += `<circle cx="280" cy="196" r="16" fill="#ff3b3b"/>`; o += `<text x="310" y="214" font-family="Anton" font-size="50" fill="#fff" letter-spacing="3">REC</text><text x="1660" y="880" font-family="Anton" font-size="76" fill="#fff" text-anchor="end" letter-spacing="4">${esc(p.time || '')}</text>`; if (p.wave) for (let i = 0; i < 34; i++) { const k = Math.pow(Math.abs(Math.sin(S * 3.1)), 6), h = 14 + (120 * k + 18) * Math.abs(Math.sin(i * 1.7 + S * 9)); o += `<rect x="${290 + i * 24}" y="${850 - h / 2}" width="13" height="${h}" rx="6" fill="#f5c842"/>`; } return o; }
  // cutaway: full-frame cross-section of the two yards. dug 0..1 (tunnel length), beams 0..1, fill 0..1 (dirt under your house), night, collapse 0..1, walter, you, bags, labels
  function cutaway(p, S) {
    const n = p.night, gy = 440, k = clamp(p.collapse || 0, 0, 1), dirt = '#6a4d36', r = rng(3); let o = sky({ sky: n ? 'night' : 'day' }); if (n) o += stars({ seed: 9, count: 60 }, S);
    o += g(`translate(440 ${gy}) scale(.72)`, home({ seed: 4, color: '#9aa38f', roof: '#4b4f5c', night: n, lit: p.litW }));
    o += `<rect x="-500" y="${gy}" width="${W + 1000}" height="1200" fill="${dirt}"/><rect x="-500" y="${gy}" width="${W + 1000}" height="26" fill="${_nt('#7f9a5c', n)}"/>`;
    for (let i = 0; i < 90; i++) { const x = -200 + r() * 2300, y = gy + 50 + r() * 640; o += `<ellipse cx="${x}" cy="${y}" rx="${8 + r() * 26}" ry="${6 + r() * 12}" fill="${shade(dirt, (r() - .5) * .3)}"/>`; }
    const dug = clamp(p.dug ?? 1, 0, 1), x1 = 790 + dug * 1330; if (p.shaft !== false) o += `<rect x="742" y="${gy - 2}" width="96" height="430" fill="#17110d"/>`; o += `<rect x="742" y="716" width="${x1 - 742}" height="154" fill="#17110d"/>`;
    if (p.cavity) o += `<path d="M1130 760 Q1140 500 1380 480 Q1660 476 1710 740 L1710 800 H1130 Z" fill="#17110d"/>`;
    if (p.fill) { const f = p.fill; o += `<path d="M1140 800 V${800 - 60 * f} Q1260 ${780 - 270 * f} 1420 ${770 - 262 * f} Q1600 ${776 - 250 * f} 1700 ${800 - 70 * f} V800 Z" fill="#8f6c4a" stroke="${C.ink}" stroke-width="3"/>`; }
    if (p.shaft !== false) o += `<path d="M758 ${gy} V868 M822 ${gy} V868" stroke="#c9a36a" stroke-width="8"/>`; if (p.shaft !== false) for (let y = gy + 20; y < 860; y += 34) o += `<line x1="758" y1="${y}" x2="822" y2="${y}" stroke="#c9a36a" stroke-width="6"/>`;
    if (p.beams) for (let x = 900; x < x1 - 40 && x < 900 + 1000 * p.beams; x += 118) o += `<rect x="${x}" y="722" width="16" height="148" fill="#c79a5e" stroke="${C.ink}" stroke-width="3"/><rect x="${x - 34}" y="712" width="84" height="16" fill="#c79a5e" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.bags) o += g('translate(1010 868) scale(.6)', sandbags({ count: 5 }));
    o += g(`translate(${960} ${gy}) scale(.9)`, plank_fence({ w: 110, h: 150, night: n }));
    o += g(`translate(1420 ${gy + k * 190}) rotate(${k * 9}) scale(.78)`, home({ seed: 2, color: '#d9c49a', roof: '#6b4038', night: n, crack: k > .1, lit: p.litY, number: p.number }));
    if (p.walter) o += g(`translate(${p.walterX ?? 1240} 868) scale(.5)`, person(Object.assign({ tunic: '#6a7a4a', legs: '#4a4a52', hat: 'headlamp', hair: '#d8d8d4', beard: true, beardColor: '#d8d8d4', glasses: true, belt: '#5a6a3e', pose: 'raise' }, p.walter === true ? {} : p.walter), S));
    if (p.arrow) o += `<path d="M880 640 H${Math.min(x1, 1180)}" stroke="#ff4a3a" stroke-width="16" stroke-dasharray="34 18"/><polygon points="${Math.min(x1, 1180) + 50},640 ${Math.min(x1, 1180)},612 ${Math.min(x1, 1180)},668" fill="#ff4a3a"/>`;
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 54}" fill="${l.color || '#fff'}" stroke="#000" stroke-width="7" paint-order="stroke" text-anchor="middle" letter-spacing="2">${esc(l.t)}</text>`;
    return o;
  }
  // sink_pit: collapsed ground (centre at y=0). w
  function sink_pit(p) { const w = p.w || 900; return `<ellipse rx="${w * .56}" ry="${w * .13}" fill="#5a4030" stroke="${C.ink}" stroke-width="5"/><ellipse rx="${w * .48}" ry="${w * .1}" fill="#0c0806"/><path d="M${-w * .48} 0 l60 -26 l40 30 l70 -34 l60 28 l80 -30 l70 34 l90 -30 l70 26 l90 -24 l60 26" fill="none" stroke="#7a5a40" stroke-width="10"/>`; }
  // dustcloud: big rolling dust (centre at y=0). size, color
  function dustcloud(p, S) { const r = rng(p.seed || 12), s = p.size || 1; let o = ''; for (let i = 0; i < 16; i++) { const a = r() * 6.28, d = r() * 300 * s, k = (S * .25 + r()) % 1; o += `<circle cx="${Math.cos(a) * d * 1.6}" cy="${-Math.abs(Math.sin(a)) * d - k * 60}" r="${(60 + r() * 90) * s}" fill="${p.color || '#a8967c'}" opacity="${.24 + .16 * r()}"/>`; } return o; }
  // van: white moving van (feet at y=0), faces left. night
  function van(p) { const c = _nt('#eef0ee', p.night); const wh = x => `<circle cx="${x}" cy="-42" r="44" fill="#24262b"/><circle cx="${x}" cy="-42" r="20" fill="#b9bcc2"/>`; return `<rect x="-160" y="-380" width="520" height="324" fill="${c}" stroke="${C.ink}" stroke-width="5"/><path d="M-160 -56 V-290 H-250 Q-280 -286 -296 -240 L-316 -170 Q-330 -160 -330 -130 V-56 Z" fill="${_nt('#d9843a', p.night)}" stroke="${C.ink}" stroke-width="5"/><path d="M-186 -266 H-246 Q-262 -262 -272 -232 L-288 -176 H-186 Z" fill="${p.night ? '#1a2230' : '#a9c6d8'}" stroke="${C.ink}" stroke-width="4"/><rect x="-120" y="-250" width="440" height="60" fill="${_nt('#d9843a', p.night)}"/><text x="100" y="-203" font-family="Anton" font-size="46" fill="#fff" text-anchor="middle" letter-spacing="4">MOVING DAY</text>${wh(-220)}${wh(230)}`; }
  // yard_sign: small sign on a post (feet at y=0). text, color
  function yard_sign(p) { return `<rect x="-8" y="-190" width="16" height="190" fill="#8b6c4a" stroke="${C.ink}" stroke-width="3"/><rect x="-120" y="-260" width="240" height="110" fill="${p.color || '#c0392f'}" stroke="${C.ink}" stroke-width="5"/><text y="-186" font-family="Anton" font-size="${p.size || 56}" fill="#fff" text-anchor="middle" letter-spacing="2">${esc(p.text || 'FOR RENT')}</text>`; }
  // living_in: full-frame cosy living room (Dorothy / Walter). wall, night, window
  function living_in(p) { const n = p.night ? .4 : 0, wall = _nt(p.wall || '#c98f86', n), fl = _nt('#8a6242', n); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${wall}"/>`; for (let x = -480; x < W + 500; x += 90) for (let y = -40; y < 860; y += 90) o += `<path d="M${x} ${y} l12 -14 l12 14 l-12 14 Z" fill="${shade(wall, .12)}"/>`; o += `<rect x="-500" y="880" width="${W + 1000}" height="800" fill="${fl}"/><rect x="-500" y="856" width="${W + 1000}" height="26" fill="${_nt('#f1ece0', n)}" stroke="${C.ink}" stroke-width="3"/><ellipse cx="960" cy="1010" rx="760" ry="70" fill="${_nt('#a5524a', n)}" stroke="${C.ink}" stroke-width="4"/><ellipse cx="960" cy="1010" rx="660" ry="52" fill="none" stroke="#e0c27a" stroke-width="5"/>`;
    o += `<rect x="720" y="170" width="480" height="370" fill="${_nt('#f4f0e6', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="742" y="192" width="436" height="326" fill="${p.night ? '#131c30' : '#a9d0e2'}"/>`; { const id = uid('lv'); o += `<defs><clipPath id="${id}"><rect x="742" y="192" width="436" height="326"/></clipPath></defs><g clip-path="url(#${id})"><rect x="742" y="460" width="436" height="80" fill="${_nt('#7f9a5c', p.night)}"/>${g('translate(960 470) scale(.46)', home(Object.assign({ seed: 2, color: '#d9c49a', roof: '#6b4038', night: p.night, number: '9' }, p.view || {})))}</g><path d="M960 192 V518 M742 355 H1178" stroke="${_nt('#f4f0e6', n)}" stroke-width="10"/>`; }
    if (p.pics !== false) for (const [x, y, c] of [[300, 240, '#a9c6d8'], [470, 330, '#d8c1a6'], [1400, 260, '#c4d2b4'], [1590, 340, '#e0b7a4']]) o += `<rect x="${x - 64}" y="${y - 80}" width="128" height="160" fill="#5b4433" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 48}" y="${y - 64}" width="96" height="128" fill="${_nt(c, n)}"/><circle cx="${x}" cy="${y - 8}" r="22" fill="#f1d9bf" stroke="${C.ink}" stroke-width="3"/><path d="M${x - 34} ${y + 64} Q${x} ${y + 6} ${x + 34} ${y + 64} Z" fill="#6a5a7a" stroke="${C.ink}" stroke-width="3"/>`; return o; }
  // armchair (feet at y=0): color · tea_table: small table with teapot + cups
  function armchair(p) { const c = p.color || '#6f8f6a'; return `<rect x="-170" y="-330" width="340" height="280" rx="50" fill="${shade(c, -.08)}" stroke="${C.ink}" stroke-width="5"/><rect x="-150" y="-140" width="300" height="90" rx="20" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="-206" y="-210" width="70" height="190" rx="30" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="136" y="-210" width="70" height="190" rx="30" fill="${c}" stroke="${C.ink}" stroke-width="5"/><path d="M-170 -20 V0 M170 -20 V0" stroke="#3a2a20" stroke-width="22"/>`; }
  function tea_table() { return `<ellipse cy="-130" rx="190" ry="30" fill="#8b6c4a" stroke="${C.ink}" stroke-width="5"/><path d="M-110 -110 L-130 0 M110 -110 L130 0" stroke="#6b4f39" stroke-width="16"/><path d="M-60 -142 Q-70 -230 0 -232 Q70 -230 60 -142 Z" fill="#7fa6bd" stroke="${C.ink}" stroke-width="4"/><path d="M58 -190 Q100 -200 106 -236" stroke="${C.ink}" stroke-width="12" fill="none"/><circle cy="-240" r="10" fill="#7fa6bd" stroke="${C.ink}" stroke-width="3"/>${[-130, 130].map(x => `<path d="M${x - 26} -170 H${x + 26} Q${x + 24} -134 ${x} -132 Q${x - 24} -134 ${x - 26} -170 Z" fill="#f4f0e6" stroke="${C.ink}" stroke-width="4"/>`).join('')}`; }

  // ---------- Story 004 (100 Days on Mars) assets ----------
  // mars_ground: full-frame red desert. top, seed, night (0..1), color, tracks (rover tracks toward x), craters
  function mars_ground(p) {
    const y = p.top ?? 860, n = p.night, c = _nt(p.color || '#c0623c', n), r = rng(p.seed || 4);
    let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${c}"/>`;
    o += `<rect x="-400" y="${y}" width="${W + 800}" height="16" fill="${shade(c, -.12)}"/>`;
    for (let i = 0; i < 7; i++) { const x = -300 + r() * (W + 600), yy = y + 30 + r() * (H - y), w = 140 + r() * 360; o += `<ellipse cx="${x}" cy="${yy}" rx="${w}" ry="${w * .1}" fill="${shade(c, r() < .5 ? -.08 : .08)}"/>`; }
    if (p.craters !== false) for (let i = 0; i < 3; i++) { const x = -100 + r() * (W + 200), yy = y + 60 + r() * (H - y - 40), w = 60 + r() * 110; o += `<ellipse cx="${x}" cy="${yy}" rx="${w}" ry="${w * .26}" fill="${shade(c, -.2)}" stroke="${shade(c, .14)}" stroke-width="5"/>`; }
    for (let i = 0; i < 46; i++) { const x = -350 + r() * (W + 700), yy = y + 14 + r() * (H - y + 40), s = 6 + (yy - y) * .05 * (.5 + r()); o += `<path d="M${x - s} ${yy} Q${x - s * .7} ${yy - s * 1.1} ${x} ${yy - s * 1.2} Q${x + s * .8} ${yy - s} ${x + s} ${yy} Z" fill="${shade(c, -.25 - r() * .15)}" stroke="${C.ink}" stroke-width="2"/>`; }
    if (p.tracks != null) { const tx = p.tracks; for (const d of [-60, 60]) o += `<path d="M${960 + d * 3} ${H + 60} Q${960 + d * 2} ${y + 200} ${tx + d * .3} ${y + 6}" stroke="${shade(c, -.22)}" stroke-width="18" fill="none" stroke-dasharray="14 10"/>`; }
    return o;
  }
  // mars_sky: day | dusk (blue sunset) | night  (full frame). sun:true
  function mars_sky(p) {
    const m = p.mode || 'day'; const S3 = { day: ['#a8623c', '#dca172', '#ecc596'], dusk: ['#1d2940', '#4f6f9a', '#9fb8cf'], night: ['#07090f', '#1a1620', '#2e1f22'], storm: ['#7a4a32', '#b0764e', '#c98a5c'] }[m];
    const id = uid('ms'); let o = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${S3[0]}"/><stop offset=".7" stop-color="${S3[1]}"/><stop offset="1" stop-color="${S3[2]}"/></linearGradient></defs><rect x="-400" y="-400" width="${W + 800}" height="${H + 800}" fill="url(#${id})"/>`;
    if (m === 'dusk' && p.sun !== false) o += `<circle cx="${p.sunX ?? 1240}" cy="${p.sunY ?? 760}" r="160" fill="#dfeaf6" opacity=".25"/><circle cx="${p.sunX ?? 1240}" cy="${p.sunY ?? 760}" r="34" fill="#f4f8fc"/>`;
    if (m === 'day' && p.sun) o += `<circle cx="${p.sunX ?? 1500}" cy="${p.sunY ?? 220}" r="44" fill="#fff1d6" opacity=".9"/>`;
    return o;
  }
  // earth_dot: the tiny blue Earth in the night sky (centre). label
  function earth_dot(p, S) { return `<circle r="${26 + 4 * Math.sin(S * 2)}" fill="#7fb6ff" opacity=".25"/><circle r="9" fill="#bcdcff"/>${p.label ? `<text y="-34" font-family="Anton" font-size="34" fill="#cfe4ff" text-anchor="middle" letter-spacing="3">${esc(p.label)}</text>` : ''}`; }
  // dome: the base (feet at y=0). lit, night, dust 0..1, breach, name, dish
  function dome(p, S) {
    const n = p.night, wall = _nt(mix('#e9e4dc', '#c98a5c', p.dust || 0), n), dark = shade(wall, -.18), win = p.lit ? '#ffd98a' : _nt('#4a6a86', n);
    let o = `<rect x="-560" y="-130" width="300" height="130" rx="20" fill="${dark}" stroke="${C.ink}" stroke-width="5"/><rect x="-300" y="-90" width="70" height="60" fill="${shade(wall, -.1)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M-560 -90 a70 70 0 0 1 0 -1" fill="none"/>`;
    for (const x of [-520, -440, -360]) o += `<circle cx="${x}" cy="-70" r="18" fill="${win}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M-250 0 A250 250 0 0 1 250 0 Z" fill="${wall}" stroke="${C.ink}" stroke-width="6"/>`;
    for (const a of [30, 60, 90, 120, 150]) { const ra = a * Math.PI / 180; o += `<path d="M${Math.cos(ra) * 250} ${-Math.sin(ra) * 250} Q${Math.cos(ra) * 120} ${-Math.sin(ra) * 200} 0 0" fill="none" stroke="${dark}" stroke-width="3"/>`; }
    o += `<path d="M-200 -150 A250 250 0 0 1 200 -150" fill="none" stroke="${dark}" stroke-width="3"/><path d="M-240 -70 A250 250 0 0 1 240 -70" fill="none" stroke="${dark}" stroke-width="3"/>`;
    o += `<rect x="-120" y="-120" width="240" height="44" rx="10" fill="${win}" stroke="${C.ink}" stroke-width="4"/>${p.lit ? `<ellipse cx="0" cy="-98" rx="220" ry="70" fill="#ffd98a" opacity=".12"/>` : ''}`;
    o += `<rect x="-40" y="-70" width="80" height="70" rx="8" fill="${_nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="-28" y="-60" width="56" height="10" fill="${_nt('#f5c842', n)}"/>`;
    o += `<rect x="250" y="-110" width="200" height="110" rx="18" fill="${dark}" stroke="${C.ink}" stroke-width="5"/><path d="M270 -110 V0 M430 -110 V0" stroke="${shade(dark, -.15)}" stroke-width="3"/>`;
    if (p.name !== false) o += `<text x="0" y="-180" font-family="Anton" font-size="38" fill="${_nt('#a5423a', n)}" text-anchor="middle" letter-spacing="4">${esc(p.name || 'HARBOR BASE')}</text>`;
    if (p.dish !== false) o += `<line x1="350" y1="-110" x2="350" y2="-260" stroke="${C.ink}" stroke-width="8"/><g transform="translate(350 -270) rotate(${p.dishBroken ? 70 : -25})"><path d="M-70 0 A70 30 0 0 0 70 0 Z" fill="${_nt('#d8dce0', n)}" stroke="${C.ink}" stroke-width="4"/><line x1="0" y1="10" x2="0" y2="-40" stroke="${C.ink}" stroke-width="4"/></g>`;
    o += `<circle cx="350" cy="-120" r="7" fill="#ff4a3a" opacity="${.4 + .6 * (Math.sin(S * 4) > 0)}"/>`;
    if (p.breach) o += `<path d="M120 -200 l20 22 l-14 12 l26 20 l-18 16 l22 18" stroke="${C.ink}" stroke-width="6" fill="none"/><path d="M130 -190 q40 -20 90 -40" stroke="#fff" stroke-width="5" opacity="${.3 + .3 * Math.sin(S * 20)}" fill="none"/>`;
    if (p.dust) o += `<path d="M-250 0 A250 250 0 0 1 250 0" fill="none" stroke="#b5683e" stroke-width="${14 * p.dust}" opacity=".6"/>`;
    return o;
  }
  // solar_array: row of panels (feet at y=0). n, dust 0..1, night
  function solar_array(p) { const n = p.n || 4, c = mix(_nt('#2c4a78', p.night), '#b0683e', p.dust || 0); let o = ''; for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 230; o += `<line x1="${x}" y1="0" x2="${x}" y2="-90" stroke="${C.ink}" stroke-width="8"/><polygon points="${x - 100},-80 ${x + 100},-80 ${x + 80},-170 ${x - 80},-170" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M${x - 90} -110 H${x + 90} M${x - 85} -140 H${x + 85} M${x} -80 L${x} -170" stroke="${shade(c, .25)}" stroke-width="3"/>`; } return o; }
  // rover: pressurised six-wheel rover (feet at y=0). facing, moving, lights, night, dust
  function rover(p, S) {
    const f = p.facing === 'left' ? -1 : 1, n = p.night, body = _nt(mix('#e8e4dc', '#c98a5c', p.dust || 0), n), sp = p.moving ? S * 6 : 0;
    const wheel = x => `<g transform="translate(${x} -48)"><circle r="48" fill="#2a2c32" stroke="${C.ink}" stroke-width="4"/><circle r="22" fill="#8a9098"/><g transform="rotate(${sp * 57})"><path d="M-40 0 H40 M0 -40 V40" stroke="#4a4c52" stroke-width="7"/></g></g>`;
    let o = '';
    if (p.lights) o += `<polygon points="330,-160 980,-260 980,40 330,-120" fill="#fff4c4" opacity=".22"/>`;
    o += `<rect x="-330" y="-110" width="660" height="40" fill="#4a4c52" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M-320 -110 V-250 Q-320 -290 -280 -290 H200 Q260 -290 300 -240 L340 -170 V-110 Z" fill="${body}" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M210 -270 Q250 -268 284 -232 L312 -180 H210 Z" fill="${n ? '#1a2a40' : '#5f8fb8'}" stroke="${C.ink}" stroke-width="4"/>`;
    for (const x of [-250, -150, -50, 50]) o += `<circle cx="${x + 40}" cy="-210" r="26" fill="${n ? '#26344a' : '#5f8fb8'}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-300" y="-150" width="500" height="14" fill="${_nt('#a5423a', n)}"/><line x1="-240" y1="-290" x2="-240" y2="-370" stroke="${C.ink}" stroke-width="5"/><circle cx="-240" cy="-374" r="9" fill="#ff4a3a"/>`;
    o += [-250, 0, 250].map(wheel).join('');
    if (p.lights) o += `<circle cx="326" cy="-140" r="14" fill="#fff6c8" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.moving) for (let i = 0; i < 5; i++) { const k = (S * 1.5 + i / 5) % 1; o += `<circle cx="${-340 - k * 260}" cy="${-30 - k * 60}" r="${20 + k * 50}" fill="#c98a5c" opacity="${.45 * (1 - k)}"/>`; }
    return g(`scale(${f} 1)`, o);
  }
  // capsule: crashed private capsule on its side (feet at y=0). name, hatch (open), smoke, chute, night
  function capsule(p, S) {
    const n = p.night; let o = '';
    if (p.chute !== false) o += `<path d="M260 -10 Q520 -120 760 -20 Q620 -40 520 0 Q420 -30 260 -10 Z" fill="${_nt('#e8763a', n)}" stroke="${C.ink}" stroke-width="4"/><path d="M380 -40 L520 0 M520 -70 L560 0 M640 -60 L600 0" stroke="${_nt('#f4f0e6', n)}" stroke-width="5"/><path d="M180 -100 L380 -40 M180 -100 L520 -70" stroke="${C.ink}" stroke-width="2"/>`;
    o += g('rotate(-72) translate(0 -10)', `<path d="M-150 0 L-100 -300 Q0 -340 100 -300 L150 0 Z" fill="${_nt('#ecebe6', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-160" y="-10" width="320" height="40" rx="10" fill="#3a2e28" stroke="${C.ink}" stroke-width="5"/><path d="M-150 0 L-100 -300" stroke="#6a5a50" stroke-width="16" opacity=".5"/><circle cx="0" cy="-190" r="44" fill="${p.hatch ? '#121418' : _nt('#9aa1a9', n)}" stroke="${C.ink}" stroke-width="5"/><text x="0" y="-80" font-family="Anton" font-size="42" fill="${_nt('#1f4a7a', n)}" text-anchor="middle" letter-spacing="3">${esc(p.name || 'KESTREL')}</text>`);
    o += `<ellipse cx="-40" cy="0" rx="300" ry="26" fill="#000" opacity=".18"/>`;
    if (p.smoke) for (let i = 0; i < 6; i++) { const k = (S * .3 + i / 6) % 1; o += `<circle cx="${-120 + k * 80 + Math.sin(i) * 30}" cy="${-120 - k * 420}" r="${30 + k * 70}" fill="#5a4a44" opacity="${.4 * (1 - k)}"/>`; }
    return o;
  }
  // lander: tall rescue ship (feet at y=0). flame, night, name
  function lander(p, S) {
    const n = p.night; let o = '';
    if (p.flame) { const fl = 1 + .12 * Math.sin(S * 30); o += `<path d="M-70 -120 Q0 ${200 * fl} 70 -120 Z" fill="#ffd25a"/><path d="M-36 -120 Q0 ${110 * fl} 36 -120 Z" fill="#fff6d0"/><ellipse cy="0" rx="${300 * fl}" ry="40" fill="#d9a070" opacity=".5"/>`; }
    o += `<path d="M-110 -160 L-200 0 M110 -160 L200 0" stroke="${C.ink}" stroke-width="12"/><path d="M-230 0 H-170 M170 0 H230" stroke="${C.ink}" stroke-width="10"/>`;
    o += `<path d="M-120 -120 V-620 Q-120 -760 0 -820 Q120 -760 120 -620 V-120 Z" fill="${_nt('#eef0f2', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-120" y="-200" width="240" height="40" fill="${_nt('#2c3a5c', n)}"/>`;
    o += `<circle cy="-640" r="34" fill="${n ? '#ffd98a' : '#5f8fb8'}" stroke="${C.ink}" stroke-width="5"/><text y="-420" font-family="Anton" font-size="44" fill="${_nt('#2c3a5c', n)}" text-anchor="middle" transform="rotate(-90 0 -420)" letter-spacing="4">${esc(p.name || 'HOPE 2')}</text>`;
    return o;
  }
  // parachute on the sand (feet at y=0): w, color
  function parachute(p) { const w = p.w || 420; return `<path d="M${-w / 2} 0 Q${-w / 4} ${-w * .2} 0 ${-w * .06} Q${w / 4} ${-w * .22} ${w / 2} 0 Q0 ${-w * .05} ${-w / 2} 0 Z" fill="${p.color || '#e8763a'}" stroke="${C.ink}" stroke-width="4"/><path d="M${-w / 4} ${-w * .1} L${-w / 5} 0 M${w / 6} ${-w * .12} L${w / 7} 0" stroke="#f4f0e6" stroke-width="5"/>`; }
  // hab_in: full-frame base interior. alarm (flashing red), night, window, sky (mars_sky mode), screens, bunk, tally (day marks), dark
  function hab_in(p, S) {
    const n = p.night ? .45 : (p.dark ? .6 : 0), wall = _nt('#d8dcde', n), panel = _nt('#b9c0c6', n); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1500" fill="${wall}"/>`;
    for (let x = -460; x < W + 500; x += 240) o += `<rect x="${x}" y="40" width="220" height="800" rx="16" fill="${panel}" stroke="${shade(panel, -.15)}" stroke-width="3"/>`;
    o += `<path d="M-500 40 Q960 -120 ${W + 500} 40" fill="none" stroke="${_nt('#9aa1a9', n)}" stroke-width="40"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="400" fill="${_nt('#5a5f68', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`; for (let x = -480; x < W + 500; x += 80) o += `<line x1="${x}" y1="870" x2="${x - 60}" y2="1100" stroke="${_nt('#4a4f58', n)}" stroke-width="4"/>`;
    if (p.window !== false) { const wx = p.windowX ?? 1400, id = uid('hw'); o += `<circle cx="${wx}" cy="360" r="190" fill="${_nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="6"/><defs><clipPath id="${id}"><circle cx="${wx}" cy="360" r="160"/></clipPath></defs><g clip-path="url(#${id})">${g(`translate(${wx - 960} -180) `, mars_sky({ mode: p.sky || (p.night ? 'night' : 'day'), sun: false }) + `<path d="M0 620 Q500 560 960 600 T1920 590 V900 H0 Z" fill="${_nt('#a5502e', p.sky === 'night' || p.night ? .5 : 0)}"/>` + (p.stormy ? dust_storm({ density: .8 }, S) : ''))}</g><circle cx="${wx}" cy="360" r="160" fill="none" stroke="${C.ink}" stroke-width="5"/>`; }
    if (p.screens !== false) { const sx = p.screensX ?? 520; o += `<rect x="${sx - 330}" y="560" width="660" height="300" fill="${_nt('#6a7078', n)}" stroke="${C.ink}" stroke-width="5"/>`; [[-220, '#2b6a4a'], [0, '#1f3a5a'], [220, '#2b6a4a']].forEach(([dx, c], i) => { o += `<rect x="${sx + dx - 95}" y="330" width="190" height="140" rx="8" fill="#1d1f24" stroke="${C.ink}" stroke-width="5"/><rect x="${sx + dx - 82}" y="342" width="164" height="116" fill="${p.alarm && i === 1 ? '#7a1a1a' : c}"/>`; for (let l = 0; l < 4; l++) o += `<rect x="${sx + dx - 70}" y="${356 + l * 24}" width="${50 + ((l * 37 + i * 23) % 90)}" height="8" fill="#9fe0b8" opacity=".7"/>`; }); o += `<rect x="${sx - 300}" y="600" width="600" height="40" fill="#2a2c32"/>`; for (let k = 0; k < 12; k++) o += `<circle cx="${sx - 270 + k * 50}" cy="620" r="9" fill="${['#5fd08a', '#f5c842', '#ff6a4a'][k % 3]}" opacity="${.5 + .5 * (Math.sin(S * 3 + k) > 0)}"/>`; }
    if (p.bunk) { const bx = p.bunkX ?? 1720; o += `<rect x="${bx}" y="640" width="420" height="80" rx="10" fill="${_nt('#3f6fa0', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="${bx}" y="720" width="420" height="30" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="4"/>`; }
    if (p.tally) { const tx = p.tallyX ?? 120; for (let i = 0; i < p.tally; i++) { const grp = Math.floor(i / 5), k = i % 5, x = tx + (grp % 10) * 70 + k * 12, y = 160 + Math.floor(grp / 10) * 90; o += k === 4 ? `<line x1="${x - 52}" y1="${y + 56}" x2="${x + 4}" y2="${y + 4}" stroke="#a5423a" stroke-width="5"/>` : `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 60}" stroke="${C.ink}" stroke-width="5"/>`; } }
    if (p.alarm) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#ff1a1a" opacity="${.08 + .16 * (Math.sin(S * 7) > 0)}"/><circle cx="960" cy="70" r="30" fill="#ff3a2a" stroke="${C.ink}" stroke-width="4"/>`;
    return o;
  }
  // greenhouse_in: full-frame greenhouse module. health 0..1, lights (bool), night
  function greenhouse_in(p, S) {
    const h = p.health ?? 1, on = p.lights !== false, n = on ? 0 : .55, leaf = _nt(mix('#8a6a3a', '#4f9a4a', h), n), r = rng(p.seed || 8);
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1500" fill="${_nt('#cfd6d2', n)}"/>`;
    for (let x = -400; x < W + 500; x += 200) o += `<path d="M${x} -40 Q${x + 100} 60 ${x + 200} -40" fill="none" stroke="${_nt('#9aa1a9', n)}" stroke-width="10"/>`;
    for (let i = 0; i < 5; i++) o += `<rect x="${-200 + i * 520}" y="40" width="300" height="26" rx="12" fill="${on ? (p.purple ? '#d98aff' : '#fff6d0') : '#4a4f58'}" stroke="${C.ink}" stroke-width="4"/>${on ? `<polygon points="${-180 + i * 520},66 ${80 + i * 520},66 ${200 + i * 520},560 ${-300 + i * 520},560" fill="${p.purple ? '#d98aff' : '#fff6d0'}" opacity=".12"/>` : ''}`;
    for (const yy of [600, 860]) { o += `<rect x="-500" y="${yy}" width="${W + 1000}" height="70" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="-500" y="${yy - 26}" width="${W + 1000}" height="30" fill="${_nt('#6a4a32', n)}"/>`;
      for (let x = -440; x < W + 480; x += 120) { const hh = (60 + r() * 70) * (.4 + .6 * h), droop = (1 - h) * 40, sw = Math.sin(S * 1.5 + x) * 3 * h; o += `<path d="M${x} ${yy - 22} q${sw} ${-hh / 2} 0 ${-hh}" stroke="${leaf}" stroke-width="6" fill="none"/><ellipse cx="${x - 20}" cy="${yy - 22 - hh * .6 + droop * .5}" rx="22" ry="11" transform="rotate(${-30 + droop} ${x - 20} ${yy - 22 - hh * .6})" fill="${leaf}" stroke="${C.ink}" stroke-width="2"/><ellipse cx="${x + 20}" cy="${yy - 22 - hh * .8 + droop * .5}" rx="22" ry="11" transform="rotate(${30 - droop} ${x + 20} ${yy - 22 - hh * .8})" fill="${leaf}" stroke="${C.ink}" stroke-width="2"/>`; } }
    o += `<rect x="-500" y="930" width="${W + 1000}" height="300" fill="${_nt('#5a5f68', n)}"/>`;
    return o;
  }
  // airlock_in: full-frame airlock with round hatch. open 0..1 (animProps), light red|green, storm (dust outside)
  function airlock_in(p, S) {
    const n = p.dark ? .5 : 0, k = p.open || 0; let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="${_nt('#a9b0b6', n)}"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="400" fill="${_nt('#4a4f58', n)}"/>`; for (let x = -480; x < W + 500; x += 120) o += `<polygon points="${x},860 ${x + 60},860 ${x + 20},900 ${x - 40},900" fill="#f5c842" opacity=".8"/>`;
    o += `<circle cx="960" cy="470" r="330" fill="${_nt('#7a8288', n)}" stroke="${C.ink}" stroke-width="7"/><circle cx="960" cy="470" r="270" fill="${p.storm ? '#b0764e' : '#d29a6a'}" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M690 560 Q960 520 1230 560 V740 H690 Z" fill="#b8613a" opacity="${k}"/>`;
    if (p.storm && k > 0) o += dust_storm({ density: .7 * k, seed: 3 }, S);
    o += g(`translate(960 470) translate(${-k * 560} 0)`, `<circle r="270" fill="${_nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="6"/><circle r="200" fill="none" stroke="${_nt('#9aa1a9', n)}" stroke-width="10"/><circle r="70" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="5"/><path d="M-60 0 H60 M0 -60 V60" stroke="${C.ink}" stroke-width="10"/><circle cy="-140" r="40" fill="#1a2430" stroke="${C.ink}" stroke-width="4"/>`);
    const lc = p.light === 'green' ? '#5fd08a' : '#ff3a2a'; o += `<rect x="1360" y="200" width="90" height="90" rx="12" fill="#2a2c32" stroke="${C.ink}" stroke-width="4"/><circle cx="1405" cy="245" r="30" fill="${lc}" opacity="${p.light === 'green' ? 1 : .55 + .45 * (Math.sin(S * 6) > 0)}"/><circle cx="1405" cy="245" r="70" fill="${lc}" opacity=".15"/>`;
    o += `<text x="960" y="90" font-family="Anton" font-size="56" fill="${C.ink}" text-anchor="middle" letter-spacing="6">AIRLOCK</text>`;
    return o;
  }
  // dust_storm: full-frame blowing dust overlay. density 0..1, seed
  function dust_storm(p, S) { const d = p.density ?? .7, r = rng(p.seed || 9); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1800" fill="#b8703f" opacity="${.45 * d}"/>`; for (let i = 0; i < 60; i++) { const y = -100 + r() * (H + 200), sp = .6 + r(), x = ((r() * (W + 800) + S * 700 * sp) % (W + 800)) - 400, len = 80 + r() * 260; o += `<line x1="${x}" y1="${y}" x2="${x + len}" y2="${y + len * .08}" stroke="${r() < .5 ? '#d9a070' : '#8a4a2a'}" stroke-width="${3 + r() * 6}" opacity="${(.25 + r() * .35) * d}" stroke-linecap="round"/>`; } return o; }
  // gauge: big dial close-up (centre). value 0..100 (animProps), label, unit
  function gauge(p) { const v = clamp(p.value ?? 50, 0, 100), a = (-120 + v * 2.4) * Math.PI / 180, col = v < 25 ? '#ff4a3a' : v < 50 ? '#f5c842' : '#5fd08a';
    let o = `<circle r="300" fill="#2a2c32" stroke="${C.ink}" stroke-width="10"/><circle r="270" fill="#f4f0e6"/>`;
    for (let i = 0; i <= 20; i++) { const b = (-120 + i * 12) * Math.PI / 180; o += `<line x1="${Math.sin(b) * 220}" y1="${-Math.cos(b) * 220}" x2="${Math.sin(b) * (i % 5 ? 250 : 262)}" y2="${-Math.cos(b) * (i % 5 ? 250 : 262)}" stroke="${i < 5 ? '#ff4a3a' : C.ink}" stroke-width="${i % 5 ? 4 : 8}"/>`; }
    o += `<line x1="0" y1="0" x2="${Math.sin(a) * 210}" y2="${-Math.cos(a) * 210}" stroke="${C.ink}" stroke-width="14" stroke-linecap="round"/><circle r="26" fill="${C.ink}"/>`;
    o += `<text y="140" font-family="Anton" font-size="92" fill="${col}" stroke="${C.ink}" stroke-width="4" paint-order="stroke" text-anchor="middle">${Math.round(v)}${esc(p.unit ?? '%')}</text><text y="215" font-family="Anton" font-size="50" fill="${C.ink}" text-anchor="middle" letter-spacing="4">${esc(p.label || 'OXYGEN')}</text>`; return o; }
  // console: computer screen close-up (centre). title, lines [str|{t,red}], size, cursor
  function console_screen(p, S) { const w = p.w || 1300, h = p.h || 720, sz = p.size || 58; let o = `<rect x="${-w / 2 - 40}" y="${-h / 2 - 40}" width="${w + 80}" height="${h + 80}" rx="30" fill="#3a3e46" stroke="${C.ink}" stroke-width="8"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="#0c1a14"/>`;
    if (p.title) o += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${sz * 1.5}" fill="#1f4a34"/><text x="${-w / 2 + 30}" y="${-h / 2 + sz * 1.1}" font-family="Anton" font-size="${sz * .8}" fill="#bff5d0" letter-spacing="3">${esc(p.title)}</text>`;
    let y = -h / 2 + (p.title ? sz * 2.7 : sz * 1.4); for (const l of (p.lines || [])) { const t = typeof l === 'string' ? l : l.t, red = typeof l === 'object' && l.red; o += `<text x="${-w / 2 + 40}" y="${y}" font-family="Anton" font-size="${sz}" fill="${red ? '#ff6a5a' : '#7ff0a8'}" letter-spacing="2">${esc(t)}</text>`; y += sz * 1.35; }
    if (p.cursor !== false) o += `<rect x="${-w / 2 + 40}" y="${y - sz * .8}" width="${sz * .5}" height="${sz * .9}" fill="#7ff0a8" opacity="${Math.sin(S * 6) > 0 ? 1 : 0}"/>`; return o; }
  // mars_map: route map close-up (centre). base [x,y], target [x,y], route 0..1 (animProps), labels [{t,x,y,color,size}], pulse
  function mars_map(p, S) { const r = rng(p.seed || 2); let o = `<rect x="-760" y="-440" width="1520" height="880" rx="20" fill="#3a2016" stroke="${C.ink}" stroke-width="8"/><rect x="-730" y="-410" width="1460" height="820" fill="#b8613a"/>`;
    for (let i = 0; i < 16; i++) { const x = -680 + r() * 1360, y = -360 + r() * 720, w = 30 + r() * 90; o += `<ellipse cx="${x}" cy="${y}" rx="${w}" ry="${w * .8}" fill="none" stroke="#7a3a22" stroke-width="5"/>`; }
    for (let x = -730; x <= 730; x += 146) o += `<line x1="${x}" y1="-410" x2="${x}" y2="410" stroke="#e8b08a" stroke-width="2" opacity=".4"/>`; for (let y = -410; y <= 410; y += 164) o += `<line x1="-730" y1="${y}" x2="730" y2="${y}" stroke="#e8b08a" stroke-width="2" opacity=".4"/>`;
    const b = p.base || [-420, 260], t = p.target || [380, -250], k = p.route || 0;
    if (k > 0) o += `<line x1="${b[0]}" y1="${b[1]}" x2="${lerp(b[0], t[0], k)}" y2="${lerp(b[1], t[1], k)}" stroke="#f5c842" stroke-width="12" stroke-dasharray="30 16"/>`;
    o += `<circle cx="${b[0]}" cy="${b[1]}" r="22" fill="#fff" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.target !== false) o += `<circle cx="${t[0]}" cy="${t[1]}" r="${30 + 30 * ((S * .8) % 1)}" fill="none" stroke="#ff4a3a" stroke-width="6" opacity="${1 - (S * .8) % 1}"/><circle cx="${t[0]}" cy="${t[1]}" r="16" fill="#ff4a3a" stroke="${C.ink}" stroke-width="4"/>`;
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 52}" fill="${l.color || '#fff'}" stroke="#000" stroke-width="7" paint-order="stroke" text-anchor="middle" letter-spacing="2">${esc(l.t)}</text>`; return o; }
  // oxy_machine: oxygen generator (feet at y=0). broken (sparks + red), night
  function oxy_machine(p, S) { const n = p.night; let o = `<rect x="-170" y="-420" width="340" height="420" rx="14" fill="${_nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-130" y="-380" width="260" height="110" fill="#1d1f24"/><text x="0" y="-310" font-family="Anton" font-size="${p.broken ? 46 : 40}" fill="${p.broken ? '#ff4a3a' : '#7ff0a8'}" text-anchor="middle" opacity="${p.broken ? (.5 + .5 * (Math.sin(S * 8) > 0)) : 1}">${p.broken ? 'FAULT' : 'O2  OK'}</text>`;
    o += `<rect x="-130" y="-240" width="110" height="200" rx="40" fill="${_nt('#5f8fb8', n)}" stroke="${C.ink}" stroke-width="4"/><text x="-75" y="-130" font-family="Anton" font-size="40" fill="#fff" text-anchor="middle">H₂O</text><rect x="20" y="-240" width="110" height="200" rx="40" fill="${_nt('#e8e4dc', n)}" stroke="${C.ink}" stroke-width="4"/><text x="75" y="-130" font-family="Anton" font-size="44" fill="${C.ink}" text-anchor="middle">O₂</text><path d="M170 -300 H260 V-560" stroke="${_nt('#8a9098', n)}" stroke-width="26" fill="none"/>`;
    if (p.broken) for (let i = 0; i < 7; i++) { const a = (S * 9 + i * 1.3) % 6.28, k = (S * 3 + i / 7) % 1; o += `<line x1="150" y1="-260" x2="${150 + Math.cos(a) * 80 * k}" y2="${-260 + Math.sin(a) * 80 * k}" stroke="#ffe680" stroke-width="5" opacity="${1 - k}"/>`; }
    return o; }
  // radio_set: base radio with speaker waves (feet at y=0). wave (bool), night, freq text
  function radio_set(p, S) { let o = `<rect x="-260" y="-260" width="520" height="260" rx="20" fill="${_nt('#4a4f58', p.night)}" stroke="${C.ink}" stroke-width="6"/><circle cx="-130" cy="-130" r="80" fill="#2a2c32" stroke="${C.ink}" stroke-width="4"/>`; for (let i = 1; i < 5; i++) o += `<circle cx="-130" cy="-130" r="${i * 17}" fill="none" stroke="#4a4c52" stroke-width="4"/>`;
    o += `<rect x="-10" y="-210" width="220" height="80" rx="8" fill="#0c1a14" stroke="${C.ink}" stroke-width="4"/><text x="100" y="-153" font-family="Anton" font-size="46" fill="#7ff0a8" text-anchor="middle">${esc(p.freq || '401.5')}</text><circle cx="40" cy="-70" r="28" fill="#8a9098" stroke="${C.ink}" stroke-width="4"/><circle cx="160" cy="-70" r="28" fill="#8a9098" stroke="${C.ink}" stroke-width="4"/><line x1="200" y1="-260" x2="230" y2="-470" stroke="${C.ink}" stroke-width="7"/>`;
    if (p.wave) for (let i = 0; i < 3; i++) { const k = (S * 1.2 + i / 3) % 1; o += `<path d="M${-260 - 40 - k * 160} ${-210 - k * 30} Q${-310 - k * 200} -130 ${-260 - 40 - k * 160} ${-50 + k * 30}" stroke="#7ff0a8" stroke-width="8" fill="none" opacity="${1 - k}"/>`; }
    return o; }
  // helmet_view: inside-the-helmet mask (draw LAST): visor rim + reflections. hud text
  function helmet_view(p) { const id = uid('hv'); return `<defs><mask id="${id}"><rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#fff"/><ellipse cx="960" cy="560" rx="900" ry="520" fill="#000"/></mask></defs><rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#15171c" mask="url(#${id})"/><ellipse cx="960" cy="560" rx="900" ry="520" fill="none" stroke="#3a3e46" stroke-width="26"/><path d="M300 300 Q520 140 820 120" stroke="#fff" stroke-width="16" opacity=".18" fill="none" stroke-linecap="round"/>${p.hud ? `<text x="1580" y="880" font-family="Anton" font-size="44" fill="${p.hudRed ? '#ff5a4a' : '#7ff0a8'}" text-anchor="end" letter-spacing="3">${esc(p.hud)}</text>` : ''}`; }

  // ===== Stories assets: Viking age (story 005, Reborn as Nobody) — added only, nothing above changed =====
  // fjord: full frame Norwegian fjord. top = waterline y, snow (white peaks + shore), night 0..1, shore = y of a foreground strip (or false)
  function fjord(p, S) {
    const y = p.top ?? 700, n = p.night || 0, snow = !!p.snow;
    const far = mix('#7d8fa6', '#1c2434', n), mid = mix('#4f6070', '#141b26', n), near = mix('#3a4a3c', '#0f1512', n), wat = mix(p.water || '#4d7590', '#0f1a28', n);
    const cap = snow ? mix('#f2f5f8', '#8a96a8', n) : null;
    let o = `<path d="M600 ${y} L780 ${y - 300} L900 ${y - 240} L1040 ${y - 380} L1200 ${y - 260} L1340 ${y} Z" fill="${far}"/>`;
    if (cap) o += `<path d="M960 ${y - 300} L1040 ${y - 380} L1110 ${y - 320} L1070 ${y - 300} L1040 ${y - 320} Z" fill="${cap}"/>`;
    o += `<path d="M-400 ${y + 10} L-400 ${y - 640} L80 ${y - 600} L320 ${y - 420} L560 ${y - 200} L760 ${y + 10} Z" fill="${mid}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M2400 ${y + 10} L2400 ${y - 660} L1880 ${y - 620} L1640 ${y - 440} L1380 ${y - 180} L1180 ${y + 10} Z" fill="${mid}" stroke="${C.ink}" stroke-width="3"/>`;
    if (cap) o += `<path d="M-400 ${y - 640} L80 ${y - 600} L200 ${y - 510} L120 ${y - 540} L20 ${y - 500} L-120 ${y - 560} L-400 ${y - 540} Z" fill="${cap}"/><path d="M2400 ${y - 660} L1880 ${y - 620} L1760 ${y - 530} L1860 ${y - 560} L1960 ${y - 520} L2100 ${y - 580} L2400 ${y - 560} Z" fill="${cap}"/>`;
    const r = rng(p.seed || 3);
    for (let i = 0; i < 14; i++) { const x = -300 + r() * 900, yy = y - 40 - r() * 360; o += `<path d="M${x} ${yy} l${10 + r() * 14} ${60 + r() * 40} l-${20 + r() * 20} 0 Z" fill="${shade(near, .1)}" opacity=".7"/>`; }
    for (let i = 0; i < 14; i++) { const x = 1300 + r() * 900, yy = y - 40 - r() * 380; o += `<path d="M${x} ${yy} l${10 + r() * 14} ${60 + r() * 40} l-${20 + r() * 20} 0 Z" fill="${shade(near, .1)}" opacity=".7"/>`; }
    o += `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${wat}"/>`;
    for (let i = 0; i < 16; i++) { const x = ((i * 211 + S * 18) % (W + 400)) - 200, yy = y + 24 + (i * 61) % Math.max(60, H - y); o += `<path d="M${x} ${yy} q24 -8 48 0 q24 8 48 0" stroke="${shade(wat, .22)}" stroke-width="4" fill="none"/>`; }
    if (p.shore !== undefined && p.shore !== false) { const sy = p.shore, sc = snow ? mix('#e9eef2', '#5a6270', n) : mix('#6f7f4a', '#1f2618', n); o += `<path d="M-400 ${sy + 30} Q400 ${sy - 30} 1000 ${sy + 10} T2400 ${sy} L2400 1400 L-400 1400 Z" fill="${sc}" stroke="${C.ink}" stroke-width="3"/>`; }
    return o;
  }
  // knarr: Viking ship (side view, waterline at y). sail (main colour), stripe, sailUp (default true), dragon, shields, crew (heads), cargo, night, wreck, rowing
  function knarr(p, S) {
    const bob = Math.sin(S * 1.5 + (p.phase || 0)) * 7, rl = Math.sin(S * 1.1 + (p.phase || 0)) * (p.storm ? 5 : 1.6);
    const wood = p.night ? '#3a2a1e' : '#7a5236', dk = shade(wood, -.3), sl = p.sail || '#a8322c', st = p.stripe || '#efe2c8';
    const id = uid('kn');
    let o = '';
    if (p.sailUp !== false) {
      o += `<line x1="0" y1="-100" x2="0" y2="-640" stroke="${dk}" stroke-width="16"/><line x1="-270" y1="-610" x2="270" y2="-610" stroke="${dk}" stroke-width="12" stroke-linecap="round"/>`;
      const sail = `M-250 -605 L250 -605 Q285 -420 245 -220 L-245 -220 Q-285 -420 -250 -605 Z`;
      o += `<defs><clipPath id="${id}"><path d="${sail}"/></clipPath></defs><path d="${sail}" fill="${st}"/>`;
      o += `<g clip-path="url(#${id})">${[-250, -150, -50, 50, 150].map((x, i) => i % 2 === 0 ? `<rect x="${x}" y="-620" width="100" height="420" fill="${sl}"/>` : '').join('')}</g><path d="${sail}" fill="none" stroke="${C.ink}" stroke-width="5"/>`;
      o += `<path d="M-245 -220 L-430 -110 M245 -220 L430 -110 M0 -640 L-500 -150 M0 -640 L500 -150" stroke="#2a2018" stroke-width="3"/>`;
    } else o += `<line x1="0" y1="-100" x2="0" y2="-360" stroke="${dk}" stroke-width="14"/>`;
    if (p.crew) { const r = rng(p.crewSeed || 5); for (let i = 0; i < p.crew; i++) { const x = -340 + (i + .5) * (680 / p.crew), hc = ['#4a3324', '#b9a37a', '#8a5a2a', '#2a1d14', '#c9773a'][Math.floor(r() * 5)]; o += `<rect x="${x - 22}" y="-160" width="44" height="60" fill="${['#6b7a4a', '#5a6a7a', '#7a4a3a', '#9a8a6a'][i % 4]}" stroke="${C.ink}" stroke-width="3"/><circle cx="${x}" cy="-176" r="22" fill="#f1d9bf" stroke="${C.ink}" stroke-width="3"/><path d="M${x - 22} -178 A22 22 0 0 1 ${x + 22} -178 Z" fill="${hc}" stroke="${C.ink}" stroke-width="3"/>`; } }
    if (p.cargo) o += `<rect x="-200" y="-150" width="90" height="50" rx="10" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/><rect x="120" y="-160" width="70" height="60" rx="8" fill="#9a7048" stroke="${C.ink}" stroke-width="3"/><ellipse cx="260" cy="-130" rx="48" ry="30" fill="#efe9dc" stroke="${C.ink}" stroke-width="3"/><circle cx="300" cy="-140" r="14" fill="#3a3030"/>`;
    const hull = `M-520 -300 Q-470 -150 -390 -60 Q-220 18 0 18 Q220 18 390 -60 Q470 -150 520 -300 L496 -300 Q450 -170 360 -110 L-360 -110 Q-450 -170 -496 -300 Z`;
    o += `<path d="${hull}" fill="${wood}" stroke="${C.ink}" stroke-width="6" stroke-linejoin="round"/>`;
    o += `<path d="M-430 -110 Q-300 -40 0 -36 Q300 -40 430 -110 M-400 -80 Q-250 -6 0 -2 Q250 -6 400 -80" stroke="${dk}" stroke-width="4" fill="none"/>`;
    o += `<path d="M-500 -300 Q-540 -360 -490 -380 Q-450 -380 -470 -340" stroke="${C.ink}" stroke-width="5" fill="${wood}"/>`;
    if (p.dragon) o += `<path d="M500 -300 Q520 -380 580 -400 L620 -390 L590 -370 L600 -350 L560 -355 Q530 -330 520 -300 Z" fill="${wood}" stroke="${C.ink}" stroke-width="5"/><circle cx="582" cy="-384" r="5" fill="#f5c842"/>`;
    else o += `<path d="M500 -300 Q540 -360 490 -380 Q450 -380 470 -340" stroke="${C.ink}" stroke-width="5" fill="${wood}"/>`;
    if (p.shields) for (let i = 0; i < 9; i++) { const x = -320 + i * 80; o += `<circle cx="${x}" cy="-102" r="30" fill="${['#c9a03a', '#a8322c', '#efe2c8'][i % 3]}" stroke="${C.ink}" stroke-width="4"/><circle cx="${x}" cy="-102" r="8" fill="#8a9098" stroke="${C.ink}" stroke-width="2"/>`; }
    if (p.rowing) { const a = Math.sin(S * 3) * 14; for (let i = 0; i < 6; i++) o += `<line x1="${-260 + i * 100}" y1="-80" x2="${-300 + i * 100 + a}" y2="40" stroke="#5b4433" stroke-width="8" stroke-linecap="round"/>`; }
    o += `<path d="M-420 0 q30 -12 60 0 t60 0 t60 0 M200 4 q30 -12 60 0 t60 0 t60 0" stroke="#e8f2f6" stroke-width="5" fill="none" opacity=".7"/>`;
    if (p.night) o = o.replace(/#f1d9bf/g, '#a89a8a');
    return g(`translate(0 ${bob}) rotate(${rl})`, o);
  }
  // deck: full frame "on board" view: sea behind must be drawn first. rail (y of gunwale top), mastX (or false), sail (stripe colour band at top), storm, night, wet
  function deck(p, S) {
    const ry = p.rail ?? 760, roll = Math.sin(S * 1.1) * (p.storm ? 3 : 1.2), wood = p.night ? '#3a2a1e' : '#7a5236', dk = shade(wood, -.3);
    let o = '';
    if (p.mastX !== false) { const mx = p.mastX ?? 1500; o += `<rect x="${mx - 26}" y="-300" width="52" height="${ry + 420}" fill="${dk}" stroke="${C.ink}" stroke-width="4"/>`; if (p.sail !== false) { const sl = p.sail || '#a8322c'; o += `<path d="M${mx - 700} -300 L${mx + 700} -300 L${mx + 640} 120 Q${mx} 160 ${mx - 640} 120 Z" fill="#efe2c8" stroke="${C.ink}" stroke-width="5"/>${[-700, -420, -140, 140, 420].map((x, i) => i % 2 === 0 ? `<path d="M${mx + x} -300 L${mx + x + 140} -300 L${mx + x + 140} ${120 + Math.abs(x + 70) * -.04 + 30} L${mx + x} ${120 + Math.abs(x) * -.04 + 30} Z" fill="${sl}"/>` : '').join('')}`; } o += `<line x1="${mx}" y1="0" x2="-200" y2="${ry}" stroke="#2a2018" stroke-width="4"/><line x1="${mx}" y1="0" x2="${W + 300}" y2="${ry}" stroke="#2a2018" stroke-width="4"/>`; }
    let d = `<rect x="-400" y="${ry}" width="${W + 800}" height="50" fill="${wood}" stroke="${C.ink}" stroke-width="5"/><rect x="-400" y="${ry + 50}" width="${W + 800}" height="${H}" fill="${shade(wood, .12)}"/>`;
    for (let yy = ry + 110; yy < H + 200; yy += 70) d += `<line x1="-400" y1="${yy}" x2="${W + 400}" y2="${yy}" stroke="${dk}" stroke-width="4"/>`;
    for (let x = -200; x < W + 200; x += 320) d += `<rect x="${x}" y="${ry - 6}" width="26" height="62" fill="${dk}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.wet) d += `<rect x="-400" y="${ry + 50}" width="${W + 800}" height="${H}" fill="#9fc8da" opacity=".12"/>`;
    if (p.storm) { const r = rng(Math.floor(S * 2) + 3); for (let i = 0; i < 10; i++) d += `<circle cx="${r() * W}" cy="${ry - 40 - r() * 260}" r="${8 + r() * 20}" fill="#e8f2f6" opacity="${.4 + r() * .4}"/>`; }
    o += g(`rotate(${roll} 960 ${ry})`, d);
    if (p.night) o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05070c" opacity=".35"/>`;
    return o;
  }
  // longhouse: Viking longhouse exterior, feet at y. w, snow (white roof), turf colour, lit (door glow), smoke, door (open), night
  function longhouse(p, S) {
    const w = p.w || 900, h = p.h || 200, wood = p.night ? '#3a2a1e' : '#6b4a32', roof = p.snow ? (p.night ? '#9aa4b4' : '#eef2f5') : (p.turf || (p.night ? '#2f3a22' : '#6f8a3e'));
    let o = `<path d="M${-w / 2} 0 Q${-w / 2 - 20} ${-h / 2} ${-w / 2 + 10} ${-h} L${w / 2 - 10} ${-h} Q${w / 2 + 20} ${-h / 2} ${w / 2} 0 Z" fill="${wood}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let x = -w / 2 + 50; x < w / 2; x += 50) o += `<line x1="${x}" y1="${-h + 4}" x2="${x}" y2="-2" stroke="${shade(wood, -.25)}" stroke-width="4"/>`;
    o += `<path d="M${-w / 2 - 60} ${-h + 10} Q0 ${-h - 230} ${w / 2 + 60} ${-h + 10} Q0 ${-h - 150} ${-w / 2 - 60} ${-h + 10} Z" fill="${shade(roof, -.15)}"/><path d="M${-w / 2 - 60} ${-h + 10} Q${-w / 3} ${-h - 170} 0 ${-h - 170} Q${w / 3} ${-h - 170} ${w / 2 + 60} ${-h + 10} Z" fill="${roof}" stroke="${C.ink}" stroke-width="5"/>`;
    if (!p.snow) { const r = rng(p.seed || 2); for (let i = 0; i < 18; i++) { const x = -w / 2 + r() * w, yy = -h - 20 - r() * 120; o += `<path d="M${x} ${yy} l6 -16 l6 16" stroke="${shade(roof, -.25)}" stroke-width="3" fill="none"/>`; } }
    const dx = p.doorX || 0, lit = p.lit;
    o += `<rect x="${dx - 46}" y="-150" width="92" height="150" rx="8" fill="${p.door === 'open' || lit ? '#ffb24a' : '#3a2a1c'}" stroke="${C.ink}" stroke-width="5"/>`;
    if (lit) o += `<circle cx="${dx}" cy="-60" r="160" fill="#ffb24a" opacity=".14"/>`;
    if (p.door !== 'open') o += `<line x1="${dx}" y1="-150" x2="${dx}" y2="0" stroke="${C.ink}" stroke-width="3" opacity="${lit ? .4 : 1}"/>`;
    if (p.smoke) for (let i = 0; i < 5; i++) { const k = ((S * .25 + i / 5) % 1); o += `<circle cx="${80 + k * 60}" cy="${-h - 170 - k * 260}" r="${20 + k * 40}" fill="#cfd2d6" opacity="${.5 * (1 - k)}"/>`; }
    return o;
  }
  // longhouse_in: full frame inside a longhouse. hearthX, fire (default true), dark (0..1), loom, shields, beams, smoke
  function longhouse_in(p, S) {
    const dk = typeof p.dark === 'number' ? p.dark : (p.dark ? .45 : 0), wall = p.wall || '#5a4030';
    let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -300; x < W + 300; x += 60) o += `<line x1="${x}" y1="0" x2="${x}" y2="900" stroke="${shade(wall, -.22)}" stroke-width="5"/>`;
    o += `<path d="M-400 -300 L${W / 2} 40 L${W + 400} -300 Z" fill="${shade(wall, -.35)}"/>`;
    if (p.beams !== false) for (const x of [180, 700, 1220, 1740]) o += `<rect x="${x - 22}" y="0" width="44" height="900" fill="#3a2a1c" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-400" y="120" width="${W + 800}" height="30" fill="#3a2a1c"/>`;
    o += `<rect x="-400" y="700" width="${W + 800}" height="40" fill="#6b4f39" stroke="${C.ink}" stroke-width="4"/><rect x="-400" y="740" width="${W + 800}" height="140" fill="#4a3826"/>`;
    o += `<rect x="-400" y="880" width="${W + 800}" height="420" fill="#6a5a44"/>`;
    const r = rng(p.seed || 6); for (let i = 0; i < 50; i++) { const x = r() * W, y = 900 + r() * 180; o += `<ellipse cx="${x}" cy="${y}" rx="${10 + r() * 20}" ry="4" fill="#5a4a36"/>`; }
    if (p.shields !== false) for (const [x, c] of [[440, '#a8322c'], [960, '#c9a03a'], [1480, '#2f4f8a']]) o += `<circle cx="${x}" cy="420" r="70" fill="${c}" stroke="${C.ink}" stroke-width="5"/><path d="M${x} 350 V490 M${x - 70} 420 H${x + 70}" stroke="${C.ink}" stroke-width="4" opacity=".5"/><circle cx="${x}" cy="420" r="18" fill="#8a9098" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.loom) { const lx = p.loomX || 1640; o += `<line x1="${lx - 110}" y1="300" x2="${lx - 80}" y2="700" stroke="#5b4433" stroke-width="14"/><line x1="${lx + 110}" y1="300" x2="${lx + 80}" y2="700" stroke="#5b4433" stroke-width="14"/><rect x="${lx - 120}" y="290" width="240" height="16" fill="#5b4433"/><rect x="${lx - 90}" y="306" width="180" height="300" fill="#c9b48a" opacity=".9"/>${[0, 1, 2, 3, 4, 5].map(i => `<line x1="${lx - 80 + i * 32}" y1="600" x2="${lx - 80 + i * 32}" y2="640" stroke="#8a7a5a" stroke-width="2"/><circle cx="${lx - 80 + i * 32}" cy="650" r="11" fill="#7a7068" stroke="${C.ink}" stroke-width="2"/>`).join('')}`; }
    if (p.hearth !== false) { const hx = p.hearthX ?? 960; o += `<rect x="${hx - 300}" y="905" width="600" height="60" rx="26" fill="#6a6058" stroke="${C.ink}" stroke-width="4"/>`; for (let i = 0; i < 9; i++) o += `<circle cx="${hx - 270 + i * 68}" cy="935" r="16" fill="#8a8078" stroke="${C.ink}" stroke-width="2"/>`; if (p.fire !== false) { o += g(`translate(${hx - 90} 925) scale(.55)`, fire({ size: 1 }, S)) + g(`translate(${hx + 90} 925) scale(.5)`, fire({ size: 1 }, S + 1.3)); o += `<circle cx="${hx}" cy="880" r="420" fill="#ffb24a" opacity=".1"/>`; } }
    if (p.smoke !== false) o += `<polygon points="${W / 2 - 40},40 ${W / 2 + 40},40 ${W / 2 + 160},860 ${W / 2 - 160},860" fill="#d8d0c0" opacity=".07"/>`;
    if (dk) o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05060c" opacity="${dk}"/>`;
    return o;
  }
  // fog: full frame overlay (draw after the scene). density 0..1, seed, color
  function fog(p, S) { const d = p.density ?? .7, c = p.color || '#c9ced2', r = rng(p.seed || 4); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1800" fill="${c}" opacity="${.55 * d}"/>`; for (let i = 0; i < 22; i++) { const y = -100 + r() * (H + 200), sp = .3 + r() * .6, x = ((r() * (W + 1200) + S * 40 * sp) % (W + 1200)) - 600; o += `<ellipse cx="${x}" cy="${y}" rx="${260 + r() * 300}" ry="${60 + r() * 80}" fill="${c}" opacity="${(.25 + r() * .3) * d}"/>`; } return o; }
  // compass_bowl: close-up from above (centre): wooden bowl with water, wood chip and needle. angle (deg, 0 = needle points up/north; animProps), ripple, sea (true = the bowl rocks), label
  function compass_bowl(p, S) {
    const a = (p.angle ?? 0) + (p.sea ? Math.sin(S * 1.8) * 6 : 0);
    let o = `<ellipse cx="0" cy="40" rx="560" ry="420" fill="#00000033"/><circle r="480" fill="#7a5236" stroke="${C.ink}" stroke-width="8"/><circle r="430" fill="#5b3c26" stroke="${C.ink}" stroke-width="4"/><circle r="400" fill="#5d8aa6"/>`;
    for (let i = 0; i < 4; i++) { const k = ((S * .35 + i / 4) % 1); o += `<circle r="${60 + k * 330}" fill="none" stroke="#a8cde0" stroke-width="4" opacity="${(p.ripple === false ? .15 : .45) * (1 - k)}"/>`; }
    o += g(`rotate(${a})`, `<rect x="-60" y="-24" width="120" height="48" rx="10" fill="#c9a36a" stroke="${C.ink}" stroke-width="4"/><path d="M0 -300 L14 0 L0 300 L-14 0 Z" fill="#8a9098" stroke="${C.ink}" stroke-width="4"/><path d="M0 -300 L14 -150 L-14 -150 Z" fill="#c0262d" stroke="${C.ink}" stroke-width="3"/>`);
    if (p.label) o += `<text x="0" y="-470" text-anchor="middle" font-family="Arial Black, Arial" font-weight="900" font-size="64" fill="#f5c842" stroke="${C.ink}" stroke-width="3">${p.label}</text>`;
    return o;
  }
  // lodestone: close-up (centre) of a black magnetic stone with needles stuck to it. needles, stroke 0..1 (a hand strokes a needle along it; animProps), skin
  function lodestone(p, S) {
    let o = `<path d="M-300 60 Q-320 -120 -160 -170 Q40 -230 220 -150 Q340 -60 300 80 Q220 190 0 190 Q-240 190 -300 60 Z" fill="#2a2a30" stroke="${C.ink}" stroke-width="8"/><path d="M-200 -80 Q-120 -150 0 -150" stroke="#55565e" stroke-width="12" fill="none" stroke-linecap="round"/><circle cx="120" cy="40" r="20" fill="#3c3c44"/><circle cx="-120" cy="80" r="14" fill="#3c3c44"/>`;
    const ns = [[-240, -110, -40], [210, -140, 35], [280, 20, 80], [-280, 40, -95], [30, -190, 5]];
    for (let i = 0; i < (p.needles ?? 3); i++) { const [x, y, r] = ns[i % 5]; o += g(`translate(${x} ${y}) rotate(${r})`, `<line x1="0" y1="0" x2="0" y2="-150" stroke="#b8bec6" stroke-width="7" stroke-linecap="round"/><circle cx="0" cy="-146" r="6" fill="none" stroke="#b8bec6" stroke-width="3"/>`); }
    if (p.stroke !== undefined) { const k = p.stroke, x = -260 + k * 520, sk = p.skin || '#f1d9bf'; o += g(`translate(${x} -170)`, `<line x1="-90" y1="0" x2="90" y2="0" stroke="#b8bec6" stroke-width="8" stroke-linecap="round"/><rect x="-60" y="-110" width="110" height="100" rx="40" fill="${sk}" stroke="${C.ink}" stroke-width="5"/><rect x="-40" y="-320" width="90" height="220" fill="#7a6a54" stroke="${C.ink}" stroke-width="5"/>`); }
    return o;
  }
  // raven: black bird. fly (default true, flapping), perched, size via scale
  function raven(p, S) {
    const c = p.color || '#16171c';
    if (p.perched) return `<path d="M-50 -40 Q-10 -90 40 -60 L70 -64 L46 -48 Q40 -10 -10 0 L-60 30 L-40 -10 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><circle cx="30" cy="-62" r="4" fill="#fff"/><line x1="0" y1="0" x2="0" y2="14" stroke="${C.ink}" stroke-width="4"/>`;
    const fl = Math.sin(S * 9 + (p.phase || 0)) * 40;
    return `<path d="M-70 0 Q0 -20 70 0 L100 -6 L78 10 Q0 22 -70 10 L-100 20 L-84 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><path d="M-10 0 Q-60 ${-40 - fl} -130 ${-10 - fl * 1.4} Q-60 ${-10 - fl * .4} 10 4 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><path d="M10 0 Q50 ${-30 - fl * .8} 110 ${-6 - fl * 1.2} Q50 ${-6 - fl * .3} 20 6 Z" fill="${shade(c, .15)}" stroke="${C.ink}" stroke-width="3"/>`;
  }
  // ice_coast: full frame new land seen from the sea: glacier mountains, black sand beach. top (horizon), beach (y of black sand, or false), night
  function ice_coast(p, S) {
    const y = p.top ?? 640, n = p.night || 0, rock = mix('#3c4048', '#15171c', n), ice = mix('#eef4f8', '#7a8698', n), blue = mix('#b8d6e6', '#4a5a6e', n);
    let o = `<path d="M-400 ${y} L-100 ${y - 250} L160 ${y - 170} L420 ${y - 330} L700 ${y - 200} L980 ${y - 380} L1300 ${y - 220} L1560 ${y - 310} L1840 ${y - 160} L2400 ${y - 260} L2400 ${y + 20} L-400 ${y + 20} Z" fill="${rock}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M260 ${y - 220} L420 ${y - 330} L560 ${y - 260} L500 ${y - 200} L420 ${y - 250} L340 ${y - 190} Z M820 ${y - 280} L980 ${y - 380} L1160 ${y - 280} L1120 ${y - 150} L1040 ${y - 240} L980 ${y - 120} L920 ${y - 250} L860 ${y - 200} Z M1440 ${y - 250} L1560 ${y - 310} L1700 ${y - 230} L1600 ${y - 200} Z" fill="${ice}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M960 ${y - 150} L1000 ${y + 10} L940 ${y + 10} Z" fill="${blue}" opacity=".8"/>`;
    o += `<rect x="-400" y="${y + 20}" width="${W + 800}" height="${H}" fill="${mix(p.water || '#3f6b86', '#0f1a28', n)}"/>`;
    for (let i = 0; i < 12; i++) { const x = ((i * 193 + S * 24) % (W + 400)) - 200, yy = y + 50 + (i * 47) % 260; o += `<path d="M${x} ${yy} q22 -9 44 0 q22 9 44 0" stroke="#8fb6cc" stroke-width="4" fill="none" opacity=".6"/>`; }
    if (p.beach !== false && p.beach !== undefined) { const b = p.beach; o += `<path d="M-400 ${b} Q500 ${b - 40} 1100 ${b + 10} T2400 ${b - 10} L2400 1400 L-400 1400 Z" fill="${mix('#2a2a2e', '#0a0a0c', n)}" stroke="${C.ink}" stroke-width="3"/><path d="M-400 ${b} Q500 ${b - 40} 1100 ${b + 10} T2400 ${b - 10}" stroke="#e8f2f6" stroke-width="8" fill="none" opacity=".7"/>`; }
    return o;
  }
  // north_map: simple sea chart (centre 960,544): Norway coast right, islands, Iceland top-left. route (0..1 animProps along the true route), wrong (0..1 along a southward drift), ship marker, labels
  function north_map(p) {
    let o = `<rect x="-760" y="-470" width="1520" height="940" rx="20" fill="#d9c9a0" stroke="${C.ink}" stroke-width="8"/><rect x="-720" y="-430" width="1440" height="860" fill="#8fb3c4" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M720 -430 L560 -430 Q520 -300 470 -200 Q430 -120 450 -40 Q420 40 440 120 Q400 200 430 300 L460 430 L720 430 Z" fill="#9aa86a" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M-600 -330 Q-470 -400 -330 -350 Q-260 -300 -300 -230 Q-380 -190 -500 -210 Q-620 -240 -600 -330 Z" fill="#eef2f5" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M-80 -110 l30 -10 l10 20 l-30 10 Z M-40 -70 l20 -6 l8 16 l-22 6 Z" fill="#9aa86a" stroke="${C.ink}" stroke-width="3"/><path d="M60 230 Q120 160 200 200 Q230 300 150 360 Q60 340 60 230 Z" fill="#9aa86a" stroke="${C.ink}" stroke-width="4"/>`;
    const A = [440, 0], B = [-280, -280], k = clamp(p.route ?? 0, 0, 1);
    if (k > 0) o += `<path d="M${A[0]} ${A[1]} L${lerp(A[0], B[0], k)} ${lerp(A[1], B[1], k)}" stroke="#a8322c" stroke-width="10" stroke-dasharray="26 16" fill="none"/>`;
    const w = clamp(p.wrong ?? 0, 0, 1), Wd = [-140, 300], M = [140, -90];
    if (w > 0) o += `<path d="M${M[0]} ${M[1]} L${lerp(M[0], Wd[0], w)} ${lerp(M[1], Wd[1], w)}" stroke="#1d1f24" stroke-width="9" stroke-dasharray="20 14" fill="none"/>`;
    if (p.ship) o += g(`translate(${p.ship[0]} ${p.ship[1]}) scale(.12)`, `<path d="M-520 -300 Q-470 -150 -390 -60 Q-220 18 0 18 Q220 18 390 -60 Q470 -150 520 -300 Z" fill="#7a5236" stroke="${C.ink}" stroke-width="30"/><rect x="-250" y="-700" width="500" height="380" fill="#a8322c" stroke="${C.ink}" stroke-width="30"/>`);
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" text-anchor="middle" font-family="Arial Black, Arial" font-weight="900" font-size="${l.size || 40}" fill="${l.color || '#1d1f24'}">${l.t}</text>`;
    o += g('translate(620 -340)', `<circle r="50" fill="#efe2c8" stroke="${C.ink}" stroke-width="4"/><path d="M0 -40 L12 0 L0 40 L-12 0 Z" fill="#1d1f24"/><path d="M0 -40 L12 0 L-12 0 Z" fill="#c0262d"/><text y="-60" text-anchor="middle" font-family="Arial Black, Arial" font-size="34" fill="#1d1f24">N</text>`);
    return o;
  }
  // viking_gear: items for Viking scenes (feet/centre at x/y): kind = chest | barrel | sheep | oar | axe_log
  function viking_gear(p, S) {
    switch (p.kind) {
      case 'chest': return `<rect x="-80" y="-90" width="160" height="90" rx="8" fill="#7a5236" stroke="${C.ink}" stroke-width="4"/><rect x="-80" y="-90" width="160" height="22" fill="#5b3c26" stroke="${C.ink}" stroke-width="3"/><rect x="-10" y="-74" width="20" height="24" fill="#8a9098" stroke="${C.ink}" stroke-width="2"/>`;
      case 'barrel': return barrel({}, S);
      case 'sheep': { const b = Math.sin(S * 3) * 2; return `<ellipse cx="0" cy="${-70 + b}" rx="80" ry="50" fill="#efe9dc" stroke="${C.ink}" stroke-width="4"/><ellipse cx="78" cy="${-90 + b}" rx="26" ry="20" fill="#3a3030" stroke="${C.ink}" stroke-width="3"/><line x1="-40" y1="-30" x2="-40" y2="0" stroke="#3a3030" stroke-width="8"/><line x1="40" y1="-30" x2="40" y2="0" stroke="#3a3030" stroke-width="8"/>`; }
      case 'axe_log': return `<rect x="-60" y="-70" width="120" height="70" rx="10" fill="#8a6a45" stroke="${C.ink}" stroke-width="4"/><ellipse cy="-70" rx="60" ry="14" fill="#c9a36a" stroke="${C.ink}" stroke-width="3"/><line x1="10" y1="-80" x2="60" y2="-200" stroke="#6b4f39" stroke-width="10"/><path d="M50 -200 L90 -210 L80 -170 Z" fill="#9aa1a9" stroke="${C.ink}" stroke-width="3"/>`;
      default: return '';
    }
  }
  // ===== Story 006 (Titanic, 1912) assets — added for the nightly STORIES run =====
  // liner: 1912 four-funnel ocean liner, side view, bow to the right; origin = waterline centre. funnels (4), funnelColor, lit (portholes), night,
  // smoke, tilt (deg, + = bow down; animProps ok), part 'whole'|'stern'|'bow' (broken at breakX), lights (deck lamps), masts:false
  function liner(p, S) {
    const nf = p.funnels ?? 4, fc = p.funnelColor || '#d9a441', night = !!p.night, hullC = night ? '#15171c' : '#1f2228', white = night ? '#b9bcc0' : '#f2efe6';
    const lit = p.lit ?? night, win = lit ? '#ffd877' : (night ? '#3a3e46' : '#2a2e36');
    let o = '';
    if (p.masts !== false) o += `<line x1="-690" y1="-150" x2="-690" y2="-600" stroke="${C.ink}" stroke-width="8"/><line x1="640" y1="-160" x2="640" y2="-610" stroke="${C.ink}" stroke-width="8"/><path d="M-690 -590 L640 -600" stroke="${C.ink}" stroke-width="2.5" opacity=".7"/><path d="M640 -600 L790 -175 M-690 -590 L-800 -160" stroke="${C.ink}" stroke-width="2.5" opacity=".7"/>` + (p.nest !== false ? `<rect x="626" y="-470" width="28" height="22" fill="${hullC}" stroke="${C.ink}" stroke-width="3"/>` : '');
    const fx = nf === 4 ? [-380, -130, 120, 370] : nf === 1 ? [40] : nf === 2 ? [-120, 160] : [-260, 0, 260];
    fx.forEach((x, i) => {
      o += `<g transform="translate(${x} -228) skewX(-8)"><rect x="-46" y="-270" width="92" height="270" fill="${fc}" stroke="${C.ink}" stroke-width="5"/><rect x="-46" y="-270" width="92" height="58" fill="#1a1a1e" stroke="${C.ink}" stroke-width="5"/><line x1="-46" y1="-200" x2="46" y2="-200" stroke="${shade(fc, -.25)}" stroke-width="3"/></g>`;
      if (p.smoke && !(nf === 4 && i === 3)) for (let k = 0; k < 4; k++) { const q = ((S * .3 + k / 4 + i * .17) % 1); o += `<circle cx="${x - 40 - q * 260}" cy="${-510 - q * 120}" r="${26 + q * 50}" fill="${night ? '#4a4e56' : '#c9c6c0'}" opacity="${.55 * (1 - q)}"/>`; }
    });
    // superstructure
    o += `<rect x="-600" y="-232" width="1170" height="84" fill="${white}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let x = -585; x < 560; x += 26) o += `<rect x="${x}" y="-216" width="14" height="16" fill="${win}"/><rect x="${x}" y="-186" width="14" height="16" fill="${win}"/>`;
    o += `<rect x="-430" y="-262" width="140" height="32" fill="${white}" stroke="${C.ink}" stroke-width="4"/><rect x="460" y="-268" width="110" height="38" fill="${white}" stroke="${C.ink}" stroke-width="4"/><rect x="470" y="-260" width="90" height="12" fill="${win}"/>`;
    if (p.boats !== false) for (const x of [-560, -500, -440, -250, -190, 230, 290, 350, 410]) o += `<rect x="${x - 22}" y="-248" width="44" height="16" rx="7" fill="${white}" stroke="${C.ink}" stroke-width="3"/>`;
    // hull
    const hull = `M-800 -150 Q-812 -60 -760 0 L-760 50 L770 50 L770 0 Q790 -80 808 -172 Z`;
    o += `<path d="${hull}" fill="${hullC}" stroke="${C.ink}" stroke-width="6" stroke-linejoin="round"/><rect x="-760" y="2" width="1530" height="48" fill="#7a2a24"/><line x1="-770" y1="0" x2="790" y2="0" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<line x1="-790" y1="-140" x2="800" y2="-162" stroke="#d9a441" stroke-width="4"/>`;
    for (let r = 0; r < 2; r++) for (let x = -740; x < 760; x += 22) o += `<circle cx="${x}" cy="${-110 + r * 42 - (x + 760) * 0.008}" r="4.5" fill="${win}"/>`;
    if (lit) o += `<rect x="-800" y="-260" width="1600" height="260" fill="#ffd877" opacity=".05"/>`;
    if (p.lights) o += `<circle cx="0" cy="-200" r="700" fill="#ffd877" opacity=".05"/>`;
    // break
    const part = p.part || 'whole', bx = p.breakX ?? 40;
    if (part !== 'whole') {
      const id = uid('ln'), jag = Array.from({ length: 9 }, (_, i) => `L${bx + (i % 2 ? 26 : -22)} ${-640 + i * 90}`).join(' ');
      const clip = part === 'stern' ? `M-1000 -700 L${bx} -700 ${jag} L${bx} 100 L-1000 100 Z` : `M2000 -700 L${bx} -700 ${jag} L${bx} 100 L2000 100 Z`;
      o = `<defs><clipPath id="${id}"><path d="${clip}"/></clipPath></defs><g clip-path="url(#${id})">${o}</g>`;
    }
    const tilt = p.tilt || 0;
    return tilt ? g(`rotate(${tilt})`, o) : o;
  }
  // iceberg: jagged ice mountain; origin = waterline centre. w, h, seed, night, under (pale submerged part)
  function iceberg(p) {
    const w = p.w || 700, h = p.h || 420, r = rng(p.seed || 7), night = !!p.night;
    const c1 = night ? '#9fb2c4' : '#eef6fb', c2 = night ? '#6f8396' : '#bcd6e6', c3 = night ? '#4f6476' : '#8fb6cf';
    const pts = []; const n = 11; for (let i = 0; i <= n; i++) { const k = i / n, x = -w / 2 + k * w; const env = Math.sin(k * Math.PI); const y = -(h * (.25 + .75 * env) * (.65 + r() * .5)); pts.push([x, i === 0 || i === n ? 0 : y]); }
    let path = `M${pts[0][0]} 0 ` + pts.map(q => `L${q[0].toFixed(0)} ${q[1].toFixed(0)}`).join(' ') + ' Z';
    let o = p.under !== false ? `<path d="M${-w * .62} 0 Q0 ${h * .9} ${w * .62} 0 Z" fill="${c2}" opacity=".22"/>` : '';
    o += `<path d="${path}" fill="${c1}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`;
    for (let i = 1; i < n; i += 2) o += `<path d="M${pts[i][0]} ${pts[i][1]} L${pts[i][0] + w * .05} 0 L${pts[i + 1][0]} ${pts[i + 1][1]} Z" fill="${c2}" opacity=".85"/>`;
    o += `<path d="M${-w * .3} ${-h * .3} l${w * .1} ${-h * .1} l${w * .06} ${h * .14}" stroke="${c3}" stroke-width="4" fill="none"/>`;
    return o;
  }
  // crows_nest: lookout basket on the foremast (foreground, seen from behind); feet of lookouts at y; bell:true
  function crows_nest(p, S) {
    let o = `<rect x="-26" y="0" width="52" height="400" fill="#2a2420" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M-300 -10 L300 -10 L280 140 L-280 140 Z" fill="#3a3430" stroke="${C.ink}" stroke-width="5"/><rect x="-310" y="-24" width="620" height="22" rx="8" fill="#4a423c" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -250; x <= 250; x += 70) o += `<line x1="${x}" y1="0" x2="${x * .93}" y2="140" stroke="#2a2420" stroke-width="5"/>`;
    if (p.bell !== false) { const sw = p.ring ? Math.sin(S * 14) * 22 : 0; o += `<line x1="220" y1="-24" x2="220" y2="-110" stroke="${C.ink}" stroke-width="6"/>` + g(`translate(220 -110) rotate(${sw})`, `<path d="M-26 50 Q-26 6 0 4 Q26 6 26 50 Z" fill="#c9a03a" stroke="${C.ink}" stroke-width="4"/><circle cy="56" r="6" fill="${C.ink}"/>`); }
    return o;
  }
  // boat_deck: full frame, on the liner's boat deck looking out to sea (draw sky + sea first). rail (y), davits [x…], boats [x…] (boat hanging), tilt (deg list),
  // wall:true (white deckhouse on the left), lamps, ice (chunks on deck), night
  function boat_deck(p, S) {
    const ry = p.rail ?? 700, night = p.night !== false, wood = night ? '#6a5a48' : '#b39a78';
    let o = '';
    o += `<rect x="-400" y="${ry + 60}" width="${W + 800}" height="${H}" fill="${wood}"/>`;
    for (let i = 0; i < 9; i++) { const y = ry + 70 + i * i * 9 + i * 18; o += `<line x1="-400" y1="${y}" x2="${W + 400}" y2="${y}" stroke="${shade(wood, -.2)}" stroke-width="3"/>`; }
    o += `<rect x="-400" y="${ry}" width="${W + 800}" height="12" fill="#e8e2d4" stroke="${C.ink}" stroke-width="3"/><rect x="-400" y="${ry + 52}" width="${W + 800}" height="10" fill="#e8e2d4" stroke="${C.ink}" stroke-width="3"/>`;
    for (let x = -380; x < W + 400; x += 60) o += `<line x1="${x}" y1="${ry + 12}" x2="${x}" y2="${ry + 52}" stroke="#e8e2d4" stroke-width="5"/>`;
    for (const x of (p.davits || [])) o += `<path d="M${x} ${ry + 60} L${x} ${ry - 260} Q${x} ${ry - 330} ${x + 70} ${ry - 330}" stroke="#d8d2c4" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M${x} ${ry + 60} L${x} ${ry - 260} Q${x} ${ry - 330} ${x + 70} ${ry - 330}" stroke="${C.ink}" stroke-width="3" fill="none" opacity=".6"/>${(p.ropes ?? true) ? `<line x1="${x + 70}" y1="${ry - 330}" x2="${x + 70}" y2="${H + 100}" stroke="#c9b48a" stroke-width="4"/>` : ''}`;
    for (const x of (p.boats || [])) o += g(`translate(${x} ${ry - 110})`, `<line x1="-200" y1="-230" x2="-200" y2="-40" stroke="#c9b48a" stroke-width="4"/><line x1="200" y1="-230" x2="200" y2="-40" stroke="#c9b48a" stroke-width="4"/><path d="M-260 -60 L260 -60 Q240 10 160 30 L-160 30 Q-240 10 -260 -60 Z" fill="#f2efe6" stroke="${C.ink}" stroke-width="5"/><line x1="-250" y1="-40" x2="250" y2="-40" stroke="#8a6a45" stroke-width="6"/>`);
    if (p.wall) o += `<rect x="-400" y="${ry - 520}" width="${560}" height="${580}" fill="${night ? '#b9b6ae' : '#f2efe6'}" stroke="${C.ink}" stroke-width="5"/>${[-300, -160, 0].map(x => `<rect x="${x}" y="${ry - 400}" width="80" height="110" rx="8" fill="${p.lit !== false ? '#ffd877' : '#3a3e46'}" stroke="${C.ink}" stroke-width="4"/>`).join('')}<rect x="60" y="${ry - 260}" width="90" height="320" fill="#8a6a45" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.lamps) for (const x of p.lamps) o += `<circle cx="${x}" cy="${ry - 300}" r="14" fill="#ffd877" stroke="${C.ink}" stroke-width="3"/><circle cx="${x}" cy="${ry - 300}" r="55" fill="#ffd877" opacity=".18"/>`;
    if (p.ice) { const r = rng(p.iceSeed || 3); for (let i = 0; i < 14; i++) { const x = 200 + r() * 1500, y = ry + 120 + r() * 300, s = 14 + r() * 40; o += `<path d="M${x - s} ${y} L${x - s * .5} ${y - s * .8} L${x + s * .6} ${y - s * .7} L${x + s} ${y} Z" fill="#e6f2f8" stroke="${C.ink}" stroke-width="3"/>`; } }
    const tilt = p.tilt || 0;
    return tilt ? g(`rotate(${tilt} 960 ${ry})`, o) : o;
  }
  // lifeboat: wooden lifeboat on the water, origin = waterline centre. w, people (count of seated passengers), seed, capsized (keel up), oars, num, lamp, ropes (being lowered), night
  function lifeboat(p, S) {
    const w = p.w || 560, night = !!p.night, r = rng(p.seed || 9), bob = Math.sin(S * 1.4 + (p.phase || 0)) * 5;
    const wc = night ? '#c9c4b8' : '#f2efe6';
    let o = '';
    if (p.ropes) o += `<line x1="${-w * .36}" y1="-60" x2="${-w * .36}" y2="-1400" stroke="#c9b48a" stroke-width="5"/><line x1="${w * .36}" y1="-60" x2="${w * .36}" y2="-1400" stroke="#c9b48a" stroke-width="5"/>`;
    if (p.capsized) {
      o += `<path d="M${-w / 2} 0 Q${-w / 2 + 20} -78 0 -88 Q${w / 2 - 20} -78 ${w / 2} 0 Z" fill="${night ? '#8a8478' : '#d8d2c4'}" stroke="${C.ink}" stroke-width="5"/>`;
      for (let i = 1; i < 4; i++) o += `<path d="M${-w / 2 + i * 14} ${-i * 4} Q0 ${-88 + i * 22} ${w / 2 - i * 14} ${-i * 4}" stroke="${C.ink}" stroke-width="2.5" fill="none" opacity=".45"/>`;
      o += `<rect x="${-w / 2 + 30}" y="-96" width="${w - 60}" height="10" rx="5" fill="#6b4f39" stroke="${C.ink}" stroke-width="3"/>`;
      return g(`translate(0 ${bob})`, o);
    }
    if (p.people) { const n = p.people; for (let i = 0; i < n; i++) { const x = -w / 2 + 60 + (i + .5) * ((w - 120) / n) + (r() - .5) * 8, row = i % 2, y = -60 - row * 16; const sk = ['#f1d9bf', '#e6c2a0', '#d4a983', '#f4e1cc'][Math.floor(r() * 4)], hc = ['#4a3324', '#2a1d14', '#8a5a2a', '#b9a37a', '#3a2a20'][Math.floor(r() * 5)], coat = ['#3a3a48', '#5a4a3a', '#6a4a5a', '#2f3d5c', '#7a6a5a'][Math.floor(r() * 5)];
      o += `<path d="M${x - 24} ${y + 40} Q${x - 24} ${y - 10} ${x} ${y - 12} Q${x + 24} ${y - 10} ${x + 24} ${y + 40} Z" fill="${coat}" stroke="${C.ink}" stroke-width="3"/>${p.belts !== false ? `<rect x="${x - 20}" y="${y - 4}" width="40" height="26" rx="4" fill="#efe9dc" stroke="${C.ink}" stroke-width="2"/>` : ''}<circle cx="${x}" cy="${y - 34}" r="20" fill="${night ? shade(sk, -.3) : sk}" stroke="${C.ink}" stroke-width="3"/><path d="M${x - 20} ${y - 36} A20 20 0 0 1 ${x + 20} ${y - 36} Z" fill="${hc}" stroke="${C.ink}" stroke-width="2"/>`; } }
    o += `<path d="M${-w / 2 - 20} -70 L${w / 2 + 20} -70 Q${w / 2 - 10} 10 ${w / 2 - 80} 22 L${-w / 2 + 80} 22 Q${-w / 2 + 10} 10 ${-w / 2 - 20} -70 Z" fill="${wc}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/>`;
    o += `<line x1="${-w / 2 - 10}" y1="-52" x2="${w / 2 + 10}" y2="-52" stroke="#8a6a45" stroke-width="7"/>`;
    if (p.num) o += `<text x="${w / 2 - 70}" y="-14" font-family="Anton" font-size="34" fill="${C.ink}" text-anchor="middle">${esc(p.num)}</text>`;
    if (p.oars) { const a = Math.sin(S * 2.6) * 12; for (const x of [-w * .25, w * .05]) o += `<line x1="${x}" y1="-60" x2="${x - 110 + a}" y2="40" stroke="#8a6a45" stroke-width="8" stroke-linecap="round"/>`; }
    if (p.lamp) o += `<g transform="translate(${-w / 2 + 40} -70) scale(.7)">${lantern({ lit: true }, S)}</g>`;
    return g(`translate(0 ${bob})`, o);
  }
  // cabin_in: full frame third-class cabin. bunks, porthole (windowSky), basin, lamp (lit), water (0..1 flood level, animProps ok), tilt (deg), dark (0..1), lifejackets (on hooks)
  function cabin_in(p, S) {
    const wall = p.wall || '#e4dccb', dk = typeof p.dark === 'number' ? p.dark : (p.dark ? .4 : 0);
    let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -300; x < W + 300; x += 240) o += `<line x1="${x}" y1="-300" x2="${x}" y2="880" stroke="${shade(wall, -.12)}" stroke-width="5"/>`;
    for (let x = -280; x < W + 300; x += 240) for (let y = 60; y < 860; y += 160) o += `<circle cx="${x}" cy="${y}" r="5" fill="${shade(wall, -.2)}"/>`;
    o += `<rect x="-400" y="880" width="${W + 800}" height="420" fill="#8a7458"/><rect x="-400" y="880" width="${W + 800}" height="14" fill="#5a4a38"/>`;
    // bunks left
    for (const [y, c] of [[400, '#c9c0ae'], [740, '#c9c0ae']]) o += `<rect x="60" y="${y - 30}" width="620" height="40" fill="#6b4f39" stroke="${C.ink}" stroke-width="4"/><rect x="70" y="${y - 70}" width="600" height="44" rx="12" fill="${c}" stroke="${C.ink}" stroke-width="3"/><rect x="80" y="${y - 90}" width="130" height="40" rx="14" fill="#f2efe6" stroke="${C.ink}" stroke-width="3"/><rect x="300" y="${y - 76}" width="360" height="40" rx="10" fill="#7a2f2f" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="50" y="300" width="22" height="580" fill="#5a4030" stroke="${C.ink}" stroke-width="3"/><rect x="668" y="300" width="22" height="580" fill="#5a4030" stroke="${C.ink}" stroke-width="3"/>`;
    // porthole
    const px = p.windowX ?? 1180, sky = p.windowSky || '#0e1420';
    o += `<circle cx="${px}" cy="360" r="92" fill="#b08a3a" stroke="${C.ink}" stroke-width="5"/><circle cx="${px}" cy="360" r="70" fill="${sky}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.windowIce) o += `<path d="M${px - 40} 400 L${px - 10} 330 L${px + 20} 345 L${px + 48} 400 Z" fill="#cfe0ea" opacity=".9"/>`;
    // basin + lamp + hooks
    o += `<rect x="1460" y="560" width="260" height="34" fill="#f2efe6" stroke="${C.ink}" stroke-width="4"/><path d="M1480 594 L1700 594 L1660 680 L1520 680 Z" fill="#e8e2d4" stroke="${C.ink}" stroke-width="4"/><rect x="1560" y="440" width="60" height="100" rx="6" fill="#9fb4c0" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<line x1="960" y1="-300" x2="960" y2="60" stroke="${C.ink}" stroke-width="4"/><path d="M920 60 L1000 60 L980 100 L940 100 Z" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.lamp !== false) o += `<circle cx="960" cy="110" r="18" fill="#ffe7a0"/><circle cx="960" cy="110" r="180" fill="#ffe7a0" opacity=".14"/>`;
    if (p.lifejackets) for (const x of [820, 900]) o += `<line x1="${x}" y1="520" x2="${x}" y2="540" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 34}" y="540" width="68" height="110" rx="10" fill="#f2efe6" stroke="${C.ink}" stroke-width="4"/><line x1="${x - 34}" y1="575" x2="${x + 34}" y2="575" stroke="#9a9488" stroke-width="3"/><line x1="${x - 34}" y1="610" x2="${x + 34}" y2="610" stroke="#9a9488" stroke-width="3"/>`;
    const tilt = p.tilt || 0;
    let out = tilt ? g(`rotate(${tilt} 960 600)`, o) : o;
    const wl = p.water || 0; if (wl > 0) { const y = 900 - wl * 900; out += `<rect x="-400" y="${y}" width="${W + 800}" height="${H + 400}" fill="#2f4a5e" opacity=".82"/>`; for (let i = 0; i < 10; i++) { const x = ((i * 211 + S * 40) % (W + 300)) - 150; out += `<path d="M${x} ${y + 6} q20 -8 40 0 q20 8 40 0" stroke="#8fb6cf" stroke-width="4" fill="none"/>`; } }
    if (dk) out += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05060c" opacity="${dk}"/>`;
    return out;
  }
  // corridor_in: full frame long ship corridor in perspective. water (0..1), tilt (deg), dark, lamps (default true), wall
  function corridor_in(p, S) {
    const wall = p.wall || '#e8e0cc', vx = 960, vy = 470, dk = typeof p.dark === 'number' ? p.dark : (p.dark ? .4 : 0);
    let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${shade(wall, -.08)}"/>`;
    o += `<polygon points="-400,-300 ${vx - 90},${vy - 80} ${vx - 90},${vy + 90} -400,${H + 300}" fill="${wall}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${W + 400},-300 ${vx + 90},${vy - 80} ${vx + 90},${vy + 90} ${W + 400},${H + 300}" fill="${shade(wall, -.05)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="-400,${H + 300} ${vx - 90},${vy + 90} ${vx + 90},${vy + 90} ${W + 400},${H + 300}" fill="#8a2f2a" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="-400,-300 ${vx - 90},${vy - 80} ${vx + 90},${vy - 80} ${W + 400},-300" fill="${shade(wall, .1)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="${vx - 90}" y="${vy - 80}" width="180" height="170" fill="${shade(wall, -.3)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (const k of [.18, .42, .62, .78]) {
      for (const sgn of [-1, 1]) { const xo = sgn < 0 ? lerp(-400, vx - 90, k) : lerp(W + 400, vx + 90, k), top = lerp(80, vy - 60, k), bot = lerp(H + 100, vy + 90, k), dw = lerp(150, 24, k) * sgn;
        o += `<polygon points="${xo},${top + 60 * (1 - k)} ${xo - dw},${top + 70 * (1 - k)} ${xo - dw},${bot - 30 * (1 - k)} ${xo},${bot - 10}" fill="#7a5a3a" stroke="${C.ink}" stroke-width="3"/>`; }
      if (p.lamps !== false) { const ly = lerp(-60, vy - 70, k); o += `<circle cx="${vx}" cy="${ly}" r="${lerp(26, 6, k)}" fill="#ffe7a0" stroke="${C.ink}" stroke-width="2"/><circle cx="${vx}" cy="${ly}" r="${lerp(160, 30, k)}" fill="#ffe7a0" opacity=".12"/>`; }
    }
    const tilt = p.tilt || 0;
    let out = tilt ? g(`rotate(${tilt} 960 600)`, o) : o;
    const wl = p.water || 0; if (wl > 0) { const y = 1000 - wl * 900; out += `<rect x="-400" y="${y}" width="${W + 800}" height="${H + 400}" fill="#2f4a5e" opacity=".8"/>`; for (let i = 0; i < 10; i++) { const x = ((i * 197 + S * 50) % (W + 300)) - 150; out += `<path d="M${x} ${y + 6} q20 -8 40 0 q20 8 40 0" stroke="#8fb6cf" stroke-width="4" fill="none"/>`; } }
    if (dk) out += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05060c" opacity="${dk}"/>`;
    return out;
  }
  // wireless_in: full frame 1912 wireless (radio) room. spark (blue flashes), dark, operator drawn separately
  function wireless_in(p, S) {
    const wall = p.wall || '#5a4a3a', dk = typeof p.dark === 'number' ? p.dark : 0;
    let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -300; x < W + 300; x += 180) o += `<rect x="${x}" y="40" width="160" height="560" rx="6" fill="${shade(wall, .06)}" stroke="${shade(wall, -.25)}" stroke-width="4"/>`;
    o += `<rect x="-400" y="900" width="${W + 800}" height="400" fill="#3a2a20"/>`;
    o += `<rect x="300" y="640" width="1320" height="44" fill="#7a5a3a" stroke="${C.ink}" stroke-width="5"/><rect x="340" y="684" width="40" height="216" fill="#5a4030" stroke="${C.ink}" stroke-width="3"/><rect x="1540" y="684" width="40" height="216" fill="#5a4030" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="420" y="300" width="460" height="340" rx="10" fill="#2a2a30" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 3; i++) o += `<circle cx="${510 + i * 140}" cy="400" r="44" fill="#d8d2c4" stroke="${C.ink}" stroke-width="4"/><line x1="${510 + i * 140}" y1="400" x2="${510 + i * 140 + 26}" y2="378" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<rect x="460" y="500" width="380" height="80" rx="8" fill="#8a6a3a" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="1020" y="380" width="420" height="260" rx="10" fill="#4a3a2a" stroke="${C.ink}" stroke-width="5"/><rect x="1060" y="420" width="140" height="180" fill="#c9a03a" stroke="${C.ink}" stroke-width="4"/><rect x="1240" y="420" width="160" height="70" fill="#2a2a30" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="900" y="610" width="130" height="30" rx="6" fill="#8a6a3a" stroke="${C.ink}" stroke-width="3"/><line x1="920" y1="606" x2="1010" y2="596" stroke="#c9a03a" stroke-width="8" stroke-linecap="round"/><circle cx="1012" cy="594" r="10" fill="${C.ink}"/>`;
    o += `<path d="M1300 300 q-40 -60 0 -90 q40 30 0 90" fill="none" stroke="${C.ink}" stroke-width="6"/>`;
    o += `<rect x="1260" y="520" width="40" height="40" fill="#efe9dc" stroke="${C.ink}" stroke-width="2"/><rect x="1310" y="520" width="80" height="40" fill="#efe9dc" stroke="${C.ink}" stroke-width="2"/>`;
    if (p.spark) { const on = Math.sin(S * 22) > .2 && Math.sin(S * 3.1) > -.3; if (on) o += `<path d="M1240 450 l20 -30 l-12 0 l22 -32" stroke="#bfe6ff" stroke-width="6" fill="none"/><circle cx="1255" cy="430" r="80" fill="#8fd0ff" opacity=".22"/>`; }
    o += `<circle cx="960" cy="140" r="16" fill="#ffe7a0"/><circle cx="960" cy="140" r="200" fill="#ffe7a0" opacity=".12"/>`;
    if (dk) o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#05060c" opacity="${dk}"/>`;
    return o;
  }
  // rocket: white distress rocket, trail from below and a burst of stars at x/y. period (s), phase
  function rocket(p, S) {
    const per = p.period || 3.2, k = ((S + (p.phase || 0)) % per) / per;
    if (k < .35) { const q = k / .35, y = 700 * (1 - q); return `<line x1="0" y1="${y + 120}" x2="0" y2="${y}" stroke="#fff6d8" stroke-width="6" opacity=".8"/><circle cy="${y}" r="10" fill="#ffffff"/>`; }
    const q = (k - .35) / .65, rad = 40 + 240 * ease.out(q), op = 1 - q;
    let o = `<circle r="${rad * .35}" fill="#fffbe8" opacity="${.1 * op}"/>`;
    for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, x = Math.cos(a) * rad, y = Math.sin(a) * rad + q * q * 120; o += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(9 * op + 2).toFixed(1)}" fill="#fffbe8" opacity="${op}"/>`; }
    return o;
  }
  // atlantic_map: map card, centre. step 1 = route, 2 = + wreck X, 3 = + Carpathia; labels [{t,x,y,size,color}]
  function atlantic_map(p) {
    const w = 1500, h = 840, st = p.step || 1;
    let o = `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="20" fill="#3f6b86" stroke="${C.ink}" stroke-width="8"/>`;
    o += `<path d="M${-w / 2} ${-h / 2} L-420 ${-h / 2} Q-380 -260 -470 -160 Q-420 -60 -520 0 Q-470 60 -560 120 Q-520 240 -600 ${h / 2} L${-w / 2} ${h / 2} Z" fill="#b9a06a" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M560 -300 Q620 -340 650 -280 Q700 -230 660 -170 Q700 -120 640 -80 Q600 -110 570 -160 Q520 -200 560 -300 Z" fill="#b9a06a" stroke="${C.ink}" stroke-width="5"/><path d="M600 -60 Q660 -40 690 20 Q640 60 610 30 Z" fill="#b9a06a" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M680 -60 Q720 -20 740 40 L${w / 2} 60 L${w / 2} -120 Z" fill="#b9a06a" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M640 -20 Q300 -60 -60 -60 Q-330 -40 -500 40" stroke="#efe9dc" stroke-width="7" stroke-dasharray="22 16" fill="none"/>`;
    o += `<circle cx="640" cy="-20" r="14" fill="#efe9dc" stroke="${C.ink}" stroke-width="4"/><circle cx="-500" cy="40" r="14" fill="#efe9dc" stroke="${C.ink}" stroke-width="4"/>`;
    if (st >= 2) o += `<path d="M-200 -80 l50 50 M-150 -80 l-50 50" stroke="#c0262d" stroke-width="16" stroke-linecap="round"/>`;
    if (st >= 3) o += `<circle cx="-110" cy="10" r="14" fill="#f5c842" stroke="${C.ink}" stroke-width="4"/><path d="M-120 0 L-160 -30" stroke="#f5c842" stroke-width="8" stroke-linecap="round"/><path d="M-170 -38 l-6 22 l22 -6 z" fill="#f5c842"/>`;
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 44}" fill="${l.color || '#1d1f24'}" text-anchor="middle" letter-spacing="2">${esc(l.t)}</text>`;
    return o;
  }
  // debris: full frame floating wreckage on the night sea surface (draw over sea). top (water line), count, seed, chairs:true
  function debris(p, S) {
    const r = rng(p.seed || 12), top = p.top ?? 700; let o = '';
    for (let i = 0; i < (p.count || 14); i++) { const x = r() * W, y = top + 30 + r() * (H - top), s = .5 + (y - top) / (H - top) * .9, b = Math.sin(S * 1.5 + i) * 4, k = r();
      if (k < .45) o += `<rect x="${x - 70 * s}" y="${y + b}" width="${140 * s}" height="${16 * s}" rx="4" fill="#7a5a3a" stroke="${C.ink}" stroke-width="3" transform="rotate(${(r() - .5) * 30} ${x} ${y})"/>`;
      else if (k < .75 && p.chairs !== false) o += g(`translate(${x} ${y + b}) scale(${s}) rotate(${(r() - .5) * 40})`, `<path d="M-60 0 L60 0 L80 -40 M-40 0 L-70 -60" stroke="#8a6a45" stroke-width="10" fill="none" stroke-linecap="round"/><rect x="-50" y="-16" width="100" height="14" fill="#c9b48a" stroke="${C.ink}" stroke-width="3"/>`);
      else o += `<ellipse cx="${x}" cy="${y + b}" rx="${34 * s}" ry="${12 * s}" fill="none" stroke="#efe9dc" stroke-width="${10 * s}"/>`;
    }
    return o;
  }
  // floater: a person in the water (head + shoulders + cork lifejacket), origin = waterline. skin, hair, shock, facing, breath (cold puffs), belt:false, hat
  function floater(p, S) {
    const f = p.facing === 'left' ? -1 : 1, bob = Math.sin(S * 2 + (p.phase || 0)) * 6, skin = p.skin || '#e6c2a0', hair = p.hair || '#4a3324';
    let o = `<rect x="-62" y="-70" width="124" height="80" rx="14" fill="${p.belt === false ? (p.tunic || '#3a3a48') : '#efe9dc'}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.belt !== false) o += `<line x1="-62" y1="-40" x2="62" y2="-40" stroke="#9a9488" stroke-width="4"/>`;
    o += `<circle cy="-118" r="44" fill="${skin}" stroke="${C.ink}" stroke-width="4"/><path d="M-46 -122 A46 46 0 0 1 46 -122 L46 -128 Q30 -140 14 -136 Q-10 -128 -46 -116 Z" fill="${hair}" stroke="${C.ink}" stroke-width="4"/>`;
    o += p.shock ? `<circle cx="22" cy="-116" r="7" fill="#fff" stroke="${C.ink}" stroke-width="2"/><circle cx="23" cy="-116" r="3" fill="${C.ink}"/><ellipse cx="30" cy="-90" rx="7" ry="9" fill="${C.ink}"/>` : `<circle cx="24" cy="-114" r="5" fill="${C.ink}"/><line x1="18" y1="-90" x2="34" y2="-90" stroke="${C.ink}" stroke-width="3"/>`;
    let b = '';
    if (p.breath) { const q = (S * .8 + (p.phase || 0)) % 1; b = `<circle cx="${60 + q * 60}" cy="${-96 - q * 30}" r="${10 + q * 22}" fill="#eef4f8" opacity="${.55 * (1 - q)}"/>`; }
    const ring = `<ellipse cx="0" cy="0" rx="${90 + Math.sin(S * 2) * 6}" ry="14" fill="none" stroke="#8fb6cf" stroke-width="4" opacity=".7"/>`;
    return g(`translate(0 ${bob})`, g(`scale(${f} 1)`, o + b) + ring);
  }
  // deckchair: wooden deck chair, feet at y. folded:true
  function deckchair(p) {
    if (p.folded) return `<rect x="-20" y="-200" width="40" height="200" rx="6" fill="#8a6a45" stroke="${C.ink}" stroke-width="4"/>`;
    return `<path d="M-80 0 L-20 -90 M60 0 L-40 -170" stroke="#8a6a45" stroke-width="12" stroke-linecap="round"/><path d="M-50 -60 L80 -60 L100 0" stroke="#8a6a45" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M-40 -170 L-10 -70 L90 -66" stroke="#c9b48a" stroke-width="22" fill="none" stroke-linejoin="round"/>`;
  }
  // ---------- story 007 (The Neighbor: the attic light) ----------
  const MORSE = { A: '.-', B: '-...', C: '-.-.', D: '-..', E: '.', F: '..-.', G: '--.', H: '....', I: '..', J: '.---', K: '-.-', L: '.-..', M: '--', N: '-.', O: '---', P: '.--.', Q: '--.-', R: '.-.', S: '...', T: '-', U: '..-', V: '...-', W: '.--', X: '-..-', Y: '-.--', Z: '--..' };
  // morseOn: is a lamp blinking `text` in Morse on at second S? (unit u s, loops with a 7-unit pause)
  function morseOn(text, S, u) { const seq = []; for (const w of String(text).toUpperCase().split(' ')) { for (const ch of w) { for (const s of (MORSE[ch] || '')) { seq.push([1, s === '.' ? 1 : 3]); seq.push([0, 1]); } seq.push([0, 2]); } seq.push([0, 4]); }
    const tot = seq.reduce((a, b) => a + b[1], 0); let k = ((S / u) % tot + tot) % tot; for (const [on, d] of seq) { if (k < d) return !!on; k -= d; } return false; }
  // attic_glow: light in an attic window, put it on a home's gable window (home x-170*s, y-300*s). on (default true), blink (Morse text, e.g. "COME HOME"), u (unit s), r, beam (angle deg; cone toward a window), beamLen
  function attic_glow(p, S) { const r = p.r || 60, on = p.on === false ? false : (p.blink ? morseOn(p.blink, S, p.u || .2) : true); if (!on) return `<rect x="${-r * .47}" y="${-r * .43}" width="${r * .94}" height="${r * .87}" fill="#0b0f18" opacity=".9"/>`;
    const id = uid('ag'); let o = `<defs><radialGradient id="${id}"><stop offset="0" stop-color="#ffe7a0" stop-opacity=".75"/><stop offset="1" stop-color="#ffe7a0" stop-opacity="0"/></radialGradient></defs>`;
    if (p.beam !== undefined) o += g(`rotate(${p.beam})`, `<polygon points="0,${-r * .35} ${p.beamLen || 900},${-r * 2.2} ${p.beamLen || 900},${r * 2.2} 0,${r * .35}" fill="#fff0b8" opacity=".16"/>`);
    return o + `<circle r="${r * 3.2}" fill="url(#${id})"/><rect x="${-r * .47}" y="${-r * .43}" width="${r * .94}" height="${r * .87}" fill="#ffe08a"/><path d="M0 ${-r * .43} V${r * .43} M${-r * .47} 0 H${r * .47}" stroke="#f4f0e6" stroke-width="${r * .09}"/>`; }
  // attic_in: full-frame attic: rafters, round window (windowX, windowY, view house across with lit window), desk lamp on a table pointing at it (on, blink Morse text), timer box (box), photo frame, boxes, dark 0..1, person can stand at y≈1000
  function attic_in(p, S) { const d = p.dark ?? .55, wood = _nt('#8a6446', d), wd2 = shade(wood, -.2), on = p.on === false ? false : (p.blink ? morseOn(p.blink, S, p.u || .2) : true), wx = p.windowX ?? 1380, wy = p.windowY ?? 420;
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="${_nt('#5a4334', d)}"/>`;
    for (let x = -480; x < W + 500; x += 64) o += `<rect x="${x}" y="-500" width="30" height="1400" fill="${shade(_nt('#5a4334', d), -.06)}"/>`;
    o += `<polygon points="-500,-500 -500,700 520,-500" fill="${wd2}"/><polygon points="${W + 500},-500 ${W + 500},700 ${W - 520},-500" fill="${wd2}"/>`;
    for (let i = 0; i < 5; i++) o += `<line x1="${-500 + i * 190}" y1="${700 - i * 220}" x2="${-500 + i * 190}" y2="900" stroke="${C.ink}" stroke-width="0"/><path d="M${-460 + i * 220} 900 L${-200 + i * 220} ${-500}" stroke="${wood}" stroke-width="34"/><path d="M${W + 460 - i * 220} 900 L${W + 200 - i * 220} -500" stroke="${wood}" stroke-width="34"/>`;
    o += `<rect x="-500" y="-40" width="${W + 1000}" height="38" fill="${wood}" stroke="${C.ink}" stroke-width="3"/>`;
    // round window with the view
    const cid = uid('aw'); o += `<defs><clipPath id="${cid}"><circle cx="${wx}" cy="${wy}" r="170"/></clipPath></defs><g clip-path="url(#${cid})"><rect x="${wx - 200}" y="${wy - 200}" width="400" height="400" fill="${p.day ? '#a9c6d8' : '#121a2c'}"/>${p.day ? '' : `<circle cx="${wx - 90}" cy="${wy - 100}" r="3" fill="#fff"/><circle cx="${wx + 60}" cy="${wy - 120}" r="2" fill="#fff"/>`}${g(`translate(${wx + 10} ${wy + 190}) scale(.42)`, home({ seed: 2, color: '#d9c49a', roof: '#6b4038', door: '#2f5a6e', night: !p.day, lit: p.viewLit || [] }))}</g><circle cx="${wx}" cy="${wy}" r="170" fill="none" stroke="${_nt('#f1ece0', d * .6)}" stroke-width="22"/><path d="M${wx} ${wy - 170} V${wy + 170} M${wx - 170} ${wy} H${wx + 170}" stroke="${_nt('#f1ece0', d * .6)}" stroke-width="12"/>`;
    // floor
    const fl = _nt('#7a5a3e', d); o += `<rect x="-500" y="880" width="${W + 1000}" height="800" fill="${fl}"/>`; for (let x = -480; x < W + 500; x += 150) o += `<line x1="${x}" y1="880" x2="${x - 60}" y2="1600" stroke="${shade(fl, -.2)}" stroke-width="4"/>`;
    // boxes
    o += `<rect x="60" y="700" width="260" height="190" fill="${_nt('#b48a5a', d)}" stroke="${C.ink}" stroke-width="4"/><rect x="120" y="560" width="200" height="140" fill="${_nt('#c49a68', d)}" stroke="${C.ink}" stroke-width="4"/><path d="M60 760 H320 M120 610 H320" stroke="${C.ink}" stroke-width="3"/>`;
    // table + lamp
    const tx = wx - 380; o += `<rect x="${tx - 230}" y="690" width="460" height="26" fill="${_nt('#6b4a34', d)}" stroke="${C.ink}" stroke-width="4"/><rect x="${tx - 210}" y="716" width="22" height="170" fill="${_nt('#6b4a34', d)}" stroke="${C.ink}" stroke-width="3"/><rect x="${tx + 188}" y="716" width="22" height="170" fill="${_nt('#6b4a34', d)}" stroke="${C.ink}" stroke-width="3"/>`;
    if (on) o += `<polygon points="${tx + 150},588 ${wx + 40},${wy - 150} ${wx + 40},${wy + 150} ${tx + 150},628" fill="#fff0b8" opacity=".22"/><circle cx="${tx + 140}" cy="608" r="190" fill="#ffe7a0" opacity=".16"/>`;
    o += `<rect x="${tx + 20}" y="672" width="90" height="20" rx="6" fill="#b8913a" stroke="${C.ink}" stroke-width="3"/><path d="M${tx + 64} 674 L${tx + 40} 610 L${tx + 110} 590" stroke="#b8913a" stroke-width="12" fill="none" stroke-linecap="round"/><polygon points="${tx + 100},560 ${tx + 160},580 ${tx + 150},640 ${tx + 92},618" fill="#b8913a" stroke="${C.ink}" stroke-width="4"/><ellipse cx="${tx + 155}" cy="610" rx="12" ry="30" fill="${on ? '#fff6c8' : '#4a4030'}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.box !== false) o += `<rect x="${tx - 170}" y="630" width="130" height="60" rx="6" fill="#5a5d66" stroke="${C.ink}" stroke-width="4"/><circle cx="${tx - 136}" cy="660" r="14" fill="${on ? '#ff4a3a' : '#7a2a22'}" stroke="${C.ink}" stroke-width="3"/><rect x="${tx - 112}" y="646" width="56" height="26" fill="#0c1a14"/><text x="${tx - 84}" y="667" font-family="Anton" font-size="22" fill="#7ff0a8" text-anchor="middle">11:11</text><path d="M${tx - 40} 666 Q${tx} 700 ${tx + 30} 682" stroke="#222" stroke-width="5" fill="none"/>`;
    if (p.photo) o += `<g transform="rotate(-6 ${tx - 10} 640)"><rect x="${tx - 60}" y="596" width="74" height="94" fill="#3a2e22" stroke="${C.ink}" stroke-width="3"/><rect x="${tx - 52}" y="604" width="58" height="66" fill="#c9b48f"/><circle cx="${tx - 30}" cy="626" r="9" fill="#e8c9a8"/><circle cx="${tx - 12}" cy="636" r="7" fill="#e8c9a8"/></g>`;
    if (!on && p.dust !== false) o += `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="#000" opacity=".18"/>`;
    return o; }
  // hospital_in: full-frame hospital room. night, patient {hair, skin, beard, beardColor} (null = empty bed), awake, beat (monitor speed), bedX
  function hospital_in(p, S) { const n = p.night ? .35 : 0, wall = _nt('#b9d0c4', n), fl = _nt('#c9c4b4', n), bx = p.bedX ?? 1050;
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${wall}"/><rect x="-500" y="560" width="${W + 1000}" height="320" fill="${shade(wall, -.08)}"/><rect x="-500" y="552" width="${W + 1000}" height="12" fill="${shade(wall, -.25)}"/><rect x="-500" y="880" width="${W + 1000}" height="800" fill="${fl}"/>`;
    for (let x = -480; x < W + 500; x += 160) o += `<line x1="${x}" y1="880" x2="${x}" y2="1600" stroke="${shade(fl, -.12)}" stroke-width="3"/>`;
    // window + blinds
    o += `<rect x="160" y="170" width="460" height="380" fill="#f1ece0" stroke="${C.ink}" stroke-width="5"/><rect x="180" y="190" width="420" height="340" fill="${p.night ? '#131c30' : '#a9d0e2'}"/>`; for (let y = 200; y < 330; y += 22) o += `<rect x="180" y="${y}" width="420" height="12" fill="${_nt('#e6e2d6', n)}"/>`;
    // monitor
    o += `<rect x="1580" y="230" width="22" height="650" fill="#8a8f98" stroke="${C.ink}" stroke-width="3"/><rect x="1470" y="220" width="250" height="180" rx="14" fill="#2a2e36" stroke="${C.ink}" stroke-width="5"/><rect x="1488" y="238" width="214" height="144" fill="#06120c"/>`;
    const sp = p.beat || 1.2; let pts = ''; for (let i = 0; i <= 40; i++) { const x = 1492 + i * 5.2, ph = ((i / 40) + S * sp * .5) % 1; const yv = ph > .45 && ph < .5 ? -48 : ph >= .5 && ph < .55 ? 30 : 0; pts += `${x},${310 + yv} `; } o += `<polyline points="${pts}" fill="none" stroke="#3aff7a" stroke-width="5"/><text x="1690" y="268" font-family="Anton" font-size="30" fill="#3aff7a" text-anchor="end">72</text>`;
    // IV pole
    o += `<rect x="1840" y="200" width="12" height="690" fill="#a9aeb6" stroke="${C.ink}" stroke-width="2"/><rect x="1806" y="210" width="80" height="120" rx="20" fill="#e6f2f6" stroke="${C.ink}" stroke-width="4" opacity=".9"/><path d="M1846 330 Q1800 600 ${bx + 240} 760" stroke="#c9d6dc" stroke-width="5" fill="none"/>`;
    // bed
    const sh = _nt('#f4f0e6', n), bl = _nt('#8fb0c8', n); o += `<rect x="${bx - 430}" y="560" width="30" height="330" fill="#a9aeb6" stroke="${C.ink}" stroke-width="4"/><rect x="${bx + 400}" y="640" width="30" height="250" fill="#a9aeb6" stroke="${C.ink}" stroke-width="4"/><rect x="${bx - 410}" y="740" width="830" height="70" fill="#a9aeb6" stroke="${C.ink}" stroke-width="4"/><rect x="${bx - 400}" y="676" width="810" height="70" rx="10" fill="${sh}" stroke="${C.ink}" stroke-width="4"/><rect x="${bx - 380}" y="606" width="210" height="80" rx="34" fill="${sh}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.patient) { const pt = p.patient, sk = pt.skin || '#f1d9bf'; o += `<circle cx="${bx - 270}" cy="610" r="56" fill="${sk}" stroke="${C.ink}" stroke-width="4"/><path d="M${bx - 326} 600 Q${bx - 300} 540 ${bx - 240} 556 Q${bx - 214} 570 ${bx - 216} 590" fill="${pt.hair || '#d8d8d4'}" stroke="${C.ink}" stroke-width="3"/>`;
      if (pt.beard) o += `<path d="M${bx - 316} 622 Q${bx - 270} 690 ${bx - 222} 622" fill="${pt.beardColor || pt.hair || '#d8d8d4'}" stroke="${C.ink}" stroke-width="3"/>`;
      o += p.awake ? `<circle cx="${bx - 252}" cy="604" r="6" fill="${C.ink}"/><circle cx="${bx - 226}" cy="604" r="6" fill="${C.ink}"/>` : `<path d="M${bx - 262} 606 h16 M${bx - 236} 606 h16" stroke="${C.ink}" stroke-width="4"/>`;
      if (pt.glasses) o += `<circle cx="${bx - 252}" cy="604" r="15" fill="none" stroke="${C.ink}" stroke-width="3"/><circle cx="${bx - 222}" cy="604" r="15" fill="none" stroke="${C.ink}" stroke-width="3"/>`; }
    o += `<path d="M${bx - 210} 650 H${bx + 400} V760 H${bx - 230} Q${bx - 250} 700 ${bx - 210} 650 Z" fill="${bl}" stroke="${C.ink}" stroke-width="4"/><path d="M${bx - 210} 650 H${bx + 400}" stroke="${sh}" stroke-width="16"/>`;
    return o; }
  // bus_stop (feet at y=0): sign pole, bench, shelter. night (lamp glow), name
  function bus_stop(p, S) { const n = p.night ? .45 : 0; let o = '';
    if (p.night) o += `<circle cx="40" cy="-430" r="300" fill="#ffe7a0" opacity=".1"/>`;
    o += `<rect x="-260" y="-420" width="16" height="420" fill="${_nt('#5a5d66', n)}" stroke="${C.ink}" stroke-width="3"/><rect x="200" y="-420" width="16" height="420" fill="${_nt('#5a5d66', n)}" stroke="${C.ink}" stroke-width="3"/><rect x="-280" y="-440" width="520" height="34" fill="${_nt('#3f5a50', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="-244" y="-400" width="444" height="300" fill="#bfe0ee" opacity=".22" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-200" y="-120" width="340" height="22" rx="6" fill="${_nt('#8a6446', n)}" stroke="${C.ink}" stroke-width="3"/><rect x="-180" y="-98" width="14" height="98" fill="#4a4d55"/><rect x="110" y="-98" width="14" height="98" fill="#4a4d55"/>`;
    o += `<rect x="330" y="-520" width="14" height="520" fill="#8a8f98" stroke="${C.ink}" stroke-width="3"/><rect x="280" y="-560" width="114" height="100" rx="12" fill="#2f6a8a" stroke="${C.ink}" stroke-width="4"/><text x="337" y="-492" font-family="Anton" font-size="50" fill="#fff" text-anchor="middle">BUS</text>`;
    if (p.name) o += `<text x="-20" y="-414" font-family="Anton" font-size="24" fill="#f4f0e6" text-anchor="middle" letter-spacing="2">${esc(p.name)}</text>`;
    return o; }
  // ambulance (feet at y=0), faces right: lights flash, night, moving
  function ambulance(p, S) { const b = Math.sin(S * 10) > 0, n = p.night ? .3 : 0, sp = p.moving ? S * 500 : 0; const wh = x => g(`translate(${x} -44) rotate(${sp})`, `<circle r="46" fill="#24262b"/><circle r="22" fill="#b9bcc2"/><path d="M-20 0 H20 M0 -20 V20" stroke="#6a6d74" stroke-width="5"/>`);
    let o = `<circle cx="${b ? -120 : 60}" cy="-380" r="260" fill="${b ? '#ff3b3b' : '#ffffff'}" opacity=".18"/><path d="M-340 -60 V-360 H120 L130 -360 Q170 -356 200 -300 L250 -200 L320 -180 Q340 -172 340 -140 V-60 Z" fill="${_nt('#f4f2ee', n)}" stroke="${C.ink}" stroke-width="5"/><path d="M134 -340 Q164 -336 186 -296 L226 -210 H134 Z" fill="${p.night ? '#1a2230' : '#a9c6d8'}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-340" y="-190" width="680" height="40" fill="#c0262d"/><path d="M-160 -300 h40 v40 h40 v40 h-40 v40 h-40 v-40 h-40 v-40 h40 Z" fill="#c0262d" stroke="${C.ink}" stroke-width="3"/><text x="-10" y="-226" font-family="Anton" font-size="40" fill="#c0262d" letter-spacing="2">AMBULANCE</text><line x1="110" y1="-360" x2="110" y2="-62" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-300" y="-392" width="70" height="32" rx="6" fill="${b ? '#ff4a4a' : '#7a2222'}" stroke="${C.ink}" stroke-width="3"/><rect x="40" y="-392" width="70" height="32" rx="6" fill="${!b ? '#ff4a4a' : '#7a2222'}" stroke="${C.ink}" stroke-width="3"/><rect x="318" y="-150" width="22" height="26" rx="5" fill="#fff4c4" stroke="${C.ink}" stroke-width="3"/>`;
    return g(p.facing === 'left' ? 'scale(-1 1)' : '', o + wh(-200) + wh(200)); }
  // morse_strip: close-up of a paper strip with dots/dashes and the letters under them (centre). code (text), reveal 0..1 (letters shown, animProps), size, title
  function morse_strip(p) { const txt = String(p.code || 'SOS').toUpperCase(), sz = p.size || 1, rv = p.reveal ?? 1; const chars = [...txt]; const shown = Math.round(chars.filter(c => c !== ' ').length * rv);
    const cw = 190 * sz, wTot = chars.length * cw, DA = 62 * sz, DO = 36 * sz, DW = 50 * sz, R = 13 * sz; let o = `<rect x="${-wTot / 2 - 60}" y="-200" width="${wTot + 120}" height="400" fill="#000" opacity=".3" transform="translate(14 18)"/><rect x="${-wTot / 2 - 60}" y="-200" width="${wTot + 120}" height="400" fill="#f8f4e6" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.title) o += `<text x="0" y="-240" font-family="Anton" font-size="70" fill="#fff" text-anchor="middle" stroke="#000" stroke-width="6" paint-order="stroke">${esc(p.title)}</text>`;
    let k = 0; chars.forEach((ch, i) => { const cx = -wTot / 2 + cw * (i + .5); if (ch === ' ') return; const m = MORSE[ch] || ''; let sw = 0; for (const s of m) sw += s === '.' ? DO : DA; sw -= (s => s)(m.endsWith('.') ? DO - 2 * R : DA - DW); let x = cx - sw / 2;
      for (const s of m) { if (s === '.') { o += `<circle cx="${x + R}" cy="-60" r="${R}" fill="#22252b"/>`; x += DO; } else { o += `<rect x="${x}" y="${-60 - R}" width="${DW}" height="${2 * R}" rx="${R}" fill="#22252b"/>`; x += DA; } }
      k++; if (k <= shown) o += `<text x="${cx}" y="110" font-family="Anton" font-size="${130 * sz}" fill="#b3261e" text-anchor="middle">${ch}</text>`; else o += `<text x="${cx}" y="110" font-family="Anton" font-size="${110 * sz}" fill="#b9b4a6" text-anchor="middle">?</text>`; });
    return o; }
  // laptop: open laptop close-up (centre). title, rows [{t, sub, bold, red}], dark
  function laptop(p, S) { const w = 1240, h = 700; let o = `<rect x="${-w / 2 - 34}" y="${-h / 2 - 34}" width="${w + 68}" height="${h + 68}" rx="26" fill="#2a2d34" stroke="${C.ink}" stroke-width="6"/><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="#f4f6f8"/><path d="M${-w / 2 - 120} ${h / 2 + 34} H${w / 2 + 120} L${w / 2 + 70} ${h / 2 + 90} H${-w / 2 - 70} Z" fill="#9aa0aa" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="90" fill="#2f5a8a"/><text x="${-w / 2 + 34}" y="${-h / 2 + 62}" font-family="Anton" font-size="48" fill="#fff" letter-spacing="2">${esc(p.title || 'INBOX')}</text>`;
    (p.rows || []).forEach((r, i) => { const y = -h / 2 + 130 + i * 112; o += `<rect x="${-w / 2 + 20}" y="${y - 10}" width="${w - 40}" height="98" fill="${r.red ? '#fde3df' : (i % 2 ? '#ffffff' : '#eef2f5')}" stroke="#c9d0d8" stroke-width="2"/><text x="${-w / 2 + 50}" y="${y + 38}" font-family="Anton" font-size="40" fill="${r.red ? '#b3261e' : '#22252b'}">${esc(r.t)}</text>${r.sub ? `<text x="${-w / 2 + 50}" y="${y + 78}" font-family="Anton" font-size="28" fill="#6a707a">${esc(r.sub)}</text>` : ''}`; });
    if (p.cursor) o += `<rect x="${-w / 2 + 50}" y="${h / 2 - 80}" width="18" height="40" fill="#22252b" opacity="${Math.sin(S * 6) > 0 ? 1 : 0}"/>`;
    return o; }
  // old_photo: faded print close-up (centre). people [{x, ...person props}] standing on a yard, caption, tilt, night (flashlight game at dusk)
  function old_photo(p, S) { const w = 900, h = 680, id = uid('op'); let o = `<g transform="rotate(${p.tilt ?? -3})"><rect x="${-w / 2 - 40 + 16}" y="${-h / 2 - 40 + 20}" width="${w + 80}" height="${h + 170}" fill="#000" opacity=".3"/><rect x="${-w / 2 - 40}" y="${-h / 2 - 40}" width="${w + 80}" height="${h + 170}" fill="#f6f1e2" stroke="${C.ink}" stroke-width="5"/><defs><clipPath id="${id}"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}"/></clipPath></defs><g clip-path="url(#${id})">`;
    o += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="${p.night ? '#3b3a5a' : '#c9d6c8'}"/><rect x="${-w / 2}" y="${h * .12}" width="${w}" height="${h}" fill="${p.night ? '#4a5a3a' : '#8aa070'}"/>`;
    for (const q of (p.people || [])) o += g(`translate(${q.x || 0} ${h / 2 - 30}) scale(${q.s || 1})`, person(q, 0));
    o += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="#e0b070" opacity=".22"/></g>${p.caption ? `<text x="0" y="${h / 2 + 95}" font-family="Anton" font-size="56" fill="#3a3a6a" text-anchor="middle" letter-spacing="2">${esc(p.caption)}</text>` : ''}</g>`; return o; }
  // table_set: kitchen table seen from the side with plates + cups (feet at y=0). plates n, cloth colour, night
  function table_set(p) { const n = p.plates || 2, d = p.night ? .35 : 0, w = 300 + n * 150; let o = `<rect x="${-w / 2 + 30}" y="-250" width="26" height="250" fill="${_nt('#6b4a34', d)}" stroke="${C.ink}" stroke-width="3"/><rect x="${w / 2 - 56}" y="-250" width="26" height="250" fill="${_nt('#6b4a34', d)}" stroke="${C.ink}" stroke-width="3"/><rect x="${-w / 2}" y="-290" width="${w}" height="44" fill="${_nt(p.cloth || '#c9d6e0', d)}" stroke="${C.ink}" stroke-width="4"/><path d="M${-w / 2} -246 l30 30 l30 -30 l30 30 l30 -30" stroke="${C.ink}" stroke-width="0"/>`;
    for (let i = 0; i < n; i++) { const x = -w / 2 + 150 + i * ((w - 300) / Math.max(1, n - 1)); o += `<ellipse cx="${x}" cy="-292" rx="74" ry="16" fill="#f8f6f0" stroke="${C.ink}" stroke-width="3"/><ellipse cx="${x}" cy="-294" rx="44" ry="8" fill="#e6e2d6"/><rect x="${x + 86}" y="-340" width="40" height="48" rx="6" fill="${['#c0392f', '#2f5a8a', '#5b7a4a', '#d9a13a'][i % 4]}" stroke="${C.ink}" stroke-width="3"/><path d="M${x + 126} -330 q22 12 0 26" stroke="${C.ink}" stroke-width="5" fill="none"/>`; }
    return o; }
  // newspapers: n rolled papers lying on a porch (feet at y=0)
  function newspapers(p) { let o = ''; for (let i = 0; i < (p.n || 2); i++) o += g(`translate(${i * 90 - (p.n || 2) * 40} ${-20 - i * 8}) rotate(${i % 2 ? 12 : -8})`, `<rect x="-80" y="-24" width="160" height="48" rx="24" fill="#e6e0cf" stroke="${C.ink}" stroke-width="4"/><rect x="-14" y="-24" width="20" height="48" fill="#3f6fa0"/><path d="M-60 -6 H-30 M30 6 H64" stroke="#8a8478" stroke-width="4"/>`); return o; }
  // walker: aluminium walking frame (feet at y=0), ~110 wide
  function walker() { return `<path d="M-60 0 L-50 -220 H50 L60 0 M-54 -120 H54" stroke="#b9bcc2" stroke-width="12" fill="none" stroke-linejoin="round"/><path d="M-50 -220 H50" stroke="#5a5d66" stroke-width="16" stroke-linecap="round"/><circle cx="-60" cy="-6" r="12" fill="#3a3d44"/><circle cx="60" cy="-6" r="12" fill="#3a3d44"/>`; }
  // ===== Stories assets: undersea station (story 008, 100 Days Under the Ocean) =====
  // ocean_bg: full-frame underwater background. night 0..1, floor (seabed y | false), rays (light shafts, default when night<.5), snow (marine snow count), kelp (count), seed
  function ocean_bg(p, S) {
    const n = clamp(p.night ?? 0, 0, 1), r = rng(p.seed || 5), top = mix('#2f8aa8', '#0a1a2e', n), bot = mix('#0f3a5a', '#03070f', n), id = uid('oc');
    let o = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bot}"/></linearGradient></defs><rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="url(#${id})"/>`;
    if ((p.rays ?? n < .5)) for (let i = 0; i < 7; i++) { const x = -200 + i * 360 + Math.sin(S * .4 + i) * 40, w = 60 + (i * 37) % 90; o += `<polygon points="${x},-300 ${x + w},-300 ${x + w * 3 + 260},${H + 100} ${x + 200},${H + 100}" fill="#bfefff" opacity="${(.07 + .04 * Math.sin(S * .7 + i * 2)) * (1 - n)}"/>`; }
    const fl = p.floor ?? 930;
    if (fl !== false) {
      const fc = mix('#6a7a6a', '#141c22', n), fc2 = shade(fc, -.18);
      o += `<path d="M-500 ${fl} Q200 ${fl - 40} 700 ${fl - 10} T1500 ${fl - 20} T${W + 500} ${fl} V${H + 500} H-500 Z" fill="${fc}"/>`;
      for (let i = 0; i < 16; i++) { const x = -200 + r() * (W + 400), y = fl + 20 + r() * (H - fl), rr = 20 + r() * 60; o += `<ellipse cx="${x}" cy="${y}" rx="${rr}" ry="${rr * .45}" fill="${fc2}" stroke="${C.ink}" stroke-width="2" opacity=".8"/>`; }
      for (let i = 0; i < (p.kelp ?? 7); i++) { const x = -100 + r() * (W + 200), h = 220 + r() * 380, c = mix('#5a8a3a', '#18281a', n); let d = `M${x} ${fl + 10}`; for (let k = 1; k <= 6; k++) d += ` Q${x + Math.sin(S * 1.2 + i + k) * 30 + (k % 2 ? 26 : -26)} ${fl + 10 - h * (k - .5) / 6} ${x + Math.sin(S * 1.2 + i + k) * 18} ${fl + 10 - h * k / 6}`; o += `<path d="${d}" stroke="${c}" stroke-width="${10 + r() * 6}" fill="none" stroke-linecap="round"/>`; }
    }
    const sn = p.snow ?? 50; for (let i = 0; i < sn; i++) { const x = (r() * (W + 400) - 200 + Math.sin(S * .6 + i) * 20), y = ((r() * (H + 200) + S * (14 + r() * 20)) % (H + 200)) - 100; o += `<circle cx="${x}" cy="${y}" r="${1.5 + r() * 2.5}" fill="#e8f4f8" opacity="${.25 + r() * .4}"/>`; }
    return o;
  }
  // sea_station: the DEEP LANTERN habitat on four legs (feet at y=0 on the seabed). night, lit, name, cable (power cable to the surface), net (ghost net wrapped on cable + leg), leak (bubbles), floods (outside lights), hatch (moon pool open below)
  function sea_station(p, S) {
    const n = p.night ? .45 : 0, body = _nt('#d9dde0', n), dark = shade(body, -.2), win = p.lit === false ? _nt('#2a4a5a', n) : '#ffd98a'; let o = '';
    if (p.cable !== false) o += `<path d="M300 -470 Q380 -900 ${300 + Math.sin(S * .8) * 40} -1500" stroke="#1d1f24" stroke-width="14" fill="none"/><path d="M300 -470 Q380 -900 ${300 + Math.sin(S * .8) * 40} -1500" stroke="#3a3e46" stroke-width="8" fill="none"/>`;
    for (const x of [-360, -140, 140, 360]) o += `<path d="M${x} -160 L${x * 1.12} 0" stroke="${_nt('#6a7078', n)}" stroke-width="22"/><rect x="${x * 1.12 - 40}" y="-12" width="80" height="16" fill="${_nt('#4a4f58', n)}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.floods) o += `<polygon points="-420,-200 -900,260 -300,260" fill="#fff4c4" opacity=".14"/><polygon points="420,-200 900,260 300,260" fill="#fff4c4" opacity=".14"/>`;
    o += `<rect x="-470" y="-470" width="940" height="310" rx="155" fill="${body}" stroke="${C.ink}" stroke-width="7"/>`;
    for (const x of [-300, -100, 100, 300]) o += `<line x1="${x}" y1="-466" x2="${x}" y2="-164" stroke="${dark}" stroke-width="5"/>`;
    o += `<rect x="-470" y="-250" width="940" height="22" fill="${_nt('#e8b23a', n)}"/>`;
    for (const x of [-380, -200, 200]) o += `<circle cx="${x}" cy="-350" r="38" fill="${win}" stroke="${C.ink}" stroke-width="5"/>${p.lit === false ? '' : `<circle cx="${x}" cy="-350" r="80" fill="#ffd98a" opacity=".12"/>`}`;
    o += `<circle cx="10" cy="-340" r="70" fill="${win}" stroke="${C.ink}" stroke-width="7"/><circle cx="10" cy="-340" r="56" fill="none" stroke="${dark}" stroke-width="4"/>`;
    if (p.name !== false) o += `<text x="290" y="-180" font-family="Anton" font-size="34" fill="${_nt('#1f4a7a', n)}" text-anchor="middle" letter-spacing="3">${esc(p.name || 'DEEP LANTERN')}</text>`;
    o += `<rect x="-80" y="-170" width="160" height="40" rx="10" fill="${p.hatch ? '#0a1018' : _nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<circle cx="440" cy="-470" r="12" fill="#ff4a3a" opacity="${.35 + .65 * (Math.sin(S * 3) > 0)}"/><circle cx="-420" cy="-200" r="16" fill="${p.floods ? '#fff6c8' : _nt('#9aa1a9', n)}" stroke="${C.ink}" stroke-width="3"/><circle cx="420" cy="-200" r="16" fill="${p.floods ? '#fff6c8' : _nt('#9aa1a9', n)}" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.leak) for (let i = 0; i < 12; i++) { const k = (S * .7 + i / 12) % 1; o += `<circle cx="${-250 + Math.sin(i * 3 + S * 3) * 18}" cy="${-470 - k * 700}" r="${5 + k * 12}" fill="none" stroke="#dff4ff" stroke-width="3" opacity="${.8 * (1 - k)}"/>`; }
    if (p.net) o += ghost_net({ w: 520, h: 520, seed: 3 }, S).replace(/^/, `<g transform="translate(360 -120) rotate(-8)">`) + '</g>';
    return o;
  }
  // octopus: giant Pacific octopus (centre of the mantle at x/y). color, pale, eye 'open'|'closed', reach (one arm reaching toward +x, 0..1), flash (white/red pulse), light (holds a flashlight; beam angle °), netted (green net over her), sad
  function octopus(p, S) {
    const base = p.pale ? '#e8c9bc' : (p.color || '#b8452e'), c = p.flash ? (Math.sin(S * 6) > 0 ? '#f2e6e0' : '#c2301e') : base, d = shade(c, -.25), r = rng(p.seed || 2);
    let o = '';
    if (p.light !== undefined && p.light !== false) { const a = (p.light === true ? 20 : p.light) * Math.PI / 180, hx = 330, hy = 160; o += `<polygon points="${hx},${hy} ${hx + Math.cos(a - .22) * 1500},${hy + Math.sin(a - .22) * 1500} ${hx + Math.cos(a + .22) * 1500},${hy + Math.sin(a + .22) * 1500}" fill="#fff6c8" opacity=".22"/>`; }
    for (let i = 0; i < 8; i++) {
      const ang = (-30 + i * 34) * Math.PI / 180, len = 360 + r() * 120, ph = S * 1.4 + i * .9;
      let x0 = Math.cos(ang) * 60, y0 = 90 + Math.sin(ang) * 20, pts = [[x0, y0]];
      const reachArm = p.reach && i === 0;
      for (let k = 1; k <= 5; k++) { const f = k / 5; const sw = Math.sin(ph + k * .8) * 40 * f; let x = x0 + Math.cos(ang) * len * f * .9 + sw, y = y0 + Math.abs(Math.sin(ang + .6)) * len * f * .5 + len * f * .35; if (reachArm) { x = x0 + 600 * f * p.reach + Math.sin(ph + k) * 12; y = y0 - 60 * f; } pts.push([x, y]); }
      const tip = pts[5]; let dd = `M${pts[0][0]} ${pts[0][1]}`; for (let k = 1; k < 5; k++) dd += ` Q${pts[k][0]} ${pts[k][1]} ${(pts[k][0] + pts[k + 1][0]) / 2} ${(pts[k][1] + pts[k + 1][1]) / 2}`;
      dd += ` T${tip[0]} ${tip[1]}`;
      o += `<path d="${dd}" stroke="${C.ink}" stroke-width="${56}" fill="none" stroke-linecap="round"/><path d="${dd}" stroke="${i % 2 ? c : shade(c, -.08)}" stroke-width="${48}" fill="none" stroke-linecap="round"/>`;
      o += `<path d="${dd}" stroke="#f2ddd2" stroke-width="10" stroke-dasharray="4 18" fill="none" stroke-linecap="round" opacity=".8"/>`;
      if (p.light !== undefined && p.light !== false && i === 0) o += `<g transform="translate(${tip[0]} ${tip[1]}) rotate(${p.light === true ? 20 : p.light})"><rect x="-60" y="-18" width="110" height="36" rx="8" fill="#3a3e46" stroke="${C.ink}" stroke-width="4"/><rect x="40" y="-24" width="24" height="48" rx="6" fill="#fff6c8" stroke="${C.ink}" stroke-width="3"/></g>`;
    }
    o += `<path d="M-130 60 Q-170 -260 0 -300 Q170 -260 130 60 Q0 120 -130 60 Z" fill="${c}" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < 9; i++) o += `<circle cx="${-90 + r() * 180}" cy="${-220 + r() * 220}" r="${6 + r() * 10}" fill="${d}" opacity=".7"/>`;
    for (const sx of [-1, 1]) { o += `<ellipse cx="${sx * 70}" cy="40" rx="42" ry="34" fill="${shade(c, .15)}" stroke="${C.ink}" stroke-width="4"/>`; o += p.eye === 'closed' ? `<path d="M${sx * 70 - 26} 42 Q${sx * 70} 54 ${sx * 70 + 26} 42" stroke="${C.ink}" stroke-width="5" fill="none"/>` : `<ellipse cx="${sx * 70}" cy="42" rx="26" ry="20" fill="#e8b23a"/><rect x="${sx * 70 - 20}" y="38" width="40" height="9" rx="4" fill="${C.ink}"/>`; }
    if (p.netted) o += ghost_net({ w: 560, h: 620, seed: 9 }, S);
    return o;
  }
  // octo_eye: huge octopus eye close-up (centre): gold iris, horizontal bar pupil, skin around, blink 0..1 (animProps)
  function octo_eye(p, S) {
    const c = p.color || '#b8452e', b = clamp(p.blink || 0, 0, 1); let o = `<ellipse rx="900" ry="620" fill="${c}"/>`; const r = rng(4);
    for (let i = 0; i < 40; i++) o += `<circle cx="${-850 + r() * 1700}" cy="${-560 + r() * 1120}" r="${12 + r() * 30}" fill="${shade(c, -.22)}" opacity=".6"/>`;
    o += `<ellipse rx="330" ry="250" fill="${shade(c, .2)}" stroke="${C.ink}" stroke-width="8"/><ellipse rx="250" ry="190" fill="#d9a032" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12; o += `<line x1="${Math.cos(a) * 90}" y1="${Math.sin(a) * 70}" x2="${Math.cos(a) * 240}" y2="${Math.sin(a) * 180}" stroke="#b07a1a" stroke-width="5" opacity=".7"/>`; }
    o += `<rect x="-200" y="-34" width="400" height="68" rx="34" fill="#0c0d10"/><circle cx="-90" cy="-90" r="30" fill="#fff" opacity=".7"/>`;
    if (b > 0) { const cid = uid('oe'); o += `<defs><clipPath id="${cid}"><ellipse rx="330" ry="250"/></clipPath></defs><g clip-path="url(#${cid})"><rect x="-340" y="-260" width="680" height="${520 * b}" fill="${shade(c, .2)}"/><path d="M-340 ${-260 + 520 * b} H340" stroke="${C.ink}" stroke-width="8"/></g><ellipse rx="330" ry="250" fill="none" stroke="${C.ink}" stroke-width="8"/>`; }
    return o;
  }
  // porthole: mask (draw LAST) — dark steel wall with one round window at (cx, cy) radius r, bolts
  function porthole(p) { const id = uid('ph'), cx = p.cx ?? 960, cy = p.cy ?? 544, rr = p.r || 430, wall = p.wall || '#5a5f68'; let o = `<defs><mask id="${id}"><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="#fff"/><circle cx="${cx}" cy="${cy}" r="${rr}" fill="#000"/></mask></defs><rect x="-600" y="-600" width="${W + 1200}" height="${H + 1200}" fill="${wall}" mask="url(#${id})"/><circle cx="${cx}" cy="${cy}" r="${rr + 30}" fill="none" stroke="#8a929c" stroke-width="60"/><circle cx="${cx}" cy="${cy}" r="${rr}" fill="none" stroke="${C.ink}" stroke-width="10"/><circle cx="${cx}" cy="${cy}" r="${rr + 62}" fill="none" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; o += `<circle cx="${cx + Math.cos(a) * (rr + 32)}" cy="${cy + Math.sin(a) * (rr + 32)}" r="11" fill="#c9ced2" stroke="${C.ink}" stroke-width="3"/>`; }
    o += `<path d="M${cx - rr * .6} ${cy - rr * .55} Q${cx - rr * .2} ${cy - rr * .85} ${cx + rr * .25} ${cy - rr * .8}" stroke="#fff" stroke-width="14" opacity=".14" fill="none" stroke-linecap="round"/>`; return o; }
  // station_in: full-frame habitat interior (a curved steel tube). night, dark (power failing), cold (frost blue), alarm, leak (water running down the wall at leakX), window (porthole with ocean: windowX, view 'empty'|'eye'|'arm'|'fish'), bunk/bunkX, radio (desk with radio at radioX), tally (day marks)
  function station_in(p, S) {
    const n = p.dark ? .62 : (p.night ? .4 : 0), cold = p.cold ? .35 : 0, wall = mix(_nt('#c9ced2', n), '#9ec8e0', cold), rib = shade(wall, -.15); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="${wall}"/>`;
    for (let x = -400; x < W + 500; x += 300) o += `<path d="M${x} -100 Q${x - 60} 450 ${x} 880" stroke="${rib}" stroke-width="26" fill="none"/>`;
    o += `<path d="M-500 120 Q960 -60 ${W + 500} 120" stroke="${_nt('#8a9098', n)}" stroke-width="30" fill="none"/><path d="M-500 170 Q960 0 ${W + 500} 170" stroke="${_nt('#e8b23a', n)}" stroke-width="10" fill="none"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="400" fill="${_nt('#4a4f58', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`; for (let x = -480; x < W + 500; x += 60) o += `<line x1="${x}" y1="870" x2="${x}" y2="1100" stroke="${_nt('#3a3e46', n)}" stroke-width="3"/>`;
    if (p.window !== false) { const wx = p.windowX ?? 1380, wy = 420, rr = 170, id = uid('sw'), v = p.view || 'empty', nn = p.night || p.dark ? .9 : .3; let inner = ocean_bg({ night: nn, floor: false, rays: !p.night, snow: 25, seed: 4 }, S);
      if (v === 'fish') inner += fish_school({ count: 14, x0: 600, x1: 1300, y0: 400, y1: 700, seed: 3 }, S);
      if (v === 'eye') inner += g('translate(960 544) scale(.55)', octo_eye({}, S));
      if (v === 'arm') inner += `<path d="M1300 900 Q1000 640 ${900 + Math.sin(S * 2) * 20} 420" stroke="${C.ink}" stroke-width="80" fill="none" stroke-linecap="round"/><path d="M1300 900 Q1000 640 ${900 + Math.sin(S * 2) * 20} 420" stroke="#b8452e" stroke-width="68" fill="none" stroke-linecap="round"/><path d="M1300 900 Q1000 640 ${900 + Math.sin(S * 2) * 20} 420" stroke="#f2ddd2" stroke-width="14" stroke-dasharray="4 24" fill="none" stroke-linecap="round"/>`;
      if (v === 'net') inner += g('translate(960 600) scale(.9)', octopus({ netted: true, flash: true }, S));
      o += `<circle cx="${wx}" cy="${wy}" r="${rr + 30}" fill="${_nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="6"/><defs><clipPath id="${id}"><circle cx="${wx}" cy="${wy}" r="${rr}"/></clipPath></defs><g clip-path="url(#${id})">${g(`translate(${wx} ${wy}) scale(.34) translate(-960 -544)`, inner)}</g><circle cx="${wx}" cy="${wy}" r="${rr}" fill="none" stroke="${C.ink}" stroke-width="6"/>`;
      for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; o += `<circle cx="${wx + Math.cos(a) * (rr + 16)}" cy="${wy + Math.sin(a) * (rr + 16)}" r="7" fill="#c9ced2" stroke="${C.ink}" stroke-width="2"/>`; } }
    if (p.radio) { const rx = p.radioX ?? 480; o += `<rect x="${rx - 300}" y="640" width="600" height="40" fill="${_nt('#6b4a34', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="${rx - 270}" y="680" width="24" height="180" fill="${_nt('#4a4f58', n)}"/><rect x="${rx + 246}" y="680" width="24" height="180" fill="${_nt('#4a4f58', n)}"/>` + g(`translate(${rx} 640) scale(.55)`, radio_set({ wave: p.radio !== 'dead', night: n > 0 }, S)); }
    if (p.bunk) { const bx = p.bunkX ?? 140; o += `<rect x="${bx - 300}" y="640" width="560" height="90" rx="14" fill="${_nt('#3f6fa0', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="${bx - 300}" y="730" width="560" height="34" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="${bx + 120}" y="610" width="130" height="50" rx="20" fill="${_nt('#ece8e0', n)}" stroke="${C.ink}" stroke-width="4"/>`; }
    if (p.tally) { const tx = p.tallyX ?? 700; for (let i = 0; i < p.tally; i++) { const grp = Math.floor(i / 5), k = i % 5, x = tx + (grp % 10) * 62 + k * 11, y = 230 + Math.floor(grp / 10) * 80; o += k === 4 ? `<line x1="${x - 46}" y1="${y + 50}" x2="${x + 4}" y2="${y + 4}" stroke="#a5423a" stroke-width="5"/>` : `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 54}" stroke="${C.ink}" stroke-width="5"/>`; } }
    if (p.leak) { const lx = p.leakX ?? 300; o += `<path d="M${lx} 120 Q${lx + 10} 400 ${lx - 6} 860" stroke="#8fd0f0" stroke-width="10" fill="none" opacity=".9" stroke-dasharray="40 14" stroke-dashoffset="${-S * 160}"/><path d="M${lx - 16} 100 l16 26 l12 -20" stroke="${C.ink}" stroke-width="4" fill="none"/><ellipse cx="${lx}" cy="880" rx="${120 + 20 * Math.sin(S * 2)}" ry="16" fill="#8fd0f0" opacity=".6"/>`; }
    if (p.cold) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#bfe6ff" opacity=".12"/>` + [[80, 60], [W - 140, 80], [120, 820], [W - 80, 800]].map(([x, y]) => `<path d="M${x - 60} ${y} L${x + 60} ${y} M${x} ${y - 60} L${x} ${y + 60} M${x - 42} ${y - 42} L${x + 42} ${y + 42} M${x + 42} ${y - 42} L${x - 42} ${y + 42}" stroke="#ffffff" stroke-width="5" opacity=".45"/>`).join('');
    if (p.dark) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#000" opacity="${.18 + .12 * (Math.sin(S * 9) * Math.sin(S * 3.1) > .3)}"/>`;
    if (p.alarm) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#ff1a1a" opacity="${.08 + .16 * (Math.sin(S * 7) > 0)}"/><circle cx="960" cy="60" r="28" fill="#ff3a2a" stroke="${C.ink}" stroke-width="4"/>`;
    return o;
  }
  // fish_school: small silver fish (full area x0..x1, y0..y1): count, seed, color, dir ±1
  function fish_school(p, S) { const r = rng(p.seed || 6), n = p.count || 20, c = p.color || '#c9d6dc', dir = p.dir || 1; let o = ''; const x0 = p.x0 ?? 0, x1 = p.x1 ?? W, y0 = p.y0 ?? 300, y1 = p.y1 ?? 700;
    for (let i = 0; i < n; i++) { const span = x1 - x0 + 400, x = x0 - 200 + ((r() * span + S * 90 * dir * (.7 + r() * .6)) % span + span) % span, y = y0 + r() * (y1 - y0) + Math.sin(S * 2 + i) * 10, s = .6 + r() * .6; o += g(`translate(${x} ${y}) scale(${s * dir} ${s})`, `<path d="M-40 0 Q0 -22 40 0 Q0 22 -40 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/><path d="M-40 0 L-64 -16 L-64 16 Z" fill="${shade(c, -.15)}" stroke="${C.ink}" stroke-width="3"/><circle cx="24" cy="-4" r="4" fill="${C.ink}"/><path d="M-10 -8 Q0 0 -10 8" stroke="${shade(c, -.2)}" stroke-width="3" fill="none"/>`); }
    return o; }
  // ghost_net: torn green fishing net (centre): w, h, seed, floats (orange floats on top)
  function ghost_net(p, S) { const w = p.w || 600, h = p.h || 500, r = rng(p.seed || 7), c = p.color || '#4f7a3a'; let o = ''; const sw = k => Math.sin(S * 1.1 + k) * 14;
    for (let i = 0; i <= 10; i++) { const x = -w / 2 + i * w / 10; o += `<path d="M${x + sw(i)} ${-h / 2} Q${x + 30 * (r() - .5) + sw(i + 1)} 0 ${x + 40 * (r() - .5)} ${h / 2}" stroke="${c}" stroke-width="5" fill="none" opacity=".9"/>`; }
    for (let j = 0; j <= 10; j++) { const y = -h / 2 + j * h / 10; o += `<path d="M${-w / 2} ${y + sw(j)} Q0 ${y + 40 * (r() - .5)} ${w / 2} ${y + sw(j + 2)}" stroke="${c}" stroke-width="5" fill="none" opacity=".9"/>`; }
    o += `<path d="M${-w / 2} ${-h / 2} Q0 ${-h / 2 - 30} ${w / 2} ${-h / 2}" stroke="${shade(c, -.2)}" stroke-width="12" fill="none"/>`;
    if (p.floats !== false) for (let i = 0; i < 4; i++) o += `<ellipse cx="${-w / 2 + (i + .5) * w / 4}" cy="${-h / 2 - 10}" rx="22" ry="16" fill="#e8763a" stroke="${C.ink}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) o += `<path d="M${-w / 2 + r() * w} ${h / 2} q${20 - r() * 40} 80 ${30 - r() * 60} 160" stroke="${c}" stroke-width="5" fill="none"/>`;
    return o; }
  // minisub: small yellow submersible with acrylic dome (centre): facing, lights, crew (n heads), moving (propeller), night
  function minisub(p, S) { const f = p.facing === 'left' ? -1 : 1, n = p.night ? .35 : 0; let o = '';
    if (p.lights) o += `<polygon points="300,-20 1100,-260 1100,260" fill="#fff4c4" opacity=".18"/>`;
    o += `<rect x="-330" y="-120" width="560" height="240" rx="120" fill="${_nt('#f2c230', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-330" y="40" width="560" height="22" fill="${_nt('#d9a020', n)}"/>`;
    o += `<circle cx="230" cy="0" r="130" fill="#9fd4ec" opacity=".75" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < (p.crew ?? 0); i++) o += `<circle cx="${190 + i * 45 - (p.crew - 1) * 22}" cy="${-10 + (i % 2) * 14}" r="30" fill="#f1d9c6" stroke="${C.ink}" stroke-width="3"/><path d="M${160 + i * 45 - (p.crew - 1) * 22} ${-22 + (i % 2) * 14} q30 -26 60 0" fill="#4a3324"/>`;
    o += `<path d="M230 -130 A130 130 0 0 1 340 -60" stroke="#fff" stroke-width="10" opacity=".5" fill="none"/>`;
    o += `<rect x="-380" y="-50" width="60" height="100" rx="10" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="4"/><g transform="translate(-400 0) scale(1 ${Math.cos(S * (p.moving ? 30 : 0))})"><path d="M0 -70 L-20 0 L0 70" stroke="${C.ink}" stroke-width="14" fill="none"/></g>`;
    o += `<rect x="-200" y="120" width="260" height="20" fill="${_nt('#4a4f58', n)}" stroke="${C.ink}" stroke-width="3"/><circle cx="330" cy="-60" r="12" fill="#fff6c8" stroke="${C.ink}" stroke-width="3"/><text x="-120" y="-30" font-family="Anton" font-size="44" fill="${_nt('#1f4a7a', n)}" text-anchor="middle" letter-spacing="3">${esc(p.name || 'PIKA')}</text>`;
    if (p.moving) for (let i = 0; i < 6; i++) { const k = (S * 1.2 + i / 6) % 1; o += `<circle cx="${-440 - k * 260}" cy="${Math.sin(i * 2) * 40 - k * 80}" r="${6 + k * 14}" fill="none" stroke="#dff4ff" stroke-width="3" opacity="${.8 * (1 - k)}"/>`; }
    return g(`scale(${f} 1)`, o); }
  // support_ship: modern research ship on the surface (waterline at y=0): name, storm (rolls), night, crane
  function support_ship(p, S) { const n = p.night ? .4 : 0, roll = p.storm ? Math.sin(S * 1.3) * 6 : Math.sin(S * .8) * 1.2; let o = '';
    o += `<path d="M-620 -150 H560 L660 -230 L620 0 Q0 30 -580 0 Z" fill="${_nt('#2c3a5c', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-600" y="-160" width="1160" height="22" fill="${_nt('#a5423a', n)}"/>`;
    o += `<rect x="120" y="-380" width="320" height="230" fill="${_nt('#eef0f2', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="160" y="-470" width="240" height="90" fill="${_nt('#eef0f2', n)}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 5; i++) o += `<rect x="${170 + i * 46}" y="-450" width="34" height="34" fill="${n ? '#ffd98a' : '#3a5a7a'}"/>`;
    o += `<line x1="280" y1="-470" x2="280" y2="-600" stroke="${C.ink}" stroke-width="7"/><circle cx="280" cy="-606" r="9" fill="#ff4a3a"/>`;
    if (p.crane !== false) o += `<path d="M-420 -150 L-360 -470 L-120 -330" stroke="${_nt('#e8b23a', n)}" stroke-width="18" fill="none" stroke-linejoin="round"/><line x1="-120" y1="-330" x2="-120" y2="-200" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<text x="-200" y="-70" font-family="Anton" font-size="46" fill="#eef0f2" text-anchor="middle" letter-spacing="4">${esc(p.name || 'R/V TIDEWATER')}</text>`;
    return g(`rotate(${roll})`, o); }
  // buoy: surface power buoy (waterline at y=0) with cable going down. storm
  function buoy(p, S) { const b = Math.sin(S * (p.storm ? 2.4 : 1.2)) * (p.storm ? 30 : 10); return `<path d="M0 ${40 + b} Q40 300 0 900" stroke="${C.ink}" stroke-width="10" fill="none"/>` + g(`translate(0 ${b}) rotate(${b * .4})`, `<path d="M-120 0 Q0 80 120 0 L90 -60 H-90 Z" fill="#e8763a" stroke="${C.ink}" stroke-width="5"/><rect x="-26" y="-230" width="52" height="170" fill="#eef0f2" stroke="${C.ink}" stroke-width="4"/><circle cy="-246" r="18" fill="#f5c842" opacity="${.5 + .5 * (Math.sin(S * 4) > 0)}" stroke="${C.ink}" stroke-width="3"/><rect x="-80" y="-120" width="160" height="40" fill="#2c4a78" stroke="${C.ink}" stroke-width="3"/>`); }
  // light_cone: a beam of light from x/y: angle°, len, spread°, color, opacity
  function light_cone(p) { const a = (p.angle || 0) * Math.PI / 180, s = (p.spread || 14) * Math.PI / 180, L = p.len || 900; return `<polygon points="0,0 ${Math.cos(a - s) * L},${Math.sin(a - s) * L} ${Math.cos(a + s) * L},${Math.sin(a + s) * L}" fill="${p.color || '#fff6c8'}" opacity="${p.opacity ?? .25}"/>`; }
  // hose: air hose from x/y to (x2, y2) relative, sag, kink (red flash at middle)
  function hose(p, S) { const x2 = p.x2 ?? 600, y2 = p.y2 ?? -400, mx = x2 / 2 + (p.sag ?? 80), my = y2 / 2 + Math.sin(S * 1.5) * 20; let o = `<path d="M0 0 Q${mx} ${my} ${x2} ${y2}" stroke="${C.ink}" stroke-width="18" fill="none"/><path d="M0 0 Q${mx} ${my} ${x2} ${y2}" stroke="#e8b23a" stroke-width="11" fill="none"/>`; if (p.kink) o += `<circle cx="${(mx + x2 / 2) / 2 + x2 / 4}" cy="${(my + y2 / 2) / 2 + y2 / 4}" r="26" fill="none" stroke="#ff3a2a" stroke-width="6" opacity="${.4 + .6 * (Math.sin(S * 8) > 0)}"/>`; return o; }
  // egg_den: rocky den with strands of white rice-like octopus eggs (centre at the den floor): strands n
  function egg_den(p, S) { const r = rng(p.seed || 3); let o = `<path d="M-700 120 Q-680 -420 0 -460 Q680 -420 700 120 Z" fill="#3a4448" stroke="${C.ink}" stroke-width="7"/><path d="M-560 120 Q-540 -300 0 -330 Q540 -300 560 120 Z" fill="#0e1418"/>`;
    for (let i = 0; i < (p.strands || 14); i++) { const x = -420 + i * (840 / ((p.strands || 14) - 1)), len = 140 + r() * 120, sw = Math.sin(S * 1.2 + i) * 8; o += `<path d="M${x} -300 Q${x + sw} ${-300 + len / 2} ${x + sw * 1.5} ${-300 + len}" stroke="#d8d4c4" stroke-width="3" fill="none"/>`; for (let k = 0; k < 14; k++) { const f = k / 14; o += `<ellipse cx="${x + sw * f * 1.5 + (k % 2 ? 6 : -6)}" cy="${-290 + len * f}" rx="6" ry="10" fill="#f4f0e2" stroke="#8a8676" stroke-width="1.5"/>`; } }
    return o; }
  // ---------- Ancient Egypt (story 009, Reborn as Nobody). Added for the nightly STORIES run; nothing above changed. ----------
  // desert: full frame sand. top (horizon y), color, seed, night 0..1, dunes (back dunes, default true)
  function desert(p, S) { const y = p.top ?? 720, n = p.night || 0, c = _nt(p.color || '#dcb26e', n), r = rng(p.seed || 3); let o = '';
    if (p.dunes !== false) o += `<path d="M-400 ${y + 10} Q100 ${y - 90} 560 ${y - 10} T1400 ${y - 30} T2400 ${y} L2400 1400 L-400 1400 Z" fill="${shade(c, -.1)}"/>`;
    o += `<path d="M-400 ${y + 60} Q500 ${y + 10} 1100 ${y + 70} T2400 ${y + 50} L2400 1400 L-400 1400 Z" fill="${c}"/>`;
    for (let i = 0; i < 46; i++) { const x = r() * (W + 400) - 200, yy = y + 90 + r() * (H - y), w = 40 + r() * 90; o += `<path d="M${x} ${yy} q${w / 2} -10 ${w} 0" stroke="${shade(c, -.16)}" stroke-width="4" fill="none"/>`; }
    return o; }
  // pyramid: feet at y (base centre). w (base), built 0..1 (unfinished = flat top), casing (smooth white), ruin (modern stepped, tan), ramp, workers (tiny people on the ramp), night 0..1
  function pyramid(p, S) { const w = p.w || 900, h = w * .636, b = clamp(p.built ?? 1, .05, 1), n = p.night || 0; const th = h * b, tw = w * (1 - b) / 2;
    const base = p.ruin ? '#c9a66b' : (p.casing ? '#efe6cf' : '#d6bf8a'); const L = _nt(base, n), R = _nt(shade(base, -.2), n);
    let o = `<polygon points="${-w / 2},0 ${-tw},${-th} ${tw},${-th} ${w / 2},0" fill="${L}" stroke="${C.ink}" stroke-width="4"/><polygon points="${tw * .3},${-th} ${tw},${-th} ${w / 2},0 ${w * .12},0" fill="${R}"/>`;
    if (!p.casing) { const k = p.ruin ? 26 : 18; for (let i = 1; i < k * b; i++) { const yy = -h * i / k, xx = w / 2 * (1 - i / k); o += `<line x1="${-xx}" y1="${yy}" x2="${xx}" y2="${yy}" stroke="${_nt(shade(base, -.3), n)}" stroke-width="${p.ruin ? 3 : 2}" opacity=".8"/>`; } }
    if (p.casing && b >= 1) o += `<polygon points="-24,${-h + 36} 0,${-h} 24,${-h + 36}" fill="${_nt('#f5e6a8', n)}"/>`;
    if (p.ramp) { const x1 = -w * .62, rx = -tw; o += `<polygon points="${-w * 1.05},0 ${rx - 30},${-th} ${rx + 70},${-th} ${-w * .3},0" fill="${_nt('#a8835a', n)}" stroke="${C.ink}" stroke-width="3"/>`;
      for (let i = 1; i < 10; i++) { const k = i / 10; o += `<line x1="${lerp(-w * 1.05, rx - 30, k)}" y1="${-th * k}" x2="${lerp(-w * .3, rx + 70, k)}" y2="${-th * k}" stroke="${_nt('#8a6a45', n)}" stroke-width="2"/>`; }
      for (let i = 0; i < (p.workers || 0); i++) { const k = ((i / (p.workers) + S * .02) % 1), x = lerp(-w * .8, rx + 10, k), yy = -th * k; o += `<g transform="translate(${x} ${yy})"><rect x="-4" y="-22" width="8" height="22" fill="${C.ink}"/><circle cy="-27" r="5" fill="${C.ink}"/></g>`; if (i % 4 === 0) o += `<rect x="${x + 14}" y="${yy - 20}" width="24" height="18" fill="${_nt('#d8c08a', n)}" stroke="${C.ink}" stroke-width="2"/>`; } }
    return o; }
  // palm: date palm, feet at y. h, seed, night
  function palm(p, S) { const h = p.h || 380, n = p.night || 0, r = rng(p.seed || 2), bend = 30 + r() * 30, sw = Math.sin(S * 1.3 + (p.seed || 2)) * 5; let o = `<path d="M0 0 Q${bend} ${-h / 2} ${bend * .6 + sw} ${-h}" stroke="${_nt('#7a5a3a', n)}" stroke-width="22" fill="none"/>`;
    for (let i = 0; i < 7; i++) { const a = -160 + i * 25 + sw, ax = Math.cos(a * Math.PI / 180) * 160, ay = Math.sin(a * Math.PI / 180) * 100; o += `<path d="M${bend * .6 + sw} ${-h} Q${bend * .6 + ax * .6} ${-h + ay - 50} ${bend * .6 + ax} ${-h + ay + 40}" stroke="${_nt('#4f7a3a', n)}" stroke-width="16" fill="none" stroke-linecap="round"/>`; }
    return o; }
  // mud_houses: row of mud-brick workers' houses, feet at y. count, seed, night, lit
  function mud_houses(p, S) { const r = rng(p.seed || 4), n = p.night || 0; let o = '', x = 0; for (let i = 0; i < (p.count || 5); i++) { const w = 220 + r() * 120, h = 160 + r() * 90, c = _nt(['#b8946a', '#c4a273', '#a8845a'][i % 3], n);
      o += `<rect x="${x}" y="${-h}" width="${w}" height="${h}" fill="${c}" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 6}" y="${-h - 14}" width="${w + 12}" height="16" fill="${shade(c, -.2)}" stroke="${C.ink}" stroke-width="3"/><rect x="${x + w * .3}" y="-96" width="56" height="96" fill="${p.lit ? '#f2b04a' : '#3a2a1c'}" stroke="${C.ink}" stroke-width="3"/>`;
      if (r() < .6) o += `<rect x="${x + w * .65}" y="${-h + 40}" width="34" height="26" fill="${p.lit ? '#f2b04a' : '#3a2a1c'}"/>`; x += w + 20; } return o; }
  // bread_beer: loaves + beer jars on a mat, feet at y
  function bread_beer(p) { let o = `<ellipse cy="0" rx="260" ry="30" fill="#c9a96a" stroke="${C.ink}" stroke-width="3"/>`; for (const x of [-170, -100, -30]) o += `<path d="M${x - 34} 0 L${x} -90 L${x + 34} 0 Z" fill="#c98a4a" stroke="${C.ink}" stroke-width="3"/>`;
    for (const x of [70, 160]) o += `<path d="M${x - 34} 0 Q${x - 46} -70 ${x - 16} -100 L${x + 16} -100 Q${x + 46} -70 ${x + 34} 0 Z" fill="#a85a3a" stroke="${C.ink}" stroke-width="3"/><rect x="${x - 18}" y="-112" width="36" height="14" fill="#5b4433"/>`; return o; }
  // canopy: linen sunshade on four poles, feet at y. w, color, chair
  function canopy(p) { const w = p.w || 520, c = p.color || '#f1ece0'; let o = `<line x1="${-w / 2}" y1="0" x2="${-w / 2}" y2="-420" stroke="#6b4f39" stroke-width="12"/><line x1="${w / 2}" y1="0" x2="${w / 2}" y2="-420" stroke="#6b4f39" stroke-width="12"/><path d="M${-w / 2 - 30} -420 L${w / 2 + 30} -420 L${w / 2 + 10} -370 Q0 -350 ${-w / 2 - 10} -370 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M${-w / 2 - 30} -420 L${w / 2 + 30} -420" stroke="#2f5aa0" stroke-width="10"/>`;
    if (p.chair) o += `<rect x="-60" y="-180" width="120" height="20" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/><rect x="-60" y="-300" width="22" height="300" fill="#8a5a32" stroke="${C.ink}" stroke-width="3"/><rect x="38" y="-160" width="22" height="160" fill="#8a5a32" stroke="${C.ink}" stroke-width="3"/>`; return o; }
  // sledge: wooden sledge with a limestone block, feet (runners) at y, front = right. w, h, color, wet 0..1 (wet sand in front), pile 0..1 (sand piled in front), rope (x of rope end, relative), ropeY, moving (sand puffs), cracked
  function sledge(p, S) { const w = p.w || 320, h = p.h || 220, c = p.color || '#d8c08a'; let o = '';
    if (p.wet) o += `<ellipse cx="${w / 2 + 170}" cy="4" rx="${180 * p.wet}" ry="${22 * p.wet}" fill="#8a6a3e" opacity=".8"/>`;
    if (p.pile) o += `<path d="M${w / 2 + 30} 0 Q${w / 2 + 70} ${-70 * p.pile} ${w / 2 + 130} ${-40 * p.pile} Q${w / 2 + 190} ${-10 * p.pile} ${w / 2 + 230} 0 Z" fill="#d2a862" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M${-w / 2 - 40} -10 L${w / 2 + 30} -10 Q${w / 2 + 80} -10 ${w / 2 + 90} -60" stroke="#6b4426" stroke-width="22" fill="none" stroke-linecap="round"/><rect x="${-w / 2 - 30}" y="-44" width="${w + 50}" height="20" fill="#8a5a32" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="${-w / 2}" y="${-44 - h}" width="${w}" height="${h}" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="${w * .15}" y="${-44 - h}" width="${w * .35}" height="${h}" fill="${shade(c, -.12)}"/><line x1="${-w / 2 + 30}" y1="${-44 - h * .6}" x2="${-w / 2 + 90}" y2="${-44 - h * .64}" stroke="${shade(c, -.3)}" stroke-width="3"/>`;
    if (p.cracked) o += `<path d="M${-w / 4} ${-44 - h} l20 50 l-24 40 l30 60" stroke="${C.ink}" stroke-width="4" fill="none"/>`;
    for (const yy of [-44 - h * .3, -44 - h * .75]) o += `<path d="M${-w / 2 - 6} ${yy} L${w / 2 + 6} ${yy}" stroke="#c9a36a" stroke-width="8"/>`;
    if (p.rope !== undefined && p.rope !== false) { const rx = p.rope, ry = p.ropeY ?? -170; o += `<path d="M${w / 2 + 70} -60 Q${(w / 2 + rx) / 2} ${(ry - 60) / 2 + 40} ${rx} ${ry}" stroke="#c9a36a" stroke-width="10" fill="none"/>`; }
    if (p.moving) for (let i = 0; i < 4; i++) { const k = (S * 1.4 + i / 4) % 1; o += `<circle cx="${-w / 2 - 40 - k * 120}" cy="${-10 - k * 40}" r="${10 + k * 26}" fill="#e8cf96" opacity="${(.6 * (1 - k)).toFixed(2)}"/>`; }
    return o; }
  // gang: a row of Egyptian haulers pulling a rope to the right, feet at y. count, sp (spacing), s (scale), seed, back (rope length to the left), backY, slip (strain)
  function gang(p, S) { const r = rng(p.seed || 5), n = p.count || 6, sp = p.sp || 150, s = p.s || 1; const skins = ['#a8714a', '#8a5a3a', '#b9825a', '#7a4f32', '#c08a5e']; let men = '';
    for (let i = 0; i < n; i++) { const sk = skins[Math.floor(r() * skins.length)], hat = r() < .35 ? 'headband' : (r() < .5 ? 'wig' : 'none'); men += g(`translate(${i * sp} 0) scale(${s})`, person({ pose: p.pose || 'pull', tunic: sk, legs: sk, skin: sk, kilt: true, hat, hair: '#1a1410', capColor: '#f1ece0', shout: p.shout && r() < .5, angry: p.angry }, S + i * .7 + (p.slip ? i : 0))); }
    const ry = -208 * s, bx = -(p.back ?? 300), by = p.backY ?? -90; const rope = `<path d="M${bx} ${by} Q${bx / 2} ${(by + ry) / 2 + 20} ${40 * s} ${ry} L${(n - 1) * sp + 150 * s} ${ry}" stroke="#c9a36a" stroke-width="${10 * s}" fill="none"/>`;
    return rope + men; }
  // pour_closeup: close-up of water poured from a jar onto the sand in front of a sledge runner (centre). wet 0..1 (animProps), pile 0..1, skin
  function pour_closeup(p, S) { const wet = p.wet ?? .6, pile = p.pile ?? .3, sk = p.skin || '#a8714a'; let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="#e3bd78"/><rect x="-1000" y="-600" width="2000" height="380" fill="#f0d6a0"/>`;
    for (let i = 0; i < 14; i++) o += `<path d="M${-900 + i * 140} ${200 + (i % 3) * 90} q50 -14 100 0" stroke="#c99f5a" stroke-width="5" fill="none"/>`;
    o += `<ellipse cx="120" cy="240" rx="${520 * wet}" ry="${120 * wet}" fill="#8a6a3e" opacity=".85"/>`;
    o += `<path d="M-160 210 Q-60 ${210 - 160 * pile} 60 ${210 - 90 * pile} Q160 ${210 - 30 * pile} 260 210 Z" fill="#d2a862" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M-1000 150 L-300 150 Q-160 150 -130 30" stroke="#6b4426" stroke-width="70" fill="none" stroke-linecap="round"/><rect x="-1000" y="-260" width="760" height="330" fill="#d8c08a" stroke="${C.ink}" stroke-width="6"/><rect x="-1000" y="70" width="800" height="40" fill="#8a5a32" stroke="${C.ink}" stroke-width="4"/>`;
    const fl = Math.sin(S * 9) * 6; o += `<path d="M250 -100 Q${270 + fl} 60 ${240 + fl} 230" stroke="#9fd4ec" stroke-width="26" fill="none" opacity=".9"/><path d="M250 -100 Q${276 + fl} 60 ${252 + fl} 230" stroke="#e8f6ff" stroke-width="7" fill="none"/>`;
    for (let i = 0; i < 6; i++) { const k = (S * 2 + i / 6) % 1; o += `<circle cx="${240 + Math.cos(i * 2) * 140 * k}" cy="${230 - 60 * Math.sin(k * Math.PI)}" r="${8 - 5 * k}" fill="#cfefff"/>`; }
    o += g('translate(380 -180) rotate(-120)', `<path d="M-70 -110 Q-110 -10 -60 90 L60 90 Q110 -10 70 -110 Z" fill="#b5653a" stroke="${C.ink}" stroke-width="6"/><rect x="-40" y="-150" width="80" height="44" fill="#9a5230" stroke="${C.ink}" stroke-width="5"/><path d="M-90 0 H90" stroke="#7a3a22" stroke-width="6"/>`);
    o += `<path d="M640 -600 Q520 -360 470 -190" stroke="${sk}" stroke-width="80" fill="none" stroke-linecap="round"/><path d="M640 -600 Q520 -360 470 -190" stroke="${C.ink}" stroke-width="86" fill="none" stroke-linecap="round" opacity=".0"/>`;
    return o; }
  // rope_triangle: knotted rope of 12 equal parts pulled into a 3-4-5 right triangle on the sand (centre). reveal 0..1 (animProps), labels:false
  function rope_triangle(p, S) { const u = 130, rev = p.reveal ?? 1; let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="#e0b878"/>`; for (let i = 0; i < 20; i++) o += `<path d="M${-900 + (i * 211) % 1800} ${-500 + (i * 157) % 1000} q40 -10 80 0" stroke="#c99f5a" stroke-width="4" fill="none"/>`;
    const A = [-2 * u, 1.5 * u], B = [2 * u, 1.5 * u], Cc = [-2 * u, -1.5 * u]; const pts = []; const seg = (a, b, k) => { for (let i = 0; i <= k; i++) pts.push([lerp(a[0], b[0], i / k), lerp(a[1], b[1], i / k)]); };
    seg(A, B, 4); pts.pop(); seg(B, Cc, 5); pts.pop(); seg(Cc, A, 3); const m = Math.max(2, Math.round(rev * 12) + 1), sub = pts.slice(0, m);
    o += `<polyline points="${sub.map(q => q.join(',')).join(' ')}" fill="none" stroke="${C.ink}" stroke-width="22" stroke-linejoin="round"/><polyline points="${sub.map(q => q.join(',')).join(' ')}" fill="none" stroke="#c9a36a" stroke-width="14" stroke-linejoin="round"/>`;
    sub.forEach((q, i) => { o += `<circle cx="${q[0]}" cy="${q[1]}" r="17" fill="#8a5a32" stroke="${C.ink}" stroke-width="4"/>`; });
    for (const q of [A, B, Cc]) if (rev >= 1) o += `<rect x="${q[0] - 9}" y="${q[1] - 60}" width="18" height="60" fill="#6b4426" stroke="${C.ink}" stroke-width="3"/>`;
    if (rev >= 1) { o += `<path d="M${A[0]} ${A[1] - 60} h60 v60" stroke="#c0262d" stroke-width="8" fill="none"/>`;
      if (p.labels !== false) o += `<text x="0" y="${A[1] + 100}" font-family="Anton" font-size="110" fill="#fff" stroke="#000" stroke-width="8" paint-order="stroke" text-anchor="middle">4</text><text x="${A[0] - 110}" y="40" font-family="Anton" font-size="110" fill="#fff" stroke="#000" stroke-width="8" paint-order="stroke" text-anchor="middle">3</text><text x="60" y="-60" font-family="Anton" font-size="110" fill="#f5c842" stroke="#000" stroke-width="8" paint-order="stroke" text-anchor="middle">5</text>`; }
    return o; }
  // star_trails: full frame night sky, stars circling around the pole at (cx, cy). spin (degrees per second)
  function star_trails(p, S) { const cx = p.cx ?? 960, cy = p.cy ?? 220, r = rng(p.seed || 8), rot = S * (p.spin ?? 6); let o = `<rect x="-400" y="-400" width="${W + 800}" height="${H + 800}" fill="#070b18"/>`;
    for (let i = 0; i < 70; i++) { const rad = 40 + r() * 1100, a0 = r() * 360, len = 30 + r() * 40, a = (a0 + rot) * Math.PI / 180, a2 = (a0 + rot - len) * Math.PI / 180; o += `<path d="M${cx + Math.cos(a2) * rad} ${cy + Math.sin(a2) * rad} A${rad} ${rad} 0 0 1 ${cx + Math.cos(a) * rad} ${cy + Math.sin(a) * rad}" stroke="#cfd8ff" stroke-width="${2 + r() * 2}" fill="none" opacity="${(.3 + r() * .5).toFixed(2)}"/><circle cx="${cx + Math.cos(a) * rad}" cy="${cy + Math.sin(a) * rad}" r="3" fill="#fff"/>`; }
    o += `<circle cx="${cx}" cy="${cy}" r="${7 + Math.sin(S * 3) * 2}" fill="#fff"/><circle cx="${cx}" cy="${cy}" r="30" fill="#fff" opacity=".12"/>`; return o; }
  // wall_mark: close-up of limestone blocks with a small scratched drawing: jar, sledge, man pouring (centre). reveal 0..1 (animProps), old (faint, modern view), light (flashlight circle), hand (a hand with a copper chisel), skin
  function wall_mark(p, S) { const old = !!p.old, rev = p.reveal ?? 1, st = old ? '#bda57a' : '#e2d2a8'; let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="${st}"/>`;
    for (const [x, y, w, h] of [[-1000, -600, 900, 380], [-90, -600, 1100, 380], [-1000, -210, 620, 420], [-370, -210, 820, 420], [460, -210, 560, 420], [-1000, 220, 1050, 400], [60, 220, 960, 400]]) o += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="${shade(st, -.35)}" stroke-width="10"/>`;
    const sc = old ? '#6a5638' : '#fffaf0', sw = old ? 9 : 11; const parts = [
      `<path d="M-330 60 L-120 60 Q-90 60 -80 30 M-330 60 L-330 40 L-140 40" stroke="${sc}" stroke-width="${sw}" fill="none" stroke-linecap="round"/><rect x="-310" y="-70" width="160" height="110" fill="none" stroke="${sc}" stroke-width="${sw}"/>`,
      `<circle cx="80" cy="-150" r="24" fill="none" stroke="${sc}" stroke-width="${sw}"/><path d="M80 -126 L80 -20 L50 60 M80 -20 L110 60 M80 -100 L20 -60" stroke="${sc}" stroke-width="${sw}" fill="none" stroke-linecap="round"/>`,
      `<path d="M20 -60 l-40 -20 q-30 30 -10 60 l40 -10 Z" fill="none" stroke="${sc}" stroke-width="${sw}" stroke-linejoin="round"/>`,
      `<path d="M-40 -10 q-10 30 -20 60 M-60 -6 q-6 26 -14 56" stroke="${sc}" stroke-width="${sw - 3}" fill="none" stroke-linecap="round"/><path d="M-110 70 q30 -10 60 0" stroke="${sc}" stroke-width="${sw - 3}" fill="none"/>`];
    const k = Math.ceil(rev * parts.length); o += `<g opacity="${old ? .85 : 1}">${parts.slice(0, k).join('')}</g>`;
    if (p.hand) { const hx = [-200, 80, 0, -60][Math.min(3, Math.max(0, k - 1))] + Math.sin(S * 16) * 12, hy = [0, -80, -60, 40][Math.min(3, Math.max(0, k - 1))]; const sk = p.skin || '#a8714a'; o += `<g transform="translate(${hx} ${hy})"><line x1="0" y1="0" x2="120" y2="140" stroke="#b87333" stroke-width="16" stroke-linecap="round"/><rect x="90" y="110" width="150" height="110" rx="45" fill="${sk}" stroke="${C.ink}" stroke-width="5" transform="rotate(40 165 165)"/><path d="M200 200 L700 700" stroke="${sk}" stroke-width="110" stroke-linecap="round"/></g>`; }
    if (p.light) o += `<defs><radialGradient id="wml"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".88"/></radialGradient></defs><rect x="-1000" y="-600" width="2000" height="1200" fill="url(#wml)"/><circle r="420" fill="#fff6c8" opacity=".1"/>`;
    return o; }
  // passage_in: full frame, the narrow sloping passage inside the Great Pyramid today (tourist walkway). dark 0..1, lamps, spin (dizzy wobble)
  function passage_in(p, S) { const vx = 960, vy = 380, d = p.dark || 0; let o = `<rect x="-400" y="-400" width="${W + 800}" height="${H + 800}" fill="#8a7454"/>`;
    o += `<polygon points="-400,-400 ${vx - 140},${vy - 170} ${vx - 140},${vy + 170} -400,1500" fill="#b39b72"/><polygon points="2320,-400 ${vx + 140},${vy - 170} ${vx + 140},${vy + 170} 2320,1500" fill="#9c8460"/><polygon points="-400,-400 2320,-400 ${vx + 140},${vy - 170} ${vx - 140},${vy - 170}" fill="#7a6446"/><polygon points="-400,1500 2320,1500 ${vx + 140},${vy + 170} ${vx - 140},${vy + 170}" fill="#6b4f39"/>`;
    for (let i = 1; i < 9; i++) { const k = Math.pow(i / 9, 1.6), xl = lerp(-400, vx - 140, k), xr = lerp(2320, vx + 140, k), yt = lerp(-400, vy - 170, k), yb = lerp(1500, vy + 170, k); o += `<line x1="${xl}" y1="${yt}" x2="${xl}" y2="${yb}" stroke="#6e5a3e" stroke-width="${8 - i * .6}"/><line x1="${xr}" y1="${yt}" x2="${xr}" y2="${yb}" stroke="#6e5a3e" stroke-width="${8 - i * .6}"/><line x1="${xl}" y1="${yb}" x2="${xr}" y2="${yb}" stroke="#4a3626" stroke-width="${12 - i}"/>`; }
    o += `<line x1="-200" y1="560" x2="${vx - 140}" y2="${vy + 40}" stroke="#4a3626" stroke-width="14"/><line x1="2120" y1="560" x2="${vx + 140}" y2="${vy + 40}" stroke="#4a3626" stroke-width="14"/><rect x="${vx - 140}" y="${vy - 170}" width="280" height="340" fill="#1a120a"/>`;
    if (p.lamps !== false) for (let i = 0; i < 5; i++) { const k = Math.pow(i / 5, 1.3), x = lerp(200, vx - 120, k), y = lerp(-60, vy - 150, k), r = 22 * (1 - k * .7); o += `<circle cx="${x}" cy="${y}" r="${r * 6}" fill="#fff2c0" opacity=".16"/><circle cx="${x}" cy="${y}" r="${r}" fill="#fff6d8"/>`; }
    if (d) o += `<rect x="-400" y="-400" width="${W + 800}" height="${H + 800}" fill="#000" opacity="${d}"/>`; return o; }
  // egypt_map: map of the Nile (centre): pin (true), labels [{t,x,y,size,color}]
  function egypt_map(p) { let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="#e8d3a0"/><path d="M-1000 -600 L1000 -600 L1000 -330 Q600 -300 300 -360 Q100 -400 0 -340 Q-200 -300 -500 -350 Q-800 -380 -1000 -330 Z" fill="#6fa8c8" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M560 -300 L700 600 L1000 600 L1000 -300 Q800 -200 640 -330 Z" fill="#6fa8c8" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M-60 620 Q-20 300 -80 60 Q-40 -120 -20 -200" stroke="#3f7fa8" stroke-width="20" fill="none"/><path d="M-20 -200 Q-120 -280 -180 -350 M-20 -200 Q20 -280 80 -350 M-20 -200 Q-40 -290 -50 -360" stroke="#3f7fa8" stroke-width="12" fill="none"/><path d="M-120 620 Q-70 300 -130 60 Q-90 -120 -70 -200 L40 -200 Q20 -120 -30 60 Q30 300 0 620 Z" fill="#7aa85a" opacity=".55"/>`;
    if (p.pin !== false) o += `<g transform="translate(-90 -170)"><path d="M0 0 C-40 -50 -40 -100 0 -110 C40 -100 40 -50 0 0 Z" fill="#c0262d" stroke="${C.ink}" stroke-width="5"/><circle cy="-74" r="14" fill="#fff"/></g>`;
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 80}" fill="${l.color || '#fff'}" stroke="#000" stroke-width="8" paint-order="stroke" text-anchor="middle">${esc(l.t)}</text>`;
    return o; }
  // ramp_slope: full frame construction ramp seen from the side, rising to the right. sky behind is separate. y0 (y at x=-300), slope (rise per px), color
  function ramp_slope(p, S) { const y0 = p.y0 ?? 1000, k = p.slope ?? .24, c = p.color || '#a8835a', yAt = x => y0 - (x + 300) * k; let o = `<polygon points="-400,${yAt(-400)} 2400,${yAt(2400)} 2400,1500 -400,1500" fill="${shade(c, -.18)}"/><polygon points="-400,${yAt(-400)} 2400,${yAt(2400)} 2400,${yAt(2400) + 40} -400,${yAt(-400) + 40}" fill="${c}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -300; x < 2400; x += 120) for (let row = 0; row < 8; row++) { const yy = yAt(x) + 50 + row * 60; o += `<rect x="${x + (row % 2) * 60}" y="${yy}" width="110" height="52" fill="none" stroke="${shade(c, -.32)}" stroke-width="3"/>`; }
    for (let x = -300; x < 2400; x += 90) o += `<line x1="${x}" y1="${yAt(x)}" x2="${x + 20}" y2="${yAt(x + 20) + 36}" stroke="${shade(c, -.3)}" stroke-width="5"/>`; return o; }
  // rope_fray: close-up of a thick palm-fibre rope (centre), cut 0..1 (animProps: strands parting), snapped (two ends), knife (copper knife near it), bg
  function rope_fray(p, S) { const cut = p.cut || 0, sn = !!p.snapped, sh = p.tight ? Math.sin(S * 40) * 4 : 0; let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="${p.bg || '#d8b878'}"/>`;
    const half = (dir) => { const x0 = dir < 0 ? -1100 : (sn ? 140 : 0), x1 = dir < 0 ? (sn ? -140 : 0) : 1100; let q = `<rect x="${x0}" y="${-100 + sh}" width="${x1 - x0}" height="200" fill="#a8844a" stroke="${C.ink}" stroke-width="6"/>`; for (let x = x0; x < x1; x += 60) q += `<path d="M${x} ${-100 + sh} L${x + 60} ${100 + sh}" stroke="#7a5a2e" stroke-width="9"/>`; return q; };
    o += half(-1) + half(1);
    if (!sn) { const gw = 40 + 80 * cut; o += `<rect x="${-gw / 2}" y="${-104 + sh}" width="${gw}" height="${120 * cut}" fill="${p.bg || '#d8b878'}"/>`; for (let i = 0; i < 8; i++) if (i < cut * 8) o += `<path d="M${-gw / 2 + i * 6} ${-100 + 120 * cut + sh} q${-30 + i * 8} -40 ${-10 + i * 3} -80" stroke="#c9a36a" stroke-width="5" fill="none"/>`; }
    else for (const d of [-1, 1]) for (let i = -3; i <= 3; i++) o += `<path d="M${d * 140} ${i * 28} q${d * 40} ${i * 6} ${d * 70} ${i * 14}" stroke="#c9a36a" stroke-width="6" fill="none"/>`;
    if (p.knife) o += `<g transform="translate(-300 300) rotate(-20) scale(2.6)"><path d="M0 -10 L130 -4 Q150 0 130 6 L0 12 Z" fill="#b87333" stroke="${C.ink}" stroke-width="3"/><rect x="-70" y="-14" width="72" height="28" rx="8" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/>${[20, 50, 80].map(x => `<path d="M${x} -6 q10 -20 4 -34 M${x + 6} 8 q14 14 6 30" stroke="#c9a36a" stroke-width="2.5" fill="none"/>`).join('')}</g>`;
    return o; }
  // ===== Stories assets: 1889 flood (story 010, Johnstown Flood) =====
  // rain: full-frame falling rain streaks (overlay). count, seed, angle (deg, + = leaning right), opacity, color
  function rain(p, S) { const r = rng(p.seed || 21), a = (p.angle ?? 12) * Math.PI / 180, dx = Math.sin(a), dy = Math.cos(a), c = p.color || '#cfd8e0'; let o = `<g opacity="${p.opacity ?? .55}">`;
    for (let i = 0; i < (p.count || 140); i++) { const sp = 900 + r() * 600, L = 40 + r() * 50, x0 = r() * (W + 800) - 400, y0 = r() * (H + 200); const y = ((y0 + S * sp) % (H + 200)) - 100, x = x0 + (y + 100) * dx / dy; o += `<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${(x - L * dx).toFixed(1)}" y2="${(y - L * dy).toFixed(1)}" stroke="${c}" stroke-width="${2 + r() * 2}" stroke-linecap="round"/>`; }
    return o + '</g>'; }
  // earth_dam: earthen dam seen from downstream (origin = base centre on the valley floor). w, h, overflow 0..1 (water sheet over the crest), breach 0..1 (V cut with water bursting through), night, lake (colour)
  function earth_dam(p, S) { const w = p.w || 1500, h = p.h || 300, nt = c => _nt(c, p.night ? .45 : 0), lake = nt(p.lake || '#5f7a86'), br = p.breach || 0, ov = p.overflow || 0; let o = '';
    o += `<rect x="${-w / 2 - 600}" y="${-h - 70}" width="${w + 1200}" height="90" fill="${lake}"/>`;
    for (let i = 0; i < 8; i++) { const x = -w / 2 - 500 + ((i * 260 + S * 40) % (w + 1000)); o += `<line x1="${x}" y1="${-h - 40 + (i % 3) * 18}" x2="${x + 90}" y2="${-h - 40 + (i % 3) * 18}" stroke="#fff" stroke-width="3" opacity=".25"/>`; }
    const fc = nt('#8a7656'), rr = rng(5); o += `<polygon points="${-w / 2 - 260},0 ${w / 2 + 260},0 ${w / 2},${-h} ${-w / 2},${-h}" fill="${fc}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 1; i < 6; i++) { const y = -h + i * h / 6, k = (w / 2) + 260 * i / 6; o += `<line x1="${-k}" y1="${y}" x2="${k}" y2="${y}" stroke="${shade(fc, -.12)}" stroke-width="3"/>`; }
    for (let i = 0; i < 70; i++) { const yy = -h + 20 + rr() * (h - 30), k = (w / 2) + 260 * (yy + h) / h, xx = (rr() - .5) * 2 * k * .95; o += `<ellipse cx="${xx}" cy="${yy}" rx="${14 + rr() * 16}" ry="${9 + rr() * 8}" fill="${nt(['#9a948a', '#7d786e', '#aaa498'][i % 3])}" stroke="${C.ink}" stroke-width="2"/>`; }
    o += `<path d="M-40 0 Q-20 40 -60 120 L60 120 Q20 40 40 0 Z" fill="${nt('#6a7a86')}"/>`;
    o += `<rect x="${-w / 2}" y="${-h - 12}" width="${w}" height="16" fill="${nt('#8a7a55')}" stroke="${C.ink}" stroke-width="3"/>`;
    if (ov > 0) for (let i = 0; i < 26; i++) { const x = -w / 2 + 30 + i * (w - 60) / 25, ph = (S * 1.4 + i * .37) % 1; o += `<path d="M${x} ${-h} L${x + (x / w) * 120} 0" stroke="#b9cbd4" stroke-width="${6 * ov + 2}" opacity="${.35 + .4 * ov}"/><circle cx="${x + (x / w) * 120 * ph}" cy="${-h + h * ph}" r="${6 * ov + 2}" fill="#e6eef2" opacity="${.6 * ov}"/>`; }
    if (br > 0) { const bw = 120 + 520 * br, bd = h * Math.min(1, br * 1.3), mud = '#7d6a4c', yb = -h + bd;
      o += `<polygon points="${-bw / 2},${-h - 14} ${bw / 2},${-h - 14} ${bw * .3},${yb} ${-bw * .3},${yb}" fill="${shade(fc, -.35)}" stroke="${C.ink}" stroke-width="5"/>`;
      o += `<path d="M${-bw * .42} ${-h - 10} L${bw * .42} ${-h - 10} L${bw * .55} 30 L${-bw * .55} 30 Z" fill="${mud}" stroke="${C.ink}" stroke-width="4"/>`;
      for (let i = 0; i < 12; i++) { const k = (i + .5) / 12 - .5, ph = (S * 2.2 + i * .37) % 1; o += `<line x1="${k * bw * .84}" y1="${-h - 6}" x2="${k * bw * 1.1}" y2="30" stroke="#b9aa8a" stroke-width="5" stroke-dasharray="40 60" stroke-dashoffset="${-ph * 100}" opacity=".8"/>`; }
      for (let i = 0; i < 18; i++) { const ph = (S * 1.5 + i * .23) % 1, x = (i / 17 - .5) * bw * 1.6 * (1 + ph * .6), y = 10 - 90 * Math.sin(ph * Math.PI); o += `<circle cx="${x}" cy="${y}" r="${30 + 40 * ph}" fill="#ece6d8" opacity="${.9 - .6 * ph}"/>`; }
      for (let i = 0; i < 5; i++) o += `<ellipse cx="${(i - 2) * bw * .25}" cy="${-h - 40 - (i % 2) * 30}" rx="${bw * .3}" ry="40" fill="#d8d2c4" opacity=".35"/>`; }
    o += `<path d="M${-w / 2 - 900} 0 L${-w / 2 - 900} ${-h - 260} Q${-w / 2 - 300} ${-h - 200} ${-w / 2 - 60} ${-h - 30} L${-w / 2 + 40} 0 Z" fill="${nt('#4f6a3a')}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<path d="M${w / 2 + 900} 0 L${w / 2 + 900} ${-h - 300} Q${w / 2 + 300} ${-h - 230} ${w / 2 + 60} ${-h - 30} L${w / 2 - 40} 0 Z" fill="${nt('#4a6236')}" stroke="${C.ink}" stroke-width="4"/>`;
    return o; }
  // flood_wall: full-frame rolling wall of brown water full of wreckage. front (x of the leading edge, animProps), dir 1 = moving right (water on the left), top (crest y), ground (y), mist:false
  function flood_wall(p, S) { const f = p.front ?? 1100, d = p.dir ?? 1, top = p.top ?? 330, gy = p.ground ?? 980, r = rng(p.seed || 4); let o = '';
    const X = x => d > 0 ? x : W - x; // mirror helper
    const back = -400, ff = d > 0 ? f : W - f;
    let path = `M${X(back)} ${gy + 200} L${X(back)} ${top + 40}`; for (let x = back; x < ff - 160; x += 80) path += ` L${X(x + 80)} ${top + 30 + Math.sin(S * 3 + x * .02) * 18}`;
    path += ` Q${X(ff + 40)} ${top - 30} ${X(ff + 80)} ${top + 110} Q${X(ff + 140)} ${top + 260} ${X(ff + 20)} ${gy - 120} L${X(ff + 120)} ${gy + 200} Z`;
    if (p.mist !== false) for (let i = 0; i < 9; i++) { const x = back + (ff - back) * i / 8 + Math.sin(S + i) * 30; o += `<ellipse cx="${X(x)}" cy="${top - 40 - (i % 3) * 30}" rx="${200 + (i % 4) * 40}" ry="${70 + (i % 3) * 20}" fill="#8a8478" opacity=".55"/>`; }
    o += `<path d="${path}" fill="#5a4a34" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 10; i++) { const y = top + 70 + i * (gy - top) / 10; o += `<path d="M${X(back)} ${y} Q${X(ff * .5)} ${y - 30 + Math.sin(S * 2 + i) * 20} ${X(ff - 20)} ${y + 10}" stroke="#7a6648" stroke-width="6" fill="none" opacity=".7"/>`; }
    for (let i = 0; i < 16; i++) { const x = back + 100 + r() * (ff - back - 140), y = top + 60 + r() * (gy - top - 100), k = r(), rot = (r() - .5) * 80 + Math.sin(S * 2 + i) * 15; let s = '';
      if (k < .4) s = `<rect x="-110" y="-14" width="220" height="28" rx="12" fill="#6b4a30" stroke="${C.ink}" stroke-width="3"/>`;
      else if (k < .65) s = `<polygon points="-110,30 0,-60 110,30" fill="#7a3a32" stroke="${C.ink}" stroke-width="4"/>`;
      else if (k < .8) s = `<rect x="-90" y="-50" width="180" height="100" fill="#a58a62" stroke="${C.ink}" stroke-width="4"/><rect x="-60" y="-30" width="40" height="36" fill="#2a2a30"/>`;
      else s = `<rect x="-120" y="-40" width="240" height="70" fill="#3a3a40" stroke="${C.ink}" stroke-width="4"/><circle cx="-70" cy="40" r="22" fill="#2a2a30"/><circle cx="70" cy="40" r="22" fill="#2a2a30"/>`;
      o += g(`translate(${X(x)} ${y}) rotate(${rot})`, s); }
    for (let i = 0; i < 16; i++) { const y = top + 50 + i * (gy - top - 60) / 15 + Math.sin(i * 3.1) * 14, ph = Math.sin(S * 5 + i * 1.7), rx = 34 + 36 * Math.abs(Math.sin(i * 2.3)); o += `<ellipse cx="${X(ff + 50 - Math.abs(Math.sin(i * .7)) * 80 + Math.cos(i * 1.9) * 30)}" cy="${y}" rx="${rx + 14 * ph}" ry="${16 + 14 * Math.abs(Math.cos(i * 1.3))}" fill="${i % 3 ? '#e4ddcc' : '#cfc4ac'}" opacity=".85"/>`; }
    return o; }
  // flood_water: full-frame brown flood surface with floating wreckage. top (y), count, seed, fire 0..1 (burning wreckage), wire (barbed wire tangles), night, color
  function flood_water(p, S) { const top = p.top ?? 760, r = rng(p.seed || 9), c = p.color || (p.night ? '#3a3024' : '#6a573c'); let o = `<rect x="-400" y="${top}" width="${W + 800}" height="${H - top + 400}" fill="${c}"/>`;
    for (let i = 0; i < 12; i++) { const y = top + 12 + i * (H - top) / 12, off = (S * 60 + i * 140) % 300; o += `<path d="M${-300 + off} ${y} ${Array.from({ length: 10 }, () => 'q70 -8 140 0 t140 0').join(' ')}" stroke="${shade(c, .18)}" stroke-width="3" fill="none" opacity=".5"/>`; }
    for (let i = 0; i < (p.count ?? 18); i++) { const x = r() * (W + 200) - 100, y = top + 20 + r() * (H - top), s = .45 + (y - top) / (H - top) * .8, b = Math.sin(S * 1.4 + i) * 5, k = r(), rot = (r() - .5) * 40; let q = '';
      if (k < .35) q = `<rect x="-120" y="-14" width="240" height="26" rx="12" fill="#6b4a30" stroke="${C.ink}" stroke-width="3"/>`;
      else if (k < .55) q = `<polygon points="-130,10 0,-70 130,10" fill="#6a3a30" stroke="${C.ink}" stroke-width="4"/><line x1="-90" y1="-15" x2="90" y2="-15" stroke="#4a2a22" stroke-width="3"/>`;
      else if (k < .7) q = `<rect x="-36" y="-46" width="72" height="80" rx="18" fill="#8a6a45" stroke="${C.ink}" stroke-width="3"/><line x1="-36" y1="-20" x2="36" y2="-20" stroke="${C.ink}" stroke-width="3"/>`;
      else if (k < .85) q = `<circle r="54" fill="none" stroke="#5b4433" stroke-width="12"/>${[0, 60, 120].map(a => `<line x1="${Math.cos(a * Math.PI / 180) * -50}" y1="${Math.sin(a * Math.PI / 180) * -50}" x2="${Math.cos(a * Math.PI / 180) * 50}" y2="${Math.sin(a * Math.PI / 180) * 50}" stroke="#5b4433" stroke-width="6"/>`).join('')}`;
      else q = `<path d="M-80 0 L-40 -50 M-80 0 L80 0 L60 -40" stroke="#8a6a45" stroke-width="12" fill="none" stroke-linecap="round"/>`;
      o += g(`translate(${x} ${y + b}) scale(${s}) rotate(${rot})`, q);
      if (p.fire && r() < p.fire) o += g(`translate(${x} ${y + b - 10 * s})`, _flames(200 * s, 170 * s * (0.7 + .3 * Math.sin(S * 3 + i)), S, i + 5, 4)); }
    if (p.wire) { for (let i = 0; i < 5; i++) { const y = top + 60 + i * (H - top) / 5; let d = `M-200 ${y}`; for (let x = -200; x < W + 200; x += 60) d += ` q30 ${(i % 2 ? -1 : 1) * 30} 60 0`; o += `<path d="${d}" stroke="#4a4a50" stroke-width="4" fill="none"/>`; for (let x = -160; x < W + 200; x += 90) o += `<path d="M${x} ${y - 10} l14 20 M${x + 14} ${y - 10} l-14 20" stroke="#4a4a50" stroke-width="3"/>`; } }
    return o; }
  // stone_bridge: the seven-arch stone railroad bridge (origin = water line at the centre). w, h, arches, pile 0..1 (wreckage jammed against it), burning 0..1, night
  function stone_bridge(p, S) { const w = p.w || 1700, h = p.h || 300, n = p.arches || 7, sc = _nt('#a2968a', p.night ? .45 : 0), aw = w / n; let o = '';
    o += `<rect x="${-w / 2 - 30}" y="${-h}" width="${w + 60}" height="${h}" fill="${sc}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < n; i++) { const cx = -w / 2 + aw * (i + .5); o += `<path d="M${cx - aw * .36} 0 L${cx - aw * .36} ${-h * .4} A${aw * .36} ${aw * .36} 0 0 1 ${cx + aw * .36} ${-h * .4} L${cx + aw * .36} 0 Z" fill="${_nt('#2a2a2e', p.night ? .3 : 0)}" stroke="${C.ink}" stroke-width="4"/>`; }
    for (let y = -h + 40; y < -10; y += 40) for (let x = -w / 2 + ((y / 40) % 2 ? 0 : 50); x < w / 2; x += 100) o += `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 40}" stroke="${shade(sc, -.18)}" stroke-width="2"/>`;
    o += `<rect x="${-w / 2 - 50}" y="${-h - 24}" width="${w + 100}" height="26" fill="${shade(sc, -.12)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -w / 2 - 40; x < w / 2 + 40; x += 36) o += `<rect x="${x}" y="${-h - 36}" width="24" height="12" fill="#4a3a2c"/>`;
    o += `<line x1="${-w / 2 - 50}" y1="${-h - 38}" x2="${w / 2 + 50}" y2="${-h - 38}" stroke="#5a5a60" stroke-width="6"/>`;
    const pl = p.pile || 0;
    if (pl > 0) { const r = rng(p.seed || 77), ph = h * (.35 + .75 * pl); let d = `M${-w / 2 - 300} 40`; for (let x = -w / 2 - 300; x <= w / 2 + 300; x += 70) d += ` L${x} ${-ph * (.7 + .3 * r()) * (1 - Math.pow(Math.abs(x) / (w / 2 + 300), 3) * .5)}`; d += ` L${w / 2 + 300} 40 Z`;
      o += `<path d="${d}" fill="${_nt('#5a4632', p.night ? .4 : 0)}" stroke="${C.ink}" stroke-width="5"/>`;
      for (let i = 0; i < 40 * pl; i++) { const x = (r() - .5) * (w + 400), y = -r() * ph * .85, rot = (r() - .5) * 120, k = r(); o += k < .6 ? `<rect x="${x - 70}" y="${y - 9}" width="140" height="18" rx="6" fill="${['#7a5a3a', '#6b4a30', '#8a6a45'][i % 3]}" stroke="${C.ink}" stroke-width="2" transform="rotate(${rot} ${x} ${y})"/>` : (k < .8 ? `<polygon points="${x - 60},${y + 20} ${x},${y - 30} ${x + 60},${y + 20}" fill="#6a3a30" stroke="${C.ink}" stroke-width="3" transform="rotate(${rot * .3} ${x} ${y})"/>` : `<rect x="${x - 40}" y="${y - 30}" width="80" height="60" fill="#a58a62" stroke="${C.ink}" stroke-width="3" transform="rotate(${rot * .4} ${x} ${y})"/>`); }
      if (p.burning) { const b = p.burning; for (let i = 0; i < 7; i++) { const x = -w / 2 - 150 + i * (w + 300) / 6; o += g(`translate(${x} ${-ph * .6})`, _flames(300, 260 * b * (.7 + .3 * Math.sin(i * 2)), S, i + 31, 5)); }
        for (let i = 0; i < 4; i++) o += g(`translate(${-w / 3 + i * w / 4.5} ${-ph - 120}) scale(1.3)`, smoke({}, S + i * 1.7)); } }
    return o; }
  // roof_raft: the top of a house floating on the flood (origin = waterline centre). w, color, tilt (deg), chimney:true
  function roof_raft(p, S) { const w = p.w || 520, c = p.color || '#6a3a30', b = Math.sin(S * 1.3) * 3; let o = '';
    if (p.chimney !== false) o += `<rect x="${w * .18}" y="${-w * .42}" width="44" height="${w * .22}" fill="#8a4a3c" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${-w / 2},10 0,${-w * .38} ${w / 2},10" fill="${c}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 1; i < 5; i++) { const y = -w * .38 + i * (w * .38 + 10) / 5, k = (y + w * .38) / (w * .38 + 10) * w / 2; o += `<line x1="${-k}" y1="${y}" x2="${k}" y2="${y}" stroke="${shade(c, -.22)}" stroke-width="3"/>`; }
    o += `<rect x="${-w / 2 - 10}" y="0" width="${w + 20}" height="30" fill="#5a4a34" opacity=".9"/>`;
    return g(`rotate(${(p.tilt || 0) + b})`, o); }
  // locomotive: 1880s steam locomotive (feet at rail y=0, ~760 wide, faces right). moving (wheels turn, smoke), whistle (steam blast + sound rings), color, facing
  function locomotive(p, S) { const c = p.color || '#2f3a44', sp = p.moving ? S * 5 : 0; let o = '';
    const wheel = (x, r) => g(`translate(${x} ${-r}) rotate(${sp * 57})`, `<circle r="${r}" fill="#a52a2a" stroke="${C.ink}" stroke-width="5"/>${[0, 45, 90, 135].map(a => `<line x1="${Math.cos(a * Math.PI / 180) * -r}" y1="${Math.sin(a * Math.PI / 180) * -r}" x2="${Math.cos(a * Math.PI / 180) * r}" y2="${Math.sin(a * Math.PI / 180) * r}" stroke="${C.ink}" stroke-width="4"/>`).join('')}<circle r="10" fill="#c9a03a"/>`);
    if (p.moving || p.smoke) o += g('translate(230 -470)', smoke({}, S));
    o += `<rect x="-380" y="-110" width="700" height="40" fill="#3a3a40" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-120" y="-280" width="400" height="170" rx="70" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="40" y="-300" width="44" height="30" rx="10" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M200 -280 L196 -380 L170 -420 L290 -420 L264 -380 L260 -280 Z" fill="#3a3a40" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-360" y="-380" width="240" height="270" fill="#7a2f2f" stroke="${C.ink}" stroke-width="5"/><rect x="-380" y="-400" width="280" height="30" fill="#3a3a40" stroke="${C.ink}" stroke-width="4"/><rect x="-330" y="-350" width="80" height="80" fill="#f3d27a" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="290" y="-250" width="50" height="50" fill="#f3d27a" stroke="${C.ink}" stroke-width="4"/><path d="M320 -70 L420 -10 L320 -10 Z" fill="#7a2f2f" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-60" y="-330" width="14" height="50" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/>`;
    o += wheel(-260, 84) + wheel(-80, 84) + wheel(150, 50) + wheel(260, 50) + `<line x1="-260" y1="-84" x2="-80" y2="-84" stroke="#888" stroke-width="10"/>`;
    if (p.whistle) { for (let i = 0; i < 5; i++) { const ph = (S * 1.6 + i / 5) % 1; o += `<ellipse cx="${-53 - ph * 90}" cy="${-350 - ph * 200}" rx="${24 + ph * 70}" ry="${18 + ph * 50}" fill="#f4f1ea" opacity="${.9 - .8 * ph}"/>`; }
      for (let i = 0; i < 3; i++) { const ph = (S * 1.2 + i / 3) % 1; o += `<path d="M${30 + ph * 220} ${-470 - ph * 60} q60 ${80 + ph * 40} 0 ${180 + ph * 60}" stroke="#f5c842" stroke-width="8" fill="none" opacity="${1 - ph}"/>`; } }
    return p.facing === 'left' ? g('scale(-1 1)', o) : o; }
  // telegraph_in: full-frame 1889 telegraph office: desk with key + sounder, message slips, wall clock (hour, minute), rainy window (windowX), water 0..1 on the floor, dark
  function telegraph_in(p, S) { const d = p.dark || 0, wall = _nt('#8a7a5e', d), wx = p.windowX ?? 1380; let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -380; x < W + 400; x += 90) o += `<rect x="${x}" y="-300" width="44" height="${H + 600}" fill="${shade(wall, .05)}"/>`;
    o += `<rect x="-400" y="640" width="${W + 800}" height="30" fill="${_nt('#5b4433', d)}"/><rect x="-400" y="670" width="${W + 800}" height="${H}" fill="${_nt('#6b5038', d)}"/>`;
    o += `<rect x="${wx - 200}" y="130" width="400" height="380" fill="${_nt('#5d6c78', d)}" stroke="${C.ink}" stroke-width="6"/>` + g(`translate(0 0)`, `<clipPath id="tgw"><rect x="${wx - 194}" y="136" width="388" height="368"/></clipPath>`) + `<g clip-path="url(#tgw)">${rain({ count: 40, seed: 3, angle: 15, opacity: .7 }, S)}</g><path d="M${wx} 130 V510 M${wx - 200} 320 H${wx + 200}" stroke="${_nt('#5b4433', d)}" stroke-width="12"/>`;
    const hr = (p.hour ?? 3) % 12 + (p.minute || 0) / 60, mn = p.minute || 0; o += `<circle cx="420" cy="230" r="110" fill="#efe9dc" stroke="${_nt('#5b4433', d)}" stroke-width="16"/>${Array.from({ length: 12 }, (_, i) => `<line x1="${420 + Math.sin(i * Math.PI / 6) * 84}" y1="${230 - Math.cos(i * Math.PI / 6) * 84}" x2="${420 + Math.sin(i * Math.PI / 6) * 96}" y2="${230 - Math.cos(i * Math.PI / 6) * 96}" stroke="${C.ink}" stroke-width="5"/>`).join('')}<line x1="420" y1="230" x2="${420 + Math.sin(hr * Math.PI / 6) * 55}" y2="${230 - Math.cos(hr * Math.PI / 6) * 55}" stroke="${C.ink}" stroke-width="10" stroke-linecap="round"/><line x1="420" y1="230" x2="${420 + Math.sin(mn * Math.PI / 30) * 82}" y2="${230 - Math.cos(mn * Math.PI / 30) * 82}" stroke="${C.ink}" stroke-width="6" stroke-linecap="round"/>`;
    o += `<rect x="300" y="760" width="1300" height="40" fill="${_nt('#7a5a3a', d)}" stroke="${C.ink}" stroke-width="5"/><rect x="340" y="800" width="40" height="300" fill="${_nt('#5b4433', d)}"/><rect x="1520" y="800" width="40" height="300" fill="${_nt('#5b4433', d)}"/>`;
    const tap = Math.sin(S * 22) > .3 ? 8 : 0; o += `<rect x="700" y="730" width="200" height="30" fill="#3a3a40" stroke="${C.ink}" stroke-width="3"/><rect x="720" y="${704 + tap}" width="150" height="14" rx="6" fill="#c9a03a" stroke="${C.ink}" stroke-width="3" transform="rotate(-4 800 712)"/><circle cx="880" cy="${700 + tap}" r="16" fill="#2a2a30" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="980" y="640" width="160" height="120" fill="#c9a03a" stroke="${C.ink}" stroke-width="4"/><rect x="1000" y="610" width="120" height="30" fill="#3a3a40" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="1210" y="720" width="160" height="40" fill="#efe9dc" stroke="${C.ink}" stroke-width="3" transform="rotate(6 1290 740)"/><rect x="1240" y="708" width="160" height="40" fill="#f4efe2" stroke="${C.ink}" stroke-width="3" transform="rotate(-5 1320 728)"/>`;
    if (p.water) { const wy = 1100 - 300 * p.water; o += `<rect x="-400" y="${wy}" width="${W + 800}" height="600" fill="#6a573c" opacity=".92"/>`; for (let i = 0; i < 4; i++) o += `<path d="M${-300 + (S * 50 + i * 200) % 300} ${wy + 10 + i * 18} ${Array.from({ length: 10 }, () => 'q70 -8 140 0 t140 0').join(' ')}" stroke="#8a7656" stroke-width="3" fill="none"/>`; }
    return o; }
  // valley_map: map of the Conemaugh valley, lake to Johnstown (centre 960,544). flood 0..1 (animProps: brown water runs down the river), labels:true, pin ('lake'|'town'|'bridge'), miles:true
  function valley_map(p) { const f = p.flood || 0; let o = `<rect x="-780" y="-450" width="1560" height="900" rx="18" fill="#efe2b8" stroke="${C.ink}" stroke-width="6"/>`;
    o += `<path d="M-700 -380 Q-500 -300 -560 -100 T-600 300" stroke="#c9b88e" stroke-width="80" fill="none" opacity=".6"/><path d="M700 300 Q500 200 620 -100 T540 -400" stroke="#c9b88e" stroke-width="80" fill="none" opacity=".6"/>`;
    o += `<ellipse cx="560" cy="-250" rx="150" ry="90" fill="#7fa6bd" stroke="${C.ink}" stroke-width="5"/><rect x="420" y="-200" width="30" height="80" fill="#6f7a45" stroke="${C.ink}" stroke-width="3" transform="rotate(30 435 -160)"/>`;
    const river = 'M420 -150 C300 -80 330 40 180 60 S-20 -30 -120 60 S-240 220 -380 200 S-520 260 -560 330';
    o += `<path d="${river}" stroke="#7fa6bd" stroke-width="26" fill="none"/>`;
    if (f > 0) o += `<path d="${river}" pathLength="1" stroke="#7a5a34" stroke-width="40" fill="none" stroke-dasharray="${f} 2" stroke-linecap="round"/>`;
    const towns = [['SOUTH FORK', 300, -60, 0], ['MINERAL POINT', 150, 120, 0], ['EAST CONEMAUGH', -150, 120, 0], ['WOODVALE', -300, 300, 0], ['JOHNSTOWN', -470, 380, 1]];
    if (p.labels !== false) { o += `<text x="390" y="-280" font-family="Anton" font-size="40" fill="#2f4f6a" text-anchor="end">LAKE CONEMAUGH</text><text x="350" y="-150" font-family="Anton" font-size="30" fill="#3a2a1c" text-anchor="end">DAM</text>`;
      for (const [t, x, y, big] of towns) o += `<circle cx="${x}" cy="${y - (big ? 74 : 50)}" r="${big ? 18 : 12}" fill="#3a2a1c"/><text x="${x}" y="${y}" font-family="Anton" font-size="${big ? 56 : 34}" fill="#3a2a1c" text-anchor="middle">${t}</text>`; }
    if (p.bridge) o += `<rect x="-610" y="300" width="80" height="22" fill="#8a8a86" stroke="${C.ink}" stroke-width="3"/><text x="-570" y="290" font-family="Anton" font-size="28" fill="#3a2a1c" text-anchor="middle">STONE BRIDGE</text>`;
    if (p.miles) o += `<text x="-120" y="-260" font-family="Anton" font-size="70" fill="#a52a2a" text-anchor="middle">14 MILES</text>`;
    const pins = { lake: [560, -250], town: [-470, 330], bridge: [-570, 311] }; if (p.pin && pins[p.pin]) { const [x, y] = pins[p.pin]; o += `<path d="M${x} ${y} l-26 -60 a32 32 0 1 1 52 0 Z" fill="#a52a2a" stroke="${C.ink}" stroke-width="4"/><circle cx="${x}" cy="${y - 80}" r="11" fill="#efe2b8"/>`; }
    return o; }
  // parlor_in: full-frame 1880s parlor. water 0..1 (brown flood rising, animProps), dark, windowX, rain:true (in the window), stairs:true, attic (sloped rafters instead: the attic room)
  function parlor_in(p, S) { const d = p.dark || 0, wx = p.windowX ?? 1020; let o = '';
    if (p.attic) { const wood = _nt('#8a6446', d); o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${_nt('#5a4334', d)}"/>`; for (let x = -380; x < W + 400; x += 70) o += `<rect x="${x}" y="-300" width="34" height="1400" fill="${shade(_nt('#5a4334', d), -.07)}"/>`;
      o += `<polygon points="-400,-300 -400,620 660,-300" fill="${shade(wood, -.2)}"/><polygon points="${W + 400},-300 ${W + 400},620 ${W - 660},-300" fill="${shade(wood, -.2)}"/>`; for (let i = 0; i < 5; i++) o += `<path d="M${-360 + i * 200} 760 L${-60 + i * 200} -300" stroke="${wood}" stroke-width="30"/><path d="M${W + 360 - i * 200} 760 L${W + 60 - i * 200} -300" stroke="${wood}" stroke-width="30"/>`;
      o += `<rect x="760" y="140" width="400" height="160" fill="${_nt('#5d6c78', d)}" stroke="${C.ink}" stroke-width="6"/><clipPath id="atw"><rect x="766" y="146" width="388" height="148"/></clipPath><g clip-path="url(#atw)">${rain({ count: 20, seed: 8, angle: 15, opacity: .7 }, S)}</g><path d="M960 140 V300" stroke="${wood}" stroke-width="10"/>`;
      o += `<rect x="-400" y="760" width="${W + 800}" height="${H}" fill="${_nt('#6b5038', d)}"/>`; for (let x = -400; x < W + 400; x += 120) o += `<line x1="${x}" y1="760" x2="${x}" y2="${H + 300}" stroke="${shade(_nt('#6b5038', d), -.2)}" stroke-width="3"/>`;
      o += `<rect x="1380" y="640" width="200" height="120" fill="${_nt('#7a5a3a', d)}" stroke="${C.ink}" stroke-width="4"/><rect x="240" y="680" width="240" height="80" fill="${_nt('#8a6a45', d)}" stroke="${C.ink}" stroke-width="4"/>`; }
    else { const wall = _nt('#7a5e6a', d); o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
      for (let x = -380; x < W + 400; x += 80) for (let y = -260; y < 560; y += 80) o += `<circle cx="${x + (y / 80 % 2 ? 40 : 0)}" cy="${y}" r="7" fill="${shade(wall, .1)}"/>`;
      o += `<rect x="-400" y="560" width="${W + 800}" height="220" fill="${_nt('#5b4433', d)}"/><rect x="-400" y="560" width="${W + 800}" height="16" fill="${_nt('#3e2e22', d)}"/><rect x="-400" y="780" width="${W + 800}" height="${H}" fill="${_nt('#6b5038', d)}"/>`;
      o += `<rect x="${wx - 170}" y="160" width="340" height="420" fill="${_nt('#5d6c78', d)}" stroke="${C.ink}" stroke-width="6"/><clipPath id="pw"><rect x="${wx - 164}" y="166" width="328" height="408"/></clipPath><g clip-path="url(#pw)">${p.rain !== false ? rain({ count: 35, seed: 5, angle: 15, opacity: .7 }, S) : ''}</g><path d="M${wx} 160 V580 M${wx - 170} 370 H${wx + 170}" stroke="${_nt('#efe9dc', d)}" stroke-width="10"/><rect x="${wx - 220}" y="140" width="60" height="470" fill="${_nt('#7a2f2f', d)}"/><rect x="${wx + 160}" y="140" width="60" height="470" fill="${_nt('#7a2f2f', d)}"/>`;
      o += `<rect x="300" y="220" width="200" height="240" fill="${_nt('#c9a03a', d)}" stroke="${C.ink}" stroke-width="5"/><rect x="320" y="240" width="160" height="200" fill="${_nt('#9aa6a0', d)}"/><circle cx="400" cy="320" r="40" fill="${_nt('#5a4a3a', d)}"/><rect x="360" y="360" width="80" height="80" rx="30" fill="${_nt('#3a3a40', d)}"/>`;
      if (p.stairs !== false) { for (let i = 0; i < 9; i++) o += `<rect x="${1660 + i * 0}" y="${780 - (i + 1) * 70}" width="${300}" height="70" fill="${_nt('#6b5038', d)}" stroke="${C.ink}" stroke-width="3" transform="translate(${-i * 40} 0)"/>`; o += `<line x1="1640" y1="740" x2="1300" y2="100" stroke="${_nt('#3e2e22', d)}" stroke-width="14"/>`; }
      o += `<rect x="640" y="680" width="260" height="20" fill="${_nt('#5b4433', d)}" stroke="${C.ink}" stroke-width="3"/><rect x="660" y="700" width="16" height="90" fill="${_nt('#5b4433', d)}"/><rect x="864" y="700" width="16" height="90" fill="${_nt('#5b4433', d)}"/><path d="M750 680 L740 620 L790 620 L780 680 Z" fill="#fbe6a0" stroke="${C.ink}" stroke-width="3"/><circle cx="765" cy="640" r="${d ? 70 : 0}" fill="#fbe6a0" opacity=".2"/>`; }
    if (p.water) { const wy = 1120 - 620 * p.water; o += `<rect x="-400" y="${wy}" width="${W + 800}" height="900" fill="#6a573c" opacity=".93"/>`; for (let i = 0; i < 5; i++) o += `<path d="M${-300 + (S * 50 + i * 200) % 300} ${wy + 10 + i * 22} ${Array.from({ length: 10 }, () => 'q70 -8 140 0 t140 0').join(' ')}" stroke="#8a7656" stroke-width="3" fill="none"/>`;
      o += g(`translate(560 ${wy + 6}) rotate(${Math.sin(S * 1.3) * 8})`, `<path d="M-70 0 L70 0 L90 -40 M-50 0 L-80 -70" stroke="#5b4433" stroke-width="12" fill="none" stroke-linecap="round"/>`); }
    return o; }
  // barbed_wire: full-frame close-up tangle of barbed wire across the picture (overlay). cy (centre y), seed, rust
  function barbed_wire(p, S) { const r = rng(p.seed || 3), y0 = p.cy ?? 600, c = p.rust ? '#7a4a2a' : '#5a5a62'; let o = '';
    for (let k = 0; k < 4; k++) { let d = `M-300 ${y0 + (r() - .5) * 300}`, pts = []; for (let x = -300; x < W + 300; x += 120) { const y = y0 + (r() - .5) * 380; d += ` Q${x + 60} ${y + (r() - .5) * 200} ${x + 120} ${y}`; pts.push([x + 120, y]); }
      o += `<path d="${d}" stroke="${C.ink}" stroke-width="16" fill="none"/><path d="${d}" stroke="${c}" stroke-width="9" fill="none"/>`;
      for (const [x, y] of pts) o += `<path d="M${x - 22} ${y - 22} L${x + 22} ${y + 22} M${x + 22} ${y - 22} L${x - 22} ${y + 22}" stroke="${C.ink}" stroke-width="10"/><path d="M${x - 20} ${y - 20} L${x + 20} ${y + 20} M${x + 20} ${y - 20} L${x - 20} ${y + 20}" stroke="${c}" stroke-width="5"/>`; }
    return o; }
  // ===== story 011 (The Neighbor: the man in the truck) =====
  // truck_cab: full-frame close-up of a pickup's front, seen from the street at night. driver = person props (or null = empty), asleep,
  // thermos, notebook (driver writes), lamp (little flashlight on the notebook), doorOpen (driver door hangs open, cab empty), color, night, glare
  function truck_cab(p, S) { const c = _nt(p.color || '#4f6b45', p.night === false ? 0 : .35), id = uid('tc'); let o = '';
    o += `<path d="M330 1200 V560 Q330 520 380 516 L460 512 L560 250 Q572 226 600 224 H1320 Q1348 226 1360 250 L1460 512 L1540 516 Q1590 520 1590 560 V1200 Z" fill="${c}" stroke="${C.ink}" stroke-width="7"/>`;
    o += `<defs><clipPath id="${id}"><path d="M500 500 L600 262 H1320 L1420 500 Z"/></clipPath></defs><path d="M500 500 L600 262 H1320 L1420 500 Z" fill="${p.night === false ? '#7f9fb4' : '#121a28'}"/>`;
    o += `<g clip-path="url(#${id})">`;
    if (p.driver) { const d = Object.assign({ pose: p.notebook ? 'hold' : 'stand' }, p.driver, p.asleep ? { eyesClosed: true } : {}); o += g(`translate(${p.driverX ?? 1060} ${960 + (p.asleep ? 18 : 0)}) scale(2.1) rotate(${p.asleep ? -8 : 0})`, person(d, S)); }
    o += `<rect x="560" y="330" width="800" height="200" fill="#0d1018" opacity=".0"/><path d="M500 500 H1420 L1420 520 H500 Z" fill="#2a2d34"/>`;
    o += `<rect x="1180" y="300" width="70" height="50" rx="6" fill="#1d1f24"/>`; // mirror
    if (p.lamp) o += `<circle cx="${(p.driverX ?? 1060) + 150}" cy="490" r="70" fill="#fff2b0" opacity="${.35 + .05 * Math.sin(S * 7)}"/><circle cx="${(p.driverX ?? 1060) + 150}" cy="490" r="22" fill="#fff8d8"/>`;
    if (p.thermos) o += `<g transform="translate(700 500)"><rect x="-26" y="-120" width="52" height="120" rx="12" fill="#a5423a" stroke="${C.ink}" stroke-width="4"/><rect x="-30" y="-134" width="60" height="24" rx="6" fill="#33363c" stroke="${C.ink}" stroke-width="3"/>${[0, 1, 2].map(i => `<path d="M${-10 + i * 10} -150 q-14 -30 0 -60 t0 -60" stroke="#e8edf2" stroke-width="5" fill="none" opacity="${.35 * (.6 + .4 * Math.sin(S * 3 + i))}"/>`).join('')}</g>`;
    if (p.doorOpen) o += `<rect x="1380" y="360" width="40" height="140" fill="#3a2e22" opacity=".5"/>`;
    o += `</g>`;
    // glare on the glass
    if (p.glare !== false) o += `<path d="M640 270 L560 470 L600 470 L690 270 Z M760 270 L690 440 L710 440 L790 270 Z" fill="#ffffff" opacity="${p.night === false ? .25 : .08}"/>`;
    o += `<path d="M500 500 L600 262 H1320 L1420 500 Z" fill="none" stroke="${C.ink}" stroke-width="7"/>`;
    // hood, grille, lights
    o += `<path d="M380 540 H1540 L1590 640 H330 Z" fill="${shade(c, .08)}" stroke="${C.ink}" stroke-width="6"/><rect x="330" y="640" width="1260" height="600" fill="${shade(c, -.06)}" stroke="${C.ink}" stroke-width="6"/>`;
    o += `<rect x="700" y="690" width="520" height="190" rx="14" fill="#2a2d34" stroke="${C.ink}" stroke-width="5"/>`; for (let i = 0; i < 6; i++) o += `<line x1="720" y1="${716 + i * 28}" x2="1200" y2="${716 + i * 28}" stroke="#4a4e56" stroke-width="8"/>`;
    for (const x of [470, 1450]) o += `<circle cx="${x}" cy="760" r="78" fill="#d8dcde" stroke="${C.ink}" stroke-width="6"/><circle cx="${x}" cy="760" r="54" fill="${p.lights ? '#fff4c4' : '#9aa0aa'}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="300" y="930" width="1320" height="70" rx="20" fill="#b9bcc2" stroke="${C.ink}" stroke-width="6"/><rect x="860" y="944" width="200" height="44" fill="#f4f0e6" stroke="${C.ink}" stroke-width="3"/><text x="960" y="980" font-family="Anton" font-size="34" fill="${C.ink}" text-anchor="middle">${esc(p.plate || 'GUS 17')}</text>`;
    o += `<rect x="250" y="440" width="90" height="70" rx="10" fill="#2a2d34" stroke="${C.ink}" stroke-width="4"/><rect x="1580" y="440" width="90" height="70" rx="10" fill="#2a2d34" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.doorOpen) o += `<path d="M1590 530 L1780 470 L1800 1100 L1590 1180 Z" fill="${shade(c, -.15)}" stroke="${C.ink}" stroke-width="6"/><path d="M1610 560 L1760 512 L1770 760 L1610 800 Z" fill="#121a28" stroke="${C.ink}" stroke-width="4"/>`;
    return o; }
  // pond: full frame. Fenced pond at night/day: top (far bank y), night, gate 0..1 (open, animProps), sign:false, fence:false, fenceY, moon reflection (moonX)
  function pond(p, S) { const n = p.night !== false, top = p.top ?? 520, fy = p.fenceY ?? 960, r = rng(p.seed || 9); let o = '';
    // far bank: trees
    o += `<rect x="-400" y="${top - 30}" width="${W + 800}" height="60" fill="${_nt('#4d6640', n ? .6 : 0)}"/>`; for (let i = 0; i < 16; i++) { const x = -300 + i * 160 + r() * 60, h = 120 + r() * 140; o += `<ellipse cx="${x}" cy="${top - h / 2}" rx="${70 + r() * 30}" ry="${h / 2 + 20}" fill="${_nt(shade('#3f5a36', (r() - .5) * .2), n ? .65 : 0)}" stroke="${C.ink}" stroke-width="3"/>`; }
    // water
    const wc = n ? '#16223a' : '#5f8aa0'; o += `<rect x="-400" y="${top}" width="${W + 800}" height="${fy - top + 200}" fill="${wc}"/>`;
    for (let i = 0; i < 14; i++) { const y = top + 30 + i * 26, x = (r() * W + S * 20 * (i % 2 ? 1 : -1)) % (W + 200) - 100; o += `<path d="M${x} ${y} h${80 + r() * 120}" stroke="${shade(wc, .18)}" stroke-width="4" stroke-linecap="round"/>`; }
    if (n) { const mx = p.moonX ?? 640; for (let i = 0; i < 6; i++) o += `<rect x="${mx - 60 + Math.sin(S * 2 + i) * 14}" y="${top + 24 + i * 34}" width="${120 - i * 12}" height="8" rx="4" fill="#f4ecc8" opacity=".45"/>`; }
    // near bank
    o += `<path d="M-400 ${fy - 70} Q400 ${fy - 110} 960 ${fy - 80} T${W + 400} ${fy - 70} V${H + 400} H-400 Z" fill="${_nt('#6f8a50', n ? .55 : 0)}"/>`;
    for (let i = 0; i < 26; i++) { const x = -200 + i * 90 + r() * 40, h = 60 + r() * 70; o += `<path d="M${x} ${fy - 70} q-8 ${-h / 2} ${-4} ${-h} M${x + 10} ${fy - 70} q10 ${-h / 2} 14 ${-h * .8}" stroke="${_nt('#5a7a3a', n ? .55 : 0)}" stroke-width="6" fill="none" stroke-linecap="round"/>`; }
    if (p.fence !== false) { const ph = 300, gc = _nt('#9aa0aa', n ? .4 : 0), gx = p.gateX ?? 1380, gw = 260, op = clamp(p.gate || 0, 0, 1);
      let mesh = ''; for (let x = -400; x < W + 400; x += 34) mesh += `<line x1="${x}" y1="${fy - ph}" x2="${x + ph}" y2="${fy}" stroke="${gc}" stroke-width="2.5" opacity=".75"/><line x1="${x + ph}" y1="${fy - ph}" x2="${x}" y2="${fy}" stroke="${gc}" stroke-width="2.5" opacity=".75"/>`;
      const cid = uid('pf'); o += `<defs><clipPath id="${cid}"><path d="M-400 ${fy - ph} H${gx} V${fy} H-400 Z M${gx + gw} ${fy - ph} H${W + 400} V${fy} H${gx + gw} Z"/></clipPath></defs><g clip-path="url(#${cid})">${mesh}</g>`;
      for (let x = -360; x < W + 400; x += 280) if (x < gx - 10 || x > gx + gw + 10) o += `<rect x="${x - 9}" y="${fy - ph - 10}" width="18" height="${ph + 10}" fill="${gc}" stroke="${C.ink}" stroke-width="3"/>`;
      o += `<rect x="-400" y="${fy - ph - 6}" width="${W + 800}" height="12" fill="${gc}" stroke="${C.ink}" stroke-width="2"/>`;
      for (const x of [gx - 9, gx + gw - 9]) o += `<rect x="${x}" y="${fy - ph - 20}" width="22" height="${ph + 20}" fill="${gc}" stroke="${C.ink}" stroke-width="3"/>`;
      // gate (swings toward the viewer: gets narrower)
      const ggw = gw * (1 - op * .8), gid = uid('pg'); let gm = ''; for (let x = gx; x < gx + gw; x += 30) gm += `<line x1="${x}" y1="${fy - ph}" x2="${x + 120}" y2="${fy}" stroke="${gc}" stroke-width="2.5"/><line x1="${x + 120}" y1="${fy - ph}" x2="${x}" y2="${fy}" stroke="${gc}" stroke-width="2.5"/>`;
      o += `<defs><clipPath id="${gid}"><rect x="${gx}" y="${fy - ph}" width="${ggw}" height="${ph}"/></clipPath></defs><g clip-path="url(#${gid})">${gm}</g><rect x="${gx}" y="${fy - ph}" width="${ggw}" height="${ph}" fill="none" stroke="${gc}" stroke-width="10"/>`;
      if (p.sign !== false) { const sx = p.signX ?? 520; o += `<rect x="${sx - 150}" y="${fy - ph + 50}" width="300" height="130" fill="${_nt('#f4f0e6', n ? .3 : 0)}" stroke="${C.ink}" stroke-width="5"/><text x="${sx}" y="${fy - ph + 106}" font-family="Anton" font-size="46" fill="#b3261e" text-anchor="middle">NO</text><text x="${sx}" y="${fy - ph + 158}" font-family="Anton" font-size="46" fill="#b3261e" text-anchor="middle">SWIMMING</text>`; } }
    o += `<rect x="-400" y="${fy}" width="${W + 800}" height="${H + 400 - fy}" fill="${_nt('#7f9a5c', n ? .55 : 0)}"/>`;
    return o; }
  // door_in: full-frame close-up of your front door from the inside (hallway). chain on|loose, open 0..1 (animProps), chair 0 (under handle) .. 1 (pushed away) or false,
  // alarm (white box on the frame, ring = flashing red), night, outside = what shows through the open door ('street'|'dark')
  function door_in(p, S) { const n = p.night !== false, wall = _nt('#c9b48f', n ? .5 : 0), tr = _nt('#f1ece0', n ? .45 : 0), op = clamp(p.open || 0, 0, 1); let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${wall}"/>`;
    for (let x = -380; x < W + 400; x += 120) o += `<rect x="${x}" y="-300" width="56" height="1300" fill="${shade(wall, -.04)}"/>`;
    o += `<rect x="-400" y="930" width="${W + 800}" height="400" fill="${_nt('#8a6242', n ? .5 : 0)}"/>`; for (let i = 0; i < 4; i++) o += `<line x1="-400" y1="${960 + i * i * 14 + i * 24}" x2="${W + 400}" y2="${960 + i * i * 14 + i * 24}" stroke="${shade(_nt('#8a6242', n ? .5 : 0), -.2)}" stroke-width="3"/>`;
    // frame + opening
    o += `<rect x="640" y="120" width="560" height="815" fill="${tr}" stroke="${C.ink}" stroke-width="6"/><rect x="680" y="160" width="480" height="775" fill="#0a0e18"/>`;
    if (op > 0) { const id = uid('do'); o += `<defs><clipPath id="${id}"><rect x="680" y="160" width="480" height="775"/></clipPath></defs><g clip-path="url(#${id})"><rect x="600" y="140" width="640" height="560" fill="${n ? '#14203a' : '#a9d0e2'}"/>${n ? `<circle cx="1050" cy="260" r="26" fill="#f4ecc8"/>` : ''}<rect x="600" y="700" width="640" height="300" fill="${_nt('#5a5d66', n ? .5 : 0)}"/>${p.outside === 'street' ? g('translate(980 700) scale(.42)', pickup({ color: '#4f6b45', night: n, facing: 'left' }, S)) + g('translate(780 690) scale(.38)', home({ seed: 17, color: '#c9d6c0', roof: '#4b4f5c', night: n })) : ''}</g>`; }
    // the door, hinge on the left, swings inward toward the viewer
    const dw = 480 * (1 - op * .85), dc = _nt(p.color || '#2f5a6e', n ? .45 : 0);
    o += `<path d="M680 160 L${680 + dw} ${160 - op * 40} L${680 + dw} ${935 + op * 60} L680 935 Z" fill="${dc}" stroke="${C.ink}" stroke-width="6"/>`;
    if (op < .6) { const k = 1 - op * 1.2; o += `<rect x="${700 + 40 * k}" y="210" width="${380 * k * (1 - op)}" height="170" fill="${n ? '#1a2438' : '#bcd6e4'}" stroke="${C.ink}" stroke-width="4" opacity="${1 - op}"/><circle cx="${680 + dw * .88}" cy="560" r="16" fill="#d9b24a" stroke="${C.ink}" stroke-width="4"/>`; }
    // chain lock: track on the door edge, chain to the frame
    const ex = 680 + dw * .93; o += `<rect x="1170" y="430" width="44" height="16" rx="4" fill="#b9bcc2" stroke="${C.ink}" stroke-width="3"/>`;
    if (p.chain === 'on' && op < .1) { o += `<rect x="${ex - 70}" y="420" width="64" height="18" rx="4" fill="#b9bcc2" stroke="${C.ink}" stroke-width="3"/>`; for (let i = 0; i < 7; i++) o += `<ellipse cx="${ex - 10 + i * ((1190 - ex + 10) / 7)}" cy="${438 + Math.sin(i / 6 * Math.PI) * 26}" rx="9" ry="6" fill="none" stroke="#c9ccd2" stroke-width="4"/>`; }
    else { for (let i = 0; i < 8; i++) o += `<ellipse cx="${1192 + Math.sin(S * 3) * i * 1.5}" cy="${450 + i * 15}" rx="6" ry="9" fill="none" stroke="#c9ccd2" stroke-width="4"/>`; o += `<circle cx="${1192 + Math.sin(S * 3) * 12}" cy="${575}" r="9" fill="#b9bcc2" stroke="${C.ink}" stroke-width="3"/>`; }
    // chair
    if (p.chair !== undefined && p.chair !== false) { const cx = 1000 + p.chair * 560, rot = p.chair * 18, ch = _nt('#7a5a3a', n ? .45 : 0); o += g(`translate(${cx} 935) rotate(${rot})`, `<rect x="-90" y="-250" width="22" height="250" fill="${ch}" stroke="${C.ink}" stroke-width="4"/><rect x="60" y="-130" width="20" height="130" fill="${ch}" stroke="${C.ink}" stroke-width="4"/><rect x="-100" y="-150" width="190" height="26" fill="${shade(ch, .1)}" stroke="${C.ink}" stroke-width="4"/><rect x="-90" y="-250" width="22" height="12" fill="${ch}"/><path d="M-80 -250 L-40 -420" stroke="${ch}" stroke-width="22" stroke-linecap="round"/><path d="M-80 -250 L-40 -420" stroke="${C.ink}" stroke-width="3" fill="none" opacity=".0"/>`); }
    if (p.alarm) { const on = p.ring && Math.sin(S * 14) > 0; o += `<rect x="1214" y="300" width="80" height="110" rx="10" fill="#f4f6f8" stroke="${C.ink}" stroke-width="4"/><circle cx="1254" cy="340" r="14" fill="${on ? '#ff3b3b' : (p.ring ? '#6a1a1a' : '#3aa05a')}" stroke="${C.ink}" stroke-width="3"/>${p.ring ? [1, 2, 3].map(i => `<path d="M${1310 + i * 26} ${300 - i * 10} q30 ${60 + i * 10} 0 ${120 + i * 20}" stroke="#ff3b3b" stroke-width="7" fill="none" opacity="${on ? .9 : .3}"/>`).join('') : ''}`; if (on) o += `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#ff2020" opacity=".12"/>`; }
    if (p.hand) o += g(`translate(${ex - 30} 470)`, `<path d="M0 0 q-40 -30 -110 -20 l-60 40 q40 30 110 20 Z" fill="${p.hand}" stroke="${C.ink}" stroke-width="4"/>`);
    return o; }
  // floor_prints: full-frame close-up of the hallway floor by the door: flour (white band) or false, prints n (bare footprints), reveal 0..1 (animProps),
  // mud (prints are muddy + grass bits), dir (1 = walking right/toward the door), foot (a bare foot next to a print: x)
  function floor_prints(p, S) { const fl = '#9a7650'; let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="${fl}"/>`; for (let y = -200; y < H + 300; y += 110) o += `<rect x="-400" y="${y}" width="${W + 800}" height="6" fill="${shade(fl, -.25)}"/>`;
    for (let y = -200, k = 0; y < H + 300; y += 110, k++) for (let x = -300 + (k % 3) * 260; x < W + 400; x += 780) o += `<rect x="${x}" y="${y}" width="5" height="110" fill="${shade(fl, -.25)}"/>`;
    if (p.flour !== false) o += `<path d="M-400 300 Q500 260 960 310 T${W + 400} 290 V720 Q1400 760 960 730 T-400 740 Z" fill="#f6f2ea" opacity=".93"/>`;
    const n = p.prints ?? 6, dir = p.dir ?? 1, rv = clamp(p.reveal ?? 1, 0, 1), col = p.mud ? '#4a3420' : '#8a6a48';
    const foot = (x, y, left, c, op) => g(`translate(${x} ${y}) rotate(${dir > 0 ? 90 : -90}) scale(${left ? -1 : 1} 1)`, `<path d="M0 -70 Q30 -68 30 -20 Q32 30 18 60 Q0 80 -14 60 Q-26 30 -22 -20 Q-26 -66 0 -70 Z" fill="${c}" opacity="${op}"/>${[[-14, -92, 11], [2, -98, 9], [16, -94, 8], [27, -84, 7], [34, -70, 6]].map(([tx, ty, tr]) => `<circle cx="${tx}" cy="${ty}" r="${tr}" fill="${c}" opacity="${op}"/>`).join('')}`);
    for (let i = 0; i < n; i++) { if (i / n >= rv) break; const x = dir > 0 ? 120 + i * (1680 / n) : W - 120 - i * (1680 / n), y = 520 + (i % 2 ? 60 : -60); o += foot(x, y, i % 2 === 0, col, .85); }
    if (p.mud) { const r = rng(4); for (let i = 0; i < 24; i++) o += `<path d="M${200 + r() * 1500} ${380 + r() * 300} l${10 + r() * 20} ${-4 - r() * 10}" stroke="#4f7a3a" stroke-width="5" stroke-linecap="round"/>`; }
    if (p.foot !== undefined) o += g(`translate(${p.foot} 800) rotate(${dir > 0 ? 90 : -90}) scale(1.05)`, `<path d="M0 -70 Q30 -68 30 -20 Q32 30 18 60 Q0 80 -14 60 Q-26 30 -22 -20 Q-26 -66 0 -70 Z" fill="#f1d9bf" stroke="${C.ink}" stroke-width="4"/>${[[-14, -92, 11], [2, -98, 9], [16, -94, 8], [27, -84, 7], [34, -70, 6]].map(([tx, ty, tr]) => `<circle cx="${tx}" cy="${ty}" r="${tr}" fill="#f1d9bf" stroke="${C.ink}" stroke-width="3"/>`).join('')}<rect x="-40" y="70" width="80" height="400" fill="#2f3a52" stroke="${C.ink}" stroke-width="4"/>`);
    return o; }
  // cam_feed: full-frame night-vision security video of your hallway, filmed from the stairs: open 0..1 (front door), time, fig (person props + x, y, s),
  // fig2 (second person outside, small: props + x), truck ('there'|'open'|false — the pickup across the street, seen through the door), rec:false
  function cam_feed(p, S) { const id = uid('cf'), op = clamp(p.open || 0, 0, 1); let o = `<rect x="-400" y="-300" width="${W + 800}" height="${H + 600}" fill="#0e1410"/>`;
    let sc = `<rect x="-100" y="-100" width="${W + 200}" height="${H + 200}" fill="#2f3a30"/>`;
    sc += `<polygon points="-100,1188 520,760 1400,760 ${W + 100},1188" fill="#46543f"/><polygon points="-100,-100 520,160 520,760 -100,1188" fill="#26301f"/><polygon points="${W + 100},-100 1400,160 1400,760 ${W + 100},1188" fill="#2b3626"/><rect x="520" y="160" width="880" height="600" fill="#34402f"/>`;
    // door at the end of the hall
    sc += `<rect x="770" y="250" width="380" height="510" fill="#5a6a52"/>`;
    if (op > 0) sc += `<rect x="790" y="270" width="340" height="490" fill="#101810"/><rect x="790" y="560" width="340" height="200" fill="#26301f"/><circle cx="1060" cy="330" r="14" fill="#cfe8c0" opacity=".8"/>${p.truck ? g('translate(990 590) scale(.26)', pickup({ color: '#5f7a58', night: .3, facing: 'left' }, S)) : ''}${p.truck === 'open' ? `<rect x="955" y="520" width="20" height="40" fill="#cfe8c0" opacity=".6"/>` : ''}${p.fig2 ? g(`translate(${p.fig2.x ?? 900} 700) scale(.34)`, person(Object.assign({ pose: 'walk', facing: 'left' }, p.fig2), S)) : ''}`;
    const dw = 340 * (1 - op * .8); sc += `<path d="M790 270 L${790 + dw} ${270 - op * 20} L${790 + dw} ${760 + op * 30} L790 760 Z" fill="#41503a" stroke="#101810" stroke-width="5"/>`;
    // stairs in the foreground, left
    for (let i = 0; i < 6; i++) sc += `<rect x="${-100 + i * 40}" y="${640 + i * 90}" width="${560 - i * 40}" height="90" fill="${i % 2 ? '#3a4733' : '#33402d'}" stroke="#101810" stroke-width="4"/>`;
    sc += `<path d="M470 600 L560 1188" stroke="#1a2416" stroke-width="22"/>`;
    if (p.fig) { const f = p.fig; sc += g(`translate(${f.x ?? 960} ${f.y ?? 980}) scale(${f.s ?? 1.6})`, person(Object.assign({ tunic: '#6a7a62', legs: '#4a5644', hair: '#2a3426', skin: '#b8ccaa' }, f), S)); }
    o += `<defs><clipPath id="${id}"><rect x="0" y="0" width="${W}" height="${H}"/></clipPath></defs><g clip-path="url(#${id})">${sc}<rect x="-100" y="-100" width="${W + 200}" height="${H + 200}" fill="#7dff7a" opacity=".14"/>`;
    for (let y = 0; y < H; y += 10) o += `<line x1="0" y1="${y}" x2="${W}" y2="${y}" stroke="#000" stroke-width="2" opacity=".18"/>`;
    const r = rng(Math.floor(S * 12)); for (let i = 0; i < 60; i++) o += `<rect x="${r() * W}" y="${r() * H}" width="3" height="3" fill="#d8ffd0" opacity=".35"/>`;
    o += `<rect x="-20" y="-20" width="${W + 40}" height="${H + 40}" fill="none" stroke="#000" stroke-width="120" opacity=".35"/></g>`;
    if (p.rec !== false) { if (Math.sin(S * 5) > -.3) o += `<circle cx="120" cy="110" r="18" fill="#ff3b3b"/>`; o += `<text x="156" y="130" font-family="Anton" font-size="54" fill="#fff" letter-spacing="3">REC</text><text x="120" y="1000" font-family="Anton" font-size="44" fill="#fff" letter-spacing="3">CAM 1 · HALLWAY</text>`; }
    o += `<text x="1800" y="1000" font-family="Anton" font-size="84" fill="#fff" text-anchor="end" letter-spacing="4">${esc(p.time || '')}</text>`;
    return o; }
  // ===== Stories assets: Antarctica (story 012, 100 Days in Antarctica) =====
  const _pn = v => v === true ? 1 : clamp(v || 0, 0, 1);
  // ice_bg: full-frame snowy Antarctic landscape under a sky element. top (horizon y), sea (y where flat sea ice starts, optional), night 0..1, seed, cliffs (ice cliff edge at sea)
  function ice_bg(p, S) {
    const n = _pn(p.night), r = rng(p.seed || 7), top = p.top ?? 700, sea = p.sea;
    const far = mix('#c9d8e6', '#2c3c5a', n), snow = mix('#eef3f7', '#43577c', n), snow2 = shade(snow, -.07), line = shade(snow, -.2), ice = mix('#bcd8e8', '#2f4566', n);
    let d = `M-500 ${top}`; for (let x = -500; x <= W + 500; x += 110) d += ` L${x} ${top - 25 - r() * 95}`; d += ` L${W + 500} ${top} Z`;
    let o = `<path d="${d}" fill="${far}" stroke="${C.ink}" stroke-width="3" stroke-linejoin="round"/>`;
    for (let x = -500; x <= W + 500; x += 330) o += `<path d="M${x} ${top - 40} l40 -40 l40 40 Z" fill="${mix('#ffffff', '#5a6e90', n)}" opacity=".5"/>`;
    o += `<rect x="-500" y="${top}" width="${W + 1000}" height="${H + 600 - top}" fill="${snow}"/><path d="M-500 ${top} H${W + 500}" stroke="${line}" stroke-width="3"/>`;
    const bot = sea ?? H + 100;
    for (let i = 0; i < 10; i++) { const x = -200 + r() * (W + 400), y = top + 30 + r() * Math.max(20, bot - top - 50), w = 110 + r() * 260; o += `<path d="M${x - w} ${y} Q${x} ${y - 22 - r() * 22} ${x + w} ${y} Z" fill="${snow2}" stroke="${line}" stroke-width="3"/>`; }
    if (sea != null) {
      o += `<rect x="-500" y="${sea}" width="${W + 1000}" height="${H + 600 - sea}" fill="${ice}"/>`;
      if (p.cliffs !== false) o += `<path d="M-500 ${sea} L${W + 500} ${sea} L${W + 500} ${sea - 26} Q1400 ${sea - 40} 960 ${sea - 22} T-500 ${sea - 30} Z" fill="${snow}" stroke="${C.ink}" stroke-width="4"/>`;
      for (let i = 0; i < 7; i++) { const x = r() * W, y = sea + 30 + r() * (H - sea); o += `<path d="M${x} ${y} l${40 + r() * 60} ${8 - r() * 16} l${40 + r() * 60} ${8 - r() * 16}" stroke="${shade(ice, -.2)}" stroke-width="3" fill="none"/>`; }
    }
    if (n < .5) for (let i = 0; i < 18; i++) { const x = r() * W, y = top + 20 + r() * (H - top); o += `<circle cx="${x}" cy="${y}" r="${2 + r() * 2}" fill="#fff" opacity="${(.4 + .6 * Math.abs(Math.sin(S * 2 + i))) * (1 - n)}"/>`; }
    return o;
  }
  // aurora: green/purple light ribbons across the sky (full frame). strength 0..1, color
  function aurora(p, S) {
    const c = p.color || '#5ff0a0', k = p.strength ?? 1; let o = '';
    for (let i = 0; i < 3; i++) { const y0 = 130 + i * 75; let d = `M-300 ${y0}`;
      for (let x = -300; x <= W + 300; x += 160) d += ` Q${x + 80} ${y0 + Math.sin(S * .5 + x * .004 + i) * 60 - 40} ${x + 160} ${y0 + Math.sin(S * .4 + (x + 160) * .005 + i * 2) * 50}`;
      o += `<path d="${d}" stroke="${c}" stroke-width="${80 - i * 18}" fill="none" opacity="${((.16 + .07 * Math.sin(S * .8 + i)) * k).toFixed(3)}" stroke-linecap="round"/><path d="${d}" stroke="${i % 2 ? '#b98af5' : '#c9ffe0'}" stroke-width="8" fill="none" opacity="${(.3 * k).toFixed(2)}" transform="translate(0 34)"/>`; }
    return o;
  }
  // blizzard: overlay of white haze + wind-driven snow streaks. density 0..1 (haze), count, angle°, seed, color
  function blizzard(p, S) {
    const dn = clamp(p.density ?? .6, 0, 1), r = rng(p.seed || 3), n = p.count ?? 150, ang = (p.angle ?? 16) * Math.PI / 180, span = W + 800;
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="${H + 1000}" fill="${p.color || '#e6edf3'}" opacity="${(dn * .74).toFixed(2)}"/>`;
    for (let i = 0; i < n; i++) { const sp = 700 + r() * 900, x0 = r() * span, y = r() * (H + 300) - 150 + Math.sin(S * 3 + i) * 12, x = ((x0 + S * sp) % span) - 400, L = 30 + r() * 70;
      o += `<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${(x - Math.cos(ang) * L).toFixed(1)}" y2="${(y - Math.sin(ang) * L).toFixed(1)}" stroke="#ffffff" stroke-width="${(2 + r() * 4).toFixed(1)}" opacity="${(.55 + r() * .4).toFixed(2)}" stroke-linecap="round"/>`; }
    return o;
  }
  // polar_station: SKUA STATION — orange modules on stilts (feet at y=0). night, lit:false (dark windows), name, smoke (from the generator house), mast:false, tank:false
  function polar_station(p, S) {
    const n = p.night ? .45 : 0, org = _nt('#e8763a', n), org2 = shade(org, -.2), leg = _nt('#4a4f58', n), win = p.lit === false ? _nt('#2a3a4a', n) : '#ffd98a', snow = _nt('#f4f7fa', n); let o = '';
    if (p.mast !== false) { o += `<path d="M-700 0 L-680 -600 L-660 0 Z" fill="none" stroke="${_nt('#8a9098', n)}" stroke-width="7"/>`; for (let y = -80; y > -580; y -= 70) o += `<line x1="${-700 + (-y) / 600 * 20}" y1="${y}" x2="${-660 - (-y) / 600 * 20}" y2="${y}" stroke="${_nt('#8a9098', n)}" stroke-width="4"/>`; o += `<circle cx="-680" cy="-610" r="12" fill="#ff4a3a" opacity="${p.lit === false ? .2 : .35 + .65 * (Math.sin(S * 3) > 0)}"/>`; }
    const mod = (x, w, h, lh, nw, label) => {
      let s = ''; for (let i = 0; i < 4; i++) { const lx = x + 30 + i * (w - 60) / 3; s += `<rect x="${lx - 10}" y="${-lh}" width="20" height="${lh}" fill="${leg}" stroke="${C.ink}" stroke-width="3"/>`; }
      s += `<rect x="${x}" y="${-lh - h}" width="${w}" height="${h}" rx="12" fill="${org}" stroke="${C.ink}" stroke-width="6"/><rect x="${x + 3}" y="${-lh - 40}" width="${w - 6}" height="34" fill="${org2}"/>`;
      s += `<path d="M${x - 8} ${-lh - h + 6} Q${x + w / 2} ${-lh - h - 30} ${x + w + 8} ${-lh - h + 6} Z" fill="${snow}" stroke="${C.ink}" stroke-width="4"/>`;
      for (let i = 0; i < nw; i++) { const wx = x + (i + .5) * w / nw; s += `<rect x="${wx - 30}" y="${-lh - h + 46}" width="60" height="50" rx="6" fill="${win}" stroke="${C.ink}" stroke-width="4"/>` + (p.lit === false ? '' : `<circle cx="${wx}" cy="${-lh - h + 71}" r="70" fill="#ffd98a" opacity=".12"/>`); }
      if (label) s += `<text x="${x + w / 2}" y="${-lh - 14}" font-family="Anton" font-size="28" fill="#ffffff" text-anchor="middle" letter-spacing="4">${esc(label)}</text>`;
      return s; };
    o += `<rect x="-60" y="${-90 - 140}" width="70" height="60" fill="${_nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += mod(-600, 560, 220, 90, 4, p.name === false ? '' : (p.name || 'SKUA STATION')) + mod(0, 360, 180, 90, 3);
    o += `<path d="M-560 -90 L-620 0 M-520 -90 L-580 0" stroke="${leg}" stroke-width="8"/><rect x="-640" y="-8" width="100" height="10" fill="${leg}"/>`;
    // generator house + chimney
    o += `<rect x="420" y="-170" width="220" height="150" rx="8" fill="${_nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="420" y="-20" width="220" height="20" fill="${leg}"/><rect x="560" y="-240" width="30" height="80" fill="${_nt('#6a7078', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="460" y="-120" width="60" height="100" fill="${_nt('#8a9098', n)}" stroke="${C.ink}" stroke-width="4"/><path d="M412 -166 Q530 -196 648 -166 Z" fill="${snow}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.smoke) o += g('translate(575 -240) scale(.8)', smoke({}, S)).replace(/#3a3a3e/g, '#26262a');
    else if (p.lit !== false) for (let i = 0; i < 3; i++) { const k = (S * .4 + i / 3) % 1; o += `<circle cx="${575 + k * 50}" cy="${-250 - k * 160}" r="${14 + k * 30}" fill="#dfe4ea" opacity="${(.5 * (1 - k)).toFixed(2)}"/>`; }
    if (p.tank !== false) o += `<rect x="700" y="-130" width="260" height="96" rx="48" fill="${_nt('#3f6a4a', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="730" y="-34" width="24" height="34" fill="${leg}"/><rect x="900" y="-34" width="24" height="34" fill="${leg}"/><text x="830" y="-72" font-family="Anton" font-size="26" fill="#f4f7fa" text-anchor="middle">FUEL</text><path d="M700 -80 Q660 -60 640 -60" stroke="${C.ink}" stroke-width="8" fill="none"/>`;
    o += `<path d="M-760 6 Q0 -36 1000 6 Z" fill="${snow}" stroke="${shade(snow, -.18)}" stroke-width="3"/>`;
    return o;
  }
  // refuge_hut: small red emergency hut (feet at y=0). night, lit, stove (chimney smoke), sign
  function refuge_hut(p, S) {
    const n = p.night ? .45 : 0, red = _nt('#c9262d', n), snow = _nt('#f4f7fa', n); let o = `<rect x="-150" y="-180" width="300" height="180" rx="14" fill="${red}" stroke="${C.ink}" stroke-width="6"/>`;
    o += `<rect x="70" y="-220" width="26" height="60" fill="${_nt('#6a7078', n)}" stroke="${C.ink}" stroke-width="4"/><path d="M-160 -174 Q0 -214 160 -174 Z" fill="${snow}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-110" y="-130" width="80" height="130" fill="${_nt('#8a1a1e', n)}" stroke="${C.ink}" stroke-width="4"/><circle cx="-44" cy="-64" r="6" fill="#e3b93a"/><rect x="10" y="-130" width="90" height="60" rx="6" fill="${p.lit ? '#ffd98a' : _nt('#2a3a4a', n)}" stroke="${C.ink}" stroke-width="4"/>` + (p.lit ? `<circle cx="55" cy="-100" r="80" fill="#ffd98a" opacity=".14"/>` : '');
    if (p.sign !== false) o += `<text x="55" y="-30" font-family="Anton" font-size="22" fill="#ffffff" text-anchor="middle" letter-spacing="2">REFUGE</text>`;
    if (p.stove) for (let i = 0; i < 3; i++) { const k = (S * .4 + i / 3) % 1; o += `<circle cx="${83 + k * 40}" cy="${-228 - k * 140}" r="${10 + k * 24}" fill="#dfe4ea" opacity="${(.55 * (1 - k)).toFixed(2)}"/>`; }
    o += `<path d="M-200 6 Q0 -22 220 6 Z" fill="${snow}" stroke="${shade(snow, -.18)}" stroke-width="3"/>`;
    return o;
  }
  // flag_line: bamboo poles with flags and a guide rope, from x/y toward +dx/+dy (shrinks with distance). n, shrink, broken (index of the missing rope span), wind, flag color, night
  function flag_line(p, S) {
    const n = p.n || 7, dx = p.dx ?? 1000, dy = p.dy ?? -140, sh = p.shrink ?? .55, fc = p.flag || '#c9262d', nt = p.night ? .45 : 0, pts = []; let o = '';
    for (let i = 0; i < n; i++) { const k = i / (n - 1); pts.push([dx * k, dy * k, 1 - sh * k]); }
    for (let i = 0; i < n - 1; i++) { const [x, y, s] = pts[i], [x2, y2, s2] = pts[i + 1];
      if (p.broken === i) { o += `<path d="M${x} ${y - 120 * s} q${26 * s} ${50 * s} ${14 * s} ${110 * s}" stroke="#2a2a30" stroke-width="${5 * s + 1}" fill="none"/><path d="M${x2} ${y2 - 120 * s2} q${-20 * s2} ${40 * s2} ${-6 * s2} ${100 * s2}" stroke="#2a2a30" stroke-width="${5 * s2 + 1}" fill="none"/>`; continue; }
      o += `<path d="M${x} ${y - 120 * s} Q${(x + x2) / 2} ${(y + y2) / 2 - 90 * (s + s2) / 2} ${x2} ${y2 - 120 * s2}" stroke="#2a2a30" stroke-width="${5 * s + 1}" fill="none"/>`; }
    for (const [x, y, s] of pts) { const wv = Math.sin(S * 8 + x) * 10 * s * (p.wind ?? 1);
      o += `<line x1="${x}" y1="${y}" x2="${x}" y2="${y - 175 * s}" stroke="${_nt('#c9a36a', nt)}" stroke-width="${8 * s + 1}" stroke-linecap="round"/><path d="M${x} ${y - 175 * s} L${x + 76 * s} ${y - 152 * s + wv} L${x} ${y - 128 * s} Z" fill="${_nt(fc, nt)}" stroke="${C.ink}" stroke-width="${3 * s + 1}"/>`; }
    return o;
  }
  // penguin_chick: grey downy emperor chick (feet at y=0). call (beak up, open), night
  function penguin_chick(p, S) {
    const nt = p.night ? .4 : 0, f = p.facing === 'left' ? -1 : 1, bob = Math.sin(S * 4) * 2, up = p.call ? -30 : 0;
    let o = `<ellipse cx="-10" cy="-2" rx="16" ry="6" fill="${_nt('#3a3a40', nt)}"/><ellipse cx="14" cy="-2" rx="16" ry="6" fill="${_nt('#3a3a40', nt)}"/>`;
    o += `<ellipse cx="0" cy="${-44 + bob}" rx="38" ry="46" fill="${_nt('#a7adb5', nt)}" stroke="${C.ink}" stroke-width="5"/><path d="M-36 ${-50 + bob} Q-54 -30 -40 -14" stroke="${_nt('#8a9098', nt)}" stroke-width="10" fill="none" stroke-linecap="round"/>`;
    o += g(`translate(6 ${-96 + bob}) rotate(${up})`, `<circle r="30" fill="${_nt('#1f232b', nt)}" stroke="${C.ink}" stroke-width="4"/><ellipse cx="10" cy="4" rx="17" ry="15" fill="${_nt('#f7f6f0', nt)}"/><circle cx="12" cy="0" r="4" fill="${C.ink}"/><path d="M24 6 L44 ${p.call ? 2 : 10} L24 14 Z" fill="${_nt('#1f232b', nt)}"/>${p.call ? `<path d="M26 14 L42 20" stroke="${C.ink}" stroke-width="3"/>` : ''}`);
    return g(`scale(${f} 1)`, o);
  }
  // emperor: emperor penguin, side view (feet at y=0). facing, egg (on its feet under the fold), chick (chick at its feet), crook (crooked beak), call (head up, calling), bow (bends down: feeding), waddle (walk sway), phase, night
  function emperor(p, S) {
    const f = p.facing === 'left' ? -1 : 1, nt = p.night ? .4 : 0, ph = p.phase || 0;
    const sw = p.waddle ? Math.sin(S * 6 + ph) * 7 : Math.sin(S * 1.4 + ph) * 1.5;
    const blk = _nt('#1f232b', nt), wht = _nt('#f4f2ec', nt), yel = _nt('#f2b43a', nt), org = _nt('#e8763a', nt);
    let o = `<ellipse cx="-14" cy="-2" rx="34" ry="9" fill="${_nt('#2a2a30', nt)}"/><ellipse cx="24" cy="-2" rx="34" ry="9" fill="${_nt('#2a2a30', nt)}"/>`;
    if (p.chick) o += g('translate(96 0) scale(.85)', penguin_chick({ night: p.night, facing: 'left', call: p.bow || p.call }, S));
    let body = `<path d="M-62 -10 Q-86 -120 -42 -192 Q0 -218 30 -184 Q72 -112 60 -10 Z" fill="${blk}" stroke="${C.ink}" stroke-width="5"/>`;
    body += `<path d="M-26 -14 Q-40 -110 -2 -172 Q40 -160 50 -100 Q58 -50 46 -14 Z" fill="${wht}"/><path d="M0 -168 Q30 -150 42 -120" stroke="${yel}" stroke-width="10" fill="none" opacity=".7"/>`;
    body += g(`rotate(${sw * 1.5} -46 -150)`, `<path d="M-46 -152 Q-82 -84 -66 -36 Q-50 -90 -36 -142 Z" fill="${blk}" stroke="${C.ink}" stroke-width="4"/>`);
    if (p.egg) body += `<ellipse cx="16" cy="-18" rx="22" ry="17" fill="${_nt('#eef0de', nt)}" stroke="${C.ink}" stroke-width="3"/><path d="M-20 -28 Q16 -4 52 -28 L52 -40 Q16 -18 -20 -40 Z" fill="${wht}" stroke="${C.ink}" stroke-width="2"/>`;
    const beak = p.crook ? `<path d="M26 -6 L60 -2 L80 22 L70 26 L54 8 L26 8 Z" fill="${blk}" stroke="${C.ink}" stroke-width="3"/><path d="M38 2 L56 4 L70 20" stroke="${org}" stroke-width="5" fill="none"/>`
      : `<path d="M26 -6 Q80 0 94 16 Q70 12 26 8 Z" fill="${blk}" stroke="${C.ink}" stroke-width="3"/><path d="M40 4 Q70 8 86 14" stroke="${org}" stroke-width="5" fill="none"/>`;
    const hr = p.call ? -38 + Math.sin(S * 10) * 3 : p.bow ? 48 : sw;
    body += g(`translate(8 -192) rotate(${hr})`, `<circle r="38" fill="${blk}" stroke="${C.ink}" stroke-width="5"/><ellipse cx="-6" cy="18" rx="13" ry="22" fill="${yel}"/><circle cx="14" cy="-8" r="5" fill="#0a0a0c"/><circle cx="15.5" cy="-9.5" r="1.6" fill="#fff"/>${beak}${p.call ? `<path d="M30 10 L64 30" stroke="${C.ink}" stroke-width="3"/>` : ''}`);
    o += g(`rotate(${p.bow ? 16 : 0} 0 -10)`, body);
    return g(`scale(${f} 1)`, o);
  }
  const _mini = (x, y, s, f, nt) => g(`translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${(s * f).toFixed(3)} ${s.toFixed(3)})`, `<path d="M-40 0 Q-52 -90 -10 -130 Q30 -140 40 -100 Q50 -50 38 0 Z" fill="${_nt('#1f232b', nt)}" stroke="${C.ink}" stroke-width="5"/><path d="M-4 -6 Q-12 -70 14 -104 Q38 -80 34 -6 Z" fill="${_nt('#f4f2ec', nt)}"/><ellipse cx="8" cy="-108" rx="8" ry="11" fill="${_nt('#f2b43a', nt)}"/><path d="M16 -124 L46 -116 L16 -112 Z" fill="${_nt('#1f232b', nt)}"/>`);
  // huddle: a big crowd of emperor penguins (front row feet at y=0). w (width), depth, count, size, seed, night, tight (storm: packed dome)
  function huddle(p, S) {
    const r = rng(p.seed || 4), w = p.w || 900, dp = p.depth || 160, nt = p.night ? .4 : 0, sz = p.size || .5, list = [];
    for (let i = 0; i < (p.count || 70); i++) { const yk = r(), y = -yk * dp, half = w / 2 * (p.tight ? Math.sqrt(1 - yk * .85) * .7 : 1), x = (r() * 2 - 1) * half; list.push([x + Math.sin(S * .8 + i) * 3, y, sz * (1 - yk * .35) * (.85 + r() * .3), r() < .5 ? 1 : -1]); }
    list.sort((a, b) => a[1] - b[1]);
    return list.map(([x, y, s, f]) => _mini(x, p.tight ? y * 1.25 - 0 : y, s, f, nt)).join('');
  }
  // penguin_line: penguins walking in a long line from x/y toward +dx/+dy (shrinking with distance). count, size, speed, night
  function penguin_line(p, S) {
    const n = p.count || 14, dx = p.dx ?? 1400, dy = p.dy ?? -120, sh = p.shrink ?? .6, sz = p.size || .55, nt = p.night ? .4 : 0, off = (S * (p.speed ?? .03)) % (1 / n); let o = '';
    const f = dx < 0 ? 1 : -1;
    for (let i = n - 1; i >= 0; i--) { const k = i / n + off, x = dx * k, y = dy * k, s = sz * (1 - sh * k); o += g(`rotate(${Math.sin(S * 6 + i) * 6} ${x} ${y})`, _mini(x, y, s, f, nt)); }
    return o;
  }
  // polar_egg: close-up of an emperor egg (centre). crack 0..1, hatch 0..1 (chick head out), snow (on bare snow), nest (in a knitted hat), lamp (warm glow), color
  function polar_egg(p, S) {
    const cr = clamp(p.crack || 0, 0, 1), ht = clamp(p.hatch || 0, 0, 1); let o = '';
    if (p.lamp) { const id = uid('eg'); o += `<defs><radialGradient id="${id}"><stop offset="0" stop-color="#ffcf6a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf6a" stop-opacity="0"/></radialGradient></defs><circle cy="-60" r="520" fill="url(#${id})"/>`; }
    if (p.snow) o += `<ellipse cy="190" rx="700" ry="90" fill="#e6eef4" stroke="#b8c8d6" stroke-width="4"/>`;
    o += `<ellipse cy="196" rx="180" ry="30" fill="#000" opacity=".18"/>`;
    if (p.nest) o += `<path d="M-250 40 Q-250 230 0 236 Q250 230 250 40 Z" fill="#a5262a" stroke="${C.ink}" stroke-width="7"/>` + [60, 110, 160].map(y => `<path d="M-236 ${y} Q0 ${y + 50} 236 ${y}" stroke="#7a1a1e" stroke-width="8" fill="none"/>`).join('');
    if (ht > 0) o += g(`translate(10 ${-120 - ht * 90})`, `<circle r="80" fill="#1f232b" stroke="${C.ink}" stroke-width="6"/><ellipse cx="22" cy="10" rx="44" ry="38" fill="#f7f6f0"/><circle cx="26" cy="0" r="9" fill="${C.ink}"/><path d="M60 14 L110 ${6 + Math.sin(S * 8) * 6} L60 34 Z" fill="#1f232b"/>`);
    const top = ht > 0 ? `<path d="M-150 -10 L-110 -60 L-70 -20 L-30 -70 L10 -24 L50 -72 L90 -26 L130 -66 L150 -10 Q150 200 0 200 Q-150 200 -150 -10 Z" fill="${p.color || '#eef0de'}" stroke="${C.ink}" stroke-width="7"/>`
      : `<ellipse cx="0" cy="20" rx="150" ry="185" fill="${p.color || '#eef0de'}" stroke="${C.ink}" stroke-width="7"/><ellipse cx="-50" cy="-60" rx="30" ry="56" fill="#ffffff" opacity=".55"/>`;
    o += top;
    if (cr > 0 && ht === 0) { const pts = [[-40, -110], [-10, -80], [-30, -40], [10, -10], [-6, 30], [30, 60]], m = Math.max(1, Math.round(cr * pts.length)); o += `<path d="M${pts.slice(0, m).map(q => q.join(' ')).join(' L')}" stroke="${C.ink}" stroke-width="6" fill="none"/>`; }
    if (p.nest) o += `<path d="M-250 40 Q0 90 250 40 L250 70 Q0 120 -250 70 Z" fill="#c9363a" stroke="${C.ink}" stroke-width="6"/>`;
    return o;
  }
  // ski_plane: red twin-prop ski plane, side view (centre of the fuselage). facing, night (lights)
  function ski_plane(p, S) {
    const f = p.facing === 'left' ? -1 : 1, red = '#c9262d', wht = '#f4f2ec'; let o = '';
    o += `<path d="M-330 -10 L-430 -120 L-380 -120 L-300 -40 Z" fill="${red}" stroke="${C.ink}" stroke-width="6"/><path d="M-380 -30 L-460 -20 L-380 0 Z" fill="${red}" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<path d="M-340 -50 Q-300 -70 240 -66 Q330 -60 350 0 Q330 50 240 52 L-300 40 Q-350 20 -340 -50 Z" fill="${wht}" stroke="${C.ink}" stroke-width="7"/><path d="M-336 6 L346 6 Q340 30 240 40 L-310 30 Z" fill="${red}"/>`;
    for (let i = 0; i < 6; i++) o += `<rect x="${-200 + i * 66}" y="-40" width="36" height="28" rx="6" fill="#5fa8d8" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<path d="M260 -60 Q310 -50 330 -20 L270 -20 Z" fill="#5fa8d8" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-150" y="-92" width="380" height="24" rx="10" fill="${red}" stroke="${C.ink}" stroke-width="5"/><rect x="40" y="-100" width="110" height="46" rx="20" fill="${wht}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<ellipse cx="160" cy="-78" rx="10" ry="${70 * Math.abs(Math.cos(S * 40))}" fill="#3a3e46" opacity=".6"/><ellipse cx="160" cy="-78" rx="8" ry="80" fill="#c9ced2" opacity=".25"/>`;
    o += `<path d="M-80 40 L-90 100 M60 40 L70 100 M260 40 L270 90" stroke="${C.ink}" stroke-width="7"/><path d="M-170 100 Q-180 86 -160 84 L130 84 Q170 90 150 104 Z" fill="#c9ced2" stroke="${C.ink}" stroke-width="5"/><path d="M220 92 L320 92 Q340 96 320 106 L220 106 Z" fill="#c9ced2" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<circle cx="-430" cy="-118" r="9" fill="#ff4a3a" opacity="${.35 + .65 * (Math.sin(S * 5) > 0)}"/>`;
    return g(`scale(${f} 1)`, o);
  }
  // polar_in: inside Skua Station (full frame). night, dark (power off, flicker), cold (frost), alarm, smoke (grey haze), window/windowX + view night|storm|penguins|aurora|day, radio/radioX ("dead" = no wave), mattress/mattressX, nest/nestX (egg in a hat under a lamp; "chick"), tally/tallyX, sign/signX (rules on the door), heater (red glow)
  function polar_in(p, S) {
    const n = p.dark ? .62 : (p.night ? .4 : 0), cold = p.cold ? .3 : 0, wall = mix(_nt('#d9cfbd', n), '#a9cde2', cold), pan = shade(wall, -.1); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="${wall}"/>`;
    for (let x = -400; x < W + 500; x += 240) o += `<line x1="${x}" y1="-100" x2="${x}" y2="860" stroke="${pan}" stroke-width="6"/>`;
    o += `<rect x="-500" y="-500" width="${W + 1000}" height="560" fill="${shade(wall, -.06)}"/><rect x="-500" y="50" width="${W + 1000}" height="16" fill="${_nt('#e8763a', n)}"/>`;
    for (const x of [500, 1420]) o += `<rect x="${x - 110}" y="20" width="220" height="22" rx="8" fill="${n > .5 ? '#5a5a50' : '#fff6d8'}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="400" fill="${_nt('#5a5f6a', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.window !== false) { const wx = p.windowX ?? 1400, wy = 380, ww = 420, wh = 300, id = uid('pw'), v = p.view || 'night', nn = v === 'day' ? 0 : 1;
      let inner = `<rect x="-200" y="-200" width="${W + 400}" height="${H + 400}" fill="${v === 'day' ? '#a9c6d8' : '#0c1220'}"/>`;
      if (v !== 'day') inner += stars({ seed: 3 }, S);
      if (v === 'aurora') inner += aurora({}, S);
      inner += ice_bg({ top: 620, sea: 820, night: nn, seed: 9 }, S);
      if (v === 'penguins') inner += g('translate(960 1000)', huddle({ w: 1300, depth: 160, count: 90, size: .5, night: true, seed: 6 }, S));
      if (v === 'storm') inner += blizzard({ density: .95, count: 160 }, S);
      o += `<rect x="${wx - ww / 2 - 26}" y="${wy - wh / 2 - 26}" width="${ww + 52}" height="${wh + 52}" rx="14" fill="${_nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="6"/><defs><clipPath id="${id}"><rect x="${wx - ww / 2}" y="${wy - wh / 2}" width="${ww}" height="${wh}" rx="8"/></clipPath></defs><g clip-path="url(#${id})">${g(`translate(${wx} ${wy}) scale(${ww / W * 1.05}) translate(-960 -544)`, inner)}</g><rect x="${wx - ww / 2}" y="${wy - wh / 2}" width="${ww}" height="${wh}" rx="8" fill="none" stroke="${C.ink}" stroke-width="6"/><line x1="${wx}" y1="${wy - wh / 2}" x2="${wx}" y2="${wy + wh / 2}" stroke="${C.ink}" stroke-width="6"/>`;
      if (p.cold) o += `<rect x="${wx - ww / 2}" y="${wy + wh / 2 - 60}" width="${ww}" height="60" fill="#ffffff" opacity=".55"/>`; }
    if (p.sign) { const sx = p.signX ?? 300; o += `<rect x="${sx - 150}" y="200" width="300" height="660" fill="${_nt('#8a929c', n)}" stroke="${C.ink}" stroke-width="6"/><circle cx="${sx + 110}" cy="560" r="12" fill="#c9ced2" stroke="${C.ink}" stroke-width="3"/><rect x="${sx - 110}" y="260" width="220" height="200" fill="${_nt('#fbf8ee', n)}" stroke="${C.ink}" stroke-width="4"/>` + ['1. FLAG LINE', '2. NO FIRE', '3. NO TOUCH'].map((t, i) => `<text x="${sx}" y="${312 + i * 58}" font-family="Anton" font-size="34" fill="${i === 2 ? '#c9262d' : '#1d1f24'}" text-anchor="middle">${t}</text>`).join(''); }
    if (p.heater) { const hx = p.heaterX ?? 900; o += `<rect x="${hx - 120}" y="700" width="240" height="140" rx="10" fill="${_nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="5"/>` + [0, 1, 2, 3, 4].map(i => `<line x1="${hx - 90 + i * 45}" y1="720" x2="${hx - 90 + i * 45}" y2="820" stroke="${p.heater === 'off' ? '#8a9098' : '#ff6a3a'}" stroke-width="10"/>`).join('') + (p.heater === 'off' ? '' : `<circle cx="${hx}" cy="770" r="190" fill="#ff8a3a" opacity="${.12 + .04 * Math.sin(S * 3)}"/>`); }
    if (p.radio) { const rx = p.radioX ?? 560; o += `<rect x="${rx - 300}" y="640" width="600" height="40" fill="${_nt('#6b4a34', n)}" stroke="${C.ink}" stroke-width="4"/><rect x="${rx - 270}" y="680" width="24" height="180" fill="${_nt('#4a4f58', n)}"/><rect x="${rx + 246}" y="680" width="24" height="180" fill="${_nt('#4a4f58', n)}"/>` + g(`translate(${rx} 640) scale(.55)`, radio_set({ wave: p.radio !== 'dead', night: n > 0 }, S)); }
    if (p.nest) { const nx = p.nestX ?? (p.radioX ?? 560) + 200; o += `<path d="M${nx} 380 L${nx} 470" stroke="${C.ink}" stroke-width="5"/><path d="M${nx - 50} 470 L${nx + 50} 470 L${nx + 30} 500 L${nx - 30} 500 Z" fill="#3a3e46" stroke="${C.ink}" stroke-width="4"/><circle cx="${nx}" cy="560" r="150" fill="#ffcf6a" opacity="${.18 + .04 * Math.sin(S * 2)}"/>` + g(`translate(${nx} 610) scale(.3)`, polar_egg({ nest: true, hatch: p.nest === 'chick' ? 1 : 0 }, S)); }
    if (p.mattress) { const mx = p.mattressX ?? 1500; o += `<rect x="${mx - 280}" y="800" width="560" height="70" rx="20" fill="${_nt('#3f6fa0', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="${mx + 120}" y="776" width="130" height="44" rx="18" fill="${_nt('#ece8e0', n)}" stroke="${C.ink}" stroke-width="4"/>`; }
    if (p.tally) { const tx = p.tallyX ?? 700; for (let i = 0; i < p.tally; i++) { const grp = Math.floor(i / 5), k = i % 5, x = tx + (grp % 10) * 62 + k * 11, y = 140 + Math.floor(grp / 10) * 80; o += k === 4 ? `<line x1="${x - 46}" y1="${y + 50}" x2="${x + 4}" y2="${y + 4}" stroke="#a5423a" stroke-width="5"/>` : `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 54}" stroke="${C.ink}" stroke-width="5"/>`; } }
    if (p.cold) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#bfe6ff" opacity=".12"/>` + [[80, 100], [W - 140, 110], [120, 820], [W - 80, 800]].map(([x, y]) => `<path d="M${x - 60} ${y} L${x + 60} ${y} M${x} ${y - 60} L${x} ${y + 60} M${x - 42} ${y - 42} L${x + 42} ${y + 42} M${x + 42} ${y - 42} L${x - 42} ${y + 42}" stroke="#ffffff" stroke-width="5" opacity=".5"/>`).join('');
    if (p.smoke) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#4a4a50" opacity="${.35 + .08 * Math.sin(S * 2)}"/>` + [300, 900, 1500].map((x, i) => g(`translate(${x} 900) scale(1.4)`, smoke({}, S + i))).join('');
    if (p.dark) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#000" opacity="${.2 + .12 * (Math.sin(S * 9) * Math.sin(S * 3.1) > .3)}"/>`;
    if (p.alarm) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#ff1a1a" opacity="${.08 + .16 * (Math.sin(S * 7) > 0)}"/><circle cx="960" cy="40" r="26" fill="#ff3a2a" stroke="${C.ink}" stroke-width="4"/>`;
    return o;
  }
  // gen_room: the generator room (full frame). fire 0..1, smoke, burned (main generator a black wreck), backup ("on" shakes + exhaust, "off"), frost (frozen fuel pipe), torch (a small gas flame on the pipe at torchX), dark, alarm
  function gen_room(p, S) {
    const n = p.dark ? .62 : 0, wall = _nt('#9aa0a8', n); let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="${wall}"/>`;
    for (let y = 40; y < 860; y += 90) o += `<line x1="-500" y1="${y}" x2="${W + 500}" y2="${y}" stroke="${shade(wall, -.08)}" stroke-width="4"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="400" fill="${_nt('#5a5f6a', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    const fy = 250; o += `<rect x="-500" y="${fy}" width="${W + 1000}" height="26" fill="${p.frost ? '#d8eef8' : _nt('#3f6a4a', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.frost) for (let x = -400; x < W + 400; x += 70) o += `<path d="M${x} ${fy + 26} l10 ${24 + (x % 3) * 8} l10 ${-24 - (x % 3) * 8}" fill="#eef8ff" stroke="#9ec8e0" stroke-width="2"/>`;
    o += `<rect x="1180" y="${fy - 24}" width="40" height="74" rx="6" fill="#c9262d" stroke="${C.ink}" stroke-width="4"/>`;
    const gc = p.burned ? '#26262a' : _nt('#3f7a5a', n), gc2 = shade(gc, -.2);
    o += `<rect x="140" y="420" width="820" height="440" rx="20" fill="${gc}" stroke="${C.ink}" stroke-width="7"/><rect x="200" y="480" width="380" height="230" rx="10" fill="${gc2}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 6; i++) o += `<rect x="${640 + (i % 3) * 90}" y="${480 + Math.floor(i / 3) * 110}" width="60" height="80" rx="8" fill="${p.burned ? '#1a1a1d' : _nt('#c9ced2', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="260" y="160" width="60" height="260" fill="${p.burned ? '#1a1a1d' : _nt('#6a7078', n)}" stroke="${C.ink}" stroke-width="5"/><text x="560" y="820" font-family="Anton" font-size="40" fill="${p.burned ? '#4a4a50' : '#f5c842'}" text-anchor="middle" letter-spacing="3">MAIN</text>`;
    if (p.burned) o += `<path d="M200 860 Q260 760 300 860 Q380 740 460 860" fill="#111113"/>` + [300, 520, 760].map(x => `<path d="M${x} 430 q20 -60 0 -110 q-20 -50 10 -90" stroke="#2a2a2e" stroke-width="16" fill="none" opacity=".5"/>`).join('');
    if (p.backup) { const on = p.backup === 'on', jx = on ? Math.sin(S * 40) * 3 : 0; o += g(`translate(${1500 + jx} 860)`, `<rect x="-170" y="-230" width="340" height="230" rx="16" fill="${_nt('#f5c842', n)}" stroke="${C.ink}" stroke-width="6"/><rect x="-130" y="-190" width="160" height="120" rx="8" fill="${_nt('#d9a12a', n)}" stroke="${C.ink}" stroke-width="4"/><circle cx="100" cy="-150" r="34" fill="#3a3e46" stroke="${C.ink}" stroke-width="4"/><path d="M130 -60 Q200 -40 210 0" stroke="${C.ink}" stroke-width="6" fill="none"/><text x="0" y="-26" font-family="Anton" font-size="30" fill="#1d1f24" text-anchor="middle">BACKUP</text><rect x="120" y="-330" width="30" height="110" fill="#6a7078" stroke="${C.ink}" stroke-width="4"/>`);
      if (on) for (let i = 0; i < 4; i++) { const k = (S * .9 + i / 4) % 1; o += `<circle cx="${1635 + k * 60}" cy="${520 - k * 260}" r="${12 + k * 34}" fill="#c9ced2" opacity="${(.5 * (1 - k)).toFixed(2)}"/>`; } }
    if (p.torch) { const tx = p.torchX ?? 900; o += g(`translate(${tx} ${fy + 60}) scale(.22)`, fire({ size: 1, glow: true }, S)); }
    if (p.fire) o += g(`translate(560 470) scale(${1.4 * p.fire})`, fire({ size: 1, glow: true }, S)) + g(`translate(820 470) scale(${1.1 * p.fire})`, fire({ size: 1, glow: false }, S + 1));
    if (p.smoke) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#2a2a2e" opacity="${.35 + .1 * Math.sin(S * 2)}"/>` + [400, 800, 1200].map((x, i) => g(`translate(${x} 500) scale(1.5)`, smoke({}, S + i))).join('');
    if (p.dark) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#000" opacity=".25"/>`;
    if (p.alarm) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#ff1a1a" opacity="${.08 + .16 * (Math.sin(S * 7) > 0)}"/>`;
    return o;
  }
  // ant_map: map of Antarctica (centre): pin [x,y] relative to the map centre (default the coast at the bottom right), label, pole (South Pole dot), scale ~1
  function ant_map(p, S) {
    const pts = [[-90, -380], [-60, -300], [-20, -270], [60, -300], [160, -290], [250, -240], [320, -160], [370, -60], [360, 40], [390, 120], [340, 210], [250, 270], [140, 300], [20, 320], [-90, 290], [-200, 300], [-280, 240], [-300, 150], [-250, 80], [-330, 20], [-300, -80], [-230, -130], [-170, -200], [-150, -260], [-180, -340], [-230, -420], [-200, -440], [-130, -400]];
    let o = `<rect x="-760" y="-470" width="1520" height="940" rx="24" fill="#2f5a76" stroke="${C.ink}" stroke-width="8"/>`;
    for (let i = 1; i < 4; i++) o += `<circle r="${i * 150}" fill="none" stroke="#4a7894" stroke-width="3" stroke-dasharray="12 12"/>`;
    o += `<path d="M${pts.map(q => q.join(' ')).join(' L')} Z" fill="#f2f6f9" stroke="${C.ink}" stroke-width="7" stroke-linejoin="round"/>`;
    if (p.pole !== false) o += `<circle r="10" fill="#1d1f24"/><text x="0" y="44" font-family="Anton" font-size="30" fill="#5a6e86" text-anchor="middle">SOUTH POLE</text>`;
    const [px, py] = p.pin || [300, 240], b = Math.abs(Math.sin(S * 4)) * 14;
    o += `<circle cx="${px}" cy="${py}" r="${26 + b}" fill="#c9262d" opacity=".25"/><path d="M${px} ${py} l-24 -50 a28 28 0 1 1 48 0 Z" fill="#c9262d" stroke="${C.ink}" stroke-width="5" transform="translate(0 ${-b * .4})"/>`;
    if (p.label) o += `<rect x="${px - 220}" y="${py + 30}" width="440" height="70" rx="12" fill="#1d1f24"/><text x="${px}" y="${py + 80}" font-family="Anton" font-size="44" fill="#f5c842" text-anchor="middle" letter-spacing="3">${esc(p.label)}</text>`;
    if (p.title !== false) o += `<text x="-720" y="-400" font-family="Anton" font-size="56" fill="#f2f6f9" letter-spacing="4">ANTARCTICA</text>`;
    return o;
  }
  // ===================== ANCIENT ROME (story 013, Reborn as Nobody) =====================
  const RM = { wall: '#e3c48f', red: '#a8322c', tile: '#b5543a', marble: '#efe9dc', stone: '#cfc3a8', wood: '#8a6a45', lead: '#8e949a' };
  // shackles: close-up (centre) of two wrists, iron cuffs close on them. snap 0..1 (animProps), bg, skin
  function shackles(p, S) {
    const k = clamp(p.snap ?? 1, 0, 1), sk = p.skin || '#e6bf9a', bgc = p.bg || '#4a3626';
    let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="${bgc}"/>`;
    for (let y = -560; y < 600; y += 110) o += `<line x1="-1000" y1="${y}" x2="1000" y2="${y + 14}" stroke="${shade(bgc, -.25)}" stroke-width="6"/>`;
    const cuffs = [];
    for (const s of [-1, 1]) {
      const ax = s * 820, ay = 640, wx = s * 250, wy = 40, ang = Math.atan2(wy - ay, wx - ax) * 180 / Math.PI;
      o += `<line x1="${ax}" y1="${ay}" x2="${wx}" y2="${wy}" stroke="${C.ink}" stroke-width="172" stroke-linecap="round"/><line x1="${ax}" y1="${ay}" x2="${wx}" y2="${wy}" stroke="${sk}" stroke-width="158" stroke-linecap="round"/>`;
      const hx = wx - s * 120, hy = wy - 70;
      o += `<ellipse cx="${hx}" cy="${hy}" rx="96" ry="84" fill="${sk}" stroke="${C.ink}" stroke-width="7"/>` + [0, 1, 2].map(i => `<path d="M${hx - s * 60} ${hy - 40 + i * 34} q${-s * 40} 6 ${-s * 52} 20" stroke="${C.ink}" stroke-width="5" fill="none"/>`).join('');
      const cx = lerp(ax, wx, .86), cy = lerp(ay, wy, .86), off = (1 - k) * 190;
      cuffs.push([cx, cy]);
      o += g(`translate(${cx} ${cy}) rotate(${ang + 90}) translate(0 ${-off}) rotate(${(1 - k) * 35 * s})`, `<rect x="-118" y="-46" width="236" height="92" rx="20" fill="#4a4d54" stroke="${C.ink}" stroke-width="7"/><rect x="-100" y="-30" width="200" height="14" rx="6" fill="#6f737c"/>${[-80, 80].map(x => `<circle cx="${x}" cy="12" r="10" fill="#2a2c30"/>`).join('')}`);
    }
    if (k > .6) { const [a, b] = cuffs, n = 9; for (let i = 0; i <= n; i++) { const t = i / n, x = lerp(a[0], b[0], t), y = lerp(a[1], b[1], t) + Math.sin(t * Math.PI) * 170; o += `<ellipse cx="${x}" cy="${y}" rx="${i % 2 ? 34 : 22}" ry="${i % 2 ? 20 : 30}" fill="none" stroke="#2a2c30" stroke-width="13"/><ellipse cx="${x}" cy="${y}" rx="${i % 2 ? 34 : 22}" ry="${i % 2 ? 20 : 30}" fill="none" stroke="#6f737c" stroke-width="5"/>`; } }
    if (k > .97) for (const [x, y] of cuffs) o += `<g transform="translate(${x} ${y - 40})" opacity="${.5 + .5 * Math.abs(Math.sin(S * 30))}">${[0, 45, 90, 135].map(a => `<line x1="0" y1="-70" x2="0" y2="70" stroke="#fff3b0" stroke-width="7" transform="rotate(${a})"/>`).join('')}</g>`;
    return o;
  }
  // slave_block: wooden selling platform, feet at y. w, h (people on top stand at y − h), sign (text on a board), night
  function slave_block(p) {
    const w = p.w || 720, h = p.h || 150, n = p.night ? .5 : 0, wd = _nt('#8a6a45', n);
    let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${wd}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let x = -w / 2 + 90; x < w / 2; x += 90) o += `<line x1="${x}" y1="${-h}" x2="${x}" y2="0" stroke="${shade(wd, -.22)}" stroke-width="4"/>`;
    o += `<rect x="${-w / 2 - 24}" y="${-h - 26}" width="${w + 48}" height="30" fill="${shade(wd, .15)}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 3; i++) o += `<rect x="${-w / 2 - 110 + i * 30}" y="${-h + 50 * i}" width="${110 - i * 30}" height="${h - 50 * i}" fill="${shade(wd, -.1)}" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.sign) { const sx = w / 2 - 50; o += `<rect x="${sx - 8}" y="${-h - 400}" width="16" height="380" fill="${shade(wd, -.2)}" stroke="${C.ink}" stroke-width="3"/><rect x="${sx - 130}" y="${-h - 420}" width="260" height="110" fill="${_nt('#efe2b8', n)}" stroke="${C.ink}" stroke-width="5"/><text x="${sx}" y="${-h - 348}" font-family="Anton" font-size="50" fill="${RM.red}" text-anchor="middle" letter-spacing="3">${esc(p.sign)}</text>`; }
    return o;
  }
  // roman_temple: temple front, feet at y = base centre. w, h, cols, color, ruin (broken columns, no roof, fallen blocks, grass), night
  function roman_temple(p) {
    const w = p.w || 620, h = p.h || 560, n = p.night ? .5 : 0, c = _nt(p.color || RM.marble, n), d = shade(c, -.18), cols = p.cols || 6, ruin = !!p.ruin;
    let o = '';
    for (let i = 0; i < 3; i++) o += `<rect x="${-w / 2 - 40 + i * 16}" y="${-30 - i * 30}" width="${w + 80 - i * 32}" height="32" fill="${i % 2 ? d : c}" stroke="${C.ink}" stroke-width="4"/>`;
    const top = -90, colH = h * .62, cw = w / (cols * 1.9), r = rng(p.seed || 13);
    for (let i = 0; i < cols; i++) {
      const x = -w / 2 + 40 + i * (w - 80) / (cols - 1); let ch = colH;
      if (ruin) { if (i === 1 || i === 4) continue; ch = colH * (.35 + r() * .65); }
      o += `<rect x="${x - cw / 2}" y="${top - ch}" width="${cw}" height="${ch}" fill="${c}" stroke="${C.ink}" stroke-width="4"/>` + [-.25, 0, .25].map(f => `<line x1="${x + f * cw}" y1="${top - ch + 14}" x2="${x + f * cw}" y2="${top - 4}" stroke="${d}" stroke-width="3"/>`).join('');
      if (ruin && ch < colH) o += `<path d="M${x - cw / 2} ${top - ch} l${cw * .3} ${-18} l${cw * .3} 14 l${cw * .4} -10 v10 Z" fill="${c}" stroke="${C.ink}" stroke-width="3"/>`;
      else o += `<rect x="${x - cw / 2 - 10}" y="${top - ch - 16}" width="${cw + 20}" height="18" fill="${d}" stroke="${C.ink}" stroke-width="3"/>`;
    }
    if (!ruin) {
      const et = top - colH - 16;
      o += `<rect x="${-w / 2 - 10}" y="${et - 60}" width="${w + 20}" height="60" fill="${c}" stroke="${C.ink}" stroke-width="4"/><line x1="${-w / 2}" y1="${et - 30}" x2="${w / 2}" y2="${et - 30}" stroke="${d}" stroke-width="3"/>`;
      o += `<polygon points="${-w / 2 - 24},${et - 60} 0,${et - 60 - h * .22} ${w / 2 + 24},${et - 60}" fill="${c}" stroke="${C.ink}" stroke-width="5"/><polygon points="${-w / 2 + 30},${et - 70} 0,${et - 52 - h * .18} ${w / 2 - 30},${et - 70}" fill="${d}" opacity=".5"/>`;
    } else {
      o += `<rect x="${-w / 2 + 10}" y="${top - colH - 30}" width="${w * .45}" height="40" fill="${c}" stroke="${C.ink}" stroke-width="4" transform="rotate(-3 ${-w / 2} ${top - colH})"/>`;
      for (let i = 0; i < 4; i++) { const x = -w / 2 - 80 + r() * (w + 160); o += `<rect x="${x}" y="-46" width="${60 + r() * 50}" height="46" fill="${c}" stroke="${C.ink}" stroke-width="3" transform="rotate(${(r() - .5) * 30} ${x} -20)"/>`; }
      for (let i = 0; i < 9; i++) { const x = -w / 2 - 100 + r() * (w + 200); o += `<path d="M${x} 0 l6 -26 l6 20 l6 -30 l6 36 Z" fill="#6f8a4a"/>`; }
    }
    return o;
  }
  // pavement: full frame stone paving from y top (default 860) down. color, ruin (grass in the cracks), night, wet
  function pavement(p) {
    const top = p.top ?? 860, n = p.night ? .5 : 0, c = _nt(p.color || '#b8ab90', n), r = rng(p.seed || 17);
    let o = `<rect x="-500" y="${top}" width="${W + 1000}" height="${H - top + 500}" fill="${c}"/><line x1="-500" y1="${top}" x2="${W + 500}" y2="${top}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let row = 0, y = top; y < H + 200; row++) { const hh = 26 + row * 18; for (let x = -500 + (row % 2) * 90; x < W + 500; x += 180 + row * 30) o += `<rect x="${x}" y="${y}" width="${170 + row * 30}" height="${hh}" fill="${shade(c, (r() - .5) * .12)}" stroke="${shade(c, -.25)}" stroke-width="3"/>`; y += hh; }
    if (p.ruin) for (let i = 0; i < 26; i++) { const x = -200 + r() * (W + 400), y = top + 10 + r() * (H - top); o += `<path d="M${x} ${y} l5 -18 l5 14 l5 -22 l5 26 Z" fill="#6f8a4a"/>`; }
    return o;
  }
  // roman_street: full frame row of Roman houses/apartment blocks with shops and red-tile roofs, street from y top. night, lit, seed, busy (awnings)
  function roman_street(p, S) {
    const top = p.top ?? 860, n = p.night ? .55 : 0, r = rng(p.seed || 21); let o = '';
    const cols = ['#e3c48f', '#d9a86a', '#e8d6b0', '#c98a5a', '#ddb88a', '#eadcc0'];
    for (let x = -300; x < W + 300;) {
      const bw = 300 + r() * 160, bh = 340 + r() * 300, c = _nt(cols[Math.floor(r() * cols.length)], n);
      o += `<rect x="${x}" y="${top - bh}" width="${bw}" height="${bh}" fill="${c}" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 14}" y="${top - bh - 26}" width="${bw + 28}" height="30" fill="${_nt(RM.tile, n)}" stroke="${C.ink}" stroke-width="4"/>`;
      for (let k = 14; k < bw + 14; k += 22) o += `<line x1="${x - 14 + k}" y1="${top - bh - 26}" x2="${x - 14 + k}" y2="${top - bh + 4}" stroke="${shade(_nt(RM.tile, n), -.2)}" stroke-width="3"/>`;
      const fl = Math.floor((bh - 190) / 120);
      for (let f = 0; f < fl; f++) for (let wx = x + 40; wx < x + bw - 60; wx += 90) { const lit = p.night && p.lit !== false && r() < .45; o += `<rect x="${wx}" y="${top - bh + 40 + f * 120}" width="46" height="60" fill="${lit ? '#f2b65a' : _nt('#3a2a20', n)}" stroke="${C.ink}" stroke-width="3"/>`; }
      for (let k = 0; k < 2; k++) { const sx = x + 30 + k * (bw / 2); o += `<path d="M${sx} ${top} v-130 a${bw / 4 - 30} 40 0 0 1 ${bw / 2 - 60} 0 v130 Z" fill="${_nt('#3a2a20', n)}" stroke="${C.ink}" stroke-width="3"/>`; if (p.busy !== false && r() < .6) o += `<path d="M${sx - 10} ${top - 150} h${bw / 2 - 40} l20 50 h${-(bw / 2)} Z" fill="${_nt(['#a8322c', '#c9a03a', '#3f6f8a'][Math.floor(r() * 3)], n)}" stroke="${C.ink}" stroke-width="3"/>`; if (r() < .5) o += amphora({ x: 0 }).replace(/^/, `<g transform="translate(${sx + 50} ${top}) scale(.5)">`) + '</g>'; }
      x += bw + 10;
    }
    o += pavement({ top, night: p.night, seed: p.seed });
    return o;
  }
  // domus: rich Roman town house, feet at y. w, h, night, lit, door "open", color
  function domus(p) {
    const w = p.w || 900, h = p.h || 380, n = p.night ? .55 : 0, c = _nt(p.color || '#eadcc0', n), tl = _nt(RM.tile, n);
    let o = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="${-w / 2}" y="-60" width="${w}" height="60" fill="${_nt(RM.red, n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<polygon points="${-w / 2 - 40},${-h} 0,${-h - 130} ${w / 2 + 40},${-h}" fill="${tl}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let k = -w / 2; k < w / 2; k += 30) o += `<line x1="${k}" y1="${-h}" x2="${k * .9}" y2="${-h - 120 + Math.abs(k) / (w / 2) * 118}" stroke="${shade(tl, -.2)}" stroke-width="3"/>`;
    for (const x of [-w * .36, -w * .22, w * .22, w * .36]) o += `<rect x="${x - 26}" y="${-h + 80}" width="52" height="70" fill="${p.lit ? '#f2b65a' : _nt('#3a2a20', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (const x of [-120, 120]) o += `<rect x="${x - 22}" y="${-h + 60}" width="44" height="${h - 60}" fill="${_nt(RM.marble, n)}" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 32}" y="${-h + 50}" width="64" height="18" fill="${_nt(RM.stone, n)}" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<polygon points="-160,${-h + 50} 0,${-h - 20} 160,${-h + 50}" fill="${_nt(RM.marble, n)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += p.door === 'open' ? `<rect x="-80" y="-240" width="160" height="240" fill="${p.lit ? '#f2b65a' : '#2a1d14'}" stroke="${C.ink}" stroke-width="5"/>` : `<rect x="-80" y="-240" width="160" height="240" fill="${_nt('#6b3f28', n)}" stroke="${C.ink}" stroke-width="5"/><line x1="0" y1="-240" x2="0" y2="0" stroke="${C.ink}" stroke-width="4"/><circle cx="-18" cy="-120" r="8" fill="#c9a03a"/><circle cx="18" cy="-120" r="8" fill="#c9a03a"/>`;
    if (p.night && p.lit) o += `<circle cx="0" cy="-120" r="260" fill="#f2b65a" opacity=".08"/>`;
    return o;
  }
  // atrium_in: full frame hall of a rich Roman house: red walls with painted panels, columns, pool under the open roof with a shaft of light, garden through the back. night, dawn, dark
  function atrium_in(p, S) {
    const n = p.dark ? .65 : (p.night ? .45 : 0), red = _nt(RM.red, n), ochre = _nt('#d9a86a', n), m = _nt(RM.marble, n);
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${red}"/><rect x="-500" y="560" width="${W + 1000}" height="300" fill="${shade(red, -.2)}"/><rect x="-500" y="540" width="${W + 1000}" height="22" fill="${ochre}"/>`;
    for (let x = -360; x < W + 400; x += 420) o += `<rect x="${x}" y="120" width="300" height="360" fill="none" stroke="${ochre}" stroke-width="8"/><rect x="${x + 110}" y="230" width="80" height="130" fill="${_nt('#2f5a4a', n)}" stroke="${ochre}" stroke-width="4"/><path d="M${x + 150} 250 q-24 40 0 90 q24 -50 0 -90" fill="${_nt('#c9a03a', n)}"/>`;
    // garden doorway at the back
    o += `<rect x="760" y="180" width="400" height="680" fill="${p.night || p.dark ? '#1a2a30' : (p.dawn ? '#e9c9a2' : '#a9c6d8')}" stroke="${C.ink}" stroke-width="6"/><rect x="760" y="600" width="400" height="260" fill="${_nt('#5f8a4a', n + .1)}"/><circle cx="880" cy="600" r="70" fill="${_nt('#4f7a3e', n + .1)}"/><circle cx="1050" cy="590" r="84" fill="${_nt('#4f7a3e', n + .1)}"/>`;
    // floor (mosaic) + pool
    o += `<rect x="-500" y="860" width="${W + 1000}" height="500" fill="${_nt('#cdbf9f', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let x = -480; x < W + 500; x += 60) o += `<rect x="${x}" y="872" width="30" height="30" fill="${_nt('#1d1f24', n)}" opacity=".5"/>`;
    o += `<rect x="600" y="884" width="720" height="62" fill="${m}" stroke="${C.ink}" stroke-width="5"/><rect x="624" y="894" width="672" height="42" fill="${_nt('#4f86a6', n)}"/>` + [0, 1, 2].map(i => `<path d="M${660 + i * 220 + Math.sin(S * 2 + i) * 20} ${906 + i * 10} q40 -10 80 0" stroke="#fff" stroke-width="4" opacity=".35" fill="none"/>`).join('');
    // light shaft from the roof opening
    if (!p.night && !p.dark) o += `<polygon points="700,-100 1220,-100 1360,1040 560,1040" fill="${p.dawn ? '#ffd9a0' : '#fff6d8'}" opacity="${.13 + .03 * Math.sin(S)}"/>`;
    // columns
    for (const x of [420, 1500]) o += `<rect x="${x - 45}" y="60" width="90" height="800" fill="${m}" stroke="${C.ink}" stroke-width="5"/>` + [-20, 0, 20].map(f => `<line x1="${x + f}" y1="80" x2="${x + f}" y2="840" stroke="${shade(m, -.15)}" stroke-width="4"/>`).join('') + `<rect x="${x - 62}" y="40" width="124" height="30" fill="${shade(m, -.1)}" stroke="${C.ink}" stroke-width="4"/><rect x="${x - 62}" y="850" width="124" height="20" fill="${shade(m, -.1)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-500" y="-500" width="${W + 1000}" height="540" fill="${_nt('#6b3f28', n)}"/><path d="M-500 40 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let x = -480; x < W + 500; x += 110) o += `<rect x="${x}" y="-60" width="40" height="100" fill="${shade(_nt('#6b3f28', n), -.2)}"/>`;
    if (p.night || p.dark) o += oil_lamp({ lit: true }, S).replace(/^/, '<g transform="translate(250 860)">') + '</g>';
    return o;
  }
  // kitchen_rm: full frame Roman kitchen: brick hearth with fire and the big grey pot, shelves of jars, amphorae, a drain. fire:false, pot ("full"|"empty"|false), potX, steam, night, dark
  function kitchen_rm(p, S) {
    const n = p.dark ? .68 : (p.night ? .45 : 0), wall = _nt('#c9b48a', n), px = p.potX ?? 1250;
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${wall}"/>`;
    for (let y = -20; y < 860; y += 70) for (let x = -500 + ((y / 70) % 2) * 60; x < W + 500; x += 120) o += `<rect x="${x}" y="${y}" width="116" height="66" fill="none" stroke="${shade(wall, -.12)}" stroke-width="3"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="500" fill="${_nt('#6f5a44', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    // shelf with jars
    o += `<rect x="120" y="330" width="560" height="22" fill="${_nt('#6b4a34', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 6; i++) o += `<g transform="translate(${170 + i * 90} 330) scale(.7)">${handheld('jar', 0)}</g>`;
    o += `<rect x="120" y="520" width="560" height="22" fill="${_nt('#6b4a34', n)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 4; i++) o += `<g transform="translate(${190 + i * 130} 520)">${honey_jar({ night: n }, S).replace(/^/, '<g transform="scale(.8)">')}</g></g>`;
    // amphorae on the left floor
    for (let i = 0; i < 3; i++) o += `<g transform="translate(${160 + i * 150} 900) scale(${.95 + (i % 2) * .1})">${amphora({ night: n })}</g>`;
    // hearth
    o += `<rect x="${px - 330}" y="640" width="660" height="220" fill="${_nt('#a0523a', n)}" stroke="${C.ink}" stroke-width="6"/>`;
    for (let y = 660; y < 860; y += 40) o += `<line x1="${px - 330}" y1="${y}" x2="${px + 330}" y2="${y}" stroke="${shade(_nt('#a0523a', n), -.2)}" stroke-width="3"/>`;
    o += `<rect x="${px - 350}" y="620" width="700" height="30" fill="${_nt('#8a8070', n)}" stroke="${C.ink}" stroke-width="5"/><rect x="${px - 200}" y="700" width="400" height="120" fill="#1a1208" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.fire !== false) o += g(`translate(${px} 820) scale(.75)`, fire({ size: 1, glow: true }, S));
    if (p.pot !== false) o += g(`translate(${px} 620) scale(.55)`, lead_pot({ empty: p.pot === 'empty', steam: p.steam ?? p.fire !== false, side: true }, S));
    // hood / chimney
    o += `<polygon points="${px - 360},140 ${px + 360},140 ${px + 200},-60 ${px - 200},-60" fill="${_nt('#8a7a62', n)}" stroke="${C.ink}" stroke-width="5"/>`;
    // drain
    o += `<ellipse cx="820" cy="960" rx="80" ry="22" fill="#1a1208" stroke="${C.ink}" stroke-width="4"/>` + [-40, 0, 40].map(x => `<line x1="${820 + x}" y1="942" x2="${820 + x}" y2="978" stroke="#5a5048" stroke-width="5"/>`).join('');
    if (p.night || p.dark) o += `<circle cx="${px}" cy="760" r="420" fill="#ff9a3a" opacity="${p.fire !== false ? .12 + .04 * Math.sin(S * 7) : 0}"/>`;
    return o;
  }
  // lead_pot: the big grey cooking pot. As a close-up (centre) or small (side:true). empty, steam, scratch 0..1 (a shiny silver streak under the soot, animProps), pour (tipped, syrup runs out), syrup colour
  function lead_pot(p, S) {
    const sy = p.syrup || '#5a1e1a', k = clamp(p.scratch ?? 0, 0, 1);
    let o = '';
    const body = `<path d="M-300 -260 Q-340 60 -200 160 L200 160 Q340 60 300 -260 Z" fill="${RM.lead}" stroke="${C.ink}" stroke-width="10"/><path d="M-250 -200 Q-280 40 -170 120" stroke="#b9bec4" stroke-width="16" fill="none" opacity=".45"/>` +
      `<path d="M-300 -60 Q0 0 300 -60 L300 30 Q0 90 -300 30 Z" fill="#3a3a3e" opacity=".55"/>` +
      `<ellipse cy="-260" rx="320" ry="60" fill="#6f747a" stroke="${C.ink}" stroke-width="10"/>${p.empty ? `<ellipse cy="-252" rx="280" ry="44" fill="#3a3c40"/>` : `<ellipse cy="-250" rx="280" ry="44" fill="${sy}"/><ellipse cx="-80" cy="-258" rx="90" ry="12" fill="#fff" opacity=".12"/>`}` +
      [-1, 1].map(s => `<path d="M${s * 310} -220 q${s * 90} 20 ${s * 70} 110" stroke="${C.ink}" stroke-width="26" fill="none"/><path d="M${s * 310} -220 q${s * 90} 20 ${s * 70} 110" stroke="#6f747a" stroke-width="14" fill="none"/>`).join('');
    const scratch = k > 0 ? `<path d="M-120 -20 L${-120 + 260 * k} ${-20 + 30 * k}" stroke="#f4f7fa" stroke-width="22" stroke-linecap="round"/><path d="M-120 -20 L${-120 + 260 * k} ${-20 + 30 * k}" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>${k > .9 ? `<g transform="translate(${-120 + 260 * k} ${-20 + 30 * k})" opacity="${.5 + .5 * Math.abs(Math.sin(S * 8))}">${[0, 60, 120].map(a => `<line x1="0" y1="-40" x2="0" y2="40" stroke="#fff" stroke-width="6" transform="rotate(${a})"/>`).join('')}</g>` : ''}` : '';
    if (p.pour) {
      o += g('rotate(-38) translate(60 0)', body + scratch);
      o += `<path d="M-260 -160 Q-380 -40 -330 400" stroke="${sy}" stroke-width="40" fill="none" stroke-linecap="round"/><path d="M-270 -150 Q-370 -40 -320 400" stroke="#fff" stroke-width="6" fill="none" opacity=".2"/>`;
    } else o += body + scratch;
    if (p.steam) for (let i = 0; i < 4; i++) { const t = (S * .5 + i / 4) % 1; o += `<path d="M${-150 + i * 100 + Math.sin(S * 2 + i) * 20} ${-320 - t * 300} q-30 -40 0 -80" stroke="#f2f2f0" stroke-width="${18 - t * 10}" fill="none" opacity="${(.5 * (1 - t)).toFixed(2)}" stroke-linecap="round"/>`; }
    return o;
  }
  // amphora: tall clay wine jar, feet at y. color, night, lying
  function amphora(p) {
    const c = _nt(p.color || '#b5653a', p.night || 0);
    const a = `<path d="M-14 0 L-30 -40 Q-70 -140 -46 -230 L-22 -260 L-22 -300 L22 -300 L22 -260 L46 -230 Q70 -140 30 -40 L14 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M-22 -290 q-46 10 -40 50 M22 -290 q46 10 40 50" stroke="${C.ink}" stroke-width="7" fill="none"/><path d="M-40 -200 Q-50 -140 -30 -80" stroke="#fff" stroke-width="6" opacity=".18" fill="none"/>`;
    return p.lying ? g('translate(0 -50) rotate(-90)', a) : a;
  }
  // oil_lamp: clay oil lamp with a flame, feet at y (on a bronze stand unless stand:false). lit
  function oil_lamp(p, S) {
    const st = p.stand !== false, y0 = st ? -300 : 0, fl = 1 + .15 * Math.sin(S * 19);
    let o = st ? `<line x1="0" y1="0" x2="0" y2="-300" stroke="#8a6a2a" stroke-width="10"/><path d="M-50 0 L0 -40 L50 0" stroke="#8a6a2a" stroke-width="8" fill="none"/><rect x="-40" y="-306" width="80" height="10" fill="#8a6a2a"/>` : '';
    o += `<path d="M-50 ${y0 - 6} Q-50 ${y0 - 40} 0 ${y0 - 40} Q40 ${y0 - 40} 70 ${y0 - 24} L70 ${y0 - 12} Q30 ${y0 - 4} -50 ${y0 - 6} Z" fill="#b5653a" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.lit !== false) o += `<circle cx="70" cy="${y0 - 40}" r="150" fill="#ffcf5a" opacity=".13"/><ellipse cx="70" cy="${y0 - 44}" rx="${9 * fl}" ry="${20 * fl}" fill="#ffcf5a"/><ellipse cx="70" cy="${y0 - 40}" rx="4" ry="9" fill="#fff6c8"/>`;
    return o;
  }
  // honey_jar: small round clay jar with a cloth lid, feet at y. label (letter painted on it), mark (a white chalk mark), glow
  function honey_jar(p) {
    const c = _nt('#c98a4a', p.night || 0);
    let o = `<path d="M-60 0 Q-100 -70 -60 -130 L-40 -150 L40 -150 L60 -130 Q100 -70 60 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M-50 -150 Q0 -180 50 -150 L44 -134 L-44 -134 Z" fill="${_nt('#efe2b8', p.night || 0)}" stroke="${C.ink}" stroke-width="3"/><line x1="-46" y1="-140" x2="46" y2="-140" stroke="#a5423a" stroke-width="5"/>`;
    o += `<path d="M-30 -20 Q0 -10 30 -20" stroke="#f5c842" stroke-width="6" fill="none" opacity=".7"/>`;
    if (p.mark) o += `<path d="M-20 -90 l40 0 M0 -110 l0 40" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`;
    if (p.glow) o += `<circle cy="-80" r="170" fill="#f5c842" opacity=".12"/>`;
    return o;
  }
  // flask: small grey clay flask (close-up-able), feet at y. pour (tipped, grey syrup runs down), poisonColor
  function flask(p) {
    const f = `<path d="M-40 0 Q-70 -50 -40 -100 L-16 -120 L-16 -170 L16 -170 L16 -120 L40 -100 Q70 -50 40 0 Z" fill="#6f747a" stroke="${C.ink}" stroke-width="5"/><rect x="-22" y="-186" width="44" height="20" rx="6" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><path d="M-30 -80 Q-40 -50 -26 -20" stroke="#fff" stroke-width="5" opacity=".2" fill="none"/>`;
    if (!p.pour) return f;
    return g('rotate(-120) translate(0 60)', f.replace(/<rect x="-22"[^>]*\/>/, '')) + `<path d="M-130 -20 Q-150 60 -140 220" stroke="${p.poisonColor || '#7a7470'}" stroke-width="22" fill="none" stroke-linecap="round"/>`;
  }
  // couch: Roman bed-couch (lectus), feet at y. color (cushion), w, night
  function couch(p) {
    const w = p.w || 560, n = p.night ? .45 : 0, wd = _nt('#6b4a34', n), c = _nt(p.color || '#a8322c', n);
    return `<rect x="${-w / 2}" y="-150" width="${w}" height="60" rx="14" fill="${c}" stroke="${C.ink}" stroke-width="5"/><rect x="${-w / 2}" y="-100" width="${w}" height="26" fill="${wd}" stroke="${C.ink}" stroke-width="4"/>` +
      [-w / 2 + 20, w / 2 - 20].map(x => `<rect x="${x - 12}" y="-80" width="24" height="80" fill="${wd}" stroke="${C.ink}" stroke-width="4"/>`).join('') +
      `<path d="M${-w / 2 - 10} -110 Q${-w / 2 - 50} -230 ${-w / 2 + 40} -240 L${-w / 2 + 50} -150 Z" fill="${wd}" stroke="${C.ink}" stroke-width="4"/><rect x="${-w / 2 + 20}" y="-196" width="130" height="56" rx="24" fill="${_nt('#efe9dc', n)}" stroke="${C.ink}" stroke-width="4"/>`;
  }
  // roman_room: full frame bedroom: painted wall, high small window, couch bed, oil lamp. night, dark, couch:false, couchX, lampX, windowSky
  function roman_room(p, S) {
    const n = p.dark ? .65 : (p.night ? .45 : 0), wall = _nt('#e8d6b0', n), cx = p.couchX ?? 1100;
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1400" fill="${wall}"/><rect x="-500" y="560" width="${W + 1000}" height="300" fill="${_nt('#c98a5a', n)}"/><rect x="-500" y="546" width="${W + 1000}" height="16" fill="${_nt(RM.red, n)}"/>`;
    for (let x = -300; x < W + 300; x += 520) o += `<path d="M${x} 360 q60 -70 120 0 t120 0 t120 0" stroke="${_nt('#5f8a4a', n)}" stroke-width="8" fill="none"/><circle cx="${x + 60}" cy="330" r="12" fill="${_nt(RM.red, n)}"/><circle cx="${x + 300}" cy="330" r="12" fill="${_nt(RM.red, n)}"/>`;
    const wx = p.windowX ?? 520; o += `<rect x="${wx - 90}" y="120" width="180" height="140" fill="${p.night || p.dark ? '#0c1220' : '#a9c6d8'}" stroke="${C.ink}" stroke-width="6"/><line x1="${wx}" y1="120" x2="${wx}" y2="260" stroke="${C.ink}" stroke-width="6"/><line x1="${wx - 90}" y1="190" x2="${wx + 90}" y2="190" stroke="${C.ink}" stroke-width="6"/>`;
    if (p.night || p.dark) o += `<circle cx="${wx + 40}" cy="160" r="16" fill="#e8ecf2"/>`;
    o += `<rect x="-500" y="860" width="${W + 1000}" height="500" fill="${_nt('#a89a80', n)}"/><path d="M-500 860 H${W + 500}" stroke="${C.ink}" stroke-width="5"/>`;
    if (p.couch !== false) o += g(`translate(${cx} 900)`, couch({ night: p.night || p.dark }));
    o += g(`translate(${p.lampX ?? 400} 900)`, oil_lamp({ lit: true }, S));
    if (p.night || p.dark) o += `<rect x="-500" y="-500" width="${W + 1000}" height="1600" fill="#000" opacity="${p.dark ? .25 : .1}"/>`;
    return o;
  }
  // peristyle: full frame inner garden with a colonnade, bushes, a fountain. night, moon
  function peristyle(p, S) {
    const n = p.night ? .55 : 0, m = _nt(RM.marble, n);
    let o = `<rect x="-500" y="-500" width="${W + 1000}" height="1100" fill="${p.night ? '#0c1220' : '#a9c6d8'}"/>`;
    if (p.night) o += stars({ seed: 11, count: 80 }, S) + g('translate(1500 140)', moon({ r: 40 }));
    o += `<rect x="-500" y="430" width="${W + 1000}" height="300" fill="${_nt(RM.red, n)}"/><rect x="-500" y="400" width="${W + 1000}" height="36" fill="${_nt(RM.tile, n)}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let x = -200; x < W + 200; x += 260) o += `<rect x="${x - 24}" y="436" width="48" height="300" fill="${shade(m, -.05)}" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<rect x="-500" y="720" width="${W + 1000}" height="800" fill="${_nt('#6f9a4a', n)}"/><path d="M-500 720 H${W + 500}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 7; i++) { const x = -100 + i * 340; o += `<ellipse cx="${x}" cy="760" rx="120" ry="60" fill="${_nt('#4f7a3e', n)}" stroke="${C.ink}" stroke-width="4"/>`; }
    o += `<path d="M-500 1000 Q960 900 ${W + 500} 1000" stroke="${_nt('#cdbf9f', n)}" stroke-width="90" fill="none"/>`;
    o += g(`translate(${p.fountainX ?? 1560} 880) scale(.8)`, fountain({ night: p.night }, S));
    for (const x of [120, 1800]) o += `<rect x="${x - 50}" y="-100" width="100" height="1200" fill="${m}" stroke="${C.ink}" stroke-width="5"/>` + [-22, 0, 22].map(f => `<line x1="${x + f}" y1="-80" x2="${x + f}" y2="1100" stroke="${shade(m, -.15)}" stroke-width="4"/>`).join('');
    return o;
  }
  // fountain: stone basin with a spout and running water, feet at y. night, street (a street fountain with a carved face)
  function fountain(p, S) {
    const n = p.night ? .5 : 0, c = _nt(RM.stone, n);
    let o = '';
    if (p.street) o += `<rect x="-70" y="-300" width="140" height="200" fill="${c}" stroke="${C.ink}" stroke-width="5"/><circle cx="0" cy="-230" r="40" fill="${shade(c, -.1)}" stroke="${C.ink}" stroke-width="4"/><circle cx="-14" cy="-240" r="6" fill="${C.ink}"/><circle cx="14" cy="-240" r="6" fill="${C.ink}"/><ellipse cx="0" cy="-206" rx="10" ry="8" fill="${C.ink}"/>`;
    else o += `<rect x="-14" y="-240" width="28" height="140" fill="${c}" stroke="${C.ink}" stroke-width="4"/><ellipse cx="0" cy="-240" rx="50" ry="14" fill="${c}" stroke="${C.ink}" stroke-width="4"/>`;
    const sx = 0, sy = p.street ? -206 : -250;
    o += `<path d="M${sx} ${sy} Q${p.street ? 40 : 0} ${sy + 40} ${p.street ? 50 : 0} -80" stroke="#bfe0f5" stroke-width="16" fill="none" opacity=".85"/>`;
    o += `<path d="M-200 -100 L200 -100 L170 0 L-170 0 Z" fill="${c}" stroke="${C.ink}" stroke-width="5"/><ellipse cx="0" cy="-100" rx="200" ry="26" fill="${_nt('#4f86a6', n)}" stroke="${C.ink}" stroke-width="5"/>`;
    for (let i = 0; i < 3; i++) { const k = (S * .8 + i / 3) % 1; o += `<ellipse cx="${p.street ? 50 : 0}" cy="-100" rx="${20 + k * 120}" ry="${4 + k * 14}" fill="none" stroke="#fff" stroke-width="3" opacity="${(.6 * (1 - k)).toFixed(2)}"/>`; }
    return o;
  }
  // litter: curtained Roman litter carried on poles, feet at y. color, open 0..1 (curtain pulled back), hand (a small hand holds the curtain), face (person props of who sits inside), bearers:false
  function litter(p, S) {
    const c = p.color || '#7a2f5a', op = clamp(p.open ?? 0, 0, 1);
    let o = `<line x1="-420" y1="-260" x2="420" y2="-260" stroke="#5b4433" stroke-width="20" stroke-linecap="round"/>`;
    if (p.bearers !== false) for (const x of [-340, 340]) o += g(`translate(${x} 0) scale(1.05)`, person({ tunic: '#8a7a5a', legs: '#6b5a44', hair: '#2a1d14', pose: 'walk', facing: 'right' }, S + x));
    o += `<rect x="-240" y="-470" width="480" height="230" fill="#5b4433" stroke="${C.ink}" stroke-width="5"/><path d="M-270 -470 L0 -560 L270 -470 Z" fill="${c}" stroke="${C.ink}" stroke-width="5"/>`;
    o += `<rect x="-210" y="-450" width="420" height="190" fill="#1a1012"/>`;
    if (p.face) o += g('translate(0 -180) scale(.62)', person(Object.assign({}, p.face, { pose: 'sit' }), S));
    const cw = 210 * (1 - op * .75);
    o += `<rect x="-210" y="-450" width="${cw}" height="190" fill="${c}" stroke="${C.ink}" stroke-width="4"/>` + [0, 1, 2, 3].map(i => `<line x1="${-210 + (i + .5) * cw / 4}" y1="-446" x2="${-210 + (i + .5) * cw / 4}" y2="-264" stroke="${shade(c, -.25)}" stroke-width="5"/>`).join('');
    o += `<rect x="0" y="-450" width="210" height="190" fill="${c}" stroke="${C.ink}" stroke-width="4"/>` + [0, 1, 2, 3].map(i => `<line x1="${(i + .5) * 52}" y1="-446" x2="${(i + .5) * 52}" y2="-264" stroke="${shade(c, -.25)}" stroke-width="5"/>`).join('');
    if (p.hand) o += `<g transform="translate(${-210 + cw} -360)"><ellipse rx="20" ry="26" fill="#f1d9bf" stroke="${C.ink}" stroke-width="3"/><path d="M8 -20 l18 -6 M10 -6 l20 -2 M10 8 l18 2" stroke="${C.ink}" stroke-width="3"/></g>`;
    return o;
  }
  // wax_tablet: close-up (centre) of a wooden writing tablet with wax. lines [text], drawing 0..1 (a mountain with smoke scratched into the wax, animProps), word (big word under the drawing), wordAt 0..1
  function wax_tablet(p, S) {
    const dr = clamp(p.drawing ?? 0, 0, 1);
    let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="${p.bg || '#3a2a20'}"/>`;
    o += `<rect x="-620" y="-400" width="1240" height="800" rx="26" fill="#a0764a" stroke="${C.ink}" stroke-width="10"/><rect x="-560" y="-340" width="1120" height="680" rx="10" fill="#2f2620" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < 6; i++) o += `<line x1="-600" y1="${-360 + i * 150}" x2="-580" y2="${-360 + i * 150}" stroke="#5b4433" stroke-width="8"/>`;
    const sc = '#e8d8b0';
    (p.lines || []).forEach((t, i) => { o += `<text x="-500" y="${-230 + i * 90}" font-family="Anton" font-size="70" fill="${sc}" letter-spacing="4">${esc(t)}</text>`; });
    if (dr > 0) {
      const L = 1400;
      o += `<path d="M-400 160 L-120 -200 L-40 -120 L60 -230 L420 160" stroke="${sc}" stroke-width="12" fill="none" stroke-linejoin="round" stroke-dasharray="${L}" stroke-dashoffset="${L * (1 - Math.min(1, dr * 1.6))}"/>`;
      if (dr > .6) { const k = (dr - .6) / .4; for (let i = 0; i < 4; i++) o += `<circle cx="${-30 + Math.sin(i * 2) * 40 + i * 24}" cy="${-262 - i * 34}" r="${(22 + i * 10) * k}" fill="none" stroke="${sc}" stroke-width="9"/>`; }
    }
    if (p.word && (p.wordAt ?? 0) <= dr) o += `<text x="0" y="290" font-family="Anton" font-size="120" fill="${sc}" text-anchor="middle" letter-spacing="10">${esc(p.word)}</text>`;
    if (p.stylus) o += `<line x1="520" y1="420" x2="${-40 + 460 * (1 - dr)}" y2="${-120 + 200 * (1 - dr)}" stroke="#c9a03a" stroke-width="18" stroke-linecap="round"/>`;
    return o;
  }
  // rome_map: close-up (centre) map of Italy: pins [{x,y,label,color}] (map units, Rome ≈ [-40,-40], Pompeii ≈ [120,80]), smoke (little volcano puff at Vesuvius), title
  function rome_map(p, S) {
    let o = `<rect x="-1000" y="-600" width="2000" height="1200" fill="#4f86a6"/>`;
    for (let i = 0; i < 12; i++) o += `<path d="M${-900 + (i * 173) % 1800} ${-500 + (i * 211) % 1000} q20 -10 40 0 q20 10 40 0" stroke="#6fa0bc" stroke-width="5" fill="none"/>`;
    const it = [[-420, -560], [-260, -520], [-120, -470], [-60, -380], [-80, -300], [-30, -200], [60, -110], [180, -20], [260, 60], [330, 150], [420, 190], [470, 250], [430, 300], [360, 280], [380, 380], [330, 470], [270, 460], [260, 380], [200, 300], [150, 200], [60, 130], [-30, 40], [-120, -60], [-200, -170], [-300, -260], [-400, -330], [-480, -420], [-560, -480], [-620, -560]];
    o += `<path d="M-1000 -600 L-1000 -560 L${it.map(q => q.join(' ')).join(' L')} L-1000 -560 Z M-1000 -600 H1000 V-560 H-620 Z" fill="#d9c79a" stroke="${C.ink}" stroke-width="7" stroke-linejoin="round"/>`;
    o += `<path d="M-1000 -600 H1000 V-520 Q400 -560 -100 -520 Q-500 -540 -1000 -520 Z" fill="#d9c79a" stroke="${C.ink}" stroke-width="6"/>`;
    o += `<path d="M300 520 L520 480 L560 560 L360 600 Z" fill="#d9c79a" stroke="${C.ink}" stroke-width="6"/>`;
    if (p.smoke) { o += `<path d="M96 96 l24 -40 l24 40 Z" fill="#6b5a4a" stroke="${C.ink}" stroke-width="4"/>`; for (let i = 0; i < 4; i++) { const k = (S * .4 + i / 4) % 1; o += `<circle cx="${120 + k * 40}" cy="${52 - k * 160}" r="${12 + k * 40}" fill="#4a4a50" opacity="${(.7 * (1 - k)).toFixed(2)}"/>`; } }
    (p.pins || []).forEach(q => { const b = Math.abs(Math.sin(S * 4)) * 10, col = q.color || '#c9262d'; o += `<circle cx="${q.x}" cy="${q.y}" r="${22 + b}" fill="${col}" opacity=".25"/><path d="M${q.x} ${q.y} l-20 -42 a24 24 0 1 1 40 0 Z" fill="${col}" stroke="${C.ink}" stroke-width="5"/>`; if (q.label) o += `<rect x="${q.x + 40}" y="${q.y - 60}" width="${q.label.length * 30 + 40}" height="64" rx="10" fill="#1d1f24"/><text x="${q.x + 60}" y="${q.y - 14}" font-family="Anton" font-size="44" fill="#f5c842" letter-spacing="3">${esc(q.label)}</text>`; });
    if (p.title) o += `<text x="-560" y="420" font-family="Anton" font-size="64" fill="#f2f6f9" letter-spacing="4">${esc(p.title)}</text>`;
    return o;
  }
  // coins: a pile of coins / falling coins, feet at y. n, falling (coins drop from above), gold
  function coins(p, S) {
    const r = rng(p.seed || 9), col = p.gold ? '#e3b93a' : '#c9ced2', n = p.n || 14; let o = '';
    for (let i = 0; i < n; i++) { const x = (r() - .5) * 180, y = -i * 9 - r() * 10; o += `<ellipse cx="${x * (1 - i / n)}" cy="${y}" rx="40" ry="12" fill="${col}" stroke="${C.ink}" stroke-width="3"/>`; }
    if (p.falling) for (let i = 0; i < 5; i++) { const k = (S * 1.5 + i / 5) % 1; o += `<ellipse cx="${(i - 2) * 50}" cy="${-500 + k * 420}" rx="${36 * Math.abs(Math.cos(S * 6 + i))}" ry="36" fill="${col}" stroke="${C.ink}" stroke-width="3"/>`; }
    return o;
  }
  // ===== 1906 San Francisco (story 014, Could You Survive) =====
  // victorian_row: row of wooden bay-window houses (feet at y=0). seed, count, bw, night, dark, lit, tilt (max lean°), crack 0..1, burning 0..1, burnSet [indices], smoke (index, chimney smoke), chimneyFire (index), broken (index: chimney gone)
  function victorian_row(p, S) {
    const r = rng(p.seed || 5), n = p.count || 5, bw = p.bw || 360; let o = '', x = -n * bw / 2;
    const cols = ['#d98a7a', '#8fb3a8', '#e3c27a', '#a99ac4', '#7fa0c0', '#e0a0b0', '#b7c48a', '#c9a27a'];
    for (let i = 0; i < n; i++) {
      const w = bw - 14, h = 430 + r() * 110, base = cols[Math.floor(r() * cols.length)];
      const c = p.night ? shade(base, -0.55) : (p.dark ? shade(base, -0.35) : base), trim = p.night ? '#5a5a62' : '#f4efe4';
      const lean = p.tilt ? (r() - .5) * 2 * p.tilt : 0, gable = r() < .5, lit = p.lit && r() < .75;
      const wc = lit ? '#f3d27a' : (p.night ? '#141820' : '#4f6672');
      let h1 = `<rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${c}" stroke="${C.ink}" stroke-width="4"/>`;
      for (let yy = -h + 26; yy < -8; yy += 26) h1 += `<line x1="${-w / 2 + 4}" y1="${yy}" x2="${w / 2 - 4}" y2="${yy}" stroke="${shade(c, -0.12)}" stroke-width="2"/>`;
      const chx = w / 2 - 70;
      if (p.broken !== i) h1 += `<rect x="${chx}" y="${-h - 86}" width="36" height="76" fill="#9a4a3a" stroke="${C.ink}" stroke-width="3"/><rect x="${chx - 4}" y="${-h - 92}" width="44" height="12" fill="#7a3a2e" stroke="${C.ink}" stroke-width="2"/>`;
      else h1 += `<path d="M${chx} ${-h - 10} L${chx} ${-h - 34} L${chx + 14} ${-h - 24} L${chx + 24} ${-h - 40} L${chx + 36} ${-h - 20} L${chx + 36} ${-h - 10} Z" fill="#9a4a3a" stroke="${C.ink}" stroke-width="3"/>`;
      h1 += `<rect x="${-w / 2 - 10}" y="${-h - 22}" width="${w + 20}" height="24" fill="${trim}" stroke="${C.ink}" stroke-width="3"/>`;
      for (let k = 0; k < 8; k++) h1 += `<rect x="${-w / 2 + 6 + k * (w - 12) / 8}" y="${-h + 2}" width="10" height="14" fill="${trim}" stroke="${C.ink}" stroke-width="1.5"/>`;
      if (gable) h1 += `<path d="M${-w / 2 + 6} ${-h - 22} L${-w * .05} ${-h - 110} L${w * .18} ${-h - 22} Z" fill="${shade(c, -0.08)}" stroke="${C.ink}" stroke-width="4"/><circle cx="${-w * .06}" cy="${-h - 56}" r="15" fill="${trim}" stroke="${C.ink}" stroke-width="3"/>`;
      if (p.smoke === i) h1 += g(`translate(${chx + 18} ${-h - 90}) scale(.55)`, smoke({}, S));
      if (p.chimneyFire === i) h1 += g(`translate(${chx + 18} ${-h - 88})`, _flames(80, 110, S, i + 4));
      const bx = -w / 2 + 22, bw2 = w * .46;
      for (const fy of [-h + 56, -h / 2 + 10]) {
        h1 += `<path d="M${bx} ${fy} L${bx + bw2} ${fy} L${bx + bw2 - 14} ${fy + 156} L${bx + 14} ${fy + 156} Z" fill="${shade(c, .1)}" stroke="${C.ink}" stroke-width="3"/>`;
        for (let k = 0; k < 3; k++) h1 += `<rect x="${bx + 18 + k * (bw2 - 36) / 3}" y="${fy + 18}" width="${(bw2 - 36) / 3 - 10}" height="114" fill="${wc}" stroke="${trim}" stroke-width="4"/>`;
        h1 += `<rect x="${bx - 6}" y="${fy - 8}" width="${bw2 + 12}" height="12" fill="${trim}" stroke="${C.ink}" stroke-width="2"/>`;
      }
      const dx = w * .16;
      h1 += `<rect x="${dx - 6}" y="${-h + 78}" width="84" height="126" fill="${wc}" stroke="${trim}" stroke-width="6"/>`;
      h1 += `<rect x="${dx}" y="-196" width="72" height="156" fill="${shade(c, -0.42)}" stroke="${C.ink}" stroke-width="3"/><rect x="${dx - 12}" y="-212" width="96" height="16" fill="${trim}" stroke="${C.ink}" stroke-width="2"/><circle cx="${dx + 58}" cy="-118" r="5" fill="#c9a03a"/>`;
      for (let s = 0; s < 3; s++) h1 += `<rect x="${dx - 12 - s * 10}" y="${-40 + s * 14}" width="${96 + s * 20}" height="14" fill="#b9b2a4" stroke="${C.ink}" stroke-width="2"/>`;
      if (p.crack) h1 += `<path d="M${-w * .02} ${-h} l26 86 l-38 60 l46 96 l-26 80" stroke="${C.ink}" stroke-width="6" fill="none" opacity="${p.crack}"/>`;
      const burn = p.burning && (!p.burnSet || p.burnSet.includes(i)) ? p.burning : 0;
      if (burn) { h1 += g(`translate(0 ${-h - 10})`, _flames(w * 1.1, 290 * burn, S, i + 3)); if (burn > .4) h1 += g(`translate(${-w * .2} ${-h / 2 + 150})`, _flames(w * .45, 150 * burn, S, i + 9, 3)); }
      o += g(`translate(${(x + bw / 2).toFixed(1)} 0) rotate(${lean.toFixed(2)})`, h1);
      x += bw;
    }
    o += `<rect x="${-n * bw / 2 - 80}" y="-4" width="${n * bw + 160}" height="30" fill="${p.night ? '#3a3a40' : '#a9a49a'}" stroke="${C.ink}" stroke-width="3"/>`;
    return o;
  }
  // cobble_street: full-frame cobblestone street with cable-car rails. top, dark, rails:false, crack 0..1 (animProps, a crack opens across the street), seed
  function cobble_street(p) {
    const y = p.top ?? 900, c = p.dark ? '#3a3834' : '#8a8478', r = rng(p.seed || 12);
    let o = `<rect x="-400" y="${y}" width="${W + 800}" height="${H - y + 400}" fill="${c}"/>`;
    for (let row = 0; row < 9; row++) { const yy = y + 12 + row * (row + 3) * 4.5, sz = 12 + row * 5; for (let xx = -320 + (row % 2) * sz; xx < W + 320; xx += sz * 2.3) o += `<ellipse cx="${(xx + r() * 6).toFixed(1)}" cy="${yy.toFixed(1)}" rx="${sz}" ry="${(sz * .42).toFixed(1)}" fill="${shade(c, (r() - .5) * .22)}" stroke="${shade(c, -0.3)}" stroke-width="2"/>`; }
    if (p.rails !== false) for (const dx of [-70, 70]) o += `<path d="M${W / 2 + dx * .5} ${y} L${W / 2 + dx * 6} ${H + 300}" stroke="#5a5a5e" stroke-width="9"/>`;
    const k = p.crack || 0;
    if (k > 0) {
      const pts = []; for (let xx = -200, i = 0; xx <= W + 200; xx += 110, i++) pts.push([xx, y + 70 + r() * 90 + (i % 2) * 30]);
      const m = Math.max(2, Math.ceil(k * pts.length)), seg = pts.slice(0, m);
      const d = 'M' + seg.map(q => q.map(v => v.toFixed(0)).join(' ')).join(' L');
      o += `<path d="${d}" stroke="#141210" stroke-width="${(10 + k * 30).toFixed(0)}" fill="none" stroke-linejoin="round"/><path d="${d}" stroke="${shade(c, .25)}" stroke-width="3" fill="none" transform="translate(0 -${(6 + k * 14).toFixed(0)})"/>`;
    }
    return o;
  }
  // falling_bricks: full-frame overlay of bricks raining down + dust. x0, x1, top, ground, count, seed, dust:false
  function falling_bricks(p, S) {
    const r = rng(p.seed || 21), x0 = p.x0 ?? 200, x1 = p.x1 ?? 1700, top = p.top ?? -100, gr = p.ground ?? 900; let o = '';
    if (p.dust !== false) for (let i = 0; i < 9; i++) o += `<circle cx="${(x0 + i * (x1 - x0) / 8).toFixed(0)}" cy="${gr - 30}" r="${(90 + 30 * Math.sin(S * 2 + i)).toFixed(0)}" fill="#b9ad98" opacity=".38"/>`;
    for (let i = 0; i < (p.count || 24); i++) { const x = x0 + r() * (x1 - x0), sp = .8 + r() * .8, ph = r(), k = (S * sp + ph) % 1, yy = top + k * k * (gr - top), rot = S * 220 * sp + i * 40; o += `<g transform="translate(${x.toFixed(1)} ${yy.toFixed(1)}) rotate(${rot.toFixed(0)})"><rect x="-24" y="-12" width="48" height="24" fill="${r() < .5 ? '#a5523e' : '#8a3f30'}" stroke="${C.ink}" stroke-width="3"/></g>`; }
    return o;
  }
  // milk_wagon: enclosed dairy wagon pulled by a horse (feet at y=0, faces right). moving, sign, cans (n on the back step), horse:false, rear (horse rears up), horseColor, driver (person props, sits on the seat), spill
  function milk_wagon(p, S) {
    const sp = p.moving ? S * 4 : 0;
    const wheel = (x, rr) => g(`translate(${x} ${-rr}) rotate(${(sp * 57).toFixed(1)})`, `<circle r="${rr}" fill="none" stroke="#3a2a20" stroke-width="10"/>${[0, 45, 90, 135].map(a => `<line x1="${(Math.cos(a * Math.PI / 180) * -rr).toFixed(1)}" y1="${(Math.sin(a * Math.PI / 180) * -rr).toFixed(1)}" x2="${(Math.cos(a * Math.PI / 180) * rr).toFixed(1)}" y2="${(Math.sin(a * Math.PI / 180) * rr).toFixed(1)}" stroke="#3a2a20" stroke-width="5"/>`).join('')}<circle r="10" fill="#c9a03a"/>`);
    let o = '';
    if (p.driver) o += g('translate(150 -176) scale(.8)', person(Object.assign({ pose: 'sit', facing: 'right' }, p.driver), S));
    o += `<rect x="-310" y="-420" width="380" height="262" rx="10" fill="${p.color || '#f1ece0'}" stroke="${C.ink}" stroke-width="5"/><rect x="-322" y="-440" width="404" height="28" rx="8" fill="#2f5a7a" stroke="${C.ink}" stroke-width="4"/>`;
    o += `<text x="-120" y="-268" font-family="Anton" font-size="60" fill="#2f5a7a" text-anchor="middle" letter-spacing="3">${esc(p.sign || 'DAIRY')}</text><rect x="-260" y="-236" width="280" height="8" fill="#2f5a7a"/>`;
    o += `<rect x="-330" y="-166" width="520" height="24" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="100" y="-250" width="100" height="18" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><line x1="120" y1="-232" x2="120" y2="-166" stroke="#5b4433" stroke-width="8"/>`;
    const nc = p.cans ?? 3; for (let i = 0; i < nc; i++) o += g(`translate(${-300 + i * 58} -166) scale(.42)`, milk_can({}, S));
    o += wheel(-210, 82) + wheel(70, 64) + `<line x1="190" y1="-160" x2="360" y2="-176" stroke="#5b4433" stroke-width="10"/>`;
    if (p.spill) o += `<ellipse cx="-150" cy="4" rx="${(200 * p.spill).toFixed(0)}" ry="${(18 * p.spill).toFixed(0)}" fill="#f6f4ee" stroke="${C.ink}" stroke-width="2"/>`;
    if (p.horse !== false) o += g(`translate(500 0) scale(.82)${p.rear ? ' rotate(-20 -100 0)' : ''}`, horse({ color: p.horseColor || '#8a5a3a', run: p.moving || p.rear }, S));
    return o;
  }
  // milk_can: tall dairy can (feet at y=0). tipped (lying, opening to the right), spill 0..1, pour (tilted, white stream)
  function milk_can(p, S) {
    const body = `<path d="M-40 0 L-40 -110 Q-40 -130 -22 -140 L-22 -170 L22 -170 L22 -140 Q40 -130 40 -110 L40 0 Z" fill="#c9ced2" stroke="${C.ink}" stroke-width="4"/><rect x="-28" y="-186" width="56" height="18" rx="6" fill="#aab0b6" stroke="${C.ink}" stroke-width="3"/><line x1="-40" y1="-60" x2="40" y2="-60" stroke="#8a9096" stroke-width="5"/><path d="M-30 -150 Q-54 -150 -50 -124" stroke="${C.ink}" stroke-width="5" fill="none"/><path d="M-26 -100 L-26 -20" stroke="#eef1f3" stroke-width="8" opacity=".6"/>`;
    let o = '';
    if (p.spill) o += `<ellipse cx="${p.tipped ? 230 : 0}" cy="4" rx="${(130 * p.spill).toFixed(0)}" ry="${(18 * p.spill).toFixed(0)}" fill="#f6f4ee" stroke="${C.ink}" stroke-width="2"/>`;
    if (p.tipped) o += g('translate(0 -40) rotate(90)', body);
    else if (p.pour) o += g('rotate(60 40 0)', body) + `<path d="M181 -128 Q${(214 + Math.sin(S * 9) * 6).toFixed(1)} -70 226 0" stroke="#f6f4ee" stroke-width="18" fill="none" stroke-linecap="round"/>`;
    else o += body;
    return o;
  }
  // hydrant: 1906 street hydrant (feet at y=0). open (cap off), gush (water), color
  function hydrant(p, S) {
    const c = p.color || '#3a4650';
    let o = `<rect x="-50" y="-30" width="100" height="30" fill="${shade(c, -0.2)}" stroke="${C.ink}" stroke-width="4"/><rect x="-38" y="-226" width="76" height="196" rx="10" fill="${c}" stroke="${C.ink}" stroke-width="4"/><path d="M-46 -226 Q0 -280 46 -226 Z" fill="${shade(c, .12)}" stroke="${C.ink}" stroke-width="4"/><rect x="-11" y="-298" width="22" height="30" fill="${shade(c, -0.2)}" stroke="${C.ink}" stroke-width="3"/><rect x="-38" y="-190" width="76" height="12" fill="${shade(c, -0.25)}"/>`;
    o += `<rect x="38" y="-164" width="40" height="44" rx="6" fill="${shade(c, -0.1)}" stroke="${C.ink}" stroke-width="4"/>`;
    if (!p.open) o += `<circle cx="86" cy="-142" r="22" fill="${shade(c, -0.05)}" stroke="${C.ink}" stroke-width="4"/>`;
    else {
      o += `<circle cx="80" cy="-142" r="15" fill="#141414" stroke="${C.ink}" stroke-width="3"/>`;
      if (p.gush) o += `<path d="M90 -150 Q300 ${-200 + Math.sin(S * 8) * 10} 460 0" stroke="#8fc0e0" stroke-width="30" fill="none" opacity=".85"/>`;
      else { const k = (S * 1.1) % 1; o += `<ellipse cx="82" cy="${(-128 + k * 124).toFixed(1)}" rx="6" ry="10" fill="#7fb0d0" opacity="${(1 - k).toFixed(2)}"/>`; }
    }
    return o;
  }
  // blast: dynamite explosion (centre at ground point x/y). k 0..1 (animProps; default loops), size, seed
  function blast(p, S) {
    const k = p.k ?? ((S * .6) % 1), s = p.size || 1, r = rng(p.seed || 4); let o = '';
    if (k < .25) o += `<circle r="${((260 + 900 * k) * s).toFixed(0)}" fill="#fff6c8" opacity="${((1 - k * 4) * .85).toFixed(2)}"/>`;
    o += _flames(520 * s * (.5 + k), 440 * s * Math.max(0, 1 - k * 1.1), S, 11);
    for (let i = 0; i < 8; i++) { const a = -Math.PI * (i + .5) / 8, d = (80 + 320 * k) * s; o += `<circle cx="${(Math.cos(a) * d).toFixed(0)}" cy="${(Math.sin(a) * d * .8 - 110 * k * s).toFixed(0)}" r="${((90 + 150 * k) * s).toFixed(0)}" fill="${i % 2 ? '#6a625a' : '#8a8074'}" opacity="${(.85 * (1 - k * .55)).toFixed(2)}"/>`; }
    for (let i = 0; i < 10; i++) { const a = -Math.PI * (.08 + .84 * r()), d = (160 + 560 * r()) * k * s, x = Math.cos(a) * d, yy = Math.sin(a) * d + 700 * k * k * s * .5, rot = (k * 700 * r()).toFixed(0); o += `<rect x="${(x - 32).toFixed(0)}" y="${(yy - 9).toFixed(0)}" width="64" height="18" fill="#6a4a3a" stroke="${C.ink}" stroke-width="3" transform="rotate(${rot} ${x.toFixed(0)} ${yy.toFixed(0)})"/>`; }
    return o;
  }
  // city_hall: 1906 San Francisco City Hall with its tall dome (feet at y=0). w, ruin (walls broken, dome = bare steel skeleton), burning 0..1, smoke, night
  function city_hall(p, S) {
    const c = p.night ? '#6a665e' : '#d8cfba', w = p.w || 1100; let o = '';
    if (!p.ruin) {
      o += `<rect x="${-w / 2}" y="-300" width="${w}" height="300" fill="${c}" stroke="${C.ink}" stroke-width="5"/>`;
      for (let i = 0; i < 12; i++) { const x = -w / 2 + 40 + i * (w - 80) / 11; o += `<rect x="${(x - 12).toFixed(0)}" y="-262" width="24" height="232" fill="${shade(c, .14)}" stroke="${C.ink}" stroke-width="2"/>`; if (i < 11) o += `<rect x="${(x + 20).toFixed(0)}" y="-220" width="${((w - 80) / 11 - 40).toFixed(0)}" height="90" fill="${p.night ? '#1a1e26' : '#5a6872'}"/>`; }
      o += `<rect x="${-w / 2 - 14}" y="-322" width="${w + 28}" height="26" fill="${shade(c, -0.1)}" stroke="${C.ink}" stroke-width="4"/>`;
      o += `<rect x="-160" y="-530" width="320" height="210" fill="${c}" stroke="${C.ink}" stroke-width="5"/>`; for (let i = 0; i < 8; i++) o += `<rect x="${-142 + i * 40}" y="-510" width="16" height="170" fill="${shade(c, .16)}"/>`;
      o += `<path d="M-180 -530 Q-180 -770 0 -790 Q180 -770 180 -530 Z" fill="${p.night ? '#6a6a60' : '#bca86e'}" stroke="${C.ink}" stroke-width="5"/><path d="M-120 -560 Q-100 -720 0 -760" stroke="${shade('#bca86e', .3)}" stroke-width="8" fill="none" opacity=".6"/><rect x="-26" y="-852" width="52" height="66" fill="${c}" stroke="${C.ink}" stroke-width="3"/><circle cy="-866" r="20" fill="#c9a03a" stroke="${C.ink}" stroke-width="3"/>`;
    } else {
      const r = rng(7); let d = `M${-w / 2} 0`; for (let i = 0; i <= 16; i++) d += ` L${(-w / 2 + i * w / 16).toFixed(0)} ${(-(60 + r() * 210)).toFixed(0)}`; d += ` L${w / 2} 0 Z`;
      o += `<path d="${d}" fill="${shade(c, -0.25)}" stroke="${C.ink}" stroke-width="5"/>`;
      for (let i = 0; i < 10; i++) { const x = -w / 2 + 60 + i * (w - 120) / 9, h = 80 + r() * 200; o += `<rect x="${(x - 12).toFixed(0)}" y="${(-h).toFixed(0)}" width="24" height="${h.toFixed(0)}" fill="${shade(c, -0.1)}" stroke="${C.ink}" stroke-width="2"/>`; }
      o += `<path d="M-190 0 L-190 -300 L-120 -330 L-40 -300 L40 -336 L120 -300 L190 -330 L190 0 Z" fill="${shade(c, -0.32)}" stroke="${C.ink}" stroke-width="5"/>`;
      for (let i = 0; i < 9; i++) { const x = -160 + i * 40; o += `<line x1="${x}" y1="-320" x2="${x}" y2="-530" stroke="#2f2f32" stroke-width="8"/>`; }
      o += `<rect x="-166" y="-536" width="332" height="16" fill="none" stroke="#2f2f32" stroke-width="8"/>`;
      for (let i = 0; i < 7; i++) { const x = -176 + 352 * i / 6; o += `<path d="M${x.toFixed(0)} -530 Q${(x * .7).toFixed(0)} -750 0 -790" stroke="#2f2f32" stroke-width="9" fill="none"/>`; }
      o += `<path d="M-168 -620 Q0 -668 168 -620" stroke="#2f2f32" stroke-width="7" fill="none"/><path d="M-128 -708 Q0 -740 128 -708" stroke="#2f2f32" stroke-width="7" fill="none"/><rect x="-26" y="-852" width="52" height="66" fill="none" stroke="#2f2f32" stroke-width="7"/>`;
    }
    if (p.burning) { const b = p.burning; o += g(`translate(${-w * .28} -300)`, _flames(w * .45, 300 * b, S, 3)) + g(`translate(${w * .28} -300)`, _flames(w * .45, 260 * b, S, 6)) + g('translate(0 -530)', _flames(320, 280 * b, S, 9)); }
    if (p.smoke) o += g('translate(0 -640)', smoke({}, S)) + g('translate(-360 -320) scale(.8)', smoke({}, S + 2));
    return o;
  }
  // sf_map: map of San Francisco, 1906 (centre 960,544). step 0..3 (burned area), pins [{x,y,label}], you [x,y], vanness (yellow line), ferry (route to Oakland), labels [{t,x,y,size,color}], title, epicenter (ring at the Golden Gate)
  function sf_map(p, S) {
    const st = p.step || 0;
    let o = `<rect x="-760" y="-440" width="1520" height="880" rx="18" fill="#5f8aa6" stroke="${C.ink}" stroke-width="6"/>`;
    for (let i = 0; i < 14; i++) o += `<path d="M${-700 + (i * 197) % 1400} ${-380 + (i * 131) % 760} q20 -10 40 0 q20 10 40 0" stroke="#7fa6bd" stroke-width="5" fill="none"/>`;
    o += `<path d="M-760 440 L-760 -40 L-610 -60 L-600 -250 L-560 -300 L-470 -330 L-300 -320 L-120 -360 L60 -350 L220 -380 L330 -360 L390 -300 L430 -190 L470 -110 L440 0 L470 120 L450 260 L480 440 Z" fill="#e9dcb4" stroke="${C.ink}" stroke-width="6" stroke-linejoin="round"/>`;
    o += `<path d="M640 -440 L760 -440 L760 440 L610 440 L650 200 L620 -20 L660 -250 Z" fill="#e9dcb4" stroke="${C.ink}" stroke-width="5"/><text x="700" y="120" font-family="Anton" font-size="34" fill="#3a2a1c" text-anchor="middle" transform="rotate(90 700 120)">OAKLAND</text>`;
    o += `<rect x="-560" y="40" width="470" height="80" rx="10" fill="#8fae6a" stroke="${C.ink}" stroke-width="3"/><text x="-325" y="92" font-family="Anton" font-size="30" fill="#2f4a2a" text-anchor="middle">GOLDEN GATE PARK</text>`;
    o += `<path d="M-560 -290 L-300 -310 L-300 -200 L-560 -190 Z" fill="#8fae6a" stroke="${C.ink}" stroke-width="3"/><text x="-430" y="-236" font-family="Anton" font-size="30" fill="#2f4a2a" text-anchor="middle">PRESIDIO</text>`;
    o += `<text x="-620" y="-380" font-family="Anton" font-size="34" fill="#e6eef3">GOLDEN GATE</text><text x="-700" y="300" font-family="Anton" font-size="38" fill="#e6eef3" transform="rotate(-90 -700 300)">PACIFIC OCEAN</text><text x="545" y="-60" font-family="Anton" font-size="34" fill="#e6eef3" text-anchor="middle" transform="rotate(90 545 -60)">THE BAY</text>`;
    o += `<path d="M445 -150 L-140 300" stroke="#8a7454" stroke-width="12"/><text x="120" y="120" font-family="Anton" font-size="28" fill="#5a4a34" transform="rotate(-38 120 120)">MARKET ST</text>`;
    const areas = ['', 'M260 -150 L420 -200 L460 -110 L420 0 L300 40 L220 -40 Z M0 60 L60 40 L80 100 L20 120 Z',
      'M90 -350 L220 -380 L330 -360 L390 -300 L430 -190 L470 -110 L440 0 L460 110 L300 180 L120 200 L0 150 L-20 60 L80 20 L90 -120 Z',
      'M50 -350 L220 -380 L330 -360 L390 -300 L430 -190 L470 -110 L440 0 L470 120 L450 250 L220 280 L40 260 L-40 160 L-60 60 L40 0 L50 -150 Z'];
    if (st) o += `<path d="${areas[Math.min(st, 3)]}" fill="#d0402a" opacity="${(.5 + .08 * Math.sin(S * 4)).toFixed(2)}" stroke="#a52a2a" stroke-width="4"/>`;
    if (p.vanness) o += `<path d="M80 -350 L80 60" stroke="#f5c842" stroke-width="12" stroke-dasharray="26 14"/><text x="60" y="-250" font-family="Anton" font-size="32" fill="#3a2a1c" text-anchor="end">VAN NESS AVE</text>`;
    if (p.ferry) o += `<path d="M450 -150 Q540 -200 630 -120" stroke="#f2f6f9" stroke-width="10" stroke-dasharray="24 14" fill="none"/><polygon points="650,-105 606,-116 628,-146" fill="#f2f6f9"/>`;
    if (p.epicenter) { const k = (S * .8) % 1; for (let i = 0; i < 3; i++) { const kk = (k + i / 3) % 1; o += `<circle cx="-560" cy="-380" r="${(30 + kk * 360).toFixed(0)}" fill="none" stroke="#c9262d" stroke-width="8" opacity="${(1 - kk).toFixed(2)}"/>`; } }
    for (const l of (p.labels || [])) o += `<text x="${l.x}" y="${l.y}" font-family="Anton" font-size="${l.size || 40}" fill="${l.color || '#3a2a1c'}" text-anchor="middle">${esc(l.t)}</text>`;
    (p.pins || []).forEach(q => { const b = Math.abs(Math.sin(S * 4)) * 10, col = q.color || '#c9262d'; o += `<circle cx="${q.x}" cy="${q.y}" r="${22 + b}" fill="${col}" opacity=".25"/><path d="M${q.x} ${q.y} l-20 -42 a24 24 0 1 1 40 0 Z" fill="${col}" stroke="${C.ink}" stroke-width="5"/>`; if (q.label) o += `<rect x="${q.x + 34}" y="${q.y - 62}" width="${q.label.length * 27 + 36}" height="60" rx="10" fill="#1d1f24"/><text x="${q.x + 52}" y="${q.y - 18}" font-family="Anton" font-size="40" fill="#f5c842" letter-spacing="2">${esc(q.label)}</text>`; });
    if (p.you) o += `<circle cx="${p.you[0]}" cy="${p.you[1]}" r="18" fill="#f5c842" stroke="${C.ink}" stroke-width="5"/><text x="${p.you[0]}" y="${p.you[1] - 32}" font-family="Anton" font-size="40" fill="${C.ink}" text-anchor="middle">YOU</text>`;
    if (p.title) o += `<rect x="-740" y="330" width="${p.title.length * 34 + 40}" height="90" rx="12" fill="#1d1f24" opacity=".85"/><text x="-720" y="396" font-family="Anton" font-size="60" fill="#f2f6f9" letter-spacing="3">${esc(p.title)}</text>`;
    return o;
  }
  // tents: row of white refugee tents (feet at y=0). count, seed, night
  function tents(p) {
    const r = rng(p.seed || 8), n = p.count || 6; let o = '';
    for (let i = 0; i < n; i++) { const x = -((n - 1) / 2) * 260 + i * 260 + (r() - .5) * 40, s = .8 + r() * .4; o += g(`translate(${x.toFixed(0)} 0) scale(${s.toFixed(2)})`, `<path d="M-120 0 L0 -160 L120 0 Z" fill="${p.night ? '#8a8a80' : '#efe9d8'}" stroke="${C.ink}" stroke-width="4"/><path d="M-18 0 L0 -160 L18 0 Z" fill="${p.night ? '#3a3a36' : '#8a7a5a'}" stroke="${C.ink}" stroke-width="3"/><line x1="0" y1="-160" x2="0" y2="-188" stroke="${C.ink}" stroke-width="5"/><line x1="-120" y1="0" x2="-170" y2="10" stroke="${C.ink}" stroke-width="2"/><line x1="120" y1="0" x2="170" y2="10" stroke="${C.ink}" stroke-width="2"/>`); }
    return o;
  }
  // ferry: side-wheel bay ferry (waterline at y=0, bow right). crowd (true|n heads on the top deck), smoke:false, name, moving
  function ferry(p, S) {
    const c = p.color || '#f1ece0'; let o = '';
    if (p.smoke !== false) o += g('translate(70 -430)', smoke({}, S));
    o += `<path d="M-540 -40 L540 -40 L480 24 L-490 24 Z" fill="#2a2e34" stroke="${C.ink}" stroke-width="5"/><rect x="-510" y="-166" width="1020" height="126" fill="${c}" stroke="${C.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 14; i++) o += `<rect x="${-480 + i * 70}" y="-144" width="44" height="48" fill="#4f6672" stroke="${C.ink}" stroke-width="2"/>`;
    o += `<rect x="-390" y="-262" width="780" height="96" fill="${c}" stroke="${C.ink}" stroke-width="4"/><rect x="-410" y="-278" width="820" height="18" fill="#7a2f2f" stroke="${C.ink}" stroke-width="3"/><rect x="48" y="-430" width="52" height="154" fill="#2a2e34" stroke="${C.ink}" stroke-width="3"/><rect x="44" y="-436" width="60" height="14" fill="#a52a2a"/>`;
    o += `<text x="-250" y="-202" font-family="Anton" font-size="36" fill="#7a2f2f" letter-spacing="2">${esc(p.name || 'OAKLAND FERRY')}</text>`;
    const rot = p.moving ? S * 90 : 0;
    o += `<path d="M-170 -40 A160 160 0 0 1 170 -40 Z" fill="${shade(c, -0.1)}" stroke="${C.ink}" stroke-width="4"/>` + g(`translate(0 -40) rotate(${rot.toFixed(0)})`, [0, 30, 60, 90, 120, 150].map(a => `<line x1="${(Math.cos(a * Math.PI / 180) * -150).toFixed(0)}" y1="${(Math.sin(a * Math.PI / 180) * -150).toFixed(0)}" x2="${(Math.cos(a * Math.PI / 180) * 150).toFixed(0)}" y2="${(Math.sin(a * Math.PI / 180) * 150).toFixed(0)}" stroke="${shade(c, -0.35)}" stroke-width="5"/>`).join(''));
    if (p.crowd) { const r = rng(5), n = p.crowd === true ? 22 : p.crowd; for (let i = 0; i < n; i++) { const x = -370 + i * (740 / n), cc = ['#f1d9bf', '#e6c2a0', '#d4a983'][i % 3]; o += `<rect x="${(x - 13).toFixed(0)}" y="-300" width="26" height="22" fill="${['#5a6a7a', '#7a4a3a', '#3a3a48', '#6b7a4a'][i % 4]}"/><circle cx="${x.toFixed(0)}" cy="${(-312 - r() * 8).toFixed(0)}" r="15" fill="${cc}" stroke="${C.ink}" stroke-width="2"/>`; } }
    return o;
  }
  // cask: wooden wine cask lying in a cradle (feet at y=0). open (smashed, red wine pours), spill 0..1
  function cask(p, S) {
    const c = '#8a5a32'; let o = '';
    if (p.spill) o += `<ellipse cx="120" cy="4" rx="${(200 * p.spill).toFixed(0)}" ry="${(20 * p.spill).toFixed(0)}" fill="#6a1a2a" stroke="${C.ink}" stroke-width="2"/>`;
    o += `<path d="M-130 0 L-100 -60 L100 -60 L130 0 Z" fill="#5b4433" stroke="${C.ink}" stroke-width="3"/><rect x="-170" y="-250" width="340" height="200" rx="90" fill="${c}" stroke="${C.ink}" stroke-width="5"/>`;
    for (const x of [-110, -50, 50, 110]) o += `<line x1="${x}" y1="-246" x2="${x}" y2="-54" stroke="#3a3a3a" stroke-width="8"/>`;
    for (let yy = -220; yy < -70; yy += 30) o += `<line x1="-160" y1="${yy}" x2="160" y2="${yy}" stroke="${shade(c, -0.2)}" stroke-width="2"/>`;
    if (p.open) o += `<path d="M150 -160 L180 -180 L175 -140 L195 -120 L160 -118 Z" fill="#1a0a10" stroke="${C.ink}" stroke-width="3"/><path d="M180 -140 Q${(230 + Math.sin(S * 9) * 6).toFixed(1)} -90 240 0" stroke="#8a1a2a" stroke-width="22" fill="none" stroke-linecap="round"/>`;
    else o += `<rect x="166" y="-140" width="30" height="16" fill="#c9a03a" stroke="${C.ink}" stroke-width="2"/>`;
    return o;
  }
  // plank_desk: a plank across two barrels used as a bank counter (feet at y=0). sign, coins:false, papers:false
  function plank_desk(p, S) {
    const bar = x => `<rect x="${x - 70}" y="-230" width="140" height="230" rx="30" fill="#8a5a32" stroke="${C.ink}" stroke-width="4"/><line x1="${x - 70}" y1="-180" x2="${x + 70}" y2="-180" stroke="#3a3a3a" stroke-width="8"/><line x1="${x - 70}" y1="-50" x2="${x + 70}" y2="-50" stroke="#3a3a3a" stroke-width="8"/>`;
    let o = bar(-260) + bar(260) + `<rect x="-400" y="-262" width="800" height="32" fill="#b08a5a" stroke="${C.ink}" stroke-width="4"/>`;
    if (p.papers !== false) o += `<rect x="-160" y="-278" width="120" height="16" fill="#fbf8ee" stroke="${C.ink}" stroke-width="2" transform="rotate(-4 -100 -270)"/><rect x="60" y="-278" width="100" height="16" fill="#fbf8ee" stroke="${C.ink}" stroke-width="2"/>`;
    if (p.coins !== false) o += g('translate(260 -262) scale(.6)', coins({ n: 8, gold: true }, S));
    if (p.sign !== false) o += `<line x1="-360" y1="-262" x2="-360" y2="-520" stroke="#5b4433" stroke-width="10"/><rect x="-560" y="-600" width="400" height="90" rx="6" fill="#efe2b8" stroke="${C.ink}" stroke-width="4"/><text x="-360" y="-540" font-family="Anton" font-size="46" fill="#3a2a1c" text-anchor="middle">${esc(p.sign || 'BANK OF ITALY')}</text>`;
    return o;
  }
  // stove_in: full-frame 1906 kitchen with an iron stove and a brick chimney. night, dark, fire (stove lit), crack 0..1 (animProps), wallFire 0..1 (animProps, flames out of the crack), pan (eggs), kettle, window:false, view "dawn"|"smoke"|"day"
  function stove_in(p, S) {
    const wall = p.dark ? '#4a3a30' : '#c9b48a'; let o = `<rect x="-300" y="-300" width="2520" height="1700" fill="${wall}"/>`;
    for (let x = -300; x < 2220; x += 90) o += `<rect x="${x}" y="-300" width="30" height="1160" fill="${shade(wall, -0.07)}"/>`;
    o += `<rect x="-300" y="860" width="2520" height="600" fill="${p.dark ? '#3a2a20' : '#8a6a45'}"/>`; for (let x = -300; x < 2220; x += 120) o += `<line x1="${x}" y1="860" x2="${x - 40}" y2="1400" stroke="${C.ink}" stroke-width="2" opacity=".35"/>`;
    if (p.window !== false) { const v = p.view || 'dawn', vc = v === 'smoke' ? ['#6a5a50', '#a07060'] : v === 'day' ? ['#a9c6d8', '#e4ecef'] : ['#6c7d98', '#e9c9a2']; o += `<rect x="1420" y="220" width="340" height="400" fill="${vc[1]}" stroke="${C.ink}" stroke-width="6"/><rect x="1420" y="220" width="340" height="200" fill="${vc[0]}" opacity=".7"/>${v === 'smoke' ? g('translate(1590 600) scale(.7)', smoke({}, S)) : ''}<line x1="1590" y1="220" x2="1590" y2="620" stroke="#f4efe4" stroke-width="10"/><line x1="1420" y1="420" x2="1760" y2="420" stroke="#f4efe4" stroke-width="10"/><rect x="1400" y="610" width="380" height="26" fill="#f4efe4" stroke="${C.ink}" stroke-width="3"/>`; }
    o += `<rect x="660" y="-300" width="240" height="880" fill="#9a4a3a" stroke="${C.ink}" stroke-width="4"/>`; for (let yy = -280; yy < 580; yy += 40) { o += `<line x1="660" y1="${yy}" x2="900" y2="${yy}" stroke="#7a3a2e" stroke-width="3"/>`; for (let x = 660 + ((yy / 40) % 2 ? 0 : 40); x < 900; x += 80) o += `<line x1="${x}" y1="${yy}" x2="${x}" y2="${yy + 40}" stroke="#7a3a2e" stroke-width="3"/>`; }
    const k = p.crack || 0; if (k) o += `<path d="M780 -300 L800 -120 L760 20 L810 160 L770 300" stroke="#141210" stroke-width="${(6 + k * 12).toFixed(0)}" fill="none" opacity="${Math.min(1, k * 1.5).toFixed(2)}" stroke-linejoin="round"/>`;
    const wf = p.wallFire || 0; if (wf) { o += g('translate(790 320)', _flames(300 * (.4 + wf), 320 * wf, S, 5)); o += g('translate(790 60)', _flames(220 * wf, 240 * wf, S, 8)); o += `<rect x="-300" y="-300" width="2520" height="1700" fill="#ff7a2a" opacity="${(.12 * wf).toFixed(2)}"/>`; }
    o += `<rect x="770" y="420" width="30" height="170" fill="#2a2a2e" stroke="${C.ink}" stroke-width="3"/>`;
    o += `<rect x="560" y="590" width="440" height="40" fill="#2a2a2e" stroke="${C.ink}" stroke-width="4"/><rect x="580" y="630" width="400" height="200" fill="#34343a" stroke="${C.ink}" stroke-width="4"/><rect x="620" y="670" width="150" height="120" rx="6" fill="${p.fire ? '#ff8c2a' : '#24242a'}" stroke="${C.ink}" stroke-width="4"/>${p.fire ? `<rect x="640" y="690" width="110" height="80" fill="#ffd25a" opacity="${(.5 + .3 * Math.sin(S * 12)).toFixed(2)}"/>` : ''}<rect x="810" y="670" width="140" height="120" rx="6" fill="#24242a" stroke="${C.ink}" stroke-width="4"/><rect x="590" y="830" width="30" height="40" fill="#2a2a2e"/><rect x="940" y="830" width="30" height="40" fill="#2a2a2e"/>`;
    if (p.pan !== false) o += `<ellipse cx="680" cy="586" rx="90" ry="16" fill="#1d1f24"/><line x1="770" y1="584" x2="860" y2="576" stroke="#1d1f24" stroke-width="10"/>${p.pan === 'eggs' ? `<ellipse cx="650" cy="578" rx="30" ry="9" fill="#fbf8ee"/><circle cx="650" cy="576" r="9" fill="#f5b82a"/><ellipse cx="712" cy="580" rx="28" ry="9" fill="#fbf8ee"/><circle cx="712" cy="578" r="9" fill="#f5b82a"/>` : ''}`;
    if (p.kettle) o += `<path d="M900 590 L900 530 Q940 500 980 530 L980 590 Z" fill="#6a6e74" stroke="${C.ink}" stroke-width="4"/><path d="M900 550 L860 520" stroke="#6a6e74" stroke-width="10"/>`;
    if (p.fire) o += `<rect x="-300" y="-300" width="2520" height="1700" fill="#ff9a3a" opacity=".06"/>`;
    return o;
  }
  const ASSETS = { rope_ladder, silo, barn, bridge, silo_top, silo_inside, sac_closeup, talker, knife, rope_closeup, photo, photo_row, handprints, coal_map, bed, nightstand, curtains, house_stairs, doorway, daywalker, block, garage, river, field, mud_drawing, notebook, window_closeup, barrel, lid, beacon, radio_glow, sky, stars, sun, moon, cloud, skyline, ground, house, tower, tree, fence, barricade, room, stairwell, rooftop, hero, creature, horde, car, item, fire, smoke, nest, arm_closeup, footprints, puddle, bigtext, clockface, rect, person, cottage, church, manor, well, cauldron, rat, rats, fleas, cart, ship, sea, palisade, hut_in, hall_in, wound_closeup, hands_wash, hill_barn, crowd, crosses, hills, parchment, storefronts, plank_street, firestorm, embers, courthouse, water_tower, waterworks, horse, steamer, lamppost, lantern, cow, headstone, open_grave, fire_map, ruins, home, lawn, suburb_road, plank_fence, dig_hole, camp_lamp, sandbags, beams, pickup, police_car, mailbox, note_paper, envelopes, binocs, peephole, fence_gap, bedroom_in, kitchen_in, tunnel_in, tunnel_wall, house_plan, phone_view, cutaway, sink_pit, dustcloud, van, yard_sign, living_in, armchair, tea_table, mars_ground, mars_sky, earth_dot, dome, solar_array, rover, capsule, lander, parachute, hab_in, greenhouse_in, airlock_in, dust_storm, gauge, console_screen, mars_map, oxy_machine, radio_set, helmet_view, fjord, knarr, deck, longhouse, longhouse_in, fog, compass_bowl, lodestone, raven, ice_coast, north_map, viking_gear, liner, iceberg, crows_nest, boat_deck, lifeboat, cabin_in, corridor_in, wireless_in, rocket, atlantic_map, debris, floater, deckchair, attic_glow, attic_in, hospital_in, bus_stop, ambulance, morse_strip, laptop, old_photo, table_set, newspapers, walker, desert, pyramid, palm, mud_houses, bread_beer, canopy, sledge, gang, pour_closeup, rope_triangle, star_trails, wall_mark, passage_in, egypt_map, ramp_slope, rope_fray, ocean_bg, sea_station, octopus, octo_eye, porthole, station_in, fish_school, ghost_net, minisub, support_ship, buoy, light_cone, hose, egg_den, rain, earth_dam, flood_wall, flood_water, stone_bridge, roof_raft, locomotive, telegraph_in, valley_map, parlor_in, barbed_wire, truck_cab, pond, door_in, floor_prints, cam_feed, ice_bg, aurora, blizzard, polar_station, refuge_hut, flag_line, penguin_chick, emperor, huddle, penguin_line, polar_egg, ski_plane, polar_in, gen_room, ant_map, shackles, slave_block, roman_temple, pavement, roman_street, domus, atrium_in, kitchen_rm, lead_pot, amphora, oil_lamp, honey_jar, flask, couch, roman_room, peristyle, fountain, litter, wax_tablet, rome_map, coins, victorian_row, cobble_street, falling_bricks, milk_wagon, milk_can, hydrant, blast, city_hall, sf_map, tents, ferry, cask, plank_desk, stove_in };
  const FULLFRAME = new Set(['cobble_street', 'falling_bricks', 'stove_in', 'pavement', 'roman_street', 'atrium_in', 'kitchen_rm', 'roman_room', 'peristyle', 'ice_bg', 'aurora', 'blizzard', 'polar_in', 'gen_room', 'truck_cab', 'pond', 'door_in', 'floor_prints', 'cam_feed', 'desert', 'star_trails', 'passage_in', 'ramp_slope', 'sky', 'stars', 'skyline', 'ground', 'room', 'stairwell', 'rooftop', 'horde', 'rect', 'river', 'field', 'silo_top', 'silo_inside', 'sea', 'hut_in', 'hall_in', 'crowd', 'hills', 'plank_street', 'firestorm', 'embers', 'lawn', 'suburb_road', 'binocs', 'peephole', 'fence_gap', 'bedroom_in', 'kitchen_in', 'tunnel_in', 'tunnel_wall', 'phone_view', 'cutaway', 'living_in', 'mars_ground', 'mars_sky', 'hab_in', 'greenhouse_in', 'airlock_in', 'dust_storm', 'helmet_view', 'fjord', 'deck', 'longhouse_in', 'fog', 'ice_coast', 'boat_deck', 'cabin_in', 'corridor_in', 'wireless_in', 'debris', 'attic_in', 'hospital_in', 'ocean_bg', 'porthole', 'station_in', 'fish_school', 'rain', 'flood_wall', 'flood_water', 'telegraph_in', 'parlor_in', 'barbed_wire']);

  // ---------- animation ----------
  // element: {type, x, y, scale, rot, opacity, ...props, anim:[{prop,from,to,t0,t1,ease}], loop:{bob,shake,flicker,pulse}}
  function val(el, prop, t, def) {
    let v = el[prop] ?? def;
    for (const a of (el.anim || [])) if (a.prop === prop) {
      const t0 = a.t0 ?? 0, t1 = a.t1 ?? 1, k = clamp((t - t0) / Math.max(1e-6, t1 - t0), 0, 1);
      if (t >= t0) v = lerp(a.from ?? v, a.to, (ease[a.ease || 'inout'])(k));
    }
    return v;
  }
  function drawEl(el, t, S) {
    const fn = ASSETS[el.type]; if (!fn) return '';
    let x = val(el, 'x', t, FULLFRAME.has(el.type) ? 0 : W / 2), y = val(el, 'y', t, FULLFRAME.has(el.type) ? 0 : GROUND);
    let sc = val(el, 'scale', t, 1), rot = val(el, 'rot', t, 0), op = val(el, 'opacity', t, 1);
    const L = el.loop || {};
    if (L.bob) y += Math.sin(S * (L.speed || 3)) * L.bob;
    if (L.shake) { x += Math.sin(S * 53) * L.shake; y += Math.cos(S * 47) * L.shake; }
    if (L.flicker) op *= 0.75 + 0.25 * Math.abs(Math.sin(S * 17) * Math.sin(S * 5.3));
    if (L.pulse) sc *= 1 + L.pulse * Math.sin(S * (L.speed || 3));
    if (op <= 0.001) return '';
    const props = Object.assign({}, el); if (el.animProps) for (const k of el.animProps) props[k] = val(el, k, t, el[k]);
    const flip = el.flip ? ' scale(-1 1)' : '';
    return `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot}) scale(${sc})${flip}" opacity="${op.toFixed(3)}">${fn(props, S)}</g>`;
  }

  let SCENE = null;
  window.setScene = function (spec) { SCENE = spec; };
  window.draw = function (t, S) {
    _id = 0;
    const sc = SCENE || { elements: [] }, cam = sc.camera || {};
    const z = lerp((cam.zoom || [1, 1.05])[0], (cam.zoom || [1, 1.05])[1], ease.inout(t));
    const pan = cam.pan || [[0, 0], [0, 0]]; const px = lerp(pan[0][0], pan[1][0], ease.inout(t)), py = lerp(pan[0][1], pan[1][1], ease.inout(t));
    const fx = (cam.focus || [W / 2, H / 2])[0], fy = (cam.focus || [W / 2, H / 2])[1];
    let shake = ''; if (cam.shake) { shake = `translate(${(Math.sin(S * 61) * cam.shake).toFixed(1)} ${(Math.cos(S * 53) * cam.shake).toFixed(1)})`; }
    let body = (sc.elements || []).map(el => drawEl(el, t, S)).join('');
    let tint = sc.tint ? `<rect width="${W}" height="${H}" fill="${sc.tint[0]}" opacity="${sc.tint[1]}"/>` : '';
    const vig = `<defs><radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="${sc.vignette ?? 0.35}"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#vig)"/>`;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <g transform="${shake} translate(${fx + px} ${fy + py}) scale(${z}) translate(${-fx} ${-fy})">${body}</g>${tint}${vig}</svg>`;
    document.getElementById('stage').innerHTML = svg;
    // HUD
    const lab = document.getElementById('label'); lab.textContent = sc.label || ''; lab.style.display = sc.label ? 'block' : 'none';
    const ov = document.getElementById('overlay'); const ot = sc.overlay;
    ov.classList.toggle('hook', !!sc.hookBig);
    const oat = sc.overlayAt ?? 0.15;
    if (ot && t >= oat) { ov.textContent = ot; ov.style.display = 'block';
      if (sc.hookBig) { const k = clamp(S * 5, 0, 1); const j = S < 0.6 ? Math.sin(S * 90) * 6 * (1 - S / 0.6) : 0;
        ov.style.transform = `translate(-50%, -50%) translateX(${j.toFixed(1)}px) scale(${(1.35 - 0.35 * ease.out(k)).toFixed(3)})`; ov.style.opacity = 1; }
      else { const k = clamp((t - oat) * 8, 0, 1); ov.style.transform = `translateX(-50%) scale(${0.85 + 0.15 * ease.out(k)})`; ov.style.opacity = k; } }
    else ov.style.display = 'none';
    return true;
  };
  window.ASSET_NAMES = Object.keys(ASSETS);
})();
