# Live agent status for Mo's dashboard

> **Agent `analist`, on Mondays (Mo, 31/12/2026): make the Weekrapport with `GROWTH.md`, part "Every week": run `engine/channel_stats.py`, compare with our own median, say which first 3 seconds worked and why, name ONE change for next week, and add one line to the log in GROWTH.md (commit + push).**

Mo (21/12/2026): "Ik wil op mijn dashboard elke agent bezig zien: wie wat bezig is en wat er gaat gebeuren."
Every scheduled agent reports its status to the dashboard database (WhatDoYouDoNow Control Center,
artifact slug `abe7a9b7-7cb9-45d4-a235-13c80f8bf7d0`). Your agent id is given in your prompt.

## How
Use the tools `db_get` and `db_write` of the claude-artifacts server (if they are deferred, load them
with ToolSearch "db_write db_get"). If they are not available, or a write fails twice, skip the
dashboard and carry on: it is never a reason to stop, retry endlessly or notify Mo.

1. **Start of the run**: `db_get` path `agents/<id>` (gives `version`), then `db_write` op `merge`
   with `ifVersion` = that version (leave ifVersion out only when the document does not exist yet):
   `{"state":"running","step":"<what you are doing, Dutch>","progress":0,"started_at":"<ISO +01:00>","updated_at":"<same>"}`
2. **At each major step** (max ~6 per run): same merge with a new `step` and `progress` (0–100).
   Use the version returned by your previous write. Good steps say *what* and *which*:
   "Schrijft het script van True Story #1 – Hugh Glass", "Rendert 3D-clips: part 2 van 4",
   "Maakt captions per platform", "Plant 12 posts in op TikTok, Instagram en Facebook".
3. **End of the run**: merge
   `{"state":"idle","progress":100,"finished_at":"<ISO>","updated_at":"<ISO>","step":"","last_result":"<one Dutch sentence: what you made>","next_up":"<one Dutch sentence: what the next run will do>"}`
   On a failure: `"state":"error"` and the reason in `last_result`.
4. **Log**: for notable events (max 6 per run) `db_write` op `set`, path
   `log/<YYYYMMDDHHMMSS>-<id>` (Brussels time), data
   `{"t":"<ISO +01:00>","agent":"<id>","msg":"<one short Dutch sentence>","level":"info|warn|error"}`.

Rules: one write at a time, ≤ 14 writes per run, Dutch text, no secrets, tokens, links with tokens or
personal data. Facts only (what really happened), no guesses.

## Agent ids
| id | task |
|---|---|
| `studio` | Nachtelijke episode-engine (02:37): scripts, 3D shorts, captions, planning |
| `verteller` | Nightly long story for YouTube (04:13) |
| `scout` | Daytime asset prep (13:23): research (e.g. Ötzi) + 3D sets |
| `analist` | Daily report (09:17) |
| `publisher` | Ana TikTok publisher (16:45, 21:15, 23:45) — also updates `agents/muse` |
| `knipper` | YouTube Shorts from the long story videos (06:17), see stories/SHORTS.md |

## Mirror ChatGPT's status (every agent that has the repo, Mo 21/12/2026)
ChatGPT cannot write to the dashboard. At the end of your run read `handoff/chatgpt-status.json`; if its `updated_at` is newer
than `agents/chatgpt.updated_at` in the database (db_get), copy its fields into `agents/chatgpt` (merge, with ifVersion).
If ChatGPT finished a task since then, add one log line with agent `chatgpt`. One or two writes, never more.
