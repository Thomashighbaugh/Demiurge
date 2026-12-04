"""Status output must name the learner and the next step without a course."""
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
LEARNER = ROOT / "skills/learner-tracking/scripts/learner_state.py"
STATUS = ROOT / "skills/learner-tracking/scripts/demiurge_status.py"


class StatusTests(unittest.TestCase):
    def test_empty_root_reports_no_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run([sys.executable, str(STATUS), "--root", temporary],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("No learner records", result.stderr)

    def test_single_learner_needs_no_flag(self):
        with tempfile.TemporaryDirectory() as temporary:
            init = subprocess.run([sys.executable, str(LEARNER), "--root", temporary,
                                   "init", "alex"], capture_output=True, text=True)
            self.assertEqual(init.returncode, 0, init.stderr)
            result = subprocess.run([sys.executable, str(STATUS), "--root", temporary],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("learner: alex", result.stdout)
            self.assertIn("next:", result.stdout)

    def test_json_flag_is_machine_readable(self):
        with tempfile.TemporaryDirectory() as temporary:
            subprocess.run([sys.executable, str(LEARNER), "--root", temporary,
                            "init", "alex"], check=True, capture_output=True)
            result = subprocess.run([sys.executable, str(STATUS), "--root", temporary, "--json"],
                                    capture_output=True, text=True, check=True)
            self.assertEqual(json_learner(result.stdout), "alex")


def json_learner(text):
    import json
    return json.loads(text)["learner"]


if __name__ == "__main__":
    unittest.main()
