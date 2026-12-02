"""Finite checks for the preprint. Run with Python 3.8 or later."""

from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ValueError(message)


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def check_design(rows, height, width):
    check(len(rows) == height, "Incorrect number of rows")
    check(all(len(row) == width for row in rows), "Incorrect number of columns")
    check(all(value in (-1, 1) for row in rows for value in row), "Not a sign matrix")
    columns = list(zip(*rows))
    check(all(sum(column) == 0 for column in columns), "Unbalanced column")
    pairs = list(combinations(columns, 2))
    check(all(abs(dot(left, right)) == 2 for left, right in pairs), "Incorrect inner product")
    return len(pairs)


def field_digits(value):
    return value % 3, value // 3 % 3, value // 9


def field_encode(digits):
    return sum((value % 3) * 3**i for i, value in enumerate(digits))


def field_difference(left, right):
    return field_encode(a - b for a, b in zip(field_digits(left), field_digits(right)))


def field_square(value):
    # In F_3[X]/(X^3-X-1), X^3=X+1 and X^4=X^2+X.
    a, b, c = field_digits(value)
    return field_encode((a*a + 2*b*c, 2*a*b + 2*b*c + c*c, b*b + 2*a*c + c*c))


def paley_design_26():
    squares = {field_square(value) for value in range(1, 27)}
    check(len(squares) == 13 and 0 not in squares, "Incorrect square classes")

    def character(value):
        if value == 0:
            return 0
        return 1 if value in squares else -1

    # Delete field row 0. Fill each surviving diagonal with the deleted entry.
    return [
        [character(col if row == col else field_difference(col, row)) for col in range(27)]
        for row in range(1, 27)
    ]


def skew_design_34():
    # Goethals-Seidel array of order 36. R reverses the column coordinates.
    strings = ("+++++----", "+++-++-+-", "++-+-++--", "++++-+++-")
    sequences = [[1 if c == "+" else -1 for c in row] for row in strings]
    a, b, c, d = [[[seq[(j-i) % 9] for j in range(9)] for i in range(9)] for seq in sequences]

    def reversed_columns(matrix):
        return [row[::-1] for row in matrix]

    def negate(matrix):
        return [[-value for value in row] for row in matrix]

    br, cr, dr = map(reversed_columns, (b, c, d))
    btr, ctr, dtr = [reversed_columns(zip(*matrix)) for matrix in (b, c, d)]
    blocks = (
        (a, br, cr, dr),
        (negate(br), a, negate(dtr), ctr),
        (negate(cr), dtr, a, negate(btr)),
        (negate(dr), negate(ctr), btr, a),
    )
    hadamard = [[x for block in band for x in block[i]] for band in blocks for i in range(9)]
    for i in range(36):
        check(hadamard[i][i] == 1, "Skew Hadamard diagonal")
        for j in range(i):
            check(hadamard[i][j] == -hadamard[j][i], "Skew Hadamard symmetry")
            check(dot(hadamard[i], hadamard[j]) == 0, "Hadamard orthogonality")
    first = hadamard[0]
    core = [
        [0 if i == j else first[i]*hadamard[i][j]*first[j] for j in range(1, 36)]
        for i in range(1, 36)
    ]
    return [[core[0][j] if i == j else core[i][j] for j in range(35)] for i in range(1, 35)]


def read_certificate(filename):
    lines = Path(__file__).with_name(filename).read_text(encoding="ascii").splitlines()
    sign = {"+": 1, "-": -1}
    return [[sign[symbol] for symbol in line] for line in lines]


def check_modular_descent():
    # Every rational solution would give primitive integers (x,y,z,d).
    # Mod 9 suffices to check that the equation forces all four to be multiples of 3.
    for target in (11, 14):
        solutions = 0
        for x, y, z, d in product(range(9), repeat=4):
            if (7*x*x + 3*y*y + 21*z*z - target*d*d) % 9:
                continue
            solutions += 1
            check(all(v % 3 == 0 for v in (x, y, z, d)), "Primitive residue solution")
        check(solutions == 3**4, "Unexpected number of residue solutions")


