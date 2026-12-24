"""Attack with the three networks the authors trained and published.

    python -m paper7_small_cnn.pretrained     # about 1 minute

Extension: the smallest network was trained on traces without a shift. We line
up the shifted traces (see paper3_ascad/align.py) and give them to that same
network, without training it again.
"""
import urllib.request
from pathlib import Path

import h5py
import numpy as np

from common import save_json
from paper3_ascad.align import find_positions
from paper3_ascad.attack import mean_rank, traces_needed
from paper3_ascad.data import load
from paper7_small_cnn.networks import HERE, build, scale

SOURCE = (
    "https://raw.githubusercontent.com/gabzai/Methodology-for-efficient-CNN-architectures-in-SCA/"
    "master/ASCAD/N0%3D{0}/ASCAD_trained_models/ASCAD_desync{0}"
)


def authors_network(desync):
    path = HERE / "data" / f"authors_desync{desync}.h5"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(SOURCE.format(desync), path)
    with h5py.File(path, "r") as f:
        saved = f["model_weights"]
        weights = [saved[l][w][()] for l in saved.attrs["layer_names"] for w in saved[l].attrs["weight_names"]]
    model = build(desync)
    model.set_weights(weights)
    return model


def attack_with(model, x, attack):
    probs = model.predict(x[..., None], batch_size=1000, verbose=0)
    # 1,000 random draws instead of the usual 100: these networks are close to each other.
    ranks = mean_rank(np.log(probs + 1e-36), attack, traces=1000, repeats=1000)
    return {"traces_needed": traces_needed(ranks), "mean_rank_after_100": round(float(ranks[99]), 2)}, probs


def move_back(x, positions, home, average):
    """Shift every trace so its position becomes `home`.

    The shift pushed some samples out of the trace for good. Those places get
    the value of the average training trace, which tells the network nothing.
    """
    columns = np.arange(x.shape[1]) + (positions - home)[:, None]
    moved = x[np.arange(len(x))[:, None], np.clip(columns, 0, x.shape[1] - 1)]
    return np.where((columns >= 0) & (columns < x.shape[1]), moved, average)


def run():
    results = {}
    for desync in (0, 50, 100):
        prof, attack = load(desync)
        model = authors_network(desync)
        how = "0to1" if desync == 0 else "none"
        _, x = scale(prof["x"].astype("float32"), attack["x"].astype("float32"), how=how)
        results[f"desync{desync}"], probs = attack_with(model, x, attack)
        results[f"desync{desync}"]["weights"] = model.count_params()
        np.save(HERE / "data" / f"authors_desync{desync}_attack_probs.npy", probs)
        print(desync, results[f"desync{desync}"], flush=True)

    original, _ = load(0)
    small = authors_network(0)
    for desync in (50, 100):
        _, attack = load(desync)
        # The same reference as in the unshifted traces, so both end up in the same place.
        home, positions = find_positions(original["x"], attack["x"])
        x = move_back(attack["x"], positions, int(np.median(home)), original["x"].mean(axis=0))
        _, x = scale(original["x"].astype("float32"), x.astype("float32"), how="0to1")
        results[f"desync{desync}_lined_up_small_network"], probs = attack_with(small, x, attack)
        np.save(HERE / "data" / f"lined_up_desync{desync}_attack_probs.npy", probs)
        print(desync, "lined up", results[f"desync{desync}_lined_up_small_network"], flush=True)
    return results


if __name__ == "__main__":
    save_json(HERE / "results" / "pretrained.json", run())
