---
description: Finish what is already planned — build every missing lesson, or resume a series
---

Read `skills/learning-orchestrator/SKILL.md`. This command continues prior work; it does not start a new course.

1. For a course, run the inventory:
   `python3 skills/lesson-design/scripts/lesson_inventory.py learners/<learner>/courses/<course-id>`
   Every topic it marks `todo` gets its lesson built through the full lesson-design workflow — research, blocks, artifacts, review, publish `ready` — in plan order. Do not stop after one; the course is finished when the inventory reports all published.
2. For a series, run `series.py status <series.json>` first. If the series overview (`series/<id>.md`) is missing, write it. Then build every course the series still owes, overview first, render each, and re-render the series page with `render_series.py`.
3. Ask which learner, course, or series with the `question` tool when more than one exists.

Never re-plan what the learner already approved; a shape change goes through `/demiurge-adjust`.

## Approval and the build loop

Running this command approves building every lesson with the lesson-builder and lesson-reviewer subagents, in a loop, until lesson_inventory.py reports every topic published. Follow skills/lesson-design/references/build-loop.md. Do not propose the pattern, do not ask "Shall I proceed?", do not stop between batches, and do not ask to continue: the learner already said to build it. The number of lessons is never a reason to stop or to shrink the course.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

What to continue (optional):

$ARGUMENTS
