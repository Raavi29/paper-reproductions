"""Get the Mirai capture that comes with the authors' code, and check it.

The capture is a pcap file: 764,137 network packets, two hours in a room with
9 smart devices and 3 computers. After about 74 minutes one device is infected
with the Mirai botnet and starts looking for others.

    python -m paper6_kitsune.data     # also compares our labels with the official file
"""
import gzip
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

DATA_DIR = Path(__file__).parent / "data"
SOURCE = "https://raw.githubusercontent.com/ymirsky/Kitsune-py/master/mirai.zip"
SHA256 = "da69165a7b47353de854e82b3e8c88741383bf94099db2aeaac35d27c7c921fe"
LABELS = "https://archive.ics.uci.edu/ml/machine-learning-databases/00516/mirai/Mirai_labels.csv.gz"
LABELS_SHA256 = "679cf0c63b3a396d5f252c99a6f9eb5f3586e374a70afcf4ac489249b4025188"
PACKETS = 764_137
FIRST_ATTACK = 121_621  # every packet from this one on counts as attack in the official labels
INFECTED = "192.168.2.110"


def fetch():
    path = DATA_DIR / "mirai.pcap"
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        with urllib.request.urlopen(SOURCE) as reply:
            archive = zipfile.ZipFile(io.BytesIO(reply.read()))
        path.write_bytes(archive.read("mirai.pcap"))
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise SystemExit(f"{path} is not the file we used.")
    return path


def usual_labels():
    """One value per packet, 1 = attack."""
    return (np.arange(PACKETS) >= FIRST_ATTACK).astype(int)


def official_labels():
    """The label file on the authors' UCI page: one 0 or 1 per packet."""
    with urllib.request.urlopen(LABELS) as reply:
        packed = reply.read()
    if hashlib.sha256(packed).hexdigest() != LABELS_SHA256:
        raise SystemExit("The official label file has changed.")
    return np.array(gzip.decompress(packed).split(), int)


if __name__ == "__main__":
    print(fetch())
    same = np.array_equal(official_labels(), usual_labels())
    print("Our labels and the official file are", "identical" if same else "DIFFERENT")
