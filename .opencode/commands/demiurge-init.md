---
description: Create a Demiurge workspace outside the checkout so learner data stays out of git
---

Run `python3 skills/demiurge-init/scripts/init_workspace.py --repo . --target ~/Demiurge`.

Ask for a different target only when the learner wants one. When the learner has not named a path, use the `question` tool: `~/Demiurge` (Recommended) first, then a custom path the learner types. Replacing an existing `opencode.jsonc` is a second yes/no popup, shown only after the target is settled — pass `--force` only on an explicit replace, and never choose a target inside the repository.

Report the printed path and tell them to start OpenCode from that directory, so `learners/`, `courses/`, and media live there instead of in this checkout.

Popup format: `skills/learning-orchestrator/references/asking-the-learner.md`.
