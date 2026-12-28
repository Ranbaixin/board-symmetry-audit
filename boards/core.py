"""Pure-Python direct lookup and source verification. No estimator imports."""
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

CLASSES = ("negative", "positive")
OFFICIAL = ("occupancy", "marks", "marks_regions", "regions", "orbit")
AUXILIARY = ("marks_orbit",)
D = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8),
    (6, 3, 0, 7, 4, 1, 8, 5, 2),
    (8, 7, 6, 5, 4, 3, 2, 1, 0),
    (2, 5, 8, 1, 4, 7, 0, 3, 6),
    (2, 1, 0, 5, 4, 3, 8, 7, 6),
    (6, 7, 8, 3, 4, 5, 0, 1, 2),
    (0, 3, 6, 1, 4, 7, 2, 5, 8),
    (8, 5, 2, 7, 4, 1, 6, 3, 0),
)
INPUTS = {
    "board.arff": "09cb4ceb7d410dc7663a5ae8a4d9da6d82270468bdfa5d73a4161204cbb90133",
    "folds.arff": "e1661d4e98982a7525964fab33485f75d059bc0800756a56812b091215630413",
    "uci.zip": "c615fcd01bc23ab99daa36bbc30d897d53f7d3e151257880cada888c5451a586",
}
N = 958


def digest(data):
    return sha256(data).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path):
    if not __debug__:
        raise RuntimeError("Assertions are required")
    path = Path(path)
    data = {name: (path / name).read_bytes() for name in INPUTS}
    for name, value in data.items():
        assert digest(value) == INPUTS[name], name
    t = json.loads((path / "task.json").read_text())["task"]
    assert (int(t["task_id"]), int(t["task_type_id"])) == (49, 1)
    inp = {i["name"]: i for i in t["input"]}
    source = inp["source_data"]["data_set"]
    assert int(source["data_set_id"]) == 50 and source["target_feature"] == "Class"
    est = inp["estimation_procedure"]["estimation_procedure"]
    assert int(est["id"]) == 1 and est["type"] == "crossvalidation"
    with ZipFile(path / "uci.zip") as z:
        uci = z.read("tic-tac-toe.data")
    assert digest(uci) == "a996a756484d0cf8cbad1680d823aadbfcff8ae2d78c450e6999362d580301c5"
    assert data["board.arff"].split(b"@data")[1].strip() == uci.strip()
    B, Y = [], []
    for text in uci.decode().splitlines():
        *cells, y = text.split(",")
        assert len(cells) == 9 and set(cells) <= set("box")
        B.append("".join(cells))
        Y.append(CLASSES.index(y))
    assert len(set(B)) == len(B) == N and sum(Y) == 626
    folds = [([], []) for _ in range(10)]
    for line in data["folds.arff"].decode().split("@data")[1].strip().splitlines():
        role, row, repeat, fold = line.split(",")
        assert role in ("TRAIN", "TEST") and repeat == "0"
        folds[int(fold)][int(role == "TEST")].append(int(row))
    for tr, te in folds:
        assert sorted(tr + te) == list(range(N))
        assert all({B[i][j] for i in tr} == set("box") for j in range(9))
        assert sum(Y[i] for i in tr) * 2 > len(tr) + 7
    assert sorted(i for _, te in folds for i in te) == list(range(N))
    return B, Y, folds


def orbit(b):
    return min("".join(b[i] for i in perm) for perm in D)


def key(kind, b):
    if kind == "occupancy":
        return 9 - b.count("b")
    if kind == "marks":
        return b.count("x")
    if kind in ("marks_regions", "marks_orbit"):
        b = b.replace("o", "b")
    if kind in ("regions", "marks_regions"):
        return tuple("".join(sorted(b[i] for i in reg))
                     for reg in ((0, 2, 6, 8), (1, 3, 5, 7), (4,)))
    if kind in ("orbit", "marks_orbit"):
        return orbit(b)
    raise ValueError(kind)


def forecast(n0, n1):
    """Positive probability, conditional on the checked training majority."""
    assert n0 >= 0 and n1 >= 0
    return Q(n1, n0 + n1) if n0 + n1 else Q(1)


def direct(kind, B, Y, folds):
    K = [key(kind, b) for b in B]
    for fold, (train, test) in enumerate(folds):
        counts = Counter((K[i], Y[i]) for i in train)
        for i in test:
            k = K[i]
            n0, n1 = counts[k, 0], counts[k, 1]
            p = forecast(n0, n1)
            yield fold, i, Y[i], int(2*p > 1), p, n0 + n1

