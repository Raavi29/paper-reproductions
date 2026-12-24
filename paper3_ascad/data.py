"""Get, verify and load the ASCAD database (fixed key, EM traces).

The official host is data.gouv.fr (a 4.2 GB zip). This script takes the three
small files from a public GitHub repository instead (Zaid et al., 2020), and
checks each one against the SHA-256 that ANSSI prints in its own README. So
the copies are exactly the official files.

Terms used in this folder:
    trace      700 measurements of the chip's radiation during one encryption
    profiling  50,000 traces used to train, from a chip we control
    attack     10,000 other traces used to test the attack
    desync     random left shift of up to 0, 50 or 100 samples per trace
"""
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import h5py
import numpy as np

DATA_DIR = Path(__file__).parent / "data"
SOURCE = (
    "https://raw.githubusercontent.com/gabzai/Methodology-for-efficient-CNN-"
    "architectures-in-SCA/master/ASCAD/N0%3D{desync}/ASCAD_dataset.zip"
)
FILES = {  # desync: (file name, SHA-256 from the ANSSI README)
    0: ("ASCAD.h5", "f56625977fb6db8075ab620b1f3ef49a2a349ae75511097505855376e9684f91"),
    50: ("ASCAD_desync50.h5", "8716a01d4aea2df0650636504803af57dd597623854facfa75beae5a563c0937"),
    100: ("ASCAD_desync100.h5", "f6b9e967af287e82f0a152320e58f8f0ded35cd74d499b5f7b1505a5ce338b8e"),
}
BYTE = 2  # the paper calls it byte 3 because it counts from 1


def make_sbox():
    """Build the AES S-box (inverse in GF(256), then an affine step)."""
    def rotate(x, n):
        return ((x << n) | (x >> (8 - n))) & 0xFF

    box = [0] * 256
    p = q = 1
    while True:
        p ^= ((p << 1) ^ (0x1B if p & 0x80 else 0)) & 0xFF  # p times 3
        q ^= q << 1
        q ^= q << 2
        q ^= q << 4
        q &= 0xFF
        if q & 0x80:
            q ^= 0x09  # q divided by 3
        box[p] = q ^ rotate(q, 1) ^ rotate(q, 2) ^ rotate(q, 3) ^ rotate(q, 4) ^ 0x63
        if p == 1:
            break
    box[0] = 0x63
    return np.array(box, dtype=np.uint8)


SBOX = make_sbox()


def fetch(desync):
    name, expected = FILES[desync]
    path = DATA_DIR / name
    if not path.exists():
        DATA_DIR.mkdir(exist_ok=True)
        with urllib.request.urlopen(SOURCE.format(desync=desync)) as reply:
            archive = zipfile.ZipFile(io.BytesIO(reply.read()))
        path.write_bytes(archive.read(f"ASCAD_dataset/{name}"))
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"{path} does not match the official SHA-256.")
    return path


def load(desync):
    """Return the profiling part and the attack part as dictionaries."""
    parts = []
    with h5py.File(fetch(desync), "r") as f:
        for group in ("Profiling_traces", "Attack_traces"):
            meta = f[group]["metadata"][:]
            parts.append({
                "x": f[group]["traces"][:].astype(np.float32),
                "y": f[group]["labels"][:].astype(np.uint8),
                "plaintext": meta["plaintext"],
                "key": meta["key"],
                "masks": meta["masks"],
                "shift": meta["desync"][:, 0],
            })
    return parts
