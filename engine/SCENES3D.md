# 3D scenes (from Episode 9 — Mo, 20/12/2026)

All Silent City clips are 3D from Ep 9 on (low-poly, full-bleed vertical). Every beat in `episode.json` gets an **`"s3d"`** spec
instead of (or next to) the 2D `"scene"`. Renderer: `engine/render3d/scene3d.html` (Three.js, software WebGL, ~0.2 s per frame).
- Vertical clips: `engine/build_vertical3d.py <episode.json> <part> <out.mp4> [short|full]` (same text layout as the 2D style).
- YouTube long: `engine/build_youtube.py` renders 3D automatically (16:9) when every beat has `s3d`; the thumbnail uses `s3d` too.
- QC: `python3 engine/qc3d.py episodes/ep<NN>/episode.json /tmp/qc3d` and LOOK at every sheet.
- Example: `episodes/ep08/s3d_part1_example.json` (Ep 8 Part 1 TikTok cut in 3D, approved by Mo as the style).

## Spec
```json
{"set": "farm", "time": "sunset",
 "cast": [{"kind": "hero", "id": "hero", "at": [x, y, z], "to": [x, y, z], "face": 90, "act": "walk"}],
 "props": [{"type": "radio", "at": [x, y, z], "face": 0}],
 "cam": {"shot": "medium", "on": "hero", "angle": 25, "move": "push"}}
```
Units are metres; y is up. `face` in degrees: 0 = character looks towards +z, 90 = towards +x, -90 = towards -x, 180 = towards -z.

**set** (world origin and layout)
- `rooftop` — your fortress roof (10-floor block), roof surface y=0, 24×24 m centred on 0; parapet at ±11.8; AC unit (5,0,4), water tank (-6,·,-5), solar panels z≈7. Neighbouring roof (parking garage / next building) top at (6,-1.45,-30). City all around below.
- `street` — empty city street along z; road x∈[-5,5], sidewalks at x=±7, buildings from |x|>9; abandoned cars at x=±2.2; lamp posts at x=5.6.
- `room` — interior 8×8 m (x,z ∈ [-4,4]), floor y=0, ceiling 3.2; window on the back wall (z=-4) at x=1.5. Optional `"wall": "#hex"`. Add furniture with props (bed, drawer, radio, notebook…).
- `farm` — field; **silo** at origin (radius 3, 18 m high, dome top ≈ y 19 at centre, open hatch at (-0.8,19,0.4)); rusty **pipe** on the +x side at x=3.25 from y=1 to 18 (hang on it at x≈3.62, face -90); **barn** at (16,0,10); trees, hay bales, fence at z=-20.
- `silo_inside` — dark round interior (radius 6), light shaft from the hatch above, three rings of hanging **sacs** with pulsing red hearts (y 6–16). Use `time: "dark"`.
- `barn_inside` — 14×20 m barn, wooden posts at x=±3, light slats on the back wall.
- `bridge` — wooden bridge along x (x∈[-14,14], deck y=0, railings z=±1.5) over a ravine (water at y=-13.8).
- `hallway` — narrow corridor along z (x∈[-1.5,1.5]), ceiling lamps (off with `time: "dark"`).
- `void` — plain dark ground (fallback).
- `wilderness` — frontier land (1800s North America): grass clearing x∈[-10,10], pine forest around, **river** along z at x≈18 (rocky banks at x≈11.6 and 24.4), hills. `seed` changes the layout.
- `prairie` — open grassland with low grass, a few trees, rocks, wide horizon (long journeys, the crawl).
- `alps` — high alpine pass (Ötzi, ~3,200 m, above the tree line): rocky ground with snow patches, open area x,z∈[-10,10], small **meltwater pool** at (6,0,-6), rock hollow at (-4,0,-4), snowy ridges at |x|>34, big peaks all around. `seed` changes rocks/snow.
- `fort` — wooden stockade (frontier fort): walls x=±15 and z=-35, gate wall at z=-5 with an opening at x∈[-2,2]; blockhouse (-10,·,-30), tents, campfire (3,0,-15); river at x≈30.

**time**: `day`, `sunrise` (warm low sun in the east, +x — Silent City finale), `sunset`, `dusk`, `night` (moon + stars), `dark` (almost no light — use with a `flashlight` act or `lamp`/`flare` props).

