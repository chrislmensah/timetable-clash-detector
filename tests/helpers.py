"""Shared by several test files."""

from pathlib import Path

from loader import load_registrations, load_rooms, load_timetable

SAMPLES = Path(__file__).parent.parent / "samples"


def load_sample(name):
    """Return (registrations, rooms, timetable) for one sample folder."""
    folder = SAMPLES / name
    rooms, _ = load_rooms(folder / "rooms.csv")
    timetable, _ = load_timetable(folder / "timetable.csv", rooms)
    registrations, _ = load_registrations(folder / "registrations.csv", timetable)
    return registrations, rooms, timetable
