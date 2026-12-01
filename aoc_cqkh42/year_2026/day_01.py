#!/usr/bin/python3
"""Solutions for day 1 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/1
"""
__all__ = ["Solution"]

from collections import Counter
import math
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution


class Solution(BaseSolution):
    """Solutions for day 1 of 2026's Advent of Code."""

    def _parse(self) -> Counter[int, int]:
        return Counter(self.numbers).most_common()

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        return math.prod(num for num, _ in self.parsed[:3])

    def part_b(self: Self) -> int:
        """Answer part b.
        """
        return math.prod(num for num, _ in self.parsed[-3:])


if __name__ == "__main__":
    submit_answers(Solution, 1, 2026)
