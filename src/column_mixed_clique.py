"""Search for an unbalanced index-lambda, strength-two covering array.

The first column is fixed to have ones on rows 0..2*lambda-1.
All other columns have lambda ones in that set. Fix their first bit to
one modulo complementation, then search the graph of compatible columns.
A witness is directly rechecked. A timeout certifies nothing.
"""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import time


def mask(indices):
    return sum(1 << i for i in indices)


def solve(lam, width, budget):
    n = 4*lam+2
    full = (1 << n)-1
    pivot = (1 << (2*lam))-1
    candidates = []
    for inside in combinations(range(1, 2*lam), lam-1):
        for w in (lam, lam+1, lam+2):
            for outside in combinations(range(2*lam, n), w):
                candidates.append(1 | mask(inside) | mask(outside))
    def compatible(a, b):
        return all(s.bit_count() >= lam for s in
                   (a & b, a & ~b, ~a & b, full & ~(a | b)))
    k = len(candidates)
    neighbors = [0]*k
    for i, a in enumerate(candidates):
        for j in range(i):
            if compatible(a, candidates[j]):
                neighbors[i] |= 1 << j
                neighbors[j] |= 1 << i
    nodes = 0
    start = time.perf_counter()

    def clique(chosen, available):
        nonlocal nodes
        nodes += 1
        if nodes % 1024 == 0 and time.perf_counter()-start > budget:
            raise TimeoutError
        needed = width-1-len(chosen)
        if not needed:
            return chosen
        if available.bit_count() < needed:
            return None
        # Each greedy colour class is an independent set. A clique can
        # use at most one vertex per class, including in each prefix.
        vertices, colours = [], []
        rest = available
        c = 0
        while rest:
            c += 1
            group = rest
            while group:
                bit = group & -group
                i = bit.bit_length()-1
                vertices.append(i)
                colours.append(c)
                rest ^= bit
                group &= ~bit & ~neighbors[i]
        for i, c in zip(reversed(vertices), reversed(colours)):
            if c < needed:
                break
            found = clique(chosen+[i], available & neighbors[i])
            if found is not None:
                return found
            available ^= 1 << i

    # Stabilizing the chosen support, we may permute the 2*lambda rows
    # inside the pivot and all other rows independently. After column
    # flipping, the first other column has one of these three weights.
    starts = {}
    for i, val in enumerate(candidates):
        starts.setdefault(val.bit_count(), i)
    try:
        for i in starts.values():
            answer = clique([i], neighbors[i])
            if answer is not None:
                cols = [pivot]+[candidates[j] for j in answer]
                assert all(compatible(a,b) for a,b in combinations(cols,2))
                return 'found', nodes, [[(a>>r)&1 for a in cols] for r in range(n)]
    except TimeoutError:
        return 'timeout', nodes, None
    return 'exhausted', nodes, None


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('index', type=int, choices=(1,2,3))
    parser.add_argument('width', type=int)
    parser.add_argument('--seconds', type=float,default=30)
    parser.add_argument('--witness', type=Path)
    args = parser.parse_args()
    if args.width < 2:
        parser.error('width must be at least two')
    status,nodes,rows = solve(args.index,args.width,args.seconds)
    print('index',args.index,'width',args.width,'status',status,'nodes',nodes)
    if rows:
        witness = '\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
        if args.witness:
            args.witness.write_text(witness,encoding='ascii')
        else:
            print(witness,end='')
