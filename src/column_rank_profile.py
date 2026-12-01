"""Verify the rank distinction between the two balanced constructions over Q."""
from argparse import ArgumentParser
from fractions import Fraction

from column_skew_family import construct, skew_hadamard, verify_coverage


def rank_and_essential_columns(rows):
    matrix = [[Fraction(x) for x in row] for row in rows]
    width = len(rows[0])
    pivots = []
    for col in range(width):
        rank = len(pivots)
        source = next((i for i in range(rank, len(matrix)) if matrix[i][col]), None)
        if source is None:
            continue
        matrix[rank], matrix[source] = matrix[source], matrix[rank]
        divisor = matrix[rank][col]
        base = [x / divisor for x in matrix[rank]]
        matrix[rank] = base
        for i, row in enumerate(matrix):
            if i != rank and row[col]:
                factor = row[col]
                matrix[i] = [x - factor * y for x, y in zip(row, base)]
        pivots.append(col)
    free = [col for col in range(width) if col not in pivots]
    # A pivot column is essential iff its RREF row vanishes on all free columns.
    essential = [pivot for i, pivot in enumerate(pivots)
                 if not any(matrix[i][col] for col in free)]
    return len(pivots), essential


def examples(order):
    mixed = construct(skew_hadamard(order))
    mixed[order - 2][0] = 1
    doubled = construct(skew_hadamard(2 * order))
    # Its upper block contains (e_j,-e_j) for the skew input of order 2v.
    reference = [row[1::2] for row in doubled[:2 * order - 2]]
    return reference, mixed


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('order', type=int)
    v = parser.parse_args().order
    n = 2 * v - 2
    for name, binary in zip(('skew core', 'balanced completion'), examples(v)):
        assert verify_coverage(binary, (v - 2) // 2)
        assert all(sum(col) == n // 2 for col in zip(*binary))
        assert len(binary) == n and len(binary[0]) == n + 1
        signs = [[1 - 2 * x for x in row] for row in binary]
        rank, essential = rank_and_essential_columns(signs)
        expected = [] if name == 'skew core' else [0]
        assert (rank, essential) == (n - 1, expected)
        print(f'{name}: rows={n}, columns={n+1}, rank={rank}, '
              f'essential_columns={essential}')
