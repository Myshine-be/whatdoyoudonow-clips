# Nightly run — WhatDoYouDoNow engine

> **HOOK GATE (Mo, 31/12/2026): read `GROWTH.md` before writing or rendering anything. Every part must pass the hook gate; choose stories from our own numbers, never ask Mo for examples.**

> **POSTING TIMES (Mo, 31/12/2026, replaces every older time in this repo): only 07:00-08:00 (use 07:30), 11:00-12:00 (12:00), 17:00-18:00 (17:30) and 21:00-22:00 (21:30), Europe/Brussels. Same part on all networks at the same time. NEVER between 22:00 and 07:00.** Long YouTube video: 12:00 (the shared YouTube upload quota is often used up before 09:00).
> **FACEBOOK REELS (Mo, 02/01/2027, replaces the times above for Facebook only, from Meta's Creator assistant): schedule every Facebook reel in Metricool with timezone `America/Los_Angeles` (Pacific Time). Mon-Fri: 07:30 and 18:00 PT. Sat-Sun: 09:30 and 19:00 PT. Max 2 Facebook reels a day, one per slot. In Brussels time that is weekdays 16:30 and 03:00 (next day), weekend 18:30 and 04:00 (next day); it shifts one hour around the DST switches (US 14/3, EU 28/3/2027), so always enter the Pacific time. The 'never 22:00-07:00' rule and the 'same time on all networks' sync rule do NOT apply to Facebook; TikTok, Instagram and YouTube Shorts keep the times above.**

**⛔ FIRST CHECK: if `handoff/FIGURES_HOLD.md` exists, obey it before anything else (no new True Story episode, no empty-queue alert).**
**Every video (Mo, 25/12/2026): movie look with all 15 keywords (engine/LOOK.md) and "SHOW WHAT YOU TALK ABOUT" (bible/style.md): maps, mini flashbacks, close-ups.**
**Every new video (Mo, 29/12/2026): FASTER pace (bible/style.md PACING, 185-205 words/min, 45-60 s a part) and its OWN sound kit (engine/kits.py), never the kit of another story.**
**Every 3D episode: go through engine/CONTINUITY.md shot by shot before rendering (Mo, 24/12/2026).**

This file is the runbook for the scheduled nightly task. Follow it top to bottom. No one is watching: decide, don't ask.
Mo wants zero involvement. He gets ONE overview per day (the 20:40 report reads `logs/<date>.md`).
Only send a push notification from the night run if something failed that needs him (account disconnected, build broke twice).

## 0. Setup (fresh container every night)
```bash
cd /home/claude/whatdoyoudonow-clips && git pull --ff-only
pip install --break-system-packages -q edge-tts
```
Playwright + Chromium and ffmpeg are pre-installed. Fonts are in `engine/fonts`. TTS needs `/root/.ccr/ca-bundle.crt` (handled in build_episode.py).

> ## ⚠️ ONE SCHEDULE FOR ALL CHANNELS (Mo, 24/12/2026 — overrides every older rule in this file)
> - From True Story #2 (Ötzi) on: TikTok, Instagram, Facebook and YouTube Shorts get the **same video (the full `_V.mp4` part), the same part, at the same time**.
> - **TikTok has its own hours since 25/12/2026 (Mo): 12:00 and 18:00 Europe/Brussels, same part, same day as the other channels. This overrides every "same time" rule for TikTok. From 27/12 Instagram, Facebook and YouTube Shorts share one hour, following the rotation in `bible/posting-time-test.md`.**
>   **MAX 2 PARTS PER DAY per channel (Mo, 24/12 12:55: more posts pull the views down). Slots: see POSTING TIMES at the top.** (No 02:00 any more.)
>   Build a new episode only when fewer than 3 future parts are queued. No network runs ahead or behind; "FACEBOOK RUNS AHEAD" is cancelled.
> - **No separate TikTok cut any more**: skip `tt2` and `_TTV.mp4` (no writing, no rendering). Captions stay per platform (PLATFORMS.md).
> - **YouTube (Mo, 24/12 12:19): the same part also goes up as a YouTube Short, at the same time** (`youtubeData.type "short"`, same `_V.mp4`, must be
>   under 3 minutes, title = hook + "– <Name>, Part N #shorts", own description), plus the long video of every story. No other Shorts
>   (nothing cut from the long YouTube stories).
> - If one network fails or misses a post, repair that post first; do not let the others move on alone.

## 1. Check the queue (Metricool, brand 8832947, timezone Europe/Brussels)
- `getScheduledPosts` from now until +4 days. For each network (tiktok, instagram) find the **last scheduled post** (date/time + which "Ep X · Part N" from the text / TikTok title).
- Also look at the last 24h: any provider status ERROR/FAILED → note it for the log (and push-notify Mo if an account needs re-connecting: https://app.metricool.com/brands/connections?blogId=8832947).
- Read `state.json` (which parts are built and scheduled per network).

## 2. Decide what to do
- Parts that are **built but not yet scheduled** on a network → schedule them (step 5), no new episode needed for that network.
- **Build a new episode only if** fewer than **3 future parts** are queued after scheduling everything already built. Otherwise: just schedule + log + stop. This saves credits.
- Never build more than one episode per night.

## 3. Write the next episode
> **SERIES CHANGE (Mo, 20/12/2026):** Episode 9 is the **FINALE of The Silent City** (see the ⚠️ section in bible/story.md). After Ep 9 there are no more
> Silent City episodes: the next build is **TRUE STORIES #1 — Hugh Glass (1823)**, then one different true story per episode. Read `bible/true-stories.md`
> (research + sources.md are mandatory, never invent facts). Everything else in this file (word counts, tt2, 3D, QC, build, schedule, sync rule, captions)
> applies the same way; use the file names, captions and series block from bible/true-stories.md instead of "The_Silent_City_Ep<NN>".
> **Prepared by the daytime asset-prep task:** check `bible/true-stories.md` → "Upcoming queue" and `episodes/true<NN>-<slug>/research.md` (facts + sources, already checked) and `episodes/examples/s3d_<slug>.json` (tested shots). Use them; only add assets yourself if something is still missing.

1. Read `bible/story.md` (world, rules, timeline, open threads), `bible/style.md` (rules from Mo), and the previous episode's `episodes/epNN/make.py` (scene style and helpers) and `engine/SCENES.md`.
2. **Every script follows bible/STORY_LOOP.md** (stakes → big question → head fake → re-hook; cascade the loops). Write `episodes/ep<NN>/make.py` (copy the previous one's helpers). 4 parts, ~260–300 words each (~95–115 s; Andrew ≈ 2.7 words/s incl. pauses), 20–25 beats per part, scene change every 1–3 sentences, varied places, hook in the first 2 seconds of every part, cliffhanger at every part end, part 4 ends with "Episode <N+1> is coming. Follow so you don't miss it."
   **3D FROM EPISODE 9 (Mo, 20/12/2026 — all networks, also YouTube):** read `engine/SCENES3D.md`. Every beat gets an `"s3d"` spec (set, time, cast, props, cam) instead of a 2D `scene`; write them in make.py (a helper like `S3(set, time, cast, cam, props)` keeps it short). Example: `episodes/ep08/s3d_part1_example.json`. Each `tt2` item of the form `{"from": i, "text": ...}` reuses beat i's `s3d` (you may add its own `"s3d"`). Vary the camera every beat; show the hero's face at emotional moments.
   **NEW VERTICAL STYLE (Mo, 18/12/2026 — all networks):** clips are built with `engine/build_vertical.py`: big 4:5 visual, hook text on top, NO "Episode/Part" header, big captions, WhatDoYouDoNow watermark. Every part needs:
   - `"tt_hook"`: 2–5 words of shock text in capitals for this part's biggest moment (e.g. "IT GRABBED YOUR WRIST."). It is shown on top during the first beat of the full (Instagram/Facebook) version.
   - `"tt2"`: the short TikTok cut (30–40 s, standalone for a viewer who saw nothing before): `{"hook": "<shock text>", "beats": [{"from": <beat idx>, "text": "<COLD OPEN: the most dramatic moment of this part, 1–2 short sentences>"}, {"from": <beat idx>, "text": "You're the last person alive… <one line of context>"}, <6–8 beat indexes that tell the part, ending on its cliffhanger>]}`. Pick `from` scenes where the hero stands still (no sliding) and is near the scene centre. See episodes/ep08/episode.json for 4 examples.
   - Still mark `tt=False` on detail beats (used by the YouTube long version as before).
   Continue the story from where the last episode ended; move the open threads forward slowly; stay true to the bible.
3. Spell-check the narration carefully (TTS reads it literally). Numbers as words.
3b. **YouTube long video (from Ep 6 on):** add a `youtube` block to the episode: `title` (≤ 100 chars, "The Silent City – Episode <N>: <Title> | Zombie Survival Animated Story"), `description` (hook paragraph, a question for comments, series line, "Subscribe so you don't miss Episode <N+1>.", end with `#zombie #survival #animation`), `tags` (~10), `thumb` = {part, beat, t, text}: the most striking scene of the episode and 2–4 words of shock text. Mark beats that only repeat the previous part's cliffhanger (usually the first beat of parts 2–4) with `yt=False` so the long version flows without repeats.
4. `python3 episodes/ep<NN>/make.py` → word counts per part; adjust if a part is < 250 or > 310 words, or if the TikTok cut (beats without tt=False) is < 160 or > 200 words.
5. QC: `python3 engine/qc3d.py episodes/ep<NN>/episode.json /tmp/qc3d` (3D, from Ep 9; `engine/qc.py` for old 2D episodes) and LOOK at every sheet (Read the JPGs). Also fix: camera inside a wall/silo, character facing away at an emotional moment, scene too dark. Fix: empty/black edges, characters floating or overlapping text, unreadable dark scenes, wrong props for the sentence, repeated backgrounds. Re-run until clean.

## 4. Build
```bash
python3 engine/pretts.py episodes/ep<NN>/episode.json            # voice for all beats in parallel (~5 min; re-run if a line FAILs)
# 3D (from Ep 9): build_vertical3d.py. (build_vertical.py = the 2D style, only for old episodes.)
for M in 1 2 3 4; do python3 engine/build_vertical3d.py episodes/ep<NN>/episode.json $M clips/The_Silent_City_Ep<NN>_Part${M}_V.mp4 full; done    # Instagram/Facebook, ~15 min each (run 2 in parallel)
for M in 1 2 3 4; do python3 engine/build_vertical3d.py episodes/ep<NN>/episode.json $M clips/The_Silent_City_Ep<NN>_Part${M}_TTV.mp4 short; done  # TikTok, ~6 min each
# (engine/build_episode.py = old letterbox style, no longer used for social clips)
```
```bash
python3 engine/build_youtube.py episodes/ep<NN>/episode.json   # renders 3D automatically when every beat has s3d; ~40 min: clips/youtube/The_Silent_City_Ep<NN>_Full.mp4 (16:9, < 95 MB) + _Thumb.jpg
```
Check the long video: 5.5–8 min, size < 95 MB, frames at 5 s (title card), 25 %, 50 %, 75 %, end ("EPISODE N+1 IS COMING"); and look at the thumbnail.
Check each clip: Instagram/Facebook parts (*_V.mp4) 80–130 s, TikTok cuts (*_TTV.mp4) 30–45 s, then grab frames at 1 s, 30 %, 60 %, end (`ffmpeg -ss T -i clip -frames:v 1 x.png`) and look at them (header, captions, panel, end card).
If something is wrong: fix and rebuild only that part (`--parts 2`). If the build fails twice: log it, push-notify Mo, stop.

Commit + push (media must be public for Metricool):
```bash
git add clips/The_Silent_City_Ep<NN>_Part*.mp4 clips/youtube/The_Silent_City_Ep<NN>_* episodes/ep<NN> bible state.json logs engine
git commit -m "Add Episode <NN> clips"   # plus the attribution lines from the session
git push origin main
```
Media URLs (from Ep 8): Instagram + Facebook `https://raw.githubusercontent.com/Myshine-be/whatdoyoudonow-clips/main/clips/The_Silent_City_Ep<NN>_Part<M>_V.mp4`, TikTok `.../clips/The_Silent_City_Ep<NN>_Part<M>_TTV.mp4`. Commit the _V and _TTV files (not the old-style ones).
Verify one URL answers (curl -sI → 200) before scheduling.

## 5. Schedule (createScheduledPost, never edit/delete existing posts)
- (Old rule "Facebook runs ahead" is cancelled. Facebook Ep 8 Part 2–4 were set to draft on purpose: never publish them.)
- **SYNC RULE:** the same part goes to TikTok, Instagram and YouTube Shorts at the same time (Facebook: own Pacific-Time slots, see FACEBOOK REELS at the top; same part, its next free slot), **times: see POSTING TIMES at the top** Europe/Brussels (box at the top of this file). The long YouTube video goes out at 21:00 on the day of the last part.
- **TikTok has its own hours since 25/12/2026 (Mo): 12:00 and 18:00 Europe/Brussels, same part, same day as the other channels. This overrides every "same time" rule for TikTok. From 27/12 Instagram, Facebook and YouTube Shorts share one hour, following the rotation in `bible/posting-time-test.md`.**
- Slots: `python3 engine/next_slots.py tiktok "<last tiktok post local 'YYYY-MM-DD HH:MM'>" 4` (and instagram).
- Parts in order per network, continuing after the last scheduled part on that network.
- **CAPTIONS (Mo, 20/12/2026): write every caption, hashtag set and title with the per-platform templates in `PLATFORMS.md`** — they override the older caption/hashtag notes in this file (e.g. Facebook gets its own SHORT caption with max 3 hashtags, not the Instagram text).
- TikTok post info: `{"autoPublish": true, "draft": false, "providers": [{"network":"tiktok"}], "text": posts.tiktok[i].text, "media": [TikTok _TT URL], "publicationDate": {"dateTime": "YYYY-MM-DDTHH:MM:00", "timezone": "Europe/Brussels"}, "tiktokData": {"privacyOption": "PUBLIC_TO_EVERYONE", "title": posts.tiktok[i].title, "disableComment": false, "disableDuet": false, "disableStitch": false, "isAigc": false}, "firstCommentText": "", "descendants": [], "shortener": false, "hasNotReadNotes": false, "mediaAltText": []}`
- Instagram: same but `"providers": [{"network":"instagram"}]`, `"text": posts.instagram[i]`, `"instagramData": {"type": "REEL", "showReelOnFeed": true, "isAiGenerated": false}`.
- One post per network per part (not combined), like the existing posts.
- **Facebook page (connected 14/12/2026):** every part also goes to Facebook (timing: see FACEBOOK RUNS AHEAD above, not the Instagram time): `"providers": [{"network":"facebook"}]`, `"text": posts.facebook[i]` (short Facebook caption, see PLATFORMS.md), same Instagram media URL, `"facebookData": {"type": "REEL", "title": "The Silent City – Ep N · Part M"}`. Ep 1–6 are already on Facebook (backlog scheduled 14/12). Facebook never gets the YouTube long video. Before scheduling on any network, check what is already published there (getAnalyticsDataByMetrics posts for that network, e.g. FBRE02/FBRE05 for Facebook, last 60 days) and never schedule a part that is already online (lesson 14/12: Ep1 P1–Ep2 P1 were posted twice on Facebook). Also stop and push-notify Mo if Metricool returns 'account limit'.
- (Old rule, no longer valid: 22:00 slot)  that slot is for the daily explainer videos (repo Myshine-be/automatisation).
- **YouTube (long video, once per episode):** publish at **21:00** on the day the last part of that episode goes out (the later of TikTok/Instagram part 4). info: `{"autoPublish": true, "draft": false, "providers": [{"network":"youtube"}], "text": youtube.description, "media": [".../clips/youtube/The_Silent_City_Ep<NN>_Full.mp4"], "videoThumbnailUrl": ".../clips/youtube/The_Silent_City_Ep<NN>_Thumb.jpg", "publicationDate": {...21:00...}, "youtubeData": {"title": youtube.title, "type": "video", "privacy": "public", "madeForKids": false, "category": "FILM_ANIMATION", "tags": youtube.tags, "isAiGeneratedContent": false}, "firstCommentText": "", "descendants": [], "shortener": false, "hasNotReadNotes": false, "mediaAltText": []}`. If the thumbnail is rejected, schedule without `videoThumbnailUrl` and note in the log that Mo should verify the channel (youtube.com/verify).
- Compilations (25–30 min, every 4 episodes) are planned but **not possible yet**: files > 100 MB can't be hosted on GitHub from here. Don't attempt them.
- After scheduling, call getScheduledPosts again and confirm every new post exists with the right time.

## 6. Bookkeeping
- Update `bible/story.md`: episode log row + timeline paragraph + open threads.
- Update `state.json`.
- Write `logs/<YYYY-MM-DD>.md` (date = the day the night run started in Europe/Brussels, e.g. run at 02:37 on the 15th → `2026-12-15.md`), in Dutch, short:
  ```
  # Nachtrun <datum>
  - Nieuwe episode: Ep 7 "Titel" (4 parts, 7:05) — korte samenvatting in 1 zin   | of: geen nieuwe episode nodig (wachtrij genoeg)
  - Ingepland: TikTok Ep 7 P1–P4 (18/12 07:00 → 19/12 07:00), Instagram Ep 6 P3–P4 (…)
  - Wachtrij na deze nacht: TikTok tot <datum tijd>, Instagram tot <datum tijd>
  - Problemen: geen | <wat en wat ik deed>
  ```
- Commit + push again (logs, state, bible).

## Guardrails
- **3D QUALITY GATE (Mo, 21/12/2026):** Mo found the 3D too simple (monster face, grey daywalkers, characters walking through
  cars). Do NOT build a new 3D episode until the file `handoff/3D_UPGRADE_APPROVED.md` exists (written by Claude in chat after
  Mo approved the v2 test video; status in `handoff/3D_UPGRADE_REVIEW.md`). Until then: only finalize statuses, write
  the log and stop. If TikTok or Instagram would have nothing queued for the next 24 h, push-notify Mo (Dutch) instead of building.
  Once approved: use the kinds listed in that file (e.g. `new_v2`, `daywalker_v2`, `hero_v2`) and run the qc3d clipping check.
- **CHATGPT AS AGENT (Mo, 21/12/2026):** read `CHATGPT.md`. (1) Before writing a True Story episode, check `handoff/tasks/` for a
  `hooks` result for it (`*.result.md`): take ChatGPT's hook/title if it is stronger than yours (still max 12 words, true, hook in 2 s);
  if there is none, just write your own — never wait for ChatGPT. Also read the `review` result for that story (if any): every fact it flags as wrong, disputed, legend or reconstruction must NOT be narrated as certain fact (fix it, frame it as "accounts say…", or leave it out); verify a correction at its source URL before using it. (2) After building an episode, create the `hooks` task for the NEXT
  True Story in the queue (if its research is ready and no such task exists yet) by the format in CHATGPT.md.
- **HANDOFF (Mo, 20/12/2026):** if a job cannot be finished (usage/credit limit, a run that may stop, an error you cannot fix after 2 tries), ChatGPT continues it from the repo. So **after every major step** (story written, each clip built, each post scheduled) update `handoff/CURRENT.md` (newest entry on top: job, what is done, what is left, exact next commands, "Ready to post" list) and commit + push it. Never schedule unfinished or unchecked clips. Also read `handoff/CURRENT.md` at the START of every run: if ChatGPT left finished clips under "Ready to post", check them (frames, length, watermark, end card) and schedule them by the normal rules, then mark them done there.

- **Credits (Mo, 20/12/2026):** write in the night log how long the heavy steps took (writing, 3D renders, YouTube build) and flag anything unusually heavy (> 3 h total, a render retried several times) with "⚠️ ZWAAR" so the morning report tells Mo. If a step would clearly take far longer than normal, stop it, log it and push-notify Mo instead of burning credits.
- Never delete or edit posts in Metricool. Never delete clips that are still scheduled.
- If the repo grows over ~1.5 GB: delete clips of episodes whose posts are all PUBLISHED on both networks (git rm), and log it.
- Keep credits low: no re-renders "to be safe"; QC by contact sheets first.
