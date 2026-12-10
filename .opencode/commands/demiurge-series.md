---
description: Build a multi-course series for a broad topic, starting with an overview
---

Read `skills/learning-orchestrator/SKILL.md`, then use `skills/course-design/SKILL.md` and `skills/course-design/references/series-contract.md`.

A series is one overview course plus aspect courses the learner chooses between:

1. Decompose the topic into a semantic tree and normalise it. Its top-level branches are the aspects; each must be worth its own course at the agreed depth.
2. Write `learners/<learner>/series/<series-id>.json` with exactly one overview and one entry per aspect (`course_id`, `title`, `branch`, `goal`), then validate it against the tree:
   `python3 skills/course-design/scripts/series.py validate <series.json> --semantic-tree semantic-tree.md`
3. Design and enroll the overview course with `"series": {"id": "<series-id>", "role": "overview"}`. Do not design or enroll an aspect yet.
4. After the overview is completed, read `series.py available` and offer those aspects with the `question` tool — one option each, the aspect's goal as its description. Design the chosen aspect with `"role": "aspect"`, starting from the overview's demonstrated concepts.

Ask depth and lessons per course with the `question` tool, as `/demiurge-course` does — never a series duration: every course in the series gets the same lesson budget, and pace is the learner's. A series at survey depth still gets one overview and real aspects, not a compressed version of both.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.

Topic:

$ARGUMENTS
