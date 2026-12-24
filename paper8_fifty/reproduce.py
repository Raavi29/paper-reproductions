"""The paper's outside test: the trained networks on blocks from govdocs1.

Every type gets the same number of random blocks. "By disk space" then weighs
each type by how much of the corpus it fills, which is what a real disk image
would give.

    python -m paper8_fifty.reproduce     # about 6 minutes, 1 per scenario
"""
from collections import Counter

import numpy as np

from common import save_json
from paper8_fifty.blocks import govdocs, sample
from paper8_fifty.model import DATA_DIR, class_names, guess, load

RESULTS = DATA_DIR.parent / "results"
TYPES = ["csv", "gif", "gz", "html", "jpg", "log", "xls", "ppt", "doc", "rtf", "pdf", "png", "txt"]
PER_TYPE = 500
GROUPS = {  # what the authors call the 11 groups in the labels, and in the "tags"
    "bitmap": "bmp", "raw": "raw", "vector": "vec", "video": "vid", "archive": "arc", "executable": "exe",
    "office": "off", "published": "pub", "human-readable": "hr", "audio": "aud", "misc": "oth",
}


def right_answer(kind, scenario):
    """The class a file type belongs to in each of the paper's six scenarios."""
    names = class_names(scenario)
    if scenario == 2:
        return GROUPS[class_names("tags")[class_names(1).index(kind)]]
    if scenario == 4 and kind in ("gif", "png"):
        return "5_bmps"
    return kind if kind in names else "oth"


def run():
    archives = govdocs()
    blocks, space = {}, {}
    for kind in TYPES:
        blocks[kind], _, space[kind] = sample(archives, PER_TYPE, lambda n: n.endswith("." + kind))
    share = np.array([space[k] for k in TYPES]) / sum(space.values())
    results = {"blocks": {k: len(b) for k, b in blocks.items()}, "share_of_disk": dict(zip(TYPES, share.round(4).tolist()))}
    for scenario in range(1, 7):
        model, names = load(scenario), class_names(scenario)
        rows = {}
        for kind in TYPES:
            answers = [names[i] for i in guess(model, blocks[kind]).argmax(axis=1)]
            truth = right_answer(kind, scenario)
            rows[kind] = {
                "right": round(np.mean([a == truth for a in answers]).item(), 4),
                "most_common_answers": dict(Counter(answers).most_common(3)),
            }
        right = np.array([rows[k]["right"] for k in TYPES])
        results[f"scenario_{scenario}"] = {
            "accuracy_equal_types": round(float(right.mean()), 4),
            "accuracy_by_disk_space": round(float(right @ share), 4),
            "by_type": rows,
        }
        print(scenario, results[f"scenario_{scenario}"]["accuracy_equal_types"], results[f"scenario_{scenario}"]["accuracy_by_disk_space"], flush=True)
        save_json(RESULTS / "reproduce.json", results)
    return results


if __name__ == "__main__":
    for kind, row in run()["scenario_1"]["by_type"].items():
        print(kind, row)
