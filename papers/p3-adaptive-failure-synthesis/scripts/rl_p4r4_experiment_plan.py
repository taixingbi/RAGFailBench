"""Paper 3 / RL-P4R4: sample size and cost of the controlled diversity experiment (plan only; $0, nothing is run).

    python scripts/rl_p4r4_experiment_plan.py      # -> reports/rl_p4r4/experiment_plan.json

Sample size: the per-question primary endpoint is the *transferable selection gain* (TSG): pick the best valid
candidate by one panel evaluator, score it with the other two, subtract a random valid pick; mean over the three
selectors. Its per-question SD is taken from the calibration set C (cached RL-P4a rollout groups). Cost: per-request
evaluator costs from the RL-P4R / RL-P4R2 ledgers, verification cost from COST_ESTIMATE.md, GPU price from the same file.
"""
from __future__ import annotations

import json
import math
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_learnability as LR  # noqa: E402
from rl_p4r2_panel import PANEL, evaluator_table  # noqa: E402
from rl_p4r3_analysis import TRAIN  # noqa: E402

R4 = HERE / "reports" / "rl_p4r4"
ARMS = ("A0_original", "A1_lexical", "A2_semantic_same_fact", "A3_distinct_alternates", "A4_strategy")
CANDIDATES_PER_QUESTION = 8
STAGE_QUESTIONS = {"stage1_C": 80, "stage2_fresh": 81}      # stage 2: unused pages (see the plan, section 4)
VERIFY_USD = 0.00045                                        # two training judges per verified completion (COST_ESTIMATE)
REACH_JUDGES = 0.80                                         # share passing the deterministic gate (RL-P4a range 0.65-0.84)
VALID_RATE = 0.60                                           # training-valid share (RL-P4a conflict: base 0.44, seeds 0.65-0.71)
GPU_USD_H, GPU_HOURS = 1.861, (1.5, 3.0)                    # g6e.xlarge on demand; setup + 5 arms x 1,288 samples


def tsg_per_question(recs: list[dict], measure: str) -> list[float | None]:
    """One value per group (None when no selector has complete scores), aligned with ``recs``."""
    out = []
    for r in recs:
        gains = []
        for sel in PANEL:
            score = {i: r["eff"][i][measure + "_by_reader"][sel] for i in r["ids"]}
            val = {i: LR._mean([r["eff"][i][measure + "_by_reader"][n] for n in PANEL if n != sel]) for i in r["ids"]}
            if any(v is None for v in list(score.values()) + list(val.values())):
                continue
            best = max(score.values())
            gains.append(st.mean(val[i] for i in r["ids"] if score[i] == best) - st.mean(val.values()))
        out.append(st.mean(gains) if gains else None)
    return out


def tsg_strata() -> dict:
    """TSG by number of distinct alternates among a group's valid candidates (C and V; V exploratory)."""
    import rl_p4r4_diversity as DV
    out = {}
    for s in ("calib", "valid"):
        recs, _, _ = LR.group_records(s, "conflict_evidence")
        for lab, f in (("<=2", lambda x: x <= 2), ("3-4", lambda x: 3 <= x <= 4), (">=5", lambda x: x >= 5)):
            rs = [r for r in recs if r.get("alt_clusters") is not None and f(r["alt_clusters"])]
            row = {"groups": len(rs)}
            for m in ("contains", "misled"):
                units = [(r["page_id"], x) for r, x in zip(rs, tsg_per_question(rs, m)) if x is not None]
                row[m] = {"tsg": round(st.mean(x for _, x in units), 4) if units else None,
                          "ci": DV.page_boot(units, lambda xs: st.mean(xs) if xs else None, n=500)}
            out[f"{s}|{lab}"] = row
    return out


def n_paired(sd_diff: float, delta: float, alpha: float, power: float = 0.80) -> int:
    z = {0.05: 1.960, 0.0125: 2.498, 0.025: 2.241}[alpha]
    return math.ceil(((z + {0.80: 0.842, 0.90: 1.282}[power]) * sd_diff / delta) ** 2)


def ledger_costs() -> dict:
    out = defaultdict(list)
    for f in ("RL-P4R.jsonl", "RL-P4R2.jsonl"):
        for line in (HERE / "data" / "ledger" / f).read_text().splitlines():
            e = json.loads(line)
            if e.get("ok"):
                out[e["model_id"]].append((e["usd"], e["input_tokens"] + e["output_tokens"]))
    return {m: (st.mean(u for u, _ in v), st.mean(t for _, t in v)) for m, v in out.items()}


def main() -> dict:
    recs, _, _ = LR.group_records("calib", "conflict_evidence")
    res = {"arms": ARMS, "candidates_per_question": CANDIDATES_PER_QUESTION, "power": {}}
    for m in ("misled", "contains"):
        t = [x for x in tsg_per_question(recs, m) if x is not None]
        sd = st.pstdev(t)
        row = {"tsg_mean_C": round(st.mean(t), 4), "tsg_sd_C": round(sd, 4), "questions": len(t)}
        for rho in (0.0, 0.3, 0.5):
            sdd = sd * math.sqrt(2 * (1 - rho))
            row[f"n_for_delta_0.05_rho{rho}"] = n_paired(sdd, 0.05, 0.0125)
            row[f"n_for_delta_0.03_rho{rho}"] = n_paired(sdd, 0.03, 0.0125)
        res["power"][m] = row
    table = evaluator_table()
    costs = ledger_costs()
    per_read = {n: costs[table[n][0]] for n in (*PANEL, TRAIN)}
    item_usd = 2 * sum(u for u, _ in per_read.values())          # both orders, panel + R0's evaluator
    item_tok = 2 * sum(t for _, t in per_read.values())
    stages = {}
    for s, q in STAGE_QUESTIONS.items():
        cand = q * len(ARMS) * CANDIDATES_PER_QUESTION              # every arm is generated and validity-checked
        read_arms = len(ARMS) if s == "stage1_C" else 2             # stage 2 reads A0 + the selected arm only
        valid_read = q * read_arms * CANDIDATES_PER_QUESTION * VALID_RATE
        stages[s] = {"questions": q, "candidates_generated": cand, "arms_read": read_arms,
                     "expected_valid_read": round(valid_read),
                     "verify_usd": round(cand * REACH_JUDGES * VERIFY_USD, 2),
                     "reader_usd": round(valid_read * item_usd, 2), "reader_tokens_M": round(valid_read * item_tok / 1e6, 2)}
    res["per_item_reads"] = {"usd": round(item_usd, 5), "tokens": round(item_tok)}
    res["stages"] = stages
    gpu = [round(h * GPU_USD_H, 2) for h in GPU_HOURS]
    bedrock = sum(v["verify_usd"] + v["reader_usd"] for v in stages.values())
    res["gpu_usd_range"] = gpu
    res["bedrock_usd_expected"] = round(bedrock, 2)
    res["total_usd_expected_range"] = [round(gpu[0] + bedrock, 2), round(gpu[1] + bedrock, 2)]
    res["proposed_hard_caps_usd"] = {"bedrock": 12.0, "gpu": 6.0, "overall": 18.0}
    res["tsg_by_alternate_diversity"] = tsg_strata()
    R4.mkdir(parents=True, exist_ok=True)
    (R4 / "experiment_plan.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
