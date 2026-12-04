"""Search must find remembered content across lessons and evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/learner-tracking/scripts"))

from search_records import search  # noqa: E402


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name) / "learners"
        lesson = self.root / "alex/courses/demo/lessons/l01.json"
        lesson.parent.mkdir(parents=True)
        lesson.write_text(json.dumps({
            "title": "Eigenvalues and stability",
            "blocks": [{"text": "An eigenvalue tells you how a direction stretches."}],
        }))
        (self.root / "alex/courses/demo/lessons/l02.json").write_text(
            json.dumps({"title": "Slope", "blocks": [{"text": "A tangent touches once."}]}))

    def tearDown(self):
        self.tempdir.cleanup()

    def test_finds_term_in_lesson(self):
        hits = search(self.root, "alex", ["eigenvalue"])
        self.assertEqual([hit["file"] for hit in hits], ["courses/demo/lessons/l01.json"])
        self.assertIn("stretches", hits[0]["excerpt"])

    def test_unknown_term_returns_nothing(self):
        self.assertEqual(search(self.root, "alex", ["entropy"]), [])

    def test_cli_prints_matches(self):
        result = subprocess.run([sys.executable,
                                 str(ROOT / "skills/learner-tracking/scripts/search_records.py"),
                                 "eigenvalue", "--root", str(self.root), "--learner", "alex"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("l01.json", result.stdout)


if __name__ == "__main__":
    unittest.main()
