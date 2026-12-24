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
