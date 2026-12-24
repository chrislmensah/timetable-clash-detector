"""Tests for suggest.py."""

from suggest import build_conflict_graph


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
