# Design Note

This is the Week 1 checkpoint (1 to 2 pages). Lines marked **Fill in** are still to be completed.

## How the program flows

```
registrations.csv   rooms.csv   timetable.csv
          \            |            /
                   loader.py  ----> error messages
                       |
                   checks.py  ----> list of problems
                       |
                   suggest.py ----> moves, corrected timetable
                       |
                   report.py  ----> text report, CSV report,
                                    corrected_timetable.csv

main.py calls each module in this order.
api.py calls the same functions and returns the results as JSON.
timetable.pl reads the same data separately and checks it with rules.
```

## Data structures

| Data | Structure | Example |
|---|---|---|
| Registrations | dictionary: student to set of courses | `{"10432": {"CSM251", "MATH221"}}` |
| Rooms | dictionary: room to capacity | `{"LT-2": 150}` |
| Timetable | dictionary: course to (date, session, room) | `{"CSM251": ("2026-05-12", "AM", "LT-1")}` |
| Conflict graph | dictionary: course to set of courses | `{"CSM251": {"MATH221"}}` |
| Errors | list of messages | `["rooms.csv line 3: ..."]` |

**Fill in:** why is a set better than a list for a student's courses?

**Fill in:** why is the timetable stored by course and not by slot?

## Decisions

The "Current choice" column matches the starter files. It can be changed.

| Question | Current choice | Our reason (fill in) |
|---|---|---|
| How are course codes written? | No spaces, capitals: `CSM251` | |
| Which sessions exist? | AM and PM | |
| What is consecutive? | AM then PM on the same day; PM then next morning does not count | |
| How is over capacity counted? | Per paper, even if two papers share a room | |
| Which slots can a paper move to? | AM or PM on any date already in the timetable | |
| What is tried first when a room is too small? | Another room in the same slot, as in Scenario 2 | |
| What if no slot works? | Leave the paper where it is and report it as unplaced | |
| What happens to a row with an error? | Report it, skip it and continue | |
| What if a course appears twice in the timetable? | Keep the first and report the second as an error | |

**Note on AM and PM:** with only two sessions, a student with three papers in one day must also have a clash. Any heavy day will therefore appear in both checks.

## Web API

Full details are in `API.md`.

| Address | Returns |
|---|---|
| `POST /check` | All results for data sent by another program |
| `POST /upload` | All results for three uploaded CSV files |
| `/clashes` | Direct clashes |
| `/room-problems` | Over-capacity and double-booked rooms |
| `/student-load` | Heavy days and consecutive papers |
| `/suggestions` | Suggested moves |
| `/unplaced` | Courses with no valid slot |
| `/corrected-timetable` | The timetable after the moves |
| `/input-errors` | Invalid rows found while loading |

All addresses except `/check` and `/upload` use GET. To let CSV files and JSON share the same validation, keep reading a file separate from checking its rows.

Current choice: FastAPI, because it creates a Swagger page at `/docs` where every address can be tried in a browser. The brief permits only the standard library, pytest and SWI-Prolog, so FastAPI is used only in `api.py`. The loader, checks and suggestions don't depend on it, and `api.py` uses plain functions, so the no-classes rule is kept.

## Algorithms

**Finding clashes.** For each student, compare each pair of their own courses. Report a pair if the date and session match.

**Fill in:** how does the work grow with the number of students and courses per student?

**Suggesting moves.** Join two courses in the graph if they share a student. Take the course with the most conflicts first. Give it the earliest valid slot with a free room that is big enough, update the timetable, then take the next course.

**Fill in:** why must the timetable be updated after every move?

**Fill in:** greedy colouring does not always find the best answer. When could it fail?

## Test plan

See `TEST_PLAN.md`.