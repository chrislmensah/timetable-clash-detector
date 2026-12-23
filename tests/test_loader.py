"""Tests for loader.py. The first test is an example."""

from loader import normalise_course


def test_course_code_loses_spaces_and_becomes_upper_case():
    assert normalise_course(" csm 251 ") == "CSM251"


def test_standard_course_code_is_unchanged():
    assert normalise_course("CSM251") == "CSM251"
