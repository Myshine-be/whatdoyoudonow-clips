# Lexicon MCP: design advice for the engine (Mo, 25/12/2026)
Mo wants our engine to work together with the Lexicon MCP (https://letazancode.com/mcp, server https://letazancode.com/api/mcp, free, no key).
It makes nothing itself: it explains techniques (light, water, fur, materials, camera) and how to check them. STATUS: connected 25/12/2026 03:13 (tools `mcp__Letazancode_MCP__get_pack`, `get_technique`; `plan_game` is for games, we do not use it).
What it gives: per technique one short cue and one check question. No code, no values: we build it ourselves and use the check question at QC.

When its tools are in your session:
1. New set, material, animal or water: look up the matching packs first (lighting, water, material-realism, hair-and-fur, cinematography, living-environments, clothing-and-armor).
2. Build it in our own engine (look.js, movie.js, medieval.js, nature.js). Test in stills, then compare before/after at the same camera.
3. Before a render: run its design checks on the shot list, fix what is really visible, then render.
Not connected? Go on without it; never wait for it, never stop a build for it.

**MAX 1 OR 2 IMPROVEMENTS PER STORY (Mo, 25/12/2026: otherwise rendering gets too heavy).** Measure the time per frame before and after; more than about 25 % slower = make it lighter or ask Mo. Quality is never lowered.

| Story | Improvement 1 | Improvement 2 |
|---|---|---|
| #3 William Marshal | movie look (done) | show what you talk about (done): nothing more, only check with the lighting questions |
| Pompeii | water: `wave-displacement` (real wave height, ships move with it) | environment-art: `settlement-logic` (harbour, streets and houses connect like a real town) |
| Flannan lighthouse | water: `shoreline-foam` that forms and breaks apart on the rocks | lighting: `light-shafts` from the lamp through mist |
| Eyam | clothing-and-armor: `garment-construction` + `tension` (seams, cuffs, folds; our clothes are still too smooth) | none, unless Mo asks |

Rules: its answers are advice, not orders. bible/style.md, engine/LOOK.md and Mo decide. Send only technique names and a short scene description: no files, no keys, nothing private.
Do not copy its library into this public repo; write down only our own settings and results.

Known gaps in our engine that its packs cover: real wave height (water is flat with moving ripples), wakes behind boats and swimmers, anisotropic hair, clumped fur.
