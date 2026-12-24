"""Train the paper's two networks, MLP_best and CNN_best, on one ASCAD file.

    python -m paper3_ascad.networks mlp 0          # desync 0, about 6 minutes
    python -m paper3_ascad.networks cnn 100        # cut-down CNN, desync 100
    python -m paper3_ascad.networks cnn 100 --shrink 1 --epochs 75   # full size
    python -m paper3_ascad.networks mlp 100 --realign

Layers, optimiser and batch sizes follow ANSSI's own ASCAD_train_models.py.
The full CNN has 66.7 million weights and needs a GPU: one epoch takes about
4 minutes on 4 CPU cores, so 75 epochs take about 5 hours. `--shrink 4`
divides every layer width by 4 and is the default here.

Training stops and resumes safely: run the same command again after a crash.
"""
import argparse
import os
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import keras
import numpy as np
from keras import layers

from common import SEED, save_json
from paper3_ascad.align import realign
from paper3_ascad.attack import summary
from paper3_ascad.data import DATA_DIR, load

RESULTS = Path(__file__).parent / "results"
HELD_OUT = 5000  # profiling traces kept back to watch for overfitting
GUESSING_LOSS = float(np.log(256))  # loss of a model that knows nothing, 5.545


def mlp_best(samples):
    hidden = [layers.Dense(200, activation="relu") for _ in range(5)]
    return keras.Sequential(
        [keras.Input((samples,)), *hidden, layers.Dense(256, activation="softmax")]
    )


def cnn_best(samples, shrink):
    stack = [keras.Input((samples, 1))]
    for filters in (64, 128, 256, 512, 512):
        stack += [
            layers.Conv1D(filters // shrink, 11, activation="relu", padding="same"),
            layers.AveragePooling1D(2),
        ]
    stack += [
        layers.Flatten(),
        layers.Dense(4096 // shrink, activation="relu"),
        layers.Dense(4096 // shrink, activation="relu"),
        layers.Dense(256, activation="softmax"),
    ]
    return keras.Sequential(stack)


def train(kind, desync, shrink=4, epochs=None, rate=1e-5, aligned=False, seed=SEED):
    keras.utils.set_random_seed(seed)
    epochs = epochs or {"mlp": 200, "cnn": 75}[kind]
    batch = {"mlp": 100, "cnn": 200}[kind]
    name = f"{kind}_desync{desync}" + (f"_shrink{shrink}" if kind == "cnn" else "")
    name += "_realigned" * aligned + f"_lr{rate:g}_epochs{epochs}"
    name += f"_seed{seed}" * (seed != SEED)

    prof, attack = load(desync)
    grade = None
    if aligned:
        prof, attack, grade = realign(prof, attack)
    samples = prof["x"].shape[1]
    model = mlp_best(samples) if kind == "mlp" else cnn_best(samples, shrink)
    model.compile(keras.optimizers.RMSprop(rate), "sparse_categorical_crossentropy")

    shape = (-1, samples) if kind == "mlp" else (-1, samples, 1)
    x, y = prof["x"].reshape(shape), prof["y"]
    history = model.fit(
        x[:-HELD_OUT], y[:-HELD_OUT],
        validation_data=(x[-HELD_OUT:], y[-HELD_OUT:]),
        batch_size=batch, epochs=epochs, verbose=2,
        callbacks=[
            keras.callbacks.BackupAndRestore(DATA_DIR / f"backup_{name}"),
            keras.callbacks.CSVLogger(DATA_DIR / f"{name}.csv", append=True),
        ],
    )
    probs = model.predict(attack["x"].reshape(shape), batch_size=1000, verbose=0)
    np.save(DATA_DIR / f"{name}_attack_probs.npy", probs)
    result = {
        "weights": model.count_params(),
        "seed": seed,
        "epochs": epochs,
        "learning_rate": rate,
        "held_out_loss_last": round(history.history["val_loss"][-1], 4),
        "guessing_loss": round(GUESSING_LOSS, 4),
        **summary(np.log(probs + 1e-36), attack),
    }
    if grade:
        result["alignment"] = grade
    save_json(RESULTS / f"{name}.json", result)
    print(name, result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["mlp", "cnn"])
    ap.add_argument("desync", type=int, choices=[0, 50, 100])
    ap.add_argument("--shrink", type=int, default=4)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--rate", type=float, default=1e-5)
    ap.add_argument("--realign", action="store_true")
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args()
    train(a.kind, a.desync, a.shrink, a.epochs, a.rate, a.realign, a.seed)
