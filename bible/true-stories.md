# TRUE STORIES — the series after The Silent City (Mo, 20/12/2026)

> **HOOK GATE (Mo, 31/12/2026): read `../GROWTH.md` first. Choose stories with one clear person to whom something physical happens in the first second (Ötzi, Juliane), not battles between groups (Marshal: 47 % swiped away).**

From the episode after The Silent City's finale (Ep 9), the nightly run makes **TRUE STORIES**: every episode is a **different, real story
from the past** (a knight, a peasant, a cave man, an explorer, a survivor…), told like The Silent City: second person, present tense
("It's 1823. You are Hugh Glass."), 4 parts with a hook and a cliffhanger each, 3D (engine/SCENES3D.md), and a YouTube long video.
Every episode stands on its own (new viewers can start anywhere). Channel: WhatDoYouDoNow — the question "what do you do now?" fits.

## Order
**QUEUE (Mo, 25/12/2026).** Mo found William Marshal boring: "nobody wants to watch the next parts". Marshal (4 parts) is scheduled
27-28/12 anyway, unchanged. **NEW QUEUE, approved by Mo 25/12 13:21: #4 Juliane Koepcke (1971) -> #5 Apollo 13 (1970) -> #6 Dyatlov Pass (1959, online around 1 Feb).**
**Changed by Mo 25/12 16:08: no separate short version first. Make ONE long video of a few minutes and cut it into 4 parts of 1 to 1.5 minutes** (#4: script_long.md). #4 is being made in the day chat: night agents leave it alone.
Later, not started: Flannan lighthouse (1900), Pompeii (79), Shackleton. Eyam: only if Mo asks, it is a slow story.
**Mo 26/12 12:19: more exciting stories, crime first (prison breaks, bank robberies, heists).** List and order: episodes/story-candidates.md.
Rules stay: movie look + show what you talk about (bible/style.md).

### STORY TEST (permanent, from Mo's feedback) - a story must pass all five before research starts
1. **People already talk about it**, or it touches something in the news now (anniversary, film, event). Write down the source.
2. **One sentence makes you want to know the end** ("You fall 3 km out of a plane. And you wake up.").
3. **One danger that keeps growing across all parts.** No life story with jumps in time.
4. **One open question that is only answered in the last part.** Every part ends at the most dangerous moment, never after the relief.
5. **A stranger understands it without knowing any history.** Few names, no politics.
Why Marshal failed: in part 1 the danger is over at two thirds (the king spares the boy), then come flowers and a calm ending; every part is a new
episode of his life. Hugh Glass and Otzi have one danger or one mystery from start to end. Speed (words per second) and number of cuts were NOT lower.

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
- Script structure: bible/STORY_LOOP.md (stakes, big question, head fake that is still true, re-hook).
- Hook in the first 2 seconds of every part; part 4 ends with the true ending + one surprising real fact, then
  "Follow for the next true story."
- New 3D sets/characters/animals are needed (e.g. wilderness, river, campfire, fort, grizzly bear, horse, castle, battlefield, cave):
  add them to engine/render3d/scene3d.html in the same low-poly style and document them in engine/SCENES3D.md. Check them on stills first.
- Clip files: `clips/True_Story_<NN>_Part<M>_V.mp4` (Instagram/Facebook) and `_TTV.mp4` (TikTok); long video via build_youtube.py
  (→ clips/youtube/True_Story_<NN>_<Slug>_Full.mp4 + _Thumb.jpg).
- Captions, hashtags and titles: per platform, exactly as in `PLATFORMS.md` (TikTok keywords + 5 tags, Instagram send-prompt + 5 tags, Facebook short + max 3 tags, YouTube title/description rules). Always "🎬 True Story #<NN> · Part <M>" on Instagram/Facebook.
  TikTok title: "True Story #<NN> – <Name> · Part <M>". YouTube title: "<Curiosity title> | True Story: <Name> (<Year>)".

## Upcoming queue (kept 2 stories ahead by the daytime asset-prep task)
| # | Story | Research | 3D assets | Examples |
|---|-------|----------|-----------|----------|
| 1 | Hugh Glass (1823) — BUILT 22/12 | done 20/12 → episodes/true01-hugh-glass/research.md (copy to sources.md) | done 20/12 (wilderness, prairie, fort, trapper, grizzly, horse, campfire…) | episodes/examples/s3d_hugh_glass.json |
| 2 | Ötzi the Iceman (c. 3300 BC) — a 5,300-year-old mystery | done 20/12, ChatGPT review applied 22/12 → episodes/true02-otzi/research.md | done 20/12 + `iceman_v2` 22/12 (dark skin per DNA; unstrung bow — never let Ötzi aim) | episodes/examples/s3d_otzi.json |
| 3 | William Marshal (1152–1219) — the boy who was almost thrown from a siege engine, the knight who spared Richard the Lionheart, the regent who charged at 70 | done 22/12 → episodes/true03-william-marshal/research.md ChatGPT review applied 23/12 | v2 done 22/12 + **NEW LOOK 24/12**: zfig `medieval` people marshal_z / marshal_helm_z / marshal_old_z / knight_z / knight_coif_z / king_z / lord_z / boy_z (old sets castle/tourney/church_inside with look). Missing: riding + kneeling with zfig (ChatGPT task 24/12) | episodes/examples/s3d_william_marshal.json keys *_z (new look) |
| 4 | Juliane Koepcke (1971) — being made in the DAY CHAT (night agents leave it alone) | done 25/12 in chat → episodes/true04-juliane-koepcke/research.md | in chat | — |
| 5 | Apollo 13 (1970) — script approved + built in the DAY CHAT 26/12 — 200,000 miles out, the ship explodes; three men, a ship for two, a filter that will not fit | done 25/12 (Scout) → episodes/true05-apollo-13/research.md, ChatGPT review checked + applied 26/12 (notes for the chat: "Even a sock" → safer "a piece of a towel") | done 25/12 in the NEW LOOK (space.js): space + Earth/Moon, Odyssey+Aquarius (blown bay, venting oxygen), Mission Control, cold LM cabin, CO2 "mailbox", astronaut_z / controller_z / kranz_z | episodes/examples/s3d_apollo_13.json (8 shots) |
| 6 | Dyatlov Pass (1959, online around 1 Feb) — nine skiers cut their tent open from the inside | done 25/12 (Scout) → episodes/true06-dyatlov-pass/research.md, ChatGPT review checked + applied 26/12 | NOT built: 3D needs list in research.md (Scout cannot test-render in the cloud since the 25/12 render rule → chat/laptop builds) | — |
| 7 | Alcatraz (1962) — CRIME FIRST (Mo 26/12) | done 26/12 in the DAY CHAT → episodes/true07-alcatraz/research.md | built in chat 26/12 (alcatraz.js) | in chat |
| 8 | Banco Río, Acassuso (2006) — script proposal in chat 27/12 (waits for Mo) | done 26/12 (Scout) → episodes/true08-banco-rio/research.md, ChatGPT review checked + applied 27/12 (3 script notes for the chat) | NOT built: 3D needs list in research.md (chat/laptop) | — |
| 9 | Antwerp Diamond Centre (2003) — proposed (crime order C), Mo still has to confirm | done 27/12 (Scout) → episodes/true09-antwerp-diamonds/research.md, ChatGPT review checked + applied 29/12 (109/189 boxes, ~$100 m, Van Camp Monday 17/2, "most never recovered", no airport scene) | NOT built: 3D needs list in research.md (chat/laptop; shares vault + box wall with Banco Río) | — |
| (old) Shackleton's Endurance (1914–1916) — ship crushed by ice, 800-mile lifeboat voyage, every man survived | done 23/12 → episodes/true04-shackleton/research.md, ChatGPT review checked + applied 24/12 | old-style core done 23/12; still to do in the NEW LOOK: polar explorers (zfig), South Georgia, Stromness, Yelcho tug | episodes/examples/s3d_shackleton.json (old style) |

## Log (update after every episode)
| # | Story | Year | Folder |
|---|-------|------|--------|
| 1 | Hugh Glass — mauled by a grizzly, left for dead, crawled to Fort Kiowa, forgave Bridger, got his rifle back (built 22/12/2026) | 1823 | episodes/true01-hugh-glass |


## ChatGPT research review (Mo, 21/12/2026)
After the asset-prep agent (Scout) finishes `research.md` for a story, it creates a `review` task for ChatGPT in `handoff/tasks/`
(format in `/CHATGPT.md`). On a later run Scout reads the `*.result.md`: every correction or extra fact is only used after Scout
checked it itself against the source URL. Wrong facts get fixed in research.md; unverifiable suggestions are ignored and noted.
Never wait for ChatGPT: if there is no result yet, the story goes on as prepared.

## Renderen (vaste regel van Mo, 25/12/2026)
- ALLES wat beeld of video rendert loopt via zijn laptop (Renderstudio, jobs `reel` en `board`), ook proefbeelden en controles. Niet via de cloud (geen grafische kaart, 10x trager).
- Staat de laptop uit of is de Renderstudio dicht: meteen melden aan Mo en wachten, niet stil overschakelen op de cloud.
- Hooguit 20 shots per `board`-job: meer in één keer laat de Claude-app vastlopen.
- Controleer bij elke start `state/now.gpu`: moet NVIDIA GeForce RTX 3050 zijn. Staat er AMD Radeon, dan gebruikt Windows de zwakke kaart (3x trager, liep vast): Instellingen > Systeem > Beeldscherm > Graphics > Claude op Hoge prestaties, Claude helemaal afsluiten en opnieuw openen.
- #4 Juliane parts 1-4 approved by Mo (26/12 00:14) and scheduled: 29/12 part 1 (IG/FB/YT 01:00, TikTok 12:00), part 2 (15:00, TikTok 18:00); 30/12 part 3 (08:00, TikTok 12:00), part 4 (18:00, TikTok 18:00). Night agents: do not schedule it again. Long 16:9 YouTube video is rendering on the laptop, not scheduled before Mo has seen it.
- **QUALITY STANDARD (Mo, 26/12 00:46): Juliane Koepcke is the example. Every next story (Apollo 13, Dyatlov, and after) has at least the same quality**: people on the MakeHuman base with real faces, cinematic preset on Mo's laptop (NVIDIA), 35-45 shots per part, every shot shows what the voice says, sound per shot, first-frame action, one long story of ~5 minutes cut into 4 parts, all shots checked at start/middle/end and the real reels viewed before Mo sees them. Not ready at this level = not posted. Mo wants a steady daily flow of these stories; quality goes first.
