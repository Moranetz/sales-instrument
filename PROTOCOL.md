# sales-instrument Tier 1 — Pre-Registered A/B Test of Outbound-Message Opener Structure

**Title:** Pre-registered A/B test of opener-structure variants on cold-outreach reply rate.

**Pre-registration platform:** OSF Pre-registration (link to be added after submission).

**Author:** Marion Moranetz.

**Date drafted:** 2026-05-10. **Status:** Pre-registration draft v0.1.

---

## 1. Background and motivation

Cold outbound outreach (cold emails, cold LinkedIn DMs, cold cold-calls) is the foundational sales operator skill. Reply rate is the load-bearing outcome — it dominates everything downstream (meeting-set rate, opportunity-creation rate, closed-won rate) by orders of magnitude. Industry-reported reply rates on cold outbound range from 1% (poorly targeted, generic, unpersonalized) to 15% (extremely well-targeted, hand-personalized, multi-touch).

Despite this, sales operators rarely run pre-registered A/B tests on their own outbound. The default discipline is "vibes-based" iteration — try a new opener, eyeball whether it "feels better", iterate. This produces overfitting to the operator's intuitions about the small sample of recent recipients rather than a generalizable effect.

This study pre-registers a 4-arm A/B test on the principal investigator's (PI's) own outbound outreach pipeline. The PI is currently sending cold outreach in the context of a job search (Stripe Funded Startups AE-track applications, behavioral-research-adjacent founder DMs, and conference network-building) and has a constant flow of ~30-50 outreach decisions per week.

## 2. Research questions and hypotheses

**Primary RQ:** Does opener structure (which of 4 pre-specified opener-structure types) causally affect reply rate?

**Secondary RQ:** Does opener-structure effect differ across recipient role (founder vs. operator vs. recruiter)?

**Pre-registered hypotheses (directional priors, registered as priors not predictions):**

- **H1 (directional prior).** Calibrated-question openers (Voss/MI tradition) will produce reply rates within 1-3 percentage points of social-proof openers, with neither dominating. Rationale: meta-analytic evidence on calibrated questions in MI literature (1,500+ RCTs) and on social-proof in marketing literature both support meaningful but not dramatic effects; the joint expectation is that both will outperform a generic baseline.
- **H2 (directional prior).** Concrete-CLT framing (low-construal-level, specific details) will outperform abstract framing on cold outreach because cold recipients have low priors on the sender and benefit from concrete signals over abstract claims.
- **H3 (directional prior).** Shared-enemy openers (in-group construction via shared frustration) will produce the largest effect size but with the largest variance, because they're high-risk-high-reward — they land hard when the in-group construction is accurate and fail hard when it isn't.

**Null hypothesis (default if data does not move the prior):** All four opener structures produce reply rates within ±2 percentage points of each other.

The PI commits to reporting all four reply-rate posteriors with credible intervals, regardless of whether they confirm any specific hypothesis.

## 3. Design

### 3.1 Experimental factor

**Opener structure** (4 levels, between-subjects per recipient):

- **A. Calibrated-question opener.** Opens with a calibrated question per Voss/MI's OARS framework: "How are you thinking about [X]?", "What's the [Y] question you're solving for right now?", "How does [Z] change your thinking on [W]?". The question is specific, references something the recipient has published/posted/done, and invites elaboration rather than a yes/no answer.

- **B. Social-proof opener.** Opens with a brief social-proof anchor: a third-party reference, a shared connection, a recently-published recipient win that the PI is reacting to, or a count-based proof point ("I noticed your team is one of N companies doing [X]"). Avoids "many other founders are doing Y" (generic social proof), uses recipient-specific social proof.

- **C. Concrete-CLT opener.** Opens with concrete-construal-level framing — specific, near, observable detail. "I noticed [specific recent change] at [recipient's company]" or "I've been reading your [specific output] and the [specific subsection] landed for me because [specific reason]." Avoids abstract framing ("I admire your work").

- **D. Shared-enemy opener.** Opens with an in-group construction via shared frustration with an external category: "Most behavioral-science 'best practices' are folklore until someone audits them — I noticed your work doesn't do that, which is rare." Avoids generic complaint (must be specific to a category the recipient has already signaled they reject).

### 3.2 Randomization

For each outreach decision the PI makes, the opener-structure condition is assigned by a pseudo-random number derived from a SHA-256 hash of the recipient's `(linkedin_handle | email | name)` plus a study-specific salt. This produces:

- A deterministic assignment per recipient (no manipulation of randomization mid-study).
- A balanced 25%/25%/25%/25% allocation across the 4 arms in expectation.
- A re-verifiable assignment — any reviewer can compute which arm the recipient was assigned to.

The salt and hash function are committed to git before any recipient is contacted. The randomization script is `scripts/assign_condition.py`.

### 3.3 Outcome measures

**Primary outcome:** *Reply received within 14 calendar days of initial outreach*. Binary (1/0). Operationalization: any response from the recipient via the channel used (email, LinkedIn DM, etc.) that is not an automated bounce/out-of-office. An out-of-office message followed by a substantive reply 18 days later is *not* counted; the 14-day cutoff is the primary outcome to keep follow-up procedures consistent.

**Secondary outcomes:**

- *Substantive reply received within 14 days* (Binary): reply contains > 20 words and engages with the content of the original outreach (not just "thanks").
- *Meeting set within 14 days* (Binary): reply explicitly proposes or accepts a meeting/call.
- *Time-to-first-reply* (continuous, log-transformed): hours from initial send to first non-automated reply, censored at 14 days.

