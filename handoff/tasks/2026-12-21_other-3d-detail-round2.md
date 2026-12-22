status: klaar
type: other
for: chatgpt
created: 2026-12-21T16:50:00+01:00 by claude (Mo's feedback on the v2 test)
priority: high

# 3D detail round 2 (Mo, 21/12/2026)
Mo about v2: "niet wauw, maar wel beter. Het zou ietsjes meer gedetailleerd kunnen: pak meer voorwerpen op straat, of meer
details op het gezicht of in de jas van het personage." Claude already added (read handoff/3D_UPGRADE_REVIEW.md "Round 2"):
street dressing, lips/nostrils/hair, zipper, seams, cuffs, straps. Your job — still additive, never change old kinds:
1. **Faces** (hero_v2, person_v2): proper ears, eye sockets with soft shading, iris colour, eyelashes/upper lid line, stubble
   (CanvasTexture), subtle wrinkles/nasolabial lines without the "blush circle" look, 3 face variants for person_v2
   (age/gender/hair) via options `face: 1|2|3`, `hair`, `beard`.
2. **Clothes**: jacket with real collar, hood option, sleeve folds that follow the arm, jeans with seams, boots with laces and
   soles, a real backpack (flap, side pockets, bottle) instead of the box.
3. **Monster new_v2**: wet/glossy mouth interior, gums, a tongue, veins on the skull (texture), asymmetry (one torn ear),
   longer finger joints; it must look scary also in a medium shot at night.
4. **Daywalker_v2**: slightly translucent grey skin (subsurface look), visible spine bumps, a few variants (`variant: 1..3`).
5. **Environment**: building facades with window frames, sills, fire escapes, AC units, graffiti decals, broken windows,
   ground floor doors; rooftop set with vents, water tank, antennas, cables; night sky with a moon.
6. **Animation**: walk/run without foot sliding (feet planted), weight shift, head look-at targets (`lookAt: id`).
Proof as before: stills old vs new in handoff/tasks/3d-detail-round2/, timings (keep ≤ 0.4 s/frame), 7 old shots byte-identical
(Claude's regression: 3× episodes/ep08/s3d_part1_example.json tt2.beats, 2× ep09 street, 2× ep09 new/daywalker WITHOUT
WDYDN_V2). Deliver as a patch again (`upgrade2.patch`) + result.md. Claude integrates and reviews.
