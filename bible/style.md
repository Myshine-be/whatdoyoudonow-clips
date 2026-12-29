# Writing & video rules (from Mo — always follow)

## PART NUMBER IN THE PICTURE (Mo, 25/12/2026 — permanent, every video with parts)
"PART 1", "PART 2"... stands under the title from the very first frame until the end card, so viewers see it in the profile grid without opening the video.
build_vertical3d.py does this by itself when the episode has more than one part. Whole-story versions and long YouTube videos get no part number.
Keep faces in close-ups below y 290 (of 1920). The end card keeps saying "episode", never "part".

## SHOW WHAT YOU TALK ABOUT (Mo, 25/12/2026 — permanent, every video)
"Dingen waar je over praat. Laat het dan zien waar je over praat."
- A place is named → a **map** with a pin or a route. The past is mentioned → a **mini flashback** (1-3 s). An object, wound, tattoo, seal, weapon is named →
  a **close-up** of it. A wound looks like a wound: a cut with blood on it, not clean skin (no gore, no lingering).
- Go through the script word by word before rendering: every noun that can be seen, is seen at the moment it is said. Explain in detail.
- How: beat `"cuts": [{"at": "word", "s3d": {...}}]` changes the picture when that word is said (engine/cuts.py). Shots stay at least 0.7 s.
  Map = `"set": "map"` + `"map": {view, lands, places, route}` (engine/render3d/map.js). Flashback = `"look": {"flash": true}`.
  Wound = cast `"wounds": [{"j": "lHip", "p": [0,-.27,.09], "r": .13}]` (+ `"bandage"`). Sound at a cut: sfx.json `["coins", "@pay", 0.1]`.
  Full example: episodes/true03-william-marshal/make.py.
- Movie look with all 15 keywords on every shot: engine/LOOK.md.

## Narration
- Second person, present tense, short punchy sentences, lots of one-word lines ("Nothing." "Empty.").
- English, **perfect spelling** (the TTS reads it literally). Write numbers the way they should be spoken ("six forty-seven", "Day seventy-two").
- No visual/SFX notes inside the narration text. Mark 1 keyword per sentence with `*word*` for the yellow caption highlight (optional).
- Episode = **6–7 minutes** = 4 parts of ~95–115 seconds (~260–300 words each: Andrew speaks ~2.7 words/s incl. pauses).
- **TikTok gets a shorter cut of every part (60–75 s)** — Mo's decision after the Dec 2026 analytics (TikTok avg watch 4–12 s vs Instagram 22–59 s). Same story and part count; detail beats marked `tt: false` are left out, and a big yellow shock text (`tt_hook`, 2–5 words) fills the panel in the first beat. Instagram keeps the full ~100 s parts.
- **Every part starts with a hook in the first ~2 seconds** (a gripping line + strong image). Part 1 starts with a short teaser/recap of where we are ("Two days ago…").
- Every part ends on a cliffhanger. Parts 1–3 end card: "FOLLOW FOR PART N" (added automatically). Part 4 narration ends with a line like "Episode 7 is coming." — refer to the next **episode**, never "part" inside the narration, so viewers aren't confused.
- Stay true to the story bible. Add details, never contradict. Escalate slowly; keep mysteries alive.
- Keep the day counter (labels "DAY 72") and clock times ("11:40 AM") consistent.

## Video
- 1080x1920, 30 fps. Header "THE SILENT CITY / EPISODE N · PART M", 16:9 scene panel, captions below, blurred background. Watermark "WhatDoYouDoNow" always visible (built into the panel).
- High detail: varied houses/rooms/props, never the same background twice in a row, no copy-paste look. Change the scene every 1–3 sentences. Use camera zoom/pan, moving characters, flicker, fire, smoke.
- Critical, perfectionist: check frames before publishing (engine/qc.py contact sheet).

