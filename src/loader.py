"""Read and validate the registrations, rooms and timetable, from CSV or JSON.

Data shapes used by the whole program:
    registrations : dict  student -> set of courses   {"10432": {"CSM251", "MATH221"}}
    rooms         : dict  room -> capacity            {"LT-2": 150}
    timetable     : dict  course -> (date, session, room)
                          {"CSM251": ("2026-05-12", "AM", "LT-1")}
    errors        : list of messages, each naming the file and line, or the JSON item
"""

import csv
from datetime import date
from pathlib import Path

SESSIONS = ("AM", "PM")


def normalise_course(code):
    """Return a course code in one standard form: 'csm 251 ' -> 'CSM251'."""
    return "".join(code.split()).upper()


def read_rows(path, columns):
    """Read a CSV file that must have the given columns.

    Return (rows, errors), where rows are (label, row) pairs.
    """
    name = Path(path).name
    try:
        # utf-8-sig also accepts files saved by Excel, which start with a hidden mark
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            missing = [c for c in columns if c not in (reader.fieldnames or [])]
            if missing:
                return [], [f"{name}: missing column: {', '.join(missing)}"]
            return [(f"{name} line {reader.line_num}", row) for row in reader], []
    except FileNotFoundError:
        return [], [f"{name}: file not found"]
    except UnicodeDecodeError:
        return [], [f"{name}: not saved as UTF-8"]


def label_items(name, items):
    """Pair each JSON item with its position: ("rooms item 1", {...})."""
    return [(f"{name} item {i}", item) for i, item in enumerate(items, start=1)]


def get_text(row, field):
    """Return a field as text without outer spaces, or '' if it is missing."""
    value = row.get(field)
    return "" if value is None else str(value).strip()


def check_rooms(rows):
    """Check (label, row) pairs. Return (rooms, errors)."""
    rooms = {}
    errors = []
    for label, row in rows:
        room = get_text(row, "room")
        capacity = get_text(row, "capacity")
        if not room:
            errors.append(f"{label}: missing room")
        elif room in rooms:
            errors.append(f"{label}: duplicate room '{room}'")
        elif not capacity.isdecimal() or int(capacity) == 0:
            errors.append(f"{label}: invalid capacity '{capacity}'")
        else:
            rooms[room] = int(capacity)
    return rooms, errors


def load_rooms(path):
    """Read rooms.csv (room, capacity). Return (rooms, errors)."""
    rows, file_errors = read_rows(path, ("room", "capacity"))
    rooms, errors = check_rooms(rows)
    return rooms, file_errors + errors


def is_valid_date(text):
    """Return True if text is a real date written as YYYY-MM-DD."""
    try:
        # comparing back rejects other ISO forms, such as 20260512
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def check_timetable(rows, rooms):
    """Check (label, row) pairs against the known rooms. Return (timetable, errors)."""
    timetable = {}
    errors = []
    for label, row in rows:
        course = normalise_course(get_text(row, "course"))
        day = get_text(row, "date")
        session = get_text(row, "session").upper()
        room = get_text(row, "room")
        if not course:
            errors.append(f"{label}: missing course")
        elif course in timetable:
            errors.append(f"{label}: duplicate course '{course}'")
        elif not is_valid_date(day):
            errors.append(f"{label}: invalid date '{day}'")
        elif session not in SESSIONS:
            errors.append(f"{label}: invalid session '{session}'")
        elif room not in rooms:
            errors.append(f"{label}: unknown room '{room}'")
        else:
            timetable[course] = (day, session, room)
    return timetable, errors


def load_timetable(path, rooms):
    """Read timetable.csv (course, date, session, room). Return (timetable, errors).

    Report unknown rooms, invalid dates and invalid sessions with line numbers.
    """
    rows, file_errors = read_rows(path, ("course", "date", "session", "room"))
    timetable, errors = check_timetable(rows, rooms)
    return timetable, file_errors + errors


def check_registrations(rows, timetable):
    """Check (label, row) pairs against the timetable. Return (registrations, errors)."""
    registrations = {}
    errors = []
    for label, row in rows:
        student = get_text(row, "student")
        course = normalise_course(get_text(row, "course"))
        if not student:
            errors.append(f"{label}: missing student")
        elif course not in timetable:
            errors.append(f"{label}: unknown course '{course}'")
        else:
            registrations.setdefault(student, set()).add(course)
    return registrations, errors


def load_registrations(path, timetable):
    """Read registrations.csv (student, course). Return (registrations, errors).

    Report courses that are not in the timetable with line numbers.
    """
    rows, file_errors = read_rows(path, ("student", "course"))
    registrations, errors = check_registrations(rows, timetable)
    return registrations, file_errors + errors
