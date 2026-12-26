#!/usr/bin/env python3
"""
How many messages do you need before you can tell two openers apart?

Makes up replies for two openers with the reply rates you give, scores them with
the same rules as analyze.py, and repeats. The STRONG EVIDENCE share is the chance
that a real gap of that size would be found.

  python3 scripts/power.py --low 0.05 --high 0.09 --n 100
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402


def replies(n: int, rate: float) -> int:
    return sum(random.random() < rate for _ in range(n))


def simulate(low: float, high: float, n: int, runs: int = 400, draws: int = 1500) -> dict[str, float]:
    """Share of made-up studies that land in each evidence tier."""
    a0, b0 = analyze.PRIORS["weakly_informative"]
    tiers: Counter[str] = Counter()
    for _ in range(runs):
        i = analyze.posterior_summary(replies(n, high), n, a0, b0, n_draws=draws)
        j = analyze.posterior_summary(replies(n, low), n, a0, b0, n_draws=draws)
        diff = analyze.pairwise_diff(i, j, "high", "low")
        tier = analyze.evidence_tier(diff)
        if tier == "STRONG EVIDENCE" and diff["median"] < 0:
            tier = "STRONG, WRONG WAY"
        tiers[tier] += 1
    return {t: c / runs for t, c in tiers.most_common()}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--low", type=float, default=0.05, help="reply rate of the weaker opener")
    p.add_argument("--high", type=float, default=0.09, help="reply rate of the stronger opener")
    p.add_argument("--n", type=int, nargs="+", default=[100, 400, 650], help="messages per opener")
    p.add_argument("--runs", type=int, default=400)
    args = p.parse_args()
    if not (0 <= args.low <= 1 and 0 <= args.high <= 1) or min(args.n) < 1 or args.runs < 1:
        p.error("rates must be between 0 and 1, and --n and --runs at least 1")
    print(f"True reply rates: {args.low:.0%} and {args.high:.0%}. {args.runs} made-up studies each.\n")
    for n in args.n:
        shares = simulate(args.low, args.high, n, args.runs)
        print(f"{n} messages per opener: found the gap {shares.get('STRONG EVIDENCE', 0):.0%} of the time")
        for tier, share in shares.items():
            print(f"    {tier:20s} {share:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
