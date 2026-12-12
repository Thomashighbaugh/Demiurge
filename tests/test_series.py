"""A series is one overview course plus the aspects a learner may choose between."""
import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from course_contract import validate_course  # noqa: E402
from series import (  # noqa: E402
    aspect_view, course_states, next_action, tree_branches, validate_series,
)

SCRIPT = ROOT / "skills/course-design/scripts/series.py"


def series(**overrides):
    data = {
        "schema_version": 1,
        "id": "machine-learning",
        "title": "Machine learning",
        "topic": "machine learning",
        "depth": "working",
        "overview": {"course_id": "ml-overview", "title": "Machine learning overview",
                     "chapters": 4, "lessons_per_chapter": 3},
        "aspects": [
            {"course_id": "ml-supervised", "title": "Supervised learning",
             "branch": "Supervised_Learning", "goal": "Fit and evaluate a supervised model."},
            {"course_id": "ml-unsupervised", "title": "Unsupervised learning",
             "branch": "Unsupervised_Learning"},
        ],
    }
    data.update(overrides)
    return data


class ValidateTests(unittest.TestCase):
    def test_valid_series_normalises(self):
        plan = validate_series(series())
        self.assertEqual(plan["id"], "machine-learning")
        self.assertEqual([a["course_id"] for a in plan["aspects"]],
                         ["ml-supervised", "ml-unsupervised"])

    def test_aspect_cannot_reuse_the_overview_course(self):
        data = series(aspects=[{"course_id": "ml-overview", "title": "Again",
                                "branch": "Attention"}])
        with self.assertRaisesRegex(ValueError, "Duplicate series course"):
            validate_series(data)

    def test_aspects_must_be_unique(self):
        duplicate = {"course_id": "ml-supervised", "title": "Twice", "branch": "Evaluation"}
        with self.assertRaisesRegex(ValueError, "Duplicate series course"):
            validate_series(series(aspects=[duplicate, dict(duplicate, title="Other")]))

    def test_unknown_branch_is_rejected_against_the_tree(self):
        with self.assertRaisesRegex(ValueError, "not a top-level branch"):
            validate_series(series(), branches={"Supervised_Learning"})

    def test_branch_is_required(self):
        with self.assertRaisesRegex(ValueError, "must name a semantic-tree branch"):
            validate_series(series(aspects=[{"course_id": "ml-x", "title": "X"}]))

    def test_depth_is_checked(self):
        with self.assertRaisesRegex(ValueError, "depth"):
            validate_series(series(depth="expert"))

    def test_overview_shape_is_chapters_and_lessons(self):
        plan = validate_series(series())
        self.assertEqual(plan["overview"]["chapters"], 4)
        self.assertEqual(plan["overview"]["lessons_per_chapter"], 3)
        for field in ("chapters", "lessons_per_chapter"):
            for bad in (None, 0, "six weeks"):
                data = series()
                data["overview"][field] = bad
                with self.subTest(field=field, value=bad):
                    with self.assertRaisesRegex(ValueError, f"overview.{field}"):
                        validate_series(data)

    def test_tree_branches_reads_only_top_level_labels(self):
        with tempfile.TemporaryDirectory() as temporary:
            tree = Path(temporary) / "semantic-tree.md"
            tree.write_text(
                "- Machine_Learning\n    - Supervised_Learning\n        - Classification\n"
                "- Evaluation\n    - Metrics\n",
                encoding="utf-8",
            )
            self.assertEqual(tree_branches(tree), {"Machine_Learning", "Evaluation"})

    def test_cli_validates_a_written_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "series.json"
            path.write_text(json.dumps(series()), encoding="utf-8")
            (Path(temporary) / "series.md").write_text("word " * 130, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), "validate", str(path)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("overview + 2 aspect(s)", result.stdout)

    def test_a_series_opens_with_its_overview(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "series.json"
            path.write_text(json.dumps(series()), encoding="utf-8")
            missing = subprocess.run([sys.executable, str(SCRIPT), "validate", str(path)],
                                     capture_output=True, text=True)
            self.assertEqual(missing.returncode, 1)
            self.assertIn("series overview", missing.stderr)

            thin = Path(temporary) / "series.md"
            thin.write_text("Too short.", encoding="utf-8")
            short = subprocess.run([sys.executable, str(SCRIPT), "validate", str(path)],
                                   capture_output=True, text=True)
            self.assertEqual(short.returncode, 1)
            self.assertIn("at least", short.stderr)

            thin.write_text("word " * 130, encoding="utf-8")
            ok = subprocess.run([sys.executable, str(SCRIPT), "validate", str(path)],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("series overview:", ok.stdout)

    def test_overview_check_can_be_skipped_while_editing(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "series.json"
            path.write_text(json.dumps(series()), encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), "validate", str(path),
                                     "--no-overview"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


class RouteTests(unittest.TestCase):
    def test_no_enrollment_starts_with_the_overview(self):
        action = next_action(validate_series(series()), {})
        self.assertEqual(action["kind"], "start-overview")
        self.assertEqual(action["course_id"], "ml-overview")

    def test_aspects_stay_unavailable_while_the_overview_runs(self):
        plan = validate_series(series())
        enrollments = {"ml-overview": {"status": "active"}}
        self.assertEqual(next_action(plan, enrollments)["kind"], "continue-overview")
        self.assertFalse(any(row["available"] for row in aspect_view(plan, enrollments)))

    def test_completing_the_overview_offers_the_aspects(self):
        plan = validate_series(series())
        enrollments = {"ml-overview": {"status": "completed"}}
        action = next_action(plan, enrollments)
        self.assertEqual(action["kind"], "choose-aspect")
        self.assertEqual([o["course_id"] for o in action["options"]],
                         ["ml-supervised", "ml-unsupervised"])

    def test_started_aspect_drops_out_of_the_menu(self):
        plan = validate_series(series())
        enrollments = {"ml-overview": {"status": "completed"},
                       "ml-supervised": {"status": "active"}}
        action = next_action(plan, enrollments)
        self.assertEqual(action["kind"], "choose-aspect")
        self.assertEqual([o["course_id"] for o in action["options"]], ["ml-unsupervised"])

    def test_all_aspects_done_completes_the_series(self):
        plan = validate_series(series())
        enrollments = {"ml-overview": {"status": "completed"},
                       "ml-supervised": {"status": "completed"},
                       "ml-unsupervised": {"status": "completed"}}
        self.assertEqual(next_action(plan, enrollments)["kind"], "series-complete")

    def test_states_are_derived_from_enrollment_only(self):
        plan = validate_series(series())
        states = course_states(plan, {"ml-overview": {"status": "completed"}})
        self.assertEqual(states, {"ml-overview": "completed",
                                  "ml-supervised": "not-enrolled",
                                  "ml-unsupervised": "not-enrolled"})


class CourseBlockTests(unittest.TestCase):
    def course(self):
        # A known-good v2 route, so this test only exercises the series block.
        from test_course_edits import living_course
        plan = living_course()
        plan["series"] = {"id": "optimization", "role": "overview"}
        return plan

    def test_series_block_is_accepted(self):
        plan = self.course()
        plan.update(chapter_count=1, lessons_per_chapter=3)
        self.assertEqual(validate_course(plan)["id"], "gradient-descent")

    def test_series_course_must_record_a_source(self):
        plan = self.course()
        plan.update(chapter_count=1, lessons_per_chapter=3)
        plan["sources"] = {}
        with self.assertRaisesRegex(ValueError, "at least one source"):
            validate_course(plan)

    def test_series_course_must_state_its_shape(self):
        plan = self.course()
        with self.assertRaisesRegex(ValueError, "chapter_count and lessons_per_chapter"):
            validate_course(plan)

    def test_role_must_be_overview_or_aspect(self):
        plan = self.course()
        plan["series"] = {"id": "optimization", "role": "sequel"}
        with self.assertRaisesRegex(ValueError, "series.role"):
            validate_course(plan)

    def test_shape_must_match_the_plan(self):
        plan = self.course()
        plan.pop("series")  # keep the course out of a series
        plan.update(chapter_count=1, lessons_per_chapter=3)
        self.assertEqual(validate_course(plan)["chapter_count"], 1)
        plan["lessons_per_chapter"] = 2
        with self.assertRaisesRegex(ValueError, "plans 3 topic"):
            validate_course(plan)
        plan["lessons_per_chapter"] = 3
        plan["chapter_count"] = 2
        with self.assertRaisesRegex(ValueError, "chapter_count must equal"):
            validate_course(plan)

    def test_series_id_must_be_a_slug(self):
        plan = self.course()
        plan["series"] = {"id": "Optimization", "role": "overview"}
        with self.assertRaisesRegex(ValueError, "lowercase slug"):
            validate_course(plan)


class StatusTests(unittest.TestCase):
    def test_status_reads_enrollment_state_and_names_the_next_aspect(self):
        from test_course_edits import living_course
        from learner_state import mutate
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "learners"
            mutate(root, "alex", "enroll", living_course())
            series_file = root / "alex" / "series" / "optimization.json"
            series_file.parent.mkdir(parents=True)
            series_file.write_text(json.dumps(series(
                id="optimization", topic="gradient methods",
                overview={"course_id": "gradient-descent", "title": "Gradient descent",
                          "chapters": 1, "lessons_per_chapter": 3},
                aspects=[{"course_id": "momentum", "title": "Momentum",
                          "branch": "Optimization", "goal": "Add momentum."}],
            )), encoding="utf-8")

            def status():
                return subprocess.run(
                    [sys.executable, str(SCRIPT), "status", str(series_file),
                     "--root", str(root), "--learner", "alex"],
                    capture_output=True, text=True,
                )

            result = status()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("overview shape: 1 chapters x 3 lesson(s) per chapter", result.stdout)
            self.assertIn("overview: gradient-descent  [active]", result.stdout)
            self.assertIn("next: continue overview", result.stdout)
            self.assertNotIn("available", result.stdout)

            # Completing the overview opens the aspect menu.
            mutate(root, "alex", "complete-course", "gradient-descent")
            result = status()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[not-enrolled available]", result.stdout)
            self.assertIn("next: choose an aspect — Momentum", result.stdout)

            available = subprocess.run(
                [sys.executable, str(SCRIPT), "available", str(series_file),
                 "--root", str(root), "--learner", "alex"],
                capture_output=True, text=True,
            )
            self.assertEqual(available.returncode, 0, available.stderr)
            rows = json.loads(available.stdout)
            self.assertEqual([row["course_id"] for row in rows], ["momentum"])
            self.assertEqual(rows[0]["goal"], "Add momentum.")


if __name__ == "__main__":
    unittest.main()
