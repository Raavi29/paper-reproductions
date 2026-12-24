"""Baseline: the classic template attack, without deep learning.

PCA squeezes 700 samples down to a few numbers. Then every S-box output gets
its own bell curve (mean and covariance), which is what QDA fits. The paper
used 10 PCA numbers without desync and 50 with it.
"""
from pathlib import Path

from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis
from sklearn.pipeline import make_pipeline

from common import SEED, save_json
from paper3_ascad.attack import summary
from paper3_ascad.data import load

OUT = Path(__file__).parent / "results" / "template.json"
COMPONENTS = {0: 10, 50: 50, 100: 50}


def template(components):
    return make_pipeline(
        PCA(components, random_state=SEED), QuadraticDiscriminantAnalysis()
    )


def run():
    results = {}
    for desync, components in COMPONENTS.items():
        prof, attack = load(desync)
        model = template(components).fit(prof["x"], prof["y"])
        results[f"desync{desync}"] = {
            "pca_components": components,
            **summary(model.predict_log_proba(attack["x"]), attack),
        }
        print(desync, results[f"desync{desync}"], flush=True)
    return results


if __name__ == "__main__":
    save_json(OUT, run())
