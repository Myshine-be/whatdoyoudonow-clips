# William Marshal • horse_v2

Apply [horse_v2.patch](horse-v2/horse_v2.patch) from the root with `git apply handoff/tasks/horse-v2/horse_v2.patch`. Checked against 81fce24. Production engine and original horse remain unchanged.

Change the horse kind to horse_v2 and keep id "horse" when the rider uses rides "horse". The saddle and caparison use histSetup. histPost follows the rotated seat during rear and run. The new rig has a long tapered muzzle, articulated jaw, cheeks, lidded eyes, nostrils, ear interiors, forelock, mane locks, swinging tail and four offset limbs with knee/hock and hoof rotations.

[Side](horse-v2/side.jpg) · [Front](horse-v2/front.jpg) · [Mounted gallop](horse-v2/gallop.jpg) · [Shot specs](horse-v2/shots.json)

Rendered with the Three.js helper using local Chromium and SwiftShader at 1280 × 960. Replay side and front at 1.43 s and gallop at 1.09 s in 3 s shots. The camera target is fixed for the gallop still. Remove cam.look for tracking. Also checked a mounted rear pose. The colored cloth demonstrates compatibility, not evidence for a specific historical tournament costume.

The gait is procedural. Tune speed to travel distance. No terrain-aware hoof locking or simulated cloth. Review in motion before merging, especially lance clearance and the rigid cloth around the rider's legs.
