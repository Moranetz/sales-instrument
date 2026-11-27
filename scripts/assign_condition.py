#!/usr/bin/env python3
"""
Deterministic-random assignment of outreach decisions to opener-structure arms.

Per PROTOCOL.md §3.2: for each recipient, compute
SHA-256(lowercased recipient_id + "|" + salt),
take the first 8 hex chars, mod 4 to assign to one of {A, B, C, D}.

Pre-registered salt: "atlas-sales-instrument-tier1-2026-05-10".
Committed to git before any recipient is contacted.

Usage:
  python3 scripts/assign_condition.py <recipient_id>

Where <recipient_id> is a stable identifier for the recipient. Recommended:
  - LinkedIn URL path (e.g., "in/marionmoranetz")
  - Email address (lowercased)
  - First-last name slug if neither of the above

The assignment is deterministic — re-running with the same recipient_id returns
the same condition. This prevents mid-study condition manipulation and lets
any reviewer verify the assignment.
"""

from __future__ import annotations

import argparse
import hashlib
import sys

# Pre-registered salt — committed to git before any recipient is contacted.
# DO NOT CHANGE THIS without logging a Deviation per PROTOCOL.md §5.
PRE_REGISTERED_SALT = "atlas-sales-instrument-tier1-2026-05-10"

CONDITIONS = ["A_calibrated_question", "B_social_proof", "C_concrete_clt", "D_shared_enemy"]


def assign(recipient_id: str, salt: str = PRE_REGISTERED_SALT) -> str:
    """Deterministically assign a recipient to one of the four conditions."""
    normalized = recipient_id.strip().lower()
    h = hashlib.sha256((normalized + "|" + salt).encode("utf-8")).hexdigest()
    bucket = int(h[:8], 16) % 4
    return CONDITIONS[bucket]


def main() -> int:
    p = argparse.ArgumentParser(description="Assign outreach recipient to opener condition.")
    p.add_argument("recipient_id", help="Stable identifier (LinkedIn handle, email, name slug)")
    p.add_argument("--salt", default=PRE_REGISTERED_SALT,
                   help="Salt (default: pre-registered). Changing this is a protocol deviation.")
    args = p.parse_args()
    condition = assign(args.recipient_id, args.salt)
    print(condition)
    return 0


if __name__ == "__main__":
    sys.exit(main())
