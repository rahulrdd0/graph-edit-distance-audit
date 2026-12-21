"""Audit NetworkX edit paths for one entity with labeled self-transfers."""

import csv
from collections import Counter
from itertools import combinations_with_replacement, product

import networkx as nx

KINDS = ("transfer", "refund", "reversal")
CLASSES = (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph)


def cost(a, b, weighted):
    if a == b:
        return 0
    if not weighted:
        return 1
    if a is None:
        return 1.5 if b == "refund" else 1
    if b is None:
        return 0.75 if a == "transfer" else 1
    return 3 if "reversal" in (a, b) else 0.5


def exact(left, right, weighted):
    """Enumerate all partial pairings. Node substitution is free."""
    if not left:
        return sum(cost(None, y, weighted) for y in right)
    x, tail = left[0], left[1:]
    best = cost(x, None, weighted) + exact(tail, right, weighted)
    for i, y in enumerate(right):
        rest = right[:i] + right[i + 1:]
        best = min(best, cost(x, y, weighted) + exact(tail, rest, weighted))
    return best


def snapshot(cls, node, labels):
    graph = cls()
    graph.add_node(node)
    for label in labels:
        graph.add_edge(node, node, kind=label)
    return graph


def check(cls, rooted, weighted, left, right):
    g = snapshot(cls, "A", left)
    h = snapshot(cls, "B", right)
    paths = nx.optimize_edit_paths(
        g, h, roots=("A", "B") if rooted else None,
        edge_subst_cost=lambda x, y: cost(x["kind"], y["kind"], weighted),
        edge_del_cost=lambda x: cost(x["kind"], None, weighted),
        edge_ins_cost=lambda y: cost(None, y["kind"], weighted),
    )
    nodes, edges, observed = min(paths, key=lambda path: path[2])
    expected = exact(left, right, weighted)
    valid = (
        nodes == [("A", "B")]
        and Counter(x for x, _ in edges if x is not None) == Counter(list(g.edges))
        and Counter(y for _, y in edges if y is not None) == Counter(list(h.edges))
        and (None, None) not in edges
    )
    if valid:
        total = sum(
            cost(g.edges[x]["kind"] if x else None,
                 h.edges[y]["kind"] if y else None, weighted)
            for x, y in edges
        )
        valid = total == observed
    return expected, observed, valid


def cases(cls):
    limit = 3 if cls().is_multigraph() else 1
    return [s for n in range(limit + 1)
            for s in combinations_with_replacement(KINDS, n)]


def audit():
    for cls, rooted, weighted in product(CLASSES, (False, True), (False, True)):
        rows = [check(cls, rooted, weighted, a, b)
                for a, b in product(cases(cls), repeat=2)]
        yield (cls.__name__, int(rooted), "weighted" if weighted else "unit",
               len(rows), sum(e != o for e, o, _ in rows),
               sum(o == 0 < e for e, o, _ in rows),
               sum(not valid for _, _, valid in rows))


if __name__ == "__main__":
    import sys

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("graph", "rooted", "costs", "cases", "wrong_distance",
                     "false_zero", "invalid_path"))
    writer.writerows(audit())
