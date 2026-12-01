"""Bound the number of distinct external top columns for each six-pair template.

Run after six_pair_patterns.py.  No randomized steps or SAT solvers.
"""
from itertools import combinations, permutations, product
from functools import cache
from pathlib import Path
from collections import Counter
import json
import sys

import paired_cores as pc


@cache
def has_value_on(cell, bit):
    # Bit number i represents the 12-bit top column 2*i (row zero normalized).
    mask = bytearray(256)
    for i in range(2048):
        y = 2 * i if bit else pc.FULL ^ (2 * i)
        if cell & y:
            mask[i // 8] |= 1 << (i % 8)
    return int.from_bytes(mask, "little")


@cache
def missing(a, b, w):
    required = set()
    for x,y in product(a, b):
        triples = {((x>>r)&1, (y>>r)&1, (w>>r)&1) for r in range(6)}
        required.update(set(product((0,1), repeat=3)) - triples)
    return tuple(sorted(required))


@cache
def top_options(x,y,requirements):
    options = (1<<2048)-1
    for i,j,b in requirements:
        cell = (x if i else pc.FULL^x) & (y if j else pc.FULL^y)
        options &= has_value_on(cell,b)
    return options


def six_cores():
    cores=[()]
    for _ in range(6):
        seen={}
        for old in cores:
            for x in pc.extensions(old):
                ext=old+(x,)
                seen.setdefault(pc.key(ext),ext)
        cores=list(seen.values())
    return cores


def first_stage(patterns):
    cores=six_cores()
    stats=[]
    for desc in patterns:
        pairs=[tuple(p) for p in desc["pairs"]]
        ends=desc["external"]+[63^v for v in desc["external"]]
        variants=[pairs]
        for i,(a,b) in enumerate(pairs):
            if a^b!=63:
                variants += [v[:i]+[(63^a,63^b)]+v[i+1:] for v in variants]
        histogram=Counter()
        for bottom in variants:
            # Every triple of top core columns must be a covering triple:
            # a missing bit pattern there must occur on B for all 8 mate choices.
            for triple in combinations(bottom,3):
                required=set()
                for cols in product(*triple):
                    covered={tuple((c>>r)&1 for c in cols) for r in range(6)}
                    required.update(set(product((0,1),repeat=3))-covered)
                assert len(required)==8
            requirements={w:[(i,j,missing(bottom[i],bottom[j],w))
                             for i,j in combinations(range(6),2)] for w in ends}
            for core in cores:
                for xs in permutations(core):
                    pool=0
                    for w in ends:
                        options=(1<<2048)-1
                        for i,j,req in requirements[w]:
                            options &= top_options(xs[i],xs[j],req)
                            if not options:
                                break
                        pool |= options
                    histogram[pool.bit_count()]+=1
        stats.append(dict(sorted(histogram.items())))
        print(pairs,stats[-1],flush=True)
    return stats


if __name__=="__main__":
    patterns=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    report=first_stage(patterns)
    Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
