---
description: Create a Demiurge workspace outside the checkout so learner data stays out of git
---

Run `python3 skills/demiurge-init/scripts/init_workspace.py --repo . --target ~/Demiurge`.

Ask for a different target only when the learner wants one. Report the printed path and tell them to start OpenCode from that directory, so `learners/`, `courses/`, and media live there instead of in this checkout.

Do not pass `--force` unless the learner explicitly asks to replace an existing `opencode.jsonc`, and never choose a target inside the repository.
