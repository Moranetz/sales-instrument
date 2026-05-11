# sales-instrument — Tier 1

> Pre-registered A/B test of opener-structure variants on cold-outreach reply rate. The first installment of the **Closer Foundation** capability-multiplier track.

**Status:** Tier 1 pre-registered, scaffolded, and ready to execute. Data collection begins when Marion runs her next cold-outreach decision through `scripts/assign_condition.py` and logs it in `data/outreach_tracking.csv`.

---

## The premise

Sales operators rarely run pre-registered A/B tests on their own outbound. The default discipline is vibes-based iteration — try a new opener, eyeball whether it "feels better," iterate. This overfits to the operator's intuitions about a small recent-recipients sample rather than producing a generalizable effect.

This study pre-registers a 4-arm A/B test on Marion's own outbound outreach pipeline (job search + network-building + sales-adjacent outreach). N=100 per arm = 400 outreach decisions over 12 weeks.

## What it actually does

The pipeline:

1. **Pre-registered randomization** — every recipient gets deterministically assigned to one of 4 opener-structure conditions via SHA-256 hash of recipient_id + salt. Salt is committed to git before any recipient is contacted, preventing mid-study manipulation.
2. **Structured tracking** — every outreach decision logged in `data/outreach_tracking.csv` with the condition, sent timestamp, and outcome columns left blank until reply (or 14-day cutoff).
3. **Bayesian beta-binomial analysis** — when N hits 400 (or 12 weeks elapses, whichever first), `scripts/analyze.py` produces per-arm posterior reply-rate estimates with 95% credible intervals plus pairwise differences classified by pre-registered evidence tiers.

## The 4 conditions

- **A. Calibrated-question opener** — Voss/MI tradition. "How are you thinking about [X]?", "What's the [Y] question you're solving for?"
- **B. Social-proof opener** — recipient-specific social proof (shared connection, third-party reference, recipient win).
- **C. Concrete-CLT opener** — specific, near, observable detail. "I noticed [specific recent change] at [recipient's company]."
- **D. Shared-enemy opener** — in-group construction via shared frustration with an external category. High-risk-high-reward.

## How to run the study

```bash
# For each cold-outreach decision:
python3 scripts/assign_condition.py "in/<recipient-linkedin-handle>"
# Output: "A_calibrated_question" or "B_social_proof" or ...

# Write the opener in the assigned structure. Send.

# Log it in data/outreach_tracking.csv (copy from outreach_tracking_template.csv):
#   outreach_id, recipient_id_hash, recipient_role, channel, condition,
#   opener_text_first_two_sentences, sent_timestamp, ...

# Wait 14 days. Update reply_received, reply_substantive, meeting_set columns.

# After 12 weeks OR 400 decisions:
python3 scripts/analyze.py
# Output: per-arm posteriors + pairwise differences + evidence-tier classification
```

## At a glance

- Pre-registered protocol: `PROTOCOL.md`
- 4 conditions: opener-structure variants drawn from pre-registered behavioral-science traditions
- Target N: 100 per arm = 400 total decisions
- Study duration: 12 weeks (with hard stop)
- Primary outcome: reply received within 14 days
- Secondary outcomes: substantive reply, meeting set, time-to-first-reply
- Power: ~85% to detect 4-point reply-rate lift between any two arms
- Analysis: Bayesian beta-binomial with Beta(1, 19) weakly-informative prior (~5% reply-rate centered)
- Sensitivity priors: Beta(1, 1) neutral, Beta(1, 99) skeptical
- Evidence tiers: STRONG / SUGGESTIVE / PRACTICAL / NULL per pre-registered thresholds
- Stopping rule: hard stop at 12 weeks. No interim analyses. No data inspection between sends.

## What this is not

- Not a sales-training manual.
- Not an outreach-template generator.
- Not a hypothesis-confirming exercise — the PI commits to reporting all four reply-rate posteriors with credible intervals regardless of which arm wins.
- Not a multi-subject experiment — N=1 single-author personal pre-registered self-test for capability-development discipline.

## Honest limitations

- **N=1 operator.** Effects generalize to Marion's writing style, target audience, and time period. Not generalizable to all operators.
- **Two-channel mixing.** Email and LinkedIn DM are pooled at primary analysis; channel is a pre-registered moderator at secondary analysis.
- **Mid-study writing-style drift.** Operator-side improvement over 12 weeks of practice is a confound. Sensitivity analysis excludes the first 25 outreach decisions per arm.
- **Manipulation fidelity.** First-two-sentences-only constraint; the rest of the message is the operator's normal style. This is a feature (controlled manipulation) not a bug (unrealistic full-message override).

## Series

This is the first installment of the **Closer Foundation** capability-multiplier track. Sister repos:

- `closing-evidence-atlas` — pre-registered Bayesian meta-analysis of named closing techniques (the empirical foundation).
- `delta-mechanics` — Tan et al. (2016) winning-arguments replication (methodology credential).
- Future: `close-detector`, `closer-sparring`, `sales-instrument Tier 2/3`.

## License

Code: MIT. Protocol, taxonomy, and tracking schema: CC-BY-4.0. Pre-registration hash committed to git for reproducibility.
