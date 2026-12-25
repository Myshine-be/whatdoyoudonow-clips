# Renderstudio — rendering on Mo's laptop (24/12/2026)
0.17 s per frame on the laptop (about 0.3 s with the movie look, 25/12)'s graphics card, 5-6 s in the cloud. Private artifact 009431f2-7282-40ad-82aa-0b6d95868b8c (never share it).
It only works while Mo has the page open on his laptop, signed in to Claude.
1. Engine changed? `python3 engine/render3d/make_studio.py /home/claude/studio`, then republish the changed files to that artifact.
2. `WDYDN_SHOTS=<dir> python3 engine/build_vertical3d.py <episode.json> <part> <out.mp4> full|short` writes `<dir>/job.json`.
3. Put it in the artifact database as `jobs/<id>`. The page renders every item and writes `out/<id>-<i>` = {asset, bytes, sha}. Errors: `err/<id>-<i>`.
4. `read_asset` per shot (parts of 4 MB), check the sha256, save as `<dir>/00.mp4`, `01.mp4`, ... Run step 2 again: it now builds the video.
   `engine/studio_join.py` joins the saved parts and checks the sha256 (24/12: works; the page picks up new jobs by itself while it is open).
5. Afterwards delete the shots from the artifact (storage) — only assets that this job made.
Per shot extras for look shots: `"snow": true` (fort, wilderness), `"sun": [x,y,z]` (light on the faces), `"nofire": true` (fort).
People: `z.wool` (blanket coat), `z.uniform` + `hat: "shako"` (US infantry 1824).
Faster: job `kind: "board"` = one contact sheet of all shots (1 minute per part, `fracs`, `cols`, items with `id`) → check and fix first.
ALWAYS use `kind: "reel"` for a whole part, Job `kind: "reel"` = all shots in files of ~27 MB (`out/<id>-r<k>`); split them with `python3 -I engine/studio_reel.py` (lossless, checks frames and sha256).
Append the extra TikTok shots to the full job and write a map.json (order of the short cut). After an engine change use NEW job ids, never continue a half-finished reel.
People for True Story #3 (look): `marshal_z`, `marshal_helm_z`, `marshal_old_z`, `knight_z`, `knight_coif_z`, `king_z`, `lord_z`, `boy_z` (SCENES3D.md). Engine changed 24/12 (zfig/human.js) → republish the studio before rendering them.
Sets for look shots: `alps` (`snow`, `pool`), `gallery` (`nocase`), props `ice`, `xray` (`mark`), `copper_axe` (`flat`), people `iceman_z`, `hiker_z`.
**Storage (25/12/2026):** the artifact holds at most 1 GB of assets. Full = uploads fail (`err/<job>` = "[object Object]") and the page renders the same piece again and again. Before every big job: `list_assets` with limit 1 → `usage`. One part of ~80 s = 65-80 MB. Pause a job with `state: "wait"`. Delete old pieces only after Mo says yes.
