"""Independent exhaustive order-three check on 6 nonfixed row blocks.

Rows are generated as six blocks of three, instead of bit rotations.
For each candidate orbit X, check triples using ternary truth tables.
An exact graph search takes pairwise-compatible vertices, then checks
three-orbit constraints on adding each vertex.
"""
from itertools import combinations, product
from collections import Counter
import numpy as np
import argparse, json

def words18():
    n=1<<18
    columns=np.arange(n,dtype=np.uint32)
    rowbits=((columns[:,None]>>np.arange(18,dtype=np.uint32))&1).astype(np.uint8)
    shifts=[]
    for s in range(3):
        idx=[3*g+(t+s)%3 for g in range(6) for t in range(3)]
        shifts.append(rowbits[:,idx] @ (1<<np.arange(18,dtype=np.uint32)))
    M=n-1
    V=np.column_stack(shifts)
    norm=V.min(axis=1)
    admissible=(columns==np.minimum(norm,M-V.max(axis=1)))
    V=V[admissible]
    return V[check(V[:,0],V[:,1],V[:,2])]

def check(c0,c1,c2):
    # All eight intersections must be nonempty; complement is relative to 18 bits.
    out=np.ones(np.broadcast_shapes(np.shape(c0),np.shape(c1),np.shape(c2)),dtype=bool)
    for i,j,k in product(range(2),repeat=3):
        mask=(c0 if i else c0^262143)&(c1 if j else c1^262143)&(c2 if k else c2^262143)
        out &= mask!=0
    return out

def anchors(V):
    reps={}
    for i,col in enumerate(V[:,0]):
        v=int(col)
        h=Counter(((v>>(3*b))&7).bit_count() for b in range(6))
        t=tuple(h[k] for k in range(4))
        t=min(t,t[::-1])
        reps.setdefault(t,i)
    return reps

def main():
    p=argparse.ArgumentParser()
    p.add_argument("output")
    a=p.parse_args();V=words18();n=len(V)
    # Store the binary relation as bitsets. The centered masks for each pair
    # of distinct members of the same orbit have six rotated copies; both
    # directions must hold. Reversing the cycle convention permutes the orbit.
    def vmask(selection):
        return int.from_bytes(np.packbits(selection,bitorder='little').tobytes(),"little")
    def indices(bits):
        while bits:
            x=bits & -bits; yield x.bit_length()-1; bits ^= x
    v2=np.column_stack((V[:,0],V[:,1]))
    alln=np.ones(n,dtype=bool)
    edges={}
    def neighbors(i):
        if i not in edges:
            ok=alln.copy()
            for g in range(3):
                ok &= check(V[i,0],V[i,1],V[:,g]) & check(v2[:,0],v2[:,1],V[i,g])
            edges[i]=vmask(ok)
        return edges[i]
    def triples_filter(i,j,remaining):
        ids=np.fromiter(indices(remaining),dtype=np.int32)
        if not len(ids):return 0
        vs=V[ids];ok=np.ones(len(ids),dtype=bool)
        for g,h in product(range(3),repeat=2):
            ok &= check(V[i,0],V[j,g],vs[:,h])
        survivors=ids[ok];return sum(1<<int(x) for x in survivors)
    reports=[]
    for kind,root in anchors(V).items():
        population=neighbors(root);counts=[0]*8
        def dfs(prefix,remaining):
            depth=len(prefix)
            counts[depth]+=1
            if depth==7:raise RuntimeError("solution: "+str(prefix))
            while remaining.bit_count()>=7-depth:
                low=remaining&-remaining; j=low.bit_length()-1;remaining^=low
                children=remaining&neighbors(j)
                if depth+1<7:
                    if children.bit_count()<6-depth:continue
                    for h in prefix:
                        children=triples_filter(h,j,children)
                        if children.bit_count()<6-depth:break
                if depth+1==7 or children.bit_count()>=6-depth:dfs(prefix+[j],children)
        dfs([root],population)
        reports.append({"weight_counts":kind,"neighbors":population.bit_count(),"surviving_prefixes":counts})
        print(reports[-1],flush=True)
        with open(a.output,"w") as f:json.dump({"self_valid_orbits":n,"reports":reports},f,indent=2)

if __name__=='__main__':main()
