"""Paper 3 / RL-P4R9: power of the frozen two-stage design for the primary endpoint (CPU, cached DEV data, $0).

    python scripts/rl_p4r9_power.py      # -> reports/rl_p4r9/power.json

Checks, before any generation, whether stage 1 (160 DEV questions) and stage 2 (the 72 fresh prompts) give adequate
power for the primary endpoint ΔXR2 (arm − A0, N = 8, gain over a random valid pick, v2 target), under the gates
frozen in CONTROLLED_GENERATION_EXPERIMENT_PLAN.md section 7 and RL_P4R9_PROTOCOL.md. Nothing is changed: the
threshold (+0.05) and the sample sizes (160 / 72) are inputs, not outputs.

Inputs:
- per-question SD of the XR2 gain on DEV partial (the RL-P4R8 plan value, recomputed here);
- a split-half proxy for the between-arm correlation rho: each DEV group's rollouts are split at random into two
  halves, the XR2 gain is computed in each half, and the halves are correlated across questions (same generator,
  so an optimistic proxy for two different arms);
- the page clustering of the 72 stage-2 prompts (page ids only; no passage, question or candidate is read);
- the RL-P4R8 R1-minus-R0 rank-gain power numbers (the "146 groups"), for the comparison asked for by the author.

Normal approximation to the page-bootstrap CI. Stage 1 gate 2: point ΔXR2 >= +0.05 and Holm-adjusted (3 arms) lower
bound > 0, bounded here by Bonferroni (z = 2.394), which is conservative. Stage 2: one-sided 95% lower bound > 0.
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

OUT_DIR = HERE / "reports" / "rl_p4r9"
OUT = OUT_DIR / "power.json"
THRESHOLD = 0.05
N1, N2 = 160, 72
Z_BONF3 = 2.394          # two-sided 0.05 / 3 (Holm's first step; conservative for the Holm-adjusted bound)
Z_ONE = 1.645            # one-sided 0.05
SPLITS, SEED = 200, 2026


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def se_diff(sd: float, rho: float, n: float) -> float:
    return sd * math.sqrt(2 * (1 - rho)) / math.sqrt(n)


def p_stage1(delta: float, sd: float, rho: float, n: float = N1) -> float:
    """P(point >= threshold and lower bound > 0). The two events are on the same estimate: P(D >= max(t, z*SE))."""
    s = se_diff(sd, rho, n)
    return 1 - phi((max(THRESHOLD, Z_BONF3 * s) - delta) / s)


def p_stage2(delta: float, sd: float, rho: float, n: float = N2) -> float:
    s = se_diff(sd, rho, n)
    return 1 - phi(Z_ONE - delta / s)


def min_delta(fn, target: float = 0.8, **kw) -> float:
    lo, hi = 0.0, 0.5
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fn(mid, **kw) < target else (lo, mid)
    return round(hi, 4)


def pearson(a: list[float], b: list[float]) -> float | None:
    n = len(a)
    if n < 3:
        return None
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return None if sa == 0 or sb == 0 else sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def split_half_rho() -> dict:
    import rl_p4r8_analysis as A

    S = A.load_set("DEV")
    op = "partial_evidence"
    sels = A.selectors(op, "v2", S["cand"])
    groups = A.rollouts(S, op)

    def gain(ro):
        a = A.bon_group(ro, S["cand"], sels["XR2_heldout"], len(ro))
        b = A.bon_group(ro, S["cand"], sels["random_valid"], len(ro))
        return a[1] - b[1]

    full = [gain(g["ro"]) for g in groups]
    rng = random.Random(SEED)
    rs = []
    for _ in range(SPLITS):
        h1, h2 = [], []
        for g in groups:
            idx = list(range(len(g["ro"])))
            rng.shuffle(idx)
            k = len(idx) // 2
            h1.append(gain([g["ro"][i] for i in idx[:k]]))
            h2.append(gain([g["ro"][i] for i in idx[k:]]))
        r = pearson(h1, h2)
        if r is not None:
            rs.append(r)
    rs.sort()
    r_half = sum(rs) / len(rs)
    sd = math.sqrt(sum((x - sum(full) / len(full)) ** 2 for x in full) / (len(full) - 1))
    return {"groups": len(groups), "xr2_gain_mean": round(sum(full) / len(full), 4), "xr2_gain_sd": round(sd, 4),
            "split_half_r_mean": round(r_half, 4),
            "split_half_r_range_2.5_97.5": [round(rs[int(0.025 * len(rs))], 4), round(rs[int(0.975 * len(rs)) - 1], 4)],
            "spearman_brown_full_length": round(2 * r_half / (1 + r_half), 4) if r_half > -1 else None,
            "splits": len(rs),
            "note": "same generator in both halves: an optimistic proxy for the correlation between two different arms"}


def stage2_clustering() -> dict:
    import rl_p4r9_data as D

    rows = D.stage_prompts("stage2")
    m = Counter(r["page_id"] for r in rows)
    sizes = list(m.values())
    mbar = sum(s * s for s in sizes) / sum(sizes)
    return {"prompts": sum(sizes), "pages": len(sizes), "size_weighted_mean_cluster": round(mbar, 4),
            "deff_worst_case_icc_1": round(mbar, 4), "effective_n_worst_case": round(sum(sizes) / mbar, 1)}


def r1_146() -> dict:
    p = HERE / "reports" / "rl_p4r8" / "analysis.json"
    pw = json.loads(p.read_text())["power_partial_R1"]
    dev = pw["DEV"]
    se0, n0 = dev["se"], dev["groups"]
    cf_delta = 0.219
    dev_delta = 0.044
    return {
        "source": "reports/rl_p4r8/analysis.json power_partial_R1 (RL-P4R8)",
        "estimand": "R1-E0 minus R0 within-group Spearman agreement with the panel target (partial, v2), "
                    "fixed candidates; not a generation-arm difference",
        "dev_se_at_160": se0,
        "groups_for_CF_sized_delta_0.219": dev["groups_for_observed_CF_delta"],
        "formula": "n = n0 * ((1.96 + 0.84) * se0 / delta)^2, two-sided 0.05, 80% power",
        "groups_for_DEV_point_estimate_0.044": math.ceil(n0 * ((1.96 + 0.84) * se0 / dev_delta) ** 2),
        "power_at_72_for_0.219": round(1 - phi(1.96 - cf_delta / (se0 * math.sqrt(n0 / 72))), 3),
        "power_at_72_for_0.044": round(1 - phi(1.96 - dev_delta / (se0 * math.sqrt(n0 / 72))), 3)}


def gate5(share: float = 0.15) -> dict:
    """Gate 5 (human 'incorrect specific answer' share, arm not lower than A0 by more than 0.05) on a simple random
    reply sample of m per arm: P(an arm with the same true share as A0 fails the gate) and P(an arm 0.10 lower
    passes). Binomial normal approximation; share = the RL-P4R8 v2 'incorrect' rate among valid partial reads."""
    out = {}
    for m in (15, 30, 60, 100, 200):
        s = math.sqrt(2 * share * (1 - share) / m)
        out[f"m={m}"] = {"false_fail_equal_share": round(phi(-0.05 / s), 3),
                         "pass_when_0.10_lower": round(1 - phi((-0.05 + 0.10) / s), 3)}
    return {"assumed_incorrect_share": share, "by_replies_per_arm": out,
            "frozen_sample": "120 replies per stage: 60 random + 60 enriched (plan section 4); the random 60 are split "
                             "over A0 and the arms that pass gates 1-4 (15 per arm if all 3 pass, 30 if 1 passes)"}


def main() -> None:
    sh = split_half_rho()
    sd0 = sh["xr2_gain_sd"]
    clus = stage2_clustering()
    rhos = {"0 (conservative)": 0.0, "0.3 (plan)": 0.3, "0.5": 0.5,
            "split-half proxy": max(0.0, sh["split_half_r_mean"]),
            "split-half Spearman-Brown": max(0.0, sh["spearman_brown_full_length"] or 0.0)}
    sds = {"DEV": sd0, "DEV x1.2": round(sd0 * 1.2, 4), "DEV x1.5": round(sd0 * 1.5, 4)}
    deltas = (0.03, 0.05, 0.065, 0.08, 0.10)
    grid = {}
    for sn, sd in sds.items():
        for rn, rho in rhos.items():
            key = f"sd={sn}|rho={rn}"
            rows = {}
            for d in deltas:
                p1, p2 = p_stage1(d, sd, rho), p_stage2(d, sd, rho)
                p2c = p_stage2(d, sd, rho, n=clus["effective_n_worst_case"])
                rows[f"delta={d}"] = {"stage1": round(p1, 3), "stage2": round(p2, 3),
                                      "stage2_worst_clustering": round(p2c, 3),
                                      "both_stages": round(p1 * p2, 3)}
            grid[key] = {"rho": round(rho, 4), "sd": sd, "se_stage1": round(se_diff(sd, rho, N1), 4),
                         "se_stage2": round(se_diff(sd, rho, N2), 4),
                         "min_delta_80pct_stage1": min_delta(p_stage1, sd=sd, rho=rho),
                         "min_delta_80pct_stage2": min_delta(p_stage2, sd=sd, rho=rho),
                         "min_delta_80pct_both": min_delta(lambda d, sd, rho: p_stage1(d, sd, rho) * p_stage2(d, sd, rho),
                                                           sd=sd, rho=rho),
                         "power": rows}
    base = grid["sd=DEV|rho=0 (conservative)"]
    res = {
        "design": {"stage1_questions": N1, "stage2_questions": N2, "threshold": THRESHOLD,
                   "stage1_gate": "point ΔXR2 >= +0.05 and Holm-adjusted (3 arms) page-bootstrap lower bound > 0",
                   "stage2_gate": "ΔXR2 > 0 with one-sided 95% lower bound > 0",
                   "stage1_z": Z_BONF3, "stage2_z": Z_ONE,
                   "note": "the RL-P4R8 sample-size table used z = 2.498 (alpha 0.0125); the frozen gate is Holm over 3 "
                           "comparisons, whose first step is 0.05 / 3 (z = 2.394). Only power is affected, not the gate."},
        "inputs": {"DEV_partial_xr2": sh, "stage2_clustering": clus},
        "grid": grid,
        "headline_rho0_DEV_sd": {
            "stage1_power_at_0.05": base["power"]["delta=0.05"]["stage1"],
            "stage2_power_at_0.05": base["power"]["delta=0.05"]["stage2"],
            "both_at_0.05": base["power"]["delta=0.05"]["both_stages"],
            "min_delta_80pct_stage2": base["min_delta_80pct_stage2"],
            "min_delta_80pct_both": base["min_delta_80pct_both"]},
        "relation_to_146": r1_146(),
        "gate5_human_sample": gate5()}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: res[k] for k in ("headline_rho0_DEV_sd", "relation_to_146", "gate5_human_sample")}, indent=1))
    print(json.dumps(sh, indent=1))
    for k, v in grid.items():
        print(k, v["min_delta_80pct_stage1"], v["min_delta_80pct_stage2"], v["min_delta_80pct_both"],
              v["power"]["delta=0.05"])


if __name__ == "__main__":
    main()
