"""Tests for api.py."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api import create_app

SAMPLES = Path(__file__).parent.parent / "samples"


def open_client(name):
    """Return a test client for the API running on one sample folder."""
    return TestClient(create_app(SAMPLES / name))


def test_clashes_are_returned_as_json():
    response = open_client("few").get("/clashes")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == [
        {
            "student": "10432",
            "courses": ["CSM251", "MATH221"],
            "date": "2026-05-12",
            "session": "AM",
        }
    ]


def test_no_clashes_gives_an_empty_list():
    response = open_client("clean").get("/clashes")
    assert response.status_code == 200
    assert response.json() == []


def test_swagger_page_is_available():
    response = open_client("few").get("/docs")
    assert response.status_code == 200
    assert "swagger" in response.text.lower()


def test_room_problems_on_few():
    response = open_client("few").get("/room-problems")
    assert response.status_code == 200
    assert response.json() == {
        "over_capacity": [
            {"course": "CSM281", "room": "LT-2", "enrolled": 180, "capacity": 150}
        ],
        "double_booked": [],
    }


def test_double_booked_rooms_name_their_fields():
    problems = open_client("many").get("/room-problems").json()
    assert len(problems["double_booked"]) == 3
    assert problems["double_booked"][0] == {
        "room": "Great Hall",
        "date": "2026-05-14",
        "session": "PM",
        "courses": ["CSM281", "PHY151"],
    }


def test_student_load_on_few():
    response = open_client("few").get("/student-load")
    assert response.status_code == 200
    load = response.json()
    assert load["heavy_days"] == []
    assert len(load["consecutive"]) == 1
    assert set(load["consecutive"][0]) == {"student", "date", "am_course", "pm_course"}


def test_heavy_days_name_their_fields():
    load = open_client("many").get("/student-load").json()
    assert len(load["heavy_days"]) == 150
    assert set(load["heavy_days"][0]) == {"student", "date", "courses"}


def test_input_errors_come_from_all_three_files():
    errors = open_client("invalid").get("/input-errors").json()
    assert len(errors) == 7
    assert errors[0] == "rooms.csv line 3: invalid capacity 'abc'"


def test_unknown_address_gives_a_json_error():
    response = open_client("few").get("/nothing")
    assert response.status_code == 404
    assert response.json() == {"error": "Unknown address: /nothing"}


def test_wrong_method_gives_a_json_error():
    response = open_client("few").post("/clashes")
    assert response.status_code == 405
    assert response.json() == {"error": "POST is not allowed for /clashes"}


def test_home_address_opens_the_swagger_page():
    response = open_client("few").get("/")
    assert response.status_code == 200
    assert "swagger" in response.text.lower()


def read_api_sample(name):
    """Return the JSON data in one file from samples/api."""
    return json.loads((SAMPLES / "api" / name).read_text(encoding="utf-8"))


def test_suggestions_include_the_move_to_great_hall():
    response = open_client("few").get("/suggestions")
    assert response.status_code == 200
    move = {"course": "CSM281", "date": "2026-05-12", "session": "AM", "room": "Great Hall"}
    assert move in response.json()


def test_unplaced_is_empty_when_every_problem_is_solved():
    response = open_client("few").get("/unplaced")
    assert response.status_code == 200
    assert response.json() == []


def test_corrected_timetable_lists_every_course():
    timetable = open_client("few").get("/corrected-timetable").json()
    assert len(timetable) == 5
    assert set(timetable[0]) == {"course", "date", "session", "room"}


def test_check_returns_the_documented_response():
    response = open_client("clean").post("/check", json=read_api_sample("request.json"))
    assert response.status_code == 200
    assert response.json() == read_api_sample("response.json")


def test_check_rejects_text_that_is_not_json():
    headers = {"Content-Type": "application/json"}
    response = open_client("clean").post("/check", content="not json", headers=headers)
    assert response.status_code == 400
    assert response.json() == {"error": "The body must be a JSON object"}


def test_check_names_a_missing_list():
    data = read_api_sample("request.json")
    del data["rooms"]
    response = open_client("clean").post("/check", json=data)
    assert response.status_code == 400
    assert response.json() == {"error": "Missing list: rooms"}


def test_check_rejects_a_list_that_does_not_contain_objects():
    data = read_api_sample("request.json")
    data["rooms"] = ["LT-1"]
    response = open_client("clean").post("/check", json=data)
    assert response.status_code == 400
    assert response.json() == {"error": "rooms must be a list of objects"}


def test_check_lists_invalid_rows():
    data = read_api_sample("request.json")
    data["rooms"].append({"room": "LT-2", "capacity": "abc"})
    response = open_client("clean").post("/check", json=data)
    assert response.status_code == 200
    assert response.json()["input_errors"] == ["rooms item 3: invalid capacity 'abc'"]


def test_check_only_accepts_post():
    response = open_client("clean").get("/check")
    assert response.status_code == 405
    assert response.json() == {"error": "GET is not allowed for /check"}


def open_sample_files(name):
    """Return the three CSV files of a sample folder, ready to upload."""
    return {
        field: (f"{field}.csv", (SAMPLES / name / f"{field}.csv").read_bytes())
        for field in ("rooms", "timetable", "registrations")
    }


def test_uploaded_files_are_checked():
    response = open_client("clean").post("/upload", files=open_sample_files("few"))
    assert response.status_code == 200
    results = response.json()
    assert results["clashes"][0]["courses"] == ["CSM251", "MATH221"]
    assert results["room_problems"]["over_capacity"][0]["course"] == "CSM281"


def test_mistakes_in_uploaded_files_keep_their_line_numbers():
    response = open_client("clean").post("/upload", files=open_sample_files("invalid"))
    assert response.status_code == 200
    errors = response.json()["input_errors"]
    assert len(errors) == 7
    assert errors[0] == "rooms.csv line 3: invalid capacity 'abc'"


def test_upload_names_a_missing_file():
    files = open_sample_files("few")
    del files["rooms"]
    response = open_client("clean").post("/upload", files=files)
    assert response.status_code == 400
    assert response.json() == {"error": "Missing file: rooms"}
