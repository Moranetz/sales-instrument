"""Stopping partway keeps what was answered, and an unanswered message isn't counted as a no."""
import csv
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIELDS = ["outreach_id", "condition", "channel", "recipient_role", "sent_timestamp", "opener_text_first_two_sentences",
          "reply_received", "reply_substantive", "meeting_proposed", "meeting_set", "reply_timestamp", "notes"]


class CheckIn(unittest.TestCase):
    def test_stopping_keeps_earlier_answers(self):
        check_in, analyze = load("check_in"), load("analyze")
        arm = sorted(analyze.CONDITIONS)[0]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "outreach_tracking.csv"
            with path.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                w.writeheader()
                for i in (1, 2):
                    w.writerow({"outreach_id": f"o{i}", "condition": arm, "sent_timestamp": "2026-01-01T09:00:00"})
            answers = iter(["y", "y", "n", "n", "", ""])

            def answer(_):
                try:
                    return next(answers)
                except StopIteration:
                    raise KeyboardInterrupt

            with mock.patch.object(check_in, "TRACKING_PATH", path), mock.patch("builtins.input", answer), \
                    mock.patch("sys.argv", ["check_in.py"]), redirect_stdout(io.StringIO()):
                with self.assertRaises(KeyboardInterrupt):
                    check_in.main()
            rows = list(csv.DictReader(path.open()))
            self.assertEqual([r["reply_received"] for r in rows], ["1", ""])
            with redirect_stderr(io.StringIO()) as said:
                counts = analyze.load_tracking(path)
            self.assertEqual((counts[arm]["n"], counts[arm]["y_reply"]), (1, 1))
            self.assertIn("1 message left out", said.getvalue())


    def test_a_file_saved_by_a_spreadsheet_still_opens(self):
        check_in, analyze = load("check_in"), load("analyze")
        arm = sorted(analyze.CONDITIONS)[0]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "outreach_tracking.csv"
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                w.writeheader()
                w.writerow({"outreach_id": "o1", "condition": arm, "sent_timestamp": "2026-01-01T09:00:00"})
            with mock.patch.object(check_in, "TRACKING_PATH", path), mock.patch("builtins.input", lambda _: "n"), \
                    mock.patch("sys.argv", ["check_in.py"]), redirect_stdout(io.StringIO()):
                self.assertEqual(check_in.main(), 0)
            self.assertEqual(analyze.load_tracking(path)[arm]["n"], 1)


if __name__ == "__main__":
    unittest.main()
