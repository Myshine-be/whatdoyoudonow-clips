# whatdoyoudonow-clips

Automated engine for **The Silent City** (WhatDoYouDoNow): writes episodes, renders 9:16 clips, schedules them in Metricool.

- `NIGHTLY.md` — runbook of the nightly scheduled task
- `bible/` — story bible + writing/video/posting rules
- `engine/` — renderer (`render/renderer.js`, scene reference `SCENES.md`), `build_episode.py`, `qc.py`, `next_slots.py`
- `episodes/epNN/` — episode script + scenes (`make.py` → `episode.json`)
- `clips/` — finished clips (public URLs used by Metricool)
- `logs/` — one log per night (read by the daily report)
