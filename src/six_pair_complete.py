"""Exact lift search for the only six-pair bottom template with pool size >=9."""
from itertools import combinations, permutations
from collections import Counter
from functools import cache
from pathlib import Path
import json
import sys

from six_pair_lifts import six_cores, missing, top_options
from six_pair_patterns import orient

FULL=(1<<18)-1


def triples(a,b,c):
    cells=(a&b,a&(FULL^b),(FULL^a)&b,FULL^(a|b))
    return all(cell&c and cell&(FULL^c) for cell in cells)


def bits(mask):
    while mask:
        low=mask&-mask
        yield low.bit_length()-1
        mask-=low


def permutations_of_pairs(pairs):
    actions=set()
    for p in permutations(range(6)):
        def perm(word):
            return sum(((word>>j)&1)<<p[j] for j in range(6))
        images=[orient(perm(a),perm(b)) for a,b in pairs]
        if set(images)==set(pairs):
            actions.add(tuple(pairs.index(item) for item in images))
    return sorted(actions)


def extensions(fixed, candidates, target):
    # Enforce all triples with two fixed columns directly on each candidate.
    for x in candidates:
        assert all(triples(a,b,x) for a,b in combinations(fixed,2))
    adj=[0]*len(candidates)
    for i,j in combinations(range(len(candidates)),2):
        a,b=candidates[i],candidates[j]
        if all(triples(s,a,b) for s in fixed):
            adj[i]|=1<<j
    @cache
    def third(i,j,h):
        return triples(candidates[i],candidates[j],candidates[h])
    def find(selected,left):
        if len(selected)==target:
            return [candidates[i] for i in selected]
        while left.bit_count()>=target-len(selected):
            v=(left&-left).bit_length()-1
            left &= left-1
            possible=left&adj[v]
            if selected and possible:
                possible=sum(1<<j for j in bits(possible) if all(third(i,v,j) for i in selected))
            res=find(selected+[v],possible)
            if res is not None:
                return res
        return None
    return find([], (1<<len(candidates))-1)


def run(records, reports):
    result=[]
    for desc,hist in zip(records,reports,strict=True):
        if max(map(int,hist))<9:
            result.append({"skipped":"not enough different top columns"})
            continue
        pairs=[tuple(p) for p in desc["pairs"]]
        assert all((a^b)==63 for a,b in pairs)
        acts=permutations_of_pairs(pairs)
        external=desc["external"]+[w^63 for w in desc["external"]]
        req={w:[(i,j,missing(pairs[i],pairs[j],w)) for i,j in combinations(range(6),2)] for w in external}
        summary=Counter()
        for core in six_cores():
            for xs in permutations(core):
                if any(tuple(xs[j] for j in perm)<xs for perm in acts):
                    continue
                fixed=[x|(b<<12) for x,pair in zip(xs,pairs) for b in pair]
                assert all(triples(*triple) for triple in combinations(fixed,3))
                candidates=[]
                for w in external:
                    pool=(1<<2048)-1
                    for i,j,requirements in req[w]:
                        pool &=top_options(xs[i],xs[j],requirements)
                    candidates.extend((2*i)|(w<<12) for i in bits(pool))
                if len({x&4095 for x in candidates})<9:
                    summary["insufficient"]+=1
                    continue
                new=extensions(fixed,candidates,9)
                summary["full_search"]+=1
                if new:
                    assert all(triples(*triple) for triple in combinations(fixed+new,3))
                    return {"witness_18_bit_columns":fixed+new}
        result.append({"pair_permutations":len(acts),**summary})
    return {"templates":result}


if __name__=="__main__":
    args=[json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]]
    report=run(*args)
    Path(sys.argv[3]).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report)
