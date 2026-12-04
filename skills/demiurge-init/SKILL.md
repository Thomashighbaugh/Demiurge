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

It also creates `learners/` and `courses/`, writes a `.gitignore` that excludes them, and links `skills/`, `teachers/`, and `AGENTS.md` back to the checkout so the commands' relative paths resolve. The workspace config inherits the checkout's `mcp.servers` (Khan Academy, Excalidraw, Pinepaper) and its permission and watcher rules; without that, diagram skills would fall back to hand-authored SVG. No version control is created: an inherited `.git` from a copied checkout is removed, and `--git` initialises an empty repository for the learner. It refuses to overwrite an existing `opencode.jsonc` without `--force`, and refuses a target inside the checkout, because that recreates the problem it solves.

For the full environment (Python, ffmpeg, Node, Chrome, `opencode2`), run `nix develop` in the workspace; its `flake.nix` delegates to the checkout's devShell, and an interactive shell hands back to your login shell. Without Nix, install `python3` and `ffmpeg` yourself.

If the workspace opens without the `/demiurge-*` commands, run `opencode2 reload` (or `opencode2 service restart`). A background service that started before the workspace existed can hold the location it first resolved, so it never reads the workspace's `.opencode/commands`.

Then start OpenCode from the target:

```bash
cd ~/Demiurge
opencode
```

Learner folders, courses, artifacts, and media live under the target and stay out of the checkout's git tree. `--print` shows the configuration without writing it.
