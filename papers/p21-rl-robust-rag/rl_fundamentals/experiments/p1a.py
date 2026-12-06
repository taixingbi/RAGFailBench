"""P1-A experiment: greedy vs epsilon-greedy vs UCB1 on the 10-armed Gaussian testbed.

Run from papers/p21-rl-robust-rag/:   python -m rl_fundamentals.experiments.p1a
Writes reports/p1/p1a/ : learning curves (PNG + CSV), parameter study, worked examples, results.json
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from rl_fundamentals.bandits import UCB1, EpsilonGreedy, GaussianBandit, run_many, trace
from rl_fundamentals.experiments import style

OUT = Path("reports/p1/p1a")

AGENTS = {
    "greedy": lambda k, rng: EpsilonGreedy(k, 0.0, rng=rng),
    "ε-greedy ε=0.01": lambda k, rng: EpsilonGreedy(k, 0.01, rng=rng),
    "ε-greedy ε=0.1": lambda k, rng: EpsilonGreedy(k, 0.1, rng=rng),
    "UCB c=2": lambda k, rng: UCB1(k, 2.0, rng=rng),
}


def learning_curves(n_runs: int, steps: int, seed: int) -> dict:
    curves = {name: run_many(f, n_runs=n_runs, steps=steps, seed=seed) for name, f in AGENTS.items()}
    x = np.arange(1, steps + 1)

    style.setup()
    fig, axes = style.plt.subplots(1, 3, figsize=(13, 3.8))
    panels = [
        ("avg_reward", "Average reward per step", "reward"),
        ("pct_optimal", "Share of runs picking the best arm", "% optimal action"),
        ("cum_regret", "Cumulative expected regret", "regret"),
    ]
    for ax, (key, title, ylabel) in zip(axes, panels):
        for (name, c), color in zip(curves.items(), style.SERIES):
            y = c[key] * (100 if key == "pct_optimal" else 1)
            # light smoothing only for the noisy per-step curves; regret is already cumulative
            ys = y if key == "cum_regret" else style.trailing_mean(y, 10)
            ax.plot(x, ys, color=color, label=name)
            if key == "cum_regret":
                se = c["cum_regret_se"]
                ax.fill_between(x, y - 1.96 * se, y + 1.96 * se, color=color, alpha=0.12, lw=0)
        ax.set_title(title, loc="left")
        ax.set_xlabel("step")
        ax.set_ylabel(ylabel)
    for (name, c), color in zip(curves.items(), style.SERIES):
        style.end_label(axes[2], x, c["cum_regret"], name, color)
    axes[2].set_xlim(0, steps * 1.32)
    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle(
        f"P1-A · 10-armed testbed, mean of {n_runs} runs (per-step panels: 10-step moving average; "
        "regret band: 95% CI)",
        x=0.01, ha="left", fontsize=9, color=style.MUTED,
    )
    fig.tight_layout()
    style.save(fig, OUT / "p1a_learning_curves.png")

    table = {"step": x}
    for name, c in curves.items():
        tag = name.replace(" ", "_").replace("ε", "eps").replace("=", "")
        table[f"{tag}_avg_reward"] = c["avg_reward"]
        table[f"{tag}_pct_optimal"] = c["pct_optimal"]
        table[f"{tag}_cum_regret"] = c["cum_regret"]
    style.write_csv(OUT / "p1a_learning_curves.csv", table)

    summary = {}
    for name, c in curves.items():
        final = c["final_cum_regret_per_run"]
        summary[name] = {
            "avg_reward_last100": round(float(c["avg_reward"][-100:].mean()), 4),
            "pct_optimal_last100": round(float(c["pct_optimal"][-100:].mean()), 4),
            "pct_optimal_first100": round(float(c["pct_optimal"][:100].mean()), 4),
            "cum_regret_final_mean": round(float(final.mean()), 2),
            "cum_regret_final_ci95": round(float(1.96 * final.std(ddof=1) / np.sqrt(final.size)), 2),
            "cum_regret_at_half": round(float(c["cum_regret"][steps // 2 - 1]), 2),
        }
    return summary


def parameter_study(n_runs: int, steps: int, seed: int) -> dict:
    """Average reward over all steps as a function of each method's one knob (log2 grid)."""
    grid = 2.0 ** np.arange(-7, 3)  # 1/128 ... 4
    eps_grid = grid[grid <= 0.5]
    c_grid = grid[grid >= 1 / 16]
    eps_vals = [
        float(run_many(lambda k, rng, e=e: EpsilonGreedy(k, e, rng=rng), n_runs=n_runs, steps=steps, seed=seed)["avg_reward"].mean())
        for e in eps_grid
    ]
    ucb_vals = [
        float(run_many(lambda k, rng, c=c: UCB1(k, c, rng=rng), n_runs=n_runs, steps=steps, seed=seed)["avg_reward"].mean())
        for c in c_grid
    ]
    greedy = float(run_many(AGENTS["greedy"], n_runs=n_runs, steps=steps, seed=seed)["avg_reward"].mean())

    style.setup()
    fig, ax = style.plt.subplots(figsize=(6.2, 3.6))
    ax.plot(eps_grid, eps_vals, color=style.SERIES[1], marker="o", markersize=4, label="ε-greedy (knob: ε)")
    ax.plot(c_grid, ucb_vals, color=style.SERIES[3], marker="o", markersize=4, label="UCB (knob: c)")
    ax.axhline(greedy, color=style.MUTED, lw=1, ls="--")
    ax.annotate("greedy", (eps_grid[0], greedy), xytext=(0, -10), textcoords="offset points", fontsize=8, color=style.MUTED)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("parameter value (ε or c), log scale")
    ax.set_ylabel(f"average reward over {steps} steps")
    ax.set_title("Sensitivity to the exploration knob", loc="left")
    ax.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    style.save(fig, OUT / "p1a_parameter_study.png")
    style.write_csv(
        OUT / "p1a_parameter_study.csv",
        {
            "param": np.array([*eps_grid, *c_grid]),
            "method": np.array(["eps"] * len(eps_grid) + ["ucb_c"] * len(c_grid)),
            "avg_reward": np.array([*eps_vals, *ucb_vals]),
        },
    )
    best_eps = eps_grid[int(np.argmax(eps_vals))]
    best_c = c_grid[int(np.argmax(ucb_vals))]
    return {
        "greedy_avg_reward": round(greedy, 4),
        "eps": {f"{e:g}": round(v, 4) for e, v in zip(eps_grid, eps_vals)},
        "ucb_c": {f"{c:g}": round(v, 4) for c, v in zip(c_grid, ucb_vals)},
        "best_eps": float(best_eps),
        "best_c": float(best_c),
    }


