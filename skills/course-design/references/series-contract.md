# Series contract

A series is several courses in sequence: one overview, then aspect courses the
learner chooses between. Use it when the topic is too large for one route and
the aspects can be studied in different orders without breaking each other. A
single course remains the right answer for a bounded goal, and a local question
remains the right answer for a doubt.

## Shape

`learners/<learner>/series/<series-id>.json`:

```json
{
  "schema_version": 1,
  "id": "machine-learning",
  "title": "Machine learning",
  "topic": "machine learning",
  "depth": "working",
  "course_count": 2,
  "overview": {
    "course_id": "ml-overview",
    "title": "Machine learning overview",
    "chapters": 4,
    "lessons_per_chapter": 3
  },
  "aspects": [
    {
      "course_id": "ml-supervised",
      "title": "Supervised learning",
      "branch": "Supervised_Learning",
      "goal": "Fit, evaluate, and diagnose a supervised model."
    }
  ]
}
```

- `id`, `topic`, `title` name the series. One series per learner per topic.
- `depth` is the agreed depth for the overview; an aspect may record a deeper
  one when the learner chooses it.
- `overview.chapters` and `overview.lessons_per_chapter` are the overview's
  shape. Do not record a duration: a series run in "six weeks" or "a term"
  measures nothing, because learners move at different paces. Ask for both as
  counts with a range per option (`3-4 chapters`, `2-3 lessons per chapter`),
  never as calendar time. An aspect course is sized when the learner chooses
  it; its own `course.json` records that shape.
- `overview` is the course every learner starts with. Exactly one.
- Each aspect names a top-level `branch` of `semantic-tree.md`. The tree decides
  the decomposition, so an aspect cannot cover territory nobody planned.
- Course IDs must be distinct across the overview and the aspects.
- `course_count` is the learner's choice (overview included, at least 2) and is
  binding: the record lists exactly `course_count − 1` aspects.
- An aspect names one `branch`, or several as `branches: [...]` when the chosen
  count is smaller than the branch count. Validated against the tree, every
  top-level branch must land in some aspect.

Nothing about progress is stored here. Whether a course is started or finished
is read from `learners/<learner>/state.json`, so the series cannot disagree with
the enrollment.

## The course back-reference

A course that belongs to a series records it:

```json
"series": {"id": "machine-learning", "role": "overview"}
```

`role` is `overview` or `aspect`. The series file owns the aspect list; the
course block answers "which series am I in" without scanning every file.

## The series overview

A series opens with its own overview, before any course overview. It is the map
of the series: what the whole subject covers, what each aspect course answers,
how the aspect courses depend on the overview course and on each other, and how
to choose between them. It is the first thing taught.

Write it as `learners/<learner>/series/<series-id>.md`, beside the record.
`series.py validate` refuses a series without it, and refuses one under 120
words. It is not a lesson: no exercises, no receipts. When the route changes,
update it in the same revision.

## Flow

1. **Decompose first, before any question.** Build the tree (see
   [semantic tree](../../semantic-tree/SKILL.md)), check it with
   [curriculum recon](curriculum-recon.md), and normalise it to
   `learners/<l>/series/<id>.semantic-tree.md`.
2. **Ask the shape from the tree** in one `question` call: courses in the series
   (2–4, 5–7, 8–10, more), depth, chapters per course, lessons per chapter.
   `(Recommended)` and every option description come from the branch count.
3. **Map branches to the chosen count.** Exactly `course_count − 1` aspects;
   merge or split branches to fit, never change the count.
4. **Write the series overview** (`<id>.md`), then `series.json`, and validate:
   `python3 skills/course-design/scripts/series.py validate learners/<l>/series/<id>.json --semantic-tree learners/<l>/series/<id>.semantic-tree.md`
5. **Design the overview course** at the chosen shape, enroll it with
   `series.role: overview`, and build every lesson; `lesson_inventory.py` must
   report every topic published. Do not enroll an aspect yet.
6. **Open on the series page.** Render it with
   `python3 skills/course-viewer/scripts/render_series.py learners/<l>/series/<id>.json`
   (written to `series/<id>/index.html`) and serve it with
   `serve_course.py <overview workspace> --series <series.json>`. It shows the
   series overview and one card per course: the overview course first, already
   built and linked, then each aspect with its goal, branches, and when it
   opens. It fails while the overview course is unfinished.
7. **After the overview is completed**, offer the aspects with the host's
   `question` tool: one option per available aspect, its `goal` as the option
   description. Check availability with
   `python3 skills/course-design/scripts/series.py available <series.json> --learner <id>`.
8. **Design the chosen aspect** as its own course with `series.role: aspect`,
   starting from the overview's outcomes: carry its demonstrated concepts into
   `starting_evidence` and name them as `assumptions` where unverified. Build all
   of its lessons before handing it over.

## Availability

An aspect is available when the overview is `completed` in the learner's state
and the aspect is not enrolled. The script derives this; do not record a state
that contradicts the enrollment.

If the learner wants an aspect before finishing the overview, say what the
overview establishes and ask whether to finish it or start the aspect with that
gap named in `starting_evidence`. Do not silently skip the prerequisite.

## Status

```bash
python3 skills/course-design/scripts/series.py status <series.json> --learner <id>
python3 skills/course-design/scripts/series.py status <series.json> --learner <id> --json
```

The status view names the overview state, each aspect state, which aspects are
available, and the next action (`start-overview`, `continue-overview`,
`choose-aspect`, `continue-aspect`, `series-complete`).
