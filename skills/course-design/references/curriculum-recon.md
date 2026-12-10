# Curriculum reconnaissance

Before planning a course or a series, find out how other people already teach
this. Computer science is the obvious case — `teachyourselfcs`, OSSU's
`computer-science`, `coding-interview-university`, `build-your-own-x`, the
`awesome-*` lists, Exercism tracks, CS50, Nand2Tetris, MIT OCW — but every field
has them: open textbooks, syllabus repositories, reading lists with a stated
order, and working engineers' "what I would actually study" write-ups.

Their value is not content to copy. It is evidence about **sequence and
coverage**: what a field's practitioners consider the branches, which order
removes the most confusion, and what a plan that skips half of them looks
like afterwards.

## Run it before the tree is final

Reconnaissance happens before `semantic-tree.md` is normalised and before
`course.json` is written, so its results can still change the decomposition.

1. Search for the field plus each of: `curriculum`, `syllabus`, `self-taught`,
   `roadmap`, `from scratch`, `learning path`, and the subject's own name for
   itself. Prefer repositories with a stated order over link dumps.
2. Open 2–3 of the most credible results. For each, record the top-level areas
   it names, the order it teaches them in, and what it explicitly defers.
3. Compare against your tree. A branch missing from your tree but present in
   two independent curricula is a decomposition error, not a stylistic choice.
   Add it or record why it is out of scope for this learner's goal.
4. Look at how they handle the same problem you have: an intro course covering
   a whole field. Notice whether their overview is one survey course, a
   sequence, or a reading list — and how many units they give each area.
5. Check what is reusable. Licences matter: an unlicensed repository may be
   read for sequence but its text and exercises cannot be copied. Link to it,
   summarise what it established, and build the lesson yourself.

## What to record

Add a section to `RESEARCH.md` beside `course.json`:

| Curriculum | Areas it names | Order | What we adopt | What we reject, and why |
| --- | --- | --- | --- | --- |
| `teachyourselfcs.com` | 9 areas incl. networking, compilers, distributed systems | math → programming → systems → theory | branch list, and operating systems before networks | drops HCI and graphics; we keep HCI out at survey depth and say so |

Rules that keep this honest:

- Open the page. A search result and a README's title are leads, not evidence;
  a repository that has moved or emptied must be marked that way.
- Never record a curriculum as adopted if you did not read its ordering.
- Two independent curricula beat one for a new field. For a settled one, one
  authoritative source is enough.
- If the search finds nothing usable, say so in `RESEARCH.md` and say what you
  did instead. Silence is not the same as "nothing exists".
- Any curriculum you actually build from becomes a `course.json` source with a
  real `checked_on`, the sections used, and a verification note. Link its
  repository or page as `url`; do not copy its prose.

## Verify before enrolling

Send the recorded URLs to `@source-verifier` and read its JSON back. A source
that does not resolve, or that does not contain the section you named, is
removed from `course.json` — not softened into "widely available". Enroll only
after the remaining sources load and the coverage check passes:

```bash
python3 skills/semantic-tree/scripts/semantic_tree.py semantic-tree.md --course course.json
python3 skills/course-design/scripts/validate_course.py course.json
```

## What this prevents

A survey of an eight-branch field produced two chapters, because the plan was
built from the author's memory of "the basics" instead of the field's own
published structure. No coverage rule catches that if nobody checks the
field's structure first. Recon is the step that makes the coverage check
meaningful: the tree and the plan are compared against something outside the
model's own recall.
