"""Train the paper's model and let the authors' own model score the same files.

The paper uses LightGBM as it comes: 100 trees with 31 leaves. The data set
also includes the model the authors trained, so we can test that one too.

    python -m paper4_ember.train     # a few minutes with 4 cores
"""
import time

import lightgbm as lgb
import numpy as np

from common import SEED
from paper4_ember.data import DATA_DIR, RAW
from paper4_ember.features import load

SETTINGS = {"objective": "binary", "num_leaves": 31, "seed": SEED, "deterministic": True,
            "force_col_wise": True, "verbose": -1}
TREES = 100


def train(X, y):
    return lgb.train(SETTINGS, lgb.Dataset(X, y), num_boost_round=TREES)


if __name__ == "__main__":
    X, y, _ = load("train")
    X_test, _, _ = load("test")

    start = time.time()
    model = train(X, y)
    print(f"trained in {time.time() - start:.0f} seconds")
    model.save_model(DATA_DIR / "model.txt")

    np.save(DATA_DIR / "scores_ours.npy", model.predict(X_test))
    authors = lgb.Booster(model_file=RAW / "ember_model_2017.txt")
    np.save(DATA_DIR / "scores_authors.npy", authors.predict(X_test))
