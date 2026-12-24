"""Load the authors' trained networks and ask them about 4 KB pieces of files.

The networks come with the authors' Python package on PyPI (fifty 1.0.0, MIT
licence). The package needs an old TensorFlow, so we only take the weights out
of it and put them into the same layers here.
"""
import hashlib
import io
import json
import os
import urllib.request
import zipfile
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import h5py
import keras
import numpy as np
from keras import layers

DATA_DIR = Path(__file__).parent / "data"
INDEX = "https://pypi.org/pypi/fifty/1.0.0/json"
WHEEL_SHA256 = "8e5beaa75f57d9b3bde335fc4b5a3fcbad3725fe742b1a343cf56d86c47118c5"
BLOCK = 4096


def fetch():
    """The wheel is a zip file, opened from memory or from disk. Nothing in it is run."""
    path = DATA_DIR / "fifty.whl"
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        with urllib.request.urlopen(INDEX) as reply:
            url = next(f["url"] for f in json.load(reply)["urls"] if f["url"].endswith(".whl"))
        with urllib.request.urlopen(url) as reply:
            path.write_bytes(reply.read())
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != WHEEL_SHA256:
        raise SystemExit(f"{path} is not the file we used.")
    return zipfile.ZipFile(io.BytesIO(raw))


def class_names(scenario):
    return json.loads(fetch().read("fifty/utilities/labels.json"))[str(scenario)]


def rebuild(config):
    """The same layers as in the file, written for today's Keras."""
    stack = [keras.Input((BLOCK,), dtype="int32")]
    for layer in config:
        c = layer["config"]
        kind = layer["class_name"]
        if kind == "Embedding":
            stack.append(layers.Embedding(c["input_dim"], c["output_dim"]))
        elif kind == "Conv1D":
            stack.append(layers.Conv1D(c["filters"], c["kernel_size"][0], activation=c["activation"]))
        elif kind == "LeakyReLU":
            stack.append(layers.LeakyReLU(negative_slope=c["alpha"]))
        elif kind == "MaxPooling1D":
            stack.append(layers.MaxPooling1D(c["pool_size"][0]))
        elif kind == "GlobalAveragePooling1D":
            stack.append(layers.GlobalAveragePooling1D())
        elif kind == "Dense":
            stack.append(layers.Dense(c["units"], activation=c["activation"]))
        elif kind != "Dropout":  # dropout does nothing after training
            raise ValueError(f"unknown layer {kind}")
    return keras.Sequential(stack)


def load(scenario):
    raw = fetch().read(f"fifty/utilities/models/{BLOCK}_{scenario}.h5")
    with h5py.File(io.BytesIO(raw), "r") as f:
        config = json.loads(f.attrs["model_config"])["config"]
        config = config["layers"] if isinstance(config, dict) else config
        saved = f["model_weights"]
        weights = [saved[l][w][()] for l in saved.attrs["layer_names"] for w in saved[l].attrs["weight_names"]]
    model = rebuild(config)
    model.set_weights(weights)
    return model


def guess(model, blocks):
    """Probabilities per class. `blocks` has 4,096 bytes per row."""
    return model.predict(blocks.astype("int32"), batch_size=32, verbose=0)
