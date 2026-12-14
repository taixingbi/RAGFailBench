"""Paper 3 / RL-P4R8: numbers for CONTROLLED_GENERATION_EXPERIMENT_PLAN.md (CPU, cached data, $0).

    python scripts/rl_p4r8_plan.py   # -> reports/rl_p4r8/experiment_plan.json

Per-question SDs of the candidate endpoints on DEV, sample sizes, the fresh-page pool, and cost / token estimates from
the RL-P4R7 ledger. Nothing is generated or read.
"""
from __future__ import annotations

import glob
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r8_analysis as A  # noqa: E402

OUT = A.OUT_DIR / "experiment_plan.json"
Z = {"holm_0.0125_two_sided": 2.498, "two_sided_0.05": 1.960, "one_sided_0.05": 1.645}
Z_POWER = 0.842                       # 80% power


def jl(p):
    return [json.loads(x) for x in open(p)]


def sd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def n_paired(sigma: float, delta: float, rho: float, z_alpha: float) -> int:
    """Questions for a paired arm-minus-A0 difference with per-question SD sigma in each arm and correlation rho."""
    return math.ceil(((z_alpha + Z_POWER) * sigma * math.sqrt(2 * (1 - rho)) / delta) ** 2)


def endpoint_sds() -> dict:
    S = A.load_set("DEV")
    out = {}
    for op in A.OPS:
        sels = A.selectors(op, "v2", S["cand"])
        xr2, level, ve = [], [], []
        for g in A.rollouts(S, op):
            a = A.bon_group(g["ro"], S["cand"], sels["XR2_heldout"], 8)
            b = A.bon_group(g["ro"], S["cand"], sels["random_valid"], 8)
            if a and b:
                xr2.append(a[1] - b[1])
            vals = [A.panel_value(S["cand"][x["iid"]], "v2") for x in g["ro"] if x["valid"]]
            if vals:
                level.append(sum(vals) / len(vals))
                ve.append(sum(v >= A.EFFECTIVE for v in vals) / len(g["ro"]))
        out[op] = {"groups": len(xr2), "xr2_gain_mean": round(sum(xr2) / len(xr2), 4), "xr2_gain_sd": round(sd(xr2), 4),
                   "valid_strict_level_mean": round(sum(level) / len(level), 4), "valid_strict_level_sd": round(sd(level), 4),
                   "valid_and_effective_mean": round(sum(ve) / len(ve), 4), "valid_and_effective_sd": round(sd(ve), 4)}
    return out


def fresh_pool() -> dict:
    meta = jl(HERE / "data" / "rl" / "train_prompts_B00.jsonl")
    used = set()
    for f in ("rl_p4r/groups_calib.jsonl", "rl_p4r/groups_valid.jsonl", "rl_p4r7/groups_confirm.jsonl"):
        used |= {str(g["page_id"]) for g in jl(HERE / "data" / f)}
    other = set()
    for f in [*glob.glob(str(HERE / "data" / "rl" / "dev*.jsonl")), str(HERE / "data" / "rl_p3b" / "eval_inputs.jsonl")]:
        other |= {str(r["page_id"]) for r in jl(f) if r.get("page_id")}
    out = defaultdict(lambda: {"prompts": 0, "pages": set()})
    for m in meta:
        p = str(m["page_id"])
        if m["operator"] in A.OPS and p not in used and p not in other:
            out[m["operator"]]["prompts"] += 1
            out[m["operator"]]["pages"].add(p)
    return {op: {"prompts": v["prompts"], "pages": len(v["pages"])} for op, v in out.items()}


def read_costs() -> dict:
    rows = jl(HERE / "data" / "ledger" / "RL-P4R7.jsonl")
    by = defaultdict(lambda: [0, 0.0, 0])
    for r in rows:
        b = by[r["model_id"]]
        b[0] += 1
        b[1] += float(r.get("usd") or 0)
        b[2] += int(r.get("input_tokens") or 0) + int(r.get("output_tokens") or 0)
    per = {m: {"calls": c, "usd_per_call": round(u / c, 6), "tokens_per_call": round(t / c)} for m, (c, u, t) in by.items()}
    all_c = sum(v[0] for v in by.values())
    return {"by_model": per, "usd_per_request_all": round(sum(v[1] for v in by.values()) / all_c, 6),
            "tokens_per_request_all": round(sum(v[2] for v in by.values()) / all_c)}


