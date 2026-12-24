"""Build the private "Renderstudio" page: scene3d.html + a job runner. It renders on the GPU of the computer that has the page open.
Usage: python3 engine/render3d/make_studio.py <out dir>   -> publish that folder as a private artifact (db + assets).
Job = db doc jobs/<id>: {"state": "todo", "n": 1, "kind": "video"|"stills", "w": 1080, "h": 1920, "fps": 30, "fracs": [..], "items": [{"s3d":..., "dur":...}]}
Result = db docs out/<job>-<item>: {"asset": id, "bytes": n, "sha": sha256}. Finished items are skipped when the page reopens.
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
os.makedirs(os.path.join(out, "zfig"), exist_ok=True)
for f in ("three.module.js", "look.js", "nature.js"): shutil.copy(os.path.join(HERE, f), out)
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
const $ = i => document.getElementById(i), say = (s, l) => { $('st').textContent = s; if (l !== undefined) $('log').textContent = l; };
const tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });   // not slowed down in a hidden tab
const size = (w, h) => { if (w === W && h === H) return; W = w; H = h; renderer.setSize(W, H); };
const hex = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', await b.arrayBuffer()))].map(x => x.toString(16).padStart(2, '0')).join('');
async function video(it, fps, prog) {
  setup(it.s3d); const target = new Mp4Muxer.ArrayBufferTarget(); let err = null;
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
async function sheet(it, fracs) {
  setup(it.s3d); const w = 540, h = Math.round(w * H / W), c = document.createElement('canvas'); c.width = w * fracs.length; c.height = h; const g = c.getContext('2d');
  for (let i = 0; i < fracs.length; i++) { renderAt(it.dur * fracs[i], it.dur); g.drawImage(renderer.domElement, i * w, 0, w, h); await tick(); }
  return new Promise(r => c.toBlob(r, 'image/jpeg', .88));
}
(async () => {
  if (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900) return say('Open deze pagina op je laptop. Een telefoon is te traag voor het renderen.');
  const db = await claude.use('db'), assets = await claude.use('assets');
  if (!db || !assets) return say('Geen verbinding. Open deze pagina terwijl je bent aangemeld bij Claude.');
  let busy = false, again = false; const failed = {};
  async function run() {
    if (busy) { again = true; return; } busy = true;
    try {
      do { again = false;
        const js = (await db.collection('jobs').get()).docs.filter(d => d.data().state === 'todo').sort((a, b) => a.data().n - b.data().n);
        for (const d of js) { const j = d.data(), t0 = performance.now(); size(j.w || 1080, j.h || 1920);
          let ok = true;
          for (let i = 0; i < j.items.length; i++) { const key = d.id + '-' + i, ref = db.doc('out/' + key);
            if ((await ref.get()).exists) continue; if (failed[key] > 1) { ok = false; continue; }
            try { say(`Bezig met ${j.name || d.id}: shot ${i + 1} van ${j.items.length}`);
              const t = performance.now();
              const b = j.kind === 'stills' ? await sheet(j.items[i], j.fracs || [.15, .85]) : await video(j.items[i], j.fps || 30, (a, n) => { if (a % 10 === 0) { $('pr').value = (i + a / n) / j.items.length; $('log').textContent = `beeld ${a} van ${n}`; } });
              const up = await assets.upload(b); await ref.set({job: d.id, i, asset: up.id, bytes: b.size, sha: await hex(b), ms: Math.round(performance.now() - t)});
            } catch (e) { ok = false; failed[key] = (failed[key] || 0) + 1; again = true; await db.doc('err/' + key).set({msg: String(e && e.stack || e).slice(0, 800)}); }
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
