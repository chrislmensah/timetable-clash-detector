# Requirements

Taken from the Project 04 brief and Section C of the project package. Codes such as D2 and E8 are the brief's own headings and numbers.

## The problem

The examinations office must check a draft timetable before releasing it. The program finds clashes, unsuitable rooms and overloaded students, then suggests changes.

## Functional requirements

Each one is marked full, half or zero, so none should be left out.

| No. | The program must | File | Done |
|---|---|---|---|
| D1 | Load registrations, rooms and the timetable from CSV | `loader.py` | [ ] |
| D2 | Find students with two papers in the same session | `checks.py` | [ ] |
| D3 | Find rooms over capacity and rooms booked twice | `checks.py` | [ ] |
| D4 | Find students with more than two papers in a day, or papers in consecutive sessions | `checks.py` | [ ] |
| D5 | Report clash counts per course and per student | `report.py` | [ ] |
| D6 | Suggest the earliest slot with no new clashes and enough room for each clashing course | `suggest.py` | [ ] |
| D7 | Export a corrected draft timetable | `report.py` | [ ] |

## Technical requirements

| No. | Requirement | Done |
|---|---|---|
| E1 | Use functions, loops, dictionaries, sets and explicit state updates | [ ] |
| E2 | Build a course-conflict graph and use greedy graph colouring | [ ] |
| E3 | Define no classes in the Python part | [ ] |
| E4 | Read CSV; write text and CSV reports | [ ] |
| E5 | Report unknown courses, unknown rooms, invalid dates and invalid sessions with line numbers | [ ] |
| E6 | Use `loader.py`, `checks.py`, `suggest.py`, `report.py` and `main.py` | [ ] |
| E7 | Give every function a docstring | [ ] |
| E8 | Write `clash/3`, `over_capacity/2` and `heavy_day/2` in Prolog, run from the command line | [ ] |
| E9 | Write 25 or more pytest tests; match Python and Prolog clash counts on three datasets | [ ] |
| E10 | Check 5,000 students, 300 courses and 40 slots in under 5 seconds | [ ] |

## Allowed and not allowed

- **Allowed:** Python 3.11+, its standard library, pytest and SWI-Prolog.
- **Not allowed:** pandas, networkx and constraint solvers. Using one in the core logic limits Correctness to 10 out of 30.

## Scenarios that must work exactly

**Scenario 1.** Student 10432 takes CSM251 and MATH221, both on 12 May in the morning.

```
CLASH: 10432 CSM251 MATH221 (2026-05-12 AM)
```

**Scenario 2.** CSM281 has 180 students in LT-2, which holds 150.

```
OVER CAPACITY: LT-2 180/150
Move CSM281 to Great Hall (2026-05-12 AM)
```

The brief gives the wording of each part of Scenario 2 but not the line layout. Both scenarios are in `samples/few/`.

## Marks

| Component | Marks | What earns them |
|---|---|---|
| Problem analysis and design | 10 | Justified design, accurate diagrams |
| Correctness and completeness | 30 | D1 to D7 working, scenarios exact |
| Paradigms | 25 | Procedural Python 12, Prolog 7, written comparison 6 |
| Testing and validation | 15 | Tests 7, error handling 5, performance 3 |
| Documentation and report | 10 | Report 7, README and comments 3 |
| Demonstration and defence | 10 | Clear demo, accurate answers |

## Submission checklist

ZIP name: `PP2026_<StudentID>_P04.zip`. The brief gives no group version of this name, so ask the lecturer whose ID to use.

- [ ] `src/`: all source code, with no compiled files or dependency folders
- [ ] `README.md`: versions, run commands, test commands, known limitations
- [ ] `samples/`: scenario inputs and their outputs
- [ ] `tests/`: tests and `TEST_RESULTS.md`
- [ ] `screenshots/`: at least 5, annotated
- [ ] `report/report.pdf`: 8 to 12 pages
- [ ] `DECLARATION.md`: AI tools, websites, books and borrowed code
- [ ] `git-log.txt`: made with `git log --stat > git-log.txt`

## Integrity rules

- Write the essential logic yourselves and be able to explain every line.
- AI may be used for explanation, debugging advice and reviewing your own code. Declare the tool, purpose and files affected.
- Mark any borrowed code longer than 5 lines with its source in a comment, and list it in `DECLARATION.md`.
- The brief says each project is individual and bans sharing code. Keep written proof if group work was approved.

## Demonstration and defence

The slot is 15 minutes: 10 for the demonstration and 5 for questions.

**Demonstrate:**

1. Start the program from a clean copy using the README.
2. Run both scenarios.
3. Show at least two invalid inputs being handled.
4. Run the tests.
5. Run the Prolog version on the same data.

**Every member should be able to answer:**

- How does the program get from the CSV files to the report?
- Why do Python and Prolog suit this problem?
- What does this function or predicate do?
- What are the main data structures and algorithms, and how does their cost grow?
- How are errors handled?
- What did testing reveal?
- What are the strengths and limits of each paradigm?
- What would you improve with two more weeks?