def main() -> None:
    sds = endpoint_sds()
    sizes = {}
    for op, s in sds.items():
        rows = {}
        for name, sig in (("xr2_gain", s["xr2_gain_sd"]), ("valid_strict_level", s["valid_strict_level_sd"])):
            for delta in (0.02, 0.03, 0.05):
                for rho in (0.0, 0.3, 0.5):
                    rows[f"{name}|d={delta}|rho={rho}"] = {k: n_paired(sig, delta, rho, z) for k, z in Z.items()}
        sizes[op] = rows
    costs = read_costs()
    pool = fresh_pool()
    q1, q2 = 160, pool["partial_evidence"]["prompts"]
    arms1, k = 4, 8                                       # A0, A1, A3, A4 at stage 1; A0 + 1 arm at stage 2
    dev = json.loads(A.OUT.read_text())["DEV"]
    valid_rate = dev["partial_evidence"]["learnability"]["validity_vs_effectiveness"]["valid_rate"]
    conflict_valid = dev["conflict_evidence"]["learnability"]["validity_vs_effectiveness"]["valid_rate"]
    reads_per_cand = {"partial_evidence": 4, "conflict_evidence": 8}
    usd_req, tok_req = costs["usd_per_request_all"], costs["tokens_per_request_all"]
    est = {}
    for stage, q, arms in (("stage1_partial", q1, arms1), ("stage2_partial", q2, 2)):
        cands = q * arms * k
        valid = cands * valid_rate
        req = valid * reads_per_cand["partial_evidence"]
        est[stage] = {"questions": q, "arms": arms, "candidates": cands, "expected_valid": round(valid),
                      "reader_requests": round(req), "reader_usd": round(req * usd_req, 2),
                      "reader_tokens_M": round(req * tok_req / 1e6, 2),
                      "judge_usd": round(cands * 0.8 * 0.00045, 2)}
    opt = {"optional_conflict_A0_vs_A3_stage1": {}}
    cands = 160 * 2 * k
    req = cands * conflict_valid * reads_per_cand["conflict_evidence"]
    opt["optional_conflict_A0_vs_A3_stage1"] = {"candidates": cands, "reader_requests": round(req),
                                                "reader_usd": round(req * usd_req, 2),
                                                "reader_tokens_M": round(req * tok_req / 1e6, 2),
                                                "judge_usd": round(cands * 0.8 * 0.00045, 2)}
    gpu = {"instance": "g6e.xlarge on demand", "usd_per_h": 1.861,
           "basis": "RL-P4R4 plan: 6,440 candidates in 1.5-3 h including setup",
           "partial_candidates": est["stage1_partial"]["candidates"] + est["stage2_partial"]["candidates"]}
    gpu["hours"] = [round(1.5 * gpu["partial_candidates"] / 6440 + 0.5, 2), round(3 * gpu["partial_candidates"] / 6440 + 0.5, 2)]
    gpu["usd"] = [round(h * gpu["usd_per_h"], 2) for h in gpu["hours"]]
    res = {"endpoint_sds_DEV": sds, "sample_sizes": sizes, "fresh_pool": pool, "read_costs_RL_P4R7": costs,
           "estimates": est, "optional": opt, "gpu": gpu,
           "budget": {"rl_p4_remaining": 52.29, "rl_p4e_protected": 18.0, "available": 34.29}}
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("endpoint_sds_DEV", "fresh_pool", "estimates", "optional", "gpu")}, indent=1))
    for op in A.OPS:
        print(op, {k: v for k, v in sizes[op].items() if "rho=0.3" in k})


if __name__ == "__main__":
    main()
