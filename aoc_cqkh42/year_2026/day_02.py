#!/usr/bin/python3
"""Solutions for day 2 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/2
"""
__all__ = ["Solution"]

from typing import Self

from itertools import pairwise
from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

COLOUR_MAP = {colour: i for i, colour in enumerate("roygbv")}

def _step_distance(step_1: int, step_2: int) -> int:
    if step_2 > step_1:
        return step_2 - step_1
    else:
        return 6 - (step_1 - step_2)

def _walk(route):
    return sum(_step_distance(a, b) for a, b in pairwise([0] + route))

class Solution(BaseSolution):
    """Solutions for day 2 of 2026's Advent of Code."""

    def _parse(self: Self) -> list[int]:
        return [COLOUR_MAP[colour] for colour in self.input_]

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        return _walk(self.parsed)

    def part_b(self: Self) -> int:
        """Answer part b.
        """
        key = [0,5,4,3,2,1]
        s = sorted(self.parsed, key=lambda x: key.index(x))
        return _walk(s)


if __name__ == "__main__":
    submit_answers(Solution, 2, 2026)
