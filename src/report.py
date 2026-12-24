"""Text and CSV output."""

import csv
from collections import Counter


def format_clash(clash):
    """Return 'CLASH: 10432 CSM251 MATH221 (2026-05-12 AM)'."""
    student, first, second, day, session = clash
    return f"CLASH: {student} {first} {second} ({day} {session})"


def format_over_capacity(problem):
    """Return 'OVER CAPACITY: LT-2 180/150'."""
    _, room, enrolled, capacity = problem
    return f"OVER CAPACITY: {room} {enrolled}/{capacity}"


def format_move(move):
    """Return 'Move CSM281 to Great Hall (2026-05-12 AM)'."""
    course, day, session, room = move
    return f"Move {course} to {room} ({day} {session})"


def count_clashes(clashes):
    """Return (per_course, per_student), each a dict of clash counts."""
    per_course = Counter()
    per_student = Counter()
    for student, first, second, _, _ in clashes:
        per_course.update([first, second])
        per_student[student] += 1
    return per_course, per_student


def write_timetable(path, timetable):
    """Write a timetable to CSV in the same format as timetable.csv."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["course", "date", "session", "room"])
        for course, place in sorted(timetable.items()):
            writer.writerow([course, *place])
