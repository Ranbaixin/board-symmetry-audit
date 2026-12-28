"""Task 49 models. Stock scikit-learn classes with scipy.linalg.norm."""
from itertools import combinations
from scipy.linalg import norm
from sklearn.cluster import FeatureAgglomeration
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.neighbors import RadiusNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import Binarizer, FunctionTransformer, OrdinalEncoder, PolynomialFeatures

MODELS = ("occupancy", "marks", "marks_regions", "regions", "orbit")


def _length():
    return FunctionTransformer(norm, kw_args={"axis": 1, "keepdims": True})


def _zones(first, second):
    # One agglomeration cluster fixes the complete second block irrespective
    # of the internally computed dendrogram. It performs the same norm.
    return ColumnTransformer([
        ("corners", _length(), first),
        ("edges", FeatureAgglomeration(n_clusters=1, pooling_func=norm), second),
        ("center", "passthrough", [4]),
    ], n_jobs=1)


def build_model(kind):
    if kind not in MODELS:
        raise ValueError(kind)
    # The official training sets all exhibit b,o,x in every column.
    steps = [("symbols", OrdinalEncoder())]
    if kind in ("occupancy", "marks", "marks_regions"):
        steps.append(("active", Binarizer(threshold=0 if kind == "occupancy" else 1)))
    else:
        # A deterministic 0 -> 3 recoding. The input has no missing values.
        # No statistic is estimated. Blank, O and X get codes 3, 1 and 2.
        steps.append(("positive", SimpleImputer(
            missing_values=0, strategy="constant", fill_value=3)))
    if kind in ("occupancy", "marks"):
        steps.append(("count", _length()))
    elif kind in ("marks_regions", "regions"):
        steps.append(("spatial", _zones([0, 2, 6, 8], [1, 3, 5, 7])))
    else:
        ct = ((0, 1, 3), (1, 2, 5), (3, 6, 7), (5, 7, 8))
        et = ((0, 2, 7), (0, 5, 6), (1, 6, 8), (2, 3, 8))
        # PolynomialFeatures emits orders 1,2,3 in lexicographic order.
        terms = [a for degree in (1, 2, 3) for a in combinations(range(9), degree)]
        steps.append(("triples", PolynomialFeatures(
            degree=3, interaction_only=True, include_bias=False)))
        steps.append(("spatial", _zones(
            [terms.index(t) for t in ct], [terms.index(t) for t in et])))
    steps.append(("tabulate", RadiusNeighborsClassifier(
        radius=1e-5, outlier_label="most_frequent", algorithm="kd_tree", n_jobs=1)))
    return Pipeline(steps)

