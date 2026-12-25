"""Extension: set the alarm limit before seeing the test files, and let the model get old.

The paper picks its limit on the test files themselves. In real use nobody can
do that. Here a model learns from all files up to one month, gets its limit
from the good files of the next month, and then has to live with it.

    python -m paper4_ember.ageing     # about 10 minutes with 4 cores
"""
import numpy as np

from common import save_json
from paper4_ember.data import DATA_DIR
from paper4_ember.evaluate import HERE, limit_for, rates
from paper4_ember.features import load
from paper4_ember.train import train

FALSE_ALARMS = 0.001
MONTHS = [f"2017-{m:02d}" for m in range(3, 13)]


def later_scores(last):
    """Scores for every file newer than month `last`, from a model that learned up to `last`."""
    X, y, month = load("train")
    X_test, y_test, month_test = load("test")
    rows = np.searchsorted(month, last, side="right")  # the files are sorted by month
    kept = DATA_DIR / f"scores_up_to_{last}.npy"
    if not kept.exists():
        model = train(X[:rows], y[:rows])
        np.save(kept, np.concatenate([model.predict(part) for part in (X[rows:], X_test) if len(part)]))
    return np.load(kept), np.concatenate([y[rows:], y_test]) == 1, np.concatenate([month[rows:], month_test])


def follow(last):
    """False alarms and catch rate after the month that set the limit, in all and month by month."""
    scores, malicious, month = later_scores(last)
    check, *later = [m for m in MONTHS if m > last]
    now = month == check
    limit = limit_for(scores[now], malicious[now], FALSE_ALARMS)
    after = np.isin(month, later)
    false, caught = rates(scores[after], malicious[after], limit)
    out = {"all": {"false_alarms": round(false, 5), "caught": round(caught, 4)}}
    for m in later:
        now = month == m
        false, caught = rates(scores[now], malicious[now], limit)
        ideal = limit_for(scores[now], malicious[now], FALSE_ALARMS)
        out[m] = {"false_alarms": round(false, 5), "caught": round(caught, 4),
                  "caught_with_limit_from_this_month": round(rates(scores[now], malicious[now], ideal)[1], 4)}
    return {"limit": round(limit, 3), "after": out}


if __name__ == "__main__":
    result = {}
    for last in MONTHS[:-2]:
        result[last] = follow(last)
        print("learned up to", last, result[last], flush=True)
        save_json(HERE / "results/ageing.json", result)
