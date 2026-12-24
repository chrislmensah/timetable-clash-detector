"""The constraint checks. Each function takes loaded data and returns a list."""

from itertools import combinations


def find_clashes(registrations, timetable):
    """Return (student, course1, course2, date, session) for each direct clash."""
    clashes = []
    for student in sorted(registrations):
        # sorted so each pair is always reported in the same order
        for first, second in combinations(sorted(registrations[student]), 2):
            day, session, _ = timetable[first]
            if timetable[second][:2] == (day, session):
                clashes.append((student, first, second, day, session))
    return clashes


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
