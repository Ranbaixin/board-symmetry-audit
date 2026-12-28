"""Standalone cross-check using bitboards, separate search and sequential sampling."""
import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from math import factorial, comb, prod
from pathlib import Path
from zipfile import ZipFile

assert __debug__
src, out = map(Path, sys.argv[1:3])
sdk = Path(sys.argv[3]) if len(sys.argv) > 3 else None

def read(name):
    return json.loads((out / (name + ".json")).read_text())

with ZipFile(src/"uci.zip") as z:
    lines = z.read("tic-tac-toe.data").decode().splitlines()
assert lines == (src/"board.arff").read_text().strip().split("@data\n")[1].splitlines()
B = [line[:18:2] for line in lines]
Y = [int(line.endswith("positive")) for line in lines]
N = len(B)
assert N == 958
train = [[] for _ in range(10)]
test = [[] for _ in range(10)]
for r in (src/"folds.arff").read_text().strip().split("@data\n")[1].splitlines():
    role, row, repeat, fold = r.split(",")
    assert int(repeat) == 0
    (test if role == "TEST" else train)[int(fold)].append(int(row))
assert all(sorted(u+v) == list(range(N)) for u,v in zip(train,test))
assert sorted(sum(test,[])) == list(range(N))
if sdk:
    checks = json.loads((sdk/"checked.json").read_text())["models"]
    assert json.loads((sdk/"training-test-order.json").read_text()) == [
        [tr,te] for tr,te in zip(train,test)]


def bit(s, c):
    return sum(2**j for j,y in enumerate(s) if y == c)


def orbit(x):
    ring = tuple(x[j] for j in (0,1,2,5,8,7,6,3))
    rev = (ring[0],) + ring[:0:-1]
    return (min(s[i:]+s[:i] for s in (ring,rev) for i in (0,2,4,6)), x[4])


def certify_projection():
    # Independently sort full words by the two cyclic sums of squared products.
    looked = {}
    solved = set()
    for v in product((1,2,3),repeat=9):
        corner = [v[i]**2 for i in (0,2,8,6)]
        edge = [v[i]**2 for i in (1,5,7,3)]
        h = (v[4],sum(corner[i]*edge[i]*edge[i-1] for i in range(4)),
             sum(corner[i]*corner[(i+1)%4]*edge[i-2] for i in range(4)))
        o = orbit(v)
        assert looked.setdefault(o,h) == h
        solved.add(h)
    assert len(solved) == len(looked) == read("invariance")["ternary"]["square_orbits"] == 2862


