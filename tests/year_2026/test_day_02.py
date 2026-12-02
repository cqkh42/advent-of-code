import pytest

from aoc_cqkh42.year_2026 import day_02


@pytest.fixture
def solution_a():
    return day_02.Solution("roygbv")

@pytest.fixture
def solution_b():
    return day_02.Solution("rybryb")

def test_part_a(solution_a):
    assert solution_a.part_a() == 11

def test_part_b(solution_b):
    assert solution_b.part_b() == 32