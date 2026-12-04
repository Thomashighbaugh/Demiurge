# Applied Computer Science: research notes

Checked 2026-12-02. Only sections actually opened are listed as checked.

| Topic or concept | Source and section | Job in the course | What was checked | Gap |
| --- | --- | --- | --- | --- |
| State and aliasing | Python Tutorial 5.1 More on Lists | Language reference for list methods | Opened the start of chapter 5 | Copy semantics (`copy` module) and the JavaScript equivalent are not opened |
| Arrays, hashing, trees, heaps | MIT 6.006 calendar, lectures 2, 4, 6, 7, 8 | Order of ideas and problem-set shape | Lecture titles and order | Lecture notes, recitations, and problem sets not opened; amortized analysis source not chosen |
| Graphs, shortest paths, DP, complexity | MIT 6.006 calendar, lectures 9-19 | Order of ideas | Lecture titles and order | Same as above |
| Scanning and parsing | Crafting Interpreters, contents and chapter 4 | Build an interpreter project | Contents; start of chapter 4 | Java code needs a Python or JavaScript port; chapters 5-12 not opened |
| Processes, memory, concurrency | OSTEP chapter list | Mechanism text for the systems chapter | Home page and chapter names | No chapter opened |
| Sockets and failure | Beej's Guide, chapter 1 | Linux sockets tutorial | Introduction only | C level of the learner unverified; distributed-systems source (paper or chapter) not chosen |
| Relational model, indexes, transactions, recovery | CMU 15-445 Fall 2024 schedule | Order of ideas and project shape | Full schedule of an archived offering | Slides and notes not opened |
| Operating systems | MIT 6.S081 schedule, lectures 1-3 and lab list | Lab shapes for the systems chapter | Read the schedule page | Notes, xv6 book and labs not opened |
| Distributed systems | MIT 6.5840 schedule, lectures 1-8, labs 1-3 | Order of ideas and Raft lab | Read the schedule page | Papers and lab pages not opened; Go is new to the learner |
| Computability | MIT 18.404J lecture index, lectures 1-10 | Order of ideas | Read titles | PDFs not opened |
| Security | CS 161 Fall 2023 calendar, weeks 1-3 | Order of ideas for memory safety | Read the calendar | Textbook and projects not opened |
| Algorithms | MIT 6.006 full calendar | Order of ideas, problem-set shape | Read lectures 1-21, recitations, problem sets | Notes and handouts not opened |

## Open gaps

- Chapters 3-10 are provisional. Every source has only its schedule or contents page opened; open the exact lecture notes or chapter before each lesson.
- Machine-learning chapter has no source yet; choose one with the AI guide before it becomes current.
- Fluency in linear algebra, calculus and proofs by induction is unverified.
- The video-course list is used as a catalogue only; the learner does not watch lectures.

## Lesson 1 source check

- Python Tutorial 5.1 (More on Lists) was used for `list.copy()` and `list.append()` signatures. Copy depth itself is explained from the interpreter's behaviour in the lesson's own trace, not from a source section.
- Khan Academy checked 2026-12-03 for list mutation and aliasing ("Pass by assignment", "Tracing objects", "Lists"). No strong match for copy depth or aliasing; the lesson uses no video, as the selection rule requires.

## Curricula revision (2026-12-03)

Seven open curricula were opened to check the chapter decomposition; the links and what each contributed are in `CURRICULA.md`. Course revision 5 added Proof/Counting/Cost, Machine and Assembly, and Engineering Practice, and moved Languages after Databases.
