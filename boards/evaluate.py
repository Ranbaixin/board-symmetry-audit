"""Score the fixed tests, controlled deletions, sampling laws and D4 subgroups."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import sys
from core import D, OFFICIAL, AUXILIARY, N, direct, forecast, key, load, write
from population import population


def stats(n0, n1, y):
    p = forecast(n0, n1)
    return (Q((2*p > 1) != y), (p-y)**2, Q(n0+n1 == 0), Q(n0 == n1 != 0))


def hypergeom(pool, matching, take):
    assert 0 <= matching <= pool and 0 <= take <= pool
    n = comb(pool, take)
    return [(j, Q(comb(matching, j)*comb(pool-matching, take-j), n))
            for j in range(max(0, take-pool+matching), min(take, matching)+1)]


def counterfactual(kind, data, A, T, weights):
    B, Y, splits = data
    K = [key(kind, b) for b in B]
    assert len({(a, k, t, y) for a, k, t, y in zip(A, K, T, Y)}) == len(set(A))
    case = {}
    for tr, te in splits:
        counts = Counter((K[j], Y[j]) for j in tr)
        by_type = Counter((T[j], Y[j]) for j in tr)
        fine = Counter((T[j], Y[j], K[j]) for j in tr)
        sx = Counter(A[j] for j in tr)
        for i in te:
            k, y, t = K[i], Y[i], T[i]
            n0, n1 = counts[k, 0], counts[k, 1]
            d = sx[A[i]]
            # Donors outside the row's orbit, with the same endpoint class and ply.
            pool = by_type[t, y] - d
            matching = fine[t, y, k] - d
            assert pool >= d
            unchanged = stats(n0, n1, y)
            tab = [stats(n0-j*(1-y), n1-j*y, y) for j in range(d+1)]
            targeted = tab[d]
            h = hypergeom(pool, matching, d)
            assert sum(prob for j, prob in h) == 1
            control = tuple(sum(prob*tab[j][z] for j, prob in h) for z in range(4))
            # Removing all same-key true labels gives the targeted prediction
            # whenever enough such donors exist.
            assert (matching >= d) == (h[-1][0] == d)
            assert all(unchanged[z] <= control[z] <= targeted[z] for z in range(3))
            case[i] = (unchanged, control, targeted, d, matching)
    assert len(case) == N
    for f, i, y, pred, p, n in direct(kind, *data):
        assert case[i][0][:3] == (int(y != pred), (p-y)**2, int(n == 0))
    out = {}
    for law, w in weights.items():
        total = sum(w)
        def avg(func):
            return sum(w[i]*func(case[i]) for i in range(N))/Q(total)
        block = {}
        for h, cond in enumerate(("official", "random_matched", "remove_orbit")):
            block[cond] = {m: str(avg(lambda row: row[h][j]))
                           for j, m in enumerate(("error", "brier", "fallback", "tie"))}
        for j, name in enumerate(("error", "brier")):
            block[name+"_contrast"] = {
                "random_minus_official": str(avg(lambda row: row[1][j]-row[0][j])),
                "targeted_minus_random": str(avg(lambda row: row[2][j]-row[1][j])),
                "targeted_minus_official": str(avg(lambda row: row[2][j]-row[0][j])),
            }
        block["exposure_mass"] = str(avg(lambda row: int(row[3] > 0)))
        block["strong_match_impossible_mass"] = str(avg(lambda row: int(row[3] > row[4])))
        block["strong_match_possible_and_exposed_mass"] = str(
            avg(lambda row: int(0 < row[3] <= row[4])))
        out[law] = block
    return dict(keys=len(set(K)), laws=out)


def composition(i, j):
    return D.index(tuple(D[i][v] for v in D[j]))


def subgroups(B, Y, splits, weights):
    assert len(set(D)) == 8
    subs = []
    for r in range(8):
        for tail in combinations(range(1, 8), r):
            h = (0, *tail)
            if all(composition(i, j) in h for i in h for j in h):
                subs.append(h)
    assert len(subs) == 10
    output = []
    for h in subs:
        keys = [min("".join(b[j] for j in D[i]) for i in h) for b in B]
        assert len(set(zip(keys, Y))) == len(set(keys))
        missed = []
        for tr, te in splits:
            training = {keys[i] for i in tr}
            missed.extend(i for i in te if keys[i] not in training)
        output.append(dict(
            indices=list(h), order=len(h), groups=len(set(keys)),
            unsupported=len(missed), errors=sum(Y[i] == 0 for i in missed),
            laws={law: {"fallback": str(Q(sum(w[i] for i in missed), sum(w))),
                        "error": str(Q(sum(w[i] for i in missed if Y[i] == 0), sum(w)))}
                  for law, w in weights.items()}))
    for a in output:
        for b in output:
            if set(a["indices"]) <= set(b["indices"]):
                assert a["errors"] >= b["errors"]
                assert a["unsupported"] >= b["unsupported"]
    return output


def main():
    data = load(sys.argv[1])
    B, Y, folds = data
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True, parents=True)
    A, T, W, inventory = population(B, Y)
    write(out/"population.json", inventory)
    write(out/"subgroups.json", subgroups(B, Y, folds, W))
    result = {}
    for kind in OFFICIAL + AUXILIARY:
        value = counterfactual(kind, data, A, T, W)
        result[kind] = value
        print(kind, "keys", value["keys"])
        for law, stats_ in value["laws"].items():
            print(law, *[round(float(Q(stats_[s][m])), 7)
                for m in ("error", "brier")
                for s in ("official", "random_matched", "remove_orbit")])
    write(out/"risk.json", result)


if __name__ == "__main__":
    main()

