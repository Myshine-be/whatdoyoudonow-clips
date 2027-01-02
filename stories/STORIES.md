# Nightly STORIES run — standalone long-form YouTube videos

> **HOOK GATE (Mo, 31/12/2026): read `../GROWTH.md` before writing or rendering anything. Every part must pass the hook gate; choose stories from our own numbers, never ask Mo for examples.**

> **POSTING TIMES (Mo, 31/12/2026, replaces every older time in this repo): only 07:00-08:00 (use 07:30), 11:00-12:00 (12:00), 17:00-18:00 (17:30) and 21:00-22:00 (21:30), Europe/Brussels. Same part on all networks at the same time. NEVER between 22:00 and 07:00.** Long YouTube video: 12:00 (the shared YouTube upload quota is often used up before 09:00).
> **FACEBOOK REELS (Mo, 02/01/2027, replaces the times above for Facebook only, from Meta's Creator assistant): schedule every Facebook reel in Metricool with timezone `America/Los_Angeles` (Pacific Time). Mon-Fri: 07:30 and 18:00 PT. Sat-Sun: 09:30 and 19:00 PT. Max 2 Facebook reels a day, one per slot. In Brussels time that is weekdays 16:30 and 03:00 (next day), weekend 18:30 and 04:00 (next day); it shifts one hour around the DST switches (US 14/3, EU 28/3/2027), so always enter the Pacific time. The 'never 22:00-07:00' rule and the 'same time on all networks' sync rule do NOT apply to Facebook; TikTok, Instagram and YouTube Shorts keep the times above.**

Separate from the Silent City run (NIGHTLY.md). This run ONLY makes one standalone long-form story video per night
for YouTube (channel WhatDoYouDoNow, Metricool brand **8832947**, youtube network only). No Shorts, no TikTok/Instagram/Facebook.
No one is watching: decide, don't ask. Mo decided (18/12/2026): same channel, schedule automatically, rotate these series:
`reborn-as-nobody` → `could-you-survive` → `the-neighbor` → `100-days-on-mars` → (repeat). Next one = `state.json` `next_series`.

## 0. Setup
```bash
cd /home/claude/whatdoyoudonow-clips && git pull --ff-only
pip install --break-system-packages -q edge-tts
```

## 1. Queue check (skip the build if not needed)
- `getScheduledPosts` brand 8832947, now → +3 days. Count future **youtube** posts whose title does NOT start with "The Silent City".
- If there are already **2 or more** future story videos → do not build; log "queue full" and stop (saves credits).
- Look at the last 24 h for story posts with status ERROR → note in the log; push-notify Mo only if the YouTube account needs reconnecting.

## 2. Write the story (one complete story per video — standalone, no "part 2")
Read `../bible/style.md` (narration rules: 2nd person, present tense, short punchy lines, perfect spelling, numbers as words,
`*keyword*` highlight), `series/<next_series>.md`, `state.json` (`done` = stories already made: never repeat a premise/setting),
`../engine/SCENES.md` and `../episodes/ep08/make.py` (helpers S, E, mv, B and scene style).

Write `stories/<NNN>-<slug>/make.py` that writes `episode.json` next to it:
- `"episode": <NNN>` (story number), `"title": "<short title>"`, `"parts": [4 chapters]`. Each chapter = `{"beats": [...]}`.
- **Length: 1,450–1,650 words in total (≈ 9–10 minutes)** — 8 minutes or more is required for mid-roll ads. ~360–410 words per chapter,
  25–32 beats per chapter, scene change every 1–3 sentences, never the same background twice in a row.
- First 2 seconds: the strongest hook of the story (a gripping line + image). Every chapter ends on a mini-cliffhanger that the next
  chapter resolves. The story must END (a satisfying twist or payoff), then the last line: "If you want another story like this,
  subscribe. A new one comes out every day."
- `"series": {"name": "<SERIES NAME IN CAPS>", "label": "<2–4 word subtitle in caps, e.g. YEAR 1347>", "file": "Story_<NNN>_<Slug>",
  "end": "A NEW STORY EVERY DAY", "end2": "SUBSCRIBE FOR THE NEXT ONE", "badge": "<SERIES NAME>"}`.
- `"youtube": {"title": "<≤ 100 chars, curiosity title> | <Series Name>", "description": "<hook paragraph>\n\n<question for comments> 👇\n\n<one line about the series> A new animated story every day. Subscribe so you don't miss the next one.\n\n#animation #storytime #whatwouldyoudo", "tags": [~10], "thumb": {"part": P, "beat": B, "t": 0.6, "text": "<2–4 shock words>"}}`.
- **New settings need new assets** (medieval village, castle, Roman town, volcano, ship, Mars habitat, rover, suburban street…).
  Add them to `engine/render/renderer.js` in the flat style (see "Adding assets" in SCENES.md), register in `ASSETS`, and document them
  under a new heading "## Stories assets" in SCENES.md. Never change how existing assets draw (the Silent City uses them).
  People other than the hero: use `hero` with another colour/scale or add a simple `person` asset.
- **could-you-survive = real events.** Every fact (dates, places, numbers, what happened) must be checked with WebSearch first and written
  to `stories/<NNN>-<slug>/sources.md` (claim → URL). Never invent statistics or numbers; if a fact can't be confirmed, leave it out.
  The "you" character is fictional; say so in the description ("A fictional survivor in a real disaster.").

Run `python3 stories/<NNN>-<slug>/make.py` (print word counts; fix until 1,450–1,650). QC: `python3 engine/qc.py stories/<NNN>-<slug>/episode.json /tmp/qc`
and LOOK at every sheet: empty edges, floating/overlapping characters, unreadable dark scenes, props that don't match the sentence,
repeated backgrounds. Re-run until clean.

## 3. Build
```bash
python3 engine/pretts.py stories/<NNN>-<slug>/episode.json
python3 engine/build_youtube.py stories/<NNN>-<slug>/episode.json     # → clips/youtube/Story_<NNN>_<Slug>_Full.mp4 + _Thumb.jpg
```
Check: 8:00–10:30 long, < 95 MB, frames at 3 s (title card shows the series name), 25 %, 50 %, 75 %, last 3 s ("A NEW STORY EVERY DAY"),
and LOOK at the thumbnail. Fix and rebuild if needed. If the build fails twice: log, push-notify Mo, stop.

## 4. Commit + schedule
```bash
git add stories engine clips/youtube/Story_<NNN>_* logs
git commit -m "Add story <NNN>: <title>"   # + attribution lines
git pull --rebase -q && git push origin main   # the Silent City run may have pushed in the meantime
```
Check `curl -sI https://raw.githubusercontent.com/Myshine-be/whatdoyoudonow-clips/main/clips/youtube/Story_<NNN>_<Slug>_Full.mp4` → 200.

Schedule on YouTube only, at **12:00 Europe/Brussels (= 06:00 US Eastern)** on the first day after now that has no story video yet
(one story per night). Never touch Silent City posts.
`createScheduledPost` info: `{"autoPublish": true, "draft": false, "providers": [{"network":"youtube"}], "text": youtube.description,
"media": [<raw Full.mp4 URL>], "videoThumbnailUrl": <raw Thumb.jpg URL>, "publicationDate": {"dateTime": "...T12:00:00", "timezone": "Europe/Brussels"},
"youtubeData": {"title": youtube.title, "type": "video", "privacy": "public", "madeForKids": false, "category": "FILM_ANIMATION",
"tags": youtube.tags, "isAiGeneratedContent": false}, "firstCommentText": "", "descendants": [], "shortener": false, "hasNotReadNotes": false, "mediaAltText": []}`.
If Metricool says "account limit": stop and push-notify Mo.

## 5. State + log
- `stories/state.json`: append to `done` {n, series, slug, title, premise (1 line), file, scheduled (date time), post id}; set `next_series` to the next in the rotation; `next_n` + 1.
- Append a section "## Stories" to `logs/<YYYY-MM-DD>.md` (the daily report reads it): what was built, length, MB, scheduled time, problems.
- Commit + push again (pull --rebase first).

## Credits (Mo, 20/12/2026)
Log how long writing and the render took. Flag anything unusually heavy (> 2 h, repeated retries) with "⚠️ ZWAAR" in the Stories log section so the morning report tells Mo. If a step would clearly take far longer than normal, stop, log it and push-notify Mo.

## Handoff (Mo, 20/12/2026)
if a job cannot be finished (usage/credit limit, a run that may stop, an error you cannot fix after 2 tries), ChatGPT continues it from the repo. So **after every major step** (story written, each clip built, each post scheduled) update `handoff/CURRENT.md` (newest entry on top: job, what is done, what is left, exact next commands, "Ready to post" list) and commit + push it. Never schedule unfinished or unchecked clips. Also read `handoff/CURRENT.md` at the START of every run: if ChatGPT left finished clips under "Ready to post", check them (frames, length, watermark, end card) and schedule them by the normal rules, then mark them done there.


## Titles, thumbnails, descriptions (Mo, 20/12/2026)
Follow the YouTube long-video rules in `PLATFORMS.md`: thumbnail + title = one clear promise (≤ 4 big words on the thumbnail), the first 5–10 s of the story confirm it, description starts with hook + keywords, 3 hashtags.
