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
- `fort` — wooden stockade (frontier fort): walls x=±15 and z=-35, gate wall at z=-5 with an opening at x∈[-2,2]; blockhouse (-10,·,-30), tents, campfire (3,0,-15); river at x≈30.

**time**: `day`, `sunset`, `dusk`, `night` (moon + stars), `dark` (almost no light — use with a `flashlight` act or `lamp`/`flare` props).

**kind** (characters, all ~1.8 m unless noted): `hero` (cap, grey hoodie, brown backpack), `old` (grey creature, white eyes, long arms, hunched),
`new` (black speaker creature, big eyes with pupils, pointed ears, glowing veins, very long arms), `daywalker` (small grey, no face, ~1.1 m), `person`.
History people (TRUE STORIES): `trapper` (Hugh Glass: fur hat, beard, buckskin), `frontiersman` (brim hat, beard), `knight` (helmet + mail), `peasant` (hood), `caveman` (hair, beard, hide).
Change looks per character with `"look": {"coat": "#hex", "limb": "#hex", "skin": "#hex", "hat": "cap|fur|brim|helmet|hood|none", "beard": "#hex"|null, "hair": "#hex", "belt": "#hex"}` (e.g. two different trappers).
`"holds": "rifle" | "knife"` puts the prop in the right hand.
**Animals** (`kind`): `grizzly`, `horse`, `wolf` — acts: `idle`, `sniff`, `walk`, `run` (with `to`), `rear` (stands up), `roar`, `swipe` (rear + claw attack), `lie`, `graze`. The camera `on` an animal targets its head.
A cast entry with `"n": 12, "spread": 8` makes a group (horde) around `at`.

**act**: `idle`, `look` (`turn`: radians, `tilt`), `look_down`, `walk`, `run`, `sneak` (with `to`: moves from `at` to `to` over the beat),
`wave`, `point`, `flashlight` (adds a real spotlight from the hand), `crouch`, `hang` (both arms up, legs swinging), `slide` (hang + move with `to`),
`climb` (with `to`), `fall` (with `to`), `lie`, `sit`, `scream`. History: `crawl` (face down, dragging forward; give `to`), `limp` (with `to`), `carry_rifle`, `aim`.

**props**: `radio`, `knife`, `ladder` (`h`), `rope_ladder` (`h`), `crate`, `car` (`color`), `sac`, `tree` (`s`), `hay`, `barrel`, `flare` (red light),
`lamp` (`color`, `power`, `range`), `photo`, `notebook`, `bed`, `drawer`. History: `rifle`, `campfire` (animated flames + flickering light), `tent`, `log` (`l`), `rock` (`s`), `pine` (`s`), `canoe`, `blood` (small dark stains, never gore). Optional `face`, `rot` [x,y,z degrees], `scale`.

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


Tested example shots: `episodes/examples/s3d_hugh_glass.json` (bear attack, camp at night, crawl, fort arrival, close-ups).
