"""Draw results/ranks.png. Run pretrained.py first.

    python -m paper7_small_cnn.plot
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from paper3_ascad.align import realign
from paper3_ascad.attack import mean_rank
from paper3_ascad.data import load
from paper3_ascad.template import template
from paper7_small_cnn.networks import HERE

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = {
    "Network made for this shift": "#257de0",
    "Smallest network, traces lined up first": "#f47230",
    "Template attack, traces lined up first": "#00b894",
}
TRACES = 400


def curves(desync):
    prof, attack = load(desync)
    logs = [
        np.log(np.load(HERE / "data" / f"{name}_desync{desync}_attack_probs.npy") + 1e-36)
        for name in ("authors", "lined_up")
    ]
    prof_moved, attack_moved, _ = realign(prof, attack)
    logs.append(template(10).fit(prof_moved["x"], prof["y"]).predict_log_proba(attack_moved["x"]))
    return [mean_rank(p, attack, TRACES, repeats=1000) for p in logs]


def draw():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, desync in zip(axes, (50, 100)):
        for (name, colour), ranks in zip(SERIES.items(), curves(desync)):
            ax.plot(np.arange(1, TRACES + 1), ranks, color=colour, linewidth=2, label=name)
        ax.set_title(f"Random shift up to {desync}", loc="left", color=INK, fontsize=11, fontweight="bold")
        ax.set_xlim(0, TRACES)
        ax.set_ylim(0, 60)
        ax.set_yticks([0, 20, 40, 60])
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.set_xlabel("Attack traces used", color=SOFT)
    axes[0].set_ylabel("Wrong keys ranked above\nthe right one (average)", color=SOFT)
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=3, frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(HERE / "results" / "ranks.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    draw()
