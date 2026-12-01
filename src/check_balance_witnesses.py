"""Verify the finite extremizers by literal row-pattern counts (standard library)."""
from collections import Counter
from itertools import combinations
from pathlib import Path


def check(rows, lam):
    n, k = len(rows), len(rows[0])
    if n != 4*lam+2 or k != n+1:
        raise ValueError("unexpected dimensions")
    if any(len(r) != k or any(x not in (0,1) for x in r) for r in rows):
        raise ValueError("nonrectangular or nonbinary array")
    weights = [sum(c) for c in zip(*rows)]
    if sum(2*w != n for w in weights) != 1:
        raise ValueError("expected exactly one unbalanced column")
    histogram = Counter()
    for i,j in combinations(range(k),2):
        counts=Counter((row[i],row[j]) for row in rows)
        values=[counts[a,b] for a in (0,1) for b in (0,1)]
        if min(values)<lam:
            raise ValueError((i,j,values))
        histogram.update(values)
    print(f"lambda={lam} N={n} k={k} weights={dict(sorted(Counter(weights).items()))} "
          f"four-cell counts={dict(sorted(histogram.items()))}")


if __name__ == "__main__":
    root=Path(__file__).resolve().parents[1] / "data"
    for lam,filename in [(1,"column_mixed_1_7.txt"),(2,"column_mixed_2_11.txt"),
                         (3,"column_mixed_3_15_23.txt"),(4,"column_mixed_4_19.txt"),
                         (6,"even_index_six_27.txt"),(8,"even_index_eight_35.txt")]:
        rows=[list(map(int,s.split())) for s in (root/filename).read_text().splitlines() if s.strip()]
        check(rows,lam)
