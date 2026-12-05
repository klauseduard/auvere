#!/usr/bin/env python3
"""Print the declared availability of Auvere's unit in 2026 as a JavaScript array for the statistics view.

Source: Nord Pool's public market message API (https://ummapi.nordpoolgroup.com), valid messages only
(cancelled ones are excluded) in their latest version. For every hour of 2026 in Tallinn time, the
declared capacity is the lowest that any message gives for that hour, and 270 MW without a message.
An hour is unavailable below 50 MW and reduced from 50 to 249 MW. The page draws only the unavailable
hours, merged into runs: [first hour of the year, number of hours]. The reduced hours are rare (about 2%
of 2026) and invisible at the scale of a year, so the script only counts them, for the text.

A second array lists the messages that declared the unit unavailable for at least 12 hours of 2026:
[first day, last day (Tallinn, D.MM), unavailable hours, reason code (1 failure, 2 foreseen maintenance),
reason as published, message id, version]. Shorter messages are only counted.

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
    messages = fetch()
    periods = [(parse(p["eventStart"]), parse(p["eventStop"]), p["availableCapacity"])
               for m in messages for g in m.get("generationUnits") or [] if g.get("eic") == UNIT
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

    # the messages behind the unavailable hours
    t0 = dt.datetime(2026, 1, 1, tzinfo=TZ).astimezone(UTC)
    rows, short, short_h = [], 0, 0
    for m in messages:
        hours = []
        for g in m.get("generationUnits") or []:
            if g.get("eic") != UNIT:
                continue
            for p in g["timePeriods"]:
                if p["availableCapacity"] >= OFF:
                    continue
                a, b = max(parse(p["eventStart"]), t0), min(parse(p["eventStop"]), end)
                t = a.replace(minute=0, second=0)
                while t < b:
                    if t + dt.timedelta(minutes=30) >= a and t + dt.timedelta(minutes=30) < b:
                        hours.append(t)
                    t += dt.timedelta(hours=1)
        if not hours:
            continue
        if len(hours) < 12:
            short += 1
            short_h += len(hours)
            continue
        d = lambda x: x.astimezone(TZ).strftime("%-d.%m")
        rows.append([d(min(hours)), d(max(hours)), len(hours), m.get("reasonCode"),
                     " ".join(m["unavailabilityReason"].split()), m["messageId"], m["version"]])
    rows.sort(key=lambda r: (int(r[0].split(".")[1]), int(r[0].split(".")[0])))
    print("const UMMS=" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";")
    print(f"// messages listed {len(rows)}, hours {sum(r[2] for r in rows)}; shorter messages {short}, hours {short_h}")


if __name__ == "__main__":
    main()
