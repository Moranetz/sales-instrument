#!/usr/bin/env python3
"""
Single-command operator workflow for Tier 1: assign condition, prompt for opener,
write tracking row.

Replaces the previous two-step workflow (run assign_condition.py, then manually
edit CSV). One CLI session per outreach decision.

Usage:
  python3 scripts/log_outreach.py
  python3 scripts/log_outreach.py --recipient "in/marion" --role founder --channel linkedin

The script:
  1. Prompts (or accepts) the recipient_id
  2. Hashes recipient_id → assigns condition deterministically
  3. Displays the condition + template-structure rules for that condition
  4. Prompts for the opener text (first two sentences only)
  5. Validates the opener is at least 2 sentences
  6. Appends a tracking row to data/outreach_tracking.csv
  7. Outputs the row's outreach_id (used later by check_in.py)

Hashed recipient identifier is stored, not the raw identifier — preserves
recipient privacy in any public dataset release per PROTOCOL.md §7.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import sys
from pathlib import Path

from assign_condition import assign, PRE_REGISTERED_SALT, CONDITIONS  # type: ignore

REPO = Path(__file__).resolve().parent.parent
TRACKING_PATH = REPO / "data" / "outreach_tracking.csv"
TEMPLATE_PATH = REPO / "data" / "outreach_tracking_template.csv"

FIELDS = [
    "outreach_id", "recipient_id_hash", "recipient_role", "channel",
    "condition", "opener_text_first_two_sentences", "sent_timestamp",
    "reply_received", "reply_substantive", "reply_timestamp",
    "meeting_proposed", "meeting_set", "notes",
]

CONDITION_REMINDERS = {
    "A_calibrated_question": (
        "FIRST sentence: specific recent observation (something the recipient PUBLISHED/POSTED/SHIPPED in last 90d).\n"
        "SECOND sentence: how- or what-question (NOT why); open-ended; cannot be answered yes/no; invites elaboration on a tradeoff."
    ),
    "B_social_proof": (
        "FIRST sentence: recipient-SPECIFIC proof anchor (named mutual, citation count, recent win, count-based proof).\n"
        "SECOND sentence: honest tie to why this proof is salient for the recipient — not a sales pitch."
    ),
    "C_concrete_clt": (
        "FIRST sentence: specific, near, observable detail (slide 14, Table 3, the new UI element). NO abstract evaluatives.\n"
        "SECOND sentence: concrete-specific connection using near-construal language. References specific subsections, lines, numbers, named decisions."
    ),
    "D_shared_enemy": (
        "FIRST sentence: specific external category the recipient has SIGNALED they reject (via their writing/hiring/product decisions).\n"
        "SECOND sentence: positions recipient's work as the rejection of that category, framed factually NOT as flattery."
    ),
}


def ensure_tracking_csv() -> None:
    """Create the tracking CSV with headers if it doesn't exist."""
    if not TRACKING_PATH.exists():
        with TRACKING_PATH.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)


def next_outreach_id() -> str:
    """outreach-NNNN where NNNN is one greater than the highest existing suffix.

    Using max(existing suffix) + 1 rather than len(rows) + 1 keeps IDs unique even
    if rows are deleted or reordered in the hand-editable CSV — len-based numbering
    would re-issue an already-used id after any deletion.
    """
    ensure_tracking_csv()
    with TRACKING_PATH.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    max_n = 0
    for r in rows:
        oid = (r.get("outreach_id") or "").strip()
        if oid.startswith("outreach-"):
            try:
                max_n = max(max_n, int(oid[len("outreach-"):]))
            except ValueError:
                continue
    return f"outreach-{max_n + 1:04d}"


def hash_recipient(recipient_id: str) -> str:
    """SHA-256 of normalized recipient_id (first 16 hex chars for compact storage)."""
    return hashlib.sha256(recipient_id.strip().lower().encode("utf-8")).hexdigest()[:16]


