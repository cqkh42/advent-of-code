#!/usr/bin/python3
"""Solutions for day 3 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/3
"""
__all__ = ["Solution"]

import functools
import operator
import itertools
import math
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

def pairs(trees):
    return set(frozenset(x) for x in itertools.combinations(trees, 2))

class Solution(BaseSolution):
    """Solutions for day 3 of 2026's Advent of Code."""
    def _parse_line(self: Self, line: str) -> int:
        return set(i for i, char in enumerate(line) if char == "#")

    @functools.cached_property
    def parsed_lines(self):
        return [self._parse_line(line) for line in self.lines]

    @functools.cached_property
    def as_dict(self):
        return dict(enumerate(self.parsed_lines))

    @functools.cached_property
    def line_pairs(self):
        return {index: pairs(line) for index, line in self.as_dict.items()}

    def check_square(self, index):
        return sum(pair in self.line_pairs.get(index + abs(operator.sub(*pair)), set()) for pair in self.line_pairs[index])

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        self.part_a = sum(self.check_square(index) for index in self.as_dict)
        return self.part_a

    def get_coords(self):
        for index, line in self.as_dict.items():
            yield from ((tree, index) for tree in line)
                

    def part_b(self: Self) -> int:
        """Answer part b.
        """
        c = 0

        # print(coords)
        pairs = set(tuple([min(x), max(x)]) for x in itertools.combinations(self.get_coords(), 2))

        tops = ((a, b) for a, b in pairs if b[1] < a[1])
        for (a_x, a_y), (b_x, b_y) in tops:
            x_diff = b_x - a_x
            y_diff = a_y - b_y

            new_a = (a_x +y_diff, a_y+x_diff)
            new_b = (b_x + y_diff, b_y + x_diff)
            c += (new_a, new_b) in pairs

        return c + self.part_a


        #     except ValueError:
        #         print(a, b)
        # return 1


if __name__ == "__main__":
    submit_answers(Solution, 3, 2026)
