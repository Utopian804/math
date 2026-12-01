"""Attempt to replace whole rows, keeping all entries of the other rows fixed.

Use python-sat and NumPy. Source is the witness in data/ca_repair_batch.json.
All column and row numbers are zero-based. A conflict budget gives UNKNOWN;
the independent direct triple verifier is required for any positive answer.
"""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from collections import Counter
import json
import random
import numpy as np
from pysat.solvers import Solver
from ca_repair_batch import holes

ROOT=Path(__file__).resolve().parent.parent
TRIPLES=list(combinations(range(21),3))

def supports(rows):
    masks=np.zeros((len(TRIPLES),8),dtype=np.uint32)
    idx=np.arange(len(TRIPLES))
    a,b,c=np.array(TRIPLES).T
    for r,row in enumerate(rows):
        code=4*row[a]+2*row[b]+row[c]
        masks[idx,code] |= 1<<r
    return masks

def solve(rows,support,locations,budget):
    d=len(locations)
    free_mask=sum(1<<r for r in locations)
    unfilled=(support & (((1<<18)-1)^free_mask))==0
    counts=unfilled.sum(1)
    pivot=int(counts.argmax())
    if counts[pivot]>d:
        return "pigeonhole",None
    # Variables 1..21d are the binary entries of the replacement rows.
    def pattern(r,cols,p):
        return [(21*r+c+1) * (1 if p & (4>>j) else -1) for j,c in enumerate(cols)]
    clauses=[]
    forced={}
    if counts[pivot]==d:
        # Permuting the new rows lets us assign their distinct pivot patterns in
        # increasing order. The frozen rows remain completely outside this step.
        for r,p in enumerate(np.flatnonzero(unfilled[pivot])):
            for lit in pattern(r,TRIPLES[pivot],int(p)):
                forced[abs(lit)]=lit
                clauses.append([lit])
    next_var=21*d+1
    for t,p in zip(*np.where(unfilled)):
        if t==pivot and counts[pivot]==d:
            continue
        terms=[]
        possible=[]
        for r in range(d):
            lits=pattern(r,TRIPLES[t],int(p))
            if any(forced.get(abs(lit))==-lit for lit in lits):
                continue
            remaining=[lit for lit in lits if abs(lit) not in forced]
            if not remaining:
                break
            possible.append(remaining)
        else:
            if len(possible)==1:
                clauses.extend([lit] for lit in possible[0])
                continue
            for remaining in possible:
                if len(remaining)==1:
                    terms.append(remaining[0])
                else:
                    y=next_var;next_var+=1
                    terms.append(y)
                    clauses.extend([-y,lit] for lit in remaining)
            clauses.append(terms)
    with Solver(name="cadical195",bootstrap_with=clauses) as sat:
        sat.conf_budget(budget)
        result=sat.solve_limited()
        if result is None:return "unknown",None
        if not result:return "solver_unsat",None
        model=set(sat.get_model())
        out=rows.copy()
        for r,original in enumerate(locations):
            out[original]=[int(21*r+c+1 in model) for c in range(21)]
        assert not holes(out)
        return "verified_solution",out.tolist()

def main():
    p=ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--max-cases",type=int,default=96)
    p.add_argument("--budget",type=int,default=500)
    p.add_argument("--sizes",type=int,nargs="+",default=[2,3,4,5,6,7,8])
    a=p.parse_args()
    with (ROOT/"data"/"ca_repair_batch.json").open() as f:
        rows=np.array(json.load(f)["best_witness"]["rows"],dtype=np.uint8)
    sup=supports(rows)
    summary={"parent":"data/ca_repair_batch.json, best_witness","rng":"190721 + d","conflict_budget_each":a.budget,"cases":{}}
    for d in a.sizes:
        options=list(combinations(range(18),d))
        random.Random(190721+d).shuffle(options)
        all_status=[]
        for loc in options[:a.max_cases]:
            status,candidate=solve(rows,sup,loc,a.budget)
            all_status.append([list(loc),status])
            if candidate is not None:
                summary["verified_solution"]=candidate
                break
        summary["cases"][str(d)]={"counts":dict(Counter(s for _,s in all_status)),"results":all_status}
        a.output.write_text(json.dumps(summary,separators=(",",":"))+"\n")
        print(d,summary["cases"][str(d)]["counts"],flush=True)
        if "verified_solution" in summary:break
if __name__=="__main__":
    main()
