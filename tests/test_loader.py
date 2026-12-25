"""Tests for loader.py. The first test is an example."""

from loader import (
    check_registrations,
    check_rooms,
    check_timetable,
    label_items,
    load_registrations,
    load_rooms,
    load_timetable,
    normalise_course,
)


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


ROOMS = {"LT-1": 100, "LT-2": 150}
TIMETABLE_HEADER = "course,date,session,room\n"


def test_valid_timetable_loads_without_errors(tmp_path):
    rows = "csm 251,2026-05-12,AM,LT-1\nMATH221,2026-05-13,PM,LT-2\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    timetable, errors = load_timetable(path, ROOMS)
    assert timetable == {
        "CSM251": ("2026-05-12", "AM", "LT-1"),
        "MATH221": ("2026-05-13", "PM", "LT-2"),
    }
    assert errors == []


def test_unknown_room_is_reported(tmp_path):
    rows = "CSM251,2026-05-12,AM,LT-9\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    timetable, errors = load_timetable(path, ROOMS)
    assert timetable == {}
    assert errors == ["timetable.csv line 2: unknown room 'LT-9'"]


def test_impossible_date_is_reported(tmp_path):
    rows = "CSM251,2026-02-30,AM,LT-1\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    timetable, errors = load_timetable(path, ROOMS)
    assert timetable == {}
    assert errors == ["timetable.csv line 2: invalid date '2026-02-30'"]


def test_unknown_session_is_reported(tmp_path):
    rows = "CSM251,2026-05-12,NIGHT,LT-1\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    timetable, errors = load_timetable(path, ROOMS)
    assert timetable == {}
    assert errors == ["timetable.csv line 2: invalid session 'NIGHT'"]


def test_repeated_course_keeps_the_first_and_reports_the_second(tmp_path):
    rows = "CSM251,2026-05-12,AM,LT-1\nCSM251,2026-05-13,PM,LT-2\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    timetable, errors = load_timetable(path, ROOMS)
    assert timetable == {"CSM251": ("2026-05-12", "AM", "LT-1")}
    assert errors == ["timetable.csv line 3: duplicate course 'CSM251'"]


def test_missing_timetable_file_gives_a_clear_message(tmp_path):
    timetable, errors = load_timetable(tmp_path / "timetable.csv", ROOMS)
    assert timetable == {}
    assert errors == ["timetable.csv: file not found"]


def test_rooms_from_json_use_item_numbers_in_errors():
    items = [{"room": "LT-1", "capacity": 100}, {"room": "LT-2", "capacity": "abc"}]
    rooms, errors = check_rooms(label_items("rooms", items))
    assert rooms == {"LT-1": 100}
    assert errors == ["rooms item 2: invalid capacity 'abc'"]


def test_room_from_json_without_capacity_is_reported():
    rooms, errors = check_rooms(label_items("rooms", [{"room": "LT-1"}]))
    assert rooms == {}
    assert errors == ["rooms item 1: invalid capacity ''"]


def test_timetable_from_json_uses_the_same_rules():
    items = [
        {"course": "csm 251", "date": "2026-05-12", "session": "AM", "room": "LT-1"},
        {"course": "MATH221", "date": "2026-05-12", "session": "AM", "room": "LT-9"},
    ]
    timetable, errors = check_timetable(label_items("timetable", items), ROOMS)
    assert timetable == {"CSM251": ("2026-05-12", "AM", "LT-1")}
    assert errors == ["timetable item 2: unknown room 'LT-9'"]


TIMETABLE = {
    "CSM251": ("2026-05-12", "AM", "LT-1"),
    "MATH221": ("2026-05-13", "PM", "LT-2"),
}
REGISTRATIONS_HEADER = "student,course\n"


def test_valid_registrations_group_courses_by_student(tmp_path):
    rows = "10432,CSM251\n10432,math 221\n10433,CSM251\n"
    path = write_csv(tmp_path, "registrations.csv", REGISTRATIONS_HEADER + rows)
    registrations, errors = load_registrations(path, TIMETABLE)
    assert registrations == {"10432": {"CSM251", "MATH221"}, "10433": {"CSM251"}}
    assert errors == []


def test_unknown_course_is_reported(tmp_path):
    rows = "10432,CSM251\n10433,CSM999\n"
    path = write_csv(tmp_path, "registrations.csv", REGISTRATIONS_HEADER + rows)
    registrations, errors = load_registrations(path, TIMETABLE)
    assert registrations == {"10432": {"CSM251"}}
    assert errors == ["registrations.csv line 3: unknown course 'CSM999'"]


def test_repeated_registration_is_counted_once(tmp_path):
    rows = "10432,CSM251\n10432,CSM251\n"
    path = write_csv(tmp_path, "registrations.csv", REGISTRATIONS_HEADER + rows)
    registrations, errors = load_registrations(path, TIMETABLE)
    assert registrations == {"10432": {"CSM251"}}
    assert errors == []


def test_blank_student_is_reported(tmp_path):
    rows = ",CSM251\n"
    path = write_csv(tmp_path, "registrations.csv", REGISTRATIONS_HEADER + rows)
    registrations, errors = load_registrations(path, TIMETABLE)
    assert registrations == {}
    assert errors == ["registrations.csv line 2: missing student"]


def test_registrations_from_json_use_the_same_rules():
    items = [{"student": 10432, "course": "CSM251"}, {"student": "10433", "course": "X1"}]
    rows = label_items("registrations", items)
    registrations, errors = check_registrations(rows, TIMETABLE)
    assert registrations == {"10432": {"CSM251"}}
    assert errors == ["registrations item 2: unknown course 'X1'"]


def test_blank_room_name_is_reported(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,capacity\n,100\n")
    assert load_rooms(path) == ({}, ["rooms.csv line 2: missing room"])


def test_repeated_room_keeps_the_first_and_reports_the_second(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,capacity\nLT-1,50\nLT-1,70\n")
    assert load_rooms(path) == (
        {"LT-1": 50},
        ["rooms.csv line 3: duplicate room 'LT-1'"],
    )


def test_blank_course_is_reported(tmp_path):
    rows = ",2026-05-12,AM,LT-1\n"
    path = write_csv(tmp_path, "timetable.csv", TIMETABLE_HEADER + rows)
    assert load_timetable(path, ROOMS) == ({}, ["timetable.csv line 2: missing course"])


def test_wrong_column_names_are_reported_once(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "room,size\nLT-1,100\nLT-2,150\n")
    assert load_rooms(path) == ({}, ["rooms.csv: missing column: capacity"])


def test_empty_file_is_reported(tmp_path):
    path = write_csv(tmp_path, "rooms.csv", "")
    assert load_rooms(path) == ({}, ["rooms.csv: missing column: room, capacity"])


def test_file_that_is_not_utf8_is_reported(tmp_path):
    path = tmp_path / "rooms.csv"
    path.write_bytes("room,capacity\nCafé,100\n".encode("latin-1"))
    assert load_rooms(path) == ({}, ["rooms.csv: not saved as UTF-8"])
