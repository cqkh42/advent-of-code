#!/usr/bin/python3
"""Solutions for day 5 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/5
"""
__all__ = ["Solution"]

import functools
import itertools
import re
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution

def _append(value, num):
    return value + str(num)

def _multiply(value, num):
    answer = int(value) * int(num)
    return str(answer)

def _divide(value, num):
    answer = int(value) // int(num)
    return str(answer)

def _push(value, old, new):
    return value.replace(str(old), str(new))

def _oct(value):
    return oct(int(value))[2:]

def _backspace(value):
    if len(value) > 1:
        return value[:-1]
    else:
        return "0"


class Microwave:
    def __init__(self, buttons: list[str]):
        self.value = "0"
        self.seen = set(["0"])
        self.buttons = buttons
        self.functions = self._build_buttons(buttons)

    def _build_buttons(self, buttons):
        funcs = []
        for button in buttons:
            m = button.strip("[]")
            if m[0] == "*":
                funcs.append(functools.partial(_multiply, num=m[1:]))
            elif m[0] == "/":
                funcs.append(functools.partial(_divide, num=m[1:]))
            elif "->" in m:
                old, new = m.split("->")
                funcs.append(functools.partial(_push, old=old, new=new))
            elif m == "oct":
                funcs.append(_oct)
            elif m == "bksp":
                funcs.append(_backspace)
            else:
                funcs.append(functools.partial(_append, num=m))
        return funcs


    def press(self):
        new = set()
        for start in self.seen:
            for func in self.functions:
                result = func(start)
                new.add(result)
        return new




class Solution(BaseSolution):
    """Solutions for day 5 of 2026's Advent of Code."""

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        microwave = Microwave(self.input_.split(" "))
        for _ in range(3):
            new = microwave.press()
            microwave.seen.update(new)
        return sum({int(num) for num in microwave.seen})
    
    def part_b(self: Self) -> int:
        """Answer part b.
        """
        microwave = Microwave(self.input_.split(" "))
        while True:
            new = microwave.press()
            new = {i for i in new if len(i) <= 4}
            new = new.difference(microwave.seen)
            if not new:
                break
            microwave.seen.update(new)
        return sum({int(num) for num in microwave.seen})



if __name__ == "__main__":
    submit_answers(Solution, 5, 2026)
