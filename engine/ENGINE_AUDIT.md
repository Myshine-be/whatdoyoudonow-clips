# Engine audit and upgrade plan (25/12/2026)
Source: the two prompts Mo brought from ChatGPT (graphics engine + Juliane). Rule: a feature counts only when you can see or measure it.

**Base:** JavaScript + Three.js r170 (WebGL2) in one page, `render3d/scene3d.html`. Python writes the shot list, the voice, the sound and the final edit.
Rendering: Mo's laptop (Renderstudio, about 0.3 s per picture before the new people) or, very slowly, the cloud processor.
Everything is real 3D geometry. No AI pictures, no AI video.

| Part | State | Where / evidence |
|---|---|---|
| Physically based light in linear space, HDR sky light, ACES, bloom, grain | IMPLEMENTED | look.js |
| Ambient occlusion, coloured bounce light, light beams through the shadow map | IMPLEMENTED (screen space, not full global illumination) | movie.js |
| Soft shadows | IMPLEMENTED, one 4096 map; cascades MISSING | look.js |
| Depth of field, focus on the subject | IMPLEMENTED (round lens blur) | look.js |
| Motion blur | IMPLEMENTED: the scene is really drawn at several moments of one shutter time | look.js |
| Edges | IMPLEMENTED: 4x multisampling x shutter samples | look.js |
| Skin: light under the skin, second highlight, pores, dirt, wet | IMPLEMENTED 25/12 | people.js `skinMaterial` |
| Eyes: sunken iris, cornea, separate gaze, lids follow, blinking | IMPLEMENTED 25/12; tear line MISSING | people.js `eyeMesh` |
| Hair: 13,000 strands, parting, clumps, two highlights, wind, falling | IMPLEMENTED 25/12; hair does not react to a hand or a fast turn | dress_up.py, people.js |
| Cloth: real folds from a cloth simulation, weave, dirt, wear, wet | IMPLEMENTED 25/12 for the rest pose; in motion it follows body and legs, it is not simulated per picture | cloth.c, people.js |
| Human body and face: one continuous skin, 29 face muscles, teeth, tongue, hands | IMPLEMENTED 25/12 | human/build_human.py |
| Skeleton, foot locking, arm and leg inverse kinematics, breathing | IMPLEMENTED | zfig/motion.js |
| Moods that blend, talking mouth, eye jumps | IMPLEMENTED 25/12 | people.js `attach` |
| Terrain-aware feet | IMPLEMENTED for persons in jungle and worlds | motionplus.js |
| Jungle, terrain noise, instancing, fractal trees, undergrowth | IMPLEMENTED | jungle.js, nature.js |
| Rain erosion, Poisson placement, wind, plants that move when touched, two levels of detail | IMPLEMENTED | environment.js, look.js |
| Camera: 15 named shots, real lenses, handheld, rack focus, reveal, 9:16 safe zones | IMPLEMENTED | director.js |
| Story state per person | IMPLEMENTED 25/12 | continuity.py |
| Quality presets preview / production / cinematic | IMPLEMENTED | director.js, look.js |
| HumanForge code (third party) | REQUIRES APPROVAL, not used. Only three CC0 MakeHuman skin pictures were taken from that repository | - |

## The seven systems (finished 25/12/2026, all inside this engine, old episodes keep working)
| # | System | File | Use in a shot |
|---|---|---|---|
| 1 | CharacterFactory | human/people.py, human/build_human.py, render3d/people.js | `person: "juliane"`, `state: {dirt, wet, tear, oneShoe, hairUp, hat, cloth}` |
| 2 | FacialAnimationSystem | render3d/face.js | `mood`, `moods: [[0,"fear"],[1.2,"relief"]]`, `face_: {brow_raise: .5}`, `talk`, `gaze` (or `[[s,x,y],..]`). 18 moods, 14 controls |
| 3 | EnvironmentFactory | render3d/environment.js (+ jungle, medieval, space, nature) | `set: "world"`, `world: {biome: desert, mountains, snow, forest, ocean, beach, village, city; seed, style, night, waves, wet}` |
| 4 | MaterialLibrary | render3d/materials.js | 22 materials with wet, dirt, wear, rust, snow: `make("stone", {wet: .5})`; test: prop `swatch` |
| 5 | MotionController | render3d/motionplus.js on zfig/motion.js | acts `swim climb drink treat push_through stumble wake`, `fatigue: 0..1`, `posture: afraid, cold, proud`; feet follow the ground |
| 6 | CinematicDirector | render3d/director.js | `cam: {preset: "close_up", on: "j", side: 25, mm: 85, move, hand, rack: {to, at}, frame, top}`, 15 presets; `quality: preview, production, cinematic` |
| 7 | ContinuityManager | continuity.py | `Track(person, {day: state}).apply(beats, days)` and `check(beats)` before every render |
Plants (all instanced plants) move in the wind and bend away from people: `wind: 0..3` per shot.
Quality: preview = 1 sample; production = 2 moments of the shutter + round lens blur; cinematic = 5 moments (real motion blur). Costs per picture about 1x / 1.6x / 3x.

## A new person
Add a recipe in `human/people.py`, run `python3 engine/human/build_human.py <name>`, add the name to `PEOPLE.preload` in scene3d.html, use `person="<name>"` on a cast member.
Options per shot: `state` {dirt, wet, tear, oneShoe, hairUp, hat, cloth}, `mood` or `moods` [[seconds, mood], ..], `talk`, `gaze` [x, y]. Skin under the clothes is not in the model.

## Licences
Base mesh, shape targets, weights and skin pictures: MakeHuman project, CC0 1.0 (free, also commercially). Clothes, hair, brows, lashes, teeth, eyes and all code: our own.
