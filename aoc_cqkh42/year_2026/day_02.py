#!/usr/bin/python3
"""Solutions for day 2 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/2
"""
__all__ = ["Solution"]

from typing import Self

from collections import Counter
from itertools import pairwise
from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

DISTANCES = {
    (0,0): 6,
    (0,1): 1,
    (0,2): 2,
    (0,3): 3,
    (0,4): 4,
    (0,5): 5,
    (1,0): 5,
    (1,1): 6,
    (1,2): 1,
    (1,3): 2,
    (1,4): 3,
    (1,5): 4,
    (2,0): 4,
    (2,1): 5,
    (2,2): 6,
    (2,3): 1,
    (2,4): 2,
    (2,5): 3,
    (3,0): 3,
    (3,1): 4,
    (3,2): 5,
    (3,3): 6,
    (3,4): 1,
    (3,5): 2,
    (4,0): 2,
    (4,1): 3,
    (4,2): 4,
    (4,3): 5,
    (4,4): 6,
    (4,5): 1,
    (5,0): 1,
    (5,1): 2,
    (5,2): 3,
    (5,3): 4,
    (5,4): 5,
    (5,5): 6,
}


def _walk(route):
    p = pairwise([5] + route)
    counted = Counter(p)
    return sum(DISTANCES[*steps] * count for steps, count in counted.items())
    return sum(DISTANCES[*steps] for steps in pairwise([5] + route))

class Solution(BaseSolution):
    """Solutions for day 2 of 2026's Advent of Code."""

    def _parse(self: Self) -> list[int]:
        colours = {colour: i for i, colour in enumerate("oygbvr")}

        return [colours[colour] for colour in self.input_]

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        return _walk(self.parsed)

    def part_b(self: Self) -> int:
        """Answer part b.
        """
        s = sorted(self.parsed, reverse=True)
        return _walk(s)


if __name__ == "__main__":
    submit_answers(Solution, 2, 2026)
