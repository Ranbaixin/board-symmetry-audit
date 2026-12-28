"""Sharp effects of fold quotas on exact lookup under the four laws."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb, perm, prod
from pathlib import Path
import sys
from core import load, write
from population import LAWS, population


def best(q, blocks):
    # A block is one orbit, described by its size and total integer weight.
    sizes = sorted({s for s, _ in blocks}, reverse=True)
    assert all(a % b == 0 for a, b in zip(sizes, sizes[1:]))
    assert sum(q) == sum(s for s, _ in blocks)
    dp = {0: (0, ())}
    groups = []
    for s in sizes:
        available = sorted((w for t, w in blocks if t == s), reverse=True)
        groups.append(available)
        limit = s * sum(z//s for z in q)
        layer = {}
        for used, (gain, previous) in dp.items():
            for j in range(min((limit-used)//s, len(available))+1):
                state = used + j*s
                info = gain + sum(available[:j]), previous + (j,)
                layer[state] = max(info, layer.get(state, (-1, ())))
        dp = layer
    optimum, counts = max(dp.values())
    # Construct protected blocks using capacities directly. Every remaining
    # block has size above any single residual capacity.
    slots = list(q)
    for s, j in zip(sizes, counts):
        for _ in range(j):
            i = slots.index(max(slots))
            assert slots[i] >= s
            slots[i] -= s
    assert sum(slots) == sum(s*(len(g)-j) for s,g,j in zip(sizes, groups, counts))
    assert all(s > max(slots) for s,g,j in zip(sizes, groups, counts) if j < len(g))
    return optimum, {str(s): n for s, n in zip(sizes, counts)}


def p_whole(q, size):
    return Q(sum(comb(x, size) for x in q), comb(sum(q), size))


def p_perfect_negative(q, sizes):
    """Exact probability no negative orbit lies entirely in one test fold."""
    assert set(sizes) <= {4, 8}
    n4, n8 = sizes.count(4), sizes.count(8)
    n = sum(q)
    assert 4*n4+8*n8 == n
    # dp[a,b] counts injective placements of a fixed set of a labelled
    # 4-blocks and b labelled 8-blocks, each whole, in slots already seen.
    dp = {(0, 0): 1}
    for z in q:
        layer = defaultdict(int)
        allowed = [(i,j,perm(z,4*i+8*j)) for i in range(min(n4,z//4)+1)
                   for j in range(min(n8,(z-4*i)//8)+1)]
        for (a,b), p in dp.items():
            for i,j,c in allowed:
                if a+i <= n4 and b+j <= n8:
                    layer[a+i,b+j] += p*c*comb(a+i,i)*comb(b+j,j)
        dp = layer
    mass = sum(((-1)**(a+b))*Q(comb(n4,a)*comb(n8,b)*p, perm(n,4*a+8*b))
               for (a,b),p in dp.items())
    assert 0 <= mass <= 1
    return mass


def cell(q, blocks, negative):
    sizes = [s for s, w in blocks]
    report = {
        "test_capacities": q, "orbit_sizes": dict(Counter(sizes)),
        "laws": {},
    }
    if negative:
        report["probability_all_spread"] = str(p_perfect_negative(q, sizes))
    for law in LAWS:
        weighted = [(s,w[law]) for s,w in blocks]
        optimum, counts = best(q, weighted)
        report["laws"][law] = dict(
            whole_max=optimum, whole_counts=counts,
            whole_mean=str(sum(w*p_whole(q,s) for s,w in weighted)),
            total_weight=sum(w for s,w in weighted),
        )
    return report


def audit(B, Y, folds, A, T, W, fine):
    indicator = [str(y) + ("_ply"+str(t) if fine else "") for y,t in zip(Y,T)]
    group = {}
    for z in sorted(set(indicator)):
        q = [sum(indicator[i] == z for i in te) for tr, te in folds]
        members = defaultdict(list)
        for i, v in enumerate(indicator):
            if v == z:
                members[A[i]].append(i)
        blocks = [(len(ids),{w:sum(W[w][j] for j in ids) for w in W})
                  for ids in members.values()]
        group[z] = cell(q, blocks, z.startswith("0"))
    perfect = prod(Q(g["probability_all_spread"])
                   for z,g in group.items() if z.startswith("0"))
    summary = {}
    for law, weights in W.items():
        summary[law] = {}
        for tab, name in (("whole_max","min"), ("whole_mean","mean")):
            whole = {z: Q(g["laws"][law][tab]) for z,g in group.items()}
            neg = sum(w for z,w in whole.items() if z.startswith("0"))
            summary[law][name+"_exposure"] = str(1-sum(whole.values())/sum(weights))
            summary[law][name+"_accuracy"] = str(1-neg/sum(weights))
    return dict(group=group, laws=summary, probability_perfect=str(perfect))


def identified_sets(A, Y, folds, W):
    # Collapse arbitrary label-pure unions of orbits. Keep the two singleton
    # positives separate. Preserve both 51 observed keys and fallback flags.
    members = defaultdict(list)
    for i,a in enumerate(A):
        members[a].append(i)
    for ids in members.values():
        assert len({Y[i] for i in ids}) == 1
        if len(ids) > 1:
            s = set(ids)
            assert all(not s.isdisjoint(tr) for tr,te in folds)
        else:
            assert Y[ids[0]] == 1
    neg = [ids for ids in members.values() if Y[ids[0]] == 0]
    assert len(neg) == 47 and len(members) == 138
    result = {}
    for law,w in W.items():
        possible = {(0,0)}
        for ids in neg:
            u = sum(w[i] for i in ids)
            possible |= {(k+1,m+u) for k,m in possible}
        errors = sorted({m for k,m in possible if k != len(neg)-1})
        if law == "boards":
            assert errors == list(range(0,325,4))+[332]
        # Each block outside a singleton can go into one residual block if
        # there are at least two. Positive orbits fill the unused key budget.
        for k,m in possible:
            if k == len(neg)-1:
                continue
            n_negative = k + int(k < len(neg))
            assert 1 <= 51 - 2 - n_negative <= 89
        result[law] = dict(
            denominator=sum(w), possible_distinct_errors=len(errors),
            minimum=min(errors), maximum=max(errors),
            first=errors[:5], last=errors[-5:],
        )
    return result


def main():
    B, Y, folds = load(sys.argv[1])
    A,T,W,inventory = population(B,Y)
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True, parents=True)
    result = {"identified": identified_sets(A,Y,folds,W)}
    for fine, name in ((False,"class"), (True,"class_ply")):
        value = audit(B,Y,folds,A,T,W,fine)
        result[name] = value
        print(name, "perfect probability", float(Q(value["probability_perfect"])))
        for law, z in value["laws"].items():
            print(law, z["min_exposure"], z["min_accuracy"],
                  float(Q(z["mean_exposure"])),float(Q(z["mean_accuracy"])))
    write(out/"capacity.json", result)


if __name__ == "__main__":
    main()

