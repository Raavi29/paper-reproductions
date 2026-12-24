"""Test the paper's main claim with the authors' own trained networks.

Training the full CNN needs a GPU, but ANSSI publishes the trained networks
inside its 4.4 GB data zip. This script reads only the six network files out
of the zip (about 1.4 GB), checks them against the SHA-256 values in ANSSI's
README, loads the weights into the layers built in networks.py, and attacks.

    python -m paper3_ascad.pretrained
"""
import hashlib
from pathlib import Path

import numpy as np

from common import save_json
from paper3_ascad.attack import summary
from paper3_ascad.data import DATA_DIR, load
from paper3_ascad.networks import cnn_best, mlp_best
from remote_zip import open_zip

OUT = Path(__file__).parent / "results" / "pretrained.json"
ZIP_URL = "https://static.data.gouv.fr/resources/ascad/20180530-163000/ASCAD_data.zip"
MLP = "mlp_best_ascad_desync{}_node200_layernb6_epochs200_classes256_batchsize100.h5"
CNN = "cnn_best_ascad_desync{}_epochs75_classes256_batchsize200.h5"
SHA256 = {  # from ANSSI's README for the fixed key database
    ("mlp", 0): "d97a6e0f742744d0854752fce506b4a0612e0b86d0ec81a1144aada4b6fb35a3",
    ("mlp", 50): "582a590c69df625fd072f837c98e147a83e4e20e04465ff48ca233b02bc75925",
    ("mlp", 100): "9f4d761197b91b135ba24dd84104752b7e32f192ceed338c26ddba08725663a9",
    ("cnn", 0): "11ff0613d71ccd026751cb90c2043aff24f98adb769cb7467e9daf47567645be",
    ("cnn", 50): "be9045672095a094d70d2ee1f5a76277cab6a902c51e4ebf769282f464828a11",
    ("cnn", 100): "866d3ea0e357e09ff30fdc9c39b6ef3096262c50cebd42018a119b1190339fcc",
}


def fetch(kind, desync):
    name = {"mlp": MLP, "cnn": CNN}[kind].format(desync)
    path = DATA_DIR / name
    if not path.exists():
        with open_zip(ZIP_URL, buffer_size=16 << 20) as archive:
            inside = next(n for n in archive.namelist() if n.endswith("/" + name))
            path.write_bytes(archive.read(inside))
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256[kind, desync]:
        raise SystemExit(f"{path} does not match ANSSI's SHA-256.")
    return path


def predict(kind, desync, attack):
    model = mlp_best(700) if kind == "mlp" else cnn_best(700, shrink=1)
    model.load_weights(fetch(kind, desync))
    x = attack["x"] if kind == "mlp" else attack["x"][:, :, None]
    return model.predict(x, batch_size=100, verbose=0)


def run():
    results = {}
    for kind, trained_on in SHA256:
        _, attack = load(trained_on)
        probs = predict(kind, trained_on, attack)
        name = f"{kind}_desync{trained_on}"
        np.save(DATA_DIR / f"{name}_anssi_attack_probs.npy", probs)
        results[name] = summary(np.log(probs + 1e-36), attack)
        print(name, results[name], flush=True)
        save_json(OUT, results)


if __name__ == "__main__":
    run()
