# sales-instrument

You try a new opener on your cold emails. The old one got 5 replies out of 100 and the new one gets 9. Is it better?

You can't tell yet. If the new opener really does take you from 5% to 9%, a test with 100 emails each will show it about one time in six. With 650 each, it's about three times in four.

```bash
python3 scripts/power.py --low 0.05 --high 0.09 --n 100 650
```

Put in your own reply rates and the number of emails you can send. The script makes up 400 tests with those numbers, scores each one with the rules below, and counts how often the better opener was found. It needs Python 3.10 or newer and nothing else.

| True reply rates | Emails per opener | Gap found |
|---|---|---|
| 5% and 9% | 100 | about 17% |
| 5% and 12% | 100 | about 37% |
| 5% and 15% | 100 | about 68% |
| 5% and 9% | 650 | about 73% |

I built it after getting this wrong. My own plan for testing four openers said 100 emails each would catch the jump from 5% to 9% about 85% of the time.

## The test I planned

The rest of this project is that test. It hasn't started: no message has been sent. The plan is in [PROTOCOL.md](PROTOCOL.md), and it isn't registered anywhere outside this repository. The scripts pick an opener for each person at random, log the message, ask for the outcome after 14 days and work out the result.

### The four openers

Only the first two sentences of a message follow the assigned structure. The rest is written as usual.

| Arm | Opener | Example shape |
|---|---|---|
| A | Calibrated question | A recent thing the recipient published, then a how or what question that cannot be answered yes or no. |
| B | Social proof | A proof point specific to the recipient: a named mutual connection, a recent win of theirs. |
| C | Concrete detail | A specific, observable detail ("slide 14", "Table 3") and a connection to it. |
| D | Shared enemy | A category the recipient has publicly rejected, and their work framed as that rejection. |

### Running it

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
