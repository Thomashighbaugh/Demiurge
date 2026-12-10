---
description: Find where a topic was covered in this learner's lessons and evidence
---

Run `python3 skills/learner-tracking/scripts/search_records.py "$ARGUMENTS" --learner <id> --root learners`.

`$ARGUMENTS` holds the words to find. Quote the file and the excerpt, and open the file before drawing a conclusion from a single match.

Ask for the learner with the `question` tool only when more than one record exists — one option per learner folder. The search words are typed, so take them from the user rather than offering a list.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.
