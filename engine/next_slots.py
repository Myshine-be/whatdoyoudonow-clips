"""Next free posting slots for a network, after a given local datetime (Europe/Brussels).

  python3 engine/next_slots.py tiktok "2026-12-15 20:30" 4
  -> prints ISO datetimes with offset, one per line
"""
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Brussels")
SLOTS = {n: ["15:00", "22:00"] for n in ("tiktok", "instagram", "facebook", "youtube")}  # Mo 24/12/2026: max 2 parts per day, same time everywhere. Older note: from 14/12/2026, Mo targets a US/Americas audience: 15:00 = 9 AM ET, 19:00 = 1 PM ET, 02:00 = 8 PM ET (prime time; 22:00 BR). Daily explainer videos (other repo: Myshine-be/automatisation) post at 22:00 = 4 PM ET, keep that slot free.


def next_slots(network, after, count, not_before=None):
    after = datetime.strptime(after, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    not_before = not_before or (datetime.now(TZ) + timedelta(minutes=45))
    out, day = [], after.date()
    while len(out) < count:
        for hm in SLOTS[network]:
            h, m = map(int, hm.split(":"))
            dt = datetime(day.year, day.month, day.day, h, m, tzinfo=TZ)
            if dt > after and dt > not_before and len(out) < count:
                out.append(dt)
        day += timedelta(days=1)
    return out


if __name__ == "__main__":
    for d in next_slots(sys.argv[1], sys.argv[2], int(sys.argv[3])):
        print(d.isoformat())
