"""Exact finite certificates for the D4 representation. No benchmark rows."""
from collections import Counter
from itertools import combinations, permutations, product
from math import prod
from pathlib import Path
import sys
from core import D, orbit, write

TRIPLES = {
    "near": ((0, 1, 3), (1, 2, 5), (3, 6, 7), (5, 7, 8)),
    "far": ((0, 2, 7), (0, 5, 6), (1, 6, 8), (2, 3, 8)),
}


def poly(b, weights=(1,4,9)):
    return (int(b[4]),) + tuple(
        sum(prod(weights[int(b[j])] for j in triple) for triple in group)
        for group in TRIPLES.values())


def subset_group(indices, ordered=False):
    return tuple(sorted({tuple(g[i] for i in indices) if ordered else
                         tuple(sorted(g[i] for i in indices)) for g in D}))


def deck(b, group, ordered=False):
    return tuple(sorted(tuple(b[i] for i in s) if ordered else
                        tuple(sorted(b[i] for i in s)) for s in group))


def ternary():
    assert all(subset_group(g[0]) == g for g in TRIPLES.values())
    table, cells = {}, set()
    for b in product("012", repeat=9):
        c = orbit(b)
        code = poly(b)
        assert table.setdefault(code, c) == c
        if b[4] == "0":
            cells.add(c)
    assert len(table) == len(set(table.values())) == 2862
    assert len(cells) == 954
    linear = len(set(poly(b,(1,2,3)) for b in cells))
    shapes = sorted({subset_group(s) for r in range(1,4)
                     for s in combinations(range(9),r)})
    assert len(shapes) == 27
    scores = {}
    for group in shapes:
        name = "".join(map(str,group[0]))
        scores[name] = len({deck(b, group) for b in cells})
    assert max(scores.values()) < 954
    pair_shapes = sorted({subset_group(s, True) for s in permutations(range(9),2)})
    def pair(b):
        return tuple(deck(b,g,True) for g in pair_shapes)
    pair_counts = {str(r): len({pair(b) for b in cells if int(max(b)) < r})
                   for r in (2,3)}
    assert pair_counts == {"2":49, "3":918}
    # Synthetic binary arrays, independent of the archive.
    u,v = "000101101","001101001"
    assert orbit(u) != orbit(v) and pair(u) == pair(v)
    assert poly(u) != poly(v)
    # Recolouring with only two symbols can lose distinct orbits.
    def rim(c,e):
        return (c[0], e[0], c[1], e[3], 0, e[1], c[3], e[2], c[2])
    c=(0,0,1,2)
    a,b=rim(c,c),rim(c,(0,1,2,0))
    assert orbit(tuple(map(str,a))) != orbit(tuple(map(str,b)))
    for f in product("01",repeat=3):
        assert orbit(tuple(f[i] for i in a)) == orbit(tuple(f[i] for i in b))
    return dict(symbols=3, square_words=3**9, square_orbits=len(table),
                perimeter_orbits=len(cells), unordered_single_shape_counts=scores,
                pair_counts_by_palette=pair_counts,
                ordered_pair_shapes=len(pair_shapes), linear_perimeter_signatures=linear)


def patterns(prefix=(0,), maximum=0):
    """Restricted growth words represent all possible equalities of 8 colours."""
    if len(prefix) == 8:
        yield prefix
        return
    for j in range(maximum+2):
        yield from patterns(prefix+(j,), max(maximum, j))


def across_palettes():
    # Independent cyclic description. C[i],E[i],C[i+1] run clockwise.
    def pictures(c,e):
        a = {(c[i:]+c[:i], e[i:]+e[:i]) for i in range(4)}
        d, f = (c[0],c[3],c[2],c[1]), e[::-1]
        return a | {(d[i:]+d[:i], f[i:]+f[:i]) for i in range(4)}
    def observe(c,e):
        return (sorted(sorted((x,e[i-1],e[i])) for i,x in enumerate(c)),
                sorted(sorted((x,c[(i+1)%4],e[i-2])) for i,x in enumerate(c)))
    classes, tested = Counter(), Counter()
    for word in patterns():
        q = 1+max(word)
        classes[q] += 1
        c,e=word[:4],word[4:]
        wanted=observe(c,e)
        equivalent=pictures(c,e)
        # Counts of each colour in the two decks give its corner count
        # plus twice its side count, and twice its corner count plus its side count.
        left = set(permutations(c))
        right = set(permutations(e))
        for d,f in product(left,right):
            if (d,f) in equivalent:
                continue
            assert observe(d,f) != wanted
            tested[q] += 1
    assert sum(classes.values()) == 4140 and sum(tested.values()) == 623672
    return dict(partitions_by_palette=dict(classes),
                inequivalent_same_margin_comparisons=dict(tested))


def main():
    if not __debug__:
        raise RuntimeError("Assertions are required")
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    result = {"ternary": ternary(), "all_palettes": across_palettes()}
    write(out/"invariance.json", result)
    print("full ternary cube, pair witness, projections and all equality types verified")


if __name__ == "__main__":
    main()

