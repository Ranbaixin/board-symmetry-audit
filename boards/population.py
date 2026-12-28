"""Enumerate reachable endpoints and compare four finite sampling laws."""
from collections import Counter
from fractions import Fraction as Q
from math import factorial as fact
from core import orbit

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6))
LAWS = ("boards", "orbits", "histories", "uniform_moves")


def completed(b, c):
    return [set(t) for t in LINES if all(b[i] == c for i in t)]


def population(B, Y):
    # Count ordered histories by forward propagation with immediate stopping.
    level = Counter({"b"*9: 1})
    endpoints = {}
    for t in range(10):
        following = Counter()
        for b, h in level.items():
            x, o = completed(b, "x"), completed(b, "o")
            assert not (x and o)
            if x or o or t == 9:
                # Independently obtain the legal history count from the
                # intersection of lines that must contain the final move.
                assert b not in endpoints
                if x or o:
                    assert bool(x) == bool(t % 2)
                    last = len(set.intersection(*(x or o)))
                    assert h == last * fact((t-1)//2) * fact(t//2)
                else:
                    last = 5
                    assert h == fact(5)*fact(4)
                endpoints[b] = (int(bool(x)), last, h)
            else:
                symbol = "xo"[t % 2]
                for i in range(9):
                    if b[i] == "b":
                        following[b[:i]+symbol+b[i+1:]] += h
        level = following
    assert not level and sorted(endpoints) == sorted(B)
    assert [endpoints[b][0] for b in B] == Y
    A = [orbit(b) for b in B]
    multiplicity = Counter(A)
    H = [endpoints[b][2] for b in B]
    T = [9-b.count("b") for b in B]
    M = [h * fact(9-t) for h, t in zip(H, T)]
    weights = {
        "boards": [1 for _ in B],
        "orbits": [8//multiplicity[a] for a in A],
        "histories": H,
        "uniform_moves": M,
    }
    assert [sum(weights[w]) for w in LAWS] == [958, 1104, 255168, 362880]
    assert len(multiplicity) == 138
    strata = Counter((T[i], Y[i], endpoints[b][1], H[i]) for i, b in enumerate(B))
    inventory = []
    for (t, y, last, h), n in sorted(strata.items()):
        cells = [i for i, b in enumerate(B)
                 if (T[i], Y[i], endpoints[b][1], H[i]) == (t, y, last, h)]
        inventory.append(dict(
            ply=t, positive=y, possible_last_cells=last, histories_per_board=h,
            boards=n, orbits=len({A[i] for i in cells}),
            histories=sum(H[i] for i in cells), move_permutations=sum(M[i] for i in cells),
            mass={w: str(Q(sum(weights[w][i] for i in cells), sum(weights[w]))) for w in LAWS},
        ))
    return A, T, weights, inventory

