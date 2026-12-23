"""Read and validate the three CSV files.

Data shapes used by the whole program:
    registrations : dict  student -> set of courses   {"10432": {"CSM251", "MATH221"}}
    rooms         : dict  room -> capacity            {"LT-2": 150}
    timetable     : dict  course -> (date, session, room)
                          {"CSM251": ("2026-05-12", "AM", "LT-1")}
    errors        : list of messages, each naming the file and line number
"""

import csv
from pathlib import Path

SESSIONS = ("AM", "PM")


def normalise_course(code):
    """Return a course code in one standard form: 'csm 251 ' -> 'CSM251'."""
    return "".join(code.split()).upper()


def load_rooms(path):
    """Read rooms.csv (room, capacity). Return (rooms, errors)."""
    rooms = {}
    errors = []
    name = Path(path).name
    try:
        # utf-8-sig also accepts files saved by Excel, which start with a hidden mark
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                capacity = (row["capacity"] or "").strip()
                if capacity.isdecimal() and int(capacity) > 0:
                    rooms[row["room"].strip()] = int(capacity)
                else:
                    errors.append(
                        f"{name} line {reader.line_num}: invalid capacity '{capacity}'"
                    )
    except FileNotFoundError:
        errors.append(f"{name}: file not found")
    return rooms, errors


def load_timetable(path, rooms):
    """Read timetable.csv (course, date, session, room). Return (timetable, errors).

    Report unknown rooms, invalid dates and invalid sessions with line numbers.
    """
    raise NotImplementedError("Task 3")


def load_registrations(path, timetable):
    """Read registrations.csv (student, course). Return (registrations, errors).

    Report courses that are not in the timetable with line numbers.
    """
    raise NotImplementedError("Task 4")
