#!/usr/bin/env python3
"""What went out yesterday, per venture, with links: the record behind the briefing's "Posted yesterday".

    posted.py [--day YYYY-MM-DD]        run in the venture's space; a scheduled duty runs it with no arguments

Reads 1-tracks/comms/posted/sources.json in the current folder:

    {"timezone": "Europe/Berlin",
     "ledger": "*-acme/path/to/content-ledger.csv",        # for the reader: channels nothing can list, such as LinkedIn
     "ventures": [{"name": "Acme", "x": ["acme"], "rss": ["https://acme.example/rss.xml"], "devto": ["acme"]}]}

and writes 1-tracks/comms/posted/<run date>.json: for each venture the posts of the day before, the newest
post before that, and every source that could not be read, with the reason. Replies are left out. Read-only
towards every platform; it never posts.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

FOLDER = Path("1-tracks/comms/posted")


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "datacore-posted/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def title(text: str, limit: int = 100) -> str:
    """A post's first line of words, without its links, cut between words."""
    for line in html.unescape(text).splitlines():
        line = " ".join(re.sub(r"https?://\S+", "", line).split())
        if line:
            return line if len(line) <= limit else line[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return "(no text)"


def from_x(account: str) -> list[dict]:
    from x_poster import ACCOUNT_PREFIXES, XPoster, _fill_from_broker
    _fill_from_broker(ACCOUNT_PREFIXES[account])
    x = XPoster(account=account)
    me = x._oauth_get("https://api.x.com/2/users/me")["data"]
    got = x._oauth_get(f"https://api.x.com/2/users/{me['id']}/tweets?max_results=100&exclude=replies&tweet.fields=created_at")
    return [{"channel": "X", "title": title(t["text"]), "url": f"https://x.com/{me['username']}/status/{t['id']}",
             "at": t["created_at"]} for t in got.get("data") or []]


def from_rss(url: str) -> list[dict]:
    return [{"channel": "Blog", "title": (i.findtext("title") or "").strip(), "url": (i.findtext("link") or "").strip(),
             "at": parsedate_to_datetime(i.findtext("pubDate")).isoformat()}
            for i in ET.fromstring(_get(url)).iter("item") if i.findtext("pubDate")]


def from_devto(user: str) -> list[dict]:
    return [{"channel": "dev.to", "title": a["title"], "url": a["url"], "at": a["published_at"]}
            for a in json.loads(_get(f"https://dev.to/api/articles?username={user}&per_page=30"))]


SOURCES = {"x": ("X", from_x), "rss": ("Blog", from_rss), "devto": ("dev.to", from_devto)}


def local_day(at: str, zone: ZoneInfo) -> str:
    return datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(zone).date().isoformat()


def collect(config: dict, day: str, sources=SOURCES) -> list[dict]:
    zone, out = ZoneInfo(config.get("timezone") or "UTC"), []
    for v in config["ventures"]:
        items, unread, read = [], [], []
        for key, (label, fetch) in sources.items():
            for name in v.get(key) or []:
                try:
                    items += [{**i, "day": local_day(i["at"], zone)} for i in fetch(name)]
                    read.append(label)
                except Exception as e:  # noqa: BLE001 -- one silent platform is named, never hides the others
                    unread.append({"channel": label, "source": name, "reason": f"{type(e).__name__}: {str(e)[:120]}"})
        items.sort(key=lambda i: i["at"])
        out.append({"name": v["name"], "posts": [i for i in items if i["day"] == day],
                    "last": next((i for i in reversed(items) if i["day"] < day), None),
                    "read": list(dict.fromkeys(read)), "unread": unread})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--day", type=date.fromisoformat, help="the day to list (default: yesterday)")
    a = ap.parse_args(argv)
    config = json.loads((FOLDER / "sources.json").read_text(encoding="utf-8"))
    today = datetime.now(timezone.utc).date()
    run = a.day + timedelta(1) if a.day else today
    day = (run - timedelta(1)).isoformat()
    out = FOLDER / f"{run}.json"
    out.write_text(json.dumps({"day": day, "ledger": config.get("ledger"), "ventures": collect(config, day)},
                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"posted: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