def worked_examples() -> str:
    """Two short traces on a 3-armed bandit with known means, as markdown tables."""
    means = [0.2, 1.0, -0.5]
    lines = [
        "# P1-A worked examples (generated by `python -m rl_fundamentals.experiments.p1a`)",
        "",
        f"3-armed Gaussian bandit, true means q* = {means}, reward noise σ = 1. Best arm = 1.",
        "",
    ]
    for title, agent in (
        ("ε-greedy, ε = 0.1", EpsilonGreedy(3, 0.1, rng=np.random.default_rng(1))),
        ("UCB1, c = 2", UCB1(3, 2.0, rng=np.random.default_rng(1))),
    ):
        bandit = GaussianBandit(means, rng=np.random.default_rng(7))
        rows = trace(agent, bandit, 8)
        lines += [f"## {title}", ""]
        if isinstance(agent, UCB1):
            lines += ["| t | Q before | bonus c√(ln t / N) | score Q+bonus | arm | explored? | reward | Q after | N after |",
                      "|---|---|---|---|---|---|---|---|---|"]
        else:
            lines += ["| t | Q before | explore draw < ε? | arm | reward | Q after | N after |",
                      "|---|---|---|---|---|---|---|"]
        for r in rows:
            q0 = _vec(r["Q_before"])
            q1 = _vec(r["Q_after"])
            n1 = "[" + ", ".join(str(int(v)) for v in r["N_after"]) + "]"
            if isinstance(agent, UCB1):
                score = r["Q_before"] + r["bonus"]
                lines.append(
                    f"| {r['t']} | {q0} | {_vec(r['bonus'])} | {_vec(score)} | {r['action']} | "
                    f"{'yes' if r['explored'] else 'no'} | {r['reward']:.3f} | {q1} | {n1} |"
                )
            else:
                lines.append(
                    f"| {r['t']} | {q0} | {'yes (random arm)' if r['explored'] else 'no (greedy)'} | "
                    f"{r['action']} | {r['reward']:.3f} | {q1} | {n1} |"
                )
        lines.append("")
    lines += [
        "Read the tables row by row: the update is always `Q[arm] += (reward - Q[arm]) / N[arm]`.",
        "ε-greedy's choice ignores how often an arm was tried; UCB's bonus column shows exactly how",
        "much each arm is favoured for being under-sampled (∞ until first pulled).",
        "",
    ]
    return "\n".join(lines)


def _vec(v) -> str:
    return "[" + ", ".join("∞" if np.isinf(x) else f"{x:.2f}" for x in v) + "]"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=2000)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--study-runs", type=int, default=300)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    t0 = time.time()
    results = {
        "config": vars(args),
        "learning_curves": learning_curves(args.runs, args.steps, args.seed),
        "parameter_study": parameter_study(args.study_runs, args.steps, args.seed + 1),
    }
    (OUT / "worked_examples.md").write_text(worked_examples())
    results["runtime_seconds"] = round(time.time() - t0, 1)
    (OUT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
