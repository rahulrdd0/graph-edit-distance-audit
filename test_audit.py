"""Run with python -m unittest -v on the pinned environment."""

import csv
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

import networkx as nx

from audit import audit, cases, check, exact


class TestReference(unittest.TestCase):
    def test_empty_and_repeated_edges(self):
        self.assertEqual(exact((), (), False), 0)
        self.assertEqual(exact(("transfer", "transfer"), ("transfer",), False), 1)
        self.assertEqual(exact(("refund", "transfer"), ("transfer", "refund"), True), 0)

    def test_weighted_costs(self):
        self.assertEqual(exact((), ("refund",), True), 1.5)
        self.assertEqual(exact(("transfer",), (), True), 0.75)
        self.assertEqual(exact(("transfer",), ("refund",), True), 0.5)
        # Deleting and reinserting costs less than a direct substitution.
        self.assertEqual(exact(("transfer",), ("reversal",), True), 1.75)

    def test_unit_cost_closed_form(self):
        # Equal labels can pair for free. Each other edit consumes at
        # most one leftover element from each side.
        for left, right in product(cases(nx.MultiGraph), repeat=2):
            overlap = (Counter(left) & Counter(right)).total()
            self.assertEqual(exact(left, right, False), max(len(left), len(right)) - overlap)

    def test_audit_detects_missing_operations_even_at_zero_cost(self):
        sample = ("refund",)
        self.assertEqual(check(nx.Graph, True, False, sample, sample), (0, 0, False))

    def test_versioned_results(self):
        with Path(__file__).with_name("results.csv").open(newline="") as file:
            rows = list(csv.reader(file))[1:]
        self.assertEqual(len(rows), 16)
        self.assertEqual(sum(int(row[3]) for row in rows), 3328)
        self.assertEqual([list(map(str, row)) for row in audit()], rows)


if __name__ == "__main__":
    unittest.main()
