"""Construct even-index arrays from a Paley core and a smaller Hadamard matrix.

Example: python src/even_paley.py 13 --output data/even_paley_13.txt
Square the field repeatedly with --squares, starting from a prime 1 mod 4.
"""
from argparse import ArgumentParser
from itertools import combinations
from math import isqrt
from pathlib import Path


class Field:
    """Prime field or a quadratic extension, with elements encoded by integers."""

    def __init__(self, prime, parent=None):
        self.parent = parent
        self.order = parent.order ** 2 if parent else prime
        if parent:
            represented = {parent.mul(x, x) for x in range(parent.order)}
            self.nonresidue = next(x for x in range(1, parent.order) if x not in represented)

    def sub(self, x, y):
        if self.parent is None:
            return (x-y) % self.order
        p = self.parent
        n = p.order
        return p.sub(x % n, y % n) + n * p.sub(x // n, y // n)

    def mul(self, x, y):
        if self.parent is None:
            return (x*y) % self.order
        p = self.parent
        n = p.order
        a, b = x % n, x // n
        c, d = y % n, y // n
        ac, bd = p.mul(a, c), p.mul(b, d)
        ad, bc = p.mul(a, d), p.mul(b, c)
        return (p.sub(ac, p.sub(0, p.mul(self.nonresidue, bd)))
                + n*p.sub(ad, p.sub(0, bc)))

    def core(self):
        q = self.order
        squares = {self.mul(x, x) for x in range(1, q)}
        chi = [0] + [1 if x in squares else -1 for x in range(1, q)]
        return [[chi[self.sub(i, j)] for j in range(q)] for i in range(q)]


def is_prime(n):
    return n >= 2 and all(n % i for i in range(2, isqrt(n)+1))


def conference(core):
    q = len(core)
    return [[0] + [1]*q] + [[1] + row for row in core]


def conference_product(c, h):
    # The rows of K=JH are (row 1,-row 0,row 3,-row 2,...).
    k = [h[i+1] if i % 2 == 0 else [-x for x in h[i-1]]
         for i in range(len(h))]
    return [[element for j, s in enumerate(c[i])
             for element in (k[r] if i == j else [s*x for x in h[r]])]
            for i in range(len(c)) for r in range(len(h))]


def initial_hadamard(n):
    if n & (n-1) == 0:
        h = [[1]]
        while len(h) < n:
            h = [row + row for row in h] + [row + [-x for x in row] for row in h]
        return h
    if (n-1) % 4 == 3 and is_prime(n-1):
        p = Field(n-1).core()
        return [[1]*n] + [[-1] + [x + int(i == j) for j, x in enumerate(row)]
                          for i, row in enumerate(p)]
    m = n//2 - 1
    if m % 4 == 1 and is_prime(m):
        return conference_product(conference(Field(m).core()), [[1, 1], [1, -1]])
    raise ValueError(f'no selected elementary construction of order {n}')


def build(core, h):
    q = len(core)
    # Normalize the first column of H, then match the sign classes of its
    # second column to the quadratic character on the nonzero field elements.
    h = [[x*row[0] for x in row] for row in h]
    rows_by_sign = {s: iter([row for row in h if row[1] == s]) for s in (-1, 1)}
    ordered = [next(rows_by_sign[core[i][0]]) for i in range(1, q)]
    signs = []
    for block_sign in (-1, 1):
        for i in range(q):
            e0 = int(i == 0)
            pivot = e0 - block_sign * core[i][0]
            simplex = [a + block_sign*int(i == j) for j, a in enumerate(core[i])]
            t = [1]*(q-3) if i == 0 else ordered[i-1][2:]
            signs.append([pivot, -block_sign] + simplex + [block_sign*x for x in t])
    return [[int(x==-1) for x in row] for row in signs]


def verify(rows, q):
    n, k = 2*q, 2*q-1
    assert len(rows) == n and all(len(r) == k and set(r) <= {0,1} for r in rows)
    packed = [sum(x << i for i, x in enumerate(c)) for c in zip(*rows)]
    assert [p.bit_count() for p in packed] == [q-1] + [q]*(k-1)
    full = (1 << n) - 1
    for x, y in combinations(packed, 2):
        assert min(z.bit_count() for z in (x&y,x&~y,~x&y,full&~(x|y))) >= (q-1)//2


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('prime', type=int)
    parser.add_argument('--squares', type=int, default=0)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not is_prime(args.prime) or args.prime % 4 != 1 or args.squares < 0:
        parser.error('use a prime 1 modulo 4 and a nonnegative number of squarings')
    field = Field(args.prime)
    hadamard = initial_hadamard(field.order-1)
    core = field.core()
    for _ in range(args.squares):
        hadamard = conference_product(conference(core), hadamard)
        field = Field(args.prime, parent=field)
        core = field.core()
    table = build(core, hadamard)
    q = field.order
    verify(table, q)
    if args.output:
        args.output.write_text('\n'.join(' '.join(map(str, r)) for r in table)+'\n',
                               encoding='ascii')
    print(f'q={q}, index={(q-1)//2}, rows={2*q}, columns={2*q-1}, all pairs verified')
