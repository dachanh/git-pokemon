"""Read the contribution calendar GitHub already serves to everyone.

github.com/users/<login>/contributions is the same fragment the profile page
renders. It needs no API key and no third-party service, and it is the rolling
year — the window and the numbers a visitor sees on the profile itself.
"""
from __future__ import annotations

import datetime
import re
import urllib.error
import urllib.request

CELL = r"contribution-day-component-\d+-\d+"
UA = "git-pokemon (+https://github.com/dachanh/git-pokemon)"


def _get(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def parse(html: str) -> list[dict]:
    """Pull (date, count, weekday) out of the calendar fragment."""
    dates: dict[str, str] = {}
    for cell, iso in re.findall(rf'id="({CELL})"[^>]*data-date="(\d{{4}}-\d\d-\d\d)"', html):
        dates[cell] = iso
    for iso, cell in re.findall(rf'data-date="(\d{{4}}-\d\d-\d\d)"[^>]*id="({CELL})"', html):
        dates[cell] = iso

    days = []
    for cell, n in re.findall(rf'for="({CELL})"[^>]*>(No|[\d,]+)\s+contribution', html):
        iso = dates.get(cell)
        if not iso:
            continue
        d = datetime.date.fromisoformat(iso)
        days.append({"date": iso,
                     "count": 0 if n == "No" else int(n.replace(",", "")),
                     "weekday": (d.weekday() + 1) % 7})
    days.sort(key=lambda x: x["date"])
    return days


def summarise(days: list[dict]) -> dict:
    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    best = max(days, key=lambda d: d["count"]) if days else {"date": "", "count": 0}
    streak = current = 0
    for d in days:
        current = current + 1 if d["count"] > 0 else 0
        streak = max(streak, current)
    return {"days": days, "total": total, "active": active, "span": len(days),
            "streak": streak, "best": best}


def fetch(login: str) -> dict:
    try:
        html = _get(f"https://github.com/users/{login}/contributions")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit(f"no such GitHub user: {login}") from None
        raise SystemExit(f"github returned {e.code} for {login}") from None
    days = parse(html)
    if not days:
        raise SystemExit(
            "could not read the contribution calendar — GitHub may have changed its markup")
    return summarise(days)
