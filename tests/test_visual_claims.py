"""Visual claims are checked at validation, not trusted from the rendered scene."""
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))

from lesson_contract import _validate_claim  # noqa: E402


class ClaimTests(unittest.TestCase):
    def test_true_claim_passes(self):
        _validate_claim("slope", {"expr": "2*x", "at": -1, "expected": -2, "tolerance": 0.01})

    def test_wrong_claim_fails_with_the_value(self):
        with self.assertRaisesRegex(ValueError, r"2\*x = 2\.0, expected -2"):
            _validate_claim("slope", {"expr": "2*x", "at": 1, "expected": -2})

    def test_named_variables_are_allowed(self):
        _validate_claim("supply", {"expr": "a - 2", "at": {"a": 11}, "expected": 9})

    def test_code_execution_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            _validate_claim("bad", {"expr": "__import__('os').system('true')", "expected": 0})

    def test_unknown_name_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown name"):
            _validate_claim("bad", {"expr": "y + 1", "expected": 1})

    def test_claim_must_be_an_object(self):
        with self.assertRaisesRegex(ValueError, "must be an object"):
            _validate_claim("bad", "2*x=4")

    def test_missing_expected_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "expected"):
            _validate_claim("bad", {"expr": "2*x", "at": 1})


if __name__ == "__main__":
    unittest.main()
