"""Web API: lets other programs get the results as JSON."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Annotated

import uvicorn
from fastapi import Body, FastAPI, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.exceptions import HTTPException

from checks import (
    find_clashes,
    find_consecutive,
    find_double_booked,
    find_heavy_days,
    find_over_capacity,
)
from loader import (
    check_registrations,
    check_rooms,
    check_timetable,
    label_items,
    load_registrations,
    load_rooms,
    load_timetable,
)
from suggest import suggest_moves

# shown on the Swagger page, ready to try
EXAMPLE = {
    "rooms": [{"room": "LT-1", "capacity": 100}, {"room": "SCB-1", "capacity": 60}],
    "timetable": [
        {"course": "CSM251", "date": "2026-05-12", "session": "AM", "room": "LT-1"},
        {"course": "MATH221", "date": "2026-05-12", "session": "AM", "room": "SCB-1"},
    ],
    "registrations": [
        {"student": "10432", "course": "CSM251"},
        {"student": "10432", "course": "MATH221"},
    ],
}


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


def build_results(registrations, rooms, timetable, input_errors):
    """Run every check and suggestion. Return the full response as a dictionary."""
    moves, unplaced, corrected = suggest_moves(registrations, rooms, timetable)
    placement = ("course", "date", "session", "room")
    return {
        "input_errors": input_errors,
        "clashes": clashes_to_json(find_clashes(registrations, timetable)),
        "room_problems": room_problems_to_json(registrations, rooms, timetable),
        "student_load": student_load_to_json(registrations, timetable),
        "suggestions": name_fields(placement, moves),
        "unplaced": unplaced,
        "corrected_timetable": name_fields(
            placement, [(course, *place) for course, place in sorted(corrected.items())]
        ),
    }


def results_from_folder(folder):
    """Load the three CSV files in a folder and return the full results."""
    folder = Path(folder)
    rooms, room_errors = load_rooms(folder / "rooms.csv")
    timetable, timetable_errors = load_timetable(folder / "timetable.csv", rooms)
    registrations, registration_errors = load_registrations(
        folder / "registrations.csv", timetable
    )
    errors = room_errors + timetable_errors + registration_errors
    return build_results(registrations, rooms, timetable, errors)


def get_rows(data, name):
    """Return one list from the request as labelled rows, or stop with a 400 error."""
    if name not in data:
        raise HTTPException(400, f"Missing list: {name}")
    items = data[name]
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise HTTPException(400, f"{name} must be a list of objects")
    return label_items(name, items)


def results_from_json(data):
    """Check the data sent by another program and return the full results."""
    rooms, room_errors = check_rooms(get_rows(data, "rooms"))
    timetable, timetable_errors = check_timetable(get_rows(data, "timetable"), rooms)
    registrations, registration_errors = check_registrations(
        get_rows(data, "registrations"), timetable
    )
    errors = room_errors + timetable_errors + registration_errors
    return build_results(registrations, rooms, timetable, errors)


def results_from_uploads(uploads):
    """Save the uploaded files in a temporary folder and return the full results."""
    with TemporaryDirectory() as folder:
        for name, upload in uploads.items():
            (Path(folder) / f"{name}.csv").write_bytes(upload.file.read())
        return results_from_folder(folder)


def send_body_error(request, error):
    """Return a 400 when an upload lacks a file or the body is not a JSON object."""
    if request.url.path == "/upload":
        names = [problem["loc"][-1] for problem in error.errors()]
        return JSONResponse({"error": f"Missing file: {', '.join(names)}"}, 400)
    return JSONResponse({"error": "The body must be a JSON object"}, 400)


def send_error(request, error):
    """Return any other error as {"error": message}."""
    messages = {
        404: f"Unknown address: {request.url.path}",
        405: f"{request.method} is not allowed for {request.url.path}",
    }
    message = messages.get(error.status_code, error.detail)
    return JSONResponse({"error": message}, error.status_code, error.headers)


def create_app(folder):
    """Return the web app, serving the results for one dataset folder."""
    results = results_from_folder(folder)
    app = FastAPI(title="Examination Timetable Clash Detector")
    app.add_exception_handler(HTTPException, send_error)
    app.add_exception_handler(RequestValidationError, send_body_error)

    @app.get("/", include_in_schema=False)
    def open_swagger():
        """Send visitors from the home address to the Swagger page."""
        return RedirectResponse("/docs")

    @app.post("/check", responses={"4XX": {"description": "Invalid request"}})
    def check_data(data: Annotated[dict, Body(examples=[EXAMPLE])]):
        """Check a timetable sent by another program and return all the results."""
        return results_from_json(data)

    @app.post("/upload", responses={"4XX": {"description": "Missing file"}})
    def upload_files(
        rooms: UploadFile, timetable: UploadFile, registrations: UploadFile
    ):
        """Check three uploaded CSV files and return all the results."""
        return results_from_uploads(
            {"rooms": rooms, "timetable": timetable, "registrations": registrations}
        )

    @app.get("/clashes")
    def get_clashes():
        """List every student who has two papers in the same session."""
        return results["clashes"]

    @app.get("/room-problems")
    def get_room_problems():
        """List papers too big for their room and rooms booked twice."""
        return results["room_problems"]

    @app.get("/student-load")
    def get_student_load():
        """List students with over two papers in a day, or papers back to back."""
        return results["student_load"]

    @app.get("/suggestions")
    def get_suggestions():
        """List the suggested moves."""
        return results["suggestions"]

    @app.get("/unplaced")
    def get_unplaced():
        """List courses that still have a problem because no slot works."""
        return results["unplaced"]

    @app.get("/corrected-timetable")
    def get_corrected_timetable():
        """Return the timetable after the suggested moves."""
        return results["corrected_timetable"]

    @app.get("/input-errors")
    def get_input_errors():
        """List the invalid rows that were skipped while loading."""
        return results["input_errors"]

    return app


def main():
    """Start the server for the dataset folder given on the command line."""
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: python src/api.py <dataset folder>")
    uvicorn.run(create_app(sys.argv[1]), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