def certify_histories():
    index = {(bit(s,"x"),bit(s,"o")):i for i,s in enumerate(B)}
    wins = [any(mask & line == line for line in (7,56,448,73,146,292,273,84))
            for mask in range(512)]
    joint = Counter()
    # Exactly 9! uniformly ordered choices including unused suffixes.
    for order in permutations([2**k for k in range(9)]):
        x = o = 0
        for j, b in enumerate(order, 1):
            if j % 2:
                x |= b
                won = wins[x]
            else:
                o |= b
                won = wins[o]
            if won or j == 9:
                i = index[x,o]
                assert Y[i] == int(wins[x])
                joint[i] += 1
                break
    assert len(joint) == 958
    histories = [joint[i]//factorial(9-T[i]) for i in range(N)]
    assert sum(histories) == 255168
    weights = {
        "boards":[1]*N, "orbits":[8//len(members[o]) for o in A],
        "histories":histories, "uniform_moves":[joint[i] for i in range(N)]}
    checked = set()
    for row in read("population"):
        ids = [i for i in range(N) if Y[i] == row["positive"] and T[i] == row["ply"]
               and histories[i] == row["histories_per_board"]]
        assert len(ids) == row["boards"] and len({A[i] for i in ids}) == row["orbits"]
        assert sum(histories[i] for i in ids) == row["histories"]
        assert sum(joint[i] for i in ids) == row["move_permutations"]
        assert not checked.intersection(ids)
        checked.update(ids)
        for law, w in weights.items():
            assert F(sum(w[i] for i in ids), sum(w)) == F(row["mass"][law])
    assert len(checked) == N
    return weights


def key(k,s):
    if k == "occupancy":
        return s.count("x")+s.count("o")
    if k == "marks":
        return s.count("x")
    if k in ("marks_orbit","marks_regions"):
        s = "".join("x" if x=="x" else "b" for x in s)
    if k.endswith("orbit"):
        return orbit(s)
    assert k.endswith("regions")
    return (s[4], *(sum(s[i] == c for i in reg)
                    for reg in ((0,2,6,8),(1,3,5,7)) for c in "xo"))


def forecast(g,h):
    # g total observations, h positive observations
    return F(h,g) if g else F(1)


def urn(k,h,draws):
    # Ordered without-replacement transitions, no combination formula.
    d = {0: F(1)}
    for i in range(draws):
        after = defaultdict(F)
        for j,p in d.items():
            if j < h:
                after[j+1] += p*F(h-j,k-i)
            if i-j < k-h:
                after[j] += p*F(k-h-(i-j),k-i)
        d = after
    assert sum(d.values()) == 1
    return d


def verify_risk(W):
    for name, model in read("risk").items():
        K = [key(name,s) for s in B]
        assert len(set(K)) == model["keys"]
        report = {law:defaultdict(F) for law in W}
        submitted = None
        if sdk and name != "marks_orbit":
            path=sdk / f"{name}.csv"
            assert sha256(path.read_bytes()).hexdigest() == checks[name]["prediction_file_sha256"]
            with path.open() as f:
                submitted=iter(list(csv.DictReader(f)))
        for fold,(tr,te) in enumerate(zip(train,test)):
            groups=defaultdict(list)
            donors=defaultdict(set)
            for n in tr:
                groups[K[n]].append(n)
                donors[T[n],Y[n]].add(n)
            for i in te:
                y = Y[i]
                near = set(groups[K[i]])
                kin = set(members[A[i]]) - set(te)
                assert kin <= near
                other = donors[T[i],y] - kin
                matches = len(near & other)
                d = len(kin)
                tr_prob = forecast(len(near),sum(Y[j] for j in near))
                if submitted is not None:
                    r = next(submitted)
                    assert (int(r["fold"]),int(r["row_id"])) == (fold,i)
                    assert (r["truth"]=="positive") == bool(y)
                    assert (r["prediction"]=="positive") == (tr_prob > F(1,2))
                    assert float(r["p_positive"]) == float(tr_prob)
                    assert float(r["p_negative"]) == float(1-tr_prob)
                    assert F(r["reference_positive"]) == tr_prob
                    assert int(r["support"]) == len(near)
                distributions = {"official": {0:F(1)}, "remove_orbit": {d:F(1)},
                                 "random_matched": urn(len(other), matches, d)}
                for scheme, dist in distributions.items():
                    for delta, prob in dist.items():
                        # Explicit deletion, not a subtraction of vote counts.
                        residual = near - set(sorted(kin)[:delta])
                        n = len(residual)
                        p = forecast(n,sum(Y[j] for j in residual))
                        loss = {"error": int((p > F(1,2)) != y), "brier": (p-y)**2,
                                "fallback": int(n == 0), "tie": int(p == F(1,2))}
                        for law,w in W.items():
                            for metric, value in loss.items():
                                report[law][scheme,metric] += w[i]*prob*value
                for law,w in W.items():
                    report[law]["bad"] += w[i]*(matches < d)
                    report[law]["exposed"] += w[i]*(d > 0)
        if submitted is not None:
            assert next(submitted,None) is None
        for law,w in W.items():
            vals = model["laws"][law]
            z = report[law]
            assert z.pop("bad") == sum(w)*F(vals["strong_match_impossible_mass"])
            assert z.pop("exposed") == sum(w)*F(vals["exposure_mass"])
            for (scheme,metric), got in z.items():
                assert got == sum(w)*F(vals[scheme][metric]), (name,law,scheme,metric)
        print("independent scores", name, flush=True)


def independent_perfect(q, s):
    # Bivariate generating function with i whole size-4 and j whole
    # size-8 packets. Local factors are integers because slots and
    # records within each complete packet are distinguishable.
    a,b = s.count(4),s.count(8)
    d = {(0,0):1}
    for cap in q:
        layer=defaultdict(int)
        for n in range(cap//4+1):
            for m in range((cap-4*n)//8+1):
                c = factorial(cap)//(factorial(cap-4*n-8*m)*factorial(n)*factorial(m))
                for (u,v), val in d.items():
                    if u+n<=a and v+m<=b:
                        layer[u+n,v+m] += val*c
        d=layer
    numerator=0
    for (i,j),c in d.items():
        labels=comb(a,i)*comb(b,j)*factorial(i)*factorial(j)
        numerator += (-1)**(i+j)*labels*c*factorial(sum(q)-4*i-8*j)
    return F(numerator,factorial(sum(q)))


def verify_capacity(W):
    # Search all count vectors and place directly, largest size first.
    result = read("capacity")
    for law,w in W.items():
        masses=[sum(w[i] for i in ids) for ids in members.values() if not Y[ids[0]]]
        # Bit j set in mask indicates a reachable singleton mass j. The
        # second dimension tracks a residual block of size zero, one or >=2.
        empty, single, larger = 1,0,0
        for m in masses:
            empty,single,larger = empty<<m, (single<<m)|empty, (larger<<m)|larger|single
        assert (empty|larger).bit_count() == result["identified"][law]["possible_distinct_errors"]
    for scenario in ("class", "class_ply"):
        target=result[scenario]
        pp=F(1)
        for z, item in target["group"].items():
            label=int(z[0])
            def belongs(i):
                return Y[i] == label and (scenario=="class" or T[i]==int(z[-1]))
            q=[sum(belongs(i) for i in te) for te in test]
            ids=[v for v in members.values() if belongs(v[0])]
            assert q == item["test_capacities"]
            s=list(map(len,ids))
            levels=sorted(set(s),reverse=True)
            values={law:[sorted([sum(w[j] for j in v) for v in ids if len(v)==c],reverse=True)
                         for c in levels] for law,w in W.items()}
            best = Counter()
            for choice in product(*(range(s.count(c)+1) for c in levels)):
                slots=list(q)
                blocks=[c for n,c in zip(choice,levels) for _ in range(n)]
                for b in blocks:
                    j=next((j for j,p in enumerate(slots) if p>=b),None)
                    if j is None:
                        break
                    slots[j] -= b
                else:
                    for law,by_size in values.items():
                        m=sum(sum(g[:j]) for g,j in zip(by_size,choice))
                        best[law]=max(best[law],m)
            for law,w in W.items():
                assert best[law] == item["laws"][law]["whole_max"]
                expectation=F(0)
                for v in ids:
                    mass=sum(w[i] for i in v)
                    for cap in q:
                        expectation += mass*prod(F(cap-j, sum(q)-j) for j in range(len(v)))
                assert expectation==F(item["laws"][law]["whole_mean"])
            if label == 0:
                v=independent_perfect(q,s)
                assert v==F(item["probability_all_spread"])
                pp*=v
        assert pp==F(target["probability_perfect"])
    print("sharp capacities, attainable errors, inclusion-exclusion verified")


def verify_subgroups(W):
    # Clockwise perimeter actions with independent vertical reversal.
    ring=(0,1,2,5,8,7,6,3)
    def move(k,sense,offset):
        return 4 if k==4 else ring[(sense*ring.index(k)+offset)%8]
    table=[tuple(move(j,s,o) for j in range(9)) for s,o in
           [(1,0),(1,6),(1,4),(1,2),(-1,2),(-1,6),(-1,0),(-1,4)]]
    for group in read("subgroups"):
        h=group["indices"]
        cert=[min("".join(s[j] for j in table[i]) for i in h) for s in B]
        assert len(set(cert))==group["groups"]
        fails=set()
        for te in test:
            train_keys={cert[i] for i in set(range(N))-set(te)}
            fails.update(i for i in te if cert[i] not in train_keys)
        for law,w in W.items():
            assert sum(w[j] for j in fails)==sum(w)*F(group["laws"][law]["fallback"])
            assert sum(w[j] for j in fails if not Y[j])==sum(w)*F(group["laws"][law]["error"])
    print("all subgroups verified")


T = [sum(x!="b" for x in s) for s in B]
A = [orbit(b) for b in B]
members=defaultdict(list)
for i,a in enumerate(A):
    members[a].append(i)
certify_projection()
weights=certify_histories()
print("all 19683 words and 362880 orders verified", flush=True)
verify_risk(weights)
verify_capacity(weights)
verify_subgroups(weights)

