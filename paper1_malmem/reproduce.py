"""Rebuild Table 3 (single models) and Table 4 (stacked models) of the paper.

The paper does not state the split, the scaling or any model setting, so this
uses an 80/20 stratified random split, no scaling and scikit-learn defaults.
"""
import time
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression, Perceptron
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from common import SEED, save_json, score
from paper1_malmem.baseline import random_split
from paper1_malmem.data import features, load

OUT = Path(__file__).parent / "results" / "reproduce.json"

# Printed in the paper: precision, recall, F1, accuracy.
PAPER = {
    "RF": (0.98, 0.97, 0.97, 0.97),
    "NB": (0.92, 0.92, 0.92, 0.92),
    "DT": (0.97, 0.97, 0.97, 0.97),
    "KNN": (0.95, 0.95, 0.95, 0.95),
    "SVM": (0.91, 0.90, 0.90, 0.90),
    "LP": (0.61, 0.59, 0.53, 0.60),
    "NB+LP+DT -> SVM": (0.96, 0.95, 0.95, 0.95),
    "SVM+LP+DT -> KNN": (0.97, 0.96, 0.96, 0.96),
    "NB+LP+RF -> LR": (0.98, 0.97, 0.97, 0.97),
    "NB+RF+DT -> LR": (0.99, 0.99, 0.99, 0.99),
}


def single(name):
    return {
        "RF": lambda: RandomForestClassifier(random_state=SEED, n_jobs=-1),
        "NB": GaussianNB,
        "DT": lambda: DecisionTreeClassifier(random_state=SEED),
        "KNN": lambda: KNeighborsClassifier(n_jobs=-1),
        "SVM": lambda: SVC(random_state=SEED, cache_size=1000),
        "LP": lambda: Perceptron(random_state=SEED),
        "LR": lambda: LogisticRegression(random_state=SEED, max_iter=1000),
    }[name]()


def build(name):
    """Turn 'NB+RF+DT -> LR' into a stacked model, or 'RF' into a single one."""
    if "->" not in name:
        return single(name)
    bases, meta = name.split(" -> ")
    return StackingClassifier(
        estimators=[(b, single(b)) for b in bases.split("+")],
        final_estimator=single(meta),
        cv=5,
    )


def run():
    df = load()
    cols = features(df)
    train, test = random_split(df)
    results = {}
    for name, printed in PAPER.items():
        model = build(name).fit(train[cols], train["label"])
        start = time.perf_counter()
        pred = model.predict(test[cols])
        ms = (time.perf_counter() - start) / len(test) * 1000
        results[name] = {
            "paper": dict(zip(("precision", "recall", "f1", "accuracy"), printed)),
            "ours": score(test["label"], pred),
            "ms_per_row": round(ms, 4),
        }
        print(name, results[name]["ours"], flush=True)
    return results


if __name__ == "__main__":
    save_json(OUT, run())
