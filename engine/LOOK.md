<!-- design advice: engine/LEXICON.md -->
# MOVIE LOOK — mandatory for EVERY future video (Mo, 25/12/2026)

Mo: "Ik wil zeker dat al onze toekomstige videos ook de movie look hebben." Source: simualtions3d, "Same AI prompt, 15 extra keywords".
All 15 are in the engine and switch on by themselves for every shot with `"look"`; both build scripts add `"look": true` when it is missing.

| # | Keyword | In our engine |
|---|---|---|
| 1 | Noise Displacement | bumpy ground (look.js BUMP), displaced hills, rocks and river beds |
| 2 | Procedural Modeling | every set and prop is built piece by piece in code |
| 3 | Fractal Branching | `oak` trees (movie.js `fractalTree`); `"bare": true` = winter tree, `v` 0-3 = variant |
| 4 | Instancing | grass, armies, pebbles, leaves |
| 5 | PBR Materials | roughness + light from the shot's own sky |
| 6 | Weathering | rain streaks, dirt at the foot, moss on wood and stone; off: `look.weather: false`, or `material.userData.noWeather` |
| 7 | Ambient Occlusion | screen-space, 22 samples (`look.dbg: 1` shows it) |
| 8 | Water Refraction | real bed under rivers, pools and sea, bent by the ripples, plus a mirror of the scene. `look.water: {depth, clear, ripple, flow: [x,z], deep: "#1c5a55", fish: 9}` |
| 9 | Caustics | moving sun pattern on the bed |
| 10 | Subsurface Scattering | sun through leaves and cloth (`material.userData.thin`), red glow in skin |
| 11 | Wind Simulation | crowns, bushes, grass, banners |
| 12 | Volumetric Light | beams through the sun's shadow map. `look.vol` strength, `look.gobo` 0-1 = how broken up (`dbg: 3` shows it) |
| 13 | Global Illumination | coloured bounce light from the neighbours (`dbg: 2` shows it) |
| 14 | Depth of Field | `look.dof` 0-1 |
| 15 | Color Grading | per time of day (GRADE in look.js) |

Quality first: these passes stay on in the final render. `look.movie: false` is only for comparing. Rendering is on Mo's laptop (RENDERSTUDIO.md).

---

# LOOK v3 — keyword passes (no more bare, smooth, amateur 3D)

Source: Mo's screen recording 23/12/2026 — prompting.atlas ("15 keywords, 15 AI agents": pirate cove, ramen street)
and simualtions3d ("10 keywords": cottage by a waterfall). Their method: one base scene, then ONE agent per keyword
adds ONE pass, each visibly better than the step before. We do the same in code.

Turn it on per shot with `"look": true` (or an object with overrides, see below), or for a whole render with
`WDYDN_LOOK=1` / `?look=1`. Off = old pipeline, byte-identical (checked 23/12).
Code: `engine/render3d/look.js`, hooked into scene3d.html at the end of setup() and in renderAt().

## The keyword list (all 40 seen in the videos) → status in our engine

| Keyword | What it means | Status |
|---|---|---|
| Procedural Texture | noise grain on every surface, no image files | ✅ look.js (world-space fbm on all standard materials) |
| Tile Color Variation | big soft colour patches so nothing is one flat colour | ✅ |
| Ambient Occlusion | dark contact where things meet the ground | ✅ contact AO (height-based) — full SSAO: todo |
| PBR Materials / Physically Based Rendering | roughness varies, light reflects the sky | ✅ sky IBL (PMREM) + roughness noise |
| Soft Shadows / Shadow Mapping | sharp map, soft edges, tight frustum | ✅ 4096 map, radius 4, normalBias |
| Water Shader | moving ripples, fresnel, sky reflection | ✅ animated normals on water materials |
| Instanced Foliage | thousands of grass blades, one draw call, wind | ✅ 26k blades, wind sway (wilderness/prairie/farm/fort/bridge) |
| Particle System | dust, fireflies, snow, embers, petals | ✅ dust (day/inside), fireflies (night grass), snow (alps/polar) — embers: todo near campfire |
| Volumetric Light / god rays | light shafts | ✅ day/sunset/sunrise |
| Bloom | bright things glow | ✅ HDR bloom (2 mip levels) |
| Color Grading | movie colours: cool shadows, warm highlights | ✅ per time of day (GRADE table) |
| Film Grain + Vignette | cinema texture, dark corners | ✅ |
| Fur Shading | real strands on bears/wolves | ✅ strands grown on the body, move with the limbs |
| Emissive Material / Emissive Lighting / Window Light | lit windows, lanterns, fire | ✅ existing MB windows/fire now glow via bloom — window point lights: todo |
| Atmospheric Scattering | sky brighter around the sun, haze | ◐ fog + sky gradient — sun-glow sky shader: todo |
| Blue Hour | deep blue dusk palette | ◐ `dusk`/`predawn` times + grade |
| Displacement Mapping | real bumps in rock/cliffs/terrain | todo (vertex noise on rocks + hills) |
| Texture Splatting | grass/dirt/rock blended on the ground by slope/height | todo |
| Decal Projection | logos, stains, blood, scratches projected onto surfaces | todo |
| Alpha Mask | leaf cards (palm/pine needles) instead of solid cones | todo |
| Peeling Paint | worn paint revealing wood | todo (noise threshold in the surface pass) |
| Interior Mapping | fake rooms behind windows | todo |
| Caustics | light patterns under shallow water | todo |
| Planar Reflection | mirror-like water/wet street | todo (wet street at night = rain shots) |
| Rain Streaks | rain particles + streaks | todo |
| Bioluminescence | glowing water | only if the story is true to it |
| Wispy Vapor | steam/smoke ribbons (food, breath, chimneys) | todo |
| Cloth Simulation | flags, curtains, coats moving | todo |
| Secondary Action | small extra movement (tail, ears, breath) | todo |
| Walk Cycle | proper stepping animation | ◐ exists, polish todo |
| Tracking Shot | camera follows the subject | ◐ camera moves exist |
| Procedural Modeling | buildings/objects built piece by piece in code | ✅ (how the engine works) |
| **Look 2 (23/12, Claude's extra keywords)** | | |
| Depth of Field | subject sharp, foreground/background soft (focus = camera target) | ✅ quarter-res depth pass + blur |
| Motion Blur | smooth fast action | ✅ frame blend (only between consecutive frames of a render) |
| Rim Light | light edge around the cast + back light opposite the camera | ✅ fresnel rim on cast + back light |
| Subsurface Skin | warm light bleeding through skin | ✅ skin-coloured cast materials |
| Cloud Layers | two drifting cloud layers, fade at the horizon | ✅ (thinner at night) |
| Footprints / Decals | paw prints, boot prints, drag marks, blood — `spec.decals` | ✅ only when the story says so (no blood unless sourced, never close-up) |

## Overrides
`"look": {"grass": false, "fur": false, "rays": false, "particles": "snow"|"dust"|"fireflies"|"embers"|null,
"bloom": 0.6, "grain": 0.03, "vignette": 0.3, "grassCount": 26000, "grassR": 13, "post": false,
"dof": 1, "motionBlur": 0.35, "rim": 0.32, "clouds": false}`
Decals: `"decals": [{"type": "paw"|"boot"|"drag"|"blood", "from": [x,0,z], "to": [x,0,z], "step": 0.7, "size": 0.3}]` (note: tall grass hides prints — use on bare ground, snow, mud).

## Rules
- Every new 3D shot uses `"look": true` once Mo has approved the look (see handoff/LOOK_APPROVED.md when it exists).
- Each todo keyword = one small task (one pass, before/after still, QC). Never mix several passes in one task.
- Facts stay facts: a pass only changes how things look, never adds things that weren't there (no fireflies
  or glowing water in a story where that would be wrong).

