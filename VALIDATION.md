# Extended graph edit distance validation (2026-12-20)

The original [one-node audit](README.md) covers labeled self-loops and weighted
costs. The new [tiny-graph audit](small_graph_oracle.py) adds an independent
reference for graphs with zero, one or two nodes. It enumerates all partial
injective node mappings, computes the number of compatible edges by endpoint
multiplicity, and validates the best returned edit path, including parallel
edge keys and endpoint consistency.

## Reproduce

Install the pinned dependencies from the repository root in a fresh Python
environment:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python small_graph_oracle.py > observed_small.csv
diff -u small_graph_results.csv observed_small.csv
```

The recorded run used Python 3.12.16, NetworkX 3.7, NumPy 2.3.5, and SciPy
1.17.0. All ten unit tests passed. The new reference tests verify
parallel-edge identity, loop insertion, loop-to-nonloop incompatibility,
symmetry, and the zero-distance/isomorphism equivalence across the free
mapping cases. No external datasets are used.

## Results

The existing one-node benchmark was run against the installed NetworkX 3.7
package and two source snapshots overlaid individually on that same
package in temporary directories. The upstream and PR source files were
retrieved on December 20, 2026.

| Source of similarity.py | Cases | Wrong distance | False zero | Invalid path |
| --- | ---: | ---: | ---: | ---: |
| NetworkX 3.7 | 3,328 | 2,960 | 2,960 | 3,136 |
| NetworkX main | 3,328 | 2,960 | 2,960 | 3,136 |
| NetworkX [PR #8590](https://github.com/networkx/networkx/pull/8590) | 3,328 | 2,960 | 2,960 | 3,136 |

Source identities (Git blob SHA-1 of similarity.py): main
`7d2ba94fbdb7b20ddc63e223cf5c5f8a22b4cfb3`; PR head
`58243780b9ff1398aea11ec905fa68bd3c8bc39e` at commit
`e1f75fd3869d0b06649f9da1395712b48dbd0576`.

For the new tiny-graph audit, all three sources returned the same aggregate
counts:

| Graph type | Comparisons | Wrong distance | False zero | Invalid path |
| --- | ---: | ---: | ---: | ---: |
| Graph | 221 | 38 | 22 | 86 |
| DiGraph | 685 | 188 | 96 | 385 |
| MultiGraph | 925 | 254 | 100 | 547 |
| MultiDiGraph | 3,121 | 1,218 | 428 | 2,318 |
| **Total** | **4,952** | **1,698** | **646** | **3,336** |

The [recorded CSV](small_graph_results.csv) separates fixed-root and free
comparisons. All ordered pairs are included for each graph type; an empty
graph is excluded when both graphs must have a fixed root. Simple graphs
have up to one edge per endpoint pair; multigraphs have up to two parallel
loops at each node but at most one non-loop edge per endpoint pair. Unit
insertion/deletion costs and zero substitution costs are used. The audit
checks a best-cost returned path, not enumeration of every tied path.

These are deliberately constructed boundary cases and cannot estimate
production error rates. The two suites overlap and their counts should not
be interpreted as independent samples. The PR comparison concerns only its
effect on these cases; it does not evaluate all of that PR's objectives.

## Related work

NetworkX [issue #8188](https://github.com/networkx/networkx/issues/8188)
reported a comparison between a graph with loops and an empty graph; its
fix was merged in [PR #8207](https://github.com/networkx/networkx/pull/8207).
The original benchmark also covers retained-node cases, including a fixed
root. The comparison with PR #8590 shows the distinct test coverage, not
that the existing PR should be rejected.

**AI assistance:** OpenAI Codex helped develop the reference, tests and
documentation, and executed the validation. These are local reproduction
results, not independent third-party confirmation or an accepted NetworkX
contribution.
