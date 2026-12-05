#!/usr/bin/env python3
"""Write status.json: what the market messages say about the Auvere unit right now.

Source: the public API of Nord Pool's Urgent Market Messages (https://ummapi.nordpoolgroup.com),
read without a key. A cron job runs this script every 15 minutes, and the game reads the file
that it writes. The game shows the status only while the file is recent, so on any error this
script exits without touching the file: an old status disappears from the page by itself.

A market message states what capacity the operator declares available. It does not state whether
the plant produces: a plant with no message can stand still because prices are low.

Usage: python3 fetch_status.py <output file>
"""
import datetime
import json
import os
import sys
import tempfile
import urllib.request

UNIT = "38W-KTJ-AUV-G1-8"   # EIC code of the generation unit G-1 of Auvere
URL = f"https://ummapi.nordpoolgroup.com/messages?units={UNIT}&status=Active&limit=50"
FULL_MW = 250               # at or above this the unit counts as fully available (installed: 270 MW)
OFF_MW = 50                 # below this the unit counts as not available


def parse(t):
    """'2026-11-30T18:52:00.0000000Z' -> aware datetime (the API gives seven decimals, Python reads six)."""
    return datetime.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    out = sys.argv[1]
    req = urllib.request.Request(URL, headers={"User-Agent": "auvere-status/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.load(r)["items"]

    now = datetime.datetime.now(datetime.timezone.utc)
    current, upcoming = [], []
    for m in items:
        if m.get("isOutdated"):
            continue
        for g in m.get("generationUnits") or []:
            if g.get("eic") != UNIT:
                continue
            periods = [(parse(p["eventStart"]), parse(p["eventStop"]), p["availableCapacity"]) for p in g.get("timePeriods") or []]
            if not periods:
                continue
            end = max(p[1] for p in periods)   # the message as a whole ends when its last period ends
            begin = min(p[0] for p in periods)   # and begins when its first period begins
            for start, stop, mw in periods:
                entry = {"mw": mw, "start": start, "stop": stop, "begin": begin, "end": end, "m": m}
                if start <= now < stop:
                    current.append(entry)
                elif start > now:
                    upcoming.append(entry)

    status = {"updated": iso(now), "unit": "Auvere G-1", "installedMW": 270,
              "source": "Nord Pool UMM", "sourceUrl": "https://umm.nordpoolgroup.com/"}
    if current:
        c = min(current, key=lambda e: e["mw"])   # several messages can overlap: the lowest capacity holds
        m = c["m"]
        status.update({
            "state": "off" if c["mw"] < OFF_MW else "limited" if c["mw"] < FULL_MW else "available",
            "availableMW": c["mw"],
            "kind": "failure" if m.get("unavailabilityType") == 1 else "planned",
            "reason": (m.get("unavailabilityReason") or "").strip()[:200],
            "since": iso(c["begin"]),   # when the binding message began, not only its current step
            "until": iso(c["end"]),
            "messageUrl": f"https://umm.nordpoolgroup.com/#/messages/{m['messageId']}/{m['version']}",
        })
    else:
        status.update({"state": "available", "availableMW": 270})
    if upcoming:
        n = min(upcoming, key=lambda e: e["start"])
        if not current or n["m"] is not min(current, key=lambda e: e["mw"])["m"]:
            status["next"] = {"start": iso(n["start"]), "availableMW": n["mw"],
                              "kind": "failure" if n["m"].get("unavailabilityType") == 1 else "planned"}

    # write beside the target and rename, so a reader never sees a half-written file
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(out)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(status, f, ensure_ascii=False)
    os.chmod(tmp, 0o644)
    os.replace(tmp, out)


if __name__ == "__main__":
    main()
