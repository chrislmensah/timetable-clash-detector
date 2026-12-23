"""The constraint checks. Each function takes loaded data and returns a list."""


def find_clashes(registrations, timetable):
    """Return (student, course1, course2, date, session) for each direct clash."""
    raise NotImplementedError


def find_over_capacity(registrations, rooms, timetable):
    """Return (course, room, enrolled, capacity) for each paper too big for its room."""
    raise NotImplementedError


def find_double_booked(timetable):
    """Return (room, date, session, courses) for each room holding two or more papers."""
    raise NotImplementedError


def find_heavy_days(registrations, timetable):
    """Return (student, date, courses) for students with more than two papers in a day."""
    raise NotImplementedError


def find_consecutive(registrations, timetable):
    """Return (student, date, am_course, pm_course) for back-to-back papers."""
    raise NotImplementedError
