"""Independent orbit enumeration with Python integer bitsets and numpy.

Row labels differ from those of the C programs.  Rows fixed by the group come
first; rows on moving cycles are ordered by time, then by cycle number.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import sys

import numpy as np

FULL=(1<<18)-1


def rotate_word(word, fixed, count):
    step=((word>>fixed)<<count)
    size=18-fixed
    rotating=(step & ((1<<size)-1)) | (step>>size)
    return (word & ((1<<fixed)-1)) | (rotating<<fixed)


def regions(x,y):
    return (x&y, x&(FULL^y), (FULL^x)&y, FULL^(x|y))


def splits(w, cells):
    return all((w & c) and (w & c)!=c for c in cells)


def members(mask):
    while mask:
        low=mask & -mask
        yield low.bit_length()-1
        mask-=low


def run(prime, cycles, j=None, h=None):
    fixed=18-prime*cycles
    pinned=None
    if j is not None:
        pinned=(1<<h)-1
        for t in range(prime):
            pinned|=((1<<j)-1)<<(fixed+t*cycles)
    seen=set()
    orbits=[]
    internal=[]
    for seed in range(0, FULL+1, 2):
        if not 8<=seed.bit_count()<=10 or seed in seen:
            continue
        orbit=[seed]
        for _ in range(prime-1):
            orbit.append(rotate_word(orbit[-1],fixed,cycles))
        seen.update(orbit)
        if len(set(orbit))!=prime: continue
        cells={cell for a,b in combinations(orbit,2) for cell in regions(a,b)}
        if pinned is not None and not splits(pinned,cells): continue
        if not all(splits(c,regions(a,b)) for a,b,c in combinations(orbit,3)): continue
        orbits.append(orbit)
        internal.append(cells)
    words=np.array([o[0] for o in orbits],dtype=np.uint32)
    n=len(words)
    universe=(1<<n)-1
    @lru_cache(maxsize=32000)
    def splitters(cell):
        w=words & cell
        return int.from_bytes(np.packbits((w!=0)&(w!=cell),bitorder="little").tobytes(),"little")
    def join(cells):
        pool=universe
        for c in cells:
            pool &= splitters(c)
            if not pool: break
        return pool
    # directed[i] currently checks two columns of i against the first of j
    directed=[]
    for i in range(n):
        cells=internal[i]
        if pinned is not None:
            cells=cells | {s for x in orbits[i] for s in regions(x,pinned)}
        directed.append(join(cells) & ~(1<<i))
    adjacency=[0]*n
    for i,pool in enumerate(directed):
        for j2 in members(pool & ~((1<<(i+1))-1)):
            if (directed[j2]>>i)&1:
                adjacency[i]|=1<<j2
    @lru_cache(maxsize=32000)
    def compatible_thirds(i,j2):
        return join({s for a in orbits[i] for b in orbits[j2] for s in regions(a,b)})
    counts=Counter(vertices=n,edges=sum(m.bit_count() for m in adjacency),triples=0,quads=0)
    for i in range(n):
        later=adjacency[i]
        for j2 in members(later):
            common=later & adjacency[j2]
            if not common: continue
            thirds=common & compatible_thirds(i,j2)
            counts["triples"]+=thirds.bit_count()
            if pinned is None: continue
            for k in members(thirds):
                possible=thirds & adjacency[k]
                if possible:
                    counts["quads"]+=(possible & compatible_thirds(i,k) & compatible_thirds(j2,k)).bit_count()
    return dict(counts)


if __name__=="__main__":
    cases=[(7,2),(5,2,0,8),(5,2,1,3),(5,2,1,4),(5,3,1,3)]
    output={}
    for case in cases:
        value=run(*case)
        output[str(case)]=value
        print(case,value,flush=True)
    Path(sys.argv[1]).write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
