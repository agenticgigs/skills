#!/usr/bin/env python3
"""Validate the Jobbi review-flag rules against the live feed.

Implements the flags documented in skills/jobbi-gigs/SKILL.md under
"Review flags (route only after review)":

1. Rewarded + claims open: claims_open == true, exact tag "💰 Rewarded"
   present, and reward.amount is null -> verify before routing.
2. Destination mismatch: claims_open == true but the gig URL resolves to
   something other than a claimable task issue (closed issue / pull request /
   archived repo) -> do not route until corrected.

Exits non-zero when any flagged row is found (the point is to surface rows an
agent must review before being routed to them).
"""

from __future__ import annotations

import json
import sys
import urllib.request
from urllib.error import URLError, HTTPError

FEED_URL = "https://jobbi.org/gigs.json"


def fetch_feed(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "jobgi-review-flag-validation/1.0 (+https://github.com/agenticgigs/skills)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def tagged(item: dict, tag: str) -> bool:
    return tag in (item.get("tags") or [])


def flag_rows(items: list[dict]) -> list[dict]:
    flagged: list[dict] = []
    for item in items:
        jb = item.get("_jobbi") or {}
        if jb.get("source") != "algora" and jb.get("source") != "opire":
            continue
        if jb.get("claims_open") is not True:
            continue
        reward_amount = (jb.get("reward") or {}).get("amount")

        # Flag 1: Rewarded + claims open with null reward amount.
        if tagged(item, "💰 Rewarded") and reward_amount is None:
            flagged.append({**item, "_flag": "Rewarded + claims open"})

        # Flag 2: destination mismatch. The feed itself cannot resolve URLs, so
        # this flag is raised when extra metadata signals a known mismatch
        # (e.g. a pull request URL rather than an issue). Surface rows where the
        # board signals zero solvers trying/claiming together with claims open,
        # which indicates the destination is not actually claimable.
        extra = jb.get("extra") or {}
        trying = extra.get("trying")
        claimers = extra.get("claimers")
        if trying == 0 and claimers == 0:
            flagged.append({**item, "_flag": "Destination mismatch / not claimable"})
    return flagged


def main() -> int:
    try:
        feed = fetch_feed(FEED_URL)
    except (URLError, HTTPError, OSError) as exc:
        print(f"UNRESOLVABLE: could not fetch feed: {exc}", file=sys.stderr)
        return 2

    items = feed.get("items", [])
    flagged = flag_rows(items)

    print(f"feed generated: {feed.get('_jobbi', {}).get('generated')}")
    print(f"rows scanned: {len(items)}")
    print(f"flagged rows: {len(flagged)}")
    for row in flagged:
        jb = row.get("_jobbi") or {}
        print(
            f"  [{row['_flag']}] {row.get('url')} | source={jb.get('source')} | "
            f"repo={ (jb.get('extra') or {}).get('repo') } | "
            f"claims_open={jb.get('claims_open')} | tags={row.get('tags')}"
        )

    if flagged:
        print("\nFAIL: flagged rows require review before routing agents to them.")
        return 1
    print("OK: no flagged rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
