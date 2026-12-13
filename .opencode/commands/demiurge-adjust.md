---
description: Change a course or series after the fact without losing evidence
---

Read `skills/course-design/SKILL.md` and `skills/course-design/references/series-contract.md`.

1. Course structure changes go through `course_edits.py` via its CLI, never by hand-editing `course.json`:
   `python3 skills/course-design/scripts/edit_course.py learners/<learner>/courses/<course-id> --action '<json>'`
   Supported actions: `rename-topic`, `add-topic`, `reorder-future-topics`, `retire-topic`, each with a `reason`. The edit bumps the revision, keeps stable IDs, and refuses to touch a topic with completed evidence.
2. The learner's shape is honored exactly. If a change alters `chapter_count` or `lessons_per_chapter`, ask for the new counts with the `question` tool (ranges per option) and re-plan every chapter to match; validation rejects a plan that does not.
3. Series changes: add or retire an aspect in `series.json`, re-validate against the tree with `series.py validate --semantic-tree semantic-tree.md`, and update `series/<id>.md` when the route changes.
4. After any change, rebuild the lessons it affects and re-run `lesson_inventory.py`; render only when it reports every topic published.

## Approval and the build loop

Running this command approves building every lesson with the lesson-builder and lesson-reviewer subagents, in a loop, until lesson_inventory.py reports every topic published. Follow skills/lesson-design/references/build-loop.md. Do not propose the pattern, do not ask "Shall I proceed?", do not stop between batches, and do not ask to continue: the learner already said to build it. The number of lessons is never a reason to stop or to shrink the course.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

Change requested:

$ARGUMENTS
