"""Unit checks for the separate weighted reference, not NetworkX GED."""
import unittest
from itertools import product

import networkx as nx
from small_graph_oracle import exact_distance, graph_family
from weighted_stress import exact_weighted, pair_cost, checked_path


class TestWeightedReference(unittest.TestCase):
    def test_asymmetric_edge_costs(self):
        self.assertEqual(pair_cost((0,), (2,)), 3)
        self.assertEqual(pair_cost((2,), (0,)), 1)
        self.assertEqual(pair_cost((1, 1), (1,)), 2)

    def test_root_and_parallel_edges(self):
        g, h = nx.MultiGraph(), nx.MultiGraph()
        g.add_node(0, kind=0)
        h.add_node(0, kind=2)
        g.add_edge(0, 0, key="old", kind=1)
        h.add_edge(0, 0, key="new", kind=1)
        self.assertEqual(exact_weighted(g, h, True), 3)
        self.assertTrue(checked_path(
            g, h, ([(0, 0)], [((0, 0, "old"), (0, 0, "new"))], 3), True
        ))

    def test_loop_to_nonloop_requires_two_edits(self):
        g, h = nx.Graph(), nx.Graph()
        for graph in (g, h):
            graph.add_nodes_from([(0, {"kind": 0}), (1, {"kind": 0})])
        g.add_edge(0, 0, kind=0)
        h.add_edge(0, 1, kind=0)
        self.assertEqual(exact_weighted(g, h, False), 2)
        self.assertFalse(checked_path(
            g, h, ([(0, 0), (1, 1)], [((0, 0), (0, 1))], 0), False
        ))

    def test_weighted_reference_agrees_with_unit_reference(self):
        for cls in (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph):
            graphs = list(graph_family(cls))
            for graph in graphs:
                nx.set_node_attributes(graph, 0, "kind")
                nx.set_edge_attributes(graph, 0, "kind")
            for g, h in product(graphs, repeat=2):
                for rooted in (False, True) if g and h else (False,):
                    self.assertEqual(
                        exact_weighted(g, h, rooted), exact_distance(g, h, rooted)
                    )


if __name__ == "__main__":
    unittest.main()
