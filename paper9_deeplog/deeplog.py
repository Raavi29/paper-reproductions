"""DeepLog: an LSTM that guesses the next log line.

Trained on normal sessions only, it reads the last 10 log keys and gives every
possible key a probability of coming next. If the key that really comes next
is not among its 9 best guesses, the line is abnormal, and so is the session.

    python -m paper9_deeplog.deeplog            # about 10 minutes
    python -m paper9_deeplog.deeplog --seed 43 --epochs 10
"""
import argparse
import os
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import keras
import numpy as np
from keras import layers

from common import SEED, save_json
from paper9_deeplog.data import load

RESULTS = Path(__file__).parent / "results"
WINDOW, GUESSES = 10, 9  # h and g in the paper
KEYS = 30  # the files use log keys 1 to 28, and 0 fills up sessions that are too short


def windows(sessions):
    """Every run of 10 keys with the key that follows, and which session it is from."""
    seen, targets, owner = [], [], []
    for number, keys in enumerate(sessions):
        keys = (0,) * (WINDOW + 1 - len(keys)) + keys
        for i in range(len(keys) - WINDOW):
            seen.append(keys[i : i + WINDOW])
            targets.append(keys[i + WINDOW])
            owner.append(number)
    return np.array(seen, np.int32), np.array(targets), np.array(owner)


def lstm():
    return keras.Sequential([
        keras.Input((WINDOW,), dtype="int32"),
        layers.Lambda(lambda x: keras.ops.one_hot(x, KEYS)),
        layers.LSTM(64, return_sequences=True),
        layers.LSTM(64),
        layers.Dense(KEYS, activation="softmax"),
    ])


def score(false_alarms, missed, abnormal):
    caught = abnormal - missed
    precision, recall = caught / (caught + false_alarms), caught / abnormal
    return {
        "false_alarms": int(false_alarms),
        "missed": int(missed),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(2 * precision * recall / (precision + recall), 4),
    }


def worst_rank(model, sessions):
    """Per session, how far down the list of guesses the least expected key was."""
    place = {}
    back = np.array([place.setdefault(s, len(place)) for s in sessions])
    different = list(place)
    x, y, owner = windows(different)
    pairs, where = np.unique(np.column_stack([x, y]), axis=0, return_inverse=True)
    probs = model.predict(pairs[:, :WINDOW], batch_size=4096, verbose=0)
    mine = probs[np.arange(len(pairs)), pairs[:, WINDOW]]
    rank = (probs > mine[:, None]).sum(axis=1)  # 0 = the best guess
    worst = np.zeros(len(different), int)
    np.maximum.at(worst, owner, rank[where.ravel()])
    return worst[back]


def run(seed=SEED, epochs=100):
    keras.utils.set_random_seed(seed)
    x, y, _ = windows(load("hdfs_train"))
    model = lstm()
    model.compile("adam", "sparse_categorical_crossentropy")
    history = model.fit(x, y, batch_size=512, epochs=epochs, verbose=2)
    normal = worst_rank(model, load("hdfs_test_normal"))
    abnormal = worst_rank(model, load("hdfs_test_abnormal"))
    result = {
        "seed": seed,
        "epochs": epochs,
        "last_training_loss": round(history.history["loss"][-1], 4),
        "by_guesses": {
            g: score((normal >= g).sum(), (abnormal < g).sum(), len(abnormal)) for g in range(5, 13)
        },
    }
    save_json(RESULTS / f"deeplog_epochs{epochs}_seed{seed}.json", result)
    print(result["last_training_loss"], result["by_guesses"][GUESSES])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--epochs", type=int, default=100)
    a = ap.parse_args()
    run(a.seed, a.epochs)
