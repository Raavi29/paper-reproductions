"""Draw results/traffic.png. Run evaluate.py first.

    python -m paper6_kitsune.plot
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from paper6_kitsune.features import HERE

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
COLOURS = {"other devices": "#257de0", "infected device": "#f47230"}


def draw():
    result = json.loads((HERE / "results" / "evaluate.json").read_text())
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(9, 3.8))
    lines = result["packets_per_minute"]
    for name, colour in COLOURS.items():
        ax.plot(lines[name], color=colour, linewidth=2)
    ax.text(117, 13900, "The infected camera", color=INK, ha="right")
    ax.text(117, 2100, "All other devices, before and after", color=INK, ha="right")
    ax.axvline(result["minute_of_attack"], color=SOFT, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(result["minute_of_attack"] - 1, 13900, "Infection", color=SOFT, ha="right")
    ax.set_xlim(0, 118)
    ax.set_ylim(0, 15000)
    ax.set_yticks([0, 5000, 10000, 15000], ["0", "5,000", "10,000", "15,000"])
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("Minutes since the capture started", color=SOFT)
    ax.set_ylabel("Packets per minute", color=SOFT)
    fig.tight_layout()
    fig.savefig(HERE / "results" / "traffic.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    draw()
