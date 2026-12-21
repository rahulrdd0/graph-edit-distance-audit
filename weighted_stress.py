"""Seeded tiny-graph weighted GED stress test, independent of NetworkX GED.

All generated graphs have up to three nodes. This is a sampled diagnostic,
not a general proof of solver correctness or a real-world error estimate.
AI assistance: OpenAI Codex helped implement and run this validation.
"""
import csv
import random
import sys
from collections import defaultdict
from functools import lru_cache

import networkx as nx
from small_graph_oracle import endpoint_pair, partial_maps, valid_path


def subst(a, b):
    if a["kind"] == b["kind"]:
        return 0
    return 3 if (a["kind"], b["kind"]) == (0, 2) else 1


def delete(a):
    return 1 + (a["kind"] == 1)


def insert(a):
    return 1 + (a["kind"] == 2)


def grouping(g, mapped=None):
    groups = defaultdict(list)
    for e in g.edges:
        a, b = e[:2]
        if mapped is not None:
            if a not in mapped or b not in mapped:
                groups[None].append(g.edges[e]["kind"])
                continue
            a, b = mapped[a], mapped[b]
        groups[endpoint_pair(g, a, b)].append(g.edges[e]["kind"])
    return groups


@lru_cache(maxsize=None)
def pair_cost(left, right):
    if not left:
        return sum(insert({"kind": k}) for k in right)
    x, tail = left[0], left[1:]
    best = delete({"kind": x}) + pair_cost(tail, right)
    for i, y in enumerate(right):
        best = min(best, subst({"kind": x}, {"kind": y}) +
                   pair_cost(tail, right[:i] + right[i+1:]))
    return best


def exact_weighted(g, h, rooted):
    target = grouping(h)
    best = float("inf")
    for m in partial_maps(g, h, rooted):
        used = set(m.values())
        cost = sum(subst(g.nodes[u], h.nodes[v]) for u, v in m.items())
        cost += sum(delete(g.nodes[u]) for u in g if u not in m)
        cost += sum(insert(h.nodes[v]) for v in h if v not in used)
        source = grouping(g, m)
        for key in source.keys() | target.keys():
            left = tuple(sorted(source.get(key, ())))
            right = tuple(sorted(target.get(key, ())))
            cost += pair_cost(left, right)
        best = min(best, cost)
    return best


def observed(g, h, rooted):
    paths = nx.optimize_edit_paths(
        g, h, roots=(0, 0) if rooted else None,
        node_subst_cost=subst, node_del_cost=delete, node_ins_cost=insert,
        edge_subst_cost=subst, edge_del_cost=delete, edge_ins_cost=insert,
    )
    return min(paths, key=lambda p: p[2], default=None)


def checked_path(g, h, path, rooted):
    if path is None:
        return False
    nodes, edges, cost = path
    unit = sum(a is None or b is None for a, b in nodes + edges)
    if not valid_path(g, h, nodes, edges, unit, rooted):
        return False
    total = 0
    for pairs, left, right in ((nodes, g.nodes, h.nodes), (edges, g.edges, h.edges)):
        for a, b in pairs:
            total += insert(right[b]) if a is None else (
                delete(left[a]) if b is None else subst(left[a], right[b]))
    return total == cost


def sample_graph(cls, rng):
    g = cls()
    n = rng.randrange(4)
    g.add_nodes_from((u, {"kind": rng.randrange(3)}) for u in range(n))
    for u in range(n):
        for v in range(n) if g.is_directed() else range(u, n):
            for _ in range(rng.randrange(3 if g.is_multigraph() else 2)):
                g.add_edge(u, v, kind=rng.randrange(3))
    return g


def audit(seed=20261220, pairs=100):
    rng = random.Random(seed)
    for cls in (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph):
        cases = wrong = invalid = false_zero = 0
        for _ in range(pairs):
            g, h = sample_graph(cls, rng), sample_graph(cls, rng)
            for rooted in (False, True) if g and h else (False,):
                e = exact_weighted(g, h, rooted)
                p = observed(g, h, rooted)
                d = None if p is None else p[2]
                cases += 1
                wrong += d != e
                false_zero += d == 0 < e
                invalid += not checked_path(g, h, p, rooted)
        yield cls.__name__, cases, wrong, false_zero, invalid


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("graph", "cases", "wrong_distance", "false_zero", "invalid_path"))
    writer.writerows(audit())
