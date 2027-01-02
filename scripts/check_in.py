#!/usr/bin/env python3
"""
Post-send check-in for Tier 1 outreach decisions.

Reads data/outreach_tracking.csv, identifies rows where:
  - The 14-day primary-outcome window has elapsed (or is close to elapsing)
  - The outcome columns are still empty

For each such row, prompts the operator for the outcomes and updates in place.

Usage:
  python3 scripts/check_in.py
  python3 scripts/check_in.py --days-elapsed-min 14
  python3 scripts/check_in.py --row outreach-0042
"""

from __future__ import annotations

import argparse
import csv
import datetime
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TRACKING_PATH = REPO / "data" / "outreach_tracking.csv"


def parse_iso(ts: str) -> datetime.datetime | None:
    if not ts:
        return None
    try:
        return datetime.datetime.fromisoformat(ts)
    except ValueError:
        return None


def days_elapsed(sent_iso: str) -> float:
    sent = parse_iso(sent_iso)
    if sent is None:
        return -1.0
    delta = datetime.datetime.now() - sent
    return delta.total_seconds() / 86400.0


def needs_check_in(row: dict, min_days: float) -> bool:
    if (row.get("reply_received") or "").strip() != "":
        return False  # already logged
    days = days_elapsed(row.get("sent_timestamp", ""))
    return days >= min_days


def prompt_yes_no(label: str, default: str = "n") -> str:
    val = input(f"{label} (y/n) [{default}]: ").strip().lower()
    val = val or default
    return "1" if val in ("y", "yes") else "0"


def prompt_string(label: str, default: str = "") -> str:
    val = input(f"{label} [{default}]: ").strip()
    return val or default


def save(rows: list[dict], fields: list[str]) -> None:
    """Write to a second file first, so stopping halfway can't leave half a file."""
    tmp = TRACKING_PATH.with_suffix(".csv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, TRACKING_PATH)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--days-elapsed-min", type=float, default=14.0,
                   help="Minimum days since send to check in (default: 14 per protocol)")
    p.add_argument("--row", help="Specific outreach_id to check in")
    args = p.parse_args()

    if not TRACKING_PATH.exists():
        print(f"ERROR: {TRACKING_PATH} not found. Run log_outreach.py first.", file=sys.stderr)
        return 1

    with TRACKING_PATH.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else []

    if args.row:
        candidates = [r for r in rows if r["outreach_id"] == args.row]
    else:
        candidates = [r for r in rows if needs_check_in(r, args.days_elapsed_min)]

    if not candidates:
        n_pending = sum(1 for r in rows if (r.get("reply_received") or "").strip() == "")
        n_total = len(rows)
        print(f"No check-ins needed. {n_pending} outreach decisions still in their 14-day window. {n_total} total.")
        return 0

    print(f"=== check-in: {len(candidates)} outreach decisions past their 14-day window ===\n")

    for r in candidates:
        days = days_elapsed(r.get("sent_timestamp", ""))
        print(f"─" * 70)
        print(f"  outreach_id: {r['outreach_id']}")
        print(f"  condition:   {r['condition']}")
        print(f"  channel:     {r['channel']}")
        print(f"  role:        {r['recipient_role']}")
        print(f"  sent:        {r['sent_timestamp']} ({days:.1f} days ago)")
        print(f"  opener:      {(r.get('opener_text_first_two_sentences') or '')[:100]}...")
        print(f"─" * 70)

        # Primary outcome
        r["reply_received"] = prompt_yes_no("Reply received within 14 days?")
        if r["reply_received"] == "1":
            r["reply_substantive"] = prompt_yes_no("Was the reply substantive (>20 words AND engages with content)?")
            r["meeting_proposed"] = prompt_yes_no("Did the reply propose a meeting/call?")
            r["meeting_set"] = prompt_yes_no("Was a meeting actually set?")
            r["reply_timestamp"] = prompt_string("Reply timestamp ISO (or blank)", "")
        else:
            r["reply_substantive"] = "0"
            r["meeting_proposed"] = "0"
            r["meeting_set"] = "0"
            r["reply_timestamp"] = ""

        notes = prompt_string("Notes (optional)", r.get("notes", ""))
        if notes:
            r["notes"] = notes
        save(rows, fields)  # after every message, so stopping partway keeps what was answered
        print()

    print(f"✓ Updated {len(candidates)} rows in {TRACKING_PATH}")
    print()
    print("Run python3 scripts/analyze.py once the round is over (400 sends or 12 weeks).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
