"""Tests for report.py."""

from pathlib import Path

from checks import find_clashes, find_over_capacity
from loader import load_registrations, load_rooms, load_timetable
from report import (
    count_clashes,
    format_clash,
    format_move,
    format_over_capacity,
    write_timetable,
)
from suggest import suggest_moves

SAMPLES = Path(__file__).parent.parent / "samples"


def load_sample(name):
    """Return (registrations, rooms, timetable) for one sample folder."""
    folder = SAMPLES / name
    rooms, _ = load_rooms(folder / "rooms.csv")
    timetable, _ = load_timetable(folder / "timetable.csv", rooms)
    registrations, _ = load_registrations(folder / "registrations.csv", timetable)
    return registrations, rooms, timetable


def test_scenario_1_clash_line_matches_the_brief():
    registrations, _, timetable = load_sample("few")
    lines = [format_clash(clash) for clash in find_clashes(registrations, timetable)]
    assert lines == ["CLASH: 10432 CSM251 MATH221 (2026-05-12 AM)"]


def test_scenario_2_lines_match_the_brief():
    registrations, rooms, timetable = load_sample("few")
    problems = find_over_capacity(registrations, rooms, timetable)
    assert [format_over_capacity(p) for p in problems] == ["OVER CAPACITY: LT-2 180/150"]
    moves, _, _ = suggest_moves(registrations, rooms, timetable)
    assert "Move CSM281 to Great Hall (2026-05-12 AM)" in [format_move(m) for m in moves]


def test_clashes_are_counted_per_course_and_per_student():
    clashes = [
        ("10432", "CSM251", "MATH221", "2026-05-12", "AM"),
        ("10432", "CSM251", "STAT201", "2026-05-12", "AM"),
        ("10433", "CSM251", "MATH221", "2026-05-12", "AM"),
    ]
    per_course, per_student = count_clashes(clashes)
    assert per_course == {"CSM251": 3, "MATH221": 2, "STAT201": 1}
    assert per_student == {"10432": 2, "10433": 1}


def test_clash_counts_on_few():
    registrations, _, timetable = load_sample("few")
    per_course, per_student = count_clashes(find_clashes(registrations, timetable))
    assert per_course == {"CSM251": 1, "MATH221": 1}
    assert per_student == {"10432": 1}


def test_corrected_timetable_can_be_loaded_again(tmp_path):
    registrations, rooms, timetable = load_sample("few")
    _, _, corrected = suggest_moves(registrations, rooms, timetable)
    path = tmp_path / "corrected_timetable.csv"
    write_timetable(path, corrected)
    assert load_timetable(path, rooms) == (corrected, [])
