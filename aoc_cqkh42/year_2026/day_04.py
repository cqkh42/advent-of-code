#!/usr/bin/python3
"""Solutions for day 4 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/4
"""
__all__ = ["Solution"]

import functools
import itertools
import re
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution


@functools.cache
def get_strings(length, colours):
    if length == 1:
        return list(colours)
    elif length == 2:
        pairs = itertools.product(colours, colours)
        
    else:
        pairs = itertools.product(colours, get_strings(length-1, colours))
    return ["".join(pair) for pair in pairs]

def _solve(phrase):
    unique = tuple([i for i in set(phrase) if i != "?"])
    if not unique:
        return "b"
    if len(unique) == 1:
        return unique[0]
    for size in range(1, len(phrase)+1):
        print(size)
        for option in get_strings(size, unique):
            c = itertools.cycle(option)
            s = "".join(next(c) for _ in range(len(phrase)))
            if all(mine == theirs or theirs == "?" for mine, theirs in zip(s, phrase)):
                return option


class Solution(BaseSolution):
    """Solutions for day 4 of 2026's Advent of Code."""

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        c = (len(_solve(line)) for line in self.lines)
        return sum(c)
        return None
    
    def part_b(self: Self) -> int:
        """Answer part b.
        """
        phrase = self.input_.replace("\n", "")
        print(len(phrase))
        return len(_solve(phrase))
        return None


if __name__ == "__main__":
    submit_answers(Solution, 4, 2026)
