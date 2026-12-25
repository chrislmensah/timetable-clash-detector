# API Documentation

**Status: working.** Every address below is covered by `tests/test_api.py`.

The API lets another program, such as an exams system or student portal, send a draft timetable and receive the problems and suggested fixes as JSON.

## Start the server

```
python src/api.py samples/few
```

Swagger page, for trying each address in a browser: `http://127.0.0.1:8000/docs`.

Base address: `http://127.0.0.1:8000`. The folder supplies the data for the `GET` addresses.

## Addresses

| Method | Address | Purpose |
|---|---|---|
| POST | `/check` | Check data sent by another program |
| POST | `/upload` | Check three uploaded CSV files |
| GET | `/clashes` | Direct clashes in the loaded folder |
| GET | `/room-problems` | Over-capacity and double-booked rooms |
| GET | `/student-load` | Heavy days and consecutive papers |
| GET | `/suggestions` | Suggested moves |
| GET | `/unplaced` | Courses that still have a problem because no slot works |
| GET | `/corrected-timetable` | The timetable after the moves |
| GET | `/input-errors` | Invalid rows found while loading |

Each `GET` address returns the matching part of the `/check` response. For example, `/clashes` returns only the `clashes` list.

## POST /check

Send JSON with the header `Content-Type: application/json`. All three lists are required.

| List | Fields in each item |
|---|---|
| `rooms` | `room` (text), `capacity` (whole number above 0) |
| `timetable` | `course` (text), `date` (`YYYY-MM-DD`), `session` (`AM` or `PM`), `room` (text) |
| `registrations` | `student` (text), `course` (text) |

### Example request

This is `samples/api/request.json`:

```json
{
  "rooms": [
    {"room": "LT-1", "capacity": 100},
    {"room": "SCB-1", "capacity": 60}
  ],
  "timetable": [
    {"course": "CSM251", "date": "2026-05-12", "session": "AM", "room": "LT-1"},
    {"course": "MATH221", "date": "2026-05-12", "session": "AM", "room": "SCB-1"}
  ],
  "registrations": [
    {"student": "10432", "course": "CSM251"},
    {"student": "10432", "course": "MATH221"}
  ]
}
```

### Example response

Status `200`. This is `samples/api/response.json`:

```json
{
  "input_errors": [],
  "clashes": [
    {"student": "10432", "courses": ["CSM251", "MATH221"], "date": "2026-05-12", "session": "AM"}
  ],
  "room_problems": {"over_capacity": [], "double_booked": []},
  "student_load": {"heavy_days": [], "consecutive": []},
  "suggestions": [
    {"course": "CSM251", "date": "2026-05-12", "session": "PM", "room": "LT-1"}
  ],
  "unplaced": [],
  "corrected_timetable": [
    {"course": "CSM251", "date": "2026-05-12", "session": "PM", "room": "LT-1"},
    {"course": "MATH221", "date": "2026-05-12", "session": "AM", "room": "SCB-1"}
  ]
}
```

Moving CSM251 is enough to remove the clash, so there is one suggestion.

### Response fields

| Field | Each item contains |
|---|---|
| `input_errors` | A text message, such as `rooms item 2: invalid capacity 'abc'` |
| `clashes` | `student`, `courses`, `date`, `session` |
| `room_problems.over_capacity` | `course`, `room`, `enrolled`, `capacity` |
| `room_problems.double_booked` | `room`, `date`, `session`, `courses` |
| `student_load.heavy_days` | `student`, `date`, `courses` |
| `student_load.consecutive` | `student`, `date`, `am_course`, `pm_course` |
| `suggestions` | `course` and its new `date`, `session` and `room` |
| `unplaced` | A course code, such as `CSM251` |
| `corrected_timetable` | `course`, `date`, `session`, `room` |

An empty list means no problem of that type was found. The problems listed are those in the timetable as it was sent, before any suggested move.

## POST /upload

Send the three CSV files as form data (`multipart/form-data`), in fields named `rooms`, `timetable` and `registrations`. The response has the same fields as `/check`, but `input_errors` gives line numbers, such as `rooms.csv line 3: invalid capacity 'abc'`. The files are deleted after the check.

```
curl -X POST http://127.0.0.1:8000/upload -F "rooms=@samples/few/rooms.csv" -F "timetable=@samples/few/timetable.csv" -F "registrations=@samples/few/registrations.csv"
```

If a file is left out, the status is 400 and the message names it: `{"error": "Missing file: rooms"}`.

## Errors

Every error returns JSON in this form:

```json
{"error": "Missing list: rooms"}
```

| Status | Meaning |
|---|---|
| 200 | The check ran, even if it found problems or skipped invalid rows |
| 400 | The body isn't valid JSON, a required list or file is missing, or a list contains something other than objects |
| 404 | The address doesn't exist |
| 405 | The address exists but doesn't accept that method |

Invalid rows don't stop the check. They are skipped and listed in `input_errors`. JSON has no line numbers, so the message gives the item's position in its list, counting from 1.

## Calling the API

From a terminal (in Windows PowerShell, type `curl.exe` instead of `curl`):

```
curl http://127.0.0.1:8000/clashes
curl -X POST http://127.0.0.1:8000/check -H "Content-Type: application/json" --data "@samples/api/request.json"
```

From another Python program:

```python
import json
import urllib.request

with open("samples/api/request.json", "rb") as f:
    request = urllib.request.Request(
        "http://127.0.0.1:8000/check",
        data=f.read(),
        headers={"Content-Type": "application/json"},
    )
with urllib.request.urlopen(request) as response:
    result = json.load(response)
print(result["clashes"])
```

## Limits

- It runs on one computer and has no login. Don't put it online with real student data.
- It needs the packages in `requirements.txt`. The command-line program does not.