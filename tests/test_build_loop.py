"""Building a course is a pre-approved subagent loop, not a proposal."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_lesson_inventory import workspace  # noqa: E402

SCRIPT = ROOT / "skills/lesson-design/scripts/lesson_inventory.py"
BUILDING = ("demiurge-course", "demiurge-series", "demiurge-continue", "demiurge-adjust")


class ApprovalTests(unittest.TestCase):
    def test_building_commands_preapprove_the_loop(self):
        for name in BUILDING:
            text = (ROOT / ".opencode/commands" / f"{name}.md").read_text()
            with self.subTest(command=name):
                self.assertIn("references/build-loop.md", text)
                self.assertIn("do not ask \"Shall I proceed?\"", text)
                self.assertIn("lesson-builder", text)

    def test_loop_reference_forbids_stopping_and_shrinking(self):
        text = (ROOT / "skills/lesson-design/references/build-loop.md").read_text()
        for phrase in ("not a proposal", "never a reason to stop", "--next 4", "lesson-reviewer"):
            self.assertIn(phrase, text)

    def test_builder_agent_exists_and_never_asks(self):
        text = (ROOT / ".opencode/agents/lesson-builder.md").read_text()
        self.assertIn("mode: subagent", text)
        self.assertIn("Do not ask the learner anything", text)
        self.assertIn("do not publish", text)


class NextBatchTests(unittest.TestCase):
    def test_next_returns_the_unbuilt_topics_in_plan_order(self):
        with tempfile.TemporaryDirectory() as temporary:
            ws, plan = workspace(Path(temporary))
            result = subprocess.run([sys.executable, str(SCRIPT), str(ws), "--next", "2"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            batch = json.loads(result.stdout)
            expected = [t["id"] for c in plan["chapters"] for t in c["topics"]][:2]
            self.assertEqual([row["topic_id"] for row in batch], expected)
            self.assertEqual(batch[0]["lesson_id"], expected[0] + "-1")
            self.assertEqual(batch[0]["workspace"], str(ws))


if __name__ == "__main__":
    unittest.main()
