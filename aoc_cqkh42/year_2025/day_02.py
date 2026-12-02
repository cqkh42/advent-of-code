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
import math

COMPLEX = re.compile(r"^(\d+)(\1+)$")

@functools.cache
def _single_num(i: int, length: int):
    nums = set()
    start = int("1" + "0" * (i - 1))
    end = int("9" * i)
    for num in range(start, end+1):
        nums.add(int(str(num) * (length // i)))    
    yield from nums


@functools.cache
def repeating(length: int):
    nums = set()
    valid_sizes = (i for i in range(1, (length // 2) + 1) if not length % i)
    for i in valid_sizes:
        nums.update(_single_num(i, length))  
    return nums

class Solution(BaseSolution):
    """Solutions for day 2 of 2025's Advent of Code."""

    def _parse(self: Self) -> Any:
        simple = 0
        all_nums = []
        for start, end in more_itertools.chunked(self.numbers, 2):
            for length in range(len(str(start)), len(str(end)) + 1):
                all_nums.extend(i for i in repeating(length) if i in range(start, abs(end) + 1))

        complex = sum(all_nums)
        for num in all_nums:
            n = str(num)
            if n[:len(n) // 2] == n[len(n) // 2:]:
                simple += num
            
        return simple, complex

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        return (self.parsed[0])

    def part_b(self: Self) -> int:
        """Answer part b."""
        return (self.parsed[1]) 






if __name__ == "__main__":
    submit_answers(Solution, 2, 2025)
