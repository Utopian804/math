from pathlib import Path
from itertools import combinations
from time import perf_counter
from functools import reduce
from operator import and_
import hashlib
import sys
import numpy as np

base = Path(sys.argv[1])
def read_array(name):
    data = (base / name).read_bytes()
    rows = [tuple(map(int, s.split())) for s in data.splitlines()]
    assert all(len(row) == len(rows[0]) and set(row) <= {0, 1} for row in rows)
    print(name, len(rows), len(rows[0]), hashlib.sha256(data).hexdigest())
    return rows
def direct_check(rows, k):
    counter = 0
    for i,j,l in combinations(range(k),3):
        seen = {(r[i], r[j], r[l]) for r in rows}
        if len(seen) != 8:
            raise ValueError((i,j,l,seen))
        counter += 1
    return counter
rows = read_array("CA_18_3_20_2.txt")
print("18x20 triples", direct_check(rows, 20))
upper = read_array("CA_19_3_22_2.txt")
print("19x21 triples", direct_check(upper, 21))
n, k = len(rows), len(rows[0])
allrows = (1<<n)-1
allx = np.arange(0, 1<<n, 2, dtype=np.uint32)
all_candidates = (1<<len(allx))-1
cols = [sum((r[j] ^ rows[0][j])<<i for i,r in enumerate(rows)) for j in range(k)]
def pieces(a, b):
    return (a & b, a & (allrows ^ b), (allrows ^ a) & b, allrows ^ (a|b))
def splits(mask, values):
    proj = mask & values
    return (proj != 0) & (proj != mask)
start=perf_counter()
pair_ok = {}
for i,j in combinations(range(k),2):
    ok=reduce(and_, (splits(mask, allx) for mask in pieces(cols[i], cols[j])))
    pair_ok[i,j]=int.from_bytes(np.packbits(ok, bitorder="little").tobytes(),"little")
def bits(v):
    while v:
        x = v & -v
        yield x.bit_length()-1
        v ^= x
def three_ok(a,b,c):
    return all(0 < (c&m) < m for m in pieces(a,b))
def extend(core, chosen, candidates, left):
    if left==0:
        return chosen
    for p,c in enumerate(candidates):
        if len(candidates)-p < left: break
        suffix = [s for s in candidates[p+1:] if all(three_ok(x,c,s) for x in core+chosen)]
        found=extend(core, chosen+[c], suffix, left-1)
        if found is not None: return found
    return None
for d in range(5):
    core_count=0
    max_candidates=0
    viable_pools=0
    success=None
    for removed in combinations(range(k),d):
        idx=[i for i in range(k) if i not in removed]
        core=[cols[i] for i in idx]
        feasible=reduce(and_, (pair_ok[i,j] for i,j in combinations(idx,2)), all_candidates)
        m=feasible.bit_count()
        core_count+=1
        max_candidates=max(max_candidates,m)
        if m<d+1: continue
        viable_pools+=1
        extensions=extend(core,[],[int(allx[i]) for i in bits(feasible)],d+1)
        if extensions is not None:
            allcols=core+extensions
            candidate=[[int(x>>i&1) for x in allcols] for i in range(n)]
            assert direct_check(candidate,21)==1330
            success=candidate
            (base/"candidate_18x21.txt").write_text("\n".join(" ".join(map(str,r)) for r in candidate)+"\n")
            break
    print("removed",d,"cores",core_count,"max_pool",max_candidates,"pools_with_enough",viable_pools,"solution",success is not None,"seconds",round(perf_counter()-start,3),flush=True)
    if success is not None: break
