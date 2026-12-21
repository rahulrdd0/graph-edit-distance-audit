# Weighted graph-edit stress tests (2026-12-20)

The [weighted stress test](weighted_stress.py) complements the one-node and
tiny-graph unit-cost audits. It generates 100 seeded graph pairs for each
of four NetworkX graph types, on zero to three nodes, then runs a fixed-root
case whenever both graphs are nonempty. There are 624 comparisons at seed
20261220. Both node and edge costs are explicitly specified, including
asymmetric substitutions and insertion/deletion costs. Cases are synthetic
and deliberately small; they are not a production error estimate.

For a partial injective node mapping, the reference independently enumerates
edge pairings within compatible endpoint groups and minimizes over node
mappings. Unmapped endpoint edges cannot be substituted. The path validator
checks node/edge coverage, parallel edge keys, mapped endpoints, and the
sum of the specified operation costs. A unit test sets all attributes to
kind 0 and cross-checks the weighted reference against the separate
unit-cost reference over all 4,952 tiny-graph comparisons.

## Reproduce

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python weighted_stress.py > observed_weighted.csv
diff -u weighted_stress_results.csv observed_weighted.csv
```

The reference and benchmark tests passed (14 tests) on Python 3.12.16,
NetworkX 3.7, NumPy 2.3.5 and SciPy 1.17.0. The [pinned results](weighted_stress_results.csv)
are from that environment.

| Solver source | Cases | Wrong distance | False zero | Invalid path |
| --- | ---: | ---: | ---: | ---: |
| Released NetworkX 3.7 | 624 | 213 | 10 | 262 |
| NetworkX main snapshot | 624 | 213 | 10 | 262 |
| [PR #8590](https://github.com/networkx/networkx/pull/8590) head snapshot | 624 | 226 | 10 | 276 |

For comparison, each snapshot's similarity.py was overlaid on an otherwise
unchanged installation of NetworkX 3.7 in a temporary directory.
The source blob identities are in [VALIDATION.md](VALIDATION.md).
The PR is an ongoing effort to address a different search problem;
these figures do not evaluate its full objectives or imply that it should
be rejected.

## An endpoint-consistency question

The following minimal example isolates the structural distinction. A
node mapping cannot make the endpoints of a self-loop distinct.

```python
import networkx as nx

g = nx.Graph()
h = nx.Graph()
g.add_nodes_from([0, 1])
h.add_nodes_from([0, 1])
g.add_edge(0, 0)
h.add_edge(0, 1)
print(list(nx.optimize_edit_paths(g, h, roots=(0, 0))))
```

Under the benchmark's endpoint-preserving edit convention, a self-loop
cannot substitute for an edge between two different nodes; deletion and
insertion cost two. This is an explicit modeling convention in the reference,
not an assertion that upstream maintainers have agreed to a contract change.
NetworkX's existing `test_symmetry_with_custom_matching` instead expects
distance one for a related example with custom attribute matching. That
difference merits human discussion before a solver change is proposed.

If you independently reproduce an observation or find a discrepancy in the
reference, please open an issue in this repository with version information
and minimal code. The benchmark is licensed under BSD 3-Clause.

**AI assistance:** OpenAI Codex helped generate the experiments,
implementation, tests, and documentation, and ran the validation. These
results are local observations, not independent third-party confirmation.
