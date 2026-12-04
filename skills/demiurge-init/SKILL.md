---
name: demiurge-init
description: Create a Demiurge workspace outside the repository so learner data never lives in a tracked checkout.
---

# Demiurge workspace

Use this skill when the learner wants courses and progress kept somewhere other than the Demiurge checkout, or when working from a clean clone.

The checkout is tooling; the workspace is data. Create one workspace per learner machine:

```bash
python3 skills/demiurge-init/scripts/init_workspace.py --repo . --target ~/Demiurge
```

The script writes `opencode.jsonc` in the target with three entries that point back at this checkout:

- `skills`: the checkout's `skills/` directory, so all Demiurge skills are registered
- `references.demiurge`: the checkout itself, for teachers, references, and scripts
- `instructions`: the checkout's `AGENTS.md`

It also creates `learners/` and `courses/`. It refuses to overwrite an existing `opencode.jsonc` without `--force`, and refuses a target inside the checkout, because that recreates the problem it solves.

Then start OpenCode from the target:

```bash
cd ~/Demiurge
opencode
```

Learner folders, courses, artifacts, and media live under the target and stay out of the checkout's git tree. `--print` shows the configuration without writing it.
