#!/usr/bin/python3
"""Solutions for day 6 of 2026's Advent of Code.

Read the full puzzle at https://adventofcode.com/2026/day/6
"""
__all__ = ["Solution"]

import itertools
from typing import Self

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution
import networkx as nx

def get_range(start, steps):
    these_options = set()
    for x in range(steps+1):
        y = steps - x
        deltas = [ (x, y),
            (x, -y),
            (-x, y),
            (-x, -y)]
        coords = set((start[0]+x, start[1]+y) for x, y in deltas)
        these_options.update(
            coords
        )
    return these_options

class Solution(BaseSolution):
    """Solutions for day 6 of 2026's Advent of Code."""

    def _parse(self):
        g = nx.Graph()
        for start, *ends in self.line_numbers:
            for end in ends:
                g.add_edge(start, abs(end))
        return g

    def part_a(self: Self, target=2026, known=None) -> int:
        """Answer part a.
        g = nx.Graph()
        for start, *ends in self.line_numbers:
            for end in ends:
                g.add_edge(start, abs(end))
        self.size = len(g) ** 0.5
        for layer in itertools.count():
            if len(g) == 1:
                break
            to_remove = set(node for node, degree in g.degree() if degree < 4)
            sub = g.subgraph(to_remove)
            print(sub)
            for intersection in to_remove.intersection({target, *known}):
                self.layers[intersection] = layer

            g.remove_nodes_from(to_remove)
        print(f"max layer {layer} for size {self.size}")
        return (max(g.nodes))

    
    def part_b(self: Self, known=None, target=1594) -> int:
        """Answer part b.
        """
        g = nx.Graph()
        for start, *ends in self.line_numbers:
            for end in ends:
                g.add_edge(start, abs(end))

        print(g.degree(2026))




        known = known or {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35)
        }

        options = []
        for node in known:
            distance = nx.shortest_path_length(g, node, target)
            print(node, distance)
            could_bes = get_range(known[node], distance)
            options.append(could_bes)
        first, second, third = options
        print(f"{first=}")
        print(f"{second=}")
        print(f"{third=}")
        a = first.intersection(second).intersection(third)
        print(a)
        print(self.layers)
        

        x, y = max(first)


        return None
        return f"{x},{y}"

if __name__ == "__main__":
    submit_answers(Solution, 6, 2026)
