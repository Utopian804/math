"""Construct a sharp unbalanced high-index covering from a skew Hadamard matrix.

The CLI uses the explicit power-of-two skew doubling and verifies every
pair by integer bit counts. It also verifies the intermediate design.
"""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path


def skew_hadamard(order):
    if order < 4 or order & (order - 1):
        raise ValueError("this constructor expects a power of two >=4")
    rows = [[1]]
    while len(rows) < order:
        transpose = list(zip(*rows))
        rows = [row + row for row in rows] + [
            [-x for x in row] + list(row) for row in transpose
        ]
    signs = rows[0]
    return [[signs[i]*x*signs[j] for j,x in enumerate(row)]
            for i,row in enumerate(rows)]


def verify_coverage(rows, lam):
    n, k = len(rows), len(rows[0])
    assert all(len(row)==k and set(row)<={0,1} for row in rows)
    masks = [sum(row[j]<<i for i,row in enumerate(rows)) for j in range(k)]
    full = (1<<n)-1
    return min(region.bit_count() for a,b in combinations(masks,2)
               for region in (a&b, a&~b, ~a&b, full&~(a|b))) >= lam


def construct(h):
    v = len(h)
    assert all(len(row)==v and set(row)<={-1,1} for row in h)
    assert all(h[0][i]==1 for i in range(v))
    assert all(h[i][j]+h[j][i]==2*int(i==j)
               for i in range(v) for j in range(v))
    assert all(sum(x*y for x,y in zip(a,b))==0 for a,b in combinations(h,2))
    # Remove first row/column from the normalized skew matrix, set diagonal
    # zero. Choose row 0 of this core as the deleted row in the SSD formula.
    core = [[0 if i==j else h[i+1][j+1] for j in range(v-1)]
            for i in range(v-1)]
    e = [[core[0][j] if i==j else core[i][j] for j in range(v-1)]
         for i in range(1,v-1)]
    ecols = list(zip(*e))
    assert all(sum(c)==0 for c in ecols)
    assert all(abs(sum(x*y for x,y in zip(c,d)))==2
               for c,d in combinations(ecols,2))
    # Multiplying each row by the sign in its first column gives a
    # normalized Hadamard whose remaining columns are balanced.
    f = [[h[i][0]*h[i][j] for j in range(1,v)] for i in range(v)]
    first = [[1]+[bit for value in row for bit in
                 (int(value==-1),int(value==1))] for row in e]
    last = [[0]+[bit for value in row for bit in
                (int(value==-1),int(value==-1))] for row in f]
    return first+last


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('order', type=int, help='a power of two >=4')
    parser.add_argument('--witness', type=Path)
    args = parser.parse_args()
    table = construct(skew_hadamard(args.order))
    lam = (args.order-2)//2
    assert verify_coverage(table,lam)
    assert sum(r[0] for r in table)==2*lam
    assert all(sum(c)==2*lam+1 for c in list(zip(*table))[1:])
    print(f'order={args.order} index={lam} rows={len(table)} '
          f'columns={len(table[0])} unbalanced_columns=1 all_pairs_verified')
    if args.witness:
        args.witness.write_text('\n'.join(' '.join(map(str,r)) for r in table)+'\n',
                                encoding='ascii')
