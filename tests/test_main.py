"""Tests for the full program in main.py."""

import csv
import subprocess
import sys
from pathlib import Path

from main import run

PROJECT = Path(__file__).parent.parent
SAMPLES = PROJECT / "samples"


def test_both_scenarios_appear_in_the_report(tmp_path, capsys):
    run(SAMPLES / "few", tmp_path)
    lines = capsys.readouterr().out.splitlines()
    assert "CLASH: 10432 CSM251 MATH221 (2026-05-12 AM)" in lines
    assert "OVER CAPACITY: LT-2 180/150" in lines
    assert "Move CSM281 to Great Hall (2026-05-12 AM)" in lines


def test_saved_report_matches_the_screen(tmp_path, capsys):
    run(SAMPLES / "few", tmp_path)
    saved = (tmp_path / "report.txt").read_text(encoding="utf-8")
    assert saved == capsys.readouterr().out


def test_report_shows_clash_counts(tmp_path, capsys):
    run(SAMPLES / "few", tmp_path)
    lines = capsys.readouterr().out.splitlines()
    assert "Clashes: 1" in lines
    assert "Course CSM251: 1" in lines
    assert "Student 10432: 1" in lines


def test_problems_are_saved_as_csv(tmp_path):
    run(SAMPLES / "few", tmp_path)
    with open(tmp_path / "problems.csv", newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    assert rows == [
        ["problem", "student", "courses", "room", "date", "session", "details"],
        ["clash", "10432", "CSM251 MATH221", "", "2026-05-12", "AM", ""],
        ["over capacity", "", "CSM281", "LT-2", "", "", "180/150"],
        ["consecutive", "10434", "ENG101 STAT201", "", "2026-05-13", "AM and PM", ""],
    ]


def test_every_problem_on_many_is_saved(tmp_path):
    run(SAMPLES / "many", tmp_path)
    with open(tmp_path / "problems.csv", newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    assert len(rows) - 1 == 199 + 4 + 3 + 150 + 469


def test_corrected_timetable_is_saved(tmp_path):
    run(SAMPLES / "few", tmp_path)
    saved = (tmp_path / "corrected_timetable.csv").read_text(encoding="utf-8")
    assert "CSM281,2026-05-12,AM,Great Hall" in saved


def test_invalid_rows_are_listed_without_a_crash(tmp_path, capsys):
    run(SAMPLES / "invalid", tmp_path)
    lines = capsys.readouterr().out.splitlines()
    assert "Input errors: 7" in lines
    assert "rooms.csv line 3: invalid capacity 'abc'" in lines
    assert "registrations.csv line 4: missing student" in lines


def test_wrong_folder_gives_a_clear_message():
    command = [sys.executable, "src/main.py", "no-such-folder"]
    result = subprocess.run(
        command, cwd=PROJECT, capture_output=True, text=True, check=False
    )
    assert result.returncode == 1
    assert result.stderr.strip() == "Usage: python src/main.py <dataset folder>"
