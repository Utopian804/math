"""Compare set shifts with the sign construction on the published order-356 image."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path

from PIL import Image

from ordered_hadamard import construct, verify


def read_matrix(path):
    with Image.open(path) as source:
        image = source.convert("L")
    if image.size != (712, 712) or len(set(image.tobytes())) != 2:
        raise ValueError("expected the two-color 712 by 712 archive image")
    pixels = image.tobytes()
    low = min(pixels)
    matrix = []
    for start in range(0, len(pixels), 2 * image.width):
        row = pixels[start:start + image.width]
        following = pixels[start + image.width:start + 2 * image.width]
        if row != following or row[::2] != row[1::2]:
            raise ValueError("an input cell is not a solid two by two square")
        matrix.append([1 if pixel == low else -1 for pixel in row[::2]])
    return matrix


def shifted_columns(matrix):
    # Normalize the first row and column to minus one. Omit them and label
    # the remaining points from zero. Point zero is the point to eliminate.
    blocks = [
        frozenset(r for r, row in enumerate(matrix[1:])
                  if row[j] * matrix[0][j] == row[0] * matrix[0][0])
        for j in range(1, len(matrix))
    ]
    pivot = next(block for block in blocks if 0 in block)
    replacements = 0
    for i in sorted(pivot - {0}):
        old_family = set(blocks)
        for j, block in enumerate(blocks):
            if 0 in block and i not in block:
                target = (block - {0}) | {i}
                if target not in old_family:
                    blocks[j] = target
                    replacements += 1
    columns = [sum(1 << (r - 1) for r in block if r != 0) for block in blocks]
    return columns, replacements


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    matrix = read_matrix(parser.parse_args().image)
    direct = construct(matrix)
    shifted, replacements = shifted_columns(matrix)
    if shifted != direct:
        raise ArithmeticError("the set and sign outputs differ")
    verify(shifted, len(matrix))
    print(f"mixed: 354 rows, {len(shifted)} columns, {replacements} point replacements")
    j = next(j for j, column in enumerate(shifted) if column.bit_count() == 176)
    missing = ((1 << 354) - 1) ^ shifted[j]
    shifted[j] |= missing & -missing
    intersections = Counter((x & y).bit_count() for x, y in combinations(shifted, 2))
    if any(c.bit_count() != 177 for c in shifted) or set(intersections) != {88, 89}:
        raise ArithmeticError("the balanced design failed verification")
    print(f"balanced: {sum(intersections.values())} pairs, intersections {dict(sorted(intersections.items()))}")
