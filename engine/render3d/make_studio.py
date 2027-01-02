"""Build the private "Renderstudio" page: scene3d.html + a job runner. It renders on the GPU of the computer that has the page open.
Usage: python3 engine/render3d/make_studio.py <out dir>   -> publish that folder as a private artifact (db + assets).
Job = db doc jobs/<id>: {"state": "todo", "n": 1, "kind": "video"|"stills", "w": 1080, "h": 1920, "fps": 30, "fracs": [..], "items": [{"s3d":..., "dur":...}]}
Result = db docs out/<job>-<item>: {"asset": id, "bytes": n, "sha": sha256}. Finished items are skipped when the page reopens.
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
os.makedirs(os.path.join(out, "zfig"), exist_ok=True)
for f in ("three.module.js", "look.js", "movie.js", "nature.js", "medieval.js", "jungle.js", "space.js", "apollo.js", "alcatraz.js", "kidnap.js", "cellar.js", "shop.js", "house.js", "dogdoor.js", "boot.js", "world.js", "map.js", "geo.js", "people.js", "anime.js", "director.js", "face.js", "materials.js", "environment.js", "motionplus.js", "wild.js"): shutil.copy(os.path.join(HERE, f), out)
shutil.copytree(os.path.join(HERE, "people"), os.path.join(out, "people"), dirs_exist_ok=True, copy_function=lambda a, b: (os.path.exists(b) and os.remove(b), os.link(a, b)))   # anatomical persons + skin textures
for f in ("human.js", "materials.js", "textures.js", "sculpt.js", "motion.js", "bear.js"): shutil.copy(os.path.join(HERE, "zfig", f), os.path.join(out, "zfig"))
h = open(os.path.join(HERE, "scene3d.html")).read()
def rep(a, b):
    global h
    assert h.count(a) == 1, (a, h.count(a)); h = h.replace(a, b)
rep("<html><head><meta charset=\"utf-8\">", """<html lang="nl"><head><meta charset="utf-8"><title>Renderstudio WhatDoYouDoNow</title>
<meta name="claude:search" content="Private render page: draws the 3D shots of the WhatDoYouDoNow videos on this computer's graphics card and stores the finished shots. Shows a live preview and progress. Also called render studio or render farm.">
<meta name="viewport" content="width=device-width">""")
rep("<style>html,body{margin:0;background:#000;overflow:hidden}canvas{display:block}</style>", """<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#14100c;color:#f3eadc;font:17px/1.5 system-ui,sans-serif;display:flex;flex-wrap:wrap;gap:32px;padding:24px;justify-content:center;align-items:center;min-height:100vh}
canvas{display:block;max-width:100%;max-height:calc(100vh - 48px);width:auto!important;height:auto!important;border-radius:6px;background:#000}
main{width:min(420px,100%)}h1{font-size:36px;line-height:1.05;margin:0 0 12px}p{margin:0 0 14px}progress{width:100%;height:14px;accent-color:#f5c842}#log{color:#c9b99f;font-size:15px}</style>""")
rep("</head><body>", """</head><body><main><h1>Renderstudio</h1><p id="st">Even verbinden…</p><progress id="pr" max="1" value="0"></progress><p id="log"></p>
<p>Laat dit venster open zolang er een video bezig is. Je kunt intussen gewoon verder werken.</p></main>
<script src="https://cdn.jsdelivr.net/npm/mp4-muxer@5.2.2/build/mp4-muxer.js"></script>""")
rep("const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1080), H = +(Q.get('h') || 1920);",
    "const Q = new URLSearchParams(''); let W = 1080, H = 1920;")
rep("  return renderer.domElement.toDataURL('image/jpeg', 0.92);\n", "  return true;\n")
rep("window.ready = true;\n", r"""window.ready = true;
// ---- job runner ----
const HB = {at: '', t: performance.now()}, BUILD = '0102a';   // a job with state 'todo:<BUILD>' waits for a page that has this version (28/12/2026: an open page keeps its old files)
const GPU = (() => { try { const g = renderer.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); return String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); } catch (e) { return '?'; } })();   // which graphics card draws (shown in state/now)
const $ = i => document.getElementById(i), say = (s, l) => { $('st').textContent = s; if (l !== undefined) $('log').textContent = l; };
const tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });   // not slowed down in a hidden tab
const size = (w, h) => { if (w === W && h === H) return; W = w; H = h; renderer.setSize(W, H); };
const hex = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', await b.arrayBuffer()))].map(x => x.toString(16).padStart(2, '0')).join('');
async function video(it, fps, prog) {
  await window.ensure(it.s3d); setup(it.s3d); const target = new Mp4Muxer.ArrayBufferTarget(); let err = null;
  const base = {width: W, height: H, bitrate: it.rate || 7e6, framerate: fps, latencyMode: 'quality'}, hv = {...base, codec: 'hvc1.1.6.L123.B0'};   // HEVC when the card has it: half the size, same picture
  const hevc = await VideoEncoder.isConfigSupported(hv).then(r => r.supported, () => false);
  const mux = new Mp4Muxer.Muxer({target, video: {codec: hevc ? 'hevc' : 'avc', width: W, height: H, frameRate: fps}, fastStart: 'in-memory'});
  const enc = new VideoEncoder({output: (c, m) => mux.addVideoChunk(c, m), error: e => { err = e; }});
  enc.configure(hevc ? hv : {...base, codec: 'avc1.640033', bitrate: it.rate || 10e6});
  const n = Math.max(1, Math.round(it.dur * fps));
  for (let i = 0; i < n; i++) {
    renderAt(i / fps, it.dur); const f = new VideoFrame(renderer.domElement, {timestamp: Math.round(i * 1e6 / fps), duration: Math.round(1e6 / fps)});
    enc.encode(f, {keyFrame: i % 60 === 0}); f.close(); while (enc.encodeQueueSize > 4) await tick(); if (err) throw err; prog(i + 1, n); await tick();
  }
  await enc.flush(); enc.close(); mux.finalize(); return new Blob([target.buffer], {type: 'video/mp4'});
}
// one contact sheet of all shots (checking): a column per moment pair, 6 shots per row
async function board(items, fracs, cols = 8) {
  const w = 270, h = Math.round(w * H / W), n = items.length * fracs.length, c = document.createElement('canvas'); c.width = w * cols; c.height = h * Math.ceil(n / cols); const g = c.getContext('2d'); let k = 0; g.font = 'bold 26px sans-serif';
  for (const [i, it] of items.entries()) { HB.t = performance.now(); HB.first = true; HB.at = `proefbeelden ${it.id ?? i} (${i + 1}/${items.length})`; $('log').textContent = `shot ${i + 1} van ${items.length}`; $('pr').value = i / items.length; try { await window.ensure(it.s3d); setup(it.s3d); for (const f of fracs) { renderAt(it.dur * f, it.dur); g.drawImage(renderer.domElement, k % cols * w, Math.floor(k / cols) * h, w, h); g.fillStyle = '#fd3'; g.fillText(it.id ?? i, k % cols * w + 8, Math.floor(k / cols) * h + 28); k++; await tick(); } } catch (e) { g.fillStyle = '#f00'; g.fillText((it.id ?? i) + ' ' + String(e.message).slice(0, 40), k % cols * w + 8, Math.floor(k / cols) * h + 60); k += fracs.length; } }
  HB.first = false; HB.t = performance.now(); HB.at = 'proefbeelden versturen';   // sending hangs when the connection drops: reload after 60 s
  return new Promise(r => c.toBlob(r, 'image/jpeg', .85));
}
// all shots of a job in a few files of at most ~28 MB (fewer downloads than one file per shot)
async function reel(j, id, db, assets, fps) {
  const docs = (await db.collection('out').get()).docs.map(d => d.data()).filter(d => d.job === id).sort((a, b) => a.part - b.part); let i = docs.length ? docs.at(-1).to : 0, part = docs.length;
  while (i < j.items.length) { const from = i, target = new Mp4Muxer.ArrayBufferTarget(), t0 = performance.now(); let err = null, bytes = 0, fr = 0;
    const base = {width: W, height: H, bitrate: j.rate || 6e6, framerate: fps, latencyMode: 'quality'}, hv = {...base, codec: 'hvc1.1.6.L123.B0'}, hevc = !HB.soft && await VideoEncoder.isConfigSupported(hv).then(r => r.supported, () => false);
    const mux = new Mp4Muxer.Muxer({target, video: {codec: hevc ? 'hevc' : 'avc', width: W, height: H, frameRate: fps}, fastStart: 'in-memory'});   // one encoder per shot: a hidden window loses its encoder during a long preparation (26/12/2026); a lost shot is done again
    while (i < j.items.length && (i === from || bytes + j.items[i].dur * 1e6 < 7e6)) { const it = j.items[i], n = Math.max(1, Math.round(it.dur * fps)); say(`Bezig met ${j.name || id}: shot ${i + 1} van ${j.items.length}`); HB.first = true; HB.t = performance.now(); HB.at = `${id} shot ${i + 1}/${j.items.length} voorbereiden`; $('log').textContent = 'voorbereiden'; await window.ensure(it.s3d); setup(it.s3d); await new Promise(r => setTimeout(r, 300)); renderAt(0, it.dur); const fr0 = fr;
      for (let go = 0; ; go++) { err = null; fr = fr0; const got = [], enc = new VideoEncoder({output: (c, m) => got.push([c, m]), error: e => { err = e; }}); try { enc.configure(hevc ? hv : {...base, codec: 'avc1.640033', bitrate: 9e6, ...(HB.soft ? {hardwareAcceleration: 'prefer-software'} : {})});
      for (let k = 0; k < n; k++) { renderAt(k / fps, it.dur); const f = new VideoFrame(renderer.domElement, {timestamp: Math.round(fr * 1e6 / fps), duration: Math.round(1e6 / fps)}); enc.encode(f, {keyFrame: k % 60 === 0}); f.close(); fr++; while (enc.encodeQueueSize > 4) { await tick(); if (err) throw err; } if (err) throw err; HB.at = `${id} shot ${i + 1}/${j.items.length} beeld ${k}/${n}`; HB.t = performance.now(); HB.first = false; if (k % 10 === 0) { $('pr').value = (i + k / n) / j.items.length; $('log').textContent = `beeld ${k} van ${n}`; } await tick(); }
      await enc.flush(); if (err) throw err; enc.close(); if (got.length !== n) throw new Error(`encoder gaf ${got.length} van ${n} beelden`); for (const [c, m] of got) { bytes += c.byteLength; mux.addVideoChunk(c, m); } break; }
      catch (e) { const x = err || e; await db.doc('err/' + id).set({msg: `shot ${i + 1} poging ${go + 1}: ${x.name} ${x.message}`.slice(0, 400), hidden: document.hidden}); try { enc.close(); } catch (q) {} if (go >= 3) { HB.soft = !HB.soft; throw x; } HB.t = performance.now(); } } i++; }
    HB.t = performance.now(); mux.finalize(); const b = new Blob([target.buffer], {type: 'video/mp4'}), up = await assets.upload(b); await db.doc('out/' + id + '-r' + part).set({job: id, part, from, to: i, frames: fr, asset: up.id, bytes: b.size, sha: await hex(b), ms: Math.round(performance.now() - t0)}); part++; HB.t = performance.now(); HB.done = (HB.done || 0) + 1;
    if (HB.done >= 1 && i < j.items.length) { say('Even verversen, daarna gaat hij verder…'); renderer.dispose(); renderer.forceContextLoss(); await new Promise(r => setTimeout(r, 1500)); location.reload(); await new Promise(() => {}); } }   // a fresh page after every piece keeps the graphics card memory low (the Claude app froze after ~10 pieces, 24/12/2026)
}
async function sheet(it, fracs) {
  await window.ensure(it.s3d); setup(it.s3d); const w = 540, h = Math.round(w * H / W), c = document.createElement('canvas'); c.width = w * fracs.length; c.height = h; const g = c.getContext('2d');
  for (let i = 0; i < fracs.length; i++) { renderAt(it.dur * fracs[i], it.dur); g.drawImage(renderer.domElement, i * w, 0, w, h); await tick(); }
  return new Promise(r => c.toBlob(r, 'image/jpeg', .88));
}
(async () => {
  if (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900) return say('Open deze pagina op je laptop. Een telefoon is te traag voor het renderen.');
  const start = setTimeout(() => location.reload(), 90000);   // no connection after 90 s: try again with a fresh page
  const db = await claude.use('db'), assets = await claude.use('assets');
  if (!db || !assets) return say('Geen verbinding. Open deze pagina terwijl je bent aangemeld bij Claude.');
  clearTimeout(start); let sent = performance.now();   // moment of the last sign of life that really arrived
  let busy = false, again = false, quiet = 0; const failed = {};
  // sign of life every 20 s (db state/now) so a stop can be explained from a distance; no progress for 60 s = reload (300 s for the first frame of a shot: the graphics card first compiles the movie look), the job goes on at the last finished reel. Never wait for the database here: after a dropped connection that write hangs for ever and the reload never came (26/12/2026 18:54)
  const born = Date.now(); let wl = null; const wake = async () => { try { wl = await navigator.wakeLock.request('screen'); } catch (e) {} };
  document.addEventListener('visibilitychange', () => { if (!document.hidden && busy) wake(); });
  renderer.domElement.addEventListener('webglcontextlost', () => { if (!(HB.done >= 1)) HB.lost = true; });
  const beat = new Worker(URL.createObjectURL(new Blob(['setInterval(() => postMessage(0), 20000)'], {type: 'text/javascript'})));
  beat.onmessage = async () => { const idle = Math.round((performance.now() - HB.t) / 1000); try { const w = db.doc('state/now').set({at: HB.at, idle, busy, gpu: GPU, build: BUILD, hidden: document.hidden, lost: !!HB.lost, born, time: new Date().toISOString()}); Promise.resolve(w).then(() => { sent = performance.now(); }, () => {}); } catch (e) {} if (navigator.onLine !== false && ((busy && HB.lost) || performance.now() - sent > 150000 || (busy && idle > (HB.first ? 300 : 60)))) location.reload(); else if (!busy && ++quiet % 3 === 0) run(); };   // the database listener can fall silent after hours: look for work every minute
  async function run() {
    if (busy) { again = true; return; } busy = true; HB.t = performance.now(); wake();
    try {
      do { again = false;
        const js = (await db.collection('jobs').get()).docs.filter(d => d.data().state === 'todo' || d.data().state === 'todo:' + BUILD).sort((a, b) => a.data().n - b.data().n);
        for (const d of js) { const j = structuredClone(d.data()), t0 = performance.now(); size(j.w || 1080, j.h || 1920);
          let ok = true;
          if (j.kind === 'reel' || j.kind === 'board') { if (failed[d.id] > 2) continue;
            try { if (j.kind === 'reel') await reel(j, d.id, db, assets, j.fps || 30); else { say('Proefbeelden maken: ' + (j.name || d.id)); const b = await board(j.items, j.fracs || [.1, .9], j.cols), up = await assets.upload(b); await db.doc('out/' + d.id).set({job: d.id, asset: up.id, bytes: b.size, sha: await hex(b), ms: Math.round(performance.now() - t0)}); } await db.doc('jobs/' + d.id).update({state: 'done', ms: Math.round(performance.now() - t0)});  if (j.kind === 'board') { renderer.dispose(); renderer.forceContextLoss(); await new Promise(r => setTimeout(r, 1500)); location.reload(); await new Promise(() => {}); } }
            catch (e) { failed[d.id] = (failed[d.id] || 0) + 1; again = true; await db.doc('err/' + d.id).set({msg: String(e && (e.stack || e.message) || JSON.stringify(e)).slice(0, 800)}); }
            continue; }
          for (let i = 0; i < j.items.length; i++) { const key = d.id + '-' + i, ref = db.doc('out/' + key);
            if ((await ref.get()).exists) continue; if (failed[key] > 1) { ok = false; continue; }
            try { say(`Bezig met ${j.name || d.id}: shot ${i + 1} van ${j.items.length}`);
              const t = performance.now();
              const b = j.kind === 'stills' ? await sheet(j.items[i], j.fracs || [.15, .85]) : await video(j.items[i], j.fps || 30, (a, n) => { if (a % 10 === 0) { $('pr').value = (i + a / n) / j.items.length; $('log').textContent = `beeld ${a} van ${n}`; } });
              const up = await assets.upload(b); await ref.set({job: d.id, i, asset: up.id, bytes: b.size, sha: await hex(b), ms: Math.round(performance.now() - t)});
            } catch (e) { ok = false; failed[key] = (failed[key] || 0) + 1; again = true; await db.doc('err/' + key).set({msg: String(e && (e.stack || e.message) || JSON.stringify(e)).slice(0, 800)}); }
          }
          if (ok) await db.doc('jobs/' + d.id).update({state: 'done', ms: Math.round(performance.now() - t0)});
        }
      } while (again);
      $('pr').value = 1; say('Klaar. Wacht op de volgende video.', '');
    } catch (e) { say('Er ging iets mis: ' + e.message); } finally { busy = false; }
  }
  db.collection('jobs').onSnapshot(() => run()); run();
})();
""")
open(os.path.join(out, "index.html"), "w").write(h)
open(os.path.join(HERE, "studio.html"), "w").write(h)  # same page, runs from this folder too
