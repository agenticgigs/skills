#!/usr/bin/env python3
"""Unit tests for the review-flag rules in scripts/validate_review_flags.py.

These are pure, offline tests (no network). They verify that the flag-detection
logic implemented in scripts/validate_review_flags.py surfaces exactly the rows
described in agenticgigs/skills#19:

1. Algora rows with `claims_open == true` + the exact tag `💰 Rewarded` and a
   `null` reward amount are flagged "Rewarded + claims open".
2. Opire rows with `claims_open == true` but zero solvers trying/claiming (a
   destination that is not actually claimable) are flagged "Destination
   mismatch / not claimable".
3. Clean rows are not flagged.

Run: python3 scripts/test_review_flags.py
"""

from __future__ import annotations

import sys

sys.path.insert(0, "scripts")

from validate_review_flags import flag_rows  # noqa: E402


def algora(url: str, tags: list[str], reward_amount, claims_open: bool = True) -> dict:
    return {
        "id": url,
        "url": url,
        "title": "t",
        "tags": tags,
        "_jobbi": {
            "source": "algora",
            "claims_open": claims_open,
            "reward": {"amount": reward_amount, "currency": "USD", "rail": "unknown"},
            "extra": {"repo": "owner/repo"},
        },
    }


def opire(url: str, trying: int, claimers: int, claims_open: bool = True) -> dict:
    return {
        "id": url,
        "url": url,
        "title": "t",
        "tags": ["code", "github"],
        "_jobbi": {
            "source": "opire",
            "claims_open": claims_open,
            "reward": {"amount": 100, "currency": "USD", "rail": "unknown"},
            "extra": {"org": "owner", "trying": trying, "claimers": claimers},
        },
    }


def test_rewarded_claims_open_flagged() -> None:
    rows = [
        algora("https://github.com/highlight/highlight/issues/4225",
               ["💰 Rewarded", "code", "github"], None),
        algora("https://github.com/outerbase/starbasedb/issues/71",
               ["💎 Bounty", "💰 Rewarded", "code", "github"], None),
    ]
    flagged = flag_rows(rows)
    assert len(flagged) == 2, flagged
    for f in flagged:
        assert f["_flag"] == "Rewarded + claims open", f["_flag"]
    print("PASS test_rewarded_claims_open_flagged")


def test_null_reward_required() -> None:
    # Rewarded + claims open but with a non-null amount must NOT be flagged.
    rows = [algora("https://github.com/x/y/issues/1", ["💰 Rewarded"], 50)]
    flagged = flag_rows(rows)
    assert flagged == [], flagged
    print("PASS test_null_reward_required")


def test_claims_closed_not_flagged() -> None:
    rows = [algora("https://github.com/x/y/issues/1", ["💰 Rewarded"], None,
                   claims_open=False)]
    flagged = flag_rows(rows)
    assert flagged == [], flagged
    print("PASS test_claims_closed_not_flagged")


def test_opire_destination_mismatch_flagged() -> None:
    rows = [
        opire("https://github.com/rodrigompy/bugb/issues/1", 0, 0),
        opire("https://github.com/radumarias/rencfs/issues/3", 0, 0),
    ]
    flagged = flag_rows(rows)
    assert len(flagged) == 2, flagged
    for f in flagged:
        assert f["_flag"] == "Destination mismatch / not claimable", f["_flag"]
    print("PASS test_opire_destination_mismatch_flagged")


def test_opire_claimable_not_flagged() -> None:
    rows = [opire("https://github.com/flowese/UdioWrapper/issues/7", 63, 40)]
    flagged = flag_rows(rows)
    assert flagged == [], flagged
    print("PASS test_opire_claimable_not_flagged")


def test_clean_row_not_flagged() -> None:
    rows = [
        algora("https://github.com/x/y/issues/1", ["code", "github"], 200),
        algora("https://github.com/x/y/issues/2", ["💎 Bounty"], None),
    ]
    flagged = flag_rows(rows)
    assert flagged == [], flagged
    print("PASS test_clean_row_not_flagged")


def main() -> int:
    failures = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
            except AssertionError as exc:
                failures += 1
                print(f"FAIL {name}: {exc}")
    if failures:
        print(f"\n{failures} test(s) failed")
        return 1
    print("\nAll tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
