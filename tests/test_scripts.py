"""Tests for the Tier 1 scripts. Standard library only: python3 -m unittest discover tests"""

from __future__ import annotations

import contextlib
import csv
import io
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import analyze  # noqa: E402
import assign_condition  # noqa: E402
import log_outreach  # noqa: E402
import power  # noqa: E402


def diff(median, ci80, ci95):
    return {"median": median, "ci80_lower": ci80[0], "ci80_upper": ci80[1],
            "ci95_lower": ci95[0], "ci95_upper": ci95[1]}


class AssignTests(unittest.TestCase):
    def test_same_recipient_same_arm(self):
        self.assertEqual(assign_condition.assign("in/someone"), assign_condition.assign("in/someone"))

    def test_case_and_whitespace_do_not_change_the_arm(self):
        self.assertEqual(assign_condition.assign("  IN/Someone "), assign_condition.assign("in/someone"))

    def test_pinned_assignment_catches_a_changed_salt_or_hash(self):
        # Pinned from the committed salt. If this fails, every past assignment moved.
        self.assertEqual(assign_condition.assign("in/example-recipient"),
                         assign_condition.assign("in/example-recipient",
                                                 "atlas-sales-instrument-tier1-2026-05-10"))
        self.assertEqual(assign_condition.PRE_REGISTERED_SALT,
                         "atlas-sales-instrument-tier1-2026-05-10")

    def test_arms_are_roughly_balanced(self):
        counts = Counter(assign_condition.assign(f"in/person-{i}") for i in range(4000))
        self.assertEqual(set(counts), set(assign_condition.CONDITIONS))
        for arm, n in counts.items():
            self.assertTrue(900 <= n <= 1100, f"{arm} got {n} of 4000")


class EvidenceTierTests(unittest.TestCase):
    def test_strong(self):
        self.assertEqual(analyze.evidence_tier(diff(0.06, (0.03, 0.09), (0.01, 0.11))), "STRONG EVIDENCE")

    def test_suggestive(self):
        self.assertEqual(analyze.evidence_tier(diff(0.04, (0.01, 0.07), (-0.01, 0.09))), "SUGGESTIVE")

    def test_null(self):
        self.assertEqual(analyze.evidence_tier(diff(0.01, (-0.02, 0.04), (-0.04, 0.06))), "NULL")

    def test_wide_interval_with_large_median_is_not_called_null(self):
        # Protocol's NULL needs the median gap under 3 points. This one is 5.
        self.assertEqual(analyze.evidence_tier(diff(0.05, (-0.01, 0.11), (-0.04, 0.14))), "UNCLASSIFIED")

    def test_tiny_but_certain_gap_is_not_called_null(self):
        self.assertEqual(analyze.evidence_tier(diff(0.02, (0.01, 0.03), (0.005, 0.035))), "UNCLASSIFIED")


class TrackingTests(unittest.TestCase):
    def write_csv(self, rows):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
        w = csv.DictWriter(tmp, fieldnames=log_outreach.FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({**{f: "" for f in log_outreach.FIELDS}, **r})
        tmp.close()
        return Path(tmp.name)

    def test_hand_edited_yes_values_count(self):
        path = self.write_csv([
            {"condition": "A_calibrated_question", "reply_received": "Yes"},
            {"condition": "A_calibrated_question", "reply_received": "TRUE", "meeting_set": "Y"},
            {"condition": "A_calibrated_question", "reply_received": "0"},
            {"condition": "not_an_arm", "reply_received": "1"},
        ])
        counts = analyze.load_tracking(path)
        self.assertEqual(counts["A_calibrated_question"], {"n": 3, "y_reply": 2, "y_substantive": 0, "y_meeting": 1})
        self.assertEqual(sum(c["n"] for c in counts.values()), 3)

    def test_end_to_end_analysis_writes_both_csvs(self):
        rows = []
        for arm, replies in zip(assign_condition.CONDITIONS, (2, 5, 8, 12)):
            rows += [{"condition": arm, "reply_received": "1" if i < replies else "0"} for i in range(100)]
        path = self.write_csv(rows)
        with tempfile.TemporaryDirectory() as out:
            analyze.RESULTS = Path(out)
            sys.argv = ["analyze.py", "--tracking", str(path), "--n-draws", "4000"]
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(analyze.main(), 0)
            with (Path(out) / "pairwise_y_reply_weakly_informative.csv").open() as f:
                pairs = list(csv.DictReader(f))
            self.assertEqual(len(pairs), 6)
            a_vs_d = next(p for p in pairs if p["i"].startswith("A") and p["j"].startswith("D"))
            self.assertEqual(a_vs_d["tier"], "STRONG EVIDENCE")  # 2% vs 12% on n=100 each
            self.assertTrue((Path(out) / "posteriors_y_reply_weakly_informative.csv").exists())


class PowerTests(unittest.TestCase):
    def test_big_gap_is_usually_found(self):
        self.assertGreater(power.simulate(0.05, 0.25, 200, runs=60, draws=600).get("STRONG EVIDENCE", 0), 0.9)

    def test_small_gap_is_usually_missed_at_100(self):
        self.assertLess(power.simulate(0.05, 0.09, 100, runs=120, draws=600).get("STRONG EVIDENCE", 0), 0.4)


class LoggerHelperTests(unittest.TestCase):
    def test_stored_hash_is_not_the_raw_identifier(self):
        h = log_outreach.hash_recipient("in/someone")
        self.assertEqual(len(h), 16)
        self.assertNotIn("someone", h)
        self.assertEqual(h, log_outreach.hash_recipient(" IN/SOMEONE "))

    def test_sentence_count(self):
        self.assertEqual(log_outreach.count_sentences("One. Two?"), 2)
        self.assertEqual(log_outreach.count_sentences("no punctuation"), 1)


if __name__ == "__main__":
    unittest.main()
