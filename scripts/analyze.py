#!/usr/bin/env python3
"""
Bayesian beta-binomial analysis of the sales-instrument Tier 1 outreach data.

Implements PROTOCOL.md §4.1:
  For each arm i:
    y_i ~ Binomial(n_i, theta_i)
    theta_i ~ Beta(alpha_0=1, beta_0=19)    # weakly-informative, ~5% prior

For each pair (i, j):
  Sample theta_i, theta_j from their conjugate posteriors,
  Compute theta_i - theta_j,
  Report posterior median + 80/95% credible intervals + P(theta_i > theta_j).

Pure stdlib Python 3.9+. No numpy/scipy dependency.

Usage:
  python3 scripts/analyze.py
  python3 scripts/analyze.py --tracking data/outreach_tracking.csv
  python3 scripts/analyze.py --prior-alpha 1 --prior-beta 99      # skeptical
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_TRACKING = REPO / "data" / "outreach_tracking.csv"
RESULTS = REPO / "results"

random.seed(20260510)

CONDITIONS = ["A_calibrated_question", "B_social_proof", "C_concrete_clt", "D_shared_enemy"]
PRIORS = {
    "weakly_informative": (1, 19),  # PROTOCOL §4.1 primary
    "neutral": (1, 1),               # PROTOCOL §4.3 sensitivity
    "skeptical": (1, 99),            # PROTOCOL §4.3 sensitivity
}


def beta_sample(alpha: float, beta: float) -> float:
    """Sample from Beta(alpha, beta) using two Gamma samples."""
    x = random.gammavariate(alpha, 1.0)
    y = random.gammavariate(beta, 1.0)
    return x / (x + y) if (x + y) > 0 else 0.0


def percentile(values: list[float], p: float) -> float:
    if not values:
        return float("nan")
    s = sorted(values)
    idx = int(round(p * (len(s) - 1)))
    return s[max(0, min(idx, len(s) - 1))]


def is_yes(value: str | None) -> bool:
    """True for 1/yes/true/y in any case, so a hand-edited 'Yes' still counts."""
    return (value or "").strip().lower() in ("1", "yes", "true", "y")


def load_tracking(path: Path) -> dict[str, dict[str, int]]:
    """Return per-arm counts: {condition: {"n": int, "y_reply": int, "y_substantive": int, "y_meeting": int}}"""
    counts = {c: {"n": 0, "y_reply": 0, "y_substantive": 0, "y_meeting": 0} for c in CONDITIONS}
    if not path.exists():
        return counts
    waiting = 0
    with path.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cond = (row.get("condition") or "").strip()
            if cond not in counts:
                continue
            if not (row.get("reply_received") or "").strip():
                waiting += 1  # no answer recorded yet, which is not the same as no reply
                continue
            counts[cond]["n"] += 1
            if is_yes(row.get("reply_received")):
                counts[cond]["y_reply"] += 1
            if is_yes(row.get("reply_substantive")):
                counts[cond]["y_substantive"] += 1
            if is_yes(row.get("meeting_set")):
                counts[cond]["y_meeting"] += 1
    if waiting:
        print(f"{waiting} message{'' if waiting == 1 else 's'} left out: no outcome recorded yet.", file=sys.stderr)
    return counts


def posterior_summary(y: int, n: int, alpha_0: int, beta_0: int,
                       n_draws: int = 50_000) -> dict:
    """Posterior summary for theta under Beta-Binomial conjugacy."""
    alpha_post = alpha_0 + y
    beta_post = beta_0 + (n - y)
    draws = sorted(beta_sample(alpha_post, beta_post) for _ in range(n_draws))
    return {
        "n": n,
        "y": y,
        "alpha_post": alpha_post,
        "beta_post": beta_post,
        "median": percentile(draws, 0.5),
        "mean": (alpha_post / (alpha_post + beta_post)),
        "ci80_lower": percentile(draws, 0.1),
        "ci80_upper": percentile(draws, 0.9),
        "ci95_lower": percentile(draws, 0.025),
        "ci95_upper": percentile(draws, 0.975),
        "draws": draws,  # kept for pairwise diff computation
    }


def pairwise_diff(post_i: dict, post_j: dict, label_i: str, label_j: str) -> dict:
    """Posterior of theta_i - theta_j."""
    di, dj = post_i["draws"], post_j["draws"]
    n = min(len(di), len(dj))
    # Shuffle to break correlation from the sorted samples
    random.shuffle(di)
    random.shuffle(dj)
    diffs = sorted([di[k] - dj[k] for k in range(n)])
    p_i_gt_j = sum(1 for d in diffs if d > 0) / n
    p_practical = sum(1 for d in diffs if abs(d) >= 0.03) / n
    return {
        "i": label_i,
        "j": label_j,
        "median": percentile(diffs, 0.5),
        "ci80_lower": percentile(diffs, 0.1),
        "ci80_upper": percentile(diffs, 0.9),
        "ci95_lower": percentile(diffs, 0.025),
        "ci95_upper": percentile(diffs, 0.975),
        "p_i_gt_j": p_i_gt_j,
        "p_practical_diff": p_practical,
    }


def evidence_tier(diff: dict) -> str:
    """Apply the PROTOCOL.md section 4.1 evidence tiers.

    The protocol defines three tiers. Two outcomes fall outside all three and are
    reported as UNCLASSIFIED rather than folded into NULL:
      - the 95% interval excludes zero but the median gap is under 3 points;
      - the 80% interval includes zero but the median gap is 3 points or more.
    """
    ci95_excludes_zero = diff["ci95_lower"] > 0 or diff["ci95_upper"] < 0
    ci80_excludes_zero = diff["ci80_lower"] > 0 or diff["ci80_upper"] < 0
    practical = abs(diff["median"]) >= 0.03
    if ci95_excludes_zero and practical:
        return "STRONG EVIDENCE"
    if ci80_excludes_zero and not ci95_excludes_zero:
        return "SUGGESTIVE"
    if not ci80_excludes_zero and not practical:
        return "NULL"
    return "UNCLASSIFIED"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--tracking", default=str(DEFAULT_TRACKING))
    p.add_argument("--prior", default="weakly_informative", choices=list(PRIORS.keys()))
    p.add_argument("--outcome", default="y_reply",
                   choices=["y_reply", "y_substantive", "y_meeting"])
    p.add_argument("--n-draws", type=int, default=50_000)
    args = p.parse_args()

    alpha_0, beta_0 = PRIORS[args.prior]
    tracking_path = Path(args.tracking)
    if tracking_path != DEFAULT_TRACKING and not tracking_path.is_file():
        p.error(f"there is no file at {tracking_path}")
    counts = load_tracking(tracking_path)
    total_n = sum(c["n"] for c in counts.values())

    print(f"=== sales-instrument Tier 1 — Bayesian Beta-Binomial Analysis ===")
    print(f"Tracking file: {tracking_path}")
    print(f"Prior:         Beta({alpha_0}, {beta_0}) [{args.prior}]")
    print(f"Outcome:       {args.outcome}")
    print(f"Total N:       {total_n}")
    if total_n == 0:
        print("\nNo outreach decisions recorded yet. Study has not started.")
        return 0
    print()

    posteriors = {}
    for cond in CONDITIONS:
        c = counts[cond]
        n, y = c["n"], c[args.outcome]
        if n == 0:
            print(f"  {cond:30s}: n=0 — skip")
            continue
        post = posterior_summary(y, n, alpha_0, beta_0, n_draws=args.n_draws)
        posteriors[cond] = post
        print(f"  {cond:30s}: n={n:3d} y={y:3d} "
              f"theta_median={post['median']:.4f} "
              f"95%CrI=[{post['ci95_lower']:.4f}, {post['ci95_upper']:.4f}]")

    print()
    print("=== Pairwise differences ===")
    print(f"{'comparison':>50s}  {'median':>10s}  {'95% CrI':>22s}  {'P(i>j)':>8s}  {'tier':>20s}")
    pair_results = []
    conds = list(posteriors.keys())
    for i in range(len(conds)):
        for j in range(i + 1, len(conds)):
            ci, cj = conds[i], conds[j]
            diff = pairwise_diff(posteriors[ci], posteriors[cj], ci, cj)
            tier = evidence_tier(diff)
            pair_results.append({**diff, "tier": tier})
            print(f"  {ci[:20]:>20s} - {cj[:20]:>20s}  "
                  f"{diff['median']:+.4f}  "
                  f"[{diff['ci95_lower']:+.4f}, {diff['ci95_upper']:+.4f}]  "
                  f"{diff['p_i_gt_j']:.3f}  {tier:>20s}")

    # Write results
    RESULTS.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS / f"posteriors_{args.outcome}_{args.prior}.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["condition", "n", "y", "median", "mean", "ci80_lower",
                    "ci80_upper", "ci95_lower", "ci95_upper"])
        for cond, post in posteriors.items():
            w.writerow([cond, post["n"], post["y"], post["median"], post["mean"],
                        post["ci80_lower"], post["ci80_upper"],
                        post["ci95_lower"], post["ci95_upper"]])

    diff_path = RESULTS / f"pairwise_{args.outcome}_{args.prior}.csv"
    with diff_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["i", "j", "median", "ci80_lower", "ci80_upper",
                    "ci95_lower", "ci95_upper", "p_i_gt_j", "p_practical_diff", "tier"])
        for d in pair_results:
            w.writerow([d["i"], d["j"], d["median"], d["ci80_lower"], d["ci80_upper"],
                        d["ci95_lower"], d["ci95_upper"], d["p_i_gt_j"],
                        d["p_practical_diff"], d["tier"]])

    print()
    print(f"Posterior CSVs written to {out_path} and {diff_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
