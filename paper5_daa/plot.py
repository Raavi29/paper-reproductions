"""Draw results/curves.png: how mixed the first bytes of a file are.

    python -m paper5_daa.plot
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from paper5_daa.daa import LENGTHS, entropy_curves, random_curve, skip_zero_block
from paper5_daa.data import PAPER_TYPES, family, napier
from paper5_daa.reproduce import RESULTS

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
COLOURS = ["#257de0", "#f47230", "#00b894", "#8e4ec6"]
PANELS = {  # title: the lines in it
    "What the paper tested": {
        "Ryuk (on top of random bytes)": family("RYUK"),
        "7z archives": napier(PAPER_TYPES["7z"]),
        "Word files": napier(PAPER_TYPES["docx"]),
    },
    "Newer ransomware that DAA misses": {
        "RansomEXX": family("RANSOMEXX"),
        "TeslaCrypt": family("TESLACRYPT"),
        "Black Basta": family("BLACKBASTA"),
        "Cerber": family("CERBER"),
    },
}


def draw():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    for ax, (title, lines) in zip(axes, PANELS.items()):
        ax.plot(LENGTHS, random_curve(), color=SOFT, linewidth=2, linestyle=(0, (4, 3)), label="Random bytes")
        for colour, (name, part) in zip(COLOURS, lines.items()):
            curve = entropy_curves(skip_zero_block(part)).mean(axis=0)
            ax.plot(LENGTHS, curve, color=colour, linewidth=2, label=name)
        ax.set_title(title, loc="left", color=INK, fontsize=11, fontweight="bold")
        ax.set_xlim(0, 256)
        ax.set_ylim(0, 8)
        ax.set_xticks([0, 64, 128, 192, 256])
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.set_xlabel("Bytes read from the start of the file", color=SOFT)
        ax.legend(frameon=False, labelcolor=INK, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    axes[0].set_ylabel("Entropy in bits (average)", color=SOFT)
    fig.tight_layout()
    fig.savefig(RESULTS / "curves.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    draw()
