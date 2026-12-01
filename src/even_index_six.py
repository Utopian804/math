"""Reproduce the width-27 array at index six using only Python's standard library."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

from even_paley import Field, build, initial_hadamard


def masks_of_size(positions, size):
    return [sum(1 << i for i in subset) for subset in combinations(positions, size)]


def compatible(first, second):
    # Two weight-13 columns give all four cells at least six times
    # precisely at Hamming distance 12 or 14.
    return (first ^ second).bit_count() in (12, 14)


def find_clique(neighbors, pool, needed):
    if needed == 0:
        return []
    if pool.bit_count() < needed:
        return None
    # A clique contains at most one vertex per independent color class.
    uncolored = pool
    order = []
    color = 0
    while uncolored:
        color += 1
        available = uncolored
        while available:
            vertex_bit = available & -available
            vertex = vertex_bit.bit_length() - 1
            uncolored ^= vertex_bit
            available &= ~(vertex_bit | neighbors[vertex])
            order.append((vertex, color))
    for vertex, bound in reversed(order):
        if bound < needed:
            return None
        tail = find_clique(neighbors, pool & neighbors[vertex], needed - 1)
        if tail is not None:
            return [vertex] + tail
        pool &= ~(1 << vertex)
    return None


def search():
    q = 13
    rows = build(Field(q).core(), initial_hadamard(q - 1))
    packed = [sum(bit << i for i, bit in enumerate(col)) for col in zip(*rows)]
    pivot = packed[0]
    anchors = packed[2:q+2] + [packed[1]]
    short = [i for i in range(2*q) if pivot & (1 << i)]
    long = [i for i in range(2*q) if not pivot & (1 << i)]
    large_masks = masks_of_size(long, 7)
    candidates = []
    # A balanced column has six ones on the short block and seven on the
    # long block. Its first short-block bit can be fixed by complementation.
    for left in masks_of_size(short[1:], 6):
        for right in large_masks:
            candidate = left | right
            if all(compatible(candidate, anchor) for anchor in anchors):
                candidates.append(candidate)
    neighbors = [0] * len(candidates)
    edges = 0
    for i, first in enumerate(candidates):
        for j in range(i+1, len(candidates)):
            if compatible(first, candidates[j]):
                neighbors[i] |= 1 << j
                neighbors[j] |= 1 << i
                edges += 1
    clique = find_clique(neighbors, (1 << len(candidates)) - 1, 12)
    if clique is None:
        raise RuntimeError("No extension to 27 columns")
    print(f"compatible columns={len(candidates)} edges={edges} clique={len(clique)}")
    columns = [pivot] + anchors + [candidates[i] for i in clique]
    return [[(col >> i) & 1 for col in columns] for i in range(2*q)]


if __name__ == "__main__":
    from check_balance_witnesses import check
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    table = search()
    check(table, 6)
    if args.output:
        args.output.write_text("\n".join(" ".join(map(str, row)) for row in table)+"\n",
                               encoding="ascii")
