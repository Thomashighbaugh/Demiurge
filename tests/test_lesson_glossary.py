"""Every ready lesson identifies its keywords and ends with a review glossary."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/course-design/scripts"))
sys.path.insert(0, str(ROOT / "skills/course-viewer/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from lesson_contract import validate_lesson  # noqa: E402
from tests.test_lesson_contract import valid_lesson, valid_v2_course  # noqa: E402
from course_contract import validate_course  # noqa: E402
import render_viewer  # noqa: E402


def plan():
    return validate_course(valid_v2_course())


def glossary(*terms):
    return [{"term": term, "definition": f"The meaning of {term.lower()} in this lesson."}
            for term in terms]


class GlossaryContractTests(unittest.TestCase):
    def test_ready_lesson_requires_a_glossary(self):
        lesson = valid_lesson(plan())
        del lesson["glossary"]
        with self.assertRaisesRegex(ValueError, "glossary of at least three"):
            validate_lesson(lesson, plan())

    def test_two_terms_are_not_enough_for_a_ready_lesson(self):
        lesson = valid_lesson(plan())
        lesson["glossary"] = glossary("Slope", "Local change")
        with self.assertRaisesRegex(ValueError, "at least three"):
            validate_lesson(lesson, plan())

    def test_term_must_appear_in_the_lesson(self):
        lesson = valid_lesson(plan())
        lesson["glossary"] = glossary("Slope", "Local change", "Eigenvalue")
        with self.assertRaisesRegex(ValueError, "does not appear"):
            validate_lesson(lesson, plan())

    def test_duplicate_terms_are_rejected(self):
        lesson = valid_lesson(plan())
        lesson["glossary"] = glossary("Slope", "sl", "Local change", "Change")
        lesson["glossary"][1]["term"] = "SLOPE"
        with self.assertRaisesRegex(ValueError, "duplicate glossary term"):
            validate_lesson(lesson, plan())

    def test_definition_is_required(self):
        lesson = valid_lesson(plan())
        lesson["glossary"] = glossary("Slope", "Local change", "Change")
        lesson["glossary"][0]["definition"] = "   "
        with self.assertRaisesRegex(ValueError, "needs a definition"):
            validate_lesson(lesson, plan())

    def test_draft_lesson_may_omit_the_glossary(self):
        lesson = valid_lesson(plan())
        lesson["publication"] = "draft"
        del lesson["glossary"]
        validate_lesson(lesson, plan())


class GlossaryRenderTests(unittest.TestCase):
    def test_lesson_ends_with_a_review_glossary(self):
        lesson = valid_lesson(plan())
        html = render_viewer.render_lesson(lesson, 1, 1, None, None, {}, [], Path("/tmp"), {},
                                           "gradient-descent")
        self.assertIn('class="lesson-review"', html)
        self.assertIn("<h4>Review</h4>", html)
        self.assertIn("Slope", html)
        self.assertIn("Local change", html)
        self.assertLess(html.index('class="lesson-review"'), html.index("</section>"))

    def test_a_lesson_without_a_glossary_renders_no_keyword_list(self):
        lesson = valid_lesson(plan())
        lesson["glossary"] = []
        html = render_viewer.render_lesson(lesson, 1, 1, None, None, {}, [], Path("/tmp"), {},
                                           "gradient-descent")
        self.assertNotIn('class="glossary"', html)
        # The review still offers the lesson's notes.
        self.assertIn('class="notes-download"', html)


if __name__ == "__main__":
    unittest.main()
