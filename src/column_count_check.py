"""Count the order-8 pairing family up to row/column permutations and column flips."""
from collections import Counter
from itertools import permutations
from math import factorial, prod

from column_skew_family import construct, skew_hadamard


def line_masks(rows):
    return [sum(bit << i for i, bit in enumerate(col)) for col in zip(*rows)]


def induced_line_group(rows):
    n = len(rows)
    full = (1 << n) - 1
    lines = line_masks(rows)
    labels = {min(mask, mask ^ full): i for i, mask in enumerate(lines)}
    assert len(labels) == len(lines)
    group = set()
    for perm in permutations(range(n)):
        result = []
        for mask in lines:
            moved = sum(1 << perm[i] for i in range(n) if (mask >> i) & 1)
            label = labels.get(min(moved, moved ^ full))
            if label is None:
                break
            result.append(label)
        else:
            group.add(tuple(result))
    return group


def cycle_type(perm):
    unused = set(range(len(perm)))
    cycles = []
    while unused:
        first = min(unused)
        length = 0
        j = first
        while j in unused:
            unused.remove(j)
            length += 1
            j = perm[j]
        cycles.append(length)
    return tuple(sorted(cycles))


def main():
    v = 8
    n = 2 * v - 2
    table = construct(skew_hadamard(v))
    short = [row[1::2] for row in table[:v-2]]
    long = [row[1::2] for row in table[v-2:]]
    group_e, group_f = (induced_line_group(rows) for rows in (short, long))
    e = Counter(cycle_type(p) for p in group_e)
    f = Counter(cycle_type(p) for p in group_f)
    # A pair (a,b) fixes the bijections pi satisfying pi a pi^-1 = b.
    # If they have common cycle type, the count is its centralizer size.
    fixed = 0
    for cycles, count in e.items():
        z = prod(length**freq * factorial(freq)
                 for length, freq in Counter(cycles).items())
        fixed += count * f[cycles] * z
    count, remainder = divmod(fixed, len(group_e) * len(group_f))
    assert remainder == 0
    # Verify by partitioning all 7! pairings into explicit double cosets.
    unseen = set(permutations(range(v - 1)))
    orbit_sizes = []
    while unseen:
        pairing = min(unseen)
        orbit = {tuple(b[pairing[a[j]]] for j in range(v - 1))
                 for a in group_e for b in group_f}
        assert orbit <= unseen
        unseen -= orbit
        orbit_sizes.append(len(orbit))
    assert len(orbit_sizes) == count
    print(f'N={n}, index={(v-2)//2}, pairings={factorial(v-1)}, '
          f'|G_E|={len(group_e)}, |G_F|={len(group_f)}, '
          f'inequivalent_pairings={count}, orbit_sizes={sorted(orbit_sizes)}')


if __name__ == '__main__':
    main()
