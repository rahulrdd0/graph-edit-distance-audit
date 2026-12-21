"""Tests for the independent tiny-graph reference and path validator."""
import unittest
from itertools import product

import networkx as nx

from small_graph_oracle import exact_distance, graph_family, valid_path


class TestSmallGraphOracle(unittest.TestCase):
    def test_family_sizes(self):
        self.assertEqual([len(list(graph_family(t))) for t in (
            nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph
        )], [11, 19, 22, 40])

    def test_loop_insertion(self):
        g = nx.Graph()
        g.add_node(0)
        h = g.copy()
        h.add_edge(0, 0)
        self.assertEqual(exact_distance(g, h, True), 1)
        self.assertEqual(exact_distance(h, g, True), 1)
        self.assertTrue(valid_path(g, h, [(0, 0)], [(None, (0, 0))], 1, True))
        self.assertFalse(valid_path(g, h, [(0, 0)], [], 0, True))

    def test_parallel_keys(self):
        g = nx.MultiGraph()
        h = nx.MultiGraph()
        for graph in (g, h):
            graph.add_edge(0, 0, key="a")
            graph.add_edge(0, 0, key="b")
        correct = [((0, 0, k), (0, 0, k)) for k in ("a", "b")]
        duplicate = [correct[0], correct[0]]
        self.assertTrue(valid_path(g, h, [(0, 0)], correct, 0, True))
        self.assertFalse(valid_path(g, h, [(0, 0)], duplicate, 0, True))

    def test_loop_cannot_map_to_nonloop(self):
        g = nx.Graph([(0, 0)])
        g.add_node(1)
        h = nx.Graph([(0, 1)])
        self.assertEqual(exact_distance(g, h, False), 2)
        self.assertFalse(valid_path(
            g, h, [(0, 0), (1, 1)], [((0, 0), (0, 1))], 0, False
        ))

    def test_unit_distance_is_symmetric_and_zero_iff_isomorphic(self):
        for cls in (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph):
            graphs = list(graph_family(cls))
            for g, h in product(graphs, repeat=2):
                cost = exact_distance(g, h, False)
                self.assertEqual(cost, exact_distance(h, g, False))
                self.assertEqual(cost == 0, nx.is_isomorphic(g, h))


if __name__ == "__main__":
    unittest.main()
