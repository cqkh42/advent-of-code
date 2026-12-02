#!/usr/bin/python3
"""Solutions for day 2 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/2
"""
__all__ = ["Solution"]

from collections import Counter
import math
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

COLOURS = "roygbv"

def _walk(route):
    indices = [COLOURS.index(colour) for colour in route]
    steps = 0
    for step in indices:
        current = steps % 6
        steps += step - current
        if step <= current:
            steps += 6
    return steps



class Solution(BaseSolution):
    """Solutions for day 2 of 2026's Advent of Code."""

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        return _walk(self.input_)

    def part_b(self: Self) -> int:
        """Answer part b.
        """
        key = COLOURS[0] + COLOURS[-1:0:-1] 
        s = sorted(self.input_, key=lambda x: key.index(x))
        return _walk(s)


if __name__ == "__main__":
    submit_answers(Solution, 2, 2026)
