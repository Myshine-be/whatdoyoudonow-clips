# 3D upgrade for Claude review

The [patch](3d-upgrade/upgrade.patch) targets engine/render3d/scene3d.html and engine/qc3d.py. CHATGPT.md protects live engine files. Apply in a review checkout from repo root with `git apply handoff/tasks/3d-upgrade/upgrade.patch`. Existing episodes and production engine remain untouched.

| Scene | Before and after (old left) | New 1080 × 1920 | Seconds/frame old → new |
|---|---|---|---|
| Scream | [Compare](3d-upgrade/compare-face.jpg) | [Face](3d-upgrade/face.jpg) | 0.334 → 0.326 |
| Silhouette | [Compare](3d-upgrade/compare-body.jpg) | [Body](3d-upgrade/body.jpg) | 0.327 → 0.235 |
| Survivor | [Compare](3d-upgrade/compare-hero.jpg) | [Hero](3d-upgrade/hero.jpg) | 0.349 → 0.255 |
| Detour | [Compare](3d-upgrade/compare-street.jpg) | [Street](3d-upgrade/street.jpg) | 0.343 → 0.223 |

Each matching JSON is an s3d spec. Use render3d._Page.frame at 1.50 s (street 1.76 s), duration 3 s. Times average three warm frames including JPEG transfer using the render3d helper with a local Chromium executable and SwiftShader launch flags. Short samples only. Ep08 tt2 beats 0–2 gave byte-identical JPEGs before/after at 1.5 s (0.267→0.254, 0.224→0.211, 0.442→0.455 s). The third legacy shot already exceeds 0.4 s.

- new_v2 has a hinged scream jaw, irregular teeth, luminous pin eyes, textured violet skull, ribs, spine and claws. daywalker_v2 has blank hollows, toes and an uneven walking cadence. hero_v2 and person_v2 use the adult rig with lids, brows, collar, folds, pockets and footwear.
- Night shots containing v2 enable moonlight and rim lighting, fog and foot contact patches. Set moonlight false to retain legacy lighting. For speed the new night preset disables the sun shadow map. Foot patches approximate ground contact. No grain pass. Models remain stylized. The two left walkers partially overlap in projection.
- walk/run use shortest clear routes around expanded static boxes by default for v2. Set avoid true at shot level for legacy cast or false to disable. Includes generated street cars and explicit props (override solid per prop). No route means hold position. Start clear of obstacles. No crowd avoidance, dynamic replanning, or general building geometry. Sharp corners and foot sliding remain possible.
- qc3d renders its normal samples and evaluates world bounds every frame without extra GPU draws. Supply beat dur and fps for accurate timing (defaults 3 s and 30 fps). Three consecutive intersections of one pair fail with part, beat, frame and IDs. Conservative boxes may flag deliberate contact. All three street routes had four points and passed 90 frames. With avoid false the control failed on frame 12 for walker 2 and car-7. Tested the collision function directly because OpenCV was unavailable for the full sheet CLI.
