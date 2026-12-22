---
name: lesson-design
description: "Develop the current topic into a connected lesson. Choose complementary representations, review each block, register its artifacts, and publish lesson.json."
---

# Lesson design

Build only the lesson for the current topic. The course is already
enrolled and designed by course-design. Do not rebuild the course here.

Start here after course-design has enrolled the course. If there is no enrolled
`learners/<learner>/courses/<course-id>/course.json`, stop and return
to course-design. Return there for a new concept, source, or topic boundary.
Choose media and develop explanations here; those choices alone do not require
a course revision unless the topic has a binding representation plan.

## Repair from reviewed exercises

Before authoring a follow-up lesson for “finished” or “next”, follow
[exercise review](../learner-tracking/references/exercise-review.md). Read the
current lesson, original prompts and criteria, actual attempts, and assistance;
do not rely only on a progress label. Inspect whether the explanation prepared
the exercise. Deepen or replace the block where reasoning breaks, add a distinct
worked contrast when useful, and keep the lesson's terms and flow connected.
Publish a revised draft through the normal review/ready workflow. Record source
attempts, changed blocks, diagnosis, and a fresh verification task in the lesson
review receipt. A correct retry of a disclosed answer does not verify the repair.
Return to course-design for a new prerequisite, concept, source, or topic boundary.

## 0. Read the current topic

Read these before writing anything:

1. The enrolled `course.json`: `depth`, `length`,
   `current.{chapter_id, topic_id}`, and that topic's optional `representations[]`,
   `skill_routes`, `concepts`,
   and `teacher`.
2. The subject guide through skills/subject/SKILL.md. It says what
   learners in this field must inspect.
3. [Principles-first pedagogy](references/principles-first-pedagogy.md).
   The six rules that every lesson must follow.
4. [Writing rules](references/writing-rules.md).
   Prose discipline, banned vocabulary, and the pre-flight checklist.
5. [Editor rubric](references/editor-rubric.md).
   The scored rubric the reviewer uses; know what will be checked.
6. [Developing the explanation](references/lesson-design.md).
   Read it before drafting and again when reviewing the assembled lesson.
7. [The lesson contract](references/lesson-contract.md).
   It defines lesson.json.
8. [Representation choices](references/representation-choices.md).
   Use it to choose a medium for each teaching job.
9. [The artifact manifest](../course-design/references/artifact-manifest.md).
   Only the coordinator writes it.

For a core concept or an unverified prerequisite that Khan Academy can explain
at the needed level, use [the Khan Academy skill](../khan-academy/SKILL.md)
to inspect an exact item before choosing it. A prerequisite clip should repair
one gap and lead straight back to this topic. A main-topic clip should sit
between a specific prediction and Demiurge's own explanation or changed example.
Use Khan for an important section when it fits, and reuse it only when
a later section needs that exact content. Read its [selection reference](../khan-academy/references/selection.md) to distinguish
target-topic coverage from prerequisite-only coverage. Keep diagrams, code,
derivations, simulations, and other forms where they serve the remaining
reasoning. Do not add a generic resource list or assume watching proves understanding.

`depth` and the chapter/lesson shape were agreed during course design. Use them
to decide how far to develop the reasoning and each representation. A survey needs a
carefully chosen central case; working depth needs application under changed
conditions; mastery needs closer examination of assumptions and limits.
Choose complementary forms for those jobs, including within one concept.
Duration alone neither requires more media nor limits a useful combination.

## Build the whole course, not one lesson at a time

The course was planned topic by topic, so its lessons are written the same way:
all of them, at course creation, before the learner starts. Teaching is when a
lesson is delivered, not when it is authored. Stop only when
`python3 skills/lesson-design/scripts/lesson_inventory.py <workspace>` reports
every topic published `ready`; a course handed over with one lesson of ten is
unfinished work, whatever the plan says.

Build them with the loop in [build-loop.md](references/build-loop.md). lesson-builder subagents draft lessons in parallel batches, lesson-reviewer reviews each one, you register, repair, and publish, and the loop repeats until the inventory exits 0. The command that started the build already approved this, so run it without asking.

## Research the lesson before drafting

Every lesson opens at least one source for its own topic. A lesson written from
recall is a lesson the learner cannot check.

When building in batches, delegate source reading to the source-reader
subagent: give it the topic's source URLs, the concepts, and the outcome.
It returns structured notes (problems, concepts, frameworks, worked examples,
claims with figures, contrarian points). The lesson-builder synthesises from
those notes; it does not need to read raw pages unless a source fails.

For single-lesson work or when the source-reader is unavailable:

1. Search the concept plus explain, example, from scratch, and the field's
   own term for itself; for software, the exact installed version's docs.
2. Open the section, not the landing page: inspect its explanation, notation,
   assumptions, and worked example.
