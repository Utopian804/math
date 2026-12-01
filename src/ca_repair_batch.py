"""Build seeds for binary CA(18;3,21,2), run repairs, and check every result.

Usage:
  python src/ca_repair_batch.py --binary PATH --scratch TEMP --output data/ca_repair_batch.json
The binary must be compiled from src/ca_repair.c. Uses Python 3.10+ and NumPy.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import json
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
COL_TRIPLES = list(combinations(range(21), 3))

def holes(rows):
    if rows.shape != (18, 21) or not np.isin(rows, [0, 1]).all():
        raise ValueError("Expected an 18-by-21 binary matrix")
    x = rows.tolist()
    missing = []
    for i, j, k in COL_TRIPLES:
        present = {(r[i], r[j], r[k]) for r in x}
        for p in product(range(2), repeat=3):
            if p not in present:
                missing.append((i, j, k, *p))
    return missing

def pair_count(board):
    freq={}
    for col in board[:12].T:
        w=sum(int(x)<<r for r,x in enumerate(col))
        t=min(w,4095^w)
        freq[t]=freq.get(t,0)+1
    return sum(c//2 for c in freq.values())

def all_split_excess(board):
    # Independent direct column comparison. Each pair contributes to exactly
    # those six-row deletion sets containing its agreement or difference mask.
    masks=[sum(int(x)<<r for r,x in enumerate(col)) for col in board.T]
    counts=Counter()
    for x,y in combinations(masks,2):
        d=x^y
        if d.bit_count()>9: d^=(1<<18)-1
        if d.bit_count()>6: continue
        other=[r for r in range(18) if not (d>>r)&1]
        for subset in combinations(other,6-d.bit_count()):
            counts[d|sum(1<<r for r in subset)]+=1
    return sum(max(0,n-6) for n in counts.values()),max(counts.values(),default=0)

def seed_candidates():
    previous = np.loadtxt(ROOT/"data"/"CA_19_3_22_2.txt", dtype=np.uint8)
    triples = np.array(list(combinations(range(22), 3)))
    codes = 4*previous[:, triples[:, 0]]+2*previous[:, triples[:, 1]]+previous[:, triples[:, 2]]
    occur = (codes[:, :, None]==np.arange(8)).sum(0)
    starts = []
    tally = {}
    for row in range(19):
        unique = occur[np.arange(len(triples)), codes[row]]==1
        for col in range(22):
            n = int((unique & np.all(triples!=col, axis=1)).sum())
            tally[n] = tally.get(n, 0)+1
            if n <= 16:
                starts.append((n, f"delete-{row}-{col}", np.delete(np.delete(previous,row,0),col,1)))
    smaller = np.loadtxt(ROOT/"data"/"CA_18_3_20_2.txt", dtype=np.uint8)
    words = [sum(int(x)<<r for r,x in enumerate(col)) for col in smaller.T]
    counts = np.zeros(1<<17,dtype=np.uint16)
    candidates = np.arange(0,1<<18,2,dtype=np.uint32)
    full = (1<<18)-1
    for a,b in combinations(words,2):
        for group in (a&b,a&(full^b),(full^a)&b,full^(a|b)):
            intersection = candidates & group
            counts += (intersection==0)|(intersection==group)
    best = int(counts.min())
    for word in candidates[counts==best]:
        add = (int(word)>>np.arange(18))&1
        starts.append((best,f"extend-{word}",np.column_stack((smaller,add))))
    return sorted(starts,key=lambda s:(s[0],s[1])),tally

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--binary",type=Path,required=True)
    p.add_argument("--scratch",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--rounds",type=int,default=1)
    p.add_argument("--steps",type=int,default=20000)
    p.add_argument("--limit",type=int,default=0,help="Bound per-seed trials; zero runs all seeds.")
    p.add_argument("--workers",type=int,default=2)
    p.add_argument("--structure-cost",type=int,default=0,
                   help="Penalize more than six disjoint equal/complementary pairs on the first 12 rows; activate breakout weights.")
    a=p.parse_args()
    a.scratch.mkdir(parents=True,exist_ok=True)
    seeds,hist=seed_candidates()
    for count,name,rows in seeds:
        assert len(holes(rows))==count
        np.savetxt(a.scratch/(name+".txt"),rows,fmt="%d")
    tasks=[(t,count,name) for t,(count,name,_) in enumerate(seeds*a.rounds)]
    if a.limit: tasks=tasks[:a.limit]
    def run(args):
        t,count,name=args
        rng=190721+7919*t
        out=a.scratch/f"best-{t}.txt"
        result=subprocess.check_output([str(a.binary),str(a.scratch/(name+".txt")),str(rng),str(a.steps),str(t),str(out),str(a.structure_cost)],text=True)
        start,best,completed,resets=map(int,result.strip().split(","))
        board=np.loadtxt(out,dtype=np.uint8)
        absent=holes(board)
        assert start==count and len(absent)==best
        excess,peak=all_split_excess(board)
        return {"excess_all":excess,"max_edges":peak,"trial":t,"start":name,"rng":rng,"initial_missing":count,"best_missing":best,
                "iterations":completed,"restarts":resets,
                "pairs_on_first_12":pair_count(board)},board,absent
    summary={"structure_cost":a.structure_cost,"all_row_column_deletions":hist,"closest_seed_completions":len([s for s in seeds if s[1].startswith("extend")]),"trials":[]}
    best_so_far=999
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for result,board,absent in pool.map(run,tasks):
            summary["trials"].append(result)
            penalty=(result["excess_all"] if a.structure_cost<0 else max(0,result["pairs_on_first_12"]-6))
            score=len(absent)+abs(a.structure_cost)*penalty
            if score<best_so_far:
                best_so_far=score
                summary["best_witness"]={"trial":result["trial"],"rows":board.tolist(),"missing":absent,
                                         "indices":"zero-based: column i,j,k and bits in the same order"}
            a.output.write_text(json.dumps(summary,indent=2)+"\n")
    print(f"Trials {len(tasks)}, best objective {best_so_far}")

if __name__=="__main__":
    main()
