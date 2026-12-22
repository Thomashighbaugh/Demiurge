---
name: course-design
description: "Design and revise a course's goal, progression, prerequisites, and sources. Record depth and lessons, validate and enroll course.json, then hand the current topic to lesson-design."
---

# Course design

Use this skill when a learning goal needs several sessions or a sequence of
prerequisites. Answer a small local question directly in chat. For a course,
design the progression from the learner's starting point to the agreed goal.
Lesson design develops each topic into a complete lesson.

## Principles-first pedagogy

Read [principles-first-pedagogy.md](../lesson-design/references/principles-first-pedagogy.md)
before planning any course. Its six rules shape the progression:

1. Problem before solution — the overview and the first topic of each
   chapter open with a concrete situation and what goes wrong without the idea.
   No solution appears until the problem is felt.
2. Principles before tools — overview and early lessons may not name a
   specific tool, vendor, product, library, or language. Record forbidden terms
   in course.json as forbidden_in_early_lessons (a list of strings).
3. Tools are a by-product — later tool lessons open with a
   principle-to-tool mapping and each one references its principle lesson.
4. A book, not a worksheet — worked step-by-step examples with intermediate
   states, at least two per principle, one with real figures. Where-it-breaks
   and the strongest counter-view.
5. Active learning — 3–5 retrieval questions plus a by-hand exercise per
   lesson. Answers never beside the question.
6. Evidence — every claim backed by opened sources; single-source claims
   attributed.

Record innovation_chapter in course.json as true, false, or "auto".
When "auto", use the subject guide's field_pace: "fast" includes a
closing chapter on open problems, "settled" excludes it. Foundational
fields do not get a speculative closing chapter.

## Establish depth and shape

Decompose the subject first (see the next section) and ask after: the tree's
branch count decides which range is `(Recommended)`, and each option says what
it would cover or merge. Then establish how deeply the learner wants to study
and the course's shape. Ask for whichever information they have not
already provided, through the host's `question` tool, following
[asking the learner](../learning-orchestrator/references/asking-the-learner.md):
depth as `survey` / `working` / `mastery`, chapters and lessons per chapter as ranges with a free-text escape. Record both in `course.json`:

- `depth`: `survey` for understanding the central ideas and connections,
  `working` for applying them independently, or `mastery` for justifying
  methods and examining their limits.
- `chapter_count` and `lessons_per_chapter`: the course's shape. Plan exactly
  that many chapters, each with exactly that many topics, because one lesson
  develops one topic; a shape the plan does not have promises a course it does
  not contain. Ask for both as counts with ranges per option (`3-4 chapters`,
  `2-3 lessons per chapter`). Never ask for weeks: learners move at different
  paces, so a duration measures nothing the plan controls.

Use these answers to choose the scope, research, and useful media. Fewer lessons
means fewer topics developed fully, not the same topics with shorter
explanations.

## Decompose the subject first

Before research, decompose the subject into a semantic tree with
[semantic-tree](../semantic-tree/SKILL.md). The tree names the territory the
subject covers and the leaves a lesson can teach; it is what stops a broad
request from becoming a course about one corner of it.

Write the tree to `semantic-tree.md`, normalise it with
`python3 skills/semantic-tree/scripts/semantic_tree.py semantic-tree.md --normalise`,
and check coverage after the plan exists with `--course course.json`. Every
top-level branch becomes a chapter or carries an explicit out-of-scope reason for
the agreed depth. Every leaf is a candidate topic; an omission nobody decided is
a coverage gap. A bounded local question needs no tree.

## Series of courses

When the topic is too large for one route and its branches can be studied in
different orders, design a **series**: one overview course, then aspect courses
the learner chooses between after the overview. Read
[series-contract.md](references/series-contract.md) before writing one.

A series has a learner-chosen **course count** (`course_count`, overview
included; options 2–4, 5–7, 8–10, more), asked after the tree is built. The
count is binding: plan exactly `course_count − 1` aspects, merging top-level
branches into one aspect (`branches: [...]`) or splitting one across aspects as
the count requires. Every branch lands in an aspect.

A series opens with a **series overview** — the map of the whole subject and of
the courses that follow, written to `series/<id>.md` and taught before any
course overview.

The decomposition is already there: the semantic tree's top-level branches are
the aspects, checked against two published curricula for the field (see
[curriculum recon](references/curriculum-recon.md)). Write
`learners/<learner>/series/<id>.json`, validate it against the tree, then design,
enroll, and build every course: the overview with `series.role: overview`,
each aspect with `series.role: aspect`.
Every course is built at creation; the learner only picks the order of aspects.

**The overview covers the whole map.** Give it one chapter per top-level branch
by default. When the learner chose fewer chapters, merge branches into named
chapters so every branch is still covered; the chosen `chapter_count` and
`lessons_per_chapter` are never trimmed or padded. Run
`semantic_tree.py <tree> --course course.json` and treat a non-zero exit as a
blocking failure: a two-chapter "survey" of an eight-branch field is the
hollow tour this rule exists to prevent. Depth governs what each lesson does
with its branch — a survey introduces the area's question with one worked
instance; the aspect course is where it is studied properly.

Each aspect starts from the overview's planned outcomes, named in its
`assumptions`. After the overview is completed, ask which aspect to study next
with the `question` tool; all of them are already built. A bounded goal is
still one course; a doubt is still answered in chat.

## Research and plan the course

First run [curriculum reconnaissance](references/curriculum-recon.md): open the
field's published self-led curricula, roadmaps, and open course material, then
compare your branch list and order against them. A branch that two independent
curricula teach and your tree omits is a decomposition error, not a choice.
Record the comparison in `RESEARCH.md`.