def check_34_run_obstruction():
    for x, y, z, d in product(range(8), repeat=4):
        if (x*x + y*y + z*z - 15*d*d) % 8 == 0:
            check(all(v % 2 == 0 for v in (x, y, z, d)), "Primitive sum of three squares")
    counts = []
    for full in range(37):
        single = 144 - 9*full
        zero = 36 - single - full
        if min(single, zero) >= 0 and full % 4 == 0:
            counts.append((zero, single, full))
    check(counts == [(20, 0, 16)], "Unexpected support counts")
    check((20+1)*10**2 > 180*10, "The projected row would fit its norm bound")


def check_prime_examples():
    examples = ((13, 7), (69, 7), (133, 67), (525, 263))
    for q, p in examples:
        check(q % 4 == 1 and p % 4 == 3 and (q+1) % p == 0 and (q+1) % (p*p) != 0,
              "Incorrect prime valuation")
        residues = {(i*i) % p for i in range(1, p)}
        weights = [r*r for r in range(isqrt(q)+1) if (-1-r*r) % p in residues]
        target = 2*q*(q-1)
        too_small = max(weights)*4*q < target
        modulus = {13: 5, 133: 3}.get(q)
        wrong_residue = (modulus is not None
                         and len({w % modulus for w in weights}) == 1
                         and (target - 4*q*weights[0]) % modulus != 0)
        check(too_small or wrong_residue, "The candidate weights remain feasible")


def ten_row_design():
    # Four disjoint perfect matchings of K6 supply three columns each.
    columns = []
    for center in range(4):
        matching = [(5, center)] + [((center + k) % 5, (center - k) % 5) for k in (1, 2)]
        for edge in matching:
            top = [1 if vertex == center else -1 for vertex in range(4)]
            bottom = [-1 if vertex in edge else 1 for vertex in range(6)]
            columns.append(top + bottom)
    return list(zip(*columns))


def check_projection():
    rows = ten_row_design()
    check_design(rows, 10, 12)
    # Exact Gram-Schmidt on the original rows, independent of the paper's decomposition.
    basis = []
    for row in rows:
        vector = list(map(Fraction, row))
        for other in basis:
            factor = dot(vector, other) / dot(other, other)
            vector = [v - factor * u for v, u in zip(vector, other)]
        if any(vector):
            basis.append(vector)
    check(len(basis) == 9, "Unexpected rank at ten rows")
    squared_norms = [dot(vector, vector) for vector in basis]
    for j in range(12):
        projected = 1 - sum(v[j]**2 / norm for v, norm in zip(basis, squared_norms))
        r = -sum(row[j] for row in rows[:4]) // 2
        check(24 * projected == 7 - r*r, "Projected norm disagrees with the lemma")


def satisfies_obstruction(q):
    if q % 4 in (0, 3):
        for x in range(isqrt(q - 1) + 1):
            remainder = q - 1 - x*x
            if isqrt(remainder)**2 == remainder:
                return False
        return True
    if q % 4 == 1:
        value, exponent = q + 1, 0
        while value % 3 == 0:
            value //= 3
            exponent += 1
        return exponent % 2 == 1
    return False


def main():
    examples = ((26, paley_design_26), (34, skew_design_34))
    for n, construct in examples:
        certificate = read_certificate(f"design-{n}.txt")
        pair_count = check_design(certificate, n, n+1)
        check(construct() == certificate, "Certificate differs from its construction")
        print(f"{n} rows: all {n+1} columns balance and all {pair_count} pairs have absolute inner product 2.")
    check_modular_descent()
    print("Mod 9: both targets checked on all 9^4 residue vectors; no primitive solutions.")
    check_projection()
    print("10 rows: an actual 12-column design has rank 9 and the 12 predicted projection norms.")
    check_34_run_obstruction()
    print("34 rows: the sole support count (20,0,16) violates the projected row bound.")
    check_prime_examples()
    print("The prime restrictions exclude one more column at 50, 274, 530 and 2098 runs.")
    hits = [4*q - 2 for q in range(4, 69) if satisfies_obstruction(q)]
    previously_settled = {14, 18, 22, 30}
    previously_open = sorted(set(hits).difference(previously_settled).union({34, 50}))
    check(len(hits) == 32 and len(previously_open) == 31, "Incorrect finite parameter list")
    print("Previously open in the 2019 paper, now with B(n,2)=n+1 up to 270:")
    print(", ".join(map(str, previously_open)))


if __name__ == "__main__":
    main()
