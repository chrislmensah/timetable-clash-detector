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


def format_section(title, lines):
    """Return a heading with the number of lines, followed by the lines."""
    return [f"{title}: {len(lines)}", *lines, ""]


def build_report(results):
    """Return the full text report for the results made by main.analyse."""
    per_course, per_student = count_clashes(results["clashes"])
    lines = ["EXAMINATION TIMETABLE REPORT", ""]
    lines += format_section("Input errors", results["errors"])
    lines += format_section("Clashes", [format_clash(c) for c in results["clashes"]])
    lines += format_section(
        "Courses with clashes", [f"Course {c}: {n}" for c, n in sorted(per_course.items())]
    )
    lines += format_section(
        "Students with clashes", [f"Student {s}: {n}" for s, n in sorted(per_student.items())]
    )
    lines += format_section(
        "Rooms over capacity", [format_over_capacity(p) for p in results["over_capacity"]]
    )
    lines += format_section(
        "Rooms booked twice",
        [
            f"DOUBLE BOOKED: {room} {' '.join(courses)} ({day} {session})"
            for room, day, session, courses in results["double_booked"]
        ],
    )
    lines += format_section(
        "Heavy days",
        [
            f"HEAVY DAY: {student} {' '.join(courses)} ({day})"
            for student, day, courses in results["heavy_days"]
        ],
    )
    lines += format_section(
        "Consecutive papers",
        [
            f"CONSECUTIVE: {student} {morning} {afternoon} ({day})"
            for student, day, morning, afternoon in results["consecutive"]
        ],
    )
    lines += format_section("Suggested moves", [format_move(m) for m in results["moves"]])
    lines += format_section(
        "Courses that could not be placed",
        [f"No valid slot for {course}" for course in results["unplaced"]],
    )
    return "\n".join(lines)


def write_problems(path, results):
    """Write one CSV row for every input error and problem found."""
    rows = [("input error", "", "", "", "", "", error) for error in results["errors"]]
    for student, first, second, day, session in results["clashes"]:
        rows.append(("clash", student, f"{first} {second}", "", day, session, ""))
    for course, room, enrolled, capacity in results["over_capacity"]:
        details = f"{enrolled}/{capacity}"
        rows.append(("over capacity", "", course, room, "", "", details))
    for room, day, session, courses in results["double_booked"]:
        rows.append(("double booked", "", " ".join(courses), room, day, session, ""))
    for student, day, courses in results["heavy_days"]:
        rows.append(("heavy day", student, " ".join(courses), "", day, "", ""))
    for student, day, morning, afternoon in results["consecutive"]:
        courses = f"{morning} {afternoon}"
        rows.append(("consecutive", student, courses, "", day, "AM and PM", ""))

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["problem", "student", "courses", "room", "date", "session", "details"]
        )
        writer.writerows(rows)


def write_timetable(path, timetable):
    """Write a timetable to CSV in the same format as timetable.csv."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["course", "date", "session", "room"])
        for course, place in sorted(timetable.items()):
            writer.writerow([course, *place])
