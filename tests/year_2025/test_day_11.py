import pytest
import networkx as nx

from aoc_cqkh42.year_2025 import day_11


@pytest.fixture
def solution_a():
    return day_11.Solution(
        """aaa: you hhh
you: bbb ccc
bbb: ddd eee
ccc: ddd eee fff
ddd: ggg
eee: out
fff: out
ggg: out
hhh: ccc fff iii
iii: out""")


@pytest.fixture
def solution_b():
    return day_11.Solution(
        """svr: aaa bbb
aaa: fft
fft: ccc
bbb: tty
tty: ccc
ccc: ddd eee
ddd: hub
hub: fff
eee: dac
dac: fff
fff: ggg hhh
ggg: out
hhh: out""")
def test_part_a(solution_a):
    assert solution_a.part_a() == 5

def test_part_b(solution_b):
    assert solution_b.part_b() == 2

def test_prune_graph_long_chain():
    graph = nx.DiGraph()
    graph.add_edges_from(
        [(0, 1), (1,2), (2,3)]
    )
    pruned_graph = day_11._prune_graph(graph)
    assert list(pruned_graph.edges) == [(0, 3)]

def test_prune_graph_fork():
    graph = nx.DiGraph()
    graph.add_edges_from(
        [(0, 1), (0,2), (1,3), (2,3), (2,4)]
    )
    pruned_graph = day_11._prune_graph(graph)
    assert sorted(pruned_graph.edges) == [(0,2), (0, 3), (2,3), (2,4),]
    