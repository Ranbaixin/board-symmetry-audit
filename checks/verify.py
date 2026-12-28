"""Audit the board report without downloads, row files or estimator imports.

Python 3.10+ standard library. Run with assertions enabled.
Copyright 2026 Ran Baixin. SPDX-License-Identifier: Apache-2.0
Developed with OpenAI Codex (GPT-6).

The legal states are synthesized from first-stop rules. The public folds
are represented only by their margins, SDK checks and reported aggregates.
Checking row order or predictions requires the separate source replay.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, factorial as fact, isclose, lcm, prod
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
TABLES = ("population", "risk", "invariance", "capacity", "orbit_folds",
          "subgroups", "sdk_verified")
MODELS = ("occupancy", "marks", "marks_regions", "regions", "orbit", "marks_orbit")
IDS = (10596379, 10596382, 10596385, 10596386, 10596387)
LAWS = ("boards", "orbits", "histories", "uniform_moves")
MASS = (958, 1104, 255168, 362880)
SIZES = (1, 2, 4, 8)
CORNERS = (0, 2, 8, 6)
SIDES = (1, 5, 7, 3)
CUBE = tuple(product(range(3), repeat=9))
LINES = tuple((i, i+1, i+2) for i in (0, 3, 6)) + tuple(
    (i, i+3, i+6) for i in (0, 1, 2)) + ((0, 4, 8), (2, 4, 6))


def read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def perms():
    """Square isometries in cyclic coordinates on the perimeter."""
    rim = (0, 1, 2, 5, 8, 7, 6, 3)
    for start, step in product(range(0, 8, 2), (1, -1)):
        m = dict(zip(rim, (rim[(start+step*i) % 8] for i in range(8))))
        yield tuple(m.get(i, 4) for i in range(9))


D4 = tuple(perms())


def image(board, g):
    return tuple(board[i] for i in g)


def orbit(board):
    return min(image(board, g) for g in D4)


def keys(board):
    marks = tuple(int(x == 1) for x in board)
    def zones(v):
        return tuple(tuple(sorted(v[i] for i in z)) for z in (CORNERS, SIDES, (4,)))
    return (9-board.count(0), sum(marks), zones(marks), zones(board),
            orbit(board), orbit(marks))


def values(board):
    """Blank 0, X 1, O 2. Recover labels and legal multiplicities."""
    x, o = board.count(1), board.count(2)
    if not 0 <= x-o <= 1:
        return None
    t = x+o
    wins = [s for s in LINES if board[s[0]] and len({board[i] for i in s}) == 1]
    if wins:
        player = 1 if x > o else 2
        if any(board[s[0]] != player for s in wins):
            return None
        a = len(set.intersection(*map(set, wins)))
        if not a:
            return None
        y = int(player == 1)
    elif t == 9:
        y, a = 0, 5
    else:
        return None
    histories = a*fact((t-1)//2)*fact(t//2)
    return t, y, a, histories


def weights(t, histories, size):
    return size, 8, histories*size, histories*size*fact(9-t)


def universe(db):
    groups = defaultdict(list)
    for v in CUBE:
        p = values(v)
        if p is not None:
            groups[orbit(v)].append((keys(v), p))
    assert len(groups) == 138 and sum(map(len, groups.values())) == 958
    assert Counter(map(len, groups.values())) == {1: 2, 2: 2, 4: 30, 8: 104}
    packets, by = [], defaultdict(list)
    for k, rows in groups.items():
        assert len(set(rows)) == 1
        features, (t, y, a, h) = rows[0]
        sz = len(rows)
        assert len({image(k, g) for g in D4}) == sz
        packet = (features, t, y, sz, weights(t, h, sz))
        packets.append(packet)
        by[t, y, a, h].append(packet)
    assert all(y for _, _, y, sz, _ in packets if sz == 1)
    assert len(by) == len(db["population"]) == 7
    for row in db["population"]:
        key = tuple(row[k] for k in ("ply", "positive", "possible_last_cells",
                                     "histories_per_board"))
        bag = by[key]
        assert len(bag) == row["orbits"]
        for j, name in enumerate(LAWS):
            mass = sum(p[-1][j] for p in bag)
            assert mass == row[("boards", "orbits", "histories", "move_permutations")[j]] * (
                8 if name == "orbits" else 1)
            assert Q(mass, MASS[j]) == Q(row["mass"][name])
    assert tuple(sum(p[-1][j] for p in packets) for j in range(4)) == MASS
    assert sum(s for _, _, y, s, _ in packets if y) == 626
    assert [len({p[0][j] for p in packets}) for j in range(6)] == [5, 3, 23, 62, 138, 51]
    print("Reconstructed 958 boards and 138 orbits from first-stop rules")
    return packets


def shape_maps(db):
    tables = db["invariance"]
    ternary = tables["ternary"]
    assert ternary["symbols"] == 3 and ternary["square_words"] == len(CUBE) == 19683
    classes = {orbit(v) for v in CUBE}
    assert len(classes) == ternary["square_orbits"] == 3*954
    words = [v for v in classes if v[4] == 0]
    assert len(words) == ternary["perimeter_orbits"] == 954

    def shape(seq, ordered=False):
        return frozenset(tuple(g[i] for i in seq) if ordered else
                         tuple(sorted(g[i] for i in seq)) for g in D4)

    near, far = shape((0, 1, 3)), shape((0, 2, 7))
    assert len(near) == len(far) == 4

    def code(v, z):
        return tuple(sum(prod(z[v[j]] for j in s) for s in shape) for shape in (near, far))
    assert len({code(v, (1, 4, 9)) for v in words}) == 954
    assert len({code(v, (1, 2, 3)) for v in words}) == ternary["linear_perimeter_signatures"] == 672

    def bag(v, s):
        return tuple(sorted(tuple(sorted(v[i] for i in row)) for row in s))
    shapes = {shape(a) for k in range(1, 4) for a in combinations(range(9), k)}
    counts = {"".join(map(str, min(s))): len({bag(v, s) for v in words}) for s in shapes}
    assert counts == ternary["unordered_single_shape_counts"]
    assert len(counts) == 27 and max(counts.values()) == 408
    pair = {shape((i, j), True) for i, j in product(range(9), repeat=2) if i != j}
    assert len(pair) == ternary["ordered_pair_shapes"] == 12
    v, w = (tuple(map(int, s)) for s in ("000101101", "001101001"))
    assert orbit(v) != orbit(w)
    for s in pair:
        assert Counter((v[i], v[j]) for i, j in s) == Counter((w[i], w[j]) for i, j in s)
    def rim(a, b):
        out = [0]*9
        for pos, item in zip(CORNERS+SIDES, a+b):
            out[pos] = item
        return tuple(out)
    v, w = rim("0012", "0012"), rim("0012", "0120")
    assert orbit(v) != orbit(w)
    for r in product(range(2), repeat=3):
        assert orbit(tuple(r[int(i)] for i in v)) == orbit(tuple(r[int(i)] for i in w))

    # Check the size of the general-palette comparison, leaving the exhaustive
    # comparison of all candidate decks to boards/invariance.py.
    parts, pairs = Counter(), Counter()
    def visit(a):
        if len(a) < 8:
            for val in range(max(a)+2):
                visit(a+(val,))
            return
        k = str(max(a)+1)
        parts[k] += 1
        v = rim(a[:4], a[4:])
        arrangements = prod(fact(4)//prod(fact(n) for n in Counter(g).values())
                            for g in (a[:4], a[4:]))
        changes = arrangements-len({image(v, g) for g in D4})
        if changes:
            pairs[k] += changes
    visit((0,))
    assert parts == tables["all_palettes"]["partitions_by_palette"]
    assert pairs == tables["all_palettes"]["inequivalent_same_margin_comparisons"]
    assert sum(parts.values()) == 4140 and sum(pairs.values()) == 623672
    print("Checked ternary signatures, both counterexamples and comparison counts")


def close(v, q):
    assert isclose(v, float(q), abs_tol=1e-12, rel_tol=0), (v, q)


def runs_and_loss(db, packets):
    sdk, risk = db["sdk_verified"], db["risk"]
    runs, params = (read("official/"+name+".json") for name in ("runs", "parameters"))
    assert sha256((ROOT / "official/parameters.json").read_bytes()).hexdigest() == (
        "12325f865d6cf4f036e17c812d1edde6b2dfaec9d2d45e5cbf7cf6f4afcbd482")
    assert tuple(r["run_id"] for r in runs) == IDS
    assert len(set(r["setup_id"] for r in runs)) == 5
    assert sdk["num_predictions"] == 4790 and (sdk["task"], sdk["data"]) == (49, 50)
    assert set(params) == set(sdk["models"]) == set(MODELS[:-1])
    for name, r in zip(MODELS, runs):
        assert r["key"] == name and r["author"] == "Ran Baixin" and r["evaluated"]
        assert (r["n"], r["dataset"], r["task"]) == (958, 50, 49)
        assert r["metric"] == "predictive_accuracy" and r["selected"] == [list(range(9))]
        assert r["run_url"] == "https://www.openml.org/r/"+str(r["run_id"])
        assert all(len(r["sha256"][key]) == 64 for key in ("description", "predictions"))
        checks, pooled = r["checks"]["predictive_accuracy"], r["pooled"]
        s = sdk["models"][name]
        assert s["sdk_vs_direct_rows"] == s["xml_roundtrip_rows"] == 958
        assert s["max_probability_difference"] == 0
        assert checks["available_folds"] == 10
        for v in (r["value"], checks["score"], checks["weighted_mean_of_folds"],
                  checks["pooled"], pooled["accuracy"]):
            close(v, Q(s["accuracy"]))
        assert pooled["correct"] == 958-s["num_errors"] == 958*Q(s["accuracy"])
        orig = risk[name]["laws"]["boards"]["official"]
        assert Q(orig["error"]) == 1-Q(s["accuracy"])
        assert Q(orig["brier"]) == Q(s["brier_positive"])
        close(pooled["brier"], Q(orig["brier"]))
        sel = dict(params[name]["settings"])
        assert sel["radius"] == 1e-5 and sel["outlier_label"] == "most_frequent"
        if name in MODELS[:3]:
            assert sel["threshold"] == int(name != "occupancy")
        else:
            assert sel["fill_value"] == 3
        if name == "orbit":
            assert sel["degree"] == 3 and sel["interaction_only"]
    assert set(risk) == set(MODELS)
    for i, name in enumerate(MODELS):
        obj = risk[name]
        assert len({p[0][i] for p in packets}) == obj["keys"]
        for j, law in enumerate(LAWS):
            row = obj["laws"][law]
            exposed = 1-Q(sum(p[-1][j] for p in packets if p[3] == 1), MASS[j])
            assert Q(row["exposure_mass"]) == exposed
            assert (Q(row["strong_match_impossible_mass"]) +
                    Q(row["strong_match_possible_and_exposed_mass"])) == exposed
            for loss in ("error", "brier"):
                a, b, c = [Q(row[key][loss]) for key in ("official", "random_matched", "remove_orbit")]
                assert 0 <= a <= b <= c <= 1
                contrast = row[loss+"_contrast"]
                assert Q(contrast["random_minus_official"]) == b-a
                assert Q(contrast["targeted_minus_random"]) == c-b
                assert Q(contrast["targeted_minus_official"]) == c-a
            if name in MODELS[:2]:
                assert row["random_matched"] == row["remove_orbit"]
            if name == "occupancy":
                draws = sum(u[j] for _, t, y, _, u in packets if t == 9 and not y)
                assert Q(row["official"]["error"]) == Q(draws, MASS[j])
            if name in MODELS[4:]:
                # Every nonsingleton full orbit is split. The two singleton
                # positives have keys of their own in both compared rules.
                count = Counter(p[0][i] for p in packets)
                assert all(count[k[i]] == 1 for k, _, _, size, _ in packets if size == 1)
                assert len({(p[0][i], p[2]) for p in packets}) == len(count)
                for field in ("official", "random_matched"):
                    assert Q(row[field]["error"]) == Q(row[field]["brier"]) == 0
                    assert Q(row[field]["fallback"]) == 1-exposed
                lone = [p for p in packets if count[p[0][i]] == 1]
                expected = Q(sum(p[-1][j] for p in lone if not p[2]), MASS[j])
                assert Q(row["remove_orbit"]["error"]) == Q(row["remove_orbit"]["brier"]) == expected
                assert Q(row["remove_orbit"]["fallback"]) == Q(sum(p[-1][j] for p in lone), MASS[j])
    rows = [risk[k]["laws"]["boards"] for k in MODELS]
    for field, metric, counts in (
        ("official", "error", [16, 304, 176, 16, 0, 0]),
        ("random_matched", "error", [16, 304, 176, 16, 0, 0]),
        ("remove_orbit", "error", [16, 304, 206, 122, 332, 76]),
        ("remove_orbit", "fallback", [0, 0, 26, 142, 958, 138])):
        assert [958*Q(r[field][metric]) for r in rows] == counts
    assert [958*Q(r["strong_match_impossible_mass"]) for r in rows] == [0, 0, 78, 219, 956, 169]
    # Class-pure lookup means the errors after reversing the fallback
    # are exactly the currently unsupported positives.
    for name, after in (("orbit", 626), ("marks_orbit", 62)):
        table = risk[name]["laws"]["boards"]
        for role, expected in (("official", 2), ("remove_orbit", after)):
            u = table[role]
            assert 958*(Q(u["fallback"])-Q(u["error"])) == expected
    sub = {tuple(x["indices"]): x for x in db["subgroups"]}
    assert len(sub) == 10
    for keys, a, b in [((0,), 332, 958), ((0, 1, 2, 3), 0, 2),
                       ((0, 2, 4, 5), 0, 12), (tuple(range(8)), 0, 2)]:
        assert (sub[keys]["errors"], sub[keys]["unsupported"]) == (a, b)
    print("Checked five run receipts, six risk tables, four weighting laws and targeted pure keys")

def count_choices(fill, size):
    return fact(fill)//fact(fill-size) if 0 <= size <= fill else 0


def perfect(quotas, counts):
    """Inclusion-exclusion for fixed *labelled* negative packets."""
    m, n = counts[4], counts[8]
    @cache
    def assign(fold, a, b):
        if fold < 0:
            return int(a == b == 0)
        limit = quotas[fold]
        return sum(comb(a, i)*comb(b, j)*count_choices(limit, 4*i+8*j)*
                   assign(fold-1, a-i, b-j)
                   for i in range(min(a, limit//4)+1)
                   for j in range(min(b, (limit-4*i)//8)+1))
    return sum(Q((-1)**(a+b)*comb(m, a)*comb(n, b)*assign(9, a, b),
                 count_choices(sum(quotas), 4*a+8*b))
               for a in range(m+1) for b in range(n+1))


def quota_results(db, packets):
    cap = db["capacity"]
    for j, law in enumerate(LAWS):
        # Count possible isolated-negative masses with one integer bit set per sum.
        bits = [1]+[0]*47
        for _, _, y, _, value in packets:
            if not y:
                for k in reversed(range(47)):
                    bits[k+1] |= bits[k] << value[j]
        allowed = 0
        for k, a in enumerate(bits):
            if k != 46:  # A residual group cannot consist of a single merged orbit.
                assert 1 <= 49-k-int(k < 47) <= 89
                allowed |= a
        masses = []
        while allowed:
            bit = allowed & -allowed
            masses.append(bit.bit_length()-1)
            allowed -= bit
        if law == "boards":
            assert masses == list(range(0, 325, 4))+[332]
        assert cap["identified"][law] == dict(
            minimum=masses[0], maximum=masses[-1], denominator=MASS[j],
            first=masses[:5], last=masses[-5:], possible_distinct_errors=len(masses))

    for level in ("class", "class_ply"):
        data = cap[level]
        prob = Q(1)
        assigned = Counter()
        for name, group in data["group"].items():
            y = int(name[0])
            bucket = [u for u in packets if u[2] == y and
                      ("_" not in name or u[1] == int(name[-1]))]
            q = group["test_capacities"]
            assert len(q) == 10 and sum(q) == sum(u[3] for u in bucket)
            assigned.update({(y, i): v for i, v in enumerate(q)})
            counts = Counter(u[3] for u in bucket)
            assert counts == {int(s): v for s, v in group["orbit_sizes"].items()}
            if not y:
                p = perfect(q, counts)
                assert p == Q(group["probability_all_spread"])
                prob *= p
            sizes = tuple(sorted(counts, reverse=True))
            slots = {s: s*sum(a//s for a in q) for s in sizes}
            feasible = [m for m in product(*(range(counts[s]+1) for s in sizes))
                        if all(sum(n*t for n, t in zip(m, sizes) if t >= s)
                               <= slots[s] for s in sizes)]
            for j, law in enumerate(LAWS):
                weights_by_size = {s: sorted((u[-1][j] for u in bucket if u[3] == s),
                                             reverse=True) for s in sizes}
                row = group["laws"][law]
                assert row["total_weight"] == sum(u[-1][j] for u in bucket)
                def score(m):
                    return sum(sum(weights_by_size[s][:a]) for s, a in zip(sizes, m))
                witness = tuple(row["whole_counts"].get(str(s), 0) for s in sizes)
                assert witness in feasible and score(witness) == row["whole_max"] == max(map(score, feasible))
                expected = sum(Q(sum(comb(u, s) for u in q), comb(sum(q), s))*
                               sum(weights_by_size[s]) for s in sizes)
                assert expected == Q(row["whole_mean"])
        assert all(assigned[y, i] == cap["class"]["group"][str(y)]["test_capacities"][i]
                   for y in (0, 1) for i in range(10))
        assert prob == Q(data["probability_perfect"])
        for j, law in enumerate(LAWS):
            for kind, prefix in (("max", "min"), ("mean", "mean")):
                whole = [(int(k[0]), Q(x["laws"][law]["whole_"+kind]))
                         for k, x in data["group"].items()]
                assert Q(data["laws"][law][prefix+"_accuracy"]) == 1-sum(
                    v for y, v in whole if not y)/MASS[j]
                assert Q(data["laws"][law][prefix+"_exposure"]) == 1-sum(
                    v for _, v in whole)/MASS[j]
    print("Checked attainable masses, eight margin groups and exact perfect-score probabilities")


def limits(packets):
    """Expected error for each possible single-fold capacity vector.

    Use integers for the distribution of held-out row counts within a key.
    Record the selected mass jointly with each row count. On crossing the
    two labels, the training vote gives the mass of test mistakes directly.
    """
    avail = Counter((u[2], u[3]) for u in packets)
    features = []
    for i in range(6):
        by = defaultdict(lambda: defaultdict(list))
        for keys_, _, y, s, weights_ in packets:
            by[keys_[i]][y, s].append(weights_)
        signatures = Counter()
        for group in by.values():
            signatures[tuple(tuple((len(group[y, s]), tuple(map(sum, zip(*group[y, s]))))
                                   for s in SIZES) for y in (0, 1))] += 1
        features.append(signatures)

    @cache
    def selected(y, seats, signature):
        # coefficient of z^h is (choices, four held-out weights over choices)
        terms = {0: (1, (0,)*4)}
        choices = 1
        for s, take, (hit, total) in zip(SIZES, seats, signature):
            population = avail[y, s]
            per_fold = comb(population, take)
            choices *= per_fold
            result = {}
            for h in range(max(0, take-population+hit), min(take, hit)+1):
                ways = comb(hit, h)*comb(population-hit, take-h)
                with_one = ways*h//hit if hit else 0
                for k, (count, vector) in terms.items():
                    r = k+s*h
                    a, b = result.get(r, (0, (0,)*4))
                    vector_sum = tuple(b[j]+ways*vector[j]+(
                        total[j]*with_one*count if h else 0) for j in range(4))
                    result[r] = (a+count*ways, vector_sum)
            terms = result
        assert sum(a for a, _ in terms.values()) == choices
        all_rows = sum(s*h[0] for s, h in zip(SIZES, signature))
        return [(all_rows-h, a, vec) for h, (a, vec) in terms.items()]

    @cache
    def scores(q, n0, u, v):
        b = q % 2
        seats = ((0, 0, n0//4-2*u, u), (b, b, (q-n0-3*b)//4-2*v, v))
        den = prod(comb(avail[y, s], c) for y, counts in enumerate(seats)
                   for s, c in zip(SIZES, counts))
        out = []
        for key_type in features:
            sums = [0]*4
            for (left, right), multiplicity in key_type.items():
                for n, a, x in selected(0, seats[0], left):
                    for r, b, y in selected(1, seats[1], right):
                        # Equal positive-sized counts give negative, both zero positive.
                        copies, mass = (a, y) if n and n >= r else (b, x)
                        for j in range(4):
                            sums[j] += copies*multiplicity*mass[j]
            out.extend(Q(v, den*d) for v, d in zip(sums, MASS))
        return tuple(out)
    return scores


def check_designs(db, packets):
    cap = db["capacity"]["class"]["group"]
    orig = cap["0"]["test_capacities"]
    sizes = [x+y for x, y in zip(orig, cap["1"]["test_capacities"])]
    assert sorted(sizes) == [95]*2+[96]*8 and sum(orig) == 332
    all_scores = limits(packets)
    target = db["orbit_folds"]
    # Dynamic count over ALL multiples of four. Use the nearest candidates
    # only after checking that no other vector ties their objective.
    dp = {(0, 0): 1}
    for size, previous in zip(sizes, orig):
        layer = Counter()
        for (assigned, cost), n in dp.items():
            for a in range(0, size+1, 4):
                penalty = cost+abs(a-previous)
                if penalty <= 14:
                    layer[assigned+a, penalty] += n
        dp = layer
    assert [(c, n) for (s, c), n in dp.items() if s == 332] == [(14, 8)]
    templates = Counter(tuple(sorted(zip(sizes, z))) for z in product((32, 36), repeat=10)
                        if sum(z) == 332 and sum(abs(x-y) for x, y in zip(z, orig)) == 14)
    assert len(templates) == 2 and sum(templates.values()) == 8
    grand = 0
    for template, multiplicity in templates.items():
        loc = "odd" if (95, 36) in template else "even"
        table = target[loc]
        assert table["placements"] == multiplicity
        types = ((96, 32), (96, 36), (95, 32), (95, 36))
        assert table["frame_counts"] == [template.count(z) for z in types]
        # Track deficits in the size-eight counts so the state grid is small.
        need = (36, 68)
        top = [(n//8, (q-n-3*(q % 2))//8) for q, n in template]
        gap = tuple(sum(x[j] for x in top)-need[j] for j in (0, 1))
        terms = []
        for (q, n), (a, b) in zip(template, top):
            terms.append({(i, j): all_scores(q, n, a-i, b-j)
                          for i in range(min(gap[0], a)+1)
                          for j in range(min(gap[1], b)+1)})
        scale = lcm(*(z.denominator for opts in terms for vals in opts.values() for z in vals))
        states = {(0, 0): (1, (0,)*24, (0,)*24)}
        for opts in terms:
            layer = {}
            for (i, j), row in opts.items():
                v = tuple(x.numerator*(scale//x.denominator) for x in row)
                for (r, s), (n, lo, hi) in states.items():
                    k = i+r, j+s
                    if any(x > y for x, y in zip(k, gap)):
                        continue
                    lower = tuple(a+b for a, b in zip(lo, v))
                    upper = tuple(a+b for a, b in zip(hi, v))
                    if k in layer:
                        m, a, b = layer[k]
                        layer[k] = (m+n, tuple(map(min, a, lower)), tuple(map(max, b, upper)))
                    else:
                        layer[k] = (n, lower, upper)
            states = layer
        ways, lo, hi = states[gap]
        assert ways == table["matrices_per_placement"]
        grand += ways*multiplicity
        for j, (model, law) in enumerate(product(MODELS, LAWS)):
            ref = table["error"][model][law]
            assert (Q(lo[j], scale), Q(hi[j], scale)) == (Q(ref["min"]), Q(ref["max"]))
    assert grand == target["all"]["matrices"] == 83_835_180
    for m, law in product(MODELS, LAWS):
        for key, func in (("min", min), ("max", max)):
            assert Q(target["all"]["error"][m][law][key]) == func(
                Q(target[where]["error"][m][law][key]) for where in ("even", "odd"))
    err = target["all"]["error"]
    assert Q(err["marks_regions"]["boards"]["max"]) < Q(err["orbit"]["boards"]["min"])
    assert Q(err["marks_regions"]["histories"]["min"]) > Q(err["orbit"]["histories"]["max"])
    print("Rebuilt 83,835,180 capacity matrices by counting feasible paths and checked all extrema")


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    db = {k: read("boards/aggregates/"+k+".json") for k in TABLES}
    packets = universe(db)
    shape_maps(db)
    runs_and_loss(db, packets)
    quota_results(db, packets)
    check_designs(db, packets)
    print("Offline report checks passed. Source-data replay is a separate check.")


if __name__ == "__main__":
    main()
