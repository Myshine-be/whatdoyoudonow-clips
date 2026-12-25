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

## TRUE STORIES in v2 — historical people + medieval sets (Scout 22/12/2026, True Story #3 William Marshal)
New `_v2` kinds with the v2 face but NO modern clothes (`hist: true`): `iceman_v2` (Ötzi: dark skin per 2023 DNA, striped hide
coat to the knees, bearskin cap, quiver — use this for Ötzi from now on), `knight_v2` (mail hauberk + coif + conical nasal helmet),
`marshal_v2` (William Marshal: mail, coif, brown hair, surcoat in his arms gold/green with a red lion; slightly tall),
`soldier_v2` (quilted gambeson + nasal helmet), `king_v2` (long red robe, blue cloak, crown, grey-brown beard: King Stephen),
`lord_v2` (tunic + cloak, beard: John Marshal; Richard = `"look": {"coat": "#b3201e", "tunic": "#b3201e", "cloak": null, "hair": "#b0703a", "beard": "#b0703a"}`),
`queen_v2` (gown, veil, crown: Eleanor), `boy_v2` (5-year-old William, scale .58; with `"scale": 1.2` + `"look": {"crown": true, "tunic": "#b3201e", "coat": "#b3201e"}` = Henry III aged 9), `peasant_v2`.
Look keys for these kinds: `hat` (`coif` | `nasal` | `greathelm` (hides the face) | `veil` | `bearcap` | `hood` | `none`), `crown`, `hair`, `beard`, `longHair`,
`mail`, `quilt`, `tunic` (true or colour), `robe`, `gown`, `cloak` (colour or null), `surcoat` (`"marshal"` | `"royal"` | ["#c1","#c2"] | null — no surcoats in 1150s–1180s!), `belt`, `child`.
Old knights grey hair: `"look": {"hair": "#d4d0c8", "beard": "#d4d0c8"}`.
Cast extras: `"shield": "marshal" | "royal" | "#hex" | ["#c1","#c2"] | {"arms": …, "shape": "kite"|"heater"}` (carried on the left in front of the body; kite for 1150–1190).
**Riders**: horse entry with an `id`, then the person with `"rides": "<horse id>"` (list the horse first). Rider acts: `ride` (reins), `charge` (lance forward,
use `"holds": "lance"`), `raise` (sword up), `look`. Horse extras: `"caparison": "marshal" | "royal" | ["#c1","#c2"]`, `"saddle": true` (automatic with a rider).
The camera follows a moving rider with `"on": "<rider id>"` (static move) — a fixed `from` loses a galloping horse.
New acts: `raise`, `stop` (king's hand out: "stop!"), `kneel`, `guard` (sword + shield up), `strike` (sword blows, loop), `hold_hands` (hands forward, e.g. pulling
ropes), `child_play` (sitting, hands moving). Do NOT use `kneel`/`sit` with `robe`/`gown` kinds (the robe goes through the floor) — use `look_down`.
Props: `sword` (grip at origin, blade along +z like `knife`), `lance` (3.6 m), `shield` (`arms`, `shape`, `lean`), `banner` (`arms`), `pavilion` (`colors`, `r`),
`trebuchet` (traction trebuchet, ropes/short arm toward local -z = the target, long arm + sling down at +z; `arm` 0 = loaded … 1 = thrown, `fire: true` animates it,
`stone: true`; keep people ≥ 2 m from its centre or qc3d flags an overlap), `hedge` (`l`), `effigy` (stone knight on a tomb), `church_column`.
Sets: `castle` (stone curtain wall: outer face z=-10.75, gate x∈[-1.3,1.3], towers, keep; `"timber": true` = wooden palisade on a motte (Newbury 1152),
wall-walk: stand at y=3.43, z=-12.8 behind the palisade; `"camp": true` = pavilions + royal banner in the field at z 14–20), `tourney` (green field, pavilions
in an arc behind z≈-14…-24, banners at z=-12, rail at z=-9, church far away), `church_inside` (Temple Church "Round": columns at radius 5, use with `effigy` at 0,0,0).
**`horse_v2`** (ChatGPT patch, reviewed + merged by Scout 23/12/2026): courser with long head, jaw, lidded eyes, nostrils, mane locks, forelock,
swinging tail, knees/hocks; acts `idle`, `run` (gallop, `"speed"`), `rear`. Use it for ALL new riders (old `horse` stays for old episodes). Works with
`"rides"` (riders straddle it with legs outside the cloth) and `"caparison"` (horse_v2 gets its own fitted cloth: back + skirt to above the knees, split at
the tail, per pale: horse's right = first colour). Compact warhorse, not a draft horse (Exeter warhorse project). Examples: `*_hv2` keys incl. `richard_rear_hv2`.
Tested examples: `episodes/examples/s3d_william_marshal.json` (11 shots), `episodes/examples/s3d_otzi.json` → `iceman_v2_close`, `iceman_v2_climb`.

## TRUE STORY #4 Shackleton's Endurance — polar assets (Scout 23/12/2026)
Times: `polar` (low pale Antarctic sun), `storm` (grey sky, Southern Ocean).
Kind `explorer_v2` (Endurance men: green Burberry gabardine smock with the hood rolled down, wool trousers, mitts, knitted beanie). Look keys:
`hat`: `woolcap` | `balaclava` (open face) | `none`; `beard` (they grow beards on the ice), `coat` (e.g. `#7a6a4a` khaki), `hatColor`, `mitts`.
Shackleton = `explorer_v2` (+ `"beard"` later in the story; clean-shaven at the start).
Sets: `pack_ice` (frozen Weddell Sea: floe y=0, pressure ridges at r≈20–28, dark leads + icebergs far away; `"camp": true` = Ocean/Patience Camp:
5 tents at x -6…7, z -11…-14, 3 boats at x 9…14, sledge (-8,·,-3), crates (5,·,-12); `"leads": false`), `southern_ocean` (animated swells, calmer near the
origin so a boat at 0,0,0 + its crew sit right; `"swell"` multiplier; `"island": [x, z]` = snowy island cone on the horizon), `elephant_beach` (Point Wild: dark
shingle x∈[-15,15], z∈[-12,8], sea beyond z>8, grey cliffs + glacier far behind).
Props: `endurance` (barquentine, bow +z, 44 m; deck y=4.4 → give `"solid": false` when people stand on it; `tilt` degrees, `crushed: true` (ice piled on both
sides, broken yard), `sink` 0..1, `groan` (tiny shudder), `name: true` = brass ENDURANCE above a star on the stern, `sails: true`),
`lifeboat` (whaler 6.9 m, bow +z; `caird: true` canvas deck + mast + sail; `bob: true` gentle rocking; `upturned: true` (+ `hut: true` stone walls + canvas = the
Elephant Island hut — use two upturned boats side by side); crew: sit at y≈.62 inside, z between -2 and 2), `polar_tent`, `sledge` (`load`), `crate_stack`,
`emperor_penguin` (`s` .55 = Adélie-sized, `waddle`), `seal`, `iceberg` (`s`, `seed`).
Never show the dogs or the cat being killed (research.md). Tested examples: `episodes/examples/s3d_shackleton.json` (8 shots, qc3d clean).
Still missing (next Scout run): South Georgia mountains + glacier crossing, Stromness whaling station, steam tug Yelcho, sextant/camera props.

## Exploded-view explainer beats
See EXPLODE3D.md — separate page `render3d/explode3d.html`, render with `page="explode3d.html"`.

## Detailed people (`_z` kinds, 24/12/2026)
`trapper_z` (Hugh Glass: full beard, fur cap, buckskin with fringe) and `frontiersman_z` (long hair, stubble, brim hat).
Real faces (nose, brows, lashes, catchlights, lids, folds, ears), strand hair/beard/fur, fabric/skin materials.
Same acts as every person: our rig runs hidden and drives the figure (render3d/zfig, MIT, see zfig/README.md).
New `_z` kind = a KINDS entry with a `z` block: {outfit:'frontier'|'vest'|'chainmail'|'plate'|'knight'|'archer',
skin, hair, beard, beardStyle:'full'|'goatee'|'stubble'|'none', hairStyle:'quiff'|'messy'|'long'|'bald',
hat:'fur'|'brim'|'none', shirt, legs, fur, felt, age:0..1, brow}. Cast option `"talk": true` moves the mouth.
Use with `"look": true` (LOOK.md). Pending Mo's approval before the night run uses them by default.

### Natural motion for `_z` kinds (render3d/zfig/motion.js, 24/12/2026)
- Steps are driven by the distance travelled (`to` / path) with leg IK: feet stay planted. For a natural walk give
  a `to` about 1-1.5 m per second away (run 3-4). Any standing act + `to` (e.g. `carry_rifle`) also walks.
- Standing acts breathe, shift weight, move the head and blink. `sit` rests the forearms on the knees and adds a
  log to sit on (`"seat": false` to leave it out).
- `"holds": "rifle"`: both hands hold it. `carry_rifle` = across the chest, `aim` = butt in the shoulder;
  `"pitch": 0.12` aims up (radians).
- Still old stiff poses: climb, hang, slide.

### Round 4 (24/12/2026): sculpted faces and hands, floor acts, litter, landscape, grizzly
Everything below needs `"look": true` and `_z` people. Example with all of it: episodes/true01-hugh-glass/proof_v3.py.
- **zfig/sculpt.js**: head = one sculpted surface (SDF -> surface nets) with jaw, wince and frown morphs, real eyes and
  lids, combed hair/beard/fur. Hands with fingers (relax, grip, fist, flat, claw). Test bench: render3d/facelab.html.
- **Per person**: `"z": {...}` in the cast entry overrides the kind: skin, hair, beard, beardStyle, hairStyle, hat, fur, felt,
  shirt, legs, eyes, age, width, nose, gaunt. Give every named person his own look and keep it the whole episode.
- **mood**: pain | hurt | fear | angry | sad | scream | sleep | dead | calm (default follows the act). `talk: true` moves the mouth.
- **Acts**: crawl (hands dig in, wounded right leg trails), lie, lie_face, fall, crouch, limp + `"holds": "crutch"`,
  carried + bearer_front / bearer_back (litter).
- **Litter**: prop `litter` at y 1.06 with `to`; the man on it = act `carried`, y 1.13, z = litter z + .22; front bearer z =
  litter z + 1.85, back bearer z = litter z - 1.85. All four move the same distance. Nothing else may stand in for a litter.
- **nature.js**: pines, berry bushes (pine with s <= .7), rocks, logs, campfire. **zfig/bear.js**: sculpted grizzly.
- Camera: `look` + `lookTo` = tracking shot; `on` = who is in focus (depth of field), also with a `from` camera.

### TRUE STORY #3 in the new look: 12th-century people (Scout, 24/12/2026)
zfig option `medieval` on the `frontier` outfit (zfig/human.js `medievalHead` / `medievalBody`, additive: old kinds unchanged,
regression ep08 + Hugh Glass + Ötzi look shots pixel-identical). Use with `"look": true`.
- Kinds: `marshal_z` (mail hauberk + coif, surcoat with the Marshal arms: per pale gold/green, red lion rampant facing dexter, sword),
  `marshal_helm_z` (+ conical nasal helmet), `marshal_old_z` (the regent at ~70, grey full beard, 1217), `knight_z` (mail, nasal helmet,
  no surcoat = 1150s–1180s), `knight_coif_z` (mail + coif, young), `king_z` (King Stephen: ankle-length red robe, blue cloak, crown),
  `lord_z` (tunic, red cloak, sword: John Marshal / nobles / Richard with a per-cast `z` override), `boy_z` (William at five or six: green tunic, bigger head).
- `z.medieval` = {mail, head: 'coif'|'helm'|'crown'|'hair', surcoat: [dexter, sinister] or one colour, lion, tunic, hose,
  long: 'short'|'knee'|'ankle', cloak, sword, child}. Override per person: `"z": {"medieval": {...}, "hair": ...}` in the cast entry.
  Example Richard (1189, plain red, NO three lions): `{"kind": "lord_z", "z": {"outfit": "frontier", "medieval": {"tunic": "#b3201e", "hose": "#4a3a2a"}, "hair": "#b0703a", "beard": "#b0703a", "beardStyle": "full"}}`.
- Sizes: _z people are ~2.2 units tall (head at y ≈ 2.1–2.2), boy_z head at ≈ 1.3 → aim the camera there.
- Tested acts: idle, look, stop, guard (+ holds sword + shield), child_play, raise. NOT ready with zfig: **riding** (`rides`: legs do not
  straddle, sits on the old block saddle) and **kneel** (legs break) → task handoff/tasks/2026-12-24_other-zfig-riding.md. Until then use
  standing shots, or the old v2 riders.
- An ankle-length robe (king_z) is for standing shots; walking legs can poke through the hem.
- Examples: episodes/examples/s3d_william_marshal.json keys `*_z` (8 shots, qc3d clean).

## Middle Ages + things people talk about (25/12/2026, medieval.js, map.js — look shots only)
Sets: `downs` (`castle`: "timber"|"stone", `camp`), `round_church` (also the dark table for close-ups), `map`.
Horses: `horse_z` (bay), `horse_z_chestnut|black|grey`; acts idle, walk, trot, run, rear, fall, graze; `saddle: true`; rider: `"rides": "<horse id>"`.
Props: pavilion, banner (`arms`), trebuchet (`arm`, `fire`, `at_t`), hedge, flowers, oak, army, charter, tomb, sword, lance (`bare` = no flag), shield, table, book, coins,
crown, helmet, meal, anvil, barrels, bed, blanket, cloak_fold, rail. Table props stand at y .95 (`P("coins", (0, .95, 0))`), camera from above.

## TRUE STORY #5 Apollo 13 (1970) in the new look (Scout 25/12/2026, engine/render3d/space.js — look shots only)
Additive: regression ep08 ×3 + Hugh Glass ×3 + Marshal `_z` ×1 pixel-identical. Republish the Renderstudio (make_studio.py) before rendering on the laptop.
- **Set `space`**: black sky, 4,000 stars, Earth (`"earth": [x, y, z, r]` or false; clouds, slow spin, thin blue atmosphere) and Moon (`"moon": [x, y, z, r]` or false).
  Use `"time": "day"` and `"look": {"vol": 0}` (no god rays in a vacuum). Keep the Moon big and far (r ≥ 300 at ≥ 400 away); a close Moon shows soft rings.
- **Prop `apollo`**: Odyssey CSM (silver service module with RCS quads, radiators, engine bell, high-gain antenna; cone command module, windows, heat-shield ring)
  docked nose-to-nose with Aquarius LM (grey ascent stage, gold-foil descent stage, folded legs). The CM nose/LM point to local +z; length ≈ 24 units → camera ≥ 30 away.
  Options: `blown: true` (bay with panel gone: tanks, fuel cells, torn skin, scorch; `bay` = angle in degrees of the hole around the axis), `vent: true` (white oxygen
  cloud streaming out of the bay, animated; number = speed), `lm: false` (after Aquarius is cast off), `csm: false` (LM alone), `tumble` (slow roll).
- **Set `mission_control`** (Houston, 1970): rows of grey consoles with green/white text screens at z 0, 3 (+.3 high), 6 (+.6 high), five per row at x = -11 … 11 step 2.75;
  big wall screen with the free-return path at z -12.9. Stand people at z = row + 1.1 (y = row height), face 180. Prop `console70` (`w`, `seed`) for extra desks.
- **Set `lm_inside`** (Aquarius, cold): two triangular windows with stars + frost (`"frost": false`), switch panels left/right/front/back, dim blue window light + weak
  orange instrument glow (`"power": false` = darker). Two men stand side by side at x ≈ ±.5, z 1.25–1.35, face 165 / 195; camera at the front panel
  `{"from": [0.1, 2.5, -1.3], "look": [0, 2.05, 1], "fov": 64}` (they stood in the real LM; no seats).
- **Props `mailbox`** (the CO2 fix: square canister, grey tape bands + strips, cardboard arch, plastic bag, red suit hose; put it on the LM console top at y 1.76, z -1.25),
  `canister` (square CM type; `round: true` = LM type).
- **Kinds**: `astronaut_z` (off-white in-flight coverall, no space suit — give Lovell/Swigert/Haise each a `z` override: hair colour, age), `controller_z`
  (white shirt, dark trousers), `kranz_z` (flight director, short dark hair). zfig option `nopack` = modern jacket without the backpack.
- Never show anyone hurt. Examples: episodes/examples/s3d_apollo_13.json (8 shots).

## Rainforest, airliner, storm, free fall (jungle.js, 25/12/2026, True Story #4)
- `set: "jungle"` + `jungle: {clear, stream: {x, w, winding}, river: true, gap: [x, z, r], seed, open, fill, keep: [[x, z, r]]}`. Plants stay out of the camera's view by themselves. `gap` = hole in the canopy for shots that look up. `time`: day, sunset, night.
- `set: "cabin"` + `cabin: {flash: [seconds], dark: second the lights fail, full: true}` (window seat 1.86, middle 1.28, z -.52; `full` = passengers seen from BEHIND only).
- `set: "storm"` + `storm: {hit, break, roll}` (lightning strike, wing tears off). `set: "freefall"` + `fall: {from, to, spin, clouds, rain, fog}`.
- Props: `seat_row` (`belt`: seat number), `candy` (`n`, `out`), `glasses`, `hut`, `outboard`, `fuelcan`, `boat_z`, `search_plane`.
- Woman/girl: any `lord_z` with `girl: {hair, len, dress, print, dirt, one, up}` (see episodes/true04-juliane-koepcke-60/make.py). `act: "sit"` with `seat: false, upright: true` for a chair, `grip: true` holds the armrests; `hold: "shoulder"`.
- `window.probe(id, joint, [x,y,z])` gives the world position of a spot on the body, to aim a close-up.
