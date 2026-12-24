"""Tests for checks.py."""

from pathlib import Path

import pytest

from checks import find_clashes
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
