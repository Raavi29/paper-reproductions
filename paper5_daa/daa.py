"""Differential Area Analysis (DAA): does the start of a file look random?

Encrypted bytes look random, and so does the very first part of a file once
ransomware has encrypted it. Ordinary files start with something regular, like
a header. DAA measures that:

1. Take the entropy of the first 8, 16, 24, ... bytes of the file. Entropy is
   how mixed the bytes are, from 0 (all the same) to 8 (perfectly random).
2. Do the same for 1,000 truly random files and average them.
3. Draw both as curves. The area between them is the score. Small area means
   the file starts like random data, so it is called encrypted.
"""
import numpy as np

from common import SEED

LENGTHS = np.arange(8, 257, 8)


def entropy_curves(heads, chunk=4000):
    """Entropy in bits of the first 8, 16, ... 256 bytes, one row per file."""
    out = np.empty((len(heads), len(LENGTHS)))
    for i in range(0, len(heads), chunk):
        part = heads[i : i + chunk]
        rows = np.arange(len(part))[:, None]
        counts = np.zeros((len(part), 256))
        for j, n in enumerate(LENGTHS):
            np.add.at(counts, (rows, part[:, n - 8 : n]), 1)
            logs = np.log2(counts, where=counts > 0, out=np.zeros_like(counts))
            out[i : i + chunk, j] = np.log2(n) - (counts * logs).sum(axis=1) / n
    return out


def random_curve(files=1000):
    rng = np.random.default_rng(SEED)
    return entropy_curves(rng.integers(0, 256, (files, 256), dtype=np.uint8)).mean(axis=0)


def areas(heads):
    """Area between the random curve and each file's curve, up to every length.

    Column j uses the first LENGTHS[j] bytes. This is the trapezoid rule with
    steps of 8 bytes, so the unit is bits times bytes ("Bit-Bytes").
    """
    gap = random_curve() - entropy_curves(heads)
    strips = 8 * (gap[:, 1:] + gap[:, :-1]) / 2
    return np.hstack([np.zeros((len(heads), 1)), np.cumsum(strips, axis=1)])


def skip_zero_block(part, block=64):
    """Start after the zeros when a file opens with a block of zeros.

    Phobos writes such a block, and the authors changed DAA to jump over it.
    """
    zeros = (part["plain"][:, :block] == 0).all(axis=1)
    return np.where(zeros[:, None], part["skipped"], part["plain"])
