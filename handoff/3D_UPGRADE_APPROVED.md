# 3D v2 approved (Mo, 21/12/2026 16:35)
Mo: "Ik vind hem niet wauw, maar ik vind hem wel beter... het zou ietsjes meer gedetailleerd kunnen: meer voorwerpen op straat,
meer details op het gezicht of in de jas." → approved to use; keep adding detail (task for ChatGPT: handoff/tasks/2026-12-21_other-3d-detail-round2.md).

Night run and Scout from now on:
- monster = `new_v2`, small grey ones = `daywalker_v2`, hero = `hero_v2`, other people = `person_v2` (True Stories: historical
  kinds until they get v2 versions — build new historical people at v2 quality).
- v2 shots automatically get `car_v2`, the street dressing, moon/rim light, fog, contact shadows and obstacle avoidance.
- Always run `python3 engine/qc3d.py <episode.json> /tmp/qc3d` (collision + OpenCV checks) and LOOK at the sheets.
- Render time ~0.25–0.35 s/frame.
Examples: handoff/tasks/3d-upgrade/{face,body,hero,street}.json, test video clips/tests/v2_test.mp4.
