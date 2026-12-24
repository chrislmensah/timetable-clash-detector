# Test Plan

The brief asks for at least 25 pytest tests. This plan lists 51 cases, which leaves room for a few to be dropped. Tick each one when it passes.

## Expected counts for the sample datasets

| Dataset | Clashes | Over capacity | Double-booked | Heavy days | Consecutive pairs |
|---|---|---|---|---|---|
| clean | 0 | 0 | 0 | 0 | 0 |
| few | 1 | 1 | 0 | 0 | 1 |
| many | 199 | 4 | 3 | 150 | 469 |

These depend on the current choices in `DESIGN_NOTE.md`. A clash is one pair of courses for one student.

`invalid` should give 7 errors: `rooms.csv` lines 3 and 4, `timetable.csv` lines 3, 4 and 5, and `registrations.csv` lines 3 and 4.

## Loader

| No. | Case | Expected | Done |
|---|---|---|---|
| 1 | `" csm 251 "` | `"CSM251"` | [x] |
| 2 | `"CSM251"` | Unchanged | [x] |
| 3 | Valid rooms file | Correct dictionary, no errors | [x] |
| 4 | Capacity `abc` | Error with line number | [x] |
| 5 | Capacity `-5` | Error with line number | [x] |
| 6 | File does not exist | Clear message, no stack trace | [x] |
| 7 | Valid timetable | Correct dictionary, no errors | [x] |
| 8 | Unknown room | Error with line number | [x] |
| 9 | Date `2026-02-30` | Error with line number | [x] |
| 10 | Session `NIGHT` | Error with line number | [x] |
| 11 | Valid registrations | Each student has the right courses | [ ] |
| 12 | Unknown course | Error with line number | [ ] |
| 13 | Same registration twice | Counted once | [ ] |

## Checks

| No. | Case | Expected | Done |
|---|---|---|---|
| 14 | Two papers in the same slot | One clash | [ ] |
| 15 | Two papers on one day, different sessions | No clash | [ ] |
| 16 | Three papers in the same slot | Three clashing pairs | [ ] |
| 17 | 150 students, capacity 150 | No problem | [ ] |
| 18 | 180 students, capacity 150 | Over capacity | [ ] |
| 19 | Two papers, same room and slot | Double-booked | [ ] |
| 20 | Two papers, same room, different session | No problem | [ ] |
| 21 | Three papers in one day | Heavy day | [ ] |
| 22 | Two papers in one day | Not a heavy day | [ ] |
| 23 | AM then PM on one day | Consecutive | [ ] |
| 24 | PM then AM the next day | Not consecutive | [ ] |

## Suggestions

| No. | Case | Expected | Done |
|---|---|---|---|
| 25 | Two courses share a student | Joined in the graph | [ ] |
| 26 | Two courses share no student | Not joined | [ ] |
| 27 | Scenario 2 | CSM281 moves to Great Hall, same slot | [ ] |
| 28 | A clashing course | Moves to the earliest valid slot | [ ] |
| 29 | Two courses must move | The moves do not collide | [ ] |
| 30 | No valid slot exists | Clear message, no crash | [ ] |
| 31 | After suggesting | Original timetable unchanged | [ ] |

## Reports and full program

| No. | Case | Expected | Done |
|---|---|---|---|
| 32 | Scenario 1 output | Matches the brief exactly | [ ] |
| 33 | Counts per course and per student | Correct on `few` | [ ] |
| 34 | Corrected timetable | Can be loaded again without errors | [ ] |
| 35 | `invalid` dataset | All 7 errors, no stack trace | [ ] |
| 36 | Python and Prolog on `clean` | Same clash count | [ ] |
| 37 | Python and Prolog on `few` | Same clash count | [ ] |
| 38 | Python and Prolog on `many` | Same clash count | [ ] |
| 39 | 5,000 students, 300 courses, 40 slots | Under 5 seconds | [ ] |

## Added later

| No. | Case | Expected | Done |
|---|---|---|---|
| 40 | Same course twice in `timetable.csv` | Error with line number for the second row; the first is kept | [x] |

## Web API

| No. | Case | Expected | Done |
|---|---|---|---|
| 41 | `GET /clashes` on `few` | Status 200, one clash | [ ] |
| 42 | `GET /clashes` on `clean` | Status 200, empty list | [ ] |
| 43 | Any valid endpoint | Content type is `application/json` | [ ] |
| 44 | `GET /suggestions` on `few` | Includes CSM281 to Great Hall | [ ] |
| 45 | Unknown address | Status 404 with a JSON message | [ ] |
| 46 | `POST /clashes` | Status 405 with a JSON message | [ ] |
| 47 | `POST /check` with `samples/api/request.json` | Matches `samples/api/response.json` | [ ] |
| 48 | `POST /check` with text that isn't JSON | Status 400 with a JSON message | [ ] |
| 49 | `POST /check` without `rooms` | Status 400, message names the missing list | [ ] |
| 50 | `POST /check` with capacity `abc` | Status 200, listed in `input_errors` | [ ] |
| 51 | `GET /check` | Status 405 with a JSON message | [ ] |

## Recording results

Copy the final `python -m pytest -v` output into `tests/TEST_RESULTS.md`, with the date, pass and fail counts, and the performance time. The brief also asks for coverage where the tools support it.