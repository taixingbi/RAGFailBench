"""Shared figure style for P1 learning curves (static PNGs for reports).

Categorical colors in fixed order (validated: CVD-safe on white; three slots are below 3:1
contrast, so every series is also direct-labelled at its line end and the data is saved as CSV).
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600")  # slots 1-4, never cycled
TEXT = "#1f1f1f"
MUTED = "#6b6b6b"
GRID = "#e6e6e6"


def setup() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 150,
            "font.size": 9,
            "axes.edgecolor": GRID,
            "axes.labelcolor": TEXT,
            "axes.titlesize": 10,
            "axes.titleweight": "bold",
            "axes.titlecolor": TEXT,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "legend.frameon": False,
            "lines.linewidth": 2.0,
        }
    )


def end_label(ax, x, y, text: str, color: str, dy: float = 0.0) -> None:
    """Direct label at a line's last point, in text ink with a colored marker beside it."""
    ax.plot([x[-1]], [y[-1]], marker="o", markersize=4, color=color, zorder=3)
    ax.annotate(
        text, (x[-1], y[-1]), xytext=(6, dy), textcoords="offset points",
        va="center", fontsize=8, color=TEXT,
    )


def trailing_mean(y: np.ndarray, window: int) -> np.ndarray:
    """Mean of the last ``window`` points (fewer at the start); no edge artefacts."""
    c = np.cumsum(np.insert(np.asarray(y, float), 0, 0.0))
    idx = np.arange(1, len(y) + 1)
    lo = np.maximum(idx - window, 0)
    return (c[idx] - c[lo]) / (idx - lo)


def save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def write_csv(path: Path, columns: dict[str, np.ndarray]) -> None:
    """Table view of a figure: one column per series."""
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(columns)
    n = len(next(iter(columns.values())))
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(keys)
        for i in range(n):
            w.writerow([_fmt(columns[k][i]) for k in keys])


def _fmt(v) -> str:
    return f"{v:.6g}" if isinstance(v, (float, np.floating)) else str(v)
