---
description: Design, enroll, and start a multi-session Demiurge course
---

Read `skills/learning-orchestrator/SKILL.md`, then use `skills/course-design/SKILL.md` to establish depth and the course shape, write the route, and enroll it.

Decompose the goal into a semantic tree first (`skills/semantic-tree/SKILL.md`) and ask nothing before it exists: the branch count decides which range is `(Recommended)`, and each option's description says what it would cover or merge. A bounded local goal needs no tree.

Then ask only for what the learner has not already given, with the `question` tool, never in prose:

1. Depth — `survey` (central ideas and connections), `working` (apply independently), `mastery` (justify methods and limits). Put `(Recommended)` on the one that fits the request.
2. Chapters per course — the options are ranges: 3–4, 5–6, 7–8, more.
3. Lessons per chapter — the options are ranges: 1–2, 3–4, 5–6, more.

Never ask for a duration; learners move at different paces. Record the concrete counts the learner picks inside those ranges as `chapter_count` and `lessons_per_chapter`, then plan exactly that many chapters with exactly that many topics each. The counts are binding: with fewer chapters than branches, merge branches into named chapters; never trim the count to fit. Do not build the first lesson until the course is enrolled.

When the topic is too large for one route and its branches can be studied in different orders, build a series instead: `skills/course-design/references/series-contract.md`. Write and validate the series, then design, enroll, and build every course in it at once.

## Approval and the build loop

Running this command approves building every lesson with the lesson-builder and lesson-reviewer subagents, in a loop, until lesson_inventory.py reports every topic published. Follow skills/lesson-design/references/build-loop.md. Do not propose the pattern, do not ask "Shall I proceed?", do not stop between batches, and do not ask to continue: the learner already said to build it. The number of lessons is never a reason to stop or to shrink the course.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

Goal and constraints:

$ARGUMENTS
