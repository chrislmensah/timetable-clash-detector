"""The constraint checks. Each function takes loaded data and returns a list."""

from collections import Counter
from itertools import combinations, permutations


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


def count_enrolled(registrations):
    """Return a Counter: course -> number of students taking it."""
    return Counter(course for courses in registrations.values() for course in courses)


def find_over_capacity(registrations, rooms, timetable):
    """Return (course, room, enrolled, capacity) for each paper too big for its room."""
    enrolled = count_enrolled(registrations)
    problems = []
    for course, (_, _, room) in sorted(timetable.items()):
        if enrolled[course] > rooms[room]:
            problems.append((course, room, enrolled[course], rooms[room]))
    return problems


def find_double_booked(timetable):
    """Return (room, date, session, courses) for each room holding two or more papers."""
    bookings = {}
    for course, (day, session, room) in sorted(timetable.items()):
        bookings.setdefault((room, day, session), []).append(course)
    return [
        (*booking, courses)
        for booking, courses in sorted(bookings.items())
        if len(courses) > 1
    ]


def find_heavy_days(registrations, timetable):
    """Return (student, date, courses) for students with more than two papers in a day."""
    heavy_days = []
    for student in sorted(registrations):
        days = {}
        for course in sorted(registrations[student]):
            days.setdefault(timetable[course][0], []).append(course)
        for day, courses in sorted(days.items()):
            if len(courses) > 2:
                heavy_days.append((student, day, courses))
    return heavy_days


def find_consecutive(registrations, timetable):
    """Return (student, date, am_course, pm_course) for back-to-back papers."""
    pairs = []
    for student in sorted(registrations):
        # permutations tries both orders, so either course can be the morning paper
        for first, second in permutations(sorted(registrations[student]), 2):
            day, session, _ = timetable[first]
            if session == "AM" and timetable[second][:2] == (day, "PM"):
                pairs.append((student, day, first, second))
    return pairs
