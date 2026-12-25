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
| Depth of field, focus on the subject | IMPLEMENTED (two-layer blur, no lens shape) | look.js |
| Motion blur | PARTIAL: blends with the previous picture; per-object vectors MISSING | look.js |
| Edges | IMPLEMENTED: 4x multisampling; temporal anti-aliasing MISSING (not needed offline: render larger instead) | look.js |
| Skin: light under the skin, second highlight, pores, dirt, wet | IMPLEMENTED 25/12 | people.js `skinMaterial` |
| Eyes: sunken iris, cornea, separate gaze, lids follow, blinking | IMPLEMENTED 25/12; tear line MISSING | people.js `eyeMesh` |
| Hair: 13,000 strands, parting, clumps, two highlights, wind, falling | IMPLEMENTED 25/12; hair does not react to a hand or a fast turn | dress_up.py, people.js |
| Cloth: real folds from a cloth simulation, weave, dirt, wear, wet | IMPLEMENTED 25/12 for the rest pose; in motion it follows body and legs, it is not simulated per picture | cloth.c, people.js |
| Human body and face: one continuous skin, 29 face muscles, teeth, tongue, hands | IMPLEMENTED 25/12 | human/build_human.py |
| Skeleton, foot locking, arm and leg inverse kinematics, breathing | IMPLEMENTED | zfig/motion.js |
| Moods that blend, talking mouth, eye jumps | IMPLEMENTED 25/12 | people.js `attach` |
| Terrain-aware feet | PARTIAL: flat ground and stairs only | zfig/motion.js |
| Jungle, terrain noise, instancing, fractal trees, undergrowth | IMPLEMENTED | jungle.js, nature.js |
| Erosion, plants that move when touched, levels of detail | MISSING (small visible gain) | - |
| Camera: moves, focus target, 9:16 safe zones | IMPLEMENTED; named presets MISSING | scene3d.html, build_vertical3d.py |
| Story state per person | IMPLEMENTED 25/12 | continuity.py |
| Quality presets preview / production / cinematic | MISSING | next |
| HumanForge code (third party) | REQUIRES APPROVAL, not used. Only three CC0 MakeHuman skin pictures were taken from that repository | - |

## The seven modules: same idea, no rewrite
Seven new engines next to each other would mean seven times the upkeep and would put finished episodes at risk. The jobs map on files we have:
CharacterFactory = human/build_human.py + people.py · FacialAnimationSystem = people.js · EnvironmentFactory = jungle.js, nature.js, medieval.js, space.js ·
MaterialLibrary = look.js + materials in people.js · MotionController = zfig/motion.js · CinematicDirector = cam in the shot spec + look.js · ContinuityManager = continuity.py

## A new person
Add a recipe in `human/people.py`, run `python3 engine/human/build_human.py <name>`, add the name to `PEOPLE.preload` in scene3d.html, use `person="<name>"` on a cast member.
Options per shot: `state` {dirt, wet, tear, oneShoe, hairUp, hat, cloth}, `mood` or `moods` [[seconds, mood], ..], `talk`, `gaze` [x, y]. Skin under the clothes is not in the model.

## Licences
Base mesh, shape targets, weights and skin pictures: MakeHuman project, CC0 1.0 (free, also commercially). Clothes, hair, brows, lashes, teeth, eyes and all code: our own.
