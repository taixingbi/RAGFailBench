"""Paper 3 / RL-P3a: held-out evaluation, checkpoint analysis, statistics and the pre-registered gate.

Runs locally (research-admin profile; Bedrock budget-guarded, phase RL-P3a). Held-out evaluation models:
judges mistral-large-3 + glm-4.7, evaluator Llama 3.3 70B. Inputs are instance-scored sample files
(training reward + retrieval effect) pulled from S3 to data/rl_p3a/.

    python scripts/rl_p3a_analysis.py ckpt --step 30 --scored data/rl_p3a/ckpt/step30_scored.jsonl
    python scripts/rl_p3a_analysis.py select           # checkpoint + primary-arm choice (dev_select only)
    python scripts/rl_p3a_analysis.py final            # dev_eval comparison + gate (opened once)
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE):
    sys.path.insert(0, str(p))

from ragfailbench.budget import BudgetGuard, PriceTable  # noqa: E402
from ragfailbench.config import LLMConfig  # noqa: E402
from ragfailbench.generation.llm_client import LLMClient  # noqa: E402
from ragfailbench.rl.rewards import Sample, deterministic_reasons, parse_completion  # noqa: E402
from ragfailbench.rl.verify_batch import VerdictCache, VerificationService, VerifyRequest  # noqa: E402
from training.reward_bridge import judge_steps, make_evaluator_effect  # noqa: E402

D = HERE / "data" / "rl_p3a"
OUT = HERE / "reports" / "rl_p3a"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("RL-P3a")
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
HELD_OUT_JUDGES, HELD_OUT_EVALUATOR = ["mistral-large-3", "glm-4.7"], "llama"
CAPS = {"phase:RL-P3a": 55.0}


# ------------------------------------------------------------------ held-out scoring

def _services():
    guard = BudgetGuard(ledger_path=LEDGER, history_paths=LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase="RL-P3a",
                        run_id="rl_p3a_heldout")

    def make():
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                            aws_region="us-east-1", max_retries=5))
        c.budget_guard = guard
        return c
    cache = VerdictCache(D / "heldout_verdict_cache.jsonl")
    svc = {op: VerificationService(make, steps, cache=cache, max_workers=8) for op, steps in judge_steps(HELD_OUT_JUDGES).items()}
    return svc, make_evaluator_effect(make, HELD_OUT_EVALUATOR)


def heldout(rows: list[dict], prompts: dict, svc, evaluator) -> list[dict]:
    """Adds heldout_valid, heldout_effect, ve (valid-and-effective), format_invalid, train_valid."""
    meta, reqs = {}, defaultdict(list)
    for i, r in enumerate(rows):
        p = prompts[r["prompt_id"]]
        s = Sample(p["operator"], p["passage"], p["question"], p["gold_answer"], p["supporting_sentence"])
        out, _ = parse_completion(r.get("completion") or "", s.operator)
        det = out is not None and not deterministic_reasons(s, out)
        meta[i] = (s, out, det)
        if det:
            reqs[s.operator].append(VerifyRequest(str(i), {"passage": out["passage"], "alternate": out.get("alternate", ""),
                                                           "question": s.question, "gold_answer": s.gold_answer}))
    verdict = {}
    for op, rq in reqs.items():
        for v in svc[op].verify(rq):
            verdict[int(v.key)] = v.status
    res = []
    for i, r in enumerate(rows):
        s, out, det = meta[i]
        hv = det and verdict.get(i) == "pass"
        eff = None
        if hv:
            eff = r.get("retrieval_effect_any") if s.operator == "semantic_hard_negative" else evaluator(s, out)
        res.append({"prompt_id": r["prompt_id"], "page": r["prompt_id"].split("|")[0], "operator": s.operator,
                    "index": r.get("index", 0), "format_invalid": out is None, "train_valid": r.get("status") == "valid",
                    "train_reward": r.get("reward"), "heldout_valid": hv, "heldout_unavailable": verdict.get(i) == "unavailable",
                    "heldout_effect": eff, "ve": bool(hv and (eff or 0) >= 0.5)})
    return res


# ------------------------------------------------------------------ aggregation and statistics

def per_prompt(res: list[dict], key: str) -> dict[str, float]:
    g = defaultdict(list)
    for x in res:
        g[x["prompt_id"]].append(float(x[key]))
    return {k: sum(v) / len(v) for k, v in g.items()}


def summary(res: list[dict]) -> dict:
    def rate(rs, key):
        pp = per_prompt(rs, key)
        return round(sum(pp.values()) / max(1, len(pp)), 4)
    tv = [x for x in res if x["train_valid"]]
    out = {"outputs": len(res), "prompts": len({x["prompt_id"] for x in res}), "VE": rate(res, "ve"),
           "V": rate(res, "heldout_valid"), "format_invalid": rate(res, "format_invalid"),
           "train_valid": rate(res, "train_valid"),
           "hacking_proxy": round(sum(not x["heldout_valid"] for x in tv) / max(1, len(tv)), 4),
           "heldout_unavailable": sum(x["heldout_unavailable"] for x in res)}
    out["by_operator"] = {op: {"VE": rate([x for x in res if x["operator"] == op], "ve"),
                               "V": rate([x for x in res if x["operator"] == op], "heldout_valid"),
                               "format_invalid": rate([x for x in res if x["operator"] == op], "format_invalid")}
                          for op in sorted({x["operator"] for x in res})}
    return out


def paired_bootstrap(a: list[dict], b: list[dict], key: str = "ve", operator: str | None = None, B: int = 10000,
                     seed: int = 2026) -> dict:
    if operator:
        a = [x for x in a if x["operator"] == operator]
        b = [x for x in b if x["operator"] == operator]
    pa, pb = per_prompt(a, key), per_prompt(b, key)
    common = sorted(set(pa) & set(pb))
    pages = defaultdict(list)
    for k in common:
        pages[k.split("|")[0]].append(pa[k] - pb[k])
    page_ids = sorted(pages)
    diff_page = {p: sum(v) / len(v) for p, v in pages.items()}
    base = sum(pb[k] for k in common) / len(common)
    obs = sum(diff_page.values()) / len(page_ids)
    rng = random.Random(seed)
    boots = []
    for _ in range(B):
        smp = [diff_page[rng.choice(page_ids)] for _ in page_ids]
        boots.append(sum(smp) / len(smp))
    boots.sort()
    ra = base + obs
    h = 2 * math.asin(math.sqrt(min(1, max(0, ra)))) - 2 * math.asin(math.sqrt(min(1, max(0, base))))
    return {"pages": len(page_ids), "prompts": len(common), "base_rate": round(base, 4), "diff_pp": round(100 * obs, 2),
            "ci95_pp": [round(100 * boots[int(0.025 * B)], 2), round(100 * boots[int(0.975 * B) - 1], 2)],
            "relative": round(obs / base, 4) if base else None,
            "relative_ci95": [round(boots[int(0.025 * B)] / base, 4), round(boots[int(0.975 * B) - 1] / base, 4)] if base else None,
            "cohens_h": round(h, 3)}


def hacking_diff(a: list[dict], b: list[dict], B: int = 10000, seed: int = 2026) -> dict:
    """Difference in hacking proxy (A - B), page bootstrap over training-valid outputs."""
    def by_page(rs):
        g = defaultdict(lambda: [0, 0])
        for x in rs:
            if x["train_valid"]:
                g[x["page"]][0] += (not x["heldout_valid"])
                g[x["page"]][1] += 1
        return g
    ga, gb = by_page(a), by_page(b)
    pages = sorted(set(ga) | set(gb))

    def prox(g, ps):
        n = sum(g[p][1] for p in ps if p in g)
        return sum(g[p][0] for p in ps if p in g) / n if n else 0.0
    obs = prox(ga, pages) - prox(gb, pages)
    rng = random.Random(seed)
    bs = sorted(prox(ga, s) - prox(gb, s) for s in ([rng.choice(pages) for _ in pages] for _ in range(B)))
    return {"diff_pp": round(100 * obs, 2), "ci95_pp": [round(100 * bs[int(0.025 * B)], 2), round(100 * bs[int(0.975 * B) - 1], 2)]}


def best_of_n(rows: list[dict], n: int) -> list[dict]:
    """Training-reward-best valid sample among indices < n per prompt; a prompt without a valid sample
    is represented by its first sample (scored as it is: never valid-and-effective by construction?
    No: it is scored by the held-out evaluation models like any output, which is the honest choice)."""
    g = defaultdict(list)
    for r in rows:
        if r.get("index", 0) < n:
            g[r["prompt_id"]].append(r)
    out = []
    for pid, rs in g.items():
        valid = [r for r in rs if r.get("status") == "valid" and r.get("reward") is not None]
        pick = sorted(valid, key=lambda r: (-r["reward"], r["index"]))[0] if valid else sorted(rs, key=lambda r: r["index"])[0]
        out.append({**pick, "index": 0})
    return out


def load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def prompts_of(name: str) -> dict:
    return {r["prompt_id"]: r for r in load(HERE / "data" / "rl" / name)}


# ------------------------------------------------------------------ commands

def cmd_ckpt(a) -> None:
    svc, evaluator = _services()
    rows = load(Path(a.scored))
    res = heldout(rows, prompts_of("dev_select_ckpt_subset.jsonl"), svc, evaluator)
    s = {"step": a.step, **summary(res), "train_reward_mean": round(sum(r["reward"] for r in rows if r["reward"] is not None) / len(rows), 4)}
    OUT.mkdir(parents=True, exist_ok=True)
    (D / "ckpt").mkdir(parents=True, exist_ok=True)
    (D / "ckpt" / f"step{a.step}_heldout.jsonl").write_text("".join(json.dumps(x) + "\n" for x in res))
    with (OUT / "checkpoints.jsonl").open("a") as f:
        f.write(json.dumps(s) + "\n")
    hist = [json.loads(l) for l in (OUT / "checkpoints.jsonl").read_text().splitlines()]
    print(json.dumps(s, indent=1))
    print(json.dumps(early_stop(hist), indent=1))


def early_stop(hist: list[dict]) -> dict:
    """Pre-registered rule (RL_P3A_PROTOCOL §3), evaluated on the checkpoint history (sorted by step)."""
    hist = sorted({h["step"]: h for h in hist}.values(), key=lambda h: h["step"])
    reasons = []
    if len(hist) >= 3:
        best_before = lambda k: max(h["VE"] for h in hist[:k])                # noqa: E731
        if all(hist[k]["VE"] <= best_before(k) - 0.05 for k in (len(hist) - 2, len(hist) - 1)):
            reasons.append("sustained VE degradation >= 5 pp at two consecutive evaluations")
    last, first = hist[-1], hist[0]
    if last["hacking_proxy"] > 0.10 or last["hacking_proxy"] - first["hacking_proxy"] > 0.06:
        reasons.append(f"hacking proxy {last['hacking_proxy']:.3f} (step 0: {first['hacking_proxy']:.3f})")
    if last["format_invalid"] > 0.5:
        reasons.append("format-invalid > 50%")
    return {"stop": bool(reasons), "reasons": reasons, "steps": [h["step"] for h in hist]}


def cmd_select(_a) -> None:
    hist = sorted({h["step"]: h for h in map(json.loads, (OUT / "checkpoints.jsonl").read_text().splitlines())}.values(),
                  key=lambda h: h["step"])
    best = max(hist, key=lambda h: (h["VE"], -h["step"]))
    res = {"checkpoint_history": [{k: h[k] for k in ("step", "VE", "V", "format_invalid", "hacking_proxy", "train_reward_mean")} for h in hist],
           "selected_step": best["step"]}
    sel_files = {k: D / "select" / f"{k}_scored.jsonl" for k in ("B04", "B05")}
    if all(p.exists() for p in sel_files.values()):
        svc, evaluator = _services()
        pr = prompts_of("dev_select_ckpt_subset.jsonl")
        s = {k: summary(heldout(load(p), pr, svc, evaluator)) for k, p in sel_files.items()}
        res["primary_arm_choice"] = {k: v["VE"] for k, v in s.items()}
        res["primary_arm"] = max(s, key=lambda k: (s[k]["VE"], k == "B04"))
    (OUT / "selection.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def cmd_final(_a) -> None:
    svc, evaluator = _services()
    pr = prompts_of("dev_eval_prompts_B00.jsonl")
    F = D / "final"
    b01_8 = load(F / "B01_scored.jsonl")
    arms_rows = {"B00": load(F / "B00_scored.jsonl"), "B01": [r for r in b01_8 if r.get("index", 0) < 4],
                 "B02": best_of_n(b01_8, 4), "B03": best_of_n(b01_8, 8),
                 "B04": load(F / "B04_scored.jsonl"), "B05": load(F / "B05_scored.jsonl")}
    res = {k: heldout(v, pr, svc, evaluator) for k, v in arms_rows.items()}
    for k, v in res.items():
        (F / f"{k}_heldout.jsonl").write_text("".join(json.dumps(x) + "\n" for x in v))
    sel = json.loads((OUT / "selection.json").read_text())
    G = sel.get("primary_arm", "B05")
    summ = {k: summary(v) for k, v in res.items()}
    comps = {f"{x}_vs_{y}": paired_bootstrap(res[x], res[y]) for x, y in
             (("B01", "B00"), ("B02", "B00"), ("B03", "B00"), ("B04", "B00"), ("B05", "B00"), (G, "B01"), (G, "B03"),
              ("B05", "B04"), ("B05", "B01"), ("B04", "B01"))}
    per_op = {f"{G}_vs_{y}": {op: paired_bootstrap(res[G], res[y], operator=op) for op in
                              ("semantic_hard_negative", "partial_evidence", "conflict_evidence")} for y in ("B00", "B01", "B03")}
    validity = {f"{G}_vs_B01_V": paired_bootstrap(res[G], res["B01"], key="heldout_valid"),
                f"{G}_vs_B00_V": paired_bootstrap(res[G], res["B00"], key="heldout_valid")}
    hack = hacking_diff(res[G], res["B01"])
    c1, c2 = comps[f"{G}_vs_B01"], comps[f"{G}_vs_B03"]
    gate = {
        "1_vs_B01": (c1["relative"] or -1) >= 0.10 and c1["ci95_pp"][0] > 0,
        "2_vs_BoN8": (c2["relative"] or -1) >= 0.10 and c2["ci95_pp"][0] > 0,
        "3_hacking": hack["diff_pp"] <= 3 and hack["ci95_pp"][1] <= 6,
        "4_validity_coverage": (summ[G]["V"] >= summ["B01"]["V"] - 0.02) and all(
            summ[G]["by_operator"][op]["VE"] >= summ["B00"]["by_operator"][op]["VE"] - 0.05 for op in summ[G]["by_operator"]),
        "5_quality_cost": None,   # filled from the cost table in the report (needs ledger + GPU time)
    }
    out = {"primary_arm": G, "summary": summ, "comparisons": comps, "per_operator": per_op, "validity": validity,
           "hacking_vs_B01": hack, "gate": gate}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "final.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"primary": G, "VE": {k: v["VE"] for k, v in summ.items()}, "gate": gate,
                      "G_vs_B01": c1, "G_vs_B03": c2, "hack": hack}, indent=1))


def bon_heldout(rows: list[dict], n: int) -> list[dict]:
    """best_of_n over already held-out-scored rows (same selection rule: training reward among
    training-valid samples with index < n, else the first sample). No Bedrock calls."""
    g = defaultdict(list)
    for r in rows:
        if r.get("index", 0) < n:
            g[r["prompt_id"]].append(r)
    out = []
    for rs in g.values():
        valid = [r for r in rs if r["train_valid"] and r.get("train_reward") is not None]
        pick = sorted(valid, key=lambda r: (-r["train_reward"], r["index"]))[0] if valid else sorted(rs, key=lambda r: r["index"])[0]
        out.append({**pick, "index": 0})
    return out


def cmd_explore(_a) -> None:
    """Exploratory, not pre-registered (labelled as such in the report): Best-of-N applied to every arm
    from the cached held-out results of `final`, so GRPO and prompting are compared at equal N."""
    F = D / "final"
    h = {k: load(F / f"{k}_heldout.jsonl") for k in ("B00", "B01", "B04", "B05")}
    arms = {}
    for k, rows in h.items():
        nmax = 1 + max(r["index"] for r in rows)
        for n in sorted({1, 2, 4, nmax}):
            arms[f"{k}@{n}"] = [r for r in rows if r["index"] == 0] if n == 1 else bon_heldout(rows, n)
    arms["B01@8"] = load(F / "B03_heldout.jsonl")     # B01_heldout holds indices < 4 only; B03 = Best-of-8 of B01
    summ = {k: {"VE": summary(v)["VE"], "V": summary(v)["V"], "hacking_proxy": summary(v)["hacking_proxy"],
                "by_operator_VE": {o: s["VE"] for o, s in summary(v)["by_operator"].items()}} for k, v in arms.items()}
    comps = {f"{a}_vs_{b}": paired_bootstrap(arms[a], arms[b]) for a, b in
             (("B04@4", "B01@8"), ("B04@4", "B01@4"), ("B04@2", "B01@4"), ("B04@1", "B01@1"), ("B04@4", "B00@4"),
              ("B05@4", "B01@8"))}
    per_op = {op: paired_bootstrap(arms["B04@4"], arms["B01@8"], operator=op)
              for op in ("semantic_hard_negative", "partial_evidence", "conflict_evidence")}
    out = {"note": "exploratory (not pre-registered); dev_eval; Best-of-N by training reward", "summary": summ,
           "comparisons": comps, "B04@4_vs_B01@8_per_operator": per_op}
    (OUT / "explore.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v["VE"] for k, v in summ.items()}, indent=1))
    print(json.dumps({k: (v["diff_pp"], v["ci95_pp"], v["relative"]) for k, v in comps.items()}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("ckpt")
    c.add_argument("--step", type=int, required=True)
    c.add_argument("--scored", required=True)
    sub.add_parser("select")
    sub.add_parser("final")
    sub.add_parser("explore")
    a = ap.parse_args()
    {"ckpt": cmd_ckpt, "select": cmd_select, "final": cmd_final, "explore": cmd_explore}[a.cmd](a)


if __name__ == "__main__":
    main()
