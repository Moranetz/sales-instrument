# sales-instrument, Tier 1

A planned A/B test of four opener structures on cold-outreach reply rate, using one person's own outbound messages. The plan was written before any sends, but it is not registered anywhere outside this repository. The protocol is in [PROTOCOL.md](PROTOCOL.md). The scripts here assign each recipient to an arm, log the send, collect the outcome after 14 days, and analyse the result.

The study has not started. `data/outreach_tracking.csv` does not exist until the first send is logged, and `analyze.py` says so when run.

## The four arms

Only the first two sentences of a message follow the assigned structure. The rest is written as usual.

| Arm | Opener | Example shape |
|---|---|---|
| A | Calibrated question | A recent thing the recipient published, then a how or what question that cannot be answered yes or no. |
| B | Social proof | A proof point specific to the recipient: a named mutual connection, a recent win of theirs. |
| C | Concrete detail | A specific, observable detail ("slide 14", "Table 3") and a connection to it. |
| D | Shared enemy | A category the recipient has publicly rejected, and their work framed as that rejection. |

## Run it

Python 3.10 or newer, standard library only.

```bash
# One command per send: assigns the arm, shows its rules, records the opener.
python3 scripts/log_outreach.py

# Fourteen days later: asks for each overdue row's outcome and writes it back.
python3 scripts/check_in.py

# After 400 sends or 12 weeks, whichever comes first.
python3 scripts/analyze.py
python3 scripts/analyze.py --prior skeptical --outcome y_meeting
```

`scripts/assign_condition.py <recipient_id>` prints the arm on its own. The arm comes from SHA-256 of the lowercased ID joined to a salt that was committed before any send, so the same recipient always lands in the same arm and the assignment can be checked by anyone with the ID. The tracking file stores a 16-character hash of the ID, never the ID.

## How many messages you need

`power.py` makes up studies with the reply rates you give it and scores them with this project's own rules. You can use it for your own cold emails.

```bash
python3 scripts/power.py --low 0.05 --high 0.09 --n 100 650
```

With 100 messages per opener, a real jump from 5% to 9% replies is found about one time in six. With 650 it's about three times in four. The first round here is 100 per opener, so it can only find a big difference.

## Analysis

Each arm's reply rate gets a Beta-Binomial posterior. The primary prior is Beta(1, 19), centred near 5%. Beta(1, 1) and Beta(1, 99) are the sensitivity priors. Every pair of arms gets a posterior on the difference, reported as one of the tiers in PROTOCOL §4.1:

- STRONG EVIDENCE: the 95% interval excludes zero and the median gap is at least 3 points.
- SUGGESTIVE: the 80% interval excludes zero and the 95% interval does not.
- NULL: the 80% interval includes zero and the median gap is under 3 points.

Two outcomes fit none of these. A gap that is certain but under 3 points, or one of 3 points or more with an 80% interval that still crosses zero, prints as UNCLASSIFIED. Earlier versions printed both as NULL.

Results are written to `results/posteriors_<outcome>_<prior>.csv` and `results/pairwise_<outcome>_<prior>.csv`.

## Verification

`python3 -m unittest discover tests` runs 15 tests. They check that the assignment is deterministic and balanced (4,000 synthetic IDs, each arm between 900 and 1,100), that the salt has not moved, that the tiers match §4.1, that hand-edited `Yes` and `TRUE` outcomes are counted, and that a synthetic 400-row study runs end to end and calls a 2% vs 12% split STRONG. Two more check that the sample-size script finds a big gap and misses a small one. GitHub Actions runs them on Python 3.10 and 3.12 on every push.

## Limits

One operator wrote every message, so any effect belongs to that writer, that audience and those twelve weeks. Email and LinkedIn messages are pooled in the primary analysis. The writer gets better with practice over the study. PROTOCOL.md plans two secondary analyses for these, a channel moderator and a run that drops each arm's first 25 sends; `analyze.py` does not implement either yet.

Related: [closing-evidence-atlas](https://github.com/Moranetz/closing-evidence-atlas), a search for experiments behind named closing techniques.

## License

Code: MIT. Protocol, taxonomy and tracking schema: CC-BY-4.0.
