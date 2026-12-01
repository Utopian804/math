"""Independent fixed-width local search with a single unbalanced pivot column."""
import random
from itertools import combinations
from pathlib import Path
from time import perf_counter
import argparse
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index',type=int,choices=(2,3,4),default=3)
    parser.add_argument('--seed',type=int,default=733)
    parser.add_argument('--steps',type=int,default=100000)
    parser.add_argument('--certificate',type=Path)
    parser.add_argument('--all-weights', action='store_true',
                        help='allow other columns to have either permitted imbalance')
    args=parser.parse_args()
    rng=random.Random(args.seed)
    lam=args.index; n=4*lam+2; k=n+1; full=(1<<n)-1; pivot=(1<<(2*lam))-1
    # Canonical orientation of every remaining column has row zero set.
    outside_weights = ({lam, lam+1, lam+2} if args.all_weights else {lam+1})
    cols=np.array([c for c in range(1,(1<<n),2) if
        (c & pivot).bit_count()==lam and
        (c & ~pivot).bit_count() in outside_weights],dtype=np.int32)
    weights=np.array([x.bit_count() for x in range(1<<n)],dtype=np.int16)
    bad=np.empty((len(cols),len(cols)),dtype=np.int8)
    for i,x in enumerate(cols):
        bad[i] = ((weights[x&cols]<lam) | (weights[~x&cols]<lam) |
                  (weights[x&~cols]<lam) | (weights[full&~(x|cols)]<lam))
    np.fill_diagonal(bad,1)
    need=k-1
    best_global=k*k
    steps=0
    start=perf_counter()
    while steps < args.steps:
        active=rng.sample(range(len(cols)),need)
        violations=bad[active,:].sum(axis=0,dtype=np.int32)
        taboo=np.zeros(len(cols),dtype=np.int32)
        last_gain=steps
        best_restart=k*k
        while steps < args.steps and steps-last_gain<800:
            steps+=1
            # An active column is incompatible with itself; ignore that.
            conflicts=(violations[active]-1)
            energy=int(conflicts.sum()//2)
            if energy<best_global:
                best_global=energy
            if energy<best_restart:
                best_restart=energy
                last_gain=steps
            if energy==0:
                result=[pivot]+[int(cols[j]) for j in active]
                data=[[int(c>>r&1) for c in result] for r in range(n)]
                assert all(min(sum((row[i],row[j])==code for row in data)
                               for code in ((0,0),(0,1),(1,0),(1,1)))>=lam
                           for i,j in combinations(range(k),2))
                out='\n'.join(' '.join(map(str,r)) for r in data)+'\n'
                if args.certificate:
                    args.certificate.write_text(out,encoding='ascii')
                print('witness',steps,round(perf_counter()-start,3))
                return
            idx=rng.choice([i for i,x in enumerate(conflicts) if x>0])
            if rng.random()<0.6:
                idx=rng.choice([i for i,x in enumerate(conflicts) if x==conflicts.max()])
            old=active[idx]
            violations-=bad[old]
            scores=violations.copy()
            scores[taboo>steps]+=3
            scores[active]=1000
            floor=scores.min()
            options=np.flatnonzero(scores<=floor+int(rng.random()<0.06))
            new=int(rng.choice(options))
            active[idx]=new
            violations+=bad[new]
            taboo[old]=steps+rng.randrange(7,25)
    print('unresolved',steps,'best missing edges',best_global,'seconds',round(perf_counter()-start,3))


if __name__=='__main__':
    main()
