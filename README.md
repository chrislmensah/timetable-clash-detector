# Examination Timetable Clash Detector (Project 04)

Checks a draft exam timetable for student clashes, unsuitable rooms and overloaded students, then suggests changes. It runs from the command line or as a web API.

For full instructions, including how to add your own timetable, see [docs/HOW_TO_RUN.md](docs/HOW_TO_RUN.md).

## Prerequisites

- Python 3.11 or newer (developed with 3.13.7)
- SWI-Prolog, added to PATH (developed with 11.0.4)
- The Python packages in `requirements.txt`, for the API and tests only

```
python -m pip install -r requirements.txt
```

## Run

Run every command from the project folder.

| Part | Command |
|---|---|
| Main program | `python src/main.py samples/few` |
| Web API | `python src/api.py samples/few`, then open http://127.0.0.1:8000 |
| Prolog version | `swipl src/timetable.pl samples/few` |

Replace `samples/few` with any folder that contains `rooms.csv`, `timetable.csv` and `registrations.csv`. The main program saves its results in `output/`.

The API addresses are described in [docs/API.md](docs/API.md).

## Test

```
python -m pytest -v
python -m ruff check .
```

## Known limitations

- Suggestions are greedy. A move is never undone, so the program can miss a solution that exists.
- Suggestions fix clashes and room problems, but don't try to avoid heavy days or consecutive papers.
- Papers can only move to dates already in the timetable.
- Room capacity is checked for each paper separately, even if two papers share a room.
- The Prolog version expects files without mistakes.
- The API has no login and runs on one computer, so it should not be put online with real student data.
