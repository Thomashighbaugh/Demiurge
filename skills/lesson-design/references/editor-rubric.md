# Editor rubric

The lesson-reviewer scores each lesson against this rubric. Each row is a finding
with severity. A lesson ships when there are no critical findings and at most two
significant ones. At most two revision cycles; after that, record remaining
significant findings and ship.

Adapted from sasajib/principles-first editor-rubric.md (MIT), reworked for
Demiurge lesson structure.

| id | sev | check |
|---|---|---|
| plan-1 | critical | The lesson delivers its topic outcome: a learner can now do the stated thing. |
| plan-2 | significant | Every concept in the topic is defined in this lesson; every concept from prerequisites was defined in an earlier lesson (check continuity). |
| plan-3 | significant | The examples named in the topic plan appear; none is replaced by a vaguer one. |
| ped-1 | critical | Opens with a concrete situation and what goes wrong; the term is not defined before the problem is felt. |
| ped-2 | critical | The main procedure or model is shown applied step by step with intermediate states, not just stated. |
| ped-3 | significant | At least two worked examples per principle, at least one real with real figures traceable to the lesson's sources. |
| ped-4 | significant | Where-it-breaks names a real limit and the strongest counter-view, not a strawman. |
| ped-5 | significant | Each section motivates before it mechanises; examples follow the concept they illustrate. |
| ped-6 | minor | Glossary entries are standalone claims; exercises progress from recall to apply to own reasoning. |
| pf-1 | critical | Overview and first-of-chapter lessons: no tool, vendor, product, library or language from forbidden_in_early_lessons. Tool lessons: each tool tied to a principle topic and says what it hides. |
| pf-2 | significant | Pseudocode and procedures are language-neutral and readable as plain steps. |
| voice-1 | critical | No meta-commentary; no recap endings; no template-slot block purposes. |
| voice-2 | significant | lint_prose.py reports 0 errors (banned constructions, dashes, AI vocabulary, meta-commentary). |
| voice-3 | significant | Prose, not bullets, carries the explanation; bullets only for true lists. |
| voice-4 | minor | Sentence and paragraph rhythm vary; no three-alike runs. |
| cont-1 | significant | Terminology matches earlier lessons; running example facts unchanged; forward references paid or recorded. |
| cont-2 | minor | Transitions bridge to the next lesson's problem where the course plan expects it. |
| src-1 | critical | Every number, named study, quote or named framework has an entry in the lesson's sources. Nothing invented. |
| src-2 | significant | No URL in prose text, no "according to a blog", no citation clutter. |
| vis-1 | significant | At least one generated visual artifact that exposes a relation prose alone would not, with labels and stated purpose. |
| act-1 | significant | 3-5 retrieval questions with answers in private evaluation (never beside the question) and at least one by-hand exercise. |
| len-1 | minor | Prose depth appropriate to agreed course depth (survey/working/mastery). |

## Verdict

- SHIP: no critical findings and at most 2 significant ones.
- REVISE: list the 3 most important fixes in priority order.

## Output format


## Findings - <lesson-id>
| id | sev | location | problem | fix |
|---|---|---|---|---|
| ped-2 | critical | block slope-equation | steps 3-5 stated not shown | show the intermediate values |
...
## Verdict: SHIP | REVISE
## If REVISE, do these first
1. ...
2. ...
3. ...

