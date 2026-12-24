# Order of Work

Project 04: Examination Timetable Clash Detector, Group 4

Due date: ____________

Finish each stage before starting the next. Write the owner's name beside each task and tick it when the code is tested and committed. Commit at least twice a week (rule C3). Get the lab supervisor's sign-off each week; missing two checkpoints triggers a review meeting (Section C7).

## Code quality rules

- **Follow the order of work.** Finish, test and commit each stage before starting the next.
- **Keep it clean.** Give each function one job, use clear names and delete unused code and leftover print statements.
- **Keep it concise.** Use the simplest solution that works. Add no features the brief doesn't ask for.
- **Keep it clear.** Give every function a short docstring. Use comments to explain why, not to repeat the code.
- **Check for AI errors.** Look for functions or modules that don't exist, wrong assumptions about the CSV files, missed edge cases and banned libraries (pandas, networkx, constraint solvers).
- **Stay procedural.** Define no classes in the Python part.
- **Prove it works.** Run `python -m pytest` before every commit and compare the results with `TEST_PLAN.md`.

## Workflow for every task

1. Take one task from the stages below.
2. Write its test, using the cases in `TEST_PLAN.md`.
3. Run the test and see it fail because the code isn't written yet.
4. Write just enough code to make it pass, then run it again.
5. Tidy the code: clear names, a docstring, nothing unused.
6. Run all the checks:

   ```
   python -m ruff check .
   python -m pytest
   ```

7. Read the changes with `git diff` and make sure each line can be explained.
8. Commit and push:

   ```
   git add .
   git commit -m "feat: add load_rooms with tests"
   git push
   ```

9. Check the Actions tab on GitHub. Fix a red cross before taking the next task.

If a check fails, fix the code and run both commands again. Change a test only if the test itself is wrong.

## Automated checks

| Tool | What it catches | When it runs |
|---|---|---|
| Ruff | Unused imports, undefined names, some common bugs | Before every commit |
| pytest | Wrong results | Before every commit |
| GitHub Actions | Repeats Ruff and pytest (`.github/workflows/checks.yml`) | On every push |
| CodeRabbit (optional) | Possible logic mistakes; list it in `DECLARATION.md` if used | Before a commit |

## Stage 1: Design and setup (Week 1)

| Done | Task | Owner |
|---|---|---|
| [ ] | Confirm in writing that group work is allowed, and what each member submits | |
| [ ] | Install Python 3.11+, pytest, Ruff and SWI-Prolog on every member's computer | |
| [x] | Run `git init` and make the first commit | |
| [ ] | Create a private GitHub repo, push to it and check that Actions runs | |
| [ ] | Agree the decisions in `DESIGN_NOTE.md` and fill in the reasons | |
| [ ] | Read the Project 04 brief and Section C together | |

**Finished when:** `python -m pytest` runs on every computer and the design note is complete.

## Stage 2: Loading and checking (Week 2)

| Done | Task | File | Owner |
|---|---|---|---|
| [x] | `normalise_course` | `loader.py` | |
| [x] | `load_rooms` | `loader.py` | |
| [x] | `load_timetable` | `loader.py` | |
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

**Finished when:** both scenarios in Section F of the brief print exactly as shown.

## Stage 3B: Web API (after Stage 3)

The API calls the functions already written in Stages 2 and 3. It contains no checking logic of its own.

| Done | Task | File | Owner |
|---|---|---|---|
| [ ] | Confirm with the lecturer what the API must do and whether Flask or FastAPI is allowed | | |
| [ ] | Return one endpoint, `/clashes`, as JSON | `api.py` | |
| [ ] | Add the other `GET` endpoints | `api.py` | |
| [ ] | Add `POST /check` for data sent by other programs | `api.py` | |
| [ ] | Check that `docs/API.md` matches the finished code | `API.md` | |
| [ ] | Return clear JSON errors for unknown addresses and wrong methods | `api.py` | |
| [ ] | Start the server from the command line | `api.py` | |
| [ ] | Add the run command and endpoints to the README | `README.md` | |

**Finished when:** `/clashes` returns the same clashes as the command-line report on `few`, and `POST /check` with `samples/api/request.json` returns `samples/api/response.json`.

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

**Finished when:** every item in the brief's submission list (Section C2) is in the ZIP.

## If you have only four weeks

The brief says to combine Weeks 1 and 2, and Weeks 5 and 6.