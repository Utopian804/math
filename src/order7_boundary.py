"""Find the exact width threshold for 18 rows and an order-seven column action.

Any width >=14 has all column weights in [7,11]. With two 7-row
orbits and four fixed rows, at most two columns can be fixed.
"""
from itertools import combinations
from pathlib import Path
import sys
from verify_prime_orbits import FULL, rotate_word, regions, splits


def main(path):
    words=[]
    fixed=[]
    seen=set()
    for x in range(0,FULL+1,2):
        if x in seen or not 7<=x.bit_count()<=11: continue
        orbit=[x]
        for _ in range(6): orbit.append(rotate_word(orbit[-1],4,2))
        seen.update(orbit)
        if len(set(orbit))==1:
            fixed.append(x)
            continue
        if all(splits(c,regions(a,b)) for a,b,c in combinations(orbit,3)):
            words.append(orbit)
    # For each pair of fixed columns there are comparatively few compatible
    # seven-orbits. Check the remaining pairs without assuming a known seed.
    cases=0
    for f,g in combinations(fixed,2):
        pool=[]
        for orbit in words:
            if not all(splits(c,regions(f,g)) for c in orbit):continue
            if all(splits(f,regions(a,b)) and splits(g,regions(a,b)) for a,b in combinations(orbit,2)):
                pool.append(orbit)
        pair_masks={tuple(orb):set(cell for x,y in combinations(orb,2) for cell in regions(x,y)) for orb in pool}
        for a,b in combinations(pool,2):
            cases+=1
            if not splits(b[0],pair_masks[tuple(a)]) or not splits(a[0],pair_masks[tuple(b)]):continue
            matrix=[f,g]+a+b
            if all(splits(z,regions(x,y)) for x,y,z in combinations(matrix,3)):
                lines=[" ".join(str((col>>r)&1) for col in matrix) for r in range(18)]
                Path(path).write_text("\n".join(lines)+"\n",encoding="utf-8")
                print("width=16", "valid_orbits",len(words),"fixed_candidates",len(fixed),"tested",cases)
                return
    print("No width 16 witness",len(words),len(fixed),cases)
    for f in fixed:
        pool=[orb for orb in words if all(splits(f,regions(a,b)) for a,b in combinations(orb,2))]
        pair_masks=[{cell for x,y in combinations(orb,2) for cell in regions(x,y)} for orb in pool]
        for i,j in combinations(range(len(pool)),2):
            a,b=pool[i],pool[j]
            if not splits(b[0],pair_masks[i]) or not splits(a[0],pair_masks[j]):continue
            arr=[f]+a+b
            if all(splits(z,regions(x,y)) for x,y,z in combinations(arr,3)):
                lines=[" ".join(str((col>>r)&1) for col in arr) for r in range(18)]
                out=Path(path).with_name("order7_width15.txt")
                out.write_text("\n".join(lines)+"\n",encoding="utf-8")
                print("verified width 15",out)
                return
    print("No width 15 witness")


if __name__=="__main__":main(sys.argv[1])
