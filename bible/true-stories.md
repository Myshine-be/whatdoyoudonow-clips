# TRUE STORIES — the series after The Silent City (Mo, 20/12/2026)

From the episode after The Silent City's finale (Ep 9), the nightly run makes **TRUE STORIES**: every episode is a **different, real story
from the past** (a knight, a peasant, a cave man, an explorer, a survivor…), told like The Silent City: second person, present tense
("It's 1823. You are Hugh Glass."), 4 parts with a hook and a cliffhanger each, 3D (engine/SCENES3D.md), and a YouTube long video.
Every episode stands on its own (new viewers can start anywhere). Channel: WhatDoYouDoNow — the question "what do you do now?" fits.

## Order
1. **Hugh Glass (1823)** — mauled by a grizzly, left for dead by the men paid to stay with him, survives and goes after them. ← FIRST (Mo's choice)
2. Then choose yourself, one per episode, and log it below. Good candidates (verify first!): Ötzi the Iceman, William Marshal, Joan of Arc,
   Shackleton's Endurance crew, the Donner Party (handle with care), Spartacus, Juliane Koepcke, Mary Read & Anne Bonny, Hannibal crossing the Alps,
   … Prefer: dramatic survival or turning-point stories, clear protagonist, well documented, appealing to a
   North/South American audience, no events in living memory with identifiable victims, nothing gory.

## Facts (most important rule)
- **Research every story with WebSearch before writing** (at least 3 independent reliable sources: encyclopaedias, museums, universities, serious
  history sites). Write `episodes/true<NN>-<slug>/sources.md`: every concrete fact (date, place, name, number, what happened) → URL.
- **Never invent facts, numbers or quotes.** If sources disagree or it's legend, say it in the story ("Some say…", "Legend says…").
  Dialogue: only short, plausible lines, clearly part of the dramatisation; no fake historical quotes presented as real.
- Description of every post/long video ends with: "Based on a true story. Some scenes are dramatised."
- Sensitive: violence is shown, never gore; no mocking of real people or peoples; respectful with Native American and other cultures
  (no stereotypes; when the historical record names a people, use the correct name).

## Format
- Folder `episodes/true<NN>-<slug>/` with make.py → episode.json: `"episode": <NN>`, 4 parts (same word counts as The Silent City), every beat with
  `"s3d"`, `tt_hook` + `tt2` per part, `yt=False` on repeated cliffhanger beats.
- `"series": {"name": "TRUE STORY", "label": "<NAME · YEAR in caps>", "file": "True_Story_<NN>_<Slug>", "end": "A NEW TRUE STORY IS COMING",
  "end2": "SUBSCRIBE SO YOU DON'T MISS IT", "badge": "TRUE STORY"}`. Part 4: `"end_card": "FOLLOW FOR\\NTHE NEXT TRUE STORY"`.
- Hook in the first 2 seconds of every part; part 4 ends with the true ending + one surprising real fact, then
  "Follow for the next true story."
- New 3D sets/characters/animals are needed (e.g. wilderness, river, campfire, fort, grizzly bear, horse, castle, battlefield, cave):
  add them to engine/render3d/scene3d.html in the same low-poly style and document them in engine/SCENES3D.md. Check them on stills first.
- Clip files: `clips/True_Story_<NN>_Part<M>_V.mp4` (Instagram/Facebook) and `_TTV.mp4` (TikTok); long video via build_youtube.py
  (→ clips/youtube/True_Story_<NN>_<Slug>_Full.mp4 + _Thumb.jpg).
- Captions: same structure as The Silent City (hook line, 2–3 sentences, a question, follow line, "🎬 True Story #<NN> · Part <M>") with the
  5-hashtag set `#truestory #history #survival #animatedstory #whatwouldyoudo` (swap one for a story tag, e.g. #mountainman, #knight).
  TikTok title: "True Story #<NN> – <Name> · Part <M>". YouTube title: "<Curiosity title> | True Story: <Name> (<Year>)".

## Upcoming queue (kept 2 stories ahead by the daytime asset-prep task)
| # | Story | Research | 3D assets | Examples |
|---|-------|----------|-----------|----------|
| 1 | Hugh Glass (1823) | done 20/12 → episodes/true01-hugh-glass/research.md (copy to sources.md) | done 20/12 (wilderness, prairie, fort, trapper, grizzly, horse, campfire…) | episodes/examples/s3d_hugh_glass.json |
| 2 | Ötzi the Iceman (c. 3300 BC) — the world's oldest cold case | done 20/12 → episodes/true02-otzi/research.md | done 20/12 (alps pass, iceman, ibex, bow/arrow/copper axe, lie_face, moving arrow; valley = wilderness) | episodes/examples/s3d_otzi.json |

## Log (update after every episode)
| # | Story | Year | Folder |
|---|-------|------|--------|
