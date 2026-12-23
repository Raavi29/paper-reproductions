"""Things every paper folder shares: the seed, scoring and saving results."""
import json
from pathlib import Path

from sklearn.metrics import accuracy_score, precision_recall_fscore_support

SEED = 42


def score(y_true, y_pred):
    """Accuracy plus weighted precision, recall and F1 (weighted = by class size)."""
    p, r, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(p), 4),
        "recall": round(float(r), 4),
        "f1": round(float(f1), 4),
    }


def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")
