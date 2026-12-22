# Principles-first pedagogy

These six rules come from the learning research. They are enforced by the
design workflow and the reviewer; they are not optional style.

## 1. Problem before solution

Every chapter and every lesson opens with a concrete situation and what goes
wrong without the idea. A learner who knows what problem a concept solves can
rederive it, recognise it in the wild, and judge when it does not apply. A
learner who memorised the solution cannot.

The first phase of every course is problems only: the overview lesson and the
first topic of each chapter state the difficulty the chapter will resolve before
any tool, formula, or method appears.

## 2. Principles before tools

Early lessons (the overview and the first lessons of each chapter) may not
mention a specific tool, vendor, product, library, or programming language.
Tools change every few years; the principles they implement change every few
decades. Learning the tool first produces people who can operate a dashboard
but cannot explain why a campaign failed, or who can call a sort function but
cannot reason about why it is slow.

Use pseudocode and procedures to keep the reasoning visible. The course may
record a forbidden_in_early_lessons list in course.json naming
tool/vendor/language terms that must not appear in overview or first-of-chapter
lessons. The reviewer checks this.

## 3. Tools are a by-product

Later lessons that introduce tools open with a table mapping each principle to
the tool that implements it. Every tool lesson says which principle lesson it
implements and names what the tool hides from the learner. The reviewer
checks that every tool lesson references its principle lesson.

## 4. A book, not a worksheet

Lessons open inside a concrete situation, carry connected prose sections with
headings that name content, show every procedure applied step by step with
intermediate states, give at least two worked examples per principle (one real,
with real figures), state where the principle breaks and the strongest
counter-view, and end with a glossary and exercises.

Prose follows natural-language discipline:
- Concrete before abstract.
- Explanations in prose paragraphs, not bullets standing alone.
- No meta-commentary ("In this lesson we will explore…").
- No recap endings ("In summary, we have learned…").
- Invisible citations: every claim is recorded in the lesson's sources,
  but the text never reads "According to [3]…".
- AI-writing tells are forbidden: not-X-but-Y openers, staged rhetorical
  questions, forced triads, dash overuse, inflated vocabulary.

Worked examples follow the worked-example research (Sweller; Atkinson, Derry,
Renkl & Wortham 2000; van Gog, Paas & Sweller 2010): novices learn more from
studied step-by-step examples than from unguided problem solving. Show every
intermediate state.

## 5. Active learning

Each lesson ends with 3–5 retrieval questions and at least one by-hand
exercise. Answers belong in the private exercise evaluation fields, never
beside the question. Retrieval practice and spaced review are the two
best-supported techniques in the learning literature, and both are useless if
the answer sits next to the question.

Research: an unrestricted chatbot during practice lowered unassisted exam
scores by 17 % versus no AI (Bastani et al., PNAS 2025). A one-step-at-a-time
AI tutor roughly doubled gains over an active-learning class (Kestin et al.,
Scientific Reports 2025).

## 6. Evidence-backed claims

The lesson-builder opens at least one source for every topic. A claim that
appears in three or more independent sources may be stated plainly. A claim
from only one source must be attributed and listed in the lesson's sources
with a note. Nothing is written from model memory alone.

## The innovation chapter

Fast-moving practice fields (marketing, applied AI, management, product)
benefit from a closing chapter on open problems and unexplored intersections.
Foundational fields (algorithms, mathematics, physics) do not: their frontier
is research, not practice, and a speculative chapter would dilute a course
about settled principles.

Course design decides this from the subject and the end goal and records
innovation_chapter as true, false, or auto in course.json. When
auto, the system infers from the subject guide’s field_pace tag: fast
includes the chapter, settled excludes it. The reviewer verifies the
decision is recorded and justified.

---

Source: adapted from sasajib/principles-first PEDAGOGY.md, backed by the cited
learning research.
