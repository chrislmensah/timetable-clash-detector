"""Conflict graph and greedy suggestions."""

from checks import count_enrolled
from loader import SESSIONS


def build_conflict_graph(registrations):
    """Return a dict: course -> set of courses that share at least one student."""
    graph = {}
    for courses in registrations.values():
        for course in courses:
            graph.setdefault(course, set()).update(courses - {course})
    return graph


def is_free(course, place, graph, timetable):
    """Return True if no conflicting course is in the slot and the room is empty."""
    day, session, room = place
    for other, (other_day, other_session, other_room) in timetable.items():
        same_slot = other != course and (other_day, other_session) == (day, session)
        if same_slot and (other_room == room or other in graph.get(course, set())):
            return False
    return True


def find_place(course, slots, rooms, graph, timetable):
    """Return the first free (date, session, room) for a course, or None.

    rooms lists only the rooms big enough for the course, in order of preference.
    """
    for day, session in slots:
        for room in rooms:
            if is_free(course, (day, session, room), graph, timetable):
                return day, session, room
    return None


def suggest_moves(registrations, rooms, timetable):
    """Return (moves, unplaced, corrected) without changing the original timetable.

    moves     : list of (course, date, session, room)
    unplaced  : list of courses that still have a problem because no slot works
    corrected : the timetable after the moves
    """
    graph = build_conflict_graph(registrations)
    enrolled = count_enrolled(registrations)
    corrected = dict(timetable)
    days = sorted({day for day, _, _ in timetable.values()})
    slots = [(day, session) for day in days for session in SESSIONS]
    moves = []
    stuck = []

    for course in sorted(timetable, key=lambda c: (-len(graph.get(c, ())), c)):
        day, session, room = corrected[course]
        big_enough = [r for r in rooms if enrolled[course] <= rooms[r]]
        # the current room comes first, then the smallest
        big_enough.sort(key=lambda r: (r != room, rooms[r], r))
        # the current slot comes first, so a course without a problem stays put
        choices = [(day, session)] + slots
        place = find_place(course, choices, big_enough, graph, corrected)
        if place is None:
            stuck.append(course)
        elif place != corrected[course]:
            corrected[course] = place
            moves.append((course, *place))

    # a later move may have solved the problem of a stuck course
    unplaced = [
        course
        for course in sorted(stuck)
        if enrolled[course] > rooms[corrected[course][2]]
        or not is_free(course, corrected[course], graph, corrected)
    ]
    return moves, unplaced, corrected