### 3.4 Sample size and power

Expected baseline reply rate from prior PI experience on cold outreach: **4-7%**. Target detectable effect: **+4 percentage points** (e.g., 5% baseline → 9% best arm).

For a 4-arm pairwise comparison with two-sided α = 0.05 and 80% power:

- Approximate power calculation using a beta-binomial framework with N=80 per arm gives ~78% power to detect a 4-point lift between any two arms.
- N=100 per arm gives ~85% power.
- **Pre-registered target: N=100 per arm = 400 outreach decisions total.**

At ~30-50 outreach decisions per week, this represents 8-13 weeks of study duration. **Pre-registered study duration: 12 calendar weeks** (with hard stop at 12 weeks regardless of N).

### 3.5 Inclusion criteria for outreach decisions

A given outreach decision enters the study if and only if all of:

- The recipient is a cold contact (no prior interaction in the last 6 months).
- The PI would have sent outreach to this recipient regardless of the study (i.e., the study does not motivate sending; the study assigns the arm to send).
- The outreach is for a recruiting/network-building/sales-adjacent purpose (excludes personal-relationship messages, social-event invitations, etc.).
- The PI has not pre-formed a strong opinion about which arm would work best for this specific recipient (to avoid selection bias).
- The first message contains the assigned opener structure within the first two sentences.

### 3.6 Exclusion criteria

- Recipients in the PI's existing close network.
- Internal employees of the PI's prior employers.
- Recipients who have publicly opted out of cold outreach.
- Outreach via group/broadcast channels (Slack DMs to channels, Discord broadcasts, etc.); the study is for 1-to-1 outreach only.

## 4. Analysis plan

### 4.1 Primary analysis

Bayesian beta-binomial model per arm:

For each arm $i \in \{A, B, C, D\}$:

$$y_i \sim \text{Binomial}(n_i, \theta_i)$$
$$\theta_i \sim \text{Beta}(\alpha_0, \beta_0)$$

With **weakly-informative prior** $\alpha_0 = 1, \beta_0 = 19$, centering the prior on a 5% reply rate with prior strength equivalent to 20 observations.

For each pair $(i, j)$, the posterior on $\theta_i - \theta_j$ is computed via Monte Carlo sampling from the marginal posteriors.

**Pre-registered effect-size thresholds:**

- *Practical significance threshold*: absolute difference $|\theta_i - \theta_j| \geq 0.03$ (3 percentage points)
- *Strong evidence*: 95% credible interval on $\theta_i - \theta_j$ excludes zero AND posterior median $|\theta_i - \theta_j| \geq 0.03$
- *Suggestive*: 80% credible interval excludes zero, but 95% does not
- *Null*: 80% credible interval includes zero and posterior median $|\theta_i - \theta_j| < 0.03$

### 4.2 Secondary analyses

- *Substantive-reply outcome* — same model, secondary outcome data
- *Meeting-set outcome* — same model, secondary outcome data
- *Time-to-first-reply* — log-normal regression with condition as predictor
- *Role-moderator analysis* — pre-registered logistic regression with condition × recipient_role interaction (founder vs. operator vs. recruiter vs. other)

### 4.3 Sensitivity analyses

- Replicate primary analysis with neutral prior (Beta(1, 1)).
- Replicate with skeptical prior (Beta(1, 99)) centered on 1% reply rate.
- Replicate excluding the first 25 outreach decisions per arm (to allow PI's writing-style stabilization).

### 4.4 Stopping rules

The study runs for exactly **12 calendar weeks** from the first outreach send. No interim analyses. No data inspection between sends. The PI commits not to inspect arm-level reply rates until week 12 closes.

If a recipient never replies, the outcome remains 0 (no censoring imputation).

If the PI's outreach volume drops below 10 decisions/week for two consecutive weeks, the study pauses; the pause counts against the 12-week clock.

## 5. Pre-registered deviation log policy

This protocol is binding once committed to git and submitted to OSF. Any change after that point is logged in `PROTOCOL_DEVIATIONS.md` with:

- Date
- Section affected
- Change
- Empirical justification

The deviation log is reported in the final preprint per Open Science Framework reporting guidance.

## 6. Conflicts of interest

The PI is the same person whose outreach is being studied. This is an N=1 single-author personal A/B test, not a multi-subject experiment. The study's purpose is operator self-improvement and as a candidate-class-of-one demonstration of pre-registered self-experimentation discipline. The PI commits to reporting the results honestly regardless of which arm wins (or whether any arm wins).

## 7. Open materials

All materials are public on the GitHub repo `Moranetz/sales-instrument`:

- Pre-registered protocol: `PROTOCOL.md`
- Randomization script: `scripts/assign_condition.py`
- Outcome tracking schema: `data/outreach_tracking.csv`
- Analysis script: `scripts/analyze.py`
- Deviation log: `PROTOCOL_DEVIATIONS.md`
- Per-arm reply-rate posteriors: `results/arm_posteriors.json` (populated at week 12)

Recipient identifiers will be hashed in the public dataset to preserve recipient privacy.

## 8. Reporting

Final report is committed to the repo at week 12 plus 1 week (allowing for late replies to come in). Report structure:

- Headline reply-rate by arm (with credible intervals)
- Pairwise posterior comparisons
- Moderator analyses
- Sensitivity analyses
- Honest discussion of what surprised the PI and what didn't
- Pre-registered hypotheses outcome (confirmed/disconfirmed/inconclusive)

The final report is shared publicly on LinkedIn as the closing post of the sales-instrument Tier 1 study.