3. Record it in the lesson's sources with what it does for this lesson and
   when you checked it. If nothing usable exists, record that finding and say
   what the explanation is built from instead. An unresolvable citation is
   worse than an honest gap.

Evidence rule: a claim that appears in three or more independent sources may
be stated plainly. A claim from only one source must be attributed and noted
in the lesson's sources. Nothing is written from model memory alone.

## First lesson of a course

The first lesson of a course is a breadth-first, top-down overview of the whole
subject, sized to the agreed depth and lesson budget: the field and the question the
course answers, the shape of the route, the vocabulary the later topics use, one
worked taste of the central idea, and a light check that the learner can place
the idea. Use at least two teaching forms, as every ready lesson does.

The overview is a learning objective in its own right, not a bare map: it needs
its own explanation, practice, and check. It is not a prerequisite drill, not a
narrow first technique, and not an assessment of material the learner has not
met. Develop the first specialization in the topics that follow, not inside this
lesson. The review must confirm this before publication.

## Decide each representation

Every ready lesson generates at least one useful visual artifact — a diagram, graph, simulation, or animation — chosen for the subject and the specific relation it explains. A text-only lesson is incomplete. Use Excalidraw for relationships and boundaries, JSXGraph for curves and quantitative constructions, Pinepaper for composed scenes, Manim for narrated change, or a self-contained HTML simulation when the learner must test an input. Register the artifact with its block and give it a purpose the lesson uses; a decorative picture does not satisfy this rule. Course and series pages should also carry a visual map of the route or field where the browser can show it.

Choose the block type while drafting the reasoning. Write one sentence per
block before you build it:

"The learner must inspect, change, hear, compare, derive, or
practice ___."


Give each representation a distinct teaching job. Several forms can develop
one concept: a video can demonstrate a relation, a diagram can keep its parts
inspectable, and a simulation can test a changed input. Remove repetition
that adds no new explanation, observation, or practice.

| Representation kind | Lesson block type |
| --- | --- |
| `manim` | `voice-animation` |
| `image` | `diagram` or `artifact` |
| `diagram` | `diagram` or `artifact` |
| `simulation` | `interactive-graph` or `simulation` |
| `pdf` | `artifact` |
| `text` | `explanation`, `bullets`, `equation`, `code`, `source` |
| `exercise` | `exercise` |
| `khan` | `khan-video` |
| Khan Academy article or exercise | `source` |

For a mathematical graph, follow the selection rules in representation choices
and use [JSXGraph](../jsxgraph/SKILL.md) when they fit. Declare its production
route in the lesson as with the other media skills. It uses the existing
`interactive-graph` or `simulation` blocks; the graph library does not add a
new representation kind.

When the topic has a representation plan, bind a block to the matching
entry with `representation_id` and keep its concept, purpose, kind, and
skill route. For a topic without that plan, choose the medium during lesson
design. In either case, put a Khan video in its own `khan-video` block with
a prompt tied to this lesson's concept and the next learner action. Check the
actual segment before publishing and follow it with Demiurge's own example or
exercise. If a planned representation is wrong, revise and validate
`course.json` before changing the lesson.

## 1. Write the skeleton in reasoning order

A `lesson.json` holds `id`, `course_id`, `chapter_id`, `topic_id`,
readable `title`, observable `purpose`, `concepts` from the topic, the
topic's `teacher` (or `null`), `skill_routes` carrying the topic guidance and chosen media producers,
`assumptions`, ordered `blocks`, detailed `exercises`, a `glossary` of
identified keywords, `publication`
(`draft`, `ready`, or `archived`), and real UTC timestamps.

Identify the lesson's keywords before you finish drafting. A keyword is a term
the learner must be able to use to follow the rest of the course: a technical
noun, a named method, a symbol with a specific meaning, or a distinction the
lesson depends on. List each one in `glossary` with a one-sentence definition
that a learner could apply, not a dictionary gloss. Every term must actually
appear in the lesson text, because the validator rejects a term the lesson never
uses. A ready lesson needs at least three. The viewer prints the glossary as the
review section at the end of the lesson.

Order blocks by reasoning, not by file type. A good order names the
claim, lets the learner inspect its changing parts, then asks for a
prediction. When a topic has a representation plan, use its approved
media or revise that plan. Without a plan, choose the media that teach
the current concept.

Validate the skeleton and publish it as `draft` before producing
files. The draft gives every artifact a real lesson ID:

```bash
python3 skills/course-design/scripts/validate_lesson.py lesson.json \
  --course learners/<learner>/courses/<course-id>/course.json
python3 skills/course-design/scripts/course_workspace.py publish \
  learners/<learner>/courses/<course-id> --lesson lesson.json
```

## Slides and notes

