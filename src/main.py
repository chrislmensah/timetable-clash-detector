"""Program entry point: load, check, suggest, report."""

import sys
from pathlib import Path

from checks import (
    find_clashes,
    find_consecutive,
    find_double_booked,
    find_heavy_days,
    find_over_capacity,
)
from loader import load_registrations, load_rooms, load_timetable
from report import build_report, write_problems, write_timetable
from suggest import suggest_moves


def analyse_data(registrations, rooms, timetable, errors):
    """Return every problem and suggestion for loaded data in one dictionary."""
    moves, unplaced, corrected = suggest_moves(registrations, rooms, timetable)
    return {
        "errors": errors,
        "clashes": find_clashes(registrations, timetable),
        "over_capacity": find_over_capacity(registrations, rooms, timetable),
        "double_booked": find_double_booked(timetable),
        "heavy_days": find_heavy_days(registrations, timetable),
        "consecutive": find_consecutive(registrations, timetable),
        "moves": moves,
        "unplaced": unplaced,
        "corrected": corrected,
    }


def analyse(folder):
    """Load the three CSV files in a folder and analyse them."""
    folder = Path(folder)
    rooms, room_errors = load_rooms(folder / "rooms.csv")
    timetable, timetable_errors = load_timetable(folder / "timetable.csv", rooms)
    registrations, registration_errors = load_registrations(
        folder / "registrations.csv", timetable
    )
    errors = room_errors + timetable_errors + registration_errors
    return analyse_data(registrations, rooms, timetable, errors)


def run(folder, output):
    """Check one dataset folder, print the report and save it in the output folder."""
    results = analyse(folder)
    report = build_report(results)
    print(report, end="")

    output = Path(output)
    output.mkdir(exist_ok=True)
    (output / "report.txt").write_text(report, encoding="utf-8")
    write_problems(output / "problems.csv", results)
    write_timetable(output / "corrected_timetable.csv", results["corrected"])


def main():
    """Run the full program on a dataset folder given on the command line."""
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: python src/main.py <dataset folder>")
    run(sys.argv[1], "output")


if __name__ == "__main__":
    main()
