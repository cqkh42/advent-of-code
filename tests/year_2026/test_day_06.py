from aoc_cqkh42.year_2026 import day_06

def test_get_range():
    expected = {
        (2, 5),
        (3, 6),
        (4, 7),
        (5, 8),
        (6, 7),
        (7, 6),
        (8, 5),
        (3, 4),
        (4, 3),
        (5, 2),
        (6, 3),
        (7, 4)
    }
    assert day_06.get_range((5,5), 3)== expected
def test_answer():
    instructions =  """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

    solution = day_06.Solution(instructions)
    solution.part_a(target=7)
    answer =  solution.part_b(known={
        1: (11, 20), 2: (10,22), 3: (12, 20),
    }, target=7)
    assert answer == "12,22"
