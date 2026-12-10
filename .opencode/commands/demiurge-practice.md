---
description: Run a short practice session on what is due for this learner
---

Run `python3 skills/learner-tracking/scripts/practice_queue.py --learner <id>` from the repository root.

Then run a bounded session with the returned exercises:

1. Ask how many items with the `question` tool — 3, 5, 10, or "until I stop" — unless the learner already said. More than one learner record means a learner popup first.
2. Ask the learner to answer the first item without help. Do not print its solution.
3. Record the attempt through the course server or `submit_attempt` when the viewer is open; otherwise record one evidence event with `learner_state.py record`.
4. Give feedback that names the step that broke, not the answer alone.
5. Move to the next item. Stop after the requested number of items or when the learner stops.

End with one sentence on what is due next and when. Never mark an item correct from a retry of a shown answer.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.
