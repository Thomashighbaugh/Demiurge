"""A course is delivered whole: the inventory names every topic without a ready lesson."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/lesson-design/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from lesson_inventory import inventory  # noqa: E402
from test_course_edits import living_course  # noqa: E402

SCRIPT = ROOT / "skills/lesson-design/scripts/lesson_inventory.py"


def workspace(base: Path, plan=None):
    ws = base / "learners/alex/courses/test-course"
    ws.mkdir(parents=True)
    plan = plan or living_course()
    (ws / "course.json").write_text(json.dumps(plan), encoding="utf-8")
    (ws / "lessons").mkdir()
    return ws, plan


class InventoryTests(unittest.TestCase):
    def test_every_topic_is_reported_when_no_lesson_exists(self):
        with tempfile.TemporaryDirectory() as temporary:
            ws, plan = workspace(Path(temporary))
            result = inventory(ws)
            self.assertEqual(len(result["topics"]), 3)
            self.assertTrue(all(not row["complete"] for row in result["topics"]))
            self.assertTrue(all(row["lessons"] == [] for row in result["topics"]))

    def test_a_ready_lesson_completes_its_topic(self):
        with tempfile.TemporaryDirectory() as temporary:
            ws, plan = workspace(Path(temporary))
            plan["chapters"][0]["topics"][0]["lesson_ids"] = ["local-change-1"]
            (ws / "course.json").write_text(json.dumps(plan), encoding="utf-8")
            lesson_dir = ws / "lessons/local-change-1"
            lesson_dir.mkdir()
            (lesson_dir / "lesson.json").write_text(json.dumps(
                {"id": "local-change-1", "publication": "ready"}), encoding="utf-8")
            result = inventory(ws)
            done = [row for row in result["topics"] if row["complete"]]
            self.assertEqual([row["topic_id"] for row in done], ["local-change"])

    def test_cli_fails_while_any_topic_lacks_a_ready_lesson(self):
        with tempfile.TemporaryDirectory() as temporary:
            ws, _ = workspace(Path(temporary))
            result = subprocess.run([sys.executable, str(SCRIPT), str(ws)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("next: build 3 lesson(s)", result.stdout)
            allowed = subprocess.run([sys.executable, str(SCRIPT), str(ws), "--allow-gaps"],
                                     capture_output=True, text=True)
            self.assertEqual(allowed.returncode, 0, allowed.stderr)


if __name__ == "__main__":
    unittest.main()
