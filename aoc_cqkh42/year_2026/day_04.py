#!/usr/bin/python3
"""Solutions for day 4 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/4
"""
__all__ = ["Solution"]

import functools
import itertools
import re
from typing import Self

import more_itertools
from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

def test_chunks(phrase, size):
    chunks = more_itertools.chunked(phrase, size)
    flipped = itertools.zip_longest(*chunks, fillvalue="?")
    for column in flipped:
        u = set(column)
        u.add("?")
        if len(u) > 2:
            return False
    return True

def _solve(phrase):
    for size in range(1, len(phrase) + 1):
        if test_chunks(phrase, size):
            return size


class Solution(BaseSolution):
    """Solutions for day 4 of 2026's Advent of Code."""

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        c = ((_solve(line)) for line in self.lines)
        return sum(c)
    
    def part_b(self: Self) -> int:
        """Answer part b.
        """
        phrase = self.input_.replace("\n", "")
        return (_solve(phrase))


if __name__ == "__main__":
    submit_answers(Solution, 4, 2026)
