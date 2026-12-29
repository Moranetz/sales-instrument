# sales-instrument

<img src="docs/too-close.jpg" width="440" alt="A brass scale with 5 replies on one side and 9 on the other. The dial says TOO CLOSE TO CALL.">

<sub>5 replies from 100 emails against 9 from 100. The words on the dial are the calculator's answer.</sub>

A fair test can be too small to be worth running.

Say your usual cold email gets 5 replies from 100 and a new one would get 9. That's nearly twice as good, and a test with 100 of each would find it about one time in six. The rest of the time you'd shrug and keep the old email.

I had planned that test, with four openers and strict rules, and written that it would catch the difference 85% of the time. The rules were careful. The number of emails made them almost pointless. So the most useful thing here is the calculator I wrote after noticing: give it two reply rates and how many emails you can send, and it makes up 400 tests and counts how often the better one is found.

With 650 of each, it finds that gap about three times in four. Many founders don't have 1,300 people to email, and for them the better answer may be to pick an opener and move on. The four-opener test is still here. No email has been sent.

To try your own numbers, download this folder and open `index.html`. It also tells you whether results you already have mean anything. Nothing you type leaves your computer.

The same sum from the command line:

```bash
python3 scripts/power.py --low 0.05 --high 0.09 --n 100 650
```

The page works the odds out exactly, so its answer never changes. The script makes up tests and scores each one with the rules below. It needs Python 3.10 or newer and nothing else.

| True reply rates | Emails per opener | Gap found |
|---|---|---|
| 5% and 9% | 100 | about 18% |
| 5% and 12% | 100 | about 41% |
| 5% and 15% | 100 | about 66% |
| 5% and 9% | 650 | about 73% |

Those figures come from 4,000 made-up tests each. The command above makes 400, so its answers can move by about five points between runs. Add `--runs 4000` for a steadier one.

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

`node tests/test_calc.js` checks the page against the script. `python3 -m unittest discover tests` runs 16 tests. They check that the assignment is deterministic and balanced (4,000 synthetic IDs, each arm between 900 and 1,100), that the salt has not moved, that the tiers match §4.1, that hand-edited `Yes` and `TRUE` outcomes are counted, and that a synthetic 400-row study runs end to end and calls a 2% vs 12% split STRONG. Two more check that the sample-size script finds a big gap and misses a small one. GitHub Actions runs them on Python 3.10 and 3.12 on every push.

## Limits

One operator wrote every message, so any effect belongs to that writer, that audience and those twelve weeks. Email and LinkedIn messages are pooled in the primary analysis. The writer gets better with practice over the study. PROTOCOL.md plans two secondary analyses for these, a channel moderator and a run that drops each arm's first 25 sends; `analyze.py` does not implement either yet.

Related: [closing-evidence-atlas](https://github.com/Moranetz/closing-evidence-atlas), a search for experiments behind named closing techniques.

If you're still working out who to write to, [How nine software companies sell](https://github.com/Moranetz/gtm-teardowns) comes before this. When someone says yes, [Before you charge anyone](https://github.com/Moranetz/poseprompter-stripe-teardown) covers taking the payment.

## License

Code: MIT. Protocol, taxonomy and tracking schema: CC-BY-4.0.
