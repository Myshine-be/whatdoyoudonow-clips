> **STOPPED (Mo, 24/12/2026): the only Shorts are the story parts that also go to TikTok/Instagram/Facebook (see NIGHTLY.md). Do not cut Shorts from the long stories. The scheduled task is paused; the 5 waiting Shorts are drafts.**

# Daily SHORTS run — YouTube Shorts cut from the long story videos (agent `knipper`)

Mo (21/12/2026): "We kunnen best 1 keer een lange video plaatsen op YouTube en dan 2 of 3 shorts per dag op YouTube.
Maak van de video's die je op YouTube zet (niet The Silent City) clips en post die als shorts, met de juiste beschrijving en captions."

So: one long story per night (stories/STORIES.md, agent `verteller`) and **max 3 YouTube Shorts per day**, cut from those
stories. Channel WhatDoYouDoNow, Metricool brand **8832947**, network **youtube only**. Never The Silent City, never
TikTok/Instagram/Facebook. Nobody is watching: decide, don't ask.

## 0. Setup + live status
```bash
cd /home/claude/whatdoyoudonow-clips && git pull --ff-only
pip install --break-system-packages -q edge-tts playwright && python3 -m playwright install chromium
```
Report live status per DASHBOARD.md with agent id `knipper` (steps like "Kiest 4 momenten uit The Night Chicago Burned",
"Rendert short 2 van 4", "Plant 3 shorts in op YouTube").

## 1. Queue check (save credits)
`getScheduledPosts` brand 8832947, now → +4 days (split into 2-day calls if the answer is too big). Count future **youtube**
posts with `youtubeData.type == "short"`. If there are **6 or more** → do not build; finalize statuses (step 5), log, stop.

## 2. Pick the story
Take the oldest story in `stories/state.json` `done` (story video already scheduled) that has fewer than 4 shorts in
`stories/<slug>/shorts.json` (or no such file). Never cut a story whose long video is not scheduled yet.

## 3. Write `stories/<slug>/shorts.json` (format in engine/build_story_shorts.py) — 4 shorts, one per chapter (part 1–4)
Each short is a self-contained 35–55 s mini story of that chapter:
- `hook`: 2–5 words, caps, ends with a full stop, the most gripping moment of that chapter. **Never give away the ending.**
- beat 1 = cold open (`{"from": i, "text": ...}`): the strongest line of the chapter, rewritten as one punchy sentence.
- beat 2 = one context line ("It's 1347. You just woke up as a stable boy in England.") so a stranger understands.
- then 8–14 existing beats of that chapter (ints) that tell the moment, ending on its cliffhanger. Total 35–55 s.
- `tag`: series label, e.g. "CHICAGO · 1871" / "YEAR 1347" (max ~22 characters).
- `end_card`: "FULL STORY\\NON THE CHANNEL".
- New narration lines: 2nd person, present tense, numbers as words, `*keyword*` marks, US English. **could-you-survive:
  only facts that are in that story's sources.md.** No invented numbers, no fake quotes.
- `youtube`: `title` ≤ 90 characters, curiosity + place/year, ends with " #shorts"; `description`: hook sentence, a question 👇,
  for could-you-survive "A fictional survivor in a real disaster.", "Full story on the channel: <long video title>", then
  `#shorts` + 3–4 topic hashtags; `tags`: 5–8. No clickbait that the short doesn't deliver.
Different shorts of one story use different cold opens and hooks.

## 4. Build + QC
```bash
python3 engine/build_story_shorts.py stories/<slug>            # → clips/shorts/<file>_Short<k>.mp4
```
Check each: 30–58 s (YouTube Short), < 60 MB, 1080x1920. LOOK at frames at 0.5 s (hook readable, no half-cut labels),
middle, and last 1.5 s (end card). Fix shorts.json and rebuild until clean. If a build fails twice: log, push-notify Mo, stop.
Commit `stories/<slug>/shorts.json clips/shorts/<file>_Short*.mp4 logs`, `git pull --rebase`, push, and check the raw URL
(https://raw.githubusercontent.com/Myshine-be/whatdoyoudonow-clips/main/clips/shorts/<file>_Short<k>.mp4) answers 200.

## 5. Schedule (max 3 shorts per day)
Slots, Europe/Brussels: **15:30, 19:30, 23:30** (= 9:30 AM, 1:30 PM, 5:30 PM US Eastern). Fill the first free slots from
tomorrow on (today too if the slot is still ≥ 30 min away), never two shorts in one slot, never more than 3 per day,
never the same short twice (compare titles of existing youtube posts). One short per call:
`createScheduledPost` blogId 8832947: `{"providers":[{"network":"youtube"}], "media":[<raw URL>], "text": <description>,
"publicationDate":{"dateTime":"YYYY-MM-DDTHH:MM:00","timezone":"Europe/Brussels"}, "autoPublish":true, "draft":false,
"youtubeData":{"title": <title>, "type":"short", "privacy":"public", "tags":[...], "category":"FILM_ANIMATION",
"madeForKids":false, "isAiGeneratedContent":false}, "firstCommentText":"", "descendants":[], "shortener":false,
"hasNotReadNotes":false, "mediaAltText":[]}`.
Write the post id + date per short into shorts.json (`"scheduled": {...}`), commit + push.
Also finalize: posts from earlier runs that are now ERROR → note in the log (push-notify Mo only for "account limit" or a
YouTube connection problem: https://app.metricool.com/brands/connections?blogId=8832947).

## 6. Log
Append "## Shorts" to logs/<today>.md: story, shorts built (seconds), scheduled slots, problems, run time
(mark "⚠️ ZWAAR" if over 1 hour). Never touch Silent City files or posts, never edit or delete existing posts,
no paid services, no secrets in the repo.
