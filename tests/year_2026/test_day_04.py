import pytest

from aoc_cqkh42.year_2026 import day_04

phrases = [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
    ("yvv", 3)
]

@pytest.mark.parametrize(("phrase", "answer"), phrases)
def test_solve(phrase, answer):
    assert day_04._solve(phrase) == answer