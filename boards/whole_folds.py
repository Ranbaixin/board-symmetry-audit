"""Whole-orbit folds. Exact conditional mean error bounds by capacity pattern."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb, lcm, prod
from pathlib import Path
import sys

from core import AUXILIARY, OFFICIAL, key, load, write
from population import LAWS, population

SIZES=(1,2,4,8)
TYPES=((0,0,11,36),(2,2,19,68))
FRAMES=((96,32),(96,36),(95,32),(95,36))
# The third 36-negative quota can go to an even or odd test size.
CASES=(("even", (5,3,2,0), 6), ("odd", (6,2,1,1), 2))


def all_slots(frame):
    rows, neg = frame
    odd = rows%2
    # Both odd folds use exactly one positive singleton and doubleton.
    positive = rows-neg-3*odd
    assert positive%4 == neg%4 == 0
    for n8,p8 in product(range(neg//8+1),range(positive//8+1)):
        yield ((0,0,(neg-8*n8)//4,n8), (odd,odd,(positive-8*p8)//4,p8))


def types(B,Y,A,W):
    buckets = defaultdict(list)
    for i,a in enumerate(A):
        buckets[a].append(i)
    assert tuple(tuple(sum(len(v)==s and Y[v[0]]==y for v in buckets.values())
                       for s in SIZES) for y in (0,1)) == TYPES
    collection = {}
    for kind in OFFICIAL+AUXILIARY:
        by = defaultdict(list)
        for v in buckets.values():
            assert len({(key(kind,B[i]),Y[i]) for i in v}) == 1
            by[key(kind,B[v[0]])].append(v)
        result = defaultdict(lambda: [0]*4)
        for blocks in by.values():
            cells=tuple(tuple(sum(Y[v[0]]==y and len(v)==s for v in blocks) for s in SIZES)
                        for y in (0,1))
            for v in blocks:
                address=(cells,Y[v[0]],SIZES.index(len(v)))
                for j,law in enumerate(LAWS):
                    result[address][j]+=sum(W[law][i] for i in v)
        collection[kind]=dict(result)
    return collection


@lru_cache(maxsize=None)
def samples(y, have, slots, force):
    """Counts of held-out subsets by surviving same-key training rows.

    If force>=0, include the designated block of that size in the test set.
    Counts still use the unconditional denominator.
    """
    counts={0:1}
    for j,(s,n,k,b) in enumerate(zip(SIZES,TYPES[y],have,slots)):
        required=int(j==force)
        if required and not (k and b):
            return ()
        options=[(s*(k-i),comb(k-required,i-required)*comb(n-k,b-i))
                 for i in range(max(required,b-(n-k)),min(k,b)+1)]
        layer=defaultdict(int)
        for x,v in counts.items():
            for w,c in options:
                layer[x+w]+=v*c
        counts=layer
    assert sum(counts.values())==prod(
        comb(n-int(j==force),b-int(j==force)) for j,(n,b) in enumerate(zip(TYPES[y],slots)))
    return tuple(counts.items())


def errors(slots, entries):
    d=prod(comb(n,b) for cells,t in zip(TYPES,slots) for n,b in zip(cells,t))
    result = {}
    for name,spec in entries.items():
        numerator=[0]*4
        for (have,y,j),w in spec.items():
            if not slots[y][j]:
                continue
            a=samples(0,have[0],slots[0],j if y==0 else -1)
            b=samples(1,have[1],slots[1],j if y==1 else -1)
            wrong=sum(u*v for n0,u in a for n1,v in b if
                      ((n1>n0 or n0+n1==0) != y))
            for l,weight in enumerate(w):
                numerator[l]+=weight*wrong
        for law,v in zip(LAWS,numerator):
            result[name,law]=Q(v,d)
    return result


def extrema(frames, local):
    # The two DP resources are shortfalls in whole size-eight slots.
    max8=[(max(s[0][3] for s in local[f]),max(s[1][3] for s in local[f])) for f in frames]
    budget=tuple(sum(x[j] for x in max8)-TYPES[j][3] for j in (0,1))
    keys=sorted(next(iter(local[frames[0]].values())))
    scale=lcm(*(z.denominator for f in set(frames)
                for e in local[f].values() for z in e.values()))
    zeros=[0]*len(keys)
    dp={(0,0):(1,zeros,zeros)}
    for f,(mx,my) in zip(frames,max8):
        following={}
        options=[(mx-slot[0][3],my-slot[1][3], [int(e[k]*scale) for k in keys])
                 for slot,e in local[f].items()]
        for (a,b),(n,lo,hi) in dp.items():
            for u,v,cost in options:
                r=(a+u,b+v)
                if r[0]>budget[0] or r[1]>budget[1]:
                    continue
                l=[x+y for x,y in zip(lo,cost)]
                h=[x+y for x,y in zip(hi,cost)]
                if r in following:
                    prev,pl,ph=following[r]
                    following[r]=(prev+n,list(map(min,pl,l)),list(map(max,ph,h)))
                else:
                    following[r]=(n,l,h)
        dp=following
    count,lo,hi=dp[budget]
    return count,{key:(Q(l,scale),Q(h,scale)) for key,l,h in zip(keys,lo,hi)}


def summarize(bounds,W):
    return {kind: {law: {"min":str(bounds[kind,law][0]/sum(w)),
                         "max":str(bounds[kind,law][1]/sum(w))}
                   for law,w in W.items()} for kind in OFFICIAL+AUXILIARY}


def main():
    B,Y,folds=load(sys.argv[1])
    A,T,W,inv=population(B,Y)
    q=[(len(te),sum(1-Y[i] for i in te)) for tr,te in folds]
    assert Counter(q)=={(96,33):6,(96,34):2,(95,33):2}
    entries=types(B,Y,A,W)
    local={f:{s:errors(s,entries) for s in all_slots(f)} for f in FRAMES}
    result,combined={},{}
    total=0
    for location,nums,ways in CASES:
        frames=[f for f,m in zip(FRAMES,nums) for _ in range(m)]
        count,bounds=extrema(frames,local)
        total+=ways*count
        result[location]=dict(frame_counts=nums, placements=ways,
                              matrices_per_placement=count, error=summarize(bounds,W))
        for k,(l,h) in bounds.items():
            a,b=combined.get(k,(l,h))
            combined[k]=(min(a,l),max(b,h))
    result["all"]=dict(matrices=total,error=summarize(combined,W))
    out=Path(sys.argv[2])
    out.mkdir(exist_ok=True,parents=True)
    write(out/"orbit_folds.json",result)
    print(total, "admissible matrices")
    for kind,vals in result["all"]["error"].items():
        print(kind, *[(law, *[round(float(Q(v[x])),10) for x in ("min","max")])
                      for law,v in vals.items()])


if __name__ == "__main__":
    main()