The viewer teaches a lesson's prose on a slide carousel and keeps the full
written explanation as the lesson's Markdown notes. Write `slides` in
`lesson.json`: a list of `{id, title, points, block_ids}`, one idea per slide,
at most six points, each point one line (300 characters at most). A slide may
carry an `equation`, `code`, or `caption` instead of points. `block_ids` names the
prose blocks the slide summarises. Without `slides`, the viewer makes one slide
per prose block from each paragraph's first sentence; that fallback is a
summary, so author slides for a ready lesson. Keep the prose blocks complete:
they become the notes, which the learner downloads from the Review section and
the course server saves as `lessons/<lesson-id>/notes.md`.


## 2. Brief each delegated block

For schema version 2, give every block a complete `production` brief, including
blocks the coordinator writes. The brief preserves the teaching decision.
Read [the worker packets](references/worker-brief.md) for per-kind
wording. Each brief names:

- `skill_route`: declared by the lesson. Honor the topic route when a
  binding representation specifies it.
- `brief`: one bounded job. Name the object, relation, label,
  control, or check the worker must produce.
- `must_include`: every item the worker must show.
- `continuity`: terms, symbols, colors, direction, units, names, and
  dates the worker must keep from earlier blocks.
- `acceptance_checks`: how you will check the result.
- `depends_on_block_ids`: earlier blocks needed for this block; use `[]` when none.

Carry one concrete case through related blocks. Put its exact values, source
passages, assumptions, notation, and visual meaning in `continuity`. State what
the next view adds: a diagram exposes a relation, a trace explains its order,
or a control tests a changed condition. Do not make workers invent a fresh
example to fill missing context.

Use [build_block_context.py](scripts/build_block_context.py) to compile the
assigned block and its earlier dependencies without rewriting the lesson:

```bash
python3 skills/lesson-design/scripts/build_block_context.py lesson.json \
  --course learners/<learner>/courses/<course-id>/course.json --block <block-id>
```

The packet is private production context. Attach accepted media exports when
a dependency uses them; the script cannot establish that a file was inspected.

Do not write "make it clear", "make it engaging", or "add context".
Those words test nothing.

## 3. **Run workers, then merge**

Run multi-agent execution for each file-producing block.

Delegate long explanations or worked code when they benefit from focused
production. Keep short explanations, transitions, and notation yourself.

Give each worker only its block, its course representation, the
selected subject guidance, shared continuity rules, and required
source material. Workers write to separate output paths. They return
a completed block fragment or artifact plus its registration payload.
They never edit `course.json`, `lesson.json`, or `manifest.json`.


Check every result against its acceptance checks. Reject a result
that breaks the brief or continuity. Revise a medium or block purpose here;
return to course design for a new concept, source, or binding representation.
A worker proposes a change instead of silently returning a different artifact.

Only the coordinator updates the artifact manifest. Register finished
artifacts one at a time and refresh the fingerprint between writes:

```bash
python3 skills/course-design/scripts/manage_artifact.py --learners-root learners \
  register <learner-id> <course-id> --file artifact.json
```

Review the assembled public lesson in reading order and its private exercise
contracts using [the teaching review](references/lesson-design.md#review-depth-and-flow).
For a substantial lesson, dispatch the `lesson-reviewer` subagent with the lesson
path, course id, and assembled content, and require findings as
`{location, severity, problem, fix}`. Repair its concrete findings while
preserving one connected voice; if the subagent is unavailable, do the same
review yourself and say so. Block-level acceptance alone does not complete this review.
Confirm the glossary names the lesson's real keywords, that each definition is
usable without rereading the lesson, and that no term is defined twice or left
out. A keyword the lesson relies on but the glossary omits is a review finding.

After repairs, remove any old receipt, keep the lesson as `draft`, and calculate
its authored-content fingerprint with `validate_lesson.py --design-fingerprint`.
Record the schema-2 `design_receipt` specified in the lesson contract, using
that hash and the current course fingerprint. Set the lesson to `ready`,
validate with `validate_lesson.py --for-publication`, publish it with
`course_workspace.py publish`, and re-render the course page:

```bash
python3 skills/course-viewer/scripts/render_viewer.py learners/<learner>/courses/<course-id>
```

If the learner has requested or approved viewing, give the fresh `portal/`
link with what to inspect. Otherwise return to the orchestrator's show question.
Teach directly in chat while the learner is actively
interacting. The formal lesson still captures the topic for the
portal. When evidence changes the route itself, send the change to
course-design with the reason so it lands in `revision_notes`. See
`skills/learner-tracking/SKILL.md` for the adaptive step.

Use `validate_lesson.py`, `course_workspace.py publish`,
and `manage_artifact.py register` for publication. The context compiler is an
authoring aid. The workspace,
the plan validator, and the manifest live in `skills/course-design/scripts/`;
call them by those paths.
