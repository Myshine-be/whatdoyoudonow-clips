# Round 2 • review build

Apply from the repository root with `git apply handoff/tasks/3d-detail-round2/upgrade2.patch` in a review checkout based on 0d2b19c. No live engine or episode changes. [Patch](3d-detail-round2/upgrade2.patch) · [Replay specs](3d-detail-round2/shots.json)

Each comparison shows current v2 on the left and the patch on the right. Render each JSON value at 1.5 s of 3 s. Times are seconds per frame at 1080 × 1920, three frames after warmup with render3d._Page and local headless Chromium/SwiftShader. Comparisons downscaled after capture.

| Shot | Before | After |
|---|---:|---:|
| [Face](3d-detail-round2/hero.jpg) | .327 | .337 |
| [Pack](3d-detail-round2/pack.jpg) | .354 | .331 |
| [Monster](3d-detail-round2/monster.jpg) | .185 | .188 |
| [Spine](3d-detail-round2/grey.jpg) | .237 | .284 |
| [Street](3d-detail-round2/street.jpg) | .432 | .284 |
| [Roof](3d-detail-round2/roof.jpg) | .180 | .207 |
| [Stride](3d-detail-round2/walk.jpg) | .277 | .293 |

- hero_v2 / person_v2 get modeled ears, shaded sockets, irises, upper lid lines, seeded stubble, smile creases, lapels, sleeve folds, denim seams and laced boots. Pack has flap, straps, pockets and bottle. Use cast.look settings, e.g. `{"face":3,"hair":"#766452","beard":"#918579","iris":"#426351","hood":true,"pack":true}`. person_v2 presets 1 short dark hair, 2 narrower face and longer auburn hair, 3 older with brow lines and beard. Use beard false for clean shave. Top-level face remains heading in degrees.
- new_v2 has a glossy mouth, gums, tongue, branching skull marks, shortened split ear and articulated-looking distal claws. daywalker_v2 look.variant 1–3 changes tint and skull proportions. Emissive translucent skin approximates light scattering.
- V2 street adds nearby facade frames, sills, AC units, fractured panes, doors, painted tags and fire escapes. Street sun shadows disabled to reduce software rendering time, foot patches retained. Roof adds vents, antenna arrays, sagging cables and tank hardware. Moon lowered into frame.
- Set cast lookAt to another cast ID for constrained head tracking. Walk/run solve knee and ankle angles from path distance and alternate stance and swing with lateral hip shift. Straight flat adult stride tested at 100 stance positions for each act, calculated foot drift below 1e-12 m. Sharp turns, uneven ground, explicit sideways headings and nonstandard proportions can still slide. No crowd simulation. Review in motion before release.
- Seven JPEGs compared byte-for-byte equal without WDYDN_V2 at 1.5/3 s. First three Ep08 tt2 beats, first two Ep09 street beats, then first distinct new and daywalker shots. Short timing samples do not guarantee runtime for dense crowds.
