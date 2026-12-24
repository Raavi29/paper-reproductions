"""Draw results/ranks.png. Run extension.py and networks.py first."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from paper3_ascad.align import realign
from paper3_ascad.attack import mean_rank
from paper3_ascad.data import DATA_DIR, load
from paper3_ascad.template import COMPONENTS, template

OUT = Path(__file__).parent / "results" / "ranks.png"
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = {  # name: colour
    "Template attack": "#257de0",
    "CNN, 4 times narrower than the paper's": "#f47230",
    "Template attack after lining traces up": "#00b894",
}


def template_ranks(prof, attack, components):
    model = template(components).fit(prof["x"], prof["y"])
    return mean_rank(model.predict_log_proba(attack["x"]), attack)


def curves(desync):
    prof, attack = load(desync)
    probs = np.load(DATA_DIR / f"cnn_desync{desync}_shrink4_lr1e-05_epochs75_attack_probs.npy")
    out = {
        "Template attack": template_ranks(prof, attack, COMPONENTS[desync]),
        "CNN, 4 times narrower than the paper's": mean_rank(np.log(probs + 1e-36), attack),
    }
    if desync:
        prof, attack, _ = realign(prof, attack)
        out["Template attack after lining traces up"] = template_ranks(prof, attack, 10)
    return out


def draw():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, axes = plt.subplots(1, 3, figsize=(11, 4), sharey=True)
    handles = {}
    for ax, desync in zip(axes, (0, 50, 100)):
        for name, ranks in curves(desync).items():
            n = np.arange(1, len(ranks) + 1)
            (handles[name],) = ax.plot(n, ranks, color=SERIES[name], linewidth=2, label=name, clip_on=False)
        ax.axhline(127.5, color=SOFT, linewidth=1, linestyle=(0, (4, 3)))
        ax.set_title(
            "No shift" if not desync else f"Random shift up to {desync}",
            loc="left", color=INK, fontsize=11, fontweight="bold",
        )
        ax.set_xlim(0, 5000)
        ax.set_ylim(0, 160)
        ax.set_xticks([0, 1000, 2000, 3000, 4000, 5000], ["0", "1k", "2k", "3k", "4k", "5k"])
        ax.set_yticks([0, 40, 80, 120, 160])
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.set_xlabel("Attack traces used", color=SOFT)
    axes[0].text(4950, 124, "pure guessing", color=SOFT, ha="right", va="top", fontsize=9)
    axes[0].set_ylabel("Wrong keys ranked above\nthe right one (average)", color=SOFT)
    order = [n for n in SERIES if n in handles]
    fig.legend(
        [handles[n] for n in order], order, loc="lower center", ncol=3,
        frameon=False, labelcolor=INK,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT, dpi=160, facecolor="white")


if __name__ == "__main__":
    draw()
