"""Classify restrictions of six disjoint column pairs to six exceptional rows."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import json
import sys

FULL = 63


def split(x, mask):
    return bool(x & mask) and bool((~x) & mask)


def allowed(pair, other):
    a, b = pair
    return split(other, a & ~b) and split(other, b & ~a)


def orient(a, b):
    return min(tuple(sorted((a, b))), tuple(sorted((FULL ^ a, FULL ^ b))))


def neighbors(first, second):
    return all(allowed(first, x) for x in second) and all(allowed(second, x) for x in first)


def cliques(prefix, candidates, adj):
    if len(prefix) == 6:
        yield tuple(prefix)
        return
    for at, vertex in enumerate(candidates):
        if len(prefix) + len(candidates) - at < 6:
            return
        yield from cliques(prefix + [vertex], [v for v in candidates[at + 1:] if v in adj[vertex]], adj)


def run(path):
    pairs = sorted({
        orient(a, b) for a, b in combinations(range(64), 2)
        if (a & ~b).bit_count() >= 2 and (b & ~a).bit_count() >= 2
    })
    adj = {p: {q for q in pairs if neighbors(p, q)} for p in pairs}
    unclassified = set()
    for outer in [3, 7]:  # a third column must split two disjoint sets: weight 2..4
        candidates = [p for p in pairs if allowed(p, outer)]
        unclassified.update(cliques([], candidates, adj))
    row_maps = [
        [sum(((word >> i) & 1) << perm[i] for i in range(6)) for word in range(64)]
        for perm in permutations(range(6))
    ]
    results = []
    while unclassified:
        sample = min(unclassified)
        orbit = {tuple(sorted(orient(m[a], m[b]) for a,b in sample)) for m in row_maps}
        unclassified.difference_update(orbit)
        external = [x for x in range(32) if all(allowed(p, x) for p in sample)]
        results.append({"pairs": sample, "external": external, "orbit": len(orbit)})
    print("six-row classes", len(results))
    print("pure pairs", Counter(sum(a ^ b == FULL for a,b in r["pairs"]) for r in results))
    Path(path).write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    run(sys.argv[1])
