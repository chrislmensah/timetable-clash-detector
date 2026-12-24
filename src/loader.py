"""Read and validate the three CSV files.

Data shapes used by the whole program:
    registrations : dict  student -> set of courses   {"10432": {"CSM251", "MATH221"}}
    rooms         : dict  room -> capacity            {"LT-2": 150}
    timetable     : dict  course -> (date, session, room)
                          {"CSM251": ("2026-05-12", "AM", "LT-1")}
    errors        : list of messages, each naming the file and line number
"""

import csv
from datetime import date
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


def is_valid_date(text):
    """Return True if text is a real date written as YYYY-MM-DD."""
    try:
        # comparing back rejects other ISO forms, such as 20260512
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def load_timetable(path, rooms):
    """Read timetable.csv (course, date, session, room). Return (timetable, errors).

    Report unknown rooms, invalid dates and invalid sessions with line numbers.
    """
    timetable = {}
    errors = []
    name = Path(path).name
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                course = normalise_course(row["course"] or "")
                day = (row["date"] or "").strip()
                session = (row["session"] or "").strip().upper()
                room = (row["room"] or "").strip()
                problem = None
                if course in timetable:
                    problem = f"duplicate course '{course}'"
                elif not is_valid_date(day):
                    problem = f"invalid date '{day}'"
                elif session not in SESSIONS:
                    problem = f"invalid session '{session}'"
                elif room not in rooms:
                    problem = f"unknown room '{room}'"

                if problem:
                    errors.append(f"{name} line {reader.line_num}: {problem}")
                else:
                    timetable[course] = (day, session, room)
    except FileNotFoundError:
        errors.append(f"{name}: file not found")
    return timetable, errors


def load_registrations(path, timetable):
    """Read registrations.csv (student, course). Return (registrations, errors).

    Report courses that are not in the timetable with line numbers.
    """
    raise NotImplementedError("Task 4")
