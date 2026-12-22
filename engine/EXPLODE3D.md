# EXPLODE3D — exploded-view explainer scenes

Inspired by the Opus 5.5 3D-explainer prompts on skillry.dev/ai-videos/opus-5-5 (heart, mechanical watch,
turbofan, camera-lens cutaway, 1857 cannon with live technical drawings). We take the *ideas*, not the code:

- everything procedural in Three.js, no assets or textures;
- the object first assembled, then parts slide apart along their own direction (staggered, ease-out);
- every part gets a name label + ONE short line (a verified fact, never invented);
- calm technical-drawing overlay (thin frame, ticks), one warm key light + cool rim, dark ink background;
- slow orbit + push-in; no glows, no neon.

Renderer: `engine/render3d/explode3d.html` (same contract as scene3d.html).
Python: `render3d.render_beats([{"s3d": spec, "dur": 10}], out, page="explode3d.html")` (stills: same `page=`).
Default page is still scene3d.html — old episodes render byte-identical (checked 22/12).

Spec: `{title, subtitle, dist0, dist1, orbit0, orbitDeg, camY, lookY, explode:[start,end], parts:[...]}`
Part: `{kind, home:[x,y,z], out:[x,y,z], rot:[deg,deg,deg], label, note, anchor:[x,y,z], side:±1, finished, embers}`
Kinds now: axe, dagger, sheath, bow, quiver, arrow, string, container, fungus (Ötzi kit). Add new kinds as builders in `B`.
Example: episodes/examples/x3d_otzi_kit.json (facts from episodes/true02-otzi/research.md).

## Where to use it
- True Stories: one "what he carried / how it worked" beat per story (Ötzi kit, Hugh Glass rifle + gear,
  Marshal armour, a trebuchet). Labels only from the story's research.md (D-facts; H-facts say "maybe").
- Ana / daily history facts: "how X is put together" explainers.
- Rule stays: the bow is never shown strung; no wound close-ups; no invented numbers.
