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

## Stories assets (stories/ — added for the nightly STORIES run; Silent City assets unchanged)
- `person` — villager of any era (feet at x/y like `hero`). Props: `tunic`, `legs`, `hair`, `skin`, `hat` none|hood|coif|crown|monk|helmet|cap|straw (`hoodColor`, `capColor`), `dress`, `beard` (`beardColor`), `longHair`, `cape` (colour), `belt`, `sick` (pale + spots), `bound` (rope), `shock`, `angry`, `shout`, `smile`, `eyesClosed`, `facing`, `item` (handheld: torch|pole|sword|staff|bowl|cloth|candle|rat|cloak|soap|scroll|bucket|phone).
  Poses: stand|walk|run|scared|point|hold|raise|cheer|cough|crouch|kneel|sit|lie. Close-up: scale 2.7–2.9, y≈1480.
- `crowd` (full frame) — many random villagers: count, seed, x0, x1, y0, y1, size, pose, facing, item + itemShare, angry, shout, smile.
- `cottage` (thatched medieval house: seed, w, h, wall, thatch, door open|boarded, lit, dark, smoke, mark) · `church` (stone church + bell tower; bell:true swings) · `manor` (lord's stone hall + tower + banner; lit)
- `well` · `cauldron` (fire:false, steam:false, liquid) · `rat` / `rats` (count, x0, x1, size) · `fleas` (w, h, count) · `cart` (handcart; cloak, load, moving)
- `ship` (medieval cog; sail, cross, flag) · `sea` (full frame; **top** = waterline) · `hills` (full frame; **top** = horizon, color) · `palisade` (w, open 0..1 — animate with animProps:["open"])
- `hut_in` (full frame peasant hut interior: wall, hearth/hearthX, fire, bed, window/windowX/windowSky, items table|herbs, dark) · `hall_in` (great hall: color, banners [x…], banner, throne/throneX, table)
- `wound_closeup` (infected | bandage) · `hands_wash` (soap) · `hill_barn` (burning) · `crosses` (graves: count, dx) · `parchment` (lines [str | {t, red}], size, lh, tilt)
- NOTE: full-frame assets are translated by x/y — never pass `y` to `field`, `hills`, `sea`, `crowd`; use their own props (`top`, `y0`).
- Example: `stories/001-the-plague-year/make.py` (helpers `village`, `square`, `stable`, `manor_ext`, `hall`, `chamber`, `kitchen`, `coast`, `hill`, `church_in`, `night_village`, cast presets).
- **1871 city (story 002, Great Chicago Fire)**: `storefronts` (row of wooden shops with false fronts + plank sidewalk, feet at y: seed, count, bw, dark, lit, burning 0..1, signs) · `plank_street` (full frame road + plank sidewalk: y, dark) · `firestorm` (full frame wall of fire: top, h, ground) · `embers` (full frame sparks: count, seed, dir ±1, y0, y1)
  `courthouse` (domed cupola + bell: bell, lit, burning, fallen) · `water_tower` (1869 Gothic stone tower: glow) · `waterworks` (brick pumping station + chimney: burning, dark) · `steamer` (horse-drawn steam fire engine: run, horse:false, smoke:false) · `horse` (run, color) · `lamppost` (lit) · `lantern` (lit, tipped) · `cow` · `headstone` (seed, cross) · `open_grave` (w) · `ruins` (burned walls/chimneys: seed, count, smoke) · `fire_map` (map of 1871 Chicago, centre 960,544: step 0–4 burned area, you [x,y], arrow, labels [{t,x,y,size,color}])
  `person` extra hats: bowler | bonnet | fireman (`capColor`); extra items: lantern | bundle | blanket (wet coat) | hose.
  Example: `stories/002-the-night-chicago-burned/make.py` (helpers `street`, `rooftops`, `riverbank`, `lake`, `water_front`, `park`, `grave`, `north_side`, `chimap`, `ruins_scene`).
- **Modern suburb (story 003, The Neighbor)**: `home` (big suburban house, feet at y: seed, color, roof, door, night, lit "all"|[0,1,2], garage, tilt, crack, porch, number) · `lawn` / `suburb_road` (full frame; **top**, night) · `plank_fence` (w, h, night, gap) · `dig_hole` (w, ladder, glow, boards, night) · `camp_lamp` · `sandbags` (count) · `beams` · `pickup` (moving, load, night) · `van` · `police_car` (passenger = person props) · `mailbox` (open, letter, number) · `yard_sign` (text) · `note_paper` (lines, size, w, h, tilt) · `envelopes` (n) · `sink_pit` · `dustcloud` · `armchair` · `tea_table` · `house_plan` (circle)
  Full-frame interiors: `bedroom_in` (night, lamp, door 0..1, picture tilt°, crack 0..1, tilt°, bed:false, bedX, sleeper|awake, time, glow, curtains — animate door/picture/crack/bedX with animProps) · `kitchen_in` (night, crack, mug, glow, curtains) · `living_in` (wall, night, pics:false, view = home props seen through the window) · `tunnel_in` (light 0..1, lamp, lampX, signs [front→back]) · `tunnel_wall` · `phone_view` (night video on a phone: door, time, wave) · `cutaway` (cross-section of two yards: dug 0..1, beams, cavity, fill 0..1, collapse 0..1, walter, bags, arrow, shaft:false, labels)
  Masks, draw LAST: `binocs` · `peephole` · `fence_gap` (gx, gw).
  `person` extras: hat beanie|headlamp|police (`capColor`), `glasses`, pose `dig`, items shovel|torchlight|torchdown|binoculars|crowbar|mug|letter|notepad|sack.
  Example: `stories/003-the-man-who-digs-at-night/make.py` (helpers `yard`, `street`, `bed`, `kit`, `paper`, `book`).
- **Mars base (story 004, 100 Days on Mars)**: full frame `mars_sky` (mode day|dusk (blue sunset)|night|storm, sun, sunX/sunY) · `mars_ground` (**top**, seed, night 0..1, color, tracks = x the rover tracks lead to, craters:false) · `dust_storm` (density 0..1, seed — overlay, draw after the scene) · `hab_in` (base interior: alarm (red flash), night, dark, window:false/windowX/sky/stormy, screens:false/screensX, bunk/bunkX, tally = number of day marks + tallyX) · `greenhouse_in` (health 0..1, lights:false, purple grow lamps, seed) · `airlock_in` (open 0..1 — animProps, light red|green, storm, dark) · `helmet_view` (mask, draw LAST: hud text, hudRed).
  Objects: `dome` (HARBOR BASE habitat, feet at y: lit, night, dust 0..1, breach, name, dish:false, dishBroken) · `solar_array` (n, dust, night) · `rover` (facing, moving, lights, night, dust) · `capsule` (crashed KESTREL on its side: name, hatch, smoke, chute:false, night) · `lander` (tall ship: flame, name, night — animate y for launch/landing) · `parachute` (w, color) · `oxy_machine` (broken = FAULT + sparks) · `radio_set` (wave, night, freq) · `earth_dot` (label) · close-ups (centre): `gauge` (value 0..100 animProps, label, unit), `console_screen` (title, lines [str|{t,red}], size, w, h, cursor:false), `mars_map` (base, target, route 0..1 animProps, labels).
  `person` extras: `hat: "astro"` (glass helmet; `visor`, `capColor` = neck ring) + `suit: true` (life-support pack, `packColor`); items wrench | tablet | brush | patch.
  Example: `stories/004-the-voice-on-mars/make.py` (helpers `mars`, `base`, `hab`, `screen`, `gauge`, `radio`).
- **Viking age (story 005, Reborn as Nobody)**: full frame `fjord` (**top** = waterline, snow, night 0..1, shore = y of a foreground strip, water, seed) · `deck` (on board a Viking ship; draw `sea` first: rail y, mastX (false = none), sail colour, storm, night, wet — people at y≈1010) · `longhouse_in` (inside: hearthX, fire, dark 0..1, loom/loomX, shields:false, beams:false, hearth:false) · `fog` (overlay: density 0..1 — animProps) · `ice_coast` (new land from the sea: top, beach y or false, night).
  Objects: `knarr` (Viking ship, waterline at y: sail, stripe, sailUp:false, dragon, shields, crew n, cargo, rowing, storm, night, phase) · `longhouse` (turf-roofed house, feet at y: w, h, snow, turf, lit, door "open", smoke, night) · `raven` (flapping; perched) · `viking_gear` (kind chest|barrel|sheep|axe_log).
  Close-ups (centre): `compass_bowl` (needle on a wood chip in a bowl of water: angle° 0 = north, animProps; sea = rocks; label) · `lodestone` (needles n, stroke 0..1 = a hand strokes a needle along it, animProps) · `north_map` (sea chart Norway–Iceland: route 0..1, wrong 0..1 (drift south), ship [x,y], labels).
  `person` extras: hat viking (round helmet + nose guard) | scarf (`capColor`); items needle | stone | oar | axe | shield | cup | knife.
  Example: `stories/005-the-viking-compass/make.py` (helpers `lh`, `farm`, `sea`, `deck`, `bowl`, `chart`, `coast`, `firelit` = dark fire-lit close-up background).
- **1912 ocean liner (story 006, the Titanic)**: `liner` (four-funnel liner side view, bow right, origin = waterline centre: funnels 4|1, funnelColor, night, lit, smoke, tilt + = bow down (animProps ok), part whole|stern|bow, breakX, masts:false, boats:false — draw a `rect` of sea colour over the hull below the waterline) · `iceberg` (w, h, seed, night, under:false)
  `crows_nest` (lookout basket on the foremast; ring = bell swings) · `boat_deck` (full frame: rail, davits [x], boats [x], wall, lamps [x], ice, tilt, night:false) · `lifeboat` (w, people, seed, num, oars, lamp, ropes, capsized, night)
  `cabin_in` (third-class cabin: water 0..1, tilt, dark, lifejackets, windowSky) · `corridor_in` (perspective corridor: water, tilt, dark) · `wireless_in` (1912 radio room: spark, dark)
  `rocket` (white distress rocket + burst at x/y: period, phase) · `atlantic_map` (step 1–3, labels) · `debris` (full frame floating chairs/planks/lifebelts: top, count, seed) · `floater` (person in the water: shock, breath, belt:false, tunic, skin, hair) · `deckchair` (folded)
  person: `lifejacket:true` (white cork vest) and `hat:"officer"`. Example: `stories/006-the-last-two-hours-of-the-titanic/make.py` (helpers `ocean`, `ship`, `deck`, `cabin`, `corridor`, `nest`, `card`, `amap`, `wireless`, `water`, `boatview`).
- **Attic light (story 007, The Neighbor)**: `attic_glow` (light in a home's gable window — place at home x−170·s, y−300·s, r=60·s: on:false, blink = Morse text e.g. "COME HOME" (blinks by real time, unit u s), beam = angle° of a light cone (178 = toward a house on the left), beamLen) · full frame `attic_in` (rafters, round window with a view of a house: windowX/windowY, viewLit, day; table with desk lamp on|blink, timer box (box:false), photo, dark) · full frame `hospital_in` (night, patient {hair, skin, beard, glasses} or null, awake, bedX, heart monitor) · `bus_stop` (shelter + bench + BUS sign, feet at y: night, name) · `ambulance` (feet at y: night, moving, facing; flashing lights)
  Close-ups (centre): `morse_strip` (paper strip: code text, reveal 0..1 letters decoded (animProps), title, size) · `laptop` (title, rows [{t, sub, red}], cursor) · `old_photo` (faded print: people [{x, s, …person props}], caption, night, tilt)
  Objects: `table_set` (table with plates n + cups, feet at y) · `newspapers` (n) · `walker` (walking frame). Example: `stories/007-the-light-that-never-goes-off/make.py` (helpers `street` with attic on|off|blink|fast + beam, `attic_close`, `stop`, `attic`, `hosp`, `lap`, `morse`, `floor`).
- **Undersea station (story 008, 100 Days Under the Ocean)**: full frame `ocean_bg` (night 0..1, floor = seabed y or false, rays (light shafts), snow (marine snow count), kelp, seed) · `station_in` (habitat tube interior: night, dark (power failing, flicker), cold (frost), alarm, leak/leakX (water down the wall), window:false/windowX + view empty|fish|eye|arm|net, bunk/bunkX, radio true|"dead"/radioX, tally/tallyX) · `fish_school` (full frame: count, seed, x0, x1, y0, y1, color, dir ±1) · `porthole` (mask, draw LAST: cx, cy, r, wall).
  Objects: `sea_station` (DEEP LANTERN on four legs, feet at y on the seabed: night, lit:false, name, cable:false, net (ghost net on the cable), leak (bubbles), floods (outside lights), hatch) · `octopus` (giant Pacific octopus, centre of the mantle: color, pale, flash (white/red), eye closed, reach 0..1 (one arm reaches right), light = beam angle° (holds a flashlight), netted) · `octo_eye` (huge eye close-up, centre: blink 0..1 animProps) · `ghost_net` (centre: w, h, seed, floats:false) · `minisub` (yellow sub PIKA, centre: crew n, lights, moving, facing, name) · `support_ship` (research ship R/V TIDEWATER, waterline at y: storm (rolls), night, crane:false) · `buoy` (power buoy with cable down: storm) · `light_cone` (beam from x/y: angle°, len, spread°, opacity) · `hose` (air hose from x/y to x2/y2: sag, kink) · `egg_den` (rock den with strands of white eggs: strands).
  Divers = `person` with `hat: "astro"`, `suit: true`, swim by setting the element's `rot` (helper `swim`). Lying in a bunk: pose lie + `flip: true` (helper `sleeper`). Example: `stories/008-the-knock-at-sixty-feet/make.py` (helpers `sea`, `station`, `inside`, `surf`, `port`, `eye`, `dark_water`, `screen`, `gauge`).
