"""Conflict graph and greedy suggestions."""


def build_conflict_graph(registrations):
    """Return a dict: course -> set of courses that share at least one student."""
    graph = {}
    for courses in registrations.values():
        for course in courses:
            graph.setdefault(course, set()).update(courses - {course})
    return graph


def suggest_moves(registrations, rooms, timetable):
    """Return (moves, corrected_timetable) without changing the original timetable."""
    raise NotImplementedError
