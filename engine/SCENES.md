# Scene reference (engine/render/renderer.js)

Canvas 1920x1088 (shown as the 16:9 panel). Ground line y=900. Elements are drawn in order (back to front).
A scene: `{"elements": [...], "label": "DAY 72", "overlay": "BIG TEXT.", "overlayAt": 0.15, "camera": {"zoom": [1, 1.06], "pan": [[0,0],[-80,0]], "focus": [x,y], "shake": 2}, "tint": ["#000", .35], "vignette": .35}`
Element: `{"type": ..., "x": .., "y": .., "scale": 1, "rot": 0, "opacity": 1, "anim": [{"prop":"x","from":600,"to":1100,"t0":0,"t1":1,"ease":"inout"}], "loop": {"bob":4,"shake":2,"flicker":true,"pulse":.05}, ...props}`
`t0/t1` are fractions of the beat (0..1). For characters, `y` is the feet position (default ground 900).
TikTok cut: a beat with `"tt": false` (helper: `B(text, scene, tt=False)`) is left out of the TikTok version; a part with `"tt_hook": "TEXT."` (`{"beats": P1, "tt_hook": "..."}`) shows that text huge on the first TikTok beat (scene flag `hookBig`).
Easiest: copy `episodes/ep06/make.py` and use its helpers (`S`, `E`, `mv`, `B`, `fortress_ext`, `apt`, `stair`, `roof`, `suburb`, `city_day`, `radio_scene`).

## Backgrounds (full frame, x/y default 0)
- `sky` sky=day|overcast|dusk|sunset|dawn|night|darknight|storm|interior|black|red or ["#top","#bottom"]
- `stars` (count, seed) · `skyline` (seed, color, windows: "dark"|"lit", minH, maxH, base) · `ground` (color, y, markings, ash, sidewalk:false, seed)
- `field` (color, seed) · `river` (y0, color) — animated ripples · `rect` (x0,y0,w,h,color,opacity)
- `room` (seed, wall, floor, dark, windowSky, windowX, items: sofa, lamp, shelf, rug, picture, table)
- `stairwell` (floorNumber, wall, dark) · `rooftop` (solar)

## Objects (placed with x/y)
- `sun` (r, color, rays:false) · `moon` (r) · `cloud` (w, color, opacity)
- `house` (style: gable|brick|siding|garage|cottage, seed, color, roof, w, h, dark, boarded, bush:false) — vary seeds/styles, never 3 identical
- `tower` (the dark nest tower; w, h, lit) · `block` (YOUR 10-floor fortress; ladder, ladderTo, dark, litTop) · `garage` (parking garage next to it; w, h)
- `tree` (seed, size, dead) · `fence` (w) · `barricade` (w, seed)
- `car` (moving, wreck, headlights, color, facing) — the silent white EV
- `item` kind = fuel_can | flare | flares_box | lighter | flashlight | oil_bottle | work_lamp (on) | rc_car (speaker) | backpack | water | can_food | battery | radio | map | crowbar | rope | solar_panel | speaker | blood_drops
- `barrel` (open, color) · `lid` · `puddle` (w, color) · `footprints` (count, color) · `fire` (size) · `smoke`
- `nest` (count, torn, seed) · `arm_closeup` (wound, healed) · `window_closeup` (hand, beam, sky, wall) · `mud_drawing` (floors)
- `notebook` (lines: ["text", {"t":"red text","red":true}] — first 6 lines left page, rest right page)
- `beacon` (blinking light; color, speed, phase) · `radio_glow` · `clockface` (hour, minute) · `bigtext` (text, size, color)

## Characters
- `hero` pose = stand|walk|run|scared|point|hold|crouch|sit|raise; facing right|left; item (any item kind, in hand); flashlight:true (beam). Use scale≈1.15 in normal shots.
- `creature` (old ones) pose = stand|walk|run|scream|sleep|dead|crawl; color; phase; mouth (crawl)
- `horde` (count, seed, x0, x1, y0, y1, pose, facing, **size** for creature size — do not use `scale` on a horde)
- `daywalker` (the newborn; small smooth grey, no face) pose = stand|walk|run|raise|raise_left; color
- `daywalker` also: pose hold|point|cut, `item` (e.g. knife) in hand, `tilt` (head, degrees)
- `talker` = the speaking creature (almost black, glowing veins, huge eyes, pointed ears). Feet at y; close-up: scale 2.7, y 1560.

## Ep 7 assets
- `rope_ladder` (h, w, sw; top at x/y) · `rope_closeup` (cut 0|1|2, knife, tight, gray hand, bg, wall; centre 960,544) · `knife` / item kind knife
- `photo` (centre; smudge) · `photo_row` (n) · `handprints` (count, dx, s, color) · `coal_map` (step 1-4; centre)
- `bed` (sleeper, awake) · `nightstand` (open) · `curtains` (over a room window: x=windowX, y=260) · `house_stairs` (n, mark) · `doorway`
- `silo` (ladder) · `barn` · `bridge` (w) · `silo_top` (hatch, hatchX) · `silo_inside` (awake, beam, beamOp) · `sac_closeup`
- Ep 7 make.py helpers: `bedroom`, `hall`, `stairs_scene`, `living`, `farm`, `top`. Your old house = `house` seed 5 gable #ece3b4 roof #6b3f32, red door.

## Adding assets
Add a function in renderer.js, register it in `ASSETS`, keep the flat style: `#1d1f24` outlines (3–4px), flat fills, no gradients except glows.
Always run `python3 engine/qc.py episodes/epNN/episode.json /tmp/qc` and look at every sheet before building.
