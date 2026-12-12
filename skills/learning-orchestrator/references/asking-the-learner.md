# Asking the learner

A decision goes in a popup, not in prose. The host has a `question` tool that
renders a multiple-choice card with an option list and a free-text escape. Use
it whenever the turn needs the learner to pick something. Prose questions such
as "Which depth do you want?" or a numbered list of choices in the message body
are the failure this rule exists to prevent.

## How to call it

- One call per decision. `questions` takes a list, so batch independent
  decisions into one call instead of several round trips.
- 2–4 options. Put the recommended one first and label it `(Recommended)`.
- Give every option a `description` that says what it does, in one line.
- `header` is a short label ("Depth", "Learner", "Open page").
- Set `multiple: true` only when several answers can hold at once.
- Keep the free-text escape for values a menu cannot enumerate: a path, a name,
  a topic. Offer the common values as options and let the rest be typed.

## Decisions that always use it

| Decision | Options |
|---|---|
| Courses in a series | 2–4, 5–7, 8–10, more — overview included, a count |
| Depth | `survey`, `working`, `mastery` — descriptions from course-design |
| Chapters per course | 3–4, 5–6, 7–8, more — a count, never weeks or terms |
| Lessons per chapter | 1–2, 3–4, 5–6, more — a count |
| Which learner | one option per saved learner record |
| Which course | one option per enrolled course |
| Practice size | 3, 5, 10, until I stop |
| Open the course page now | yes / no |
| Replace an existing `opencode.jsonc` | replace / keep / pick another path |
| Two plausible explanations of the learner's error | one option per reading |

## Decompose before asking about scope

Course count, chapters, and lessons are asked after the semantic tree exists.
The `(Recommended)` option and each option's description come from the tree:
how many top-level branches there are, and what each range would merge or
split. A menu asked before the decomposition guesses.

## What stays in prose

- Teaching checks. "What does this line do?", "Which step breaks?" — the learner
  answers, they do not pick from a menu. A menu answers the question for them.
- Anything the learner already answered this turn, and anything with only one
  possible value.
- A confirmation the learner just gave unprompted.

## After the popup

Take the answer as given and continue the turn. Do not restate the menu back in
prose, and do not ask a second popup question that the first answer already
settled.
