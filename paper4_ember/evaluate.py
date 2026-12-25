"""Score our model, the authors' model and two simple baselines on the test files.

    python -m paper4_ember.evaluate     # about 1 minute, after train
"""
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.tree import DecisionTreeClassifier

from common import SEED, save_json
from paper4_ember.data import DATA_DIR
from paper4_ember.features import GROUPS, load
from paper4_ember.train import train

HERE = Path(__file__).parent
PAPER_LIMIT = 0.871
LIBRARY = 637  # below 0 when the file header says "DLL"


def limit_for(scores, malicious, false_alarms):
    """The lowest limit that keeps false alarms on these files at or below the given share."""
    good = np.sort(scores[~malicious])[::-1]
    return float(good[int(false_alarms * len(good))])


def rates(scores, malicious, limit):
    """Share of good files that raise an alarm, and share of malicious files caught."""
    alarm = scores > limit
    return float(alarm[~malicious].mean()), float(alarm[malicious].mean())


def grade(scores, malicious):
    out = {"auc": round(float(roc_auc_score(malicious, scores)), 5)}
    for name, share in (("0.1%", 0.001), ("1%", 0.01)):
        limit = limit_for(scores, malicious, share)
        out[f"caught_at_{name}"] = round(rates(scores, malicious, limit)[1], 4)
        out[f"limit_at_{name}"] = round(limit, 3)
    return out


def general_columns():
    start = sum(list(GROUPS.values())[:list(GROUPS).index("general")])
    return slice(start, start + GROUPS["general"])


if __name__ == "__main__":
    X, y, _ = load("train")
    X_test, y_test, month = load("test")
    malicious = y_test == 1
    result = {}

    # Baseline 1: the best single yes/no question, found on 20,000 training files.
    some = np.sort(np.random.default_rng(SEED).choice(len(y), 20_000, replace=False))
    question = DecisionTreeClassifier(max_depth=1, random_state=SEED).fit(X[some], y[some])
    column, border = int(question.tree_.feature[0]), float(question.tree_.threshold[0])
    alarm = question.predict(X_test) == 1
    result["one_question"] = {
        "column": column, "border": round(border, 4), "accuracy": round(float((alarm == malicious).mean()), 4),
        "false_alarms": round(float(alarm[~malicious].mean()), 4), "caught": round(float(alarm[malicious].mean()), 4)}

    # Baseline 2: the same method, but it only sees 10 general facts such as the file size.
    ten = general_columns()
    result["ten_general_facts"] = grade(train(np.array(X[:, ten]), y).predict(np.array(X_test[:, ten])), malicious)

    library = np.array(X_test[:, LIBRARY]) < 0
    for who in ("authors", "ours"):
        scores = np.load(DATA_DIR / f"scores_{who}.npy")
        result[who] = grade(scores, malicious)
        false, caught = rates(scores, malicious, PAPER_LIMIT)
        result[who]["at_paper_limit"] = {"false_alarms": round(false, 5), "caught": round(caught, 4)}
        result[who]["at_paper_limit_by_month"] = {
            str(m): [round(r, 5) for r in rates(scores[month == m], malicious[month == m], PAPER_LIMIT)]
            for m in np.unique(month)}
        limit = limit_for(scores, malicious, 0.001)
        result[who]["by_type"] = {
            name: {"good": int((part & ~malicious).sum()), "malicious": int((part & malicious).sum()),
                   **dict(zip(("false_alarms", "caught"), (round(r, 5) for r in rates(scores[part], malicious[part], limit))))}
            for name, part in (("libraries", library), ("programs", ~library))}

    for name, row in result.items():
        print(name, row)
    save_json(HERE / "results/evaluate.json", result)
