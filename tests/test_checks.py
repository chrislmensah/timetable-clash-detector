"""Tests for checks.py."""

from pathlib import Path

import pytest

from checks import (
    find_clashes,
    find_consecutive,
    find_double_booked,
    find_heavy_days,
    find_over_capacity,
)
from loader import load_registrations, load_rooms, load_timetable

SAMPLES = Path(__file__).parent.parent / "samples"


def load_sample(name):
    """Return (registrations, rooms, timetable) for one sample folder."""
    folder = SAMPLES / name
    rooms, _ = load_rooms(folder / "rooms.csv")
    timetable, _ = load_timetable(folder / "timetable.csv", rooms)
    registrations, _ = load_registrations(folder / "registrations.csv", timetable)
    return registrations, rooms, timetable


def test_two_papers_in_the_same_slot_clash():
    registrations = {"10432": {"MATH221", "CSM251"}}
    timetable = {
        "MATH221": ("2026-05-12", "AM", "SCB-1"),
        "CSM251": ("2026-05-12", "AM", "LT-1"),
    }
    assert find_clashes(registrations, timetable) == [
        ("10432", "CSM251", "MATH221", "2026-05-12", "AM")
    ]


def test_two_papers_in_different_sessions_do_not_clash():
    registrations = {"10432": {"CSM251", "MATH221"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "PM", "LT-1"),
    }
    assert find_clashes(registrations, timetable) == []


def test_three_papers_in_the_same_slot_give_three_pairs():
    registrations = {"10432": {"CSM251", "MATH221", "STAT201"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-2"),
        "STAT201": ("2026-05-12", "AM", "SCB-1"),
    }
    assert find_clashes(registrations, timetable) == [
        ("10432", "CSM251", "MATH221", "2026-05-12", "AM"),
        ("10432", "CSM251", "STAT201", "2026-05-12", "AM"),
        ("10432", "MATH221", "STAT201", "2026-05-12", "AM"),
    ]


@pytest.mark.parametrize("name, expected", [("clean", 0), ("few", 1), ("many", 199)])
def test_sample_clash_counts(name, expected):
    registrations, _, timetable = load_sample(name)
    assert len(find_clashes(registrations, timetable)) == expected


def register(count, course):
    """Return registrations for a number of students who all take one course."""
    return {str(10000 + i): {course} for i in range(count)}


def test_full_room_is_not_over_capacity():
    timetable = {"CSM281": ("2026-05-12", "AM", "LT-2")}
    problems = find_over_capacity(register(150, "CSM281"), {"LT-2": 150}, timetable)
    assert problems == []


def test_too_many_students_for_the_room_is_reported():
    timetable = {"CSM281": ("2026-05-12", "AM", "LT-2")}
    problems = find_over_capacity(register(180, "CSM281"), {"LT-2": 150}, timetable)
    assert problems == [("CSM281", "LT-2", 180, 150)]


def test_two_papers_in_one_room_and_slot_are_double_booked():
    timetable = {
        "MATH221": ("2026-05-12", "AM", "LT-1"),
        "CSM251": ("2026-05-12", "AM", "LT-1"),
    }
    assert find_double_booked(timetable) == [
        ("LT-1", "2026-05-12", "AM", ["CSM251", "MATH221"])
    ]


def test_same_room_in_another_session_is_not_double_booked():
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "PM", "LT-1"),
    }
    assert find_double_booked(timetable) == []


@pytest.mark.parametrize(
    "name, over_capacity, double_booked", [("clean", 0, 0), ("few", 1, 0), ("many", 4, 3)]
)
def test_sample_room_counts(name, over_capacity, double_booked):
    registrations, rooms, timetable = load_sample(name)
    assert len(find_over_capacity(registrations, rooms, timetable)) == over_capacity
    assert len(find_double_booked(timetable)) == double_booked


def test_three_papers_in_one_day_are_a_heavy_day():
    registrations = {"10432": {"CSM251", "MATH221", "STAT201"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-2"),
        "STAT201": ("2026-05-12", "PM", "LT-1"),
    }
    assert find_heavy_days(registrations, timetable) == [
        ("10432", "2026-05-12", ["CSM251", "MATH221", "STAT201"])
    ]


def test_two_papers_in_one_day_are_not_a_heavy_day():
    registrations = {"10432": {"CSM251", "MATH221"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "PM", "LT-1"),
    }
    assert find_heavy_days(registrations, timetable) == []


def test_morning_then_afternoon_is_consecutive():
    registrations = {"10432": {"CSM251", "MATH221"}}
    timetable = {
        "CSM251": ("2026-05-12", "PM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-1"),
    }
    assert find_consecutive(registrations, timetable) == [
        ("10432", "2026-05-12", "MATH221", "CSM251")
    ]


def test_afternoon_then_next_morning_is_not_consecutive():
    registrations = {"10432": {"CSM251", "MATH221"}}
    timetable = {
        "CSM251": ("2026-05-12", "PM", "LT-1"),
        "MATH221": ("2026-05-13", "AM", "LT-1"),
    }
    assert find_consecutive(registrations, timetable) == []


def test_two_morning_papers_and_one_afternoon_give_two_consecutive_pairs():
    registrations = {"10432": {"CSM251", "MATH221", "STAT201"}}
    timetable = {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-12", "AM", "LT-2"),
        "STAT201": ("2026-05-12", "PM", "LT-1"),
    }
    assert find_consecutive(registrations, timetable) == [
        ("10432", "2026-05-12", "CSM251", "STAT201"),
        ("10432", "2026-05-12", "MATH221", "STAT201"),
    ]


@pytest.mark.parametrize(
    "name, heavy_days, consecutive", [("clean", 0, 0), ("few", 0, 1), ("many", 150, 469)]
)
def test_sample_student_load_counts(name, heavy_days, consecutive):
    registrations, _, timetable = load_sample(name)
    assert len(find_heavy_days(registrations, timetable)) == heavy_days
    assert len(find_consecutive(registrations, timetable)) == consecutive
