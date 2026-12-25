# Handoff to ChatGPT (Mo, 20/12/2026)

Mo works with two assistants on this repo. When Claude's automatic runs cannot finish a job (credit/usage limit, a run that stops,
an error it cannot fix), **ChatGPT continues from here**. Claude keeps `handoff/CURRENT.md` up to date during every run, so it always
shows the latest state, even if a run stops suddenly.

## Where to start
1. Read `handoff/CURRENT.md` — what job was running, what is done, what is left, the exact next commands.
2. Read the runbooks: `NIGHTLY.md` (episodes + posting rules), `stories/STORIES.md` (long YouTube stories), `bible/story.md`
   (The Silent City, Ep 9 = finale), `bible/true-stories.md` (TRUE STORIES series, research rules), `engine/SCENES3D.md` (3D scene specs).
3. Every episode is `episodes/<folder>/make.py` → `episode.json` (story text + one `s3d` 3D spec per beat). Clips are built with:
   - `python3 engine/build_vertical3d.py <episode.json> <part> <out.mp4> full|short` (Instagram/Facebook | TikTok, 1080×1920)
   - `python3 engine/build_youtube.py <episode.json>` (16:9 long video + thumbnail)
   Requirements: Python 3, ffmpeg, `pip install playwright edge-tts opencv-python-headless`, `python3 -m playwright install chromium`.
4. If you can make 3D video yourself, you may: keep the same story text, the hero's look (cap, grey hoodie, brown backpack), the
   "WhatDoYouDoNow" watermark, US-English narration, the hook in the first 2 seconds and the end card ("FOLLOW FOR PART n").
   Put finished files in `clips/` with the file names from NIGHTLY.md / bible/true-stories.md.

## Rules that always apply
- Never invent facts or numbers (TRUE STORIES: every fact needs a source in `sources.md`/`research.md`).
- Posting is done by Claude via Metricool (brand 8832947). If you cannot post, leave the finished clips in `clips/` and write in
  `handoff/CURRENT.md` under "Ready to post" what is ready; Claude schedules it on the next run. Never post the same part twice.
- Max 2 parts per day, the same part on TikTok, Instagram, Facebook and YouTube Shorts at the same time (15:00 and 22:00 Brussels).
- **TikTok has its own hours since 25/12/2026 (Mo): 12:00 and 18:00 Europe/Brussels, same part, same day as the other channels. This overrides every "same time" rule for TikTok. From 27/12 Instagram, Facebook and YouTube Shorts share one hour, following the rotation in `bible/posting-time-test.md`.**
- This repo is public: no passwords, tokens or personal data.
- When you stop, update `handoff/CURRENT.md` (what you did, what is left) so Claude can continue.
