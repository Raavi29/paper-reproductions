"""Extension: what does FiFTy say about pieces of files that ransomware encrypted?

None of its 75 classes is "encrypted". We look at its answers for encrypted
blocks, and compare two ways to tell encrypted blocks from compressed ones:

    chi-square   does every byte value occur about equally often? No training.
    FiFTy        a small classifier on top of its 75 probabilities, trained on
                 the blocks of half the files and tested on the other files

    python -m paper8_fifty.extension     # about 1 minute
"""
from collections import Counter

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import SEED, save_json
from paper8_fifty.blocks import COMPRESSED, FAMILIES, napier, sample
from paper8_fifty.model import BLOCK, class_names, guess, load
from paper8_fifty.reproduce import RESULTS

COMPRESSED_BLOCKS, ENCRYPTED_BLOCKS = 200, 400  # per type and per family, so 1,600 of each


def chi_square(blocks):
    """0 when all 256 byte values are equally common. Random blocks land near 255."""
    counts = np.array([np.bincount(b, minlength=256) for b in blocks])
    expected = BLOCK / 256
    return ((counts - expected) ** 2 / expected).sum(axis=1)


def run():
    is_readme = lambda n: n.endswith(".pdf") and not n.rsplit("/")[-1][:4].isdigit()
    keep = lambda n: not is_readme(n)
    sets = {k: sample(napier(v), COMPRESSED_BLOCKS, keep, skip_first=1)[:2] for k, v in COMPRESSED.items()}
    sets |= {f: sample(napier(f"EXTRA/{f}"), ENCRYPTED_BLOCKS, keep, skip_first=1)[:2] for f in FAMILIES}
    blocks = np.concatenate([b for b, _ in sets.values()])
    source = np.repeat(list(sets), [len(b) for b, _ in sets.values()])
    file = np.concatenate([owner for _, owner in sets.values()])
    encrypted = np.isin(source, FAMILIES)

    names, groups = class_names(1), class_names("tags")
    probs = guess(load(1), blocks)
    answers = np.array(names)[probs.argmax(axis=1)]
    archive = np.array(groups)[probs.argmax(axis=1)] == "archive"

    chi = chi_square(blocks)
    limit = np.quantile(chi_square(np.random.default_rng(SEED).integers(0, 256, (20000, BLOCK), dtype=np.uint8)), 0.99)

    half = file % 2 == 0  # never the same file on both sides
    x = np.log(probs + 1e-12)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(x[half], encrypted[half])
    level = model.predict_proba(x[~half])[:, 1]
    return {
        "blocks": {k: len(b) for k, (b, _) in sets.items()},
        "answers_for_encrypted_blocks": dict(Counter(answers[encrypted].tolist()).most_common(8)),
        "encrypted_blocks_called_an_archive": round(float(archive[encrypted].mean()), 4),
        "average_top_probability_on_encrypted": round(float(probs[encrypted].max(axis=1).mean()), 4),
        "chi_square_limit": round(float(limit), 1),
        "looks_random_by_chi_square": {k: round(float((chi[source == k] <= limit).mean()), 4) for k in sets},
        "auc_encrypted_against_compressed": {
            "chi-square": round(float(roc_auc_score(encrypted[~half], -chi[~half])), 4),
            "FiFTy probabilities": round(float(roc_auc_score(encrypted[~half], level)), 4),
        },
        "accuracy_encrypted_against_compressed": {
            "chi-square": round(float(((chi <= limit) == encrypted)[~half].mean()), 4),
            "FiFTy probabilities": round(float(((level > 0.5) == encrypted[~half]).mean()), 4),
        },
    }


if __name__ == "__main__":
    result = run()
    save_json(RESULTS / "extension.json", result)
    for k, v in result.items():
        print(k, v)