def count_sentences(text: str) -> int:
    """Approximate sentence count via terminal punctuation."""
    import re
    return max(1, len(re.findall(r"[.!?]+", text)))


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    val = input(f"{label}{suffix}: ").strip()
    return val or default


def main() -> int:
    p = argparse.ArgumentParser(description="Log one outreach decision under Tier 1 protocol.")
    p.add_argument("--recipient", help="Recipient identifier (linkedin handle, email, name slug)")
    p.add_argument("--role", help="Recipient role: founder / operator / recruiter / other")
    p.add_argument("--channel", help="Channel: email / linkedin / other")
    p.add_argument("--non-interactive", action="store_true", help="Skip prompts if all args provided")
    args = p.parse_args()

    print("=== sales-instrument Tier 1 — outreach decision logger ===\n")

    recipient = args.recipient or prompt("Recipient identifier (linkedin handle, email, or name slug)")
    if not recipient:
        print("ERROR: recipient_id required", file=sys.stderr)
        return 1

    condition = assign(recipient)
    recipient_hash = hash_recipient(recipient)
    outreach_id = next_outreach_id()

    print(f"\n  Recipient hash:  {recipient_hash}")
    print(f"  Outreach ID:     {outreach_id}")
    print(f"  ASSIGNED CONDITION: {condition}\n")

    print("Template-structure rules for this condition:")
    print("─" * 70)
    print(CONDITION_REMINDERS[condition])
    print("─" * 70)
    print()
    print("INCLUSION CHECK (PROTOCOL §3.5):")
    print("  • Recipient is cold (no interaction in last 6 months)?       Y / N")
    print("  • You'd have sent outreach regardless of the study?            Y / N")
    print("  • Outreach is for recruiting / network / sales-adjacent?       Y / N")
    print("  • No pre-formed strong opinion which arm would fit?            Y / N")
    print()
    if not args.non_interactive:
        proceed = prompt("All four 'Y'? Proceed? (y/n)", "y")
        if proceed.lower() not in ("y", "yes"):
            print("Skipped. No row written. The randomization assignment is preserved deterministically;")
            print("if you ever message this recipient cold under this study, you'll get the same condition.")
            return 0

    print("\nWrite the opener — FIRST TWO SENTENCES ONLY (the assigned-condition manipulation).")
    print("Subsequent sentences are your normal style. They are NOT logged.")
    print("Multi-line allowed. End with a single line containing only '.'")
    print()
    lines = []
    while True:
        line = input()
        if line.strip() == ".":
            break
        lines.append(line)
    opener = "\n".join(lines).strip()

    if count_sentences(opener) < 2:
        print(f"WARNING: only {count_sentences(opener)} sentence(s) detected in opener.")
        if not args.non_interactive:
            confirm = prompt("Continue anyway? (y/n)", "n")
            if confirm.lower() not in ("y", "yes"):
                return 0

    role = args.role or prompt("Recipient role (founder / operator / recruiter / other)", "other")
    channel = args.channel or prompt("Channel (email / linkedin / other)", "email")
    notes = prompt("Notes (optional)", "")

    sent_timestamp = datetime.datetime.now().isoformat()

    ensure_tracking_csv()
    with TRACKING_PATH.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writerow({
            "outreach_id": outreach_id,
            "recipient_id_hash": recipient_hash,
            "recipient_role": role,
            "channel": channel,
            "condition": condition,
            "opener_text_first_two_sentences": opener,
            "sent_timestamp": sent_timestamp,
            "reply_received": "",
            "reply_substantive": "",
            "reply_timestamp": "",
            "meeting_proposed": "",
            "meeting_set": "",
            "notes": notes,
        })

    print(f"\n✓ Logged outreach {outreach_id} under condition {condition}.")
    print(f"  Tracking file: {TRACKING_PATH}")
    print(f"  Check back in 14 days: python3 scripts/check_in.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
