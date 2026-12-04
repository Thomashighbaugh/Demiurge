"""The rendered page must expose search, keyboard help, handout export, and a switcher."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from course_workspace import create_workspace, publish_lesson  # noqa: E402
from test_course_viewer import lesson_with_reps, plan_with_reps  # noqa: E402

RENDER = ROOT / "skills/course-viewer/scripts/render_viewer.py"


class ViewerExtrasTests(unittest.TestCase):
    def test_page_has_search_keyboard_handout_and_extras_script(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_with_reps()
            workspace = create_workspace(root, "alex", plan)
            publish_lesson(workspace, lesson_with_reps(plan))
            result = subprocess.run([sys.executable, str(RENDER), str(workspace)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            page = (workspace / "portal/index.html").read_text()
            for marker in ('id="lesson-search"', 'id="lesson-search-count"',
                           'id="handout-download"', 'id="kbd-help"',
                           "Press / to search", "section.lesson"):
                self.assertIn(marker, page)
            for command in ("/api/handout", "course-switcher", "focusLesson"):
                self.assertIn(command, page)

    def test_a_sibling_course_adds_a_switcher(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_with_reps()
            workspace = create_workspace(root, "alex", plan)
            publish_lesson(workspace, lesson_with_reps(plan))
            sibling = root / "alex/courses/another-course/portal"
            sibling.mkdir(parents=True)
            (sibling / "index.html").write_text("<html></html>")
            result = subprocess.run([sys.executable, str(RENDER), str(workspace)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            page = (workspace / "portal/index.html").read_text()
            self.assertIn('id="course-switcher"', page)
            self.assertIn('<option value="another-course">another-course</option>', page)


if __name__ == "__main__":
    unittest.main()
