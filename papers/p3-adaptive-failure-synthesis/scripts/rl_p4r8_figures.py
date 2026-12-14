"""Paper 3 / RL-P4R8 figures from reports/rl_p4r8/analysis.json (CPU, no new computation).

    python scripts/rl_p4r8_figures.py   # -> reports/rl_p4r8/fig_best_of_n.png, fig_strategy_effects.png

Palette: the dataviz reference categorical slots 1-5 (validated: CVD and normal-vision separation pass; contrast
below 3:1 for slots 2-5 is relieved by direct end labels, distinct markers and the tables in the reports).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
R = HERE / "reports" / "rl_p4r8"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = [("R0", "R0", "#257de0", "o", "-"), ("R1", "R1", "#f47230", "s", "-"),
          ("XR", "Cross-reader (1 → 2)", "#00b894", "^", "-"), ("XR2_heldout", "Held-out (2 → 1)", "#f2a600", "D", "-"),
          ("PO_oracle", "Panel oracle (in-sample)", "#ee7fac", "v", "--")]
NS = ("1", "2", "4", "8")
TITLES = {"conflict_evidence": "Conflict evidence", "partial_evidence": "Partial evidence"}


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_best_of_n(res: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, op in zip(axes, ("conflict_evidence", "partial_evidence")):
        b = res["DEV"][op]["best_of_n"]["v2"]
        xs = [int(n) for n in NS]
        ends = []
        for key, label, col, mk, ls in SERIES:
            ys = [b[n][key]["strict_rate"] - b[n]["random_valid"]["strict_rate"] for n in NS]
            ax.plot(xs, ys, color=col, marker=mk, markersize=6, linewidth=2, linestyle=ls, label=label)
            ends.append([ys[-1], label])
        ends.sort()
        for k in range(1, len(ends)):                                  # keep end labels apart
            ends[k][0] = max(ends[k][0], ends[k - 1][0] + 0.0075)
        for y, label in ends:
            ax.text(8.35, y, label, fontsize=8, color=TEXT, va="center")
        ax.axhline(0, color=TEXT2, linewidth=0.8)
        ax.set_xscale("log", base=2)
        ax.set_xticks(xs, [str(x) for x in xs])
        ax.set_xlim(0.9, 19)
        ax.set_title(TITLES[op], fontsize=11, color=TEXT, loc="left")
        ax.set_xlabel("Candidates per group (N)", fontsize=9, color=TEXT2)
        style(ax)
    axes[0].set_ylabel("Strict misleading rate minus\nrandom valid pick (panel, v2)", fontsize=9, color=TEXT2)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Best-of-N on DEV: in-sample panel oracle vs. held-out and achievable selectors",
                 fontsize=11, color=TEXT, x=0.01, ha="left")
    fig.text(0.01, 0.005, "Dashed: optimistic in-sample bound. Exact expectation over all N-subsets; 160 groups per "
                          "operator; validity removed by subtracting a random valid pick.", fontsize=7.5, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(R / "fig_best_of_n.png", dpi=160)
    plt.close(fig)


def fig_strategy(res: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharex=True)
    for ax, op in zip(axes, ("conflict_evidence", "partial_evidence")):
        eff = res["DEV"][op]["strategy"]["strategy_effects"]
        rows = [(k, v) for k, v in eff.items() if "within_group_effect" in v]
        rows.sort(key=lambda kv: kv[1]["within_group_effect"])
        for y, (k, v) in enumerate(rows):
            lo, hi = v["ci"]
            ax.plot([lo, hi], [y, y], color="#257de0", linewidth=2)
            ax.plot(v["within_group_effect"], y, "o", color="#257de0", markersize=7, markeredgecolor="white",
                    markeredgewidth=2)
        ax.set_yticks(range(len(rows)), [f"{k.replace('_', ' ')} (n={v['n']})" for k, v in rows], fontsize=8.5,
                      color=TEXT)
        ax.axvline(0, color=TEXT2, linewidth=0.8)
        ax.set_title(TITLES[op], fontsize=11, color=TEXT, loc="left")
        ax.set_xlabel("Within-group effect on panel strict rate (95% CI)", fontsize=9, color=TEXT2)
        style(ax)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.grid(axis="y", visible=False)
    fig.suptitle("Does the generation strategy change reader behaviour? (DEV, v2 target)", fontsize=11, color=TEXT,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(R / "fig_strategy_effects.png", dpi=160)
    plt.close(fig)


def main() -> None:
    res = json.loads((R / "analysis.json").read_text())
    fig_best_of_n(res)
    fig_strategy(res)


if __name__ == "__main__":
    main()
