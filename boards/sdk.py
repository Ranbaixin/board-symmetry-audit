"""Recompute locally through the official OpenML SDK. No run is published."""
from pathlib import Path
import csv
import sys
import json
from fractions import Fraction
from importlib.metadata import version
from itertools import product
import os

import numpy as np
import openml
from openml.extensions.sklearn import SklearnExtension
from openml.flows.functions import _create_flow_from_xml
from core import CLASSES, N, OFFICIAL, digest, direct, load, orbit, write
from models import MODELS, build_model


def encode_rows(X):
    return ["".join(x) for x in X.itertuples(index=False, name=None)]


def check(X, Y, task, folds):
    assert tuple(task.class_labels) == CLASSES
    assert task.task_id == 49 and task.dataset_id == 50
    assert task.get_split_dimensions() == (1, 10, 1)
    xf, yf = task.get_X_and_y(dataset_format="dataframe")
    assert encode_rows(xf) == X and list(yf) == [CLASSES[y] for y in Y]
    for fold, (train, test) in enumerate(folds):
        ta, tb = task.get_train_test_split_indices(fold=fold)
        assert train == ta.tolist() and test == tb.tolist()
    return xf, yf


def check_cube(model, template):
    """Check complete ternary-cube partition without endpoint labels."""
    import pandas as pd
    cube = list(product("box", repeat=9))
    data = pd.DataFrame(cube, columns=template.columns)
    matrix = model[:-1].transform(data)
    assert matrix.shape == (3**9, 3)
    squared = np.rint(matrix ** 2).astype(int)
    assert np.max(np.abs(matrix - np.sqrt(squared))) < 1e-10
    d = {}
    for b, key in zip(cube, map(tuple, squared)):
        canonical = orbit(b)
        assert d.setdefault(key, canonical) == canonical
    assert len(d) == len(set(d.values())) == 2862


def verify_sdk(task, kind, data, private):
    B, Y, folds = data
    xf, yf = check(B, Y, task, folds)
    reference = list(direct(kind, *data))
    run, flow = openml.runs.run_model_on_task(
        build_model(kind), task, avoid_duplicate_runs=False, seed=4901,
        n_jobs=1, upload_flow=False, return_flow=True, add_local_measures=False)
    assert len(run.data_content) == N
    packet = flow._to_xml()
    if isinstance(packet, str):
        packet = packet.encode()
    (private / f"{kind}.xml").write_bytes(packet)
    restored = SklearnExtension().flow_to_model(_create_flow_from_xml(packet))
    replay = []
    for f, (tr, te) in enumerate(folds):
        restored.fit(xf.iloc[tr], yf.iloc[tr])
        if f == 0 and kind == "orbit":
            check_cube(restored, xf)
        co = tuple(restored.classes_)
        assert co == CLASSES
        predict = restored.predict(xf.iloc[te])
        proba = restored.predict_proba(xf.iloc[te])
        replay.extend((f, i, pred, *q) for i, pred, q in zip(te, predict, proba))
    assert len(replay) == len(reference)
    src = private / f"{kind}.csv"
    err = Fraction(0)
    classification = []
    disagreements = 0
    maximum = 0
    with src.open("x", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["repeat", "fold", "sample", "row_id", "prediction", "truth",
                      "p_negative", "p_positive", "reference_positive", "support"])
        for row, back, ref in zip(run.data_content, replay, reference):
            f, i, y, pred, p, n = ref
            a, b, c, d, e, g, h, j = row
            assert (a, b, c, d, e, g) == (0, f, 0, i, CLASSES[pred], CLASSES[y])
            assert back[:3] == (f, i, CLASSES[pred])
            delta = max(abs(float(h)-float(1-p)), abs(float(j)-float(p)),
                        abs(float(back[3])-float(1-p)), abs(float(back[4])-float(p)))
            assert delta < 1.e-12, (kind, delta)
            maximum = max(maximum, delta)
            out.writerow([int(a), int(b), int(c), int(d), e, g, float(h), float(j), str(p), n])
            classification.append((pred, p))
            err += (p-y)**2
            disagreements += int(pred != y)
    return {
        "flow": flow.name,
        "xml_roundtrip_rows": len(replay),
        "sdk_vs_direct_rows": len(reference),
        "prediction_file_sha256": digest(src.read_bytes()),
        "brier_positive": str(err/N),
        "accuracy": str(Fraction(N-disagreements, N)),
        "num_errors": disagreements,
        "max_probability_difference": maximum,
        "flow_external_version": flow.external_version,
    }, classification


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Use sdk.py source-directory new-private-directory")
    os.umask(0o077)
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=False)
    data = load(sys.argv[1])
    task = openml.tasks.get_task(49, download_splits=True)
    write(out/"training-test-order.json", data[2])
    assert MODELS == OFFICIAL
    answers = {}
    signatures = {}
    for kind in MODELS:
        a, b = verify_sdk(task, kind, data, out)
        answers[kind] = a
        assert b not in signatures.values(), kind
        signatures[kind] = b
        print(kind, a["num_errors"], a["max_probability_difference"],
              a["prediction_file_sha256"], flush=True)
    write(out / "checked.json", dict(
        task=49, data=50, num_predictions=N*len(MODELS), models=answers,
        order_sha256=digest((out/"training-test-order.json").read_bytes()),
        versions={p: version(p) for p in ("openml", "scikit-learn", "scipy", "numpy", "pandas")},
    ))


if __name__ == "__main__":
    main()

