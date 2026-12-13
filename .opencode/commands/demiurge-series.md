---
description: Build a multi-course series for a broad topic, decompose it, ask its shape, then build every course
---

Read `skills/learning-orchestrator/SKILL.md`, then use `skills/course-design/SKILL.md` and `skills/course-design/references/series-contract.md`.

Order matters. The tree comes before any question, because every option and every `(Recommended)` mark is drawn from it.

1. **Decompose first, ask nothing yet.** Build the semantic tree for the topic (`skills/semantic-tree/SKILL.md`), check it against two published self-led curricula (`skills/course-design/references/curriculum-recon.md`), and normalise it to `learners/<learner>/series/<series-id>.semantic-tree.md`. Count its top-level branches.
2. **Ask the shape in one `question` call**, each option's description saying what the tree implies (for example "8 branches: 3 aspect courses, each merging 2-3 branches"):
   - Courses in the series (overview included): 2-4, 5-7, 8-10, more. Recommend the range that holds branch count + 1.
   - Depth: `survey`, `working`, `mastery`.
   - Chapters per course: 3-4, 5-6, 7-8, more. For the overview, recommend the range that holds the branch count.
   - Lessons per chapter: 1-2, 3-4, 5-6, more.
   Never ask for a duration.
3. **The chosen counts are binding.** Record `course_count`; plan exactly `course_count - 1` aspects. With fewer aspects than branches, merge branches into an aspect (`"branches": [...]`); with more, split a branch across aspects. Every top-level branch lands in an aspect.
4. **Write the series overview** `learners/<learner>/series/<series-id>.md` (the map of the field, the courses, and how to choose), then `series.json`, and validate both against the tree:
   `python3 skills/course-design/scripts/series.py validate <series.json> --semantic-tree <series-id>.semantic-tree.md`
5. **Design, enroll, and build every course now.** The overview with `"series": {"id": "<series-id>", "role": "overview"}`, each aspect with `"role": "aspect"`, all at exactly the chosen chapter and lesson counts. An aspect starts from the overview's planned outcomes and names them in `assumptions`. Build every lesson of every course; `lesson_inventory.py` must report all topics published for each one. Render each with `render_viewer.py`.
6. **Hand over the series page, not a course page.**
   `python3 skills/course-viewer/scripts/render_series.py learners/<learner>/series/<series-id>.json`
   Serve it with `python3 skills/course-viewer/scripts/serve_course.py learners/<learner>/courses/<overview-id> --series learners/<learner>/series/<series-id>.json` and give the learner `http://127.0.0.1:<port>/`. Every course card links to `/courses/<id>/portal/`. `render_series.py` refuses to run while any course in the series is unfinished.
7. **After the overview is completed**, ask which aspect to study next with the `question` tool (`series.py available`), one option per unfinished aspect with its goal as the description. Every aspect is already built; nothing is designed at this point.

## Approval and the build loop

Running this command approves building every lesson with the lesson-builder and lesson-reviewer subagents, in a loop, until lesson_inventory.py reports every topic published. Follow skills/lesson-design/references/build-loop.md. Do not propose the pattern, do not ask "Shall I proceed?", do not stop between batches, and do not ask to continue: the learner already said to build it. The number of lessons is never a reason to stop or to shrink the course.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

Topic:

$ARGUMENTS
