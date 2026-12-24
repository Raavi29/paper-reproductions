"""Check the ASCAD files, and find out which values the chip leaks.

SNR (signal-to-noise ratio) asks, for one moment in the trace: how much does
the average measurement change with the secret value, compared with the noise?
Zero means that moment says nothing about that value on its own.
"""
from pathlib import Path

import numpy as np

from common import save_json
from paper3_ascad.data import BYTE, SBOX, load

OUT = Path(__file__).parent / "results" / "data_check.json"


def snr(x, values):
    """Variance of the class means divided by the mean of the class variances."""
    groups = [x[values == v] for v in np.unique(values)]
    means = np.array([g.mean(axis=0) for g in groups])
    noise = np.array([g.var(axis=0) for g in groups])
    return means.var(axis=0) / noise.mean(axis=0)


def shift_error(original, shifted, amounts):
    """Largest difference between a shifted trace and the original, moved back."""
    worst = 0
    for a, b, s in zip(original[:1000], shifted[:1000], amounts[:1000]):
        s = int(s)
        worst = max(worst, float(np.abs(a[s:] - b[: len(b) - s]).max()))
    return worst


def check():
    result = {}
    prof, attack = load(0)
    for name, part in (("profiling", prof), ("attack", attack)):
        clear = SBOX[part["plaintext"][:, BYTE] ^ part["key"][:, BYTE]]
        counts = np.bincount(part["y"], minlength=256)
        result[name] = {
            "traces": len(part["x"]),
            "samples_per_trace": part["x"].shape[1],
            "different_keys": len(np.unique(part["key"], axis=0)),
            "labels_equal_sbox_output": bool((clear == part["y"]).all()),
            "traces_per_label_min_max": [int(counts.min()), int(counts.max())],
        }
    result["same_key_in_both_parts"] = bool((prof["key"][0] == attack["key"][0]).all())

    # The mask layout is not documented in the README, so every mask byte is
    # tried and the best one is reported.
    noise_floor = snr(prof["x"], np.random.default_rng(42).permutation(prof["y"])).max()
    masked = {i: float(snr(prof["x"], prof["y"] ^ prof["masks"][:, i]).max()) for i in range(16)}
    alone = {i: float(snr(prof["x"], prof["masks"][:, i]).max()) for i in range(16)}
    best_masked, best_alone = max(masked, key=masked.get), max(alone, key=alone.get)
    result["max_snr"] = {
        "shuffled_labels (nothing to find)": round(float(noise_floor), 4),
        "sbox_output (the label)": round(float(snr(prof["x"], prof["y"]).max()), 4),
        f"sbox_output xor mask byte {best_masked}": round(masked[best_masked], 4),
        f"mask byte {best_alone} alone": round(alone[best_alone], 4),
    }
    result["all_masked_snr"] = {str(k): round(v, 4) for k, v in masked.items()}
    result["all_mask_snr"] = {str(k): round(v, 4) for k, v in alone.items()}

    for desync in (50, 100):
        moved, _ = load(desync)
        result[f"desync{desync}"] = {
            "largest_shift": int(moved["shift"].max()),
            "largest_error_after_moving_back": shift_error(prof["x"], moved["x"], moved["shift"]),
        }
    return result


if __name__ == "__main__":
    result = check()
    save_json(OUT, result)
    for k, v in result.items():
        print(k, v)
