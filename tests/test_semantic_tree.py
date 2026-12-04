"""A semantic tree must decompose a topic and prove the plan covers it."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/semantic-tree/scripts"))

from semantic_tree import (  # noqa: E402
    TreeError,
    coverage,
    normalise_label,
    parse_tree,
    render_tree,
    validate_tree,
)

SAMPLE = """- Machine_Learning
    - Supervised_Learning
        - Classification
            - Logistic_Regression
        - Regression
            - Linear_Regression
    - Unsupervised_Learning
        - Clustering
            - K-Means
    - Evaluation
        - Precision_And_Recall
"""


class ParseTests(unittest.TestCase):
    def test_parses_nested_branches(self):
        nodes = parse_tree(SAMPLE)
        self.assertEqual([n["label"] for n in nodes], ["Machine_Learning"])
        self.assertEqual([n["label"] for n in nodes[0]["children"]],
                         ["Supervised_Learning", "Unsupervised_Learning", "Evaluation"])
        self.assertEqual(nodes[0]["children"][0]["children"][0]["label"], "Classification")

    def test_spaces_become_underscores_and_first_letter_is_uppercase(self):
        self.assertEqual(normalise_label("  logistic   regression "), "Logistic_regression")

    def test_indent_must_be_four_spaces(self):
        with self.assertRaisesRegex(TreeError, "multiple of 4"):
            parse_tree("- Field\n   - Child\n")

    def test_skipped_level_is_rejected(self):
        with self.assertRaisesRegex(TreeError, "skipped a level"):
            parse_tree("- Field\n        - Grandchild\n")

    def test_depth_is_bounded(self):
        deep = "- A\n    - B\n        - Bc\n            - C\n                - D\n                    - E\n"
        with self.assertRaisesRegex(TreeError, "deeper than"):
            parse_tree(deep)

    def test_duplicate_labels_are_rejected(self):
        with self.assertRaisesRegex(TreeError, "duplicate"):
            validate_tree(parse_tree(SAMPLE + "- Machine_Learning\n"), minimum_nodes=1)

    def test_a_tiny_tree_is_not_teachable(self):
        with self.assertRaisesRegex(TreeError, "at least"):
            validate_tree(parse_tree("- A\n    - B\n"), minimum_nodes=8)

    def test_render_round_trips(self):
        nodes = validate_tree(parse_tree(SAMPLE))
        self.assertEqual(render_tree(nodes), SAMPLE)


class CoverageTests(unittest.TestCase):
    def plan(self, titles):
        return {"chapters": [{"id": t.lower().replace(" ", "-"), "title": t,
                              "topics": [{"id": "t", "subtopics": ["a", "b"]}]}
                             for t in titles]}

    def test_covered_plan_reports_no_gaps(self):
        nodes = parse_tree(SAMPLE)
        result = coverage(nodes, self.plan(["Supervised Learning", "Unsupervised Learning",
                                            "Evaluation"]))
        self.assertTrue(result["covered"])
        self.assertEqual(result["uncovered_branches"], [])

    def test_missing_branch_is_reported(self):
        nodes = parse_tree(SAMPLE)
        result = coverage(nodes, self.plan(["Supervised Learning"]))
        self.assertFalse(result["covered"])
        self.assertIn("Unsupervised_Learning", result["uncovered_branches"])

    def test_chapter_without_a_branch_is_reported(self):
        nodes = parse_tree(SAMPLE)
        result = coverage(nodes, self.plan(["Supervised Learning", "Unsupervised Learning",
                                            "Evaluation", "Poetry"]))
        self.assertIn("Poetry", result["unmatched_chapters"])


class CliTests(unittest.TestCase):
    def run_cli(self, tree_text, *extra):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "tree.md"
            path.write_text(tree_text)
            return subprocess.run(
                [sys.executable, str(ROOT / "skills/semantic-tree/scripts/semantic_tree.py"),
                 str(path), *extra],
                capture_output=True, text=True)

    def test_valid_tree_exits_zero(self):
        result = self.run_cli(SAMPLE)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("branches", result.stdout)

    def test_invalid_tree_exits_nonzero_with_reason(self):
        result = self.run_cli("- Field\n  - Child\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("indent", result.stderr)

    def test_uncovered_course_exits_three(self):
        with tempfile.TemporaryDirectory() as temporary:
            course = Path(temporary) / "course.json"
            course.write_text(json.dumps({"chapters": [
                {"id": "one", "title": "Machine Learning", "topics": []}]}))
            path = Path(temporary) / "tree.md"
            path.write_text(SAMPLE)
            result = subprocess.run(
                [sys.executable, str(ROOT / "skills/semantic-tree/scripts/semantic_tree.py"),
                 str(path), "--course", str(course)],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 3)
            self.assertIn("uncovered branch", result.stdout)


if __name__ == "__main__":
    unittest.main()
