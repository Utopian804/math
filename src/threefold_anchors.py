"""Classify triples of fixed columns by counts of their eight bit patterns.

Produces a fixed-triple input file for threefold. An order-three action with m
3-cycles and 18-3m fixed rows has 18-2m row orbits. Every binary triple of
fixed columns must display all eight patterns on these row orbits.
"""
from itertools import permutations
import argparse

def compositions(total,n):
    if n==1:
        yield (total,)
        return
    for i in range(total+1):
        for tail in compositions(total-i,n-1):
            yield (i,)+tail

def main():
    p=argparse.ArgumentParser()
    p.add_argument("cycles",type=int)
    p.add_argument("path")
    a=p.parse_args();m=a.cycles;single=18-3*m
    tables=[]
    for perm in permutations(range(3)):
        for neg in range(8):
            tables.append(tuple(sum((((i>>perm[j])&1)<<j) for j in range(3))^neg for i in range(8)))
    seen=set();out=[]
    for extra in compositions(m+single-8,8):
        total=tuple(1+e for e in extra)
        for active in compositions(m,8):
            if any(x>y for x,y in zip(active,total)):continue
            fixed=tuple(y-x for x,y in zip(active,total))
            key=tuple(16*x+y for x,y in zip(active,fixed))
            if key in seen:continue
            seen.update(tuple(key[t] for t in perm) for perm in tables)
            rows=[p for p,x in enumerate(active) for j in range(3*x)]
            rows.extend(p for p,x in enumerate(fixed) for j in range(x))
            words=[sum(((p>>j)&1)<<r for r,p in enumerate(rows)) for j in range(3)]
            out.append(words)
    with open(a.path,"w") as f:
        for row in out: print(*row,file=f)
    print(m,len(out),"fixed-triple classes")

if __name__=="__main__":main()
