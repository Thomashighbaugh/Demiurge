---
description: Run a short practice session on what is due for this learner
---

Run `python3 skills/learner-tracking/scripts/practice_queue.py --learner <id>` from the repository root.

Then run a bounded session with the returned exercises:

1. Ask the learner to answer the first item without help. Do not print its solution.
2. Record the attempt through the course server or `submit_attempt` when the viewer is open; otherwise record one evidence event with `learner_state.py record`.
3. Give feedback that names the step that broke, not the answer alone.
4. Move to the next item. Stop after the requested number of items or when the learner stops.

End with one sentence on what is due next and when. Never mark an item correct from a retry of a shown answer.
