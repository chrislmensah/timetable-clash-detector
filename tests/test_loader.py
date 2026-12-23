"""Tests for loader.py. The first test is an example."""

from loader import load_rooms, normalise_course


def test_course_code_loses_spaces_and_becomes_upper_case():
    assert normalise_course(" csm 251 ") == "CSM251"


def test_standard_course_code_is_unchanged():
    assert normalise_course("CSM251") == "CSM251"


def write_csv(folder, name, text):
    """Write a small CSV file for a test and return its path."""
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


def test_valid_rooms_file_loads_without_errors(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,capacity\nLT-1,100\nGreat Hall,500\n")
    assert load_rooms(path) == ({"LT-1": 100, "Great Hall": 500}, [])


def test_capacity_that_is_not_a_number_is_reported(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,capacity\nLT-1,100\nLT-2,abc\n")
    rooms, errors = load_rooms(path)
    assert rooms == {"LT-1": 100}
    assert len(errors) == 1
    assert "rooms.csv line 3" in errors[0]


def test_negative_capacity_is_reported(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,capacity\nSCB-1,-5\nLT-1,100\n")
    rooms, errors = load_rooms(path)
    assert rooms == {"LT-1": 100}
    assert len(errors) == 1
    assert "rooms.csv line 2" in errors[0]


def test_missing_rooms_file_gives_a_clear_message(tmp_path):
    rooms, errors = load_rooms(tmp_path / "rooms.csv")
    assert rooms == {}
    assert errors == ["rooms.csv: file not found"]
