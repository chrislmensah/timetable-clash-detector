"""Web API: lets other programs get the results as JSON."""

import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI

from checks import find_clashes
from loader import load_registrations, load_rooms, load_timetable


def clashes_to_json(clashes):
    """Return the clashes as a list of dictionaries, ready to send as JSON."""
    return [
        {"student": student, "courses": [first, second], "date": day, "session": session}
        for student, first, second, day, session in clashes
    ]


def create_app(folder):
    """Return the web app, serving the results for one dataset folder."""
    folder = Path(folder)
    rooms, _ = load_rooms(folder / "rooms.csv")
    timetable, _ = load_timetable(folder / "timetable.csv", rooms)
    registrations, _ = load_registrations(folder / "registrations.csv", timetable)

    app = FastAPI(title="Examination Timetable Clash Detector")

    @app.get("/clashes")
    def get_clashes():
        """List every student who has two papers in the same session."""
        return clashes_to_json(find_clashes(registrations, timetable))

    return app


def main():
    """Start the server for the dataset folder given on the command line."""
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: python src/api.py <dataset folder>")
    uvicorn.run(create_app(sys.argv[1]), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
