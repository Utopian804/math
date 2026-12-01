"""Build a sharp mixed array from an ordinary Hadamard matrix, without search."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

from even_paley import initial_hadamard


def construct(hadamard):
    order = len(hadamard)
    if order < 8 or order % 4:
        raise ValueError("the Hadamard order must be divisible by four and at least eight")
    signs = {1, -1}
    if any(len(row) != order or not set(row) <= signs for row in hadamard):
        raise ValueError("expected a square sign matrix")
    full = (1 << order) - 1
    packed = [sum((x < 0) << i for i, x in enumerate(row)) for row in hadamard]
    if any((x ^ y).bit_count() != order // 2 for x, y in combinations(packed, 2)):
        raise ValueError("input rows are not orthogonal")

    # Make the first row positive and partition the columns by the second.
    packed = [row ^ packed[0] for row in packed]
    split = packed[1]
    # Column zero becomes identically negative on the surviving rows.
    body = [row if row & 1 else full ^ row for row in packed[2:]]
    columns = [sum(((row >> j) & 1) << i for i, row in enumerate(body))
               for j in range(1, order)]
    same = [j-1 for j in range(1, order) if (split >> j & 1) == (split & 1)]
    pivot = columns[same[0]]
    for j in same[1:]:
        # Flip the first positive sign of this column on a negative pivot row.
        eligible = pivot & ~columns[j]
        if not eligible:
            raise ArithmeticError("empty set of admissible rows")
        columns[j] |= eligible & -eligible
    return columns


def verify(columns, order):
    n = order - 2
    index = (order - 4) // 4
    weights = [c.bit_count() for c in columns]
    if (len(columns) != n+1 or weights.count(2*index) != 1 or
            weights.count(n//2) != n):
        raise ValueError("unexpected width or column weights")
    full = (1 << n) - 1
    for x, y in combinations(columns, 2):
        cells = (x & y, x & ~y, ~x & y, full & ~(x | y))
        if min(c.bit_count() for c in cells) < index:
            raise ValueError("insufficient pair coverage")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--order", type=int, help="use a built-in elementary Hadamard seed")
    source.add_argument("--input", type=Path, help="whitespace-separated +1/-1 square matrix")
    source.add_argument("--image", type=Path, help="two-color numerical matrix, one pixel per entry (Pillow)")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.input:
        matrix = [list(map(int, line.split())) for line in args.input.read_text().splitlines()
                  if line.strip()]
    elif args.image:
        from PIL import Image
        with Image.open(args.image) as encoded:
            gray = encoded.convert("L")
            colors = gray.getcolors(maxcolors=2)
            if gray.width != gray.height or not colors or len(colors) != 2:
                parser.error("expected a square image with exactly two distinct gray levels")
            low = min(color for count, color in colors)
            raw = gray.tobytes()
            matrix = [[1 if value == low else -1 for value in raw[i:i+gray.width]]
                      for i in range(0, len(raw), gray.width)]
    else:
        if args.order < 8 or args.order % 4:
            parser.error("use an order divisible by four and at least eight")
        matrix = initial_hadamard(args.order)
    order = len(matrix)
    columns = construct(matrix)
    verify(columns, order)
    if args.output:
        with args.output.open("w", encoding="ascii") as out:
            for i in range(order-2):
                out.write(" ".join(str((col >> i) & 1) for col in columns) + "\n")
    print(f"order={order} index={(order-4)//4} rows={order-2} columns={order-1} all pairs verified")
