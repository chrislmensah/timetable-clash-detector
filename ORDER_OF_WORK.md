# Order of Work

Project 04: Examination Timetable Clash Detector, Group 4

Due date: ____________

Finish each stage before starting the next. Write the owner's name beside each task and tick it when the code is tested and committed. Commit at least twice a week (rule C3).

## Stage 1: Design and setup (Week 1)

| Done | Task | Owner |
|---|---|---|
| [ ] | Confirm in writing that group work is allowed, and what each member submits | |
| [ ] | Install Python 3.11+, pytest and SWI-Prolog on every member's computer | |
| [ ] | Run `git init` and make the first commit | |
| [ ] | Agree the decisions in `DESIGN_NOTE.md` and fill in the reasons | |
| [ ] | Read `REQUIREMENTS.md` together | |

**Finished when:** `python -m pytest` runs on every computer and the design note is complete.

## Stage 2: Loading and checking (Week 2)

| Done | Task | File | Owner |
|---|---|---|---|
| [ ] | `normalise_course` | `loader.py` | |
| [ ] | `load_rooms` | `loader.py` | |
| [ ] | `load_timetable` | `loader.py` | |
| [ ] | `load_registrations` | `loader.py` | |
| [ ] | `find_clashes` | `checks.py` | |
| [ ] | `find_over_capacity` and `find_double_booked` | `checks.py` | |
| [ ] | `find_heavy_days` and `find_consecutive` | `checks.py` | |
| [ ] | Loader and check tests | `tests/` | |

**Finished when:** the counts for `clean`, `few` and `many` match `TEST_PLAN.md`.

## Stage 3: Suggestions and reports (Week 3)

| Done | Task | File | Owner |
|---|---|---|---|
| [ ] | `build_conflict_graph` | `suggest.py` | |
| [ ] | `suggest_moves` | `suggest.py` | |
| [ ] | Text report, CSV report and clash counts | `report.py` | |
| [ ] | Export the corrected timetable | `report.py` | |
| [ ] | Join everything together | `main.py` | |
| [ ] | Clear messages for every invalid input | all | |

**Finished when:** both scenarios in `REQUIREMENTS.md` print exactly as the brief shows.

## Stage 4: Prolog version (Week 4)

| Done | Task | Owner |
|---|---|---|
| [ ] | Load the same CSV data as facts | |
| [ ] | `clash/3` | |
| [ ] | `over_capacity/2` | |
| [ ] | `heavy_day/2` | |
| [ ] | Compare Python and Prolog counts on three datasets | |
| [ ] | Note code size, speed and difficulties for report section 8 | |

**Finished when:** the clash counts are identical on all three datasets.

## Stage 5: Testing and performance (Week 5)

| Done | Task | Owner |
|---|---|---|
| [ ] | Complete the tests in `TEST_PLAN.md` | |
| [ ] | Generate the large dataset and time the checks | |
| [ ] | Fix defects and tidy the code | |
| [ ] | Check that every function has a docstring and every predicate a comment | |
| [ ] | Save the latest run in `tests/TEST_RESULTS.md` | |

**Finished when:** at least 25 tests pass and the large dataset is checked in under 5 seconds.

## Stage 6: Report and submission (Week 6)

| Done | Task | Owner |
|---|---|---|
| [ ] | Write the report using `REPORT_OUTLINE.md` | |
| [ ] | Take at least 5 annotated screenshots | |
| [ ] | Save scenario outputs in `samples/` | |
| [ ] | Complete `README.md` and `DECLARATION.md` | |
| [ ] | Follow the README on a different computer | |
| [ ] | Practise the demonstration and defence | |
| [ ] | Export the Git log and build the ZIP | |

**Finished when:** every item in the submission checklist in `REQUIREMENTS.md` is ticked.

<!-- ## If you have only four weeks

The brief says to combine Weeks 1 and 2, and Weeks 5 and 6. -->
