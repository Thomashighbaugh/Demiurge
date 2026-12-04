"""Scheduling is derived from attempt history: repair, new, then spaced review."""
from datetime import datetime, timedelta, timezone
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/learner-tracking/scripts"))
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))

from practice_queue import INTERVALS, due_reason  # noqa: E402


def attempt(days_ago, status="correct"):
    seen = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return {"status": status, "submitted_at": seen.strftime("%Y-%m-%dT%H:%M:%SZ")}


class DueReasonTests(unittest.TestCase):
    def test_never_attempted_is_new(self):
        self.assertEqual(due_reason([], datetime.now(timezone.utc)), "new")

    def test_last_wrong_is_repair(self):
        self.assertEqual(due_reason([attempt(0, "incorrect")], datetime.now(timezone.utc)), "repair")

    def test_recent_correct_is_not_due(self):
        self.assertIsNone(due_reason([attempt(0)], datetime.now(timezone.utc)))

    def test_one_correct_returns_after_a_day(self):
        self.assertIsNone(due_reason([attempt(0.5)], datetime.now(timezone.utc)))
        self.assertEqual(due_reason([attempt(1.2)], datetime.now(timezone.utc)), "review")

    def test_interval_grows_with_correct_answers(self):
        history = [attempt(30), attempt(20), attempt(10), attempt(0)]
        self.assertIsNone(due_reason(history, datetime.now(timezone.utc)))
        older = [attempt(20), attempt(10), attempt(8)]
        self.assertEqual(due_reason(older, datetime.now(timezone.utc)), "review")
        self.assertEqual(INTERVALS[0], 1)


if __name__ == "__main__":
    unittest.main()