**kind** (characters, all ~1.8 m unless noted): `hero` (cap, grey hoodie, brown backpack), `old` (grey creature, white eyes, long arms, hunched),
`new` (black speaker creature, big eyes with pupils, pointed ears, glowing veins, very long arms), `daywalker` (small grey, no face, ~1.1 m), `person`.
History people (TRUE STORIES): `trapper` (Hugh Glass: fur hat, beard, buckskin), `frontiersman` (brim hat, beard), `knight` (helmet + mail), `peasant` (hood), `caveman` (hair, beard, hide), `iceman` (Ötzi c. 3300 BC: bearskin cap with chin strap, beard, coat of light/dark hide strips to the knees, quiver on the back; slightly smaller).
Change looks per character with `"look": {"coat": "#hex", "limb": "#hex", "skin": "#hex", "hat": "cap|fur|brim|helmet|hood|bearcap|none", "beard": "#hex"|null, "hair": "#hex", "belt": "#hex"}` (e.g. two different trappers). Extra look keys: `"stripes": ["#light", "#dark"]` (striped coat), `"skirt": true` (coat to the knees, needs stripes), `"quiver": true`, `"cap": true` (navy cap, e.g. modern hikers). Turn them off with null/false (e.g. the Iceman's body in the ice).
`"holds": "rifle" | "knife" | "bow" | "copper_axe"` puts the prop in the right hand (`bow` is vertical when the act is `aim`, hangs along the arm otherwise).
**Animals** (`kind`): `grizzly`, `horse`, `wolf`, `ibex` (Alpine ibex, big ridged horns + goat beard) — acts: `idle`, `sniff`, `walk`, `run` (with `to`), `rear` (stands up), `roar`, `swipe` (rear + claw attack), `lie`, `graze`. The camera `on` an animal targets its head.
A cast entry with `"n": 12, "spread": 8` makes a group (horde) around `at`.

**act**: `idle`, `look` (`turn`: radians, `tilt`), `look_down`, `walk`, `run`, `sneak` (with `to`: moves from `at` to `to` over the beat),
`wave`, `point`, `flashlight` (adds a real spotlight from the hand), `crouch`, `hang` (both arms up, legs swinging), `slide` (hang + move with `to`),
`climb` (with `to`), `fall` (with `to`), `lie`, `sit`, `scream`. History: `crawl` (face down, dragging forward; give `to`), `limp` (with `to`), `carry_rifle`, `aim`, `lie_face` (face down, arms by the side; here `face` = the direction the HEAD points — e.g. the Iceman found in the ice).

**props**: `radio`, `knife`, `ladder` (`h`), `rope_ladder` (`h`), `crate`, `car` (`color`), `sac`, `tree` (`s`), `hay`, `barrel`, `flare` (red light),
`lamp` (`color`, `power`, `range`), `photo`, `notebook`, `bed`, `drawer`. History: `rifle`, `campfire` (animated flames + flickering light), `tent`, `log` (`l`), `rock` (`s`), `pine` (`s`), `canoe`, `blood` (small dark stains, never gore). Ötzi: `bow` (1.82 m unfinished yew stave, vertical; `string: true` adds a string), `arrow` (points +z; flint tip, feathers), `copper_axe`, `quiver`, `birch_box`. Finale: `fire` (`s` size, `power`, `smoke: false`; animated flames + light + rising smoke — burning barn/silo/creature; put it ON a roof, not inside a building).
Any prop with `"to": [x,y,z]` moves from `at` to `to` over the beat (e.g. a flying arrow: `{"type": "arrow", "at": [0,1.25,-6.5], "to": [0,1.2,-0.6]}`). Optional `face`, `rot` [x,y,z degrees], `scale`.

**cam**: `shot` = `extreme` | `close` | `medium` | `wide` | `extra_wide` | `low` | `high` | `top` | `over_shoulder` (with `at`: the point the hero looks at);
`on` = character id (default `hero`) or [x,y,z]; `angle` = degrees around the character relative to where it faces (0 = in front, 90 = its left side, 180 = behind);
`move` = `push` | `pull` | `orbit` (`dir` ±1) | `rise` | `drop` | `static`; `dist`, `h`, `fov` override the shot; `shake` 1–3.
Free camera: `{"from": [x,y,z], "to": [x,y,z], "look": [x,y,z], "fov": 45}` (moves from→to over the beat).

## Rules for good 3D beats
- Every beat a different camera (shot/angle) than the one before; at least every 2–3 beats a different place or a big camera change.
- Faces: the camera must not sit inside walls/silos — keep it on the open side. A character facing a wall can only be shown from behind/side.
- Dark scenes need a light: `flashlight` act, `lamp`, `flare`, or `time: "night"` (moonlight), never `dark` without one.
- First beat of every part/cut = the most dramatic image (hook). Show the hero's face (angle 0–60) at emotional moments.
- **Adding a new set/prop/act** is allowed: add it to `scene3d.html` in the same low-poly style (flat-shaded `M()` materials), document it here, and never change how existing ones look (older episodes use them).


Tested example shots: `episodes/examples/s3d_hugh_glass.json` (bear attack, camp at night, crawl, fort arrival, close-ups),
`episodes/examples/s3d_otzi.json` (Iceman close-up, walking to the pass, ibex, aiming the bow, resting with axe, flying arrow, 1991 hikers find the body, extra-wide pass, valley at sunset),
`episodes/examples/s3d_silent_city_ep9.json` (finale: twelve daywalkers on the garage roof at night, rooftop sunrise close/wide, daywalkers in the sun, silo nest with flare, burning barn, burning silo, the speaker burning at sunrise).

## Added for Ep 9 (finale)
- time `moonlit`: a brighter `night` — use it for outdoor night scenes (plain `night` is hard to read on phones).
- props `fill` (invisible point light: `color`, `power`, `range`; use instead of `lamp` when the glowing ball would be in frame), `flare_off`, `torch`.
- Vertical framing is NARROW: half the visible width ≈ 0.22 × distance at fov 44. Two characters side by side need 4–5 m distance.
- time `predawn`: last minutes before sunrise (orange horizon, stars still visible).
- props: `roof_house` (stairhouse 3×2.7×3, door on +z; `open`/`openTo` degrees animated, `bolt`, `boltTo`), `steel_door` (`shake`), `crack` (`n`, `seed`; flat on a wall, grows down),
  `work_lamp` (tripod spotlight along +z; `off`, `turn_on`, `die`), `battery` (`level` 0–1), `lighter`, `smoke_column` (`h`; burning nest on the horizon, place it 100+ m away at y≈-40),
  `glint` (`s`; mirror flash far away), `facade` (window grid on an outside wall, origin = top centre, `w`, `h`).
- `rooftop`: keep the area around (-7.5,0,4) free for `roof_house` with `face: 90` (door at x=-6, looking at the sunrise).

## v2 characters and props (21/12/2026 — ChatGPT patch + Claude fixes; see handoff/3D_UPGRADE_REVIEW.md)
Kinds: `new_v2` (the monster: hinged jaw that opens on `scream`, teeth, glowing eyes, claws, ribs), `daywalker_v2`
(small grey ones, uneven walk), `hero_v2`, `person_v2` (faces with lids/brows/nose, collar, pockets, shoes).
Any `_v2` kind (or `"v2": true` on the shot) turns on: moon + cold rim light and fog at night (`"moonlight": false` to keep the
old light), contact shadows, `car_v2` instead of `car`, and obstacle avoidance for `walk`/`run` with `to` (`"avoid": false` to
disable, `"avoid": true` to use it with old kinds). Props are solid unless `"solid": false`. `python3 engine/qc3d.py` fails a
beat when a character overlaps a solid prop for 3 frames and prints OpenCV warnings (too dark / uniform / one tone).

### Extra v2 options (Ep 9 re-render, 21/12/2026)
- `"skip_cars": [3]` on a `street` shot removes abandoned car number 3 (0–6) — car 3 stands in the middle of a horde at z≈-9.
- `flashlight` cast entry: `"aim"` (height of the beam target 10 m ahead, default -1.2; 1.6 lights a face) and `"beam"` (strength, default 60; 20 for close subjects, otherwise the monster turns pink).
- `"turn": 0` in `look` means the default 0.6! Use `"turn": 0.001` to look straight ahead.
- `roof_house` / `fire`: give `"solid": false` when a character stands in the doorway or burns, otherwise the avoidance freezes it.
- v2 heads are bigger: use `dist` ≈ 15 % larger than in v1 for `close`/`extreme`. Fire next to a body: put the flames IN FRONT of the legs.
- Example of a v1 → v2 conversion: `episodes/ep09/make_v2.py` (writes episode_v2.json; render with `WDYDN_V2=1`).
