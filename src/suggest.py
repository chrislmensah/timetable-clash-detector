"""Conflict graph and greedy suggestions."""


def build_conflict_graph(registrations):
    """Return a dict: course -> set of courses that share at least one student."""
    raise NotImplementedError


def suggest_moves(registrations, rooms, timetable):
    """Return (moves, corrected_timetable) without changing the original timetable."""
    raise NotImplementedError
