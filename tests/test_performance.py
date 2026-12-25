"""Speed test: a made-up university with 5,000 students, 300 courses and 40 slots."""

import csv
import random
import time

from main import analyse


def write_rows(path, header, rows):
    """Write a header and rows to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def write_large_dataset(folder):
    """Create the three CSV files. The same data is made every time."""
    generator = random.Random(1)
    rooms = [f"R{i}" for i in range(12)]
    slots = [(f"2026-05-{day:02}", s) for day in range(1, 21) for s in ("AM", "PM")]
    # 30 programmes of 10 courses; each student takes 6 from their own programme
    programmes = [[f"P{p}C{c}" for c in range(10)] for p in range(30)]

    write_rows(folder / "rooms.csv", ["room", "capacity"], [(r, 200) for r in rooms])
    write_rows(
        folder / "timetable.csv",
        ["course", "date", "session", "room"],
        [
            (course, *generator.choice(slots), generator.choice(rooms))
            for programme in programmes
            for course in programme
        ],
    )
    write_rows(
        folder / "registrations.csv",
        ["student", "course"],
        [
            (10000 + student, course)
            for student in range(5000)
            for course in generator.sample(programmes[student % 30], 6)
        ],
    )


def test_large_timetable_is_checked_in_under_5_seconds(tmp_path):
    write_large_dataset(tmp_path)
    start = time.perf_counter()
    results = analyse(tmp_path)
    seconds = time.perf_counter() - start
    print(f"\nLarge dataset: {seconds:.2f} seconds, {len(results['clashes'])} clashes")
    assert results["errors"] == []
    assert len(results["corrected"]) == 300
    assert results["clashes"]
    assert seconds < 5
