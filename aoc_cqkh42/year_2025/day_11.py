#!/usr/bin/python3
"""Solutions for day 11 of 2025's Advent of Code.

Read the full puzzle at https://adventofcode.com/2025/day/1
"""
__all__ = ["Solution"]

import itertools
import math
import shapely

import networkx as nx
from typing import Self, Any
import re
import more_itertools
from dataclasses import dataclass
from collections import defaultdict

from pulp import PULP_CBC_CMD

from aoc_cqkh42 import submit_answers
from aoc_cqkh42.helpers.base_solution import BaseSolution
from aoc_cqkh42.helpers.coords import Coords
import pulp
import string

def _prune_graph_inner(graph, nodes) -> None:
    for node in nodes:
        ins = list(graph.in_edges(node))
        outs = list(graph.out_edges(node))
        for in_ in ins:
            graph.add_edge(in_[0], outs[0][1])
        graph.remove_node(node)
    return graph
        # raise

def _prune_graph(graph: nx.DiGraph) -> nx.DiGraph:
    through_nodes = [node for node in graph if graph.out_degree(node) == 1 and graph.in_degree(node)]
    while through_nodes:
        graph = _prune_graph_inner(graph, through_nodes)
        through_nodes = [node for node in graph if graph.out_degree(node) == 1 and graph.in_degree(node)]
    return graph

class Solution(BaseSolution):
    """Solutions for day 11 of 2025's Advent of Code."""
    LINE_REGEX = re.compile(r"\w{3}")

    def _parse_line(self, line: str):
        return self.LINE_REGEX.findall(line)

    def _parse(self: Self) -> Any:
        graph = nx.DiGraph()

        for input_, *outputs in self.parsed_lines:
            for output in outputs:
                graph.add_edge(input_, output)
        return graph
    def part_a(self: Self) -> int:
        """Answer part a.
        """
        paths = nx.all_simple_paths(self.parsed, source="you", target="out")
        return more_itertools.ilen(paths)


            # return
    def part_b(self: Self) -> int:
        """Answer part b."""
        # graph = _prune_graph(self.parsed)
        # print(self.parsed)
        for node in list(self.parsed):
            ins = [i[0] for i in self.parsed.in_edges(node)]
            outs =[i[1] for i in self.parsed.out_edges(node)]
            if len(ins) == 1 and len(outs) == 1:
                self.parsed.add_edge(ins[0], outs[0])
                self.parsed.remove_node(node)

        for node in self.parsed:
            ins = [i[0] for i in self.parsed.in_edges(node)]
            outs =[i[1] for i in self.parsed.out_edges(node)]
            # print(f"{node}: {ins=}, {outs=}")
        # raise

            # if len(outs) != 1:
            #     raise ValueError(f"Node {node} has more than one outgoing edge. {ins=}, {outs=}")
        # print(len(self.parsed.edges))
        # paths = nx.all_simple_paths(self.parsed, source="svr", target="fft")
        # print(more_itertools.ilen(paths))
        # raise
        # for node in self.parsed:
        #     in_ = nx.has_path(self.parsed, "svr", node)
        #     out = nx.has_path(self.parsed, node, "out")
        #     if not all([in_, out]):
        #         print(node, out, in_)
        # between = nx.all_simple_paths(self.parsed, source="dac", target="fft")
        # print(more_itertools.ilen(between))

        # # other = nx.all_simple_paths(self.parsed, source="fft", target="dac")
        # # print(more_itertools.ilen(other))

        # import matplotlib
        # import matplotlib.pyplot

        # fig = matplotlib.pyplot.figure()
        # nx.draw(self.parsed, with_labels=True, ax=fig.add_subplot())
        # matplotlib.pyplot.show()
        # # matplotlib.use("Agg") 
        # fig.savefig("/home/jack/advent-of-code/graph.png")
                

        



        return 1
        # for node in self.parsed:
        #     if self.parsed.in_degree(node) == self.parsed.out_degree(node):

        # paths = nx.all_simple_paths(self.parsed, source="svr", target="out")
        # return sum("dac" in path and "fft" in path for path in paths)
        # # svr to all nodes is fine
        # print(self.parsed)

        # for node in list(self.parsed):
        #     fft = nx.has_path(self.parsed, "fft", node) or nx.has_path(self.parsed, node, "fft")
        #     dac = fft = nx.has_path(self.parsed, "dac", node) or nx.has_path(self.parsed, node, "dac")
        #     out = nx.has_path(self.parsed, node, "out")
        #     if not all([fft, dac, out]):
        #         self.parsed.remove_node(node)
        # svr_dac = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="svr", target="out"))
        # # dac_fft = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="dac", target="fft"))
        # # fft_out = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="fft", target="out"))
        # #
        # # svr_fft = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="svr", target="fft"))
        # # fft_dac = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="fft", target="dac"))
        # # dac_out = more_itertools.ilen(nx.all_simple_paths(self.parsed, source="dac", target="out"))
        # return

if __name__ == "__main__":
    submit_answers(Solution, 11, 2025)
