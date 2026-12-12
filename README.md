<p align="center">
  <img src="assets/logo.svg" alt="Demiurge" width="560">
</p>

<p align="center">
  <strong>Turn your coding agent into a teacher that builds a course around you.</strong>
</p>

<p align="center">
  <a href="https://opencode.ai">OpenCode</a>
  &nbsp;·&nbsp;
  <a href="AGENTS.md">Agent instructions</a>
  &nbsp;·&nbsp;
  <a href="LICENSE">MIT license</a>
</p>

<p align="center">
  A renamed continuation of <a href="https://github.com/madhvantyagi/Gnos">GNOS</a>, the original teaching harness.
</p>

<p align="center"><strong>Install into a directory you own</strong> — needs <code>git</code> and <code>python3</code></p>

```sh
curl -fsSL https://raw.githubusercontent.com/Thomashighbaugh/Demiurge/main/skills/demiurge-init/scripts/install.sh | bash -s -- ~/Demiurge
```

That clones the harness under `~/.local/share/demiurge` and creates `~/Demiurge` as your workspace. Then `cd ~/Demiurge && opencode`.

## Host support

Demiurge is written for **OpenCode V2** and expects to run in a specific project directory — a checkout, or a workspace created by the installer. Its slash commands are OpenCode project commands, its configuration is `opencode.jsonc` (`skills`, `mcp.servers`, `permissions`), and its skills live in `skills/`.

Other coding-agent harnesses can likely use the same material, because everything below the harness layer is plain files: skills, teachers, references, and Python scripts. Give your agent a link and a prompt:

```text
Read https://github.com/Thomashighbaugh/Demiurge and use its AGENTS.md and
skills/learning-orchestrator/SKILL.md to teach me <topic>. Keep courses and
progress in this directory.
```

What you give up without OpenCode: the `/demiurge-*` commands, automatic skill discovery, and the `mcp.servers` configuration. Set up MCP servers and entry points in whatever form your host uses.

## What is Demiurge?

Demiurge is a teaching harness made of skills, scripts, and visual tools. Tell it what you want to learn. For a course, it asks how deep you want to go and how much time you have, uses course materials such as university syllabi, textbooks, and documentation to plan a route, then builds the first lesson. Subagents make its lesson blocks; Demiurge reviews and joins them before asking if you want to see the course.

As you work, Demiurge records what you tried, where your reasoning broke, and what you could do independently. It uses that evidence to adjust upcoming lessons and exercises. The course grows with you.

## Study your course in a browser

Just ask Demiurge to show your course in the browser. It routes the request to the `course-viewer` skill, which renders the curriculum and current lesson as a study page. Open a topic to read its lesson, work through exercises, and follow its sources and learning materials.

## Why does learning with AI still feel hard?

Frontier models know a great deal, but a good answer is only one part of teaching. Learning a large subject also takes a coherent route, a diagnosis of mistakes, and a way to make abstract ideas visible. Demiurge gives a coding agent that structure.

