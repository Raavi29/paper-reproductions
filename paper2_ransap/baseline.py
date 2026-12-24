"""Random Forest baseline on RanSAP, plus the paper's other two models.

Settings from Section 4 of the paper: detection time 30 s, window 10 s that
moves 1 s at a time, Random Forest with 10 trees of depth 10, 5 folds, F1
averaged equally over classes.

The paper does not say whether its folds split windows or whole runs. Windows
that start 1 s apart share 9 s of data, so splitting windows puts near copies
of the same moment on both sides. Both versions are scored here.
"""
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_predict
from sklearn.multiclass import OneVsRestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from common import SEED, save_json
from paper2_ransap.data import FEATURES, WINDOW, load

OUT = Path(__file__).parent / "results" / "baseline.json"
PART = "original/win7-250gb-ssd"
DETECT_SECONDS = 30
TARGETS = ("class26", "class12", "class2")


def forest():
    return RandomForestClassifier(n_estimators=10, max_depth=10, random_state=SEED, n_jobs=-1)


MODELS = {
    "random_forest": forest,
    # Scaling is not mentioned in the paper. Without it, the LBA variances
    # (about 1e14) drown out entropy (0 to 1) in both of these models.
    "knn_scaled": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(5)),
    "svm_scaled": lambda: make_pipeline(StandardScaler(), OneVsRestClassifier(SVC())),
}


def first_seconds(table, seconds=DETECT_SECONDS):
    """Keep only the windows that end within the detection time."""
    return table[table["start"] + WINDOW <= seconds]


def macro_f1(model, table, target, by_run, cols=FEATURES):
    """Mean F1 over 5 folds, splitting whole runs or single windows."""
    fold_type = StratifiedGroupKFold if by_run else StratifiedKFold
    folds = fold_type(n_splits=5, shuffle=True, random_state=SEED)
    groups = table["run"] if by_run else None
    x, y = table[cols], table[target]
    pred = cross_val_predict(model, x, y, cv=folds, groups=groups)
    fold_scores = [
        f1_score(y.iloc[test], pred[test], average="macro")
        for _, test in folds.split(x, y, groups=groups)
    ]
    return round(float(np.mean(fold_scores)), 3)


def run():
    table = first_seconds(load(PART))
    return {
        name: {
            target: {
                "windows_split": macro_f1(make(), table, target, by_run=False),
                "runs_split": macro_f1(make(), table, target, by_run=True),
            }
            for target in TARGETS
        }
        for name, make in MODELS.items()
    }


if __name__ == "__main__":
    results = run()
    save_json(OUT, results)
    for name, scores in results.items():
        for target, s in scores.items():
            print(f"{name:14} {target:8} {s}")
