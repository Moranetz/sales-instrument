# Test plan: which opener gets more replies to a cold message?

Written 10 May 2026 by Marion Moranetz. Revised 26 December 2026, before any message was sent. This plan isn't registered anywhere outside this repository, and earlier versions wrongly called it "pre-registered". The [change log](#changes) at the end says what else moved.

## 1. The question

People who send cold messages usually change an opener, look at a few replies and go with their gut. This test assigns openers at random and counts.

**Main question:** does the opener change how many people reply?

**Second question:** does the answer differ for founders, operators and investors?

My guesses, written down so I can be wrong in public:

1. Questions and social proof will land within 3 points of each other.
2. Openers about a concrete detail will beat vague ones.
3. The shared-enemy opener will have the widest spread, because it annoys people when the guess about them is wrong.

If none of that holds, I expect all four within 2 points of each other.

## 2. Who counts

A message counts if the person is a stranger I haven't spoken to in six months, I would have written to them anyway, and it's about work. Friends, former colleagues, group messages and anyone who has asked not to be contacted are out.

## 3. Design

### 3.1 The four openers

Only the first two sentences change. [protocol/opener_templates.md](protocol/opener_templates.md) has the rules for each.

| | Opener | First two sentences |
|---|---|---|
| A | Calibrated question | Something they published recently, then a how or what question |
| B | Social proof | A proof point about them, such as a named mutual connection |
| C | Concrete detail | One specific thing I noticed and why it matters |
| D | Shared enemy | A practice they have publicly rejected |

### 3.2 Random assignment

`scripts/assign_condition.py` hashes the person's ID with a fixed salt, so the same person always gets the same opener and I can't pick a favourite.

### 3.3 What gets measured

The main outcome is any human reply within 14 days. Bounces and out-of-office messages don't count.

I also record whether the reply had more than 20 words about the message itself, and whether it led to a meeting.

### 3.4 How many messages

The first round is 100 messages per opener, 400 in all, or 12 weeks, whichever comes first.

That is only enough to find a big difference. `scripts/power.py` makes up studies and scores them with the rules in 4.1:

| True reply rates | Messages per opener | Gap found |
|---|---|---|
| 5% and 9% | 100 | about 18% of the time |
| 5% and 12% | 100 | about 41% |
| 5% and 15% | 100 | about 66% |
| 5% and 9% | 650 | about 73% |

So a "no difference" result from the first round won't mean the openers work equally well. The May version of this plan said 100 per opener had about 85% power to find 5% against 9%. That was wrong.

If the first round finds nothing, the next one should compare two openers with at least 650 messages each.

### 3.5 Before each send

- The person fits section 2.
- I don't already have a strong feeling about which opener suits them.
- The first two sentences follow the assigned opener. If I'd have to make something up, I skip the person.

## 4. Analysis

### 4.1 Main analysis

Each opener's reply rate starts from Beta(1, 19), centred on 5%. For every pair, the script estimates the difference and labels it:

| Label | When |
|---|---|
| Strong evidence | The 95% interval excludes zero and the middle estimate is at least 3 points |
| Suggestive | The 80% interval excludes zero but the 95% interval doesn't |
| Null | The 80% interval includes zero and the middle estimate is under 3 points |

Anything else is printed as unclassified.

### 4.2 Other analyses

The same model runs on the longer-reply and meeting outcomes. Splitting by the person's role is planned but not built.

### 4.3 Checks

I'll repeat the main analysis from Beta(1, 1) and Beta(1, 99). Leaving out each opener's first 25 messages, while I'm still learning to write them, is planned but not built.

### 4.4 Stopping

I won't look at reply rates by opener until the round ends. Someone who hasn't replied by day 14 counts as no reply.

## 5. Changes after the first send

Once a message goes out, any change to this plan goes in a file called `PROTOCOL_DEVIATIONS.md` with the date and the reason.

## 6. What this can't tell you

I write every message and I'm the one being tested. Whatever wins is what worked for me, with those people, in those weeks.

People aren't told they're part of a test. Names and addresses never go in this repository, only a short hash. An opener or a note can still identify someone, so the tracking file stays on your computer. Take those columns out before you share it.

## 7. Reporting

The report covers all four openers, including the guesses that turned out wrong.

## Changes

**26 December 2026, before any sends:** corrected the sample-size claim, dropped the words "pre-registered", removed background figures that had no source, and swapped recruiters for investors.
