"""Turn a model's guesses into a key, and count how many traces that takes.

For each attack trace the model gives 256 probabilities, one per possible
S-box output. We know the plaintext, so each key guess k predicts one output,
sbox[plaintext xor k]. Adding up log probabilities over many traces gives
every key guess a score. The rank is how many wrong keys score higher than
the right one: 0 means the attack found the key, about 128 is pure guessing.
"""
import numpy as np

from common import SEED
from paper3_ascad.data import BYTE, SBOX

KEYS = np.arange(256)


def key_scores(log_probs, part):
    """Log probability that each trace gives to each of the 256 key guesses."""
    outputs = SBOX[part["plaintext"][:, BYTE][:, None] ^ KEYS]
    return np.take_along_axis(log_probs, outputs.astype(int), axis=1)


def mean_rank(log_probs, part, traces=5000, repeats=100):
    """Average rank after 1, 2, ... traces, over random picks of attack traces."""
    scores = key_scores(log_probs, part).astype(np.float64)
    right = int(part["key"][0, BYTE])
    rng = np.random.default_rng(SEED)
    total = np.zeros(traces)
    for _ in range(repeats):
        pick = rng.choice(len(scores), traces, replace=False)
        added = np.cumsum(scores[pick], axis=0)
        total += (added > added[:, [right]]).sum(axis=1)
    return total / repeats


def traces_needed(ranks, below=1.0):
    """First trace count from which the mean rank stays under `below`."""
    above = np.flatnonzero(ranks >= below)
    if len(above) == 0:
        return 1
    return None if above[-1] == len(ranks) - 1 else int(above[-1]) + 2


def summary(log_probs, part, traces=5000):
    ranks = mean_rank(log_probs, part, traces)
    return {
        "traces_needed": traces_needed(ranks),
        "mean_rank": {str(n): round(float(ranks[n - 1]), 2) for n in (100, 500, 1000, 2000, traces)},
        "accuracy": round(float((log_probs.argmax(axis=1) == part["y"]).mean()), 4),
    }
