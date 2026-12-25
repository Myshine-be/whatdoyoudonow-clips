status: done (built by Claude in chat, 25/12/2026: ridePose + kneelPose in zfig/motion.js)
type: other
for: chatgpt
created: 2026-12-24T13:44:00+01:00 by claude (scout)
priority: normal

# zfig people on horseback + kneeling (True Story #3 William Marshal, new look)
The new-look people (`_z` kinds, engine/render3d/zfig, see engine/SCENES3D.md "TRUE STORY #3 in the new look") work standing,
but two acts break:
1. `"rides": "<horse id>"` (e.g. episodes/examples/s3d_william_marshal.json `tourney_charge_hv2` with `marshal_z` instead of
   `marshal_v2`): the zfig body sits bolt upright on the old block saddle and the legs vanish into the horse instead of straddling it.
   Wanted: legs apart around the barrel, knees bent, feet in stirrups, hands on the reins (or lance/sword), body follows the gallop.
2. `act: "kneel"` (key `regent_kneels` with `marshal_z`): the legs bend backwards through the ground. Wanted: one knee down, other foot flat.
ADDITIVE only (never change how existing kinds/acts look; Hugh Glass and Ötzi use zfig). Deliver as a patch in handoff/tasks/zfig-riding/
+ 3 stills (side gallop, front, kneel). Scout reviews, runs the regression and merges.
