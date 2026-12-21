# When a graph changes but the edit distance stays zero

[![Reproduce benchmark](https://github.com/rahulrdd0/graph-edit-distance-audit/actions/workflows/reproduce.yml/badge.svg?branch=main)](https://github.com/rahulrdd0/graph-edit-distance-audit/actions/workflows/reproduce.yml)

[Versioned benchmark release v0.1.0](https://github.com/rahulrdd0/graph-edit-distance-audit/releases/tag/v0.1.0)

A payment graph may represent several accounts as one entity. A transfer between two of those accounts then becomes a self-loop. If a change detector treats zero graph edit distance as “nothing changed,” can it miss a new transfer?

This repository checks the minimum graph edit cost and the operations that explain it. All inputs are synthetic. It contains three complementary suites, reproduced on NetworkX 3.7:

| Suite | Comparisons | Wrong distance | Invalid path |
| --- | ---: | ---: | ---: |
| [Labeled one-node self-loops](audit.py) | 3,328 | 2,960 | 3,136 |
| [Tiny graphs / fixed roots](small_graph_oracle.py) | 4,952 | 1,698 | 3,336 |
| [Seeded weighted stress cases](weighted_stress.py) | 624 | 213 | 262 |

See [extended validation](VALIDATION.md) and [weighted validation](WEIGHTED_VALIDATION.md) for source snapshots, methodology and qualifications. Suites overlap and should not be treated as independent samples.

## Try one example

```python
import networkx as nx

before = nx.DiGraph()
before.add_node("account")
after = before.copy()
after.add_edge("account", "account")

roots = ("account", "account")
print(nx.graph_edit_distance(before, after, roots=roots))  # 0.0 on NetworkX 3.7
print(list(nx.optimize_edit_paths(before, after, roots=roots)))
# [([('account', 'account')], [], 0.0)]
```

The node is fixed in both snapshots. One edge insertion costs **1**. The returned path has no edge operations and reports **0**.

## Results on NetworkX 3.7

| Node matching | Cases | Wrong distance | Incomplete or inconsistent path |
| --- | ---: | ---: | ---: |
| Free | 1,664 | 1,392 | 1,480 |
| Fixed root | 1,664 | 1,568 | 1,656 |
| **Total** | **3,328** | **2,960** | **3,136** |

Every wrong distance was a false zero. In another 176 cases the numeric cost was correct but the path omitted edges. For example, identical loops can match for free and still need to appear in the path.

These counts describe deliberately selected boundary cases. They cannot estimate production error rates, fraud prevalence or financial losses. The benchmark does not classify transactions.

## Reproduce

The recorded run used Python 3.12.16. From the repository root, run the following in a fresh virtual environment.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python audit.py > observed.csv
diff -u results.csv observed.csv
python small_graph_oracle.py > observed_small.csv
diff -u small_graph_results.csv observed_small.csv
python weighted_stress.py > observed_weighted.csv
diff -u weighted_stress_results.csv observed_weighted.csv
```

A clean diff reproduces the [recorded results](results.csv). The tests check the reference calculation and the recorded 3.7 behavior. To evaluate a different build, run `python audit.py` in that environment and compare the counts. A build that addresses all identified failures in a given suite should produce zero in its failure columns.

GitHub Actions runs these checks on a hosted Linux runner with Python 3.12 and the pinned dependencies. A passing run confirms that the benchmark reproduces the stored baseline; it does **not** mean that the audited GED solver is correct or that a third party has reviewed the findings. [View workflow runs](https://github.com/rahulrdd0/graph-edit-distance-audit/actions/workflows/reproduce.yml).

## How the one-node audit works

- Each graph has one node. Simple graphs have zero or one loop. Multigraphs have up to three loops. Labels are transfer, refund and reversal. The generator includes repeated labels and enumerates each multiset once.
- All ordered pairs are tested on directed and undirected graphs, with and without a fixed root, under unit and weighted costs. Weighted costs include a case where deletion plus insertion beats direct substitution.
- The [reference calculation](audit.py) enumerates every partial pairing of loops. It can delete an edge, pair it with any unused edge, or insert leftover edges. Node substitution is free. Under unit costs, a second check uses the larger loop count minus the number of matching labels with multiplicity.
- The audit takes the lowest-cost path from `nx.optimize_edit_paths`. It checks that each original and target edge appears exactly once, that both nodes match, and that the listed edits add up to the reported cost. The CSV uses `rooted=1` for a fixed root.

## Reuse and independent reproduction

The benchmark code is licensed under [BSD 3-Clause](LICENSE). If you run the tests on another build, or find a discrepancy in the independent reference, please report the versions and a minimal example in [Issues](https://github.com/rahulrdd0/graph-edit-distance-audit/issues). No confidential or production data is needed.

To share an independent reproduction, open an issue with the following details:

- Benchmark release or commit SHA and NetworkX, Python, NumPy and SciPy versions.
- Operating system and command(s) used.
- Which suite(s) ran, whether the CSV comparisons matched, and any relevant differing rows or minimal examples.
- Any limitations or modifications to the cost or endpoint convention.

Reports of matching results and discrepancies are both welcome. Please omit private or production data.

For a stable software citation, refer to *Graph Edit Distance Audit*, version 0.1.0 (2026), maintained at [rahulrdd0/graph-edit-distance-audit](https://github.com/rahulrdd0/graph-edit-distance-audit/releases/tag/v0.1.0), commit `72c13b6bdfd264f93b4a5aca09057d26d9e2005b`. Cite the exact version or commit you used.

**AI assistance** — OpenAI Codex helped develop the examples, implementation, tests and documentation, and ran the benchmark.
