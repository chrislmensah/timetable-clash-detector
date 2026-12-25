"""Compare the Prolog version with the Python version on the same data."""

import shutil
import subprocess
from pathlib import Path

import pytest

from main import analyse
from report import format_clash

PROJECT = Path(__file__).parent.parent
SAMPLES = PROJECT / "samples"

pytestmark = pytest.mark.skipif(
    shutil.which("swipl") is None, reason="SWI-Prolog is not on the PATH"
)


def run_prolog(name):
    """Run timetable.pl on one sample folder and return the lines it prints."""
    result = subprocess.run(
        ["swipl", "src/timetable.pl", f"samples/{name}"],
        cwd=PROJECT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.splitlines()


@pytest.mark.parametrize("name", ["clean", "few", "many"])
def test_prolog_finds_the_same_clashes_as_python(name):
    clashes = analyse(SAMPLES / name)["clashes"]
    lines = run_prolog(name)
    assert f"Clashes: {len(clashes)}" in lines
    assert [line for line in lines if line.startswith("CLASH:")] == [
        format_clash(clash) for clash in clashes
    ]
