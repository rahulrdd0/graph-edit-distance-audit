# When a graph changes but the edit distance stays zero

A payment graph may represent several accounts as one entity. A transfer between two of those accounts then becomes a self-loop. If a change detector treats zero graph edit distance as “nothing changed,” can it miss a new transfer?

This benchmark isolates that question in **one-node graphs** using NetworkX 3.7. It checks both the minimum cost and the operations that explain it. All inputs are synthetic.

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
```

A clean diff reproduces the [recorded results](results.csv). The tests check the reference calculation and the recorded 3.7 behavior. To evaluate a different build, run `python audit.py` in that environment and compare the counts. A corrected build should produce zero in the last three columns.

## How the audit works

- Each graph has one node. Simple graphs have zero or one loop. Multigraphs have up to three loops. Labels are transfer, refund and reversal. The generator includes repeated labels and enumerates each multiset once.
- All ordered pairs are tested on directed and undirected graphs, with and without a fixed root, under unit and weighted costs. Weighted costs include a case where deletion plus insertion beats direct substitution.
- The [reference calculation](audit.py) enumerates every partial pairing of loops. It can delete an edge, pair it with any unused edge, or insert leftover edges. Node substitution is free. Under unit costs, a second check uses the larger loop count minus the number of matching labels with multiplicity.
- The audit takes the lowest-cost path from `nx.optimize_edit_paths`. It checks that each original and target edge appears exactly once, that both nodes match, and that the listed edits add up to the reported cost. The CSV uses `rooted=1` for a fixed root.

**AI assistance** — OpenAI Codex helped develop the examples, implementation, tests and documentation, and ran the benchmark.
