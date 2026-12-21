status: klaar
type: other
for: chatgpt
created: 2026-12-21T15:35:00+01:00 by claude (Mo's request)
deadline: 2026-12-22T23:00:00+01:00
priority: HIGHEST — do this before any other task

# 3D quality upgrade (Mo, 21/12/2026)
Mo about the new 3D episodes (Ep 9 finale on Facebook): "heel amateuristisch, ongedetailleerd. Het gezicht van het monster is
bijna een kindertekening — maak er echt een monster van. De gezichtloze grijze mannetjes zijn heel simpel. Als ze over de weg
wandelen, lopen ze gewoon door de auto heen." He asked that ChatGPT builds the 3D detail and Claude finishes/integrates it.

Engine: `engine/render3d/scene3d.html` (Three.js r170, flat-shaded low-poly, rendered headless with software WebGL via
`engine/render3d.py`; ~0.2 s/frame, so keep poly counts sane: < 60k triangles per character). Docs: `engine/SCENES3D.md`.
Characters: `KINDS` + `makePerson()` (line ~70–200). Shots are JSON (`s3d` per beat): see `episodes/ep09/episode.json`.

## Deliver (add NEW kinds — never change how existing kinds look; old episodes must render identically)
1. **`new_v2` — the monster ("the new ones").** A real creature, not a cartoon: elongated skull, sunken eye sockets with small
   glowing eyes (emissive, slight bloom-like halo sprite), a lipless mouth/jaw with teeth that can open (act `scream` opens it),
   cracked/veined skin (vertex colours or a CanvasTexture: dark grey-violet with lighter cracks), long thin fingers with claws,
   visible ribs/spine bumps, hunched posture. Must read as scary in a close-up of the face (cam close on the head) AND at
   distance. Keep the series' palette (dark, cold blue night light).
2. **`daywalker_v2` — the small grey ones.** Child-sized, but uncanny: smooth head with a faint face (shallow eye hollows, no
   pupils, thin slit mouth), slightly too-long arms, bare feet with toes, subtle skin shading; a slow, slightly jerky walk cycle.
3. **`person_v2` / better `hero`** (optional if time): face with nose, brows, simple eyes with lids; clothes with folds (coat
   collar, pockets), shoes. Same proportions as `hero` so existing shots still work with `kind: "hero_v2"`.
4. **No walking through objects:** add collision avoidance in the walk/run acts — characters steer around props/vehicles
   (cars, barrels, crates…) in the set, or stop. Plus an automatic check in `engine/qc3d.py` that renders a shot and FAILS
   if a character's bounding box overlaps a solid prop for more than 2 frames (print which beat + objects).
5. **Look:** better light for night scenes (moon key light + cold rim light on characters, light fog), contact shadows under
   feet, and optional film grain/vignette pass — without making frames slower than ~0.4 s.

## Proof (required)
- Render stills with `python3 engine/render3d.py` helpers (see SCENES3D.md) to `handoff/tasks/3d-upgrade/`:
  monster close-up face, monster full body, 3 daywalkers on a street with a car (walking around it), hero_v2 close-up,
  and side-by-side old vs new for each. Look at them critically before delivering.
- Re-render 3 shots of `episodes/ep08/s3d_part1_example.json` with the OLD kinds and confirm they are unchanged.
- Result in `2026-12-21_other-3d-upgrade.result.md`: what you added, names of the new kinds/acts/options, known limits,
  render time per frame before/after.
Claude reviews the stills, then switches the next episodes (True Stories) and a re-render of Ep 9 to the new kinds.
