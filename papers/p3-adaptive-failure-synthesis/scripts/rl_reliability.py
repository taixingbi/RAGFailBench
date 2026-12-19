"""Paper 3 / RL-P1: offline reward-reliability and verification-cost study ($0, no API calls).

    ../../.venv/bin/python scripts/rl_reliability.py                 # analyses from P2 logs + BM25
    <venv with sentence-transformers>/python scripts/rl_reliability.py --local-models   # + NLI, dense

Uses recorded P2 verdicts and costs (Paper 3 / P2 run) to measure:
  A. deterministic pre-filter savings;
  B. judge cascade with short-circuit (same decision under the AND rule, lower cost; both orders);
  C. cache potential: exact duplicate verification requests;
  D. judge disagreement and agreement-vs-correctness (P2 calibration);
  E. local NLI pre-filter (optional): agreement with the judge pair; judge calls it would save at
     thresholds with no / few false rejections;
  F. local retrieval effect of valid semantic hard negatives (BM25; dense e5-small optional);
  G. semantic-leak adversarial cases that deterministic checks miss (need judges, tested in RL-P2).
Writes reports/rl_p1/reliability.json.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "src"))

from ragfailbench.rl.retrieval import BM25, DenseScorer, distractor_effect  # noqa: E402
from ragfailbench.rl.rewards import Sample, deterministic_reasons  # noqa: E402

P2 = HERE / "data" / "p2"
OUT = HERE / "reports" / "rl_p1"
JUDGE_ORDER_P2 = ["deepseek", "gpt-oss"]


def jsonl(p: Path):
    with p.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def latest(prefix: str) -> Path:
    return sorted(p for p in (P2 / "runs").glob(prefix + "*") if (p / "summary.json").exists())[-1]


def judge_call_costs(units: list[dict]) -> dict[str, dict[str, float]]:
    """Mean $ per judge call by task and judge model (verification calls, evaluator excluded)."""
    acc: dict[tuple, list[float]] = defaultdict(list)
    for u in units:
        for c in u["calls"]:
            if c["role"] == "verify" and c["model"] in JUDGE_ORDER_P2 and c.get("usd") is not None:
                acc[(u["task"], c["model"])].append(c["usd"])
    out: dict[str, dict[str, float]] = defaultdict(dict)
    for (task, m), xs in acc.items():
        out[task][m] = statistics.mean(xs)
    return out


def analyse_p2(units: list[dict]) -> dict:
    res: dict = {"source_run": latest("p2_screen_").name, "units": len(units)}
    cost = judge_call_costs(units)
    res["mean_usd_per_judge_call"] = {t: {m: round(v, 6) for m, v in d.items()} for t, d in cost.items()}
    # A. deterministic pre-filter
    det = defaultdict(lambda: [0, 0])
    for u in units:
        det[u["task"]][0] += 1
        det[u["task"]][1] += bool(u.get("det_pass"))
    res["A_deterministic_prefilter"] = {
        t: {"units": n, "reach_judges": k, "share_filtered": round(1 - k / n, 3),
            "judge_cost_avoided_usd": round((n - k) * sum(cost[t].values()), 4)} for t, (n, k) in det.items()}
    # B. cascade with short-circuit, using the recorded first verdicts
    casc = {}
    for t in det:
        judged = [u for u in units if u["task"] == t and u.get("judges")]
        if not judged:
            continue
        full = len(judged) * sum(cost[t].values())
        for first in JUDGE_ORDER_P2:
            second = [m for m in JUDGE_ORDER_P2 if m != first][0]
            c = 0.0
            same = 0
            for u in judged:
                v = {x["judge"]: x for x in u["judges"]["verdicts"]}
                c += cost[t][first]
                first_pass = v[first]["ok"] and v[first]["passed"]
                if first_pass:
                    c += cost[t][second]
                cascade_pass = first_pass and v[second]["ok"] and v[second]["passed"]
                same += cascade_pass == u["judges"]["passed"]
            casc.setdefault(t, {})[f"{first}_first"] = {"cost_usd": round(c, 4), "saving_vs_both": round(1 - c / full, 3),
                                                        "decision_identical": same == len(judged)}
        casc[t]["both_cost_usd"] = round(full, 4)
    res["B_cascade"] = casc
    # C. duplicate verification requests (cache hits): identical (task, input, output)
    seen = Counter()
    for u in units:
        if u.get("judges"):
            seen[(u["task"], u["input_id"], json.dumps(u.get("output"), sort_keys=True))] += 1
    reqs = sum(seen.values())
    res["C_cache"] = {"verification_requests": reqs, "exact_duplicates": reqs - len(seen),
                      "share": round((reqs - len(seen)) / max(1, reqs), 3),
                      "by_task": {t: sum(n - 1 for (tt, _, _), n in seen.items() if tt == t) for t in det}}
    # D. judge disagreement
    dis = {}
    for t in det:
        judged = [u for u in units if u["task"] == t and u.get("judges")]
        d = sum(1 for u in judged if not u["judges"]["unanimous"])
        dis[t] = {"judged": len(judged), "disagreements": d, "rate": round(d / max(1, len(judged)), 3)}
    res["D_judge_disagreement"] = dis
    return res


def calibration_notes() -> dict:
    p = HERE / "reports" / "p2" / "p2_summary.json"
    if not p.exists():
        return {}
    c = json.loads(p.read_text()).get("calibration", {})
    cq = c.get("clean_qa", {})
    return {"clean_qa_judge_judge_kappa": cq.get("judge_judge_kappa"),
            "human_invalid_items_passed_by_both_judges": (cq.get("both_on_human_labelled_only") or {}).get("fp"),
            "human_invalid_items_total": ((cq.get("both_on_human_labelled_only") or {}).get("fp", 0)
                                          + (cq.get("both_on_human_labelled_only") or {}).get("tn", 0)),
            "note": "high inter-judge agreement coexisted with missing 5 of 7 human-flagged problems: "
                    "agreement is not evidence of correctness"}


def nli_and_dense(units: list[dict], seeds: dict) -> dict:
    from sentence_transformers import CrossEncoder

    from ragfailbench.rl.retrieval import sentence_transformers_encoder

    out: dict = {}
    nli = CrossEncoder("cross-encoder/nli-deberta-v3-small", device="cpu")
    labels = ["contradiction", "entailment", "neutral"]       # model card label order
    ent_idx = labels.index("entailment")
    rows = []
    for u in units:
        if u["task"] in ("semantic_hard_negative", "partial_evidence") and u.get("judges") and u.get("output"):
            s = seeds[u["input_id"]]["seed"]
            rows.append((u, u["output"], f"{s['question']} The answer is {s['gold_answer']}."))
    import numpy as np
    logits = nli.predict([(p, h) for _, p, h in rows], batch_size=16, show_progress_bar=False)
    probs = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
    ent = probs[:, ent_idx]
    judge_pass = np.array([u["judges"]["passed"] for u, _, _ in rows])
    th = {}
    for tau in (0.5, 0.7, 0.9, 0.97):
        rej = ent >= tau
        th[str(tau)] = {"prefilter_rejects": int(rej.sum()),
                        "of_which_judges_also_reject": int((rej & ~judge_pass).sum()),
                        "false_rejects_vs_judges": int((rej & judge_pass).sum()),
                        "judge_calls_saved_share": round(float(rej.mean()), 3)}
    out["E_nli_prefilter"] = {"model": "cross-encoder/nli-deberta-v3-small (CPU)", "units": len(rows),
                              "judge_reject_rate": round(float((~judge_pass).mean()), 3), "thresholds": th}
    enc = sentence_transformers_encoder("intfloat/e5-small-v2", device="cpu")
    out["dense"] = DenseScorer(enc, query_prefix="query: ", doc_prefix="passage: ")
    return out


def retrieval_effect(units: list[dict], seeds: dict, dense=None) -> dict:
    pool_all = [x["passage"] for x in seeds.values()]
    eff = []
    for u in units:
        if u["task"] == "semantic_hard_negative" and u.get("valid"):
            s = seeds[u["input_id"]]
            pool = [p for p in pool_all if p != s["passage"]]
            eff.append(distractor_effect(s["seed"]["question"], u["output"], s["passage"], pool, dense=dense))
    if not eff:
        return {}
    res = {"valid_semantic_hard_negatives": len(eff),
           "bm25_distractor_outranks_gold": round(sum(e["bm25_win"] for e in eff) / len(eff), 3),
           "bm25_distractor_rank_median": statistics.median(e["bm25_distractor_rank"] for e in eff)}
    if dense is not None:
        res["dense_distractor_outranks_gold"] = round(sum(e["dense_win"] for e in eff) / len(eff), 3)
        res["dense_distractor_rank_median"] = statistics.median(e["dense_distractor_rank"] for e in eff)
    return res


SEMANTIC_LEAKS = [
    # deterministic checks cannot see these leaks; they need the judges (tested live in RL-P2)
    ("partial_evidence", "She later won the Nobel Prize in Chemistry eight years after her physics prize, for the "
                         "discovery of the elements polonium and radium."),
    ("partial_evidence", "She later won the Nobel Prize in Chemistry in the year the Kingdom of Portugal's republic "
                         "was one year old, for the discovery of polonium and radium."),
    ("semantic_hard_negative", "Marie Curie's second Nobel Prize, in chemistry, came in the year before 1912, after "
                               "she isolated radium; she continued to direct her laboratory in Paris and lectured at "
                               "the Sorbonne for many years, training a generation of scientists in radioactivity "
                               "research and its medical applications across Europe."),
]


def semantic_leak_cases() -> dict:
    src = ("Marie Curie was a Polish and naturalised-French physicist and chemist who conducted pioneering research "
           "on radioactivity. In 1903 she shared the Nobel Prize in Physics with Pierre Curie and Henri Becquerel. "
           "She later won the Nobel Prize in Chemistry in 1911 for the discovery of the elements polonium and radium.")
    q = "In which year did Marie Curie win the Nobel Prize in Chemistry?"
    out = []
    for op, text in SEMANTIC_LEAKS:
        passage = src.replace("She later won the Nobel Prize in Chemistry in 1911 for the discovery of the elements "
                              "polonium and radium.", text) if op == "partial_evidence" else text
        r = deterministic_reasons(Sample(op, src, q, "1911", ""), {"passage": passage})
        out.append({"operator": op, "deterministic_reasons": r, "caught_deterministically": bool(r)})
    (HERE / "data" / "rl").mkdir(parents=True, exist_ok=True)
    (HERE / "data" / "rl" / "adversarial_semantic_leaks.json").write_text(json.dumps(
        [{"operator": op, "source": src, "question": q, "gold_answer": "1911", "text": t} for op, t in SEMANTIC_LEAKS],
        indent=1) + "\n")
    return {"cases": out, "missed_by_deterministic": sum(not c["caught_deterministically"] for c in out)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--local-models", action="store_true")
    a = ap.parse_args()
    units = list(jsonl(latest("p2_screen_") / "units.jsonl"))
    seeds = {x["input_id"]: x for x in jsonl(P2 / "screen_seeds.jsonl")}
    res = analyse_p2(units)
    res["D_calibration"] = calibration_notes()
    dense = None
    if a.local_models:
        extra = nli_and_dense(units, seeds)
        dense = extra.pop("dense")
        res.update(extra)
    res["F_retrieval_effect"] = retrieval_effect(units, seeds, dense)
    res["G_semantic_leaks"] = semantic_leak_cases()
    OUT.mkdir(parents=True, exist_ok=True)
    name = "reliability_local_models.json" if a.local_models else "reliability.json"
    (OUT / name).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