| The problem | What Demiurge does |
| --- | --- |
| **The voice feels generic** | Subject-specific teachers use `SOUL.md` files to guide their explanations and judgment. This builds on my earlier [SOUL.md project](https://github.com/madhvantyagi/SOUL.md). |
| **Lessons lose the thread** | A living course plan and learner records keep topics, prior attempts, and the next step together across sessions. |
| **A correct answer gets mistaken for understanding** | Learner tracking distinguishes seeing an explanation, solving with help, and solving independently; the next exercise responds to the evidence. |
| **Everything becomes text** | Demiurge can choose diagrams, images, simulations, narrated animations, or PDF handouts when that format helps explain the idea. Visual tools and media dependencies vary by environment. |

## Get started

Start with Git, Python 3, and [OpenCode](https://opencode.ai) installed.

The slash commands exist only inside a Demiurge checkout or an installed workspace, never globally.

### Install into a workspace

```sh
curl -fsSL https://raw.githubusercontent.com/Thomashighbaugh/Demiurge/main/skills/demiurge-init/scripts/install.sh \
  | bash -s -- ~/Demiurge-workspace
cd ~/Demiurge-workspace
opencode
```

The script clones Demiurge under `~/.local/share/demiurge/repo`, writes an `opencode.jsonc` that points at that clone, and copies the commands and agents into the workspace. It also links `skills/`, `teachers/`, and `AGENTS.md` back to the clone, so the commands' relative paths work, and writes a `.gitignore` that keeps learner data out of version control. The workspace config inherits the harness `mcp.servers` (Khan Academy, Excalidraw, Pinepaper) plus its permission and watcher rules, so diagrams work without extra setup. Courses and learner records stay in the workspace; the checkout stays clean.

For the full environment (Python, ffmpeg, Node, Chrome), run `cd ~/Demiurge && nix develop`. The workspace's `flake.nix` delegates to the harness's devShell, so no path argument is needed. Without Nix, install `python3` and `ffmpeg` yourself.

No version control is created for the workspace. If you installed into a copy of the checkout, the inherited `.git` is removed; run `git init` in the workspace to keep your own history, or pass `--git` to the installer to do it for you. Pass `--force` to rewrite an existing config.

The installer reloads OpenCode when `opencode2` is on `PATH`. If a background service started before the workspace existed, it can keep the location it first resolved; `opencode2 reload` (or `opencode2 service restart`) makes it discover `~/Demiurge` and its `.opencode/commands`.

### Or use the checkout directly

Clone Demiurge once and use this folder as your learning workspace:

```sh
git clone https://github.com/Thomashighbaugh/Demiurge.git
cd Demiurge
opencode
```

Run `opencode` from the repository root. `opencode.jsonc` registers `skills/` as a skill source and configures the diagram servers, and its relative skill path resolves from the working directory.

For the full environment — Chrome, ffmpeg, Node, Playwright, and `opencode2` — enter the pinned shell. An interactive shell hands back to your login shell when it opens:

```sh
nix develop
python3 -m unittest discover -s tests
```

Then ask:

```text
/demiurge-teach recursion, starting from where I get lost
```

Eleven commands cover the harness:

| Command | Does |
| --- | --- |
| `/demiurge-teach <request>` | Routes through the orchestrator and teaches |
| `/demiurge-course <goal>` | Designs and enrolls a course of several lessons |
| `/demiurge-adjust <change>` | Revises an enrolled course or series without losing evidence |
| `/demiurge-continue [what]` | Builds the lessons a course still owes, or resumes a series |
| `/demiurge-series <topic>` | Splits a broad topic into an overview plus aspect courses |
| `/demiurge-study` | Renders the enrolled course in the browser |
| `/demiurge-harness <request>` | Changes Demiurge itself, then runs both checks |
| `/demiurge-status` | Shows courses, evidence count, and the next step |
| `/demiurge-search <words>` | Finds where a topic was covered |
| `/demiurge-practice` | Runs a short session on what is due |
| `/demiurge-init` | Creates a workspace outside the checkout |

Every command puts its choices in OpenCode's multiple-choice popup (`question` tool): depth, chapters per course, lessons per chapter, which learner, practice size, and whether to open the page. The recommended option comes first, each option says what it does, and any value a menu cannot enumerate stays typed. Teaching checks are not popups — the learner answers those in chat.

The lesson page supports `/` to search, `j`/`k` to move between lessons, `?` for help, and a handout download.

**Visual tools:** `opencode.jsonc` connects Khan Academy, Excalidraw, and Pinepaper under `mcp.servers`; run `/mcps` to inspect their status. Pinepaper needs Node.js/npm; image generation uses your agent's available tools, while PDF and video lessons need their own dependencies.

For a broad topic, a **series** starts with one overview course and then lets the learner choose an aspect (supervised learning, evaluation, ...) as its own course; each aspect is designed only when picked. For a course, share your goal, starting point, depth, and how many chapters with how many lessons each — scope is counted in chapters and lessons, not weeks, because pace varies. Demiurge first decomposes the subject into a semantic tree so the route covers the field rather than one corner of it, then builds the first lesson. To study the result, run `/demiurge-study`.

## Lessons are the unit, not weeks

Demiurge counts a course in chapters and lessons: how many chapters, and how
many lessons in each. A lesson is one unit of the subject — a
distinction, a method, a mechanism — developed until you can use it. That is the
only thing the plan commits to. Whether you take one lesson a night for a month
or work through six in a weekend is yours to decide, because you know your
attention, your schedule, and how you retain things better than a syllabus
does. The harness does not guess at your pace and does not pretend a calendar
estimate means anything.

That is why a course is sized as "six lessons" and not "six weeks". A duration
promises something the material cannot verify, and it invites the worst
tradeoff in teaching: thinning the explanation to hit the date.

This is not a condensed tour. `depth` (`survey`, `working`, `mastery`) decides
how far each lesson goes into justification and limits; the lesson count decides
how many units the course covers. Neither is allowed to shrink the reasoning to
look efficient. The goal is self-led study that holds up on its own — not a
faster, emptier version of a course you would have sat through somewhere else.

Demiurge is plain files, so another agent that reads `AGENTS.md` and can run local commands can still use it, but the supported setup is OpenCode.

## Feedback

If something taught you well, or broke on the way, [open an issue](https://github.com/Thomashighbaugh/Demiurge/issues) with what happened. The failures are the useful part: a lesson that missed, a check that passed something wrong, a subject route that went nowhere.
