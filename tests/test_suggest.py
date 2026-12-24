"""Tests for suggest.py."""

from pathlib import Path

from checks import find_clashes, find_double_booked, find_over_capacity
from loader import load_registrations, load_rooms, load_timetable
from suggest import build_conflict_graph, suggest_moves

SAMPLES = Path(__file__).parent.parent / "samples"
ROOMS = {"LT-1": 100, "LT-2": 150, "SCB-1": 60}


def load_sample(name):
    """Return (registrations, rooms, timetable) for one sample folder."""
    folder = SAMPLES / name
    rooms, _ = load_rooms(folder / "rooms.csv")
    timetable, _ = load_timetable(folder / "timetable.csv", rooms)
    registrations, _ = load_registrations(folder / "registrations.csv", timetable)
    return registrations, rooms, timetable


def test_courses_that_share_a_student_are_joined():
    registrations = {"10432": {"CSM251", "MATH221"}}
    assert build_conflict_graph(registrations) == {
        "CSM251": {"MATH221"},
        "MATH221": {"CSM251"},
    }


def test_courses_that_share_no_student_are_not_joined():
    registrations = {"10432": {"CSM251"}, "10433": {"MATH221"}}
    assert build_conflict_graph(registrations) == {"CSM251": set(), "MATH221": set()}


def test_conflicts_from_different_students_are_combined():
    registrations = {"10432": {"CSM251", "MATH221"}, "10433": {"CSM251", "STAT201"}}
    assert build_conflict_graph(registrations) == {
        "CSM251": {"MATH221", "STAT201"},
        "MATH221": {"CSM251"},
        "STAT201": {"CSM251"},
    }


def test_over_capacity_paper_moves_to_a_bigger_room_in_the_same_slot():
    moves, unplaced, _ = suggest_moves(*load_sample("few"))
    assert ("CSM281", "2026-05-12", "AM", "Great Hall") in moves
    assert unplaced == []


def test_clashing_course_moves_to_the_earliest_valid_slot():
    registrations = {"10432": {"CSM251", "MATH221"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "SCB-1"),
    }
    moves, unplaced, corrected = suggest_moves(registrations, ROOMS, timetable)
    assert moves == [("CSM251", "2026-05-12", "PM", "LT-1")]
    assert unplaced == []
    assert corrected == {
        "CSM251": ("2026-05-12", "PM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "SCB-1"),
    }


def test_two_moves_do_not_collide():
    registrations = {"10432": {"CSM251", "MATH221", "STAT201"}, "10433": {"ENG101"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-2"),
        "STAT201": ("2026-05-12", "AM", "SCB-1"),
        "ENG101": ("2026-05-13", "AM", "LT-1"),
    }
    moves, unplaced, _ = suggest_moves(registrations, ROOMS, timetable)
    assert moves == [
        ("CSM251", "2026-05-12", "PM", "LT-1"),
        ("MATH221", "2026-05-13", "AM", "LT-2"),
    ]
    assert unplaced == []


def test_courses_with_no_valid_slot_are_listed():
    registrations = {"10432": {"CSM251", "MATH221", "STAT201"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-2"),
        "STAT201": ("2026-05-12", "AM", "SCB-1"),
    }
    moves, unplaced, corrected = suggest_moves(registrations, ROOMS, timetable)
    assert moves == [("CSM251", "2026-05-12", "PM", "LT-1")]
    assert unplaced == ["MATH221", "STAT201"]
    assert corrected["MATH221"] == timetable["MATH221"]


def test_original_timetable_is_unchanged():
    registrations, rooms, timetable = load_sample("few")
    before = dict(timetable)
    suggest_moves(registrations, rooms, timetable)
    assert timetable == before


def test_timetable_without_problems_needs_no_moves():
    registrations, rooms, timetable = load_sample("clean")
    assert suggest_moves(registrations, rooms, timetable) == ([], [], timetable)


def test_remaining_problems_only_involve_unplaced_courses():
    registrations, rooms, timetable = load_sample("many")
    _, unplaced, corrected = suggest_moves(registrations, rooms, timetable)
    left = {course for clash in find_clashes(registrations, corrected) for course in clash[1:3]}
    left |= {problem[0] for problem in find_over_capacity(registrations, rooms, corrected)}
    left |= {course for booking in find_double_booked(corrected) for course in booking[3]}
    assert left == set(unplaced)
