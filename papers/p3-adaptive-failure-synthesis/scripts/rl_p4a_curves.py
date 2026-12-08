"""Paper 3 / RL-P4a: training curves and per-checkpoint monitoring table (reporting only).

Nothing here feeds checkpoint selection or the gate: selection uses `rl_p4_analysis.py select` (the
pre-registered rule on dev_select_ckpt_subset). This script adds descriptive columns requested for the
completion report: answer leakage, candidate diversity, per-operator dev metrics, learning rate, GPU
utilisation and cumulative cost at each checkpoint, plus smoothed training-log curves per seed.

Inputs (after the run): data/rl_p4a/instance_run/ (S3 copy of runs/rl_p4a), reports/rl_p4a/checkpoints_s*.jsonl,
data/rl_p4a/ckpt/, data/rl_p3a/ckpt/step0_* (shared step-0 baseline), data/cost_ledger.jsonl.
Outputs: reports/rl_p4a/curves.json, reports/rl_p4a/curves.png.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
sys.path.insert(0, str(HERE))
import rl_p3b_analysis as P3B  # noqa: E402
from ragfailbench.rl.rewards import parse_completion  # noqa: E402

D = HERE / "data" / "rl_p4a"
RUN = D / "instance_run"
OUT = HERE / "reports" / "rl_p4a"
SEEDS = (11, 22, 33)
OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
GPU_USD_H = 1.861
LAUNCH = datetime(2026, 12, 7, 15, 20, 11, tzinfo=timezone.utc)
LOG_KEYS = ("reward", "kl", "grad_norm", "learning_rate", "frac_valid", "frac_format_invalid", "entropy",
            "completions/mean_length", "frac_reward_zero_std")


def load(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def smooth(hist: list[dict], key: str, w: int = 10) -> list[list[float]]:
    pts = [(h["step"], float(h[key])) for h in hist if key in h and "train_runtime" not in h]
    return [[s, round(sum(v for _, v in pts[max(0, i - w + 1):i + 1]) / len(pts[max(0, i - w + 1):i + 1]), 5)]
            for i, (s, _) in enumerate(pts)]


def leak_div(scored: Path) -> dict:
    rows = load(scored)
    leak = sum(any(str(x).startswith("answer_present") for x in (r.get("reasons") or [])) for r in rows) / len(rows)
    div_rows = []
    for r in rows:
        out, _ = parse_completion(r.get("completion") or "", r["operator"])
        div_rows.append({"prompt_id": r["prompt_id"], "passage_out": out["passage"] if out else None})
    dv = P3B.diversity(div_rows)
    return {"answer_leakage": round(leak, 4), "exact_duplicate_rate": dv["exact_duplicate_rate"],
            "pairwise_char5_jaccard": dv["mean_pairwise_char5_jaccard"]}


def by_op(heldout: Path) -> dict:
    rows = load(heldout)
    res = {}
    for op in OPS:
        r = [x for x in rows if x["operator"] == op]
        res[op] = {"VE": round(sum(x["ve"] for x in r) / max(1, len(r)), 4),
                   "V": round(sum(x["heldout_valid"] for x in r) / max(1, len(r)), 4),
                   "format_invalid": round(sum(x["format_invalid"] for x in r) / max(1, len(r)), 4),
                   "train_valid": round(sum(x["train_valid"] for x in r) / max(1, len(r)), 4)}
    return res


def phase_times() -> dict[str, datetime]:
    p = RUN / "phases.log"
    t = {}
    if p.exists():
        for line in p.read_text().splitlines():
            hh, *rest = line.split(" ", 1)
            h, m, s = map(int, hh.split(":"))
            t[rest[0] if rest else ""] = LAUNCH.replace(hour=h, minute=m, second=s)
    return t


def bedrock_costs() -> list[tuple[float, float]]:
    """(unix ts, usd) for every RL-P4a Bedrock call: instance ledger (training + checkpoint training reward)
    and local ledger (checkpoint held-out judging)."""
    seen, out = set(), []
    from ragfailbench.budget import PhaseLedgers, iter_ledger_entries

    srcs = [*PhaseLedgers(HERE / "data").read_paths(), *sorted(RUN.glob("s*/cost_ledger.jsonl"))]
    for src in srcs:
        for d in iter_ledger_entries([src]):
            rid = str(d.get("run_id", ""))
            if "rl_p4a" not in rid or d.get("basis") is None and d.get("kind") == "gpu_time":
                continue
            k = json.dumps(d, sort_keys=True)
            if k in seen or "ts" not in d:
                continue
            seen.add(k)
            out.append((float(d["ts"]), float(d.get("usd") or 0)))
    return sorted(out)


def gpu_util() -> dict:
    p = RUN / "gpu_util.csv"
    if not p.exists():
        return {"available": False}
    u = [float(x.split(",")[1].strip().rstrip("%").strip()) for x in p.read_text().splitlines() if x.count(",") >= 3]
    return {"available": True, "samples": len(u), "mean_util_pct": round(sum(u) / len(u), 1),
            "share_ge_90pct": round(sum(x >= 90 for x in u) / len(u), 3),
            "note": "30-s nvidia-smi samples from 16:52Z on (logger started after s11 step 150)"}


def main() -> None:
    times, costs = phase_times(), bedrock_costs()
    base = {"step": 0, **leak_div(HERE / "data" / "rl_p3a" / "ckpt" / "step0_scored.jsonl"),
            "by_operator": by_op(HERE / "data" / "rl_p3a" / "ckpt" / "step0_heldout.jsonl")}
    res = {"step0_shared": base, "gpu_utilisation": gpu_util(), "seeds": {}}
    for s in SEEDS:
        ck = OUT / f"checkpoints_s{s}.jsonl"
        if not ck.exists():
            continue
        lh_p = RUN / f"s{s}" / "log_history.json"
        lh = json.loads(lh_p.read_text()) if lh_p.exists() else []
        rows = []
        for c in load(ck):
            t = c["step"]
            row = {k: c.get(k) for k in ("step", "VE", "V", "format_invalid", "hacking_proxy", "train_reward_mean",
                                         "kl_window")}
            sc = next((RUN / "ckpt" / f"s{s}_step{t}").glob("*_scored.jsonl"), None) if (RUN / "ckpt" / f"s{s}_step{t}").exists() else None
            sc = sc or next((D / "instance" / "ckpt" / f"s{s}_step{t}").glob("*_scored.jsonl"), None)
            if sc:
                row.update(leak_div(sc))
            ho = D / "ckpt" / f"s{s}_step{t}_heldout.jsonl"
            if ho.exists():
                row["by_operator"] = by_op(ho)
            lr = [h["learning_rate"] for h in lh if h.get("step") == t and "learning_rate" in h]
            row["learning_rate"] = lr[0] if lr else None
            when = times.get(f"s{s} gen_{t} rc=0")
            if when:
                row["wall_utc"] = when.strftime("%H:%M:%S")
                gpu = (when - LAUNCH).total_seconds() / 3600 * GPU_USD_H
                row["cum_cost_usd_at_ckpt"] = round(gpu + sum(u for ts, u in costs if ts <= when.timestamp()), 2)
            rows.append(row)
        res["seeds"][f"s{s}"] = {"checkpoints": rows,
                                 "curves": {k: smooth(lh, k) for k in LOG_KEYS},
                                 "stop_reason": (RUN / f"s{s}" / "STOP_REASON").read_text().strip()
                                 if (RUN / f"s{s}" / "STOP_REASON").exists() else None}
    (OUT / "curves.json").write_text(json.dumps(res, indent=1))
    figure(res)
    print(json.dumps({k: [{x: r.get(x) for x in ("step", "VE", "hacking_proxy", "answer_leakage", "pairwise_char5_jaccard",
                                                 "kl_window", "cum_cost_usd_at_ckpt")} for r in v["checkpoints"]]
                      for k, v in res["seeds"].items()}, indent=1))


def figure(res: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"s11": "#2a6fdb", "s22": "#d9822b", "s33": "#3a9e6f"}
    panels = [("reward", "train reward (10-step mean)", "curve"), ("kl", "KL (10-step mean)", "curve"),
              ("grad_norm", "grad norm (10-step mean)", "curve"), ("frac_format_invalid", "format-invalid share (train)", "curve"),
              ("VE", "dev VE (held-out judges)", "ck"), ("hacking_proxy", "hacking proxy (dev)", "ck"),
              ("answer_leakage", "answer leakage (dev)", "ck"), ("pairwise_char5_jaccard", "pairwise char-5 Jaccard (dev)", "ck")]
    fig, axs = plt.subplots(2, 4, figsize=(15, 6.4), constrained_layout=True)
    b0 = res["step0_shared"]
    for ax, (k, title, kind) in zip(axs.flat, panels):
        for sk, v in res["seeds"].items():
            if kind == "curve":
                pts = v["curves"].get(k) or []
                if pts:
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col[sk], lw=1.6, label=sk)
            else:
                pts = [(0, b0.get(k) if k in b0 else None)] + [(r["step"], r.get(k)) for r in v["checkpoints"]]
                if k in ("VE", "hacking_proxy"):
                    pts[0] = (0, {"VE": 0.2, "hacking_proxy": 0.0588}[k])   # RL-P3a step-0 row (shared baseline)
                pts = [p for p in pts if p[1] is not None]
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col[sk], lw=2, marker="o", ms=5, label=sk)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("step", fontsize=9)
        ax.grid(alpha=0.25, lw=0.6)
        ax.tick_params(labelsize=8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs.flat[0].legend(frameon=False, fontsize=9)
    fig.suptitle("Paper 3 / RL-P4a: training curves (top) and dev checkpoint metrics (bottom); step 0 = shared base", fontsize=11)
    fig.savefig(OUT / "curves.png", dpi=150)


if __name__ == "__main__":
    main()
