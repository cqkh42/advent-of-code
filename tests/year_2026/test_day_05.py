import pytest

from aoc_cqkh42.year_2026 import day_05

@pytest.fixture
def buttons():
    return "[9] [*9] [/2] [1->9] [oct] [bksp]"

def test_microwave(buttons):
    microwave = day_05.Microwave(buttons.split(" "))

    microwave.press()
    microwave.press()
    microwave.press()

    seen = {int(num) for num in microwave.seen}

    assert seen == {0,1,2,4,5,8,9,11,13,36,40,49,81,89,99,119,121,143,729,819,891,999}
    assert sum(seen) == 4268
def test_part_a(buttons):
    solution = day_05.Solution(buttons)
    assert solution.part_a() == 4268