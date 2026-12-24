# zfig — detailed cartoon people for scene3d

human.js, materials.js and textures.js come from artemnovitckii/claude-animation-skills (skills/zach-d-films/engine/src),
MIT License, Copyright (c) 2026 Artem Novitckii — see LICENSE. We extended human.js (24/12/2026):
- `frontier` outfit (buckskin shirt with fringe, belt, knife, shot-pouch strap, leggings, moccasins);
- face options: beard (goatee/full/stubble/none), hair (quiff/messy/long/bald), hat (fur/brim/none), age lines,
  brows, eyelashes, catchlights, lower lids, nasolabial folds, ear detail, strand hair/beard/fur;
- per-character colours (skin, hair, beard, shirt, legs).
Used by scene3d.html for any kind with a `z` block (e.g. `trapper_z`): our own rig still runs the acts (hidden) and
`zsync` copies its joint rotations onto this figure every frame. Props held in the rig's hands move to its wrists.

motion.js is our own code: walking with planted feet, breathing, weight shift, blinking, two-handed rifle.
sculpt.js (heads, hands) and bear.js (grizzly) are our own code too.
