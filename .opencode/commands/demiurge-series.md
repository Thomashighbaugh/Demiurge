---
description: Build a multi-course series for a broad topic — decompose it, ask its shape, then write it whole
---

Read `skills/learning-orchestrator/SKILL.md`, then use `skills/course-design/SKILL.md` and `skills/course-design/references/series-contract.md`.

Order matters. The tree comes before any question, because every option and every `(Recommended)` mark is drawn from it.

1. **Decompose first, ask nothing yet.** Build the semantic tree for the topic (`skills/semantic-tree/SKILL.md`), check it against two published self-led curricula (`skills/course-design/references/curriculum-recon.md`), and normalise it to `learners/<learner>/series/<series-id>.semantic-tree.md`. Count its top-level branches.
2. **Ask the shape in one `question` call**, each option's description saying what the tree implies (for example "8 branches: 3 aspect courses, each merging 2–3 branches"):
   - Courses in the series (overview included): 2–4, 5–7, 8–10, more. Recommend the range that holds branch count + 1.
   - Depth: `survey`, `working`, `mastery`.
   - Chapters per course: 3–4, 5–6, 7–8, more. For the overview, recommend the range that holds the branch count.
   - Lessons per chapter: 1–2, 3–4, 5–6, more.
   Never ask for a duration.
3. **The chosen counts are binding.** Record `course_count`; plan exactly `course_count − 1` aspects. With fewer aspects than branches, merge branches into an aspect (`"branches": [...]`); with more, split a branch across aspects. Every top-level branch lands in an aspect.
4. **Write the series overview** `learners/<learner>/series/<series-id>.md` (the map of the field, the courses, and how to choose), then `series.json`, and validate both against the tree:
   `python3 skills/course-design/scripts/series.py validate <series.json> --semantic-tree <series-id>.semantic-tree.md`
5. **Design and enroll the overview course** with `"series": {"id": "<series-id>", "role": "overview"}` at exactly the chosen chapter and lesson counts, then build every lesson; `lesson_inventory.py` must report all topics published.
6. **After the overview is completed**, read `series.py available` and offer the aspects with the `question` tool, one option each with the aspect's goal as its description. Design the chosen aspect with `"role": "aspect"` and build all of its lessons.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

Topic:

$ARGUMENTS
