# Build loop

This is how every lesson of a course or series gets built. Running
/demiurge-course, /demiurge-series, /demiurge-continue, or /demiurge-adjust
is the learner's approval for this loop. It is not a proposal you offer to them.

- Do not propose the pattern and do not ask "Shall I proceed?".
- Do not stop between batches to report, and do not ask whether to continue.
- Do not offer a smaller course, fewer lessons, or "start with one course".
  The learner set the counts, and the counts are binding.
- A host rule about suggesting subagents before using them is already satisfied
  by the command the learner ran.
- The number of lessons (30 or 330) is never a reason to stop.

## The loop

    for each course (a series goes overview first, then aspects in series order):
        until lesson_inventory.py <workspace> exits 0:
            batch = lesson_inventory.py <workspace> --next 4
            dispatch one lesson-builder per topic in the batch, all in parallel
            for each returned draft:
                register its artifacts (manage_artifact.py, one at a time)
                dispatch lesson-reviewer on it
                repair the findings, or send them back to its builder once
                write the design receipt, set ready, validate, publish
        render_viewer.py <workspace>
    render_series.py <series.json>   (series only)

Give each lesson-builder the workspace path, the topic id, the lesson id
(<topic-id>-1 unless the plan names one), the learner id, and the course's depth
and shape. Use batches of four. Start the next batch as soon as the current one
is published.

## Keep the coordinator small

Every lesson must carry a registered visual artifact (see
[representation choices](representation-choices.md)); reject a draft that is
text-only before review.

Keep only the inventory output, the returned paths, and reviewer findings in
your own context. Do not read whole lessons back. The builder validated them, and
the reviewer reads them.

## When to stop

Stop only when:

- every course's inventory exits 0 and every page is rendered, which means done; or
- a dependency that every lesson needs is missing. Name the dependency and the
  command that fails.

If one lesson fails twice, move on. Record the topic id and both errors, finish
every other lesson, and list the failures in the final report. If the session
runs out of room, the inventory is the resume point: /demiurge-continue
picks up at exactly the next todo topic.

## After all lessons are published

After every course's inventory exits 0 and pages are rendered:

1. Run the prose linter on all lessons:
   python3 skills/lesson-design/scripts/lint_prose.py <workspace> --all
   Fix any errors found.

2. Build continuity tracking:
   python3 skills/lesson-design/scripts/continuity_tracker.py <workspace> --check
   Fix any term-before-definition or unpaid forward-reference violations.

3. Export flashcards:
   python3 skills/lesson-design/scripts/export_flashcards.py <workspace>
   Writes flashcards.tsv (Anki-compatible) from glossary and exercise answers.

## Final report

Give one message at the end. It lists the courses built, the lesson counts per
course, prose lint results, continuity check results, flashcard count,
any lessons that failed and why, and the URL to open.
