#!/usr/bin/python3
"""Solutions for day 2 of 2025's Advent of Code.

Read the full puzzle at https://adventofcode.com/2025/day/2
"""
__all__ = ["Solution"]

from typing import Self, Any
import more_itertools
import re
from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution
import functools

COMPLEX = re.compile(r"^(\d+)(\1+)$")

def repeating(length: int):
    nums = set()
    half = length // 2
    for i in range(1, half+1):
        if length % i == 0:
            start = int("1" + "0" * (i - 1))
            end = int("9" * i)
            for num in range(start, end+1):
                nums.add(int(str(num) * (length // i)))
            # we use this as a length
     
    return nums

class Solution(BaseSolution):
    """Solutions for day 2 of 2025's Advent of Code."""

    def _parse(self: Self) -> Any:
        simple = 0
        complex = 0
        for start, end in more_itertools.chunked(self.numbers, 2):
            for num in range(start, abs(end) + 1):
                n = str(num)
                match = COMPLEX.match(n)
                if match:
                    complex += num
                    if len(set(match.groups())) == 1:
                        simple += num
            
        return simple, complex

    @functools.cache
    def part_a(self: Self) -> int:
        """Answer part a.
        """
        a = repeating(4)
        print(a)
        return (self.parsed[0])

    def part_b(self: Self) -> int:
        """Answer part b."""
        return (self.parsed[1]) 






if __name__ == "__main__":
    submit_answers(Solution, 2, 2025)
