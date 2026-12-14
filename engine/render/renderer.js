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
    if (pose === 'point') ra = -90;
    if (pose === 'hold') ra = -60;
    if (pose === 'crouch') { bob = 40; }
    if (pose === 'sit') { bob = 46; la = 20; ra = -40; }
    if (pose === 'raise') { ra = -140; }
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
        ${pose === 'crouch' ? leg(40, -8) + leg(-40, 8) : pose === 'sit' ? leg(80, -8) + leg(70, 8) : leg(ll, -8) + leg(rl, 8)}
        <rect x="-44" y="-150" width="30" height="78" rx="8" fill="${C.pack}" stroke="${C.ink}" stroke-width="4"/>
        <rect x="-26" y="-160" width="52" height="${pose === 'crouch' ? 120 : 162}" rx="12" fill="${C.hero_hoodie}" stroke="${C.ink}" stroke-width="4" transform="translate(0 ${pose === 'crouch' ? 0 : 0})"/>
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
  function rect(p) { return `<rect x="${p.x0 || 0}" y="${p.y0 || 0}" width="${p.w || W}" height="${p.h || H}" fill="${p.color || '#000'}" opacity="${p.opacity ?? 1}"/>`; }

  // ---------- Ep6+ assets ----------
  function daywalker(p, S) {
    // the newborn: small, smooth grey, no eyes/nose/mouth. poses: stand, walk, run, raise, climb
    const pose = p.pose || 'stand', f = p.facing === 'left' ? -1 : 1, sp = p.speed || 6, col = p.color || '#a3a7ae', dk = shade(col, -0.25);
    let ll = 0, rl = 0, la = 14, ra = -14, bob = 0, lean = 0;
    if (pose === 'walk' || pose === 'run') { const a = Math.sin(S * sp) * (pose === 'run' ? 34 : 20); ll = a; rl = -a; la = -a; ra = a; bob = -Math.abs(Math.sin(S * sp)) * 5; lean = pose === 'run' ? 12 : 3; }
    if (pose === 'raise') ra = 135 - Math.sin(S * 1.2) * 4;
    if (pose === 'raise_left') la = -170;
    const lim = (a, len, w) => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * len}" y2="${Math.cos(a * Math.PI / 180) * len}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    const lim2 = (a, len, w) => `<line x1="0" y1="0" x2="${Math.sin(a * Math.PI / 180) * len}" y2="${Math.cos(a * Math.PI / 180) * len}" stroke="${C.ink}" stroke-width="${w + 5}" stroke-linecap="round"/>` + lim(a, len, w);
    return `<g transform="scale(${f} 1)"><g transform="translate(0 ${bob}) rotate(${lean} 0 -70)">
      <g transform="translate(-7 -70)">${lim2(ll, 70, 11)}</g><g transform="translate(7 -70)">${lim2(rl, 70, 11)}</g>
      <path d="M-22 -70 Q-26 -150 0 -158 Q26 -150 22 -70 Z" fill="${col}" stroke="${C.ink}" stroke-width="3"/>
      <g transform="translate(-14 -140)">${lim2(la, 74, 9)}</g><g transform="translate(14 -140)">${lim2(ra, 74, 9)}</g>
      <g transform="translate(0 -196)"><ellipse rx="34" ry="40" fill="${col}" stroke="${C.ink}" stroke-width="3"/><ellipse cx="-10" cy="-14" rx="9" ry="12" fill="#fff" opacity=".18"/><path d="M-14 22 Q0 26 14 22" stroke="${dk}" stroke-width="2" fill="none" opacity=".5"/></g>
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

  const ASSETS = { daywalker, block, garage, river, field, mud_drawing, notebook, window_closeup, barrel, lid, beacon, radio_glow, sky, stars, sun, moon, cloud, skyline, ground, house, tower, tree, fence, barricade, room, stairwell, rooftop, hero, creature, horde, car, item, fire, smoke, nest, arm_closeup, footprints, puddle, bigtext, clockface, rect };
  const FULLFRAME = new Set(['sky', 'stars', 'skyline', 'ground', 'room', 'stairwell', 'rooftop', 'horde', 'rect', 'river', 'field']);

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
