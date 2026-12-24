"""Rebuild the paper's main table: how well does DAA split encrypted files from the rest?

Files, as in the paper: the first 100 govdocs1 archives, new Office files,
compressed archives, and files encrypted by the paper's 8 ransomware families.
File types whose first 40 bytes average below 4.0 bits of entropy are dropped
(the paper calls them too easy), and so is gzip (it looks too random).

    python -m paper5_daa.reproduce     # about 30 seconds after data.py
"""
from pathlib import Path

import numpy as np

from common import save_json
from paper5_daa.daa import LENGTHS, areas, entropy_curves, skip_zero_block
from paper5_daa.data import PAPER_FAMILIES, PAPER_TYPES, family, govdocs, napier

RESULTS = Path(__file__).parent / "results"
THRESHOLDS = (8, 24, 40, 56, 72)
AT_40_BYTES = int(np.flatnonzero(LENGTHS == 40)[0])
OLD_OFFICE = {"docx", "xlsx"}  # govdocs1 has only a handful, the paper added new ones


def rates(encrypted_areas, normal_areas, threshold):
    """An area at or under the threshold means "looks encrypted"."""
    caught = (encrypted_areas <= threshold).sum()
    false_alarms = (normal_areas <= threshold).sum()
    total = len(encrypted_areas) + len(normal_areas)
    precision = caught / max(caught + false_alarms, 1)
    recall = caught / len(encrypted_areas)
    return {
        "accuracy": round(float((caught + len(normal_areas) - false_alarms) / total), 5),
        "precision": round(float(precision), 5),
        "recall": round(float(recall), 5),
        "f1": round(float(2 * precision * recall / max(precision + recall, 1e-9)), 5),
        "false_alarms": int(false_alarms),
        "missed": int(len(encrypted_areas) - caught),
    }


def normal_files():
    """{type: first bytes} for the ordinary files, and the entropy of every type."""
    docs = govdocs()
    kinds = np.array([n.rsplit(".", 1)[-1].lower() if "." in n else "no ending" for n in docs["name"]])
    heads = skip_zero_block(docs)
    entropy = entropy_curves(heads)[:, AT_40_BYTES]
    groups, table = {}, {}
    for kind in np.unique(kinds).tolist():
        rows = kinds == kind
        table[kind] = {"files": int(rows.sum()), "entropy_at_40": round(float(entropy[rows].mean()), 3)}
        if entropy[rows].mean() >= 4.0 and kind not in {"gz", "no ending"} | OLD_OFFICE:
            groups[kind] = heads[rows]
    for kind, folder in PAPER_TYPES.items():
        groups[kind] = skip_zero_block(napier(folder))
        table[kind] = {
            "files": len(groups[kind]),
            "entropy_at_40": round(float(entropy_curves(groups[kind])[:, AT_40_BYTES].mean()), 3),
        }
    return groups, table


def run():
    groups, table = normal_files()
    normal = {k: areas(h) for k, h in groups.items()}
    encrypted = {}
    for name in PAPER_FAMILIES:
        heads = skip_zero_block(family(name))
        encrypted[name] = areas(heads)
        table[name] = {
            "files": len(heads),
            "entropy_at_40": round(float(entropy_curves(heads)[:, AT_40_BYTES].mean()), 3),
        }
    e, n = np.concatenate(list(encrypted.values())), np.concatenate(list(normal.values()))
    grid = {}
    for length in range(32, 257, 32):
        j = int(np.flatnonzero(LENGTHS == length)[0])
        grid[length] = {t: rates(e[:, j], n[:, j], t) for t in THRESHOLDS}
    best = 31, 56  # 256 bytes, threshold 56, the paper's best cell
    return {
        "encrypted_files": len(e),
        "normal_files": len(n),
        "grid": grid,
        "false_alarms_by_type": {k: int((a[:, best[0]] <= best[1]).sum()) for k, a in normal.items()},
        "missed_by_family": {k: int((a[:, best[0]] > best[1]).sum()) for k, a in encrypted.items()},
        "types": table,
    }


if __name__ == "__main__":
    result = run()
    save_json(RESULTS / "reproduce.json", result)
    print(result["encrypted_files"], result["normal_files"])
    for length, row in result["grid"].items():
        print(length, [c["accuracy"] for c in row.values()])
    print(result["grid"][256][56])
    print(result["false_alarms_by_type"], result["missed_by_family"])
