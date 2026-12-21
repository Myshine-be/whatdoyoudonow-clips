# 3D upgrade v2 — review status (Claude, 21/12/2026)

**Status: APPROVED by Mo (21/12/2026 16:35)** — "niet wauw, maar wel beter"; he wants still more detail (more objects on the street,
more detail in faces and jackets). See handoff/3D_UPGRADE_APPROVED.md.

## What was integrated
- ChatGPT's `handoff/tasks/3d-upgrade/upgrade.patch` (new_v2, daywalker_v2, hero_v2, person_v2, obstacle avoidance,
  v2 night light, contact shadows, qc3d collision check) — applied to engine/render3d/scene3d.html and engine/qc3d.py.
- Claude's fixes on top:
  - v2 limbs: the old capsule limbs showed as black "mannequin joints" between the new shapes → they now use the body/skin
    material, so arms and legs are continuous.
  - hero_v2/person_v2: the chin oval left a light patch on the cheeks (looked like a stubble stain) → one head shape.
  - daywalker_v2: the mouth read as a smile → thin dark slit, darker eye hollows.
  - new_v2: subtler ribs (fewer, flatter, closer to skin colour), smaller eye halo (it looked like goggles).
  - `car_v2`: detailed abandoned car (windshield, side windows, pillars, door seams, handles, mirrors, rims, wheel arches,
    head/tail lights, bumpers, grille, plate, dust). Used automatically in v2 shots (any `_v2` kind or `"v2": true`);
    old episodes keep the old car.
  - qc3d.py: OpenCV checks per still (too dark, almost uniform frame, one tone filling the frame).
- Regression: 7 old shots (3× ep08 tt2, 2× ep09 street, 2× ep09 with new/daywalker) render byte-identical before/after.
- Test video: `clips/tests/v2_test.mp4` (14 s: daywalkers walking around a car, monster walking, scream close-up, hero).

## Known limits (honest)
Still a stylised low-poly look (software WebGL, ~0.25–0.35 s/frame). No crowd avoidance (two walkers can overlap),
no dynamic re-planning, buildings are still simple boxes, no film grain.

## Round 2 (Claude, 21/12 after Mo's feedback "meer detail")
- `streetDressing()` (v2 street shots): curbs, rubbish-bag piles, bins with lids, fire hydrants, bent street signs, traffic
  cones, crates, street lamps (some lit with a warm point light), shop fronts with awnings and boarded windows, papers,
  bricks, manholes, puddles, an abandoned bike.
- hero_v2/person_v2: lips, nostrils, hair under the cap, zipper teeth, shoulder seams, cuffs, elbow patches,
  backpack straps with buckles.
- `WDYDN_V2=1` env var: render3d.py loads scene3d with `?v2=1`, which maps every kind that has a `_v2` version to it —
  used to re-render Ep 9 without touching its episode.json.