Then read [course-research.md](references/course-research.md). Consult accessible
books, course materials, or documentation to check prerequisites, definitions,
and suitable exercises. Record what you actually opened and which sections
the course will use. Send the recorded URLs to `@source-verifier` before
enrolling; a source that does not resolve is removed, not described as
"widely available".

When a current topic or its blocking prerequisite might have a Khan Academy
resource, send lesson design to check [the Khan Academy skill](../khan-academy/SKILL.md).
Record the verified item as a course source, add its ID to that topic's
`resource_ids`, add the Khan skill route to the topic's `skill_routes`, and use
representation kind `khan` when the plan names one; leave clip selection and
placement to lesson design. Do not expand the course around a broad Khan match
when the learner needs one bridge.

Read [course-contract.md](references/course-contract.md) and write
`course.json`. Organize chapters and topics so their outcomes build toward the
course goal. Identify the current topic and leave uncertain later topics
provisional.

For every new topic, declare its assessment prompt, readable `success_criteria`,
and stable `assessment.criteria` IDs as specified in the course contract.
Name observable capabilities such as deriving a recurrence or justifying a
method; a depth label or correct number cannot stand in for that work. Preserve
legacy assessments when resuming. Adopt criterion IDs through an explicit
reviewed plan revision; never convert old concept labels into claimed passes.

Read the selected subject guide through `skills/subject/SKILL.md` and its
assigned teacher's `SOUL.md` when one exists. Use its matching subfield to
check the starting case, difficult distinction, and evidence the topic needs.
Leave media, worked examples, and block order to lesson design using
[representation choices](../lesson-design/references/representation-choices.md).
Keep existing representation plans binding until explicitly revised; new plans
need not prescribe media before the lesson's reasoning is developed.

## Open with the overview

The first topic of the first chapter is always a broad overview of the course
subject, and it assumes no earlier topic. It is a breadth-first, top-down survey
of the subject, sized to the agreed depth and lesson budget: a learning objective in
its own right and the rational starting place. It states the field and the
question the course answers, maps the route, introduces the core vocabulary
later topics rely on, works one taste of the central idea, and names the
capability the learner will have at the end. It names the prerequisites the
route will supply rather than teaching them.

The overview is not a prerequisite drill, not a narrow first technique, and not
a bare table of contents. If the material you researched begins inside a
specialization, insert the overview as the first topic and make the
specialization the second. Only the current topic is developed fully; later
topics can stay `provisional`.

Record it as the first topic of the first chapter, with an id that matches the
subject's own vocabulary (`overview`, `orientation`, or `foundations`). Lesson
design develops it with its own explanation, practice, and check.

## Validate and enroll

Validate the plan and enroll it in the same turn:

```bash
python3 skills/course-design/scripts/validate_course.py <course.json>
python3 skills/learner-tracking/scripts/learner_state.py init <learner>
python3 skills/learner-tracking/scripts/learner_state.py enroll <learner> --course <course.json>
```

Use the learner's name, or `learner` when no name was given. Confirm that the
canonical workspace at `learners/<learner>/courses/<course-id>/course.json`
exists before handing the topic to lesson design. Do not stop at saving a plan
under `outputs/`; enroll it so lesson design can use the canonical course.

Briefly explain the course goal, agreed depth and lessons, and current topic.
Describe what the current topic will help the learner understand.
Use enough detail to make the plan understandable without reciting its fields.

## Hand the current topic to lesson design

After enrollment, continue with [lesson-design](../lesson-design/SKILL.md).
Read its [teaching reference](../lesson-design/references/lesson-design.md) and
load the current topic, teacher, subject guidance, and learner evidence. When
using the context loader, switch to lesson authoring explicitly:

```bash
python3 skills/learning-orchestrator/scripts/assemble_context.py --subject <subject> \
  --learner <learner> --course-id <course-id> --mode lesson
```

Lesson design must develop and review the explanation before publishing a
ready lesson. Do not turn topic outcomes or representation purposes into short
paragraphs and call that the lesson. Its finished content belongs in
`lessons/<lesson-id>/lesson.json`. Course design stops authoring at the plan;
the same host continues the work under lesson design's instructions.


## Show the finished lesson

**Ask "Do you want to see the course now?" unless the learner already requested or
approved it. Put it in a `question` popup with yes and no options. This question
controls opening the page, not whether lesson
design runs. On yes, use [course-viewer](../course-viewer/SKILL.md) and render**

```bash
python3 skills/course-viewer/scripts/render_viewer.py learners/<learner>/courses/<course-id> --require-current-lesson
```

Return the `portal/` link with the current lesson to open. An explicit request
for only an outline may render before a lesson exists; identify that result
as the course outline. For teaching, complete the lesson handoff before
delivering the page. Re-render after changes to the lesson or its artifacts.

If lesson design discovers a missing concept, source, or topic boundary,
revise that part of the course. Record the reason in `revision_notes`, validate
and enroll the revised plan, then return to lesson design. A media change stays
with lesson design unless it changes a binding representation plan.

Use learner evidence to revise future topics as the course progresses. Preserve
stable IDs and record why the sequence, sources, or scope changed, following
[course-contract.md](references/course-contract.md).

## Advance from reviewed evidence

Before changing an enrolled course's current topic, follow
[exercise review](../learner-tracking/references/exercise-review.md). Review
saved work and the current lesson, let lesson-design repair explanation gaps,
and record a current `advance` or explicit learner `skip` receipt through
`manage_interaction.py review-lesson`. Plan writing and enrollment reject an
unreviewed topic transition. A `practice` or `repair-prerequisite` decision
keeps the frontier in place while you develop the required work. Then revise
and enroll the plan and hand the selected topic to lesson-design.
