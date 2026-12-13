"""Lesson prose is taught as an endless slide carousel; the full text is downloadable notes."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))
sys.path.insert(0, str(ROOT / "skills/course-viewer/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from course_contract import validate_course  # noqa: E402
from lesson_contract import public_lesson, validate_lesson  # noqa: E402
from lesson_notes import derived_slides, lesson_slides, notes_markdown, write_notes  # noqa: E402
from tests.test_lesson_contract import valid_lesson, valid_v2_course  # noqa: E402
import render_viewer  # noqa: E402

BACKTICK = chr(96)


def plan():
    return validate_course(valid_v2_course())


def draft_with_slides(slides):
    lesson = valid_lesson(plan())
    lesson["publication"] = "draft"
    lesson.pop("design_receipt", None)
    lesson["slides"] = slides
    return lesson


class SlideTests(unittest.TestCase):
    def test_one_derived_slide_per_prose_block(self):
        lesson = valid_lesson(plan())
        prose = [b for b in lesson["blocks"] if b["type"] in ("explanation", "bullets", "equation", "code")]
        self.assertEqual(len(derived_slides(lesson)), len(prose))

    def test_carousel_has_wraparound_controls_and_a_jump_menu(self):
        lesson = valid_lesson(plan())
        lesson["slides"] = [{"id": "a", "title": "First", "points": ["One."]},
                            {"id": "b", "title": "Second", "points": ["Two."]}]
        html = render_viewer.render_slides(lesson_slides(lesson))
        self.assertIn('class="slide-prev"', html)
        self.assertIn('class="slide-next"', html)
        self.assertIn('<option value="1">02 \u00b7 Second</option>', html)
        self.assertIn("1 / 2", html)
        self.assertEqual(html.count(" hidden>"), 1)  # only the first slide shows

    def test_prose_blocks_leave_the_body_for_the_slides(self):
        lesson = valid_lesson(plan())
        html = render_viewer.render_lesson(lesson, 1, 1, None, None, {}, {}, Path("/tmp"), {},
                                           "gradient-descent")
        self.assertIn("data-slides", html)
        self.assertLess(html.index("data-slides"), html.index('class="lesson-review"'))

    def test_authored_slides_are_validated_and_public(self):
        good = draft_with_slides([{"id": "s1", "title": "Slope", "points": ["Slope predicts local change."],
                                   "block_ids": ["intro"]}])
        validate_lesson(good, plan())
        self.assertEqual(public_lesson(good)["slides"][0]["title"], "Slope")
        for bad, message in [
            ([{"id": "s1", "title": "Long", "points": ["x" * 301]}], "not a paragraph"),
            ([{"id": "s1", "title": "Ref", "points": ["ok"], "block_ids": ["nope"]}], "block_ids"),
            ([{"id": "s1", "title": "Empty"}], "needs points"),
            ([{"id": "s1", "title": "A", "points": ["a"]}, {"id": "s1", "title": "B", "points": ["b"]}],
             "duplicate slide id"),
        ]:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    validate_lesson(draft_with_slides(bad), plan())


class NotesTests(unittest.TestCase):
    def test_notes_hold_the_full_prose_and_keywords(self):
        lesson = valid_lesson(plan())
        text = notes_markdown(lesson)
        self.assertTrue(text.startswith("# "))
        for block in lesson["blocks"]:
            if block["type"] == "explanation":
                self.assertIn(block["text"].strip(), text)
        self.assertIn("## Keywords", text)

    def test_code_fence_outgrows_backticks_in_the_code(self):
        lesson = {"id": "x", "title": "X", "blocks": [
            {"id": "c", "type": "code", "purpose": "Show it", "code": "s = '" + BACKTICK * 3 + "'"}]}
        text = notes_markdown(lesson)
        self.assertIn(BACKTICK * 4 + "\ns = '", text)

    def test_notes_are_written_beside_the_lesson(self):
        lesson = valid_lesson(plan())
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / "lessons" / lesson["id"]
            folder.mkdir(parents=True)
            path, markdown = write_notes(temporary, lesson)
            self.assertEqual(path, folder / "notes.md")
            self.assertEqual(path.read_text(encoding="utf-8"), markdown)
            self.assertFalse((folder / ".notes.md.tmp").exists())

    def test_missing_lesson_folder_is_refused(self):
        lesson = valid_lesson(plan())
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "lesson folder is missing"):
                write_notes(temporary, lesson)

    def test_review_offers_the_notes_download(self):
        lesson = valid_lesson(plan())
        html = render_viewer.render_lesson(lesson, 1, 1, None, None, {}, {}, Path("/tmp"), {},
                                           "gradient-descent")
        review = html[html.index('class="lesson-review"'):]
        self.assertIn(f'data-lesson-id="{lesson["id"]}"', review)
        self.assertIn('template class="lesson-notes-src"', review)


if __name__ == "__main__":
    unittest.main()
