# Curricula reviewed

Checked 2026-12-03 while revising the course architecture (revision 5). These are
recorded as course sources; this file says what each one contributed.

| Curriculum | Link | What it contributed |
| --- | --- | --- |
| Open Source Society University | https://github.com/ossu/computer-science | The clearest core/advanced split: Intro CS, Core programming, Core math (discrete math, proofs, O-notation, probability), CS Tools, Core systems (Nand to Tetris, OS, networking), Core theory, Core security, Core applications, Core ethics, Advanced CS, final project. |
| Computer Science courses with video lectures | https://github.com/Developer-Y/cs-video-courses | The course-level catalogue this route already draws on for MIT 6.006, 6.S081, 6.5840, 18.404J and Berkeley CS 161. |
| MY-COMPUTER-SCIENCE-CURRICULUM (Open Bachelors) | https://github.com/farhankarim/MY-COMPUTER-SCIENCE-CURRICULUM | A classical semester order: discrete math before data structures, computer organisation and assembly before operating systems, compilers after theory. |
| Free-Computer-Science-University | https://github.com/iteachmachines/Free-Computer-Science-University | The working-engineer ordering, ending with "work on a small piece of a large system, read and understand existing code, debug". That became the codebase-reading topic. |
| Awesome CS Courses | https://github.com/prakhar1989/awesome-courses | A course-level catalogue only. Used to check which areas have university courses behind them; it offers no sequence. |
| Computer Science Resources (kirillbobyrev) | https://github.com/kirillbobyrev/computer-science-resources | Area headings used as a completeness check: algorithms, distributed systems, databases, programming languages, systems programming and networking. |
| relatedrepos listing | https://relatedrepos.com/gh/farhankarim/MY-COMPUTER-SCIENCE-CURRICULUM | A pointer to related repositories; no independent content. |

## Decisions

Added three chapters that every curriculum above treats as core and this route
lacked:

1. **Proof, Counting, and Cost** — OSSU's Core math and MIT 6.042J. Induction,
   recurrences and asymptotics, counting and expectation, ending in a cost-model
   notebook. It sits before data structures so invariants and bounds exist before
   they are used.
2. **Machine and Assembly** — OSSU's Core systems (Nand to Tetris) and the
   Karachi year-1 "Computer Organization and Assembly Language". Gates to ALU,
   assembly and the call stack, then a tiny VM. It sits before systems, which now
   requires the call-stack topic.
3. **Engineering Practice** — OSSU's CS Tools and Core programming, The Missing
   Semester, and the Free-CS-University ordering. Version control and review,
   testing strategy, reading a real codebase, debugging and profiling, then a
   shipped library with CI.

Moved **Languages and Interpreters** after Databases so the interpreter follows
systems and databases rather than interrupting them, and so the regex-engine
project sits next to the parsing it depends on.

## Rejected

- **Ethics and professional practice**: present in OSSU, but outside the applied
  and portfolio goal. Recorded here as a candidate extension, not a topic.
- **Calculus, linear algebra, differential equations**: prerequisites for
  graphics, ML theory and numerical methods. Only the ML chapter needs a bounded
  bridge, and the AI guide owns that decision when the chapter becomes current.
- **A year-by-year replication of a degree**: the learner asked for a survey with
  portfolio projects, not a four-year sequence. Chapters keep the area coverage
  and drop the terms, electives and general-education courses.
- **Video-first delivery**: both video curricula are used for notes, readings,
  labs and problem sets. No lecture has to be watched.

## Open questions

- The `relatedrepos` listing and Awesome CS Courses were opened, not mined; they
  added no topics.
- No source has been opened for the machine chapter beyond the Nand to Tetris
  project list, and none for the engineering chapter beyond a syllabus and a book
  contents page. Open the exact project or lecture before each of those lessons.