- **YouTube long-form** (Mo's goal: monetisation needs 1,000 subs + 4,000 watch hours from long videos): every episode also becomes one 16:9 1920x1080 video, full episode in one piece, title card + end card "EPISODE N+1 IS COMING / SUBSCRIBE", own thumbnail. Same quality as the Shorts (rendered natively in HD, not upscaled).

## Posting (Metricool, brand 8832947, Europe/Brussels)
- **NEW since 28/12/2026 (Mo), for every post planned from now on, overrides the lines below: TRUE STORIES twice a day, 12:00 and 22:00. The new series WHAT WOULD YOU DO? once a day at 16:00. So 3 posts per day. Same part, same time on TikTok, Instagram, Facebook and YouTube Shorts.** Posts that were already planned (Marshal, Apollo 13) stay as they are until Mo says yes to moving them.
- TikTok, Instagram, Facebook, YouTube Shorts: the same part at the same time, max 2 per day, 15:00 and 22:00 Europe/Brussels (Mo, 24/12/2026).
- **TikTok has its own hours since 25/12/2026 (Mo): 12:00 and 18:00 Europe/Brussels, same part, same day as the other channels. This overrides every "same time" rule for TikTok. From 27/12 Instagram, Facebook and YouTube Shorts share one hour, following the rotation in `bible/posting-time-test.md`.**
- Accounts: TikTok @whatdoyoudonoww, Instagram @whatdoyoudonowshorts.
- YouTube (channel UCpvcOeWqT2blDvbyWajV3vg): the long episode video at 21:00 on the day the episode's last part goes out.
- Each network posts the parts in order, continuing from the last part scheduled on that network.
- Instagram caption format:
  ```
  <hook line> <emoji>

  <2–3 sentence teaser> <emoji>

  <question to viewers>? 👇

  Part N+1 is coming next. Follow so you don't miss it.      (part 4: "Episode X is coming. Follow so you don't miss it.")

  🎬 The Silent City – Ep X · Part N

  #zombie #survival #animation #storytime #thesilentcity
  ```
- TikTok text: `<hook line> <emoji> Ep X · Part N 👇 #zombie #survival #apocalypse #animation #storytime #fyp #thesilentcity`, title `The Silent City – Ep X · Part N`, privacy PUBLIC_TO_EVERYONE.

## Hook rule (24/12/2026, from our own numbers: TikTok viewers leave after 4–5 s on average)
- What the voice says in the first sentence must be VISIBLE in the first second. "An arrow hits you" = the arrow hits before second 1, not at second 3.
- Never open on somebody standing or sitting still. First 6 seconds: at least 3 different shots, each with movement.
- Check it: frames at 0.0, 0.5, 1.0, 2.0 and 3.0 s must each show something new.

## Sound rule (Mo, 24/12/2026: "heel goed")
- Every story video has ambience, effects and music: write `episodes/<slug>/sfx.json` (format in engine/build_vertical3d.py); the build then mixes it in (engine/sound.py, all synthesised, no licences).
- The first second must have a sound effect. Mo approved the level BACK_DB = -2: do not make the background louder.

## PACING (Mo, 25/12/2026 - permanent)
**FASTER (Mo, 29/12/2026: "people are impatient, it needs tempo"; for every video that is still to be written or built):**
- Voice: `engine/pace.py` (on by itself for new episodes): +13% and no dead air. Target 185-205 words a minute; the build prints it. Old: 158, a third of it silence.
- Story: something new (fact, turn, danger) at least every 5 seconds. One idea per sentence, never say the same thing twice, no summing up, no scene-setting. Start in the middle of the action, explain while it moves.
- Length: 45-60 seconds a part, 150-190 words. If a story has less to tell: fewer parts, not slower ones.
- The first real answer or twist falls before second 20, the next one before second 40 (our viewers watch 25-45 s on average).
- Picture: a new shot every 1-2 seconds, never one still picture longer than 3 seconds.
- A pause is a weapon: at most 2 per part, right before the shock (`"hold": 0.4` on the beat). Fast everywhere else.
- Read the script aloud against the clock before building. Cut 20% of the first draft.
Every story passes the STORY TEST in bible/true-stories.md. In every part: danger in second 1, something gets worse at least every 15 seconds,
no calm stretch longer than two sentences, last sentence = the most dangerous moment or an unanswered question. Cut every sentence the story works without.

## FIRST 4 SECONDS (Mo, 26/12/2026 - permanent, the most important rule)
"In die eerste 4 seconden vang je je kijker." Every part (1, 2, 3 AND 4) opens with its own hook, as if the viewer never saw another part:
1. One or two short sentences, at most 12 words, done within 4 seconds. No date, no name introduction, no build-up.
2. The most shocking TRUE thing of that part comes first ("his head falls off", "he's gone", "nobody went to look", "you never knew this about ..."). Rewind after it.
3. It leaves a question open; the answer comes late in the part. Never give the answer in the hook.
4. Second 0-1 shows exactly that, moving. At least 3 shots in the first 4 seconds. A sound in the first frame.
5. The text on screen says it in at most 6 words and adds to the voice, it does not repeat the title of the story.
6. Write at least 5 hooks per part, keep the best one. Never clickbait: it has to be true and the video has to show it.

## PULL THE VIEWER IN (Mo, 26/12/2026 - permanent)
"Je moet de kijker meetrekken in het verhaal": the viewer has to feel it in his own body, not just watch. In every part at least two of these:
1. Give the viewer something to DO: hold your breath, look closer, listen, count along, choose.
2. Hold the answer back: first the hand, the shadow, the sound; the face or the name later ("who is the fourth man?").
3. Real-time tension: three to five seconds in which nothing is said except a count ("One second. Two. Three."). Ambience out, only heartbeat or breath.
4. The camera is the main person at the key moment (his hands, his view), then his face.
5. The sound does the same as the body: breath when the air runs out, silence when nobody may hear you.
Put it in the script on purpose and in sfx.json. Never more than one instruction to the viewer per part, otherwise it becomes a trick.

## MUSIC THAT FOLLOWS THE STORY (Mo, 26/12/2026)
**OWN SOUND PER EPISODE (Mo, 29/12/2026: "not the same background sound every time; make new sound for every episode, situation, scenario"):** every story gets its OWN kit in `engine/kits.py` (instruments of that time and place, own scale, chords, rhythm, room, own motif and its own hit) and names it in score.py (`kit="..."`). A kit is never used by a second story: the build stops. The old styles space/heist/chase are no longer used. Also vary the plan: not every part opens with the same hit, some scenes have no music at all, only the place itself (rain, a clock, wind). Ready: trunk, alcatraz, bancorio, dyatlov, signal, frontier.
Never one monotone background sound. Every episode gets a `score.py` -> `score.json` (engine/score.py): per part its own tempo, key and style, and music that turns at the exact word: quiet ticking, pulse, strings, war drums, cymbals, a rise into the reveal, sudden silence, a hit. Loud moments need quiet ones next to them. The voice always stays clearly on top; levels are checked for phone speakers (above 250 Hz).
