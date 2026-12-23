"""Tests for loader.py. The first test is an example; add the rest yourselves."""

from loader import normalise_course


def test_course_code_loses_spaces_and_becomes_upper_case():
    assert normalise_course(" csm 251 ") == "CSM251"
