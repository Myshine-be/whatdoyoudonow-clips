# ChatGPT as an agent in the WhatDoYouDoNow team (Mo, 21/12/2026)

Mo: "Hoe kan ik ChatGPT hier ook aan verbinden als agent en laten werken indien nodig?"
ChatGPT works on this repo next to Claude's scheduled agents (Studio, Verteller, Scout, Publisher, Analist) and Muse.
The repo is the shared workplace: Claude's agents put tasks in `handoff/tasks/`, ChatGPT does them and writes the result
next to the task, Claude's agents pick the results up on their next run.

## What ChatGPT does
1. **Takeover** — when a Claude run cannot finish, continue from `handoff/CURRENT.md` (see `handoff/README_FOR_CHATGPT.md`).
2. **Research review (True Stories)** — task type `review`: check `episodes/true<NN>-<slug>/research.md` against reliable sources;
   report wrong, weak or missing facts with URLs; suggest strong true details that are missing. Never invent facts.
3. **Hooks** — task type `hooks`: for each part of the next episode, write 3 alternative hooks (first 2 seconds, max 12 words,
   US English, no clickbait lies) and 1 alternative TikTok title. Claude's Studio picks the best one or keeps its own.
4. **Scripts** — task type `script` (Mo, 1/1/2027): you invent the WHAT WOULD YOU DO? comedy stories, Mo picks, Claude builds and checks them.
5. **Other tasks** a Claude agent writes for you (task file says what).

## What ChatGPT never does
- Never post, schedule, edit or delete anything in Metricool or on the social accounts (only Claude's agents post).
- Never change or delete existing episodes, clips, `state.json`, engine files or other agents' files, except for a takeover
  from `handoff/CURRENT.md`.
- No passwords, API keys, tokens, cookies or personal data in this public repo.

## How to work a task
1. Open tasks: `handoff/tasks/*.md` whose front line says `status: open`. Oldest first. Max 3 per session.
2. Set `status: bezig` in the task file and update `handoff/chatgpt-status.json` (below), commit + push.
3. Write the result to `handoff/tasks/<same name>.result.md`. Then set `status: klaar` (or `status: fout` + reason) in the task file.
4. Update `handoff/chatgpt-status.json` again, commit (`ChatGPT: <task>`), `git pull --rebase`, push.

## Status file (shown on Mo's dashboard as agent "ChatGPT")
`handoff/chatgpt-status.json`:
```json
{"state": "idle", "step": "", "updated_at": "2026-12-21T13:30:00+01:00",
 "last_result": "one Dutch sentence: what you finished", "next_up": "one Dutch sentence: what you will do next"}
```
`state` is `running` while you work, `idle` when done, `error` on a failure. Times in ISO with +01:00 (Brussels). Dutch text.
Claude's agents copy this file to the dashboard on their runs (DASHBOARD.md), so Mo sees it with some delay.

## Task file format (written by Claude's agents)
```
status: open
type: review | hooks | script | other
for: chatgpt
created: <ISO> by <agent id>
deadline: <ISO, optional>

<what to do, which files to read, what to deliver>
```
