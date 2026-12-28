"""Check whole-orbit folds by summing error over held-out packets.

This computation never conditions on a designated orbit. Each class and
size contributes counts and total selected mass for a possible overlap.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb, lcm, prod
from pathlib import Path
import json
import sys

from core import OFFICIAL, AUXILIARY, load
from population import population


B,Y,F=load(sys.argv[1])
A,T,W,inv=population(B,Y)
expected=json.loads((Path(sys.argv[2])/"orbit_folds.json").read_text())
population_by_type=Counter()
groups=defaultdict(list)
for i,a in enumerate(A):
    groups[a].append(i)
for ids in groups.values():
    population_by_type[Y[ids[0]],len(ids)] += 1
sizes = tuple(sorted(set(len(x) for x in groups.values())))


def fingerprint(kind,b):
    if kind == "marks":
        return b.count("x")
    if kind == "occupancy":
        return b.count("b")
    if kind.startswith("marks_"):
        b=b.replace("o","b")
    if kind.endswith("regions"):
        return tuple(tuple(sorted(b[i] for i in g))
                     for g in ((0,2,8,6),(1,3,7,5),(4,)))
    rim="".join(b[i] for i in (0,1,2,5,8,7,6,3))
    back=rim[0]+rim[:0:-1]
    return b[4],min(t[j:]+t[:j] for t in (rim,back) for j in (0,2,4,6))


def entries(kind):
    terms=defaultdict(lambda:defaultdict(list))
    for ids in groups.values():
        i=ids[0]
        terms[fingerprint(kind,B[i])][Y[i],len(ids)].extend(ids)
    for by in terms.values():
        yield [(sum(len(by[y,s]) for s in sizes),
                tuple((s,len(by[y,s])//s,tuple(sum(w[i] for i in by[y,s])
                                               for w in W.values())) for s in sizes))
               for y in (0,1)]


def cond(y, slot, m):
    avail=population_by_type[y,m]
    return comb(avail,slot)


@lru_cache(maxsize=None)
def held(y,slot,features):
    states={0:(1,(0,0,0,0))}
    for count,(s,have,total) in zip(slot,features):
        pop=population_by_type[y,s]
        result={}
        for keep in range(max(0,count+have-pop), min(count,have)+1):
            n=comb(have,keep)*comb(pop-have,count-keep)
            per=comb(have-1,keep-1)*comb(pop-have,count-keep) if keep else 0
            for z,(p,w) in states.items():
                h=z+keep*s
                q,v=result.get(h,(0,(0,0,0,0)))
                result[h]=(q+p*n,tuple(a+b*n+c*per*p for a,b,c in zip(v,w,total)))
        states=result
    assert sum(v[0] for v in states.values())==prod(
        cond(y,k,s) for k,s in zip(slot,sizes))
    return states


sets={k:list(entries(k)) for k in OFFICIAL+AUXILIARY}
@lru_cache(maxsize=None)
def fold(q,neg,i,j):
    # i negative 8-blocks and j positive 8-blocks
    odd=q%2
    pos=q-neg
    a=(0,0,neg//4-2*i,i)
    b=(odd,odd,(pos-3*odd)//4-2*j,j)
    choices=prod(cond(y,k,s) for y,g in enumerate((a,b)) for k,s in zip(g,sizes))
    scores=[]
    for kind,terms in sets.items():
        sums=[0]*4
        for (x,m),(z,n) in terms:
            for h,(u,v) in held(0,a,m).items():
                for r,(w,l) in held(1,b,n).items():
                    train0=x-h
                    train1=z-r
                    if train0 >= train1 and train0:
                        for c in range(4):
                            sums[c]+=u*l[c]
                    else:
                        for c in range(4):
                            sums[c]+=w*v[c]
        scores.extend(Q(val,choices*sum(ws)) for val,ws in zip(sums,W.values()))
    return scores


def count_bounds(total,limits):
    """Inclusion-exclusion for bounded weak compositions."""
    return sum((-1)**sum(z)*comb(r+len(z)-1,len(z)-1)
               for z in product((0,1),repeat=len(limits))
               if (r:=total-sum((m+1)*u for m,u in zip(limits,z))) >= 0)


def solve(shapes,target):
    limits0=[neg//8 for q,neg in shapes]
    limits1=[(q-neg-3*(q%2))//8 for q,neg in shapes]
    check=count_bounds(36,limits0)*count_bounds(68,limits1)
    assert check==target["matrices_per_placement"]
    cases=[{(i,j):fold(q,n,i,j) for i in range(a+1) for j in range(b+1)}
           for (q,n),a,b in zip(shapes,limits0,limits1)]
    dims=len(sets)*len(W)
    scale=lcm(*(x.denominator for case in cases for v in case.values() for x in v))
    costs=[{k:tuple(int(x*scale) for x in v) for k,v in case.items()} for case in cases]

    @lru_cache(maxsize=None)
    def go(d,neg,pos):
        if d==0:
            assert neg==pos==0
            return (0,)*(2*dims)
        low0=max(neg-sum(limits0[:d-1]),0)
        low1=max(pos-sum(limits1[:d-1]),0)
        choices=[]
        for i in range(low0,min(neg,limits0[d-1])+1):
            for j in range(low1,min(pos,limits1[d-1])+1):
                tail=go(d-1,neg-i,pos-j)
                add=costs[d-1][i,j]
                # Convert maxima into minima by sign changes.
                choices.append(tuple(x+y for x,y in
                    zip(tail,add+tuple(-z for z in add))))
        return tuple(map(min,zip(*choices)))

    values=go(10,36,68)
    for i,(kind,law) in enumerate(product(sets,W)):
        assert Q(values[i],scale)==Q(target["error"][kind][law]["min"])
        assert Q(-values[i+dims],scale)==Q(target["error"][kind][law]["max"])
    return check


assert __debug__
# The largest remainder choice can put the extra 36 in an even or an odd fold.
size=[len(te) for tr,te in F]
n0=[sum(Y[i]==0 for i in te) for tr,te in F]
assert sum(n0)==332
options=[]
for chosen in product((32,36),repeat=10):
    if sum(chosen)==332:
        options.append((sum(abs(x-y) for x,y in zip(chosen,n0)),chosen))
minimum=min(options)[0]
assert minimum==14
best=[u for m,u in options if m==minimum]
assert len(best)==8
total=0
for location,z in (("even",0),("odd",1)):
    qlist=[u for u in best if sum((s%2)*(n==36) for s,n in zip(size,u))==z]
    assert len(qlist)==expected[location]["placements"]
    templates={tuple(sorted(zip(size,u))) for u in qlist}
    assert len(templates)==1
    total+=len(qlist)*solve(next(iter(templates)),expected[location])
assert total==expected["all"]["matrices"]
for kind,law in product(sets,W):
    for field,func in (("min",min),("max",max)):
        assert Q(expected["all"]["error"][kind][law][field])==func(
            Q(expected[x]["error"][kind][law][field]) for x in ("even","odd"))
print("checked",total,"capacity matrices by held-out mass and bounded compositions")

