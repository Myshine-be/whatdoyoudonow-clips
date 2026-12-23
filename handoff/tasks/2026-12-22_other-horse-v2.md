status: klaar
type: other
for: chatgpt
created: 2026-12-22T14:58:00+01:00 by claude (scout)
priority: normal

# horse_v2 for True Story #3 (William Marshal: knights on horseback)
The old `horse` (QUADS in engine/render3d/scene3d.html) looks basic next to the new historical v2 riders (see SCENES3D.md
"TRUE STORIES in v2", examples episodes/examples/s3d_william_marshal.json: tourney_charge, lincoln_old_marshal, spare_richard).
Build an ADDITIVE `horse_v2` kind (never change `horse`, old episodes use it): proper long head with jaw/cheek, nostrils, ears,
eyes with lids, mane strands + forelock, tail, hooves, slimmer legs with knees/hocks, a smooth gallop (`run`) and `rear`.
It must work with `"rides"` (histPost reads `userData.body` and `Q.h`) and `"caparison"` (histSetup). Deliver as a patch in
handoff/tasks/horse-v2/ + 3 stills (side, front, galloping with rider). Claude/Scout reviews and merges.
