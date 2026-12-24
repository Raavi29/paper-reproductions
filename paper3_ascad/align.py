"""Extension: undo the desync before attacking, using only the traces.

Slide a piece of a reference trace along every other trace and keep the
position where the two look most alike (highest correlation). The first
reference is simply trace 0. The second is the average of all traces lined up
in round one, which is much less noisy.

The files also store the true shift. It is only used to grade the result.
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

PIECE = slice(100, 600)  # leaves 100 samples of room on both sides


def best_positions(x, piece, batch=2000):
    """For each trace, the start of the window that correlates best with `piece`."""
    piece = (piece - piece.mean()) / np.linalg.norm(piece - piece.mean())
    out = []
    for i in range(0, len(x), batch):
        windows = sliding_window_view(x[i : i + batch], len(piece), axis=1)
        # `piece` sums to zero, so the window mean drops out of the top line.
        top = windows @ piece
        out.append((top / (windows.std(axis=2) + 1e-9)).argmax(axis=1))
    return np.concatenate(out)


def find_positions(prof_x, attack_x, sample=5000):
    first = best_positions(prof_x[:sample], prof_x[0, PIECE])
    length = PIECE.stop - PIECE.start
    average = np.mean([t[s : s + length] for t, s in zip(prof_x[:sample], first)], axis=0)
    return best_positions(prof_x, average), best_positions(attack_x, average)


def crop(x, positions, low, high):
    """Cut every trace so that the same moment sits at the same index."""
    length = x.shape[1] - (high - low)
    rows = np.arange(len(x))[:, None]
    return x[rows, np.clip(positions, low, high)[:, None] - low + np.arange(length)]


def realign(prof, attack):
    """Return copies of both parts with aligned traces, and how well it went."""
    p, a = find_positions(prof["x"], attack["x"])
    low, high = int(p.min()), int(p.max())  # chosen on profiling traces only
    moved = [{**part, "x": crop(part["x"], pos, low, high)} for part, pos in ((prof, p), (attack, a))]

    # position + true shift is the same number for every correctly placed trace
    total = p + prof["shift"].astype(int)
    right = np.bincount(total).argmax()
    grade = {
        "exactly_right": round(float((total == right).mean()), 4),
        "within_2_samples": round(float((np.abs(total - right) <= 2).mean()), 4),
        "samples_left": moved[0]["x"].shape[1],
    }
    return (*moved, grade)
