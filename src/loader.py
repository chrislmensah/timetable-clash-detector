"""Read and validate the three CSV files.

Data shapes used by the whole program:
    registrations : dict  student -> set of courses   {"10432": {"CSM251", "MATH221"}}
    rooms         : dict  room -> capacity            {"LT-2": 150}
    timetable     : dict  course -> (date, session, room)
                          {"CSM251": ("2026-05-12", "AM", "LT-1")}
    errors        : list of messages, each naming the file and line number
"""

SESSIONS = ("AM", "PM")


def normalise_course(code):
    """Return a course code in one standard form: 'csm 251 ' -> 'CSM251'."""
    return "".join(code.split()).upper()


def load_rooms(path):
    """Read rooms.csv (room, capacity). Return (rooms, errors)."""
    raise NotImplementedError("Task 2")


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
