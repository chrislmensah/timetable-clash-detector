"""Tests for api.py."""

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
