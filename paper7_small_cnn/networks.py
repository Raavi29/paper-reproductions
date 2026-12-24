"""Train the three small CNNs of Zaid et al. on ASCAD, one per shift level.

    python -m paper7_small_cnn.networks 0            # about 3 minutes
    python -m paper7_small_cnn.networks 50           # shift up to 50
    python -m paper7_small_cnn.networks 100          # shift up to 100
    python -m paper7_small_cnn.networks 0 --seed 43 --rate 0.001

Layers, batch sizes, learning rates and input scaling follow the authors' code
(github.com/gabzai/Methodology-for-efficient-CNN-architectures-in-SCA). The
data and the scoring come from paper3_ascad.
"""
import argparse
import os
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import keras
import numpy as np
from keras import layers

from common import SEED, save_json
from paper3_ascad.attack import summary
from paper3_ascad.data import load

HERE = Path(__file__).parent
EPOCHS = 50
TRAIN = 45000  # the other 5,000 profiling traces are held out
SETUPS = {  # shift: convolution blocks (filters, width, pooling), dense layers, batch, top rate
    0: ([(4, 1, 2)], [10, 10], 50, 5e-3),
    50: ([(32, 1, 2), (64, 25, 25), (128, 3, 4)], [15, 15, 15], 256, 5e-3),
    100: ([(32, 1, 2), (64, 50, 50), (128, 3, 2)], [20, 20, 20], 256, 1e-2),
}


def build(desync, samples=700):
    blocks, dense, _, _ = SETUPS[desync]
    stack = [keras.Input((samples, 1))]
    for filters, width, pool in blocks:
        stack += [
            layers.Conv1D(filters, width, padding="same", activation="selu", kernel_initializer="he_uniform"),
            layers.BatchNormalization(),
            layers.AveragePooling1D(pool),
        ]
    stack.append(layers.Flatten())
    stack += [layers.Dense(n, activation="selu", kernel_initializer="he_uniform") for n in dense]
    stack.append(layers.Dense(256, activation="softmax"))
    return keras.Sequential(stack)


@keras.saving.register_keras_serializable()
class OneCycle(keras.optimizers.schedules.LearningRateSchedule):
    """Learning rate goes up to `top`, back down, then fades out in the last fifth."""

    def __init__(self, top, steps):
        self.top, self.steps = top, steps

    def __call__(self, step):
        ops = keras.ops
        step = ops.cast(step, "float32")
        half = 0.4 * self.steps
        climb = 1 - ops.abs(step - half) / half  # 0 at the start, 1 at the top, 0 again
        fade = (step - 2 * half) / (self.steps - 2 * half)
        return self.top * 0.1 * ops.where(step <= 2 * half, 1 + 9 * climb, 1 - 0.99 * fade)

    def get_config(self):
        return {"top": self.top, "steps": self.steps}


def scale(train, *others, how):
    """The authors standardise every sample point and squeeze it to 0..1, only without shifts."""
    if how == "none":
        return (train, *others)
    mean, std = train.mean(axis=0), train.std(axis=0)
    parts = [(x - mean) / std for x in (train, *others)]
    if how == "standard":
        return parts
    low, high = parts[0].min(axis=0), parts[0].max(axis=0)
    return [(x - low) / (high - low) for x in parts]


def train(desync, seed=SEED, how=None, top=None):
    keras.utils.set_random_seed(seed)
    how = how or ("0to1" if desync == 0 else "none")
    prof, attack = load(desync)
    x, x_attack = scale(prof["x"].astype("float32"), attack["x"].astype("float32"), how=how)
    order = np.random.default_rng(seed).permutation(len(x))
    fit, held = order[:TRAIN], order[TRAIN:]

    _, _, batch, authors_top = SETUPS[desync]
    top = top or authors_top
    model = build(desync)
    steps = EPOCHS * int(np.ceil(TRAIN / batch))
    # Compiling the tiny network halves its training time and changes nothing else.
    speed = {"jit_compile": True, "steps_per_execution": 100} if desync == 0 else {}
    model.compile(keras.optimizers.Adam(OneCycle(top, steps)), "sparse_categorical_crossentropy", **speed)
    history = model.fit(
        x[fit][..., None], prof["y"][fit],
        validation_data=(x[held][..., None], prof["y"][held]),
        batch_size=batch, epochs=EPOCHS, verbose=2,
    )
    probs = model.predict(x_attack[..., None], batch_size=1000, verbose=0)
    name = f"desync{desync}_{how}_rate{top}_seed{seed}"
    (HERE / "data").mkdir(exist_ok=True)
    np.save(HERE / "data" / f"{name}_attack_probs.npy", probs)
    result = {
        "weights": model.count_params(),
        "input_scaling": how,
        "top_learning_rate": top,
        "seed": seed,
        "held_out_loss_last": round(history.history["val_loss"][-1], 4),
        **summary(np.log(probs + 1e-36), attack),
    }
    save_json(HERE / "results" / f"{name}.json", result)
    print(name, result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("desync", type=int, choices=[0, 50, 100])
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--scale", choices=["none", "standard", "0to1"])
    ap.add_argument("--rate", type=float, help="top learning rate, the authors' one if left out")
    a = ap.parse_args()
    train(a.desync, a.seed, a.scale, a.rate)
