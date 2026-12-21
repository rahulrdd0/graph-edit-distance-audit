"""Audit unit-cost graph edit distance and path validity on tiny graphs.

Exhaustively enumerates partial injective node maps and uses endpoint
multiplicities to compute the minimum edge insertion/deletion cost.
All graphs are synthetic; node/edge substitutions cost zero. The suite
is intentionally small, not representative of real-world graph workloads.

AI assistance: OpenAI Codex helped implement and test this audit.
"""
import csv
import sys
from collections import Counter
from itertools import combinations, permutations, product

import networkx as nx


def endpoint_pair(graph, u, v):
    return (u, v) if graph.is_directed() else tuple(sorted((u, v)))


def graph_family(cls):
    """Enumerate graphs on zero, one or two nodes, including parallel loops."""
    for size in range(3):
        slots = (list(product(range(size), repeat=2)) if cls().is_directed()
                 else [(u, v) for u in range(size) for v in range(u, size)])
        limits = [
            range(3) if cls().is_multigraph() and u == v else range(2)
            for u, v in slots
        ]
        for counts in product(*limits):
            graph = cls()
            graph.add_nodes_from(range(size))
            for (u, v), count in zip(slots, counts):
                for _ in range(count):
                    graph.add_edge(u, v)
            yield graph


def partial_maps(g, h, rooted):
    """Include every injective partial map, optionally requiring 0 -> 0."""
    for size in range(min(len(g), len(h)) + 1):
        for left in combinations(g, size):
            for right in permutations(h, size):
                mapping = dict(zip(left, right))
                if not rooted or mapping.get(0) == 0:
                    yield mapping


def exact_distance(g, h, rooted):
    """Compute the optimum without using NetworkX's edit-distance solver."""
    best = float("inf")
    target = Counter(endpoint_pair(h, u, v) for u, v in h.edges())
    for mapping in partial_maps(g, h, rooted):
        matched_source = Counter(
            endpoint_pair(h, mapping[u], mapping[v])
            for u, v in g.edges()
            if u in mapping and v in mapping
        )
        retained = (matched_source & target).total()
        node_cost = len(g) + len(h) - 2 * len(mapping)
        edge_cost = g.number_of_edges() + h.number_of_edges() - 2 * retained
        best = min(best, node_cost + edge_cost)
    return best


def edge_identity(graph, edge):
    return endpoint_pair(graph, *edge[:2]) + tuple(edge[2:])


def valid_path(g, h, nodes, edges, cost, rooted):
    """Check edge keys, endpoint mapping, coverage, and unit operation cost."""
    if (None, None) in nodes or (None, None) in edges:
        return False
    if Counter(u for u, _ in nodes if u is not None) != Counter(iter(g.nodes)):
        return False
    if Counter(v for _, v in nodes if v is not None) != Counter(iter(h.nodes)):
        return False
    mapping = {u: v for u, v in nodes if u is not None and v is not None}
    if rooted and mapping.get(0) != 0:
        return False
    for graph, index in ((g, 0), (h, 1)):
        seen = Counter(
            edge_identity(graph, pair[index])
            for pair in edges if pair[index] is not None
        )
        required = Counter(edge_identity(graph, e) for e in graph.edges)
        if seen != required:
            return False
    for source, target in edges:
        if source is not None and target is not None:
            u, v = source[:2]
            if u not in mapping or v not in mapping:
                return False
            if endpoint_pair(h, mapping[u], mapping[v]) != endpoint_pair(h, *target[:2]):
                return False
    total = sum(u is None or v is None for u, v in nodes)
    total += sum(e is None or f is None for e, f in edges)
    return total == cost


def audit():
    for cls in (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph):
        graphs = list(graph_family(cls))
        for rooted in (False, True):
            cases = wrong = invalid = false_zero = 0
            for g, h in product(graphs, repeat=2):
                if rooted and (not g or not h):
                    continue
                expected = exact_distance(g, h, rooted)
                paths = nx.optimize_edit_paths(g, h, roots=(0, 0) if rooted else None)
                best = min(paths, key=lambda path: path[2], default=None)
                cases += 1
                if best is None:
                    wrong += 1
                    invalid += 1
                    continue
                nodes, edges, observed = best
                wrong += observed != expected
                false_zero += observed == 0 < expected
                invalid += not valid_path(g, h, nodes, edges, observed, rooted)
            yield cls.__name__, int(rooted), cases, wrong, false_zero, invalid


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("graph", "rooted", "cases", "wrong_distance",
                     "false_zero", "invalid_path"))
    writer.writerows(audit())
