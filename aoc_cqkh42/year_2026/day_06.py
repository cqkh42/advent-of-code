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
from math import comb
from collections import deque


def count_shortest_paths(G, source):
    dist = {source: 0}
    sigma = {source: 1}
    q = deque([source])
    while q:
        u = q.popleft()
        for v in G[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                sigma[v] = sigma[u]
                q.append(v)
            elif dist[v] == dist[u] + 1:
                sigma[v] += sigma[u]
    return dist, sigma

def offsets(d, N):
    for k in range(d // 2 + 1):
        c = comb(d, k)
        if c == N:
            return (k, d - k)

def distance_squared(d, N):
    x, y = offsets(d, N)
    return (x**2 + y**2)


class Solution(BaseSolution):
    """Solutions for day 6 of 2026's Advent of Code."""

    def _parse(self) -> nx.Graph:
        g = nx.Graph()
        for start, *ends in self.line_numbers:
            for end in ends:
                g.add_edge(start, abs(end))
        return g

    def part_a(self: Self) -> int:
        """Answer part a.
        """
        g = self.parsed.copy()
        for layer in itertools.count():
            if len(g) == 1:
                break
            to_remove = set(node for node, degree in g.degree() if degree < 4)
            g.remove_nodes_from(to_remove)
            for node in to_remove:
                self.parsed.nodes[node]["layer"] = layer
        self.max_layer = layer

        answer = max(g.nodes)
        self.parsed.nodes[answer]["layer"] = layer



        return answer

    
    def part_b(self: Self) -> int:
        """Answer part b.
        """
        dist, sigma = count_shortest_paths(self.parsed, 2026)

        x_1, y_1 = 47, 30
        x_2, y_2 = 29, 59
        x_3, y_3 = 56, 35

        r_1 = distance_squared(dist[1], sigma[1])
        r_2 = distance_squared(dist[2], sigma[2])
        r_3 = distance_squared(dist[3], sigma[3])

        a = 2 * (x_2 - x_1)
        b = 2 * (y_2 - y_1)
        c = r_1 - r_2 - (x_1**2) + (x_2**2) - (y_1**2) + (y_2**2)
        d = 2 * (x_3 - x_2)
        e = 2 * (y_3 - y_2)
        f = r_2 - r_3 - (x_2**2) + (x_3**2) - (y_2**2) + (y_3**2)

        delta = a*e - b*d

        x = ((c *e) - (b*f))// delta
        y = ((a * f) - (c*d)) // delta

        return f"{x},{y}"

         

if __name__ == "__main__":
    submit_answers(Solution, 6, 2026)
