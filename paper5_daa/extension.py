"""Extension: does DAA still work on ransomware and file types the paper never saw?

Uses the paper's best setting (256 bytes, threshold 56) and changes nothing.
22 more ransomware families, and 21 kinds of ordinary file, 1,000 of each.

    python -m paper5_daa.extension     # about 20 seconds
"""
import numpy as np

from common import save_json
from paper5_daa.daa import areas, skip_zero_block
from paper5_daa.data import NEW_FAMILIES, NEW_TYPES, PAPER_FAMILIES, PAPER_TYPES, family, napier
from paper5_daa.reproduce import RESULTS

THRESHOLD = 56


def share_flagged(part):
    score = areas(skip_zero_block(part))[:, -1]
    return {
        "files": len(score),
        "called_encrypted": round(float((score <= THRESHOLD).mean()), 4),
        "median_area": round(float(np.median(score)), 1),
    }


def run():
    return {
        "families_in_the_paper": {f: share_flagged(family(f)) for f in PAPER_FAMILIES},
        "new_families": {f: share_flagged(family(f)) for f in NEW_FAMILIES},
        "types_in_the_paper": {k: share_flagged(napier(v)) for k, v in PAPER_TYPES.items()},
        "new_types": {k: share_flagged(napier(v)) for k, v in NEW_TYPES.items()},
    }


if __name__ == "__main__":
    result = run()
    save_json(RESULTS / "extension.json", result)
    for group, rows in result.items():
        print(group)
        for name, row in sorted(rows.items(), key=lambda r: r[1]["called_encrypted"]):
            print(f"  {name:20} {row['called_encrypted']:7.1%}  median area {row['median_area']}")