## Rain, wet road, boot contents (29/12/2026, WHAT WOULD YOU DO #1, `engine/render3d/boot.js`)
Mo: the surroundings must be full and real: things in the boot (warning triangle, tools, groceries), a car with a make and a good number plate, real rain. Use ALL keywords: the 40 above + the 15 movie-look ones + the terms in his two engine prompts.
- `road.rain` (default on; `false` = dry): falling rain lit by head and tail lights, splashes on road and car, spray behind the wheels, beads and runs on paint, drops + two wipers on the windscreen, wet asphalt with puddles, rain rings and a real mirror (planar reflection).
- `road.side`: power line, wire fence, road signs, letter box, ferns, wet leaves (default on). `road.z0` moves the roadside along if something stands in front of the lens.
- `trunk.jolt: [t, ...]` = moments when the loose things jump. Contents: `bootStuff`.
- Invented brands only: car CALDER Regent 2.4, plate KRT 4071 (TIMBER STATE), Fernhill milk, Marlow tins, Oat Loops, Hadley's Family Market. Keep them the same in every part.
- Face close-ups: `state.brow` .4 = finer brows; `state.cut` = blood film in the skin shader.
- Never use renderer.clippingPlanes inside onBeforeRender: it switches the calling mesh off.

## MOTION — 15 movement keywords, mandatory for every NEW episode (Mo, 30/12/2026)
Mo: "Gebruik deze keywords voor toekomstige afleveringen." Source: ali.builds.things, "15 steps to make an AI body move properly" (screen recording 29/12/2026).
The 100+ look keywords above stay in force; these are about how bodies MOVE. Build them into `engine/render3d/motionplus.js` (a layer over the base act) BEFORE the next episode after WWYD #2 is rendered, one at a time, each with a before/after clip.

| # | Keyword | What the viewer sees | In our engine on 30/12 |
|---|---|---|---|
| 1 | Gait | a real stride: heel, then toe | todo: walk exists, no clear heel strike / toe-off |
| 2 | Foot Locking | a foot stays where it lands, no skating | partly: feet follow the ground height, no lock in x/z |
| 3 | Counter-Rotation | shoulders twist against the hips | check in the walk and run acts |
| 4 | Overlapping Action | hair, sleeves, robe arrive later than the body | partly: only head and breath |
| 5 | Additive Lean | leans into a turn or a start | todo |
| 6 | Stride Warping | steps get longer with speed | todo |
| 7 | Anticipation | crouches / pulls back before a jump, grab or blow | todo |
| 8 | Hang Time | floats for a moment at the top | todo |
| 9 | Landing Recovery | knees take the landing | todo |
| 10 | Motion Warping | the move is adjusted so it really hits the target (handle, rail, phone) | partly: `reach` by hand per shot |
| 11 | Surface Normal | body follows the slope, stairs or wall it is on | partly: ground height only |
| 12 | Hand IK | palms really touch what they hold | yes: `reach`, check every hand shot as a still |
| 13 | Inertialization | one move melts into the next, no snap | todo |
| 14 | Kinetic Chain | a push or swing starts in the foot, then hip, shoulder, hand | todo |
| 15 | Active Ragdoll | the body folds around a blow, then falls with weight | todo |

QC per moving shot: no skating feet, no hand beside its target, no snap at the start of a move.
