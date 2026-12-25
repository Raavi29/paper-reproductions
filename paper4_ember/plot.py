"""Draw results/ageing.png. Run ageing.py first.

    python -m paper4_ember.plot
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from paper4_ember.evaluate import HERE

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
NAMES = ["May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def two_plans(result):
    """Per month: a model kept since March, and one retrained every month."""
    old = list(result["2017-03"]["after"].values())[1:]
    fresh = [list(run["after"].values())[1] for run in result.values()]
    return old, fresh


def draw():
    old, fresh = two_plans(json.loads((HERE / "results" / "ageing.json").read_text()))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, key, title in ((axes[0], "caught", "Malicious files caught (%)"),
                           (axes[1], "false_alarms", "Good files with a false alarm (%)")):
        for rows, colour, name in ((fresh, ORANGE, "Retrained every month"), (old, BLUE, "Trained once, up to March")):
            ax.plot(NAMES, [100 * r[key] for r in rows], color=colour, linewidth=2, marker="o", markersize=6, label=name)
        ax.set_title(title, color=INK, loc="left", fontsize=11)
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
    axes[0].set_ylim(70, 100)
    axes[1].set_ylim(0, 0.5)
    axes[1].axhline(0.1, color=SOFT, linewidth=1, linestyle=(0, (4, 3)))
    axes[1].text(-0.3, 0.104, "target", color=SOFT, va="bottom")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", ncols=2, frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(HERE / "results" / "ageing.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    draw()
