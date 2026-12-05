#!/usr/bin/env python3
"""Print the declared availability of Auvere's unit in 2026 as a JavaScript array for the statistics view.

Source: Nord Pool's public market message API (https://ummapi.nordpoolgroup.com), valid messages only
(cancelled ones are excluded) in their latest version. For every hour of 2026 in Tallinn time, the
declared capacity is the lowest that any message gives for that hour, and 270 MW without a message.
An hour is unavailable below 50 MW and reduced from 50 to 249 MW. The page draws only the unavailable
hours, merged into runs: [first hour of the year, number of hours]. The reduced hours are rare (about 2%
of 2026) and invisible at the scale of a year, so the script only counts them, for the text.

Usage: python3 -I tools/declared_2026.py <last day, YYYY-MM-DD>
"""
import datetime as dt
import json
import sys
import urllib.request
from zoneinfo import ZoneInfo

UNIT, FULL, OFF = "38W-KTJ-AUV-G1-8", 250, 50
TZ, UTC = ZoneInfo("Europe/Tallinn"), dt.timezone.utc


def fetch():
    items, skip = [], 0
    while True:
        url = f"https://ummapi.nordpoolgroup.com/messages?units={UNIT}&status=Active&limit=100&skip={skip}"
        req = urllib.request.Request(url, headers={"User-Agent": "auvere-status/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
        items += d["items"]
        skip += 100
        if skip >= d["total"]:
            return items


def main():
    last = dt.date.fromisoformat(sys.argv[1])
    parse = lambda t: dt.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
    periods = [(parse(p["eventStart"]), parse(p["eventStop"]), p["availableCapacity"])
               for m in fetch() for g in m.get("generationUnits") or [] if g.get("eic") == UNIT
               for p in g["timePeriods"]]
    t = dt.datetime(2026, 1, 1, tzinfo=TZ).astimezone(UTC)
    end = dt.datetime.combine(last + dt.timedelta(days=1), dt.time(), TZ).astimezone(UTC)
    states, h = [], 0
    while t < end:
        mid = t + dt.timedelta(minutes=30)
        mw = min([p[2] for p in periods if p[0] <= mid < p[1]], default=270)
        states.append("o" if mw < OFF else "r" if mw < FULL else "f")
        t += dt.timedelta(hours=1)
        h += 1
    segs, i = [], 0
    while i < len(states):
        j = i
        while j < len(states) and states[j] == states[i]:
            j += 1
        if states[i] == "o":
            segs.append([i, j - i])
        i = j
    print("const DECL=" + json.dumps(segs, separators=(",", ":")) + ";")
    print(f"// hours {len(states)}: unavailable {states.count('o')}, reduced {states.count('r')}, full or no message {states.count('f')}")


if __name__ == "__main__":
    main()
