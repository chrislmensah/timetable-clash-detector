"""Web API: lets other programs get the results as JSON."""

import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.exceptions import HTTPException

from checks import (
    find_clashes,
    find_consecutive,
    find_double_booked,
    find_heavy_days,
    find_over_capacity,
)
from loader import load_registrations, load_rooms, load_timetable


def clashes_to_json(clashes):
    """Return the clashes as a list of dictionaries, ready to send as JSON."""
    return [
        {"student": student, "courses": [first, second], "date": day, "session": session}
        for student, first, second, day, session in clashes
    ]


def name_fields(fields, rows):
    """Turn each row into a dictionary, using the given field names."""
    return [dict(zip(fields, row)) for row in rows]


def room_problems_to_json(registrations, rooms, timetable):
    """Return the over-capacity and double-booked rooms, ready to send as JSON."""
    return {
        "over_capacity": name_fields(
            ("course", "room", "enrolled", "capacity"),
            find_over_capacity(registrations, rooms, timetable),
        ),
        "double_booked": name_fields(
            ("room", "date", "session", "courses"), find_double_booked(timetable)
        ),
    }


def student_load_to_json(registrations, timetable):
    """Return the heavy days and consecutive papers, ready to send as JSON."""
    return {
        "heavy_days": name_fields(
            ("student", "date", "courses"), find_heavy_days(registrations, timetable)
        ),
        "consecutive": name_fields(
            ("student", "date", "am_course", "pm_course"),
            find_consecutive(registrations, timetable),
        ),
    }


def send_error(request, error):
    """Return a 404 or 405 as {"error": message}."""
    messages = {
        404: f"Unknown address: {request.url.path}",
        405: f"{request.method} is not allowed for {request.url.path}",
    }
    message = messages.get(error.status_code, error.detail)
    return JSONResponse({"error": message}, error.status_code, error.headers)


def create_app(folder):
    """Return the web app, serving the results for one dataset folder."""
    folder = Path(folder)
    rooms, room_errors = load_rooms(folder / "rooms.csv")
    timetable, timetable_errors = load_timetable(folder / "timetable.csv", rooms)
    registrations, registration_errors = load_registrations(
        folder / "registrations.csv", timetable
    )
    input_errors = room_errors + timetable_errors + registration_errors

    app = FastAPI(title="Examination Timetable Clash Detector")
    app.add_exception_handler(HTTPException, send_error)

    @app.get("/", include_in_schema=False)
    def open_swagger():
        """Send visitors from the home address to the Swagger page."""
        return RedirectResponse("/docs")

    @app.get("/clashes")
    def get_clashes():
        """List every student who has two papers in the same session."""
        return clashes_to_json(find_clashes(registrations, timetable))

    @app.get("/room-problems")
    def get_room_problems():
        """List papers too big for their room and rooms booked twice."""
        return room_problems_to_json(registrations, rooms, timetable)

    @app.get("/student-load")
    def get_student_load():
        """List students with over two papers in a day, or papers back to back."""
        return student_load_to_json(registrations, timetable)

    @app.get("/input-errors")
    def get_input_errors():
        """List the invalid rows that were skipped while loading."""
        return input_errors

    return app


def main():
    """Start the server for the dataset folder given on the command line."""
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: python src/api.py <dataset folder>")
    uvicorn.run(create_app(sys.argv[1]), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
