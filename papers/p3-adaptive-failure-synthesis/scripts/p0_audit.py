"""Paper 3 / P0: offline audit of Paper 1 logs and cost model for the first paid pilot.

Zero cost: reads Paper 1's committed run files (never writes to them) and a Bedrock price
snapshot, and writes CSV / JSON / Markdown to reports/p0/ in this folder. No network access.

    cd papers/p3-adaptive-failure-synthesis && ../../.venv/bin/python scripts/p0_audit.py
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
PAPER1 = HERE.parent / "bigdata2026-ragfailbench" / "data" / "runs"
RUNS = ["pilot_stability_s42", "pilot_stability_s123", "pilot_stability_s2026"]
PRICES = json.loads((HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json").read_text())["models"]
OUT = HERE / "reports" / "p0"

# Paper 1 request alias -> Bedrock model ID (docs/models.md)
ALIAS = {
    "qwen3-32b": "qwen.qwen3-32b-v1:0",
    "deepseek": "deepseek.v3.2",
    "llama": "us.meta.llama3-3-70b-instruct-v1:0",
    "gpt-oss": "openai.gpt-oss-120b-1:0",
    "nova-pro": "amazon.nova-pro-v1:0",
    "us.amazon.nova-pro-v1:0": "amazon.nova-pro-v1:0",
}
# Raw log file -> pipeline stage. 5_validated holds the answerability judge and the baseline answer;
# llm_raw_alternates holds conflict alternates (qwen3-32b) and the absence judge (deepseek);
# llm_raw_eval holds the evaluated models and the correctness judge (deepseek).
STAGE_FILES = {
    "qa_generation": "4_generated/llm_raw.jsonl",
    "validation": "5_validated/llm_raw.jsonl",
    "alternates_and_absence_judge": "6_final/llm_raw_alternates.jsonl",
    "evaluation_and_correctness_judge": "6_final/llm_raw_eval.jsonl",
}


GAP_S = 1800  # raw logs are append-only across invocations; a pause > 30 min starts a new invocation


def last_invocation(records: list[dict]) -> list[dict]:
    """Records of the most recent pipeline invocation (after the last pause longer than GAP_S)."""
    records = sorted(records, key=lambda r: r["ts"])
    start = 0
    for i in range(1, len(records)):
        if records[i]["ts"] - records[i - 1]["ts"] > GAP_S:
            start = i
    return records[start:]


def invocations(records: list[dict]) -> int:
    ts = sorted(r["ts"] for r in records)
    return 1 + sum(1 for a, b in zip(ts, ts[1:]) if b - a > GAP_S)


def jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def price(model_id: str, tin: float, tout: float) -> float:
    p = PRICES[model_id]
    return (tin * p["input"] + tout * p["output"]) / 1e6


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def write_csv(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- A. calls, tokens, latency, retries
def call_stats() -> list[dict]:
    rows = []
    for run in RUNS:
      for stage, rel in STAGE_FILES.items():
        records = list(jsonl(PAPER1 / run / rel))
        n_inv = invocations(records)
        for scope, recs in (("all_logged", records), ("last_invocation", last_invocation(records))):
            agg = defaultdict(lambda: {"attempts": 0, "ok": 0, "retry_attempts": 0, "tin": 0, "tout": 0, "lat": []})
            for r in recs:
                a = agg[r["model"]]
                a["attempts"] += 1
                a["retry_attempts"] += r.get("attempt", 1) > 1
                if r.get("ok"):
                    a["ok"] += 1
                    u = (r.get("response") or {}).get("usage") or {}
                    a["tin"] += u.get("prompt_tokens", 0)
                    a["tout"] += u.get("completion_tokens", 0)
                    if r.get("latency_ms") is not None:
                        a["lat"].append(r["latency_ms"])
            for model, a in sorted(agg.items()):
                mid = ALIAS[model]
                rows.append({
                    "run": run, "stage": stage, "scope": scope, "invocations_in_log": n_inv,
                    "model": model, "bedrock_id": mid,
                    "attempts": a["attempts"], "ok_calls": a["ok"],
                    "failed_attempts": a["attempts"] - a["ok"], "retry_attempts": a["retry_attempts"],
                    "input_tokens": a["tin"], "output_tokens": a["tout"],
                    "mean_in_per_call": round(a["tin"] / a["ok"], 1), "mean_out_per_call": round(a["tout"] / a["ok"], 1),
                    "latency_p50_ms": pct(a["lat"], 0.5), "latency_p95_ms": pct(a["lat"], 0.95),
                    "cost_usd_at_2026_12_06_prices": round(price(mid, a["tin"], a["tout"]), 4),
                })
    return rows


# ---------------------------------------------------------------- B. validation outcome by stratum
def validation_strata() -> list[dict]:
    rows = []
    for run in RUNS:
        cands = {c["candidate_id"]: c for c in jsonl(PAPER1 / run / "4_generated/candidate_qa.jsonl")}
        agg = defaultdict(lambda: {"n": 0, "acc": 0, "reasons": Counter()})
        for v in jsonl(PAPER1 / run / "5_validated/validation_results.jsonl"):
            c = cands.get(v["candidate_id"])
            if c is None:
                continue
            for key in (("difficulty", c.get("difficulty")), ("category", c.get("category_group")),
                        ("answer_type", c.get("answer_type"))):
                a = agg[key]
                a["n"] += 1
                a["acc"] += bool(v.get("accepted"))
                a["reasons"].update(v.get("rejection_reasons") or [])
        for (dim, val), a in sorted(agg.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
            rows.append({"run": run, "dimension": dim, "value": val, "candidates": a["n"],
                         "accepted": a["acc"], "acceptance_rate": round(a["acc"] / a["n"], 4),
                         "top_rejection_reasons": "; ".join(f"{k} ({n})" for k, n in a["reasons"].most_common(3))})
    return rows


# ---------------------------------------------------------------- C. automatic failure verification
def failure_verification() -> list[dict]:
    rows = []
    for run in RUNS:
        agg = defaultdict(lambda: [0, 0])
        for f in jsonl(PAPER1 / run / "6_final/failure_cases.jsonl"):
            agg[(f["operator"], f["severity"])][0] += 1
        for f in jsonl(PAPER1 / run / "6_final/failures_rejected.jsonl"):
            agg[(f["operator"], f["severity"])][1] += 1
        for (op, sev), (ok, bad) in sorted(agg.items()):
            rows.append({"run": run, "operator": op, "severity": sev, "accepted": ok, "rejected": bad,
                         "pass_rate": round(ok / (ok + bad), 4)})
    return rows


# ---------------------------------------------------------------- D. cost model for the paid pilot
def per_call(calls: list[dict], stage: str, model: str) -> tuple[float, float, float]:
    """Mean input / output tokens per ok call and attempts per ok call, pooled over the 3 runs."""
    sel = [r for r in calls if r["stage"] == stage and r["model"] == model and r["scope"] == "last_invocation"]
    ok = sum(r["ok_calls"] for r in sel)
    return (sum(r["input_tokens"] for r in sel) / ok, sum(r["output_tokens"] for r in sel) / ok,
            sum(r["attempts"] for r in sel) / ok)


def pilot_costs(calls: list[dict]) -> tuple[list[dict], dict]:
    gen_in, gen_out, _ = per_call(calls, "qa_generation", "qwen3-32b")
    val_in, val_out, _ = per_call(calls, "validation", "qwen3-32b")
    alt_in, alt_out, _ = per_call(calls, "alternates_and_absence_judge", "qwen3-32b")
    abs_in, abs_out, _ = per_call(calls, "alternates_and_absence_judge", "deepseek")
    ev_in, ev_out, _ = per_call(calls, "evaluation_and_correctness_judge", "llama")
    gpt_in, gpt_out, _ = per_call(calls, "evaluation_and_correctness_judge", "gpt-oss")
    jd_in, jd_out, _ = per_call(calls, "evaluation_and_correctness_judge", "deepseek")
    retry = max(per_call(calls, "evaluation_and_correctness_judge", m)[2] for m in ("llama", "us.amazon.nova-pro-v1:0"))

    # validation calls per candidate (judge + baseline answer), pooled
    n_cand = 3 * 1000
    last = [r for r in calls if r["scope"] == "last_invocation"]
    val_calls_per_cand = sum(r["ok_calls"] for r in last if r["stage"] == "validation") / n_cand
    gen_calls_per_cand = sum(r["ok_calls"] for r in last if r["stage"] == "qa_generation") / n_cand
    # failure cases per clean seed, and absence-judge calls per seed
    n_seeds = sum(sum(1 for _ in jsonl(PAPER1 / r / "6_final/clean_seeds.jsonl")) for r in RUNS)
    n_fail = sum(sum(1 for _ in jsonl(PAPER1 / r / "6_final/failure_cases.jsonl")) for r in RUNS)
    abs_calls = sum(r["ok_calls"] for r in last if r["stage"] == "alternates_and_absence_judge" and r["model"] == "deepseek")
    alt_calls = sum(r["ok_calls"] for r in last if r["stage"] == "alternates_and_absence_judge" and r["model"] == "qwen3-32b")
    fails_per_seed, abs_per_seed, alt_per_seed = n_fail / n_seeds, abs_calls / n_seeds, alt_calls / n_seeds
    # The last alternates invocation can be partial (a resumed run), so use pessimistic floors:
    # one alternate and two absence-judge calls per accepted candidate.
    alt_rate, abs_rate = max(1.0, alt_per_seed), max(2.0, abs_per_seed)

    # Pessimistic assumptions (stated in COST_ESTIMATE.md)
    GEN_OUT_FACTOR = 3.0          # other generators / reasoning models may write ~3x more output tokens
    SAFETY = 1.5                  # unknown prompt changes, extra judge, re-asks
    PRICIER = "amazon.nova-pro-v1:0"   # most expensive model considered as a generator ($0.8 / $3.2)
    JUDGE = "deepseek.v3.2"            # price of a mid-priced judge, used for every judge call
    CHEAP_EVAL = "google.gemma-3-12b-it"

    items, rows = {}, []

    def add(scenario, item, calls_n, model, tin, tout):
        c = calls_n * retry * price(model, tin, tout)
        rows.append({"scenario": scenario, "item": item, "calls": round(calls_n), "model_priced_as": model,
                     "in_tokens_per_call": round(tin), "out_tokens_per_call": round(tout),
                     "retry_factor": round(retry, 3), "usd": round(c, 4)})
        items[scenario] = items.get(scenario, 0) + c

    # Paper 3 / P1 regression: 50 items + 24 judge calls, 3 replicates, 2 paths
    R = 3 * 2
    add("P1_regression", "QA generation (10)", 10 * R, "qwen.qwen3-32b-v1:0", gen_in, gen_out)
    add("P1_regression", "validation judge + baseline (10 x2)", 20 * R, "qwen.qwen3-32b-v1:0", val_in, val_out)
    add("P1_regression", "conflict alternates (6)", 6 * R, "qwen.qwen3-32b-v1:0", alt_in, alt_out)
    add("P1_regression", "evaluation nova-pro (8)", 8 * R, "amazon.nova-pro-v1:0", ev_in, ev_out)
    add("P1_regression", "evaluation llama (8)", 8 * R, "us.meta.llama3-3-70b-instruct-v1:0", ev_in, ev_out)
    add("P1_regression", "evaluation gpt-oss (8)", 8 * R, "openai.gpt-oss-120b-1:0", gpt_in, gpt_out)
    add("P1_regression", "correctness judge (24)", 24 * R, JUDGE, jd_in, jd_out)

    # Paper 3 / P2 screening pilot: 5 generators x 120 chunks; 2 independent judges + baseline per candidate;
    # alternates + absence judge per accepted seed; downstream probe on 30 seeds per generator x 3 cheap models.
    G, N, ACC, PROBE_SEEDS, EVAL_MODELS = 5, 120, 0.75, 30, 3
    cand = G * N
    add("P2_screening", "generation (5 x 120 candidates; Paper 1 calls per candidate)", cand * gen_calls_per_cand,
        PRICIER, gen_in, gen_out * GEN_OUT_FACTOR)
    add("P2_screening", "judge A (Paper 1 validation calls per candidate)", cand * val_calls_per_cand, JUDGE, val_in, val_out)
    add("P2_screening", "judge B (second independent judge)", cand * val_calls_per_cand, JUDGE, val_in, val_out)
    add("P2_screening", "conflict alternates", cand * ACC * alt_rate, PRICIER, alt_in, alt_out * GEN_OUT_FACTOR)
    add("P2_screening", "absence judge", cand * ACC * abs_rate, JUDGE, abs_in, abs_out)
    probe_cases = G * PROBE_SEEDS * (fails_per_seed + 1) * EVAL_MODELS
    add("P2_screening", "downstream probe (3 cheap models)", probe_cases, CHEAP_EVAL, ev_in, ev_out)
    add("P2_screening", "correctness judge on probe", probe_cases, JUDGE, jd_in, jd_out)

    totals = {k: {"expected_usd": round(v, 2), "max_usd_with_safety_x1.5": round(v * SAFETY, 2)} for k, v in items.items()}
    totals["assumptions"] = {
        "tokens_per_call": "pooled means of Paper 1's three seed runs, per stage",
        "retry_factor": round(retry, 3), "generator_output_factor": GEN_OUT_FACTOR, "safety_factor": SAFETY,
        "generators_priced_as": PRICIER, "judges_priced_as": JUDGE, "cheap_eval_priced_as": CHEAP_EVAL,
        "acceptance_rate_prior": ACC, "validation_calls_per_candidate_paper1": round(val_calls_per_cand, 2),
        "generation_calls_per_candidate_paper1": round(gen_calls_per_cand, 2),
        "failure_cases_per_seed": round(fails_per_seed, 2), "absence_judge_calls_per_seed": round(abs_per_seed, 2),
        "alternate_calls_per_seed": round(alt_per_seed, 2),
        "alternate_calls_per_accepted_candidate_used": alt_rate, "absence_judge_calls_per_accepted_candidate_used": abs_rate,
    }
    return rows, totals


def main() -> None:
    calls = call_stats()
    write_csv("call_stats.csv", calls)
    write_csv("validation_by_stratum.csv", validation_strata())
    fv = failure_verification()
    write_csv("failure_verification.csv", fv)
    pilot_rows, totals = pilot_costs(calls)
    write_csv("pilot_cost_model.csv", pilot_rows)

    per_run = defaultdict(float)
    per_run_last = defaultdict(float)
    per_stage = defaultdict(float)
    for r in calls:
        if r["scope"] == "all_logged":
            per_run[r["run"]] += r["cost_usd_at_2026_12_06_prices"]
        else:
            per_run_last[r["run"]] += r["cost_usd_at_2026_12_06_prices"]
            per_stage[r["stage"]] += r["cost_usd_at_2026_12_06_prices"] / len(RUNS)
    op_rate = defaultdict(lambda: [0, 0])
    for r in fv:
        op_rate[r["operator"]][0] += r["accepted"]
        op_rate[r["operator"]][1] += r["accepted"] + r["rejected"]
    summary = {
        "paper1_logged_spend_per_seed_run_usd_all_invocations": {k: round(v, 2) for k, v in per_run.items()},
        "paper1_cost_of_final_invocation_per_seed_run_usd": {k: round(v, 2) for k, v in per_run_last.items()},
        "paper1_final_invocation_mean_cost_per_stage_usd": {k: round(v, 2) for k, v in per_stage.items()},
        "paper1_failure_verification_pass_rate": {k: round(a / n, 4) for k, (a, n) in sorted(op_rate.items())},
        "pilot": totals,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
