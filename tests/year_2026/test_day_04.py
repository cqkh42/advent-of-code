import pytest

from aoc_cqkh42.year_2026 import day_04

phrases = [
    ("rgbrgbrgbr", "rgb"),
    ("?rv", "vr"),
    ("o??v???y", "oyyvy"),
    ("??bg?v??", "bvbg"),
    ("??b?????", "b"),
    ("???", "b"),
    ("yvv", "yvv")
]

@pytest.mark.parametrize(("phrase", "answer"), phrases)
def test_solve(phrase, answer):
    assert day_04._solve(phrase) == answer