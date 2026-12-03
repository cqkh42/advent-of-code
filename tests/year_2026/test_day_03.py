import pytest

from aoc_cqkh42.year_2026 import day_03


@pytest.fixture
def solution_a():
    return day_03.Solution("""
#.#.#
.....
#.#.#
.....
#.#.#
""")


b_problems = (
    ("""#...#
.....
.....
.....
#...#""", 1),
    (""".#...
....#
.....
#....
...#.""", 1),
    ("""..#..
.....
#...#
.....
..#..""", 1),
    ("""....#..
.......
#......
.......
......#
.......
..#....""", 1),
    ("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""", 6),
    ("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""", 6),
    ("""#.###
.##.#
##.##
.#.#.
.##.#""", 5),
    ("""#######
#######
#######
#######
#######
#######
#######""", 196)
)

def test_part_a(solution_a):
    assert solution_a.part_a() == 5

@pytest.mark.parametrize(["data", "answer"], b_problems)
def test_part_b(data, answer):
    solution = day_03.Solution(data)
    assert solution.part_b() == answer

"""
.#...
....#
.....
#....
...#.
"""