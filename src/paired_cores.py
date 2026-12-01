"""Enumerate balanced 12-row cores up to signed column and row permutations.

Usage: python src/paired_cores.py data/paired_cores.json
Requires python-igraph. Each new column is normalized to zero on row 0.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

import igraph


ROWS = 12
FULL = (1 << ROWS) - 1
COLUMNS = [word for word in range(0, FULL + 1, 2) if word.bit_count() == 6]


def split(a, b, c):
    cells = (a & b, a & (FULL ^ b), (FULL ^ a) & b, FULL ^ (a | b))
    return all(cell & c and cell & (FULL ^ c) for cell in cells)


def key(columns):
    # Row vertices have color 0; literal vertices color 1. Mate edges uniquely
    # recover column pairs and their endpoints may be swapped independently.
    edges = []
    for j, word in enumerate(columns):
        first = ROWS + 2 * j
        edges.append((first, first + 1))
        edges.extend((r, first + ((word >> r) & 1)) for r in range(ROWS))
    colors = [0] * ROWS + [1] * (2 * len(columns))
    graph = igraph.Graph(n=len(colors), edges=edges)
    canonical = graph.permute_vertices(graph.canonical_permutation(color=colors))
    return tuple(sorted(canonical.get_edgelist()))


def extensions(columns):
    pairs = list(combinations(columns, 2))
    return [
        w for w in COLUMNS
        if all(2 <= (w & c).bit_count() <= 4 for c in columns)
        and all(split(a, b, w) for a, b in pairs)
    ]


def run():
    representatives = [()]
    layers = {}
    for k in range(1, 8):
        next_layer = {}
        for core in representatives:
            for word in extensions(core):
                extended = core + (word,)
                signature = key(extended)
                if signature not in next_layer:
                    next_layer[signature] = extended
        representatives = list(next_layer.values())
        layers[k] = len(representatives)
        print(k, len(representatives), flush=True)
    pools = [extensions(core) for core in representatives]
    histogram = dict(sorted(Counter(map(len, pools)).items()))
    report = {
        "classes_by_width": layers, "extension_pool_sizes": histogram,
        "representatives": [
            {"columns": core, "extensions": pool}
            for core, pool in zip(representatives, pools)
        ],
    }
    Path(sys.argv[1]).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(histogram)


if __name__ == "__main__":
    run()
