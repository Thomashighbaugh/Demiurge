"""A series opens on a page listing every course, the first already built and linked."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("skills/course-design/scripts", "skills/learner-tracking/scripts",
            "skills/course-viewer/scripts", "tests"):
    sys.path.insert(0, str(ROOT / sub))

from learner_state import mutate  # noqa: E402
from render_series import build_page, markdown_html, static_course_href  # noqa: E402
from render_viewer import render_sidebar  # noqa: E402
from test_course_edits import living_course  # noqa: E402

SCRIPT = ROOT / "skills/course-viewer/scripts/render_series.py"
MAP = ("# Gradient methods\n\nThis series maps **optimization** from first steps onward. "
       + "word " * 120 + "\n\n- Overview course first\n- Then momentum\n")


def build(base: Path, ready=True):
    root = base / "learners"
    plan = living_course()
    mutate(root, "alex", "enroll", plan)
    workspace = root / "alex" / "courses" / plan["id"]
    workspace.mkdir(parents=True, exist_ok=True)
    if ready:
        for chapter in plan["chapters"]:
            for topic in chapter["topics"]:
                lesson_id = f"{topic['id']}-1"
                topic["lesson_ids"] = [lesson_id]
                folder = workspace / "lessons" / lesson_id
                folder.mkdir(parents=True)
                (folder / "lesson.json").write_text(
                    json.dumps({"id": lesson_id, "publication": "ready"}), encoding="utf-8")
        (workspace / "portal").mkdir(exist_ok=True)
        (workspace / "portal/index.html").write_text("<html></html>", encoding="utf-8")
    (workspace / "course.json").write_text(json.dumps(plan), encoding="utf-8")
    series_file = root / "alex" / "series" / "optimization.json"
    series_file.parent.mkdir(parents=True)
    series_file.write_text(json.dumps({
        "schema_version": 1, "id": "optimization", "title": "Gradient methods",
        "topic": "gradient methods", "depth": "working", "course_count": 2,
        "overview": {"course_id": plan["id"], "title": "Gradient descent",
                     "chapters": 1, "lessons_per_chapter": 3},
        "aspects": [{"course_id": "momentum", "title": "Momentum",
                     "branch": "Optimization", "goal": "Add momentum."}],
    }), encoding="utf-8")
    series_file.with_suffix(".md").write_text(MAP, encoding="utf-8")
    return series_file, plan


class SeriesPageTests(unittest.TestCase):
    def test_page_lists_every_course_with_the_first_linked(self):
        with tempfile.TemporaryDirectory() as temporary:
            series_file, plan = build(Path(temporary))
            _, page = build_page(series_file, static_course_href)
            self.assertIn(f'href="../../courses/{plan["id"]}/portal/index.html"', page)
            self.assertIn("Open course", page)
            self.assertIn("Momentum", page)
            self.assertIn("Opens after you finish the overview course", page)
            self.assertIn("3/3 lessons written", page)
            self.assertIn("<strong>optimization</strong>", page)
            self.assertIn("<title>Gradient methods</title>", page)

    def test_unbuilt_overview_course_blocks_the_page(self):
        with tempfile.TemporaryDirectory() as temporary:
            series_file, _ = build(Path(temporary), ready=False)
            with self.assertRaisesRegex(ValueError, "is not ready"):
                build_page(series_file, static_course_href)
            _, page = build_page(series_file, static_course_href, draft=True)
            self.assertNotIn("Open course", page)

    def test_cli_writes_the_page_beside_the_series(self):
        with tempfile.TemporaryDirectory() as temporary:
            series_file, _ = build(Path(temporary))
            result = subprocess.run([sys.executable, str(SCRIPT), str(series_file)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            out = series_file.parent / "optimization" / "index.html"
            self.assertTrue(out.is_file())
            self.assertTrue((out.parent / "assets").is_dir())

    def test_course_page_links_back_to_its_series(self):
        plan = living_course()
        plan["series"] = {"id": "optimization", "role": "overview"}
        header = render_sidebar(plan, [], plan["current"]["topic_id"])
        self.assertIn('href="../../../series/optimization/index.html"', header)
        plan.pop("series")
        self.assertNotIn("series-link", render_sidebar(plan, [], plan["current"]["topic_id"]))

    def test_markdown_lists_and_headings(self):
        html = markdown_html("## Route\n\n1. Overview\n2. Aspect\n\nPlain `code` text.")
        self.assertIn("<h3", html)
        self.assertIn("<ol><li>Overview</li>", html)
        self.assertIn('<code class="inline-code">code</code>', html)


if __name__ == "__main__":
    unittest.main()
