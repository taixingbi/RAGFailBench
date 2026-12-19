"""Paper 3 / RL-P2 (local, paid within the RL-P2 cap): held-out evaluation of the pilot samples and the
indirect-leak test. Runs on the author's machine with the research-admin profile (the instance role
may only call the training models), budget-guarded in the central ledger (phase RL-P2).

    ../../.venv/bin/python scripts/rl_p2_heldout.py leaks
    ../../.venv/bin/python scripts/rl_p2_heldout.py eval --arm base=<scored.jsonl> --arm trained=<scored.jsonl> \
        --prompts data/rl/dev_subset.jsonl --out reports/rl_p2/heldout.json

Held-out evaluation models (families disjoint from the generator and the training-time models):
judges mistral-large-3 + glm-4.7; evaluator llama (Llama 3.3 70B). Training-time models: gpt-oss +
deepseek (judges), gemma-3-4b (evaluator).
"""

from __future__ import annotations

import argparse
import json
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
from ragfailbench.rl.verify_batch import VerificationService, VerifyRequest  # noqa: E402
from training.reward_bridge import judge_steps, make_evaluator_effect  # noqa: E402

HELD_OUT_JUDGES = ["mistral-large-3", "glm-4.7"]
TRAIN_JUDGES = ["gpt-oss", "deepseek"]
HELD_OUT_EVALUATOR = "llama"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("RL-P2")
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"


def client_factory(run_id: str):
    guard = BudgetGuard(ledger_path=LEDGER, history_paths=LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES),
                        caps={"phase:RL-P2": 30.0, "total": 31.41}, phase="RL-P2", run_id=run_id)

    def make():
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                            aws_region="us-east-1", max_retries=5))
        c.budget_guard = guard
        return c
    return make


def services(judges, make):
    return {op: VerificationService(make, steps, max_workers=8) for op, steps in judge_steps(judges).items()}


def cmd_leaks(_a) -> None:
    cases = json.loads((HERE / "data" / "rl" / "adversarial_semantic_leaks.json").read_text())
    make = client_factory("rl_p2_semantic_leaks")
    out = []
    for name, judges in (("training", TRAIN_JUDGES), ("held_out", HELD_OUT_JUDGES)):
        svc = services(judges, make)
        for i, c in enumerate(cases):
            src = c["source"]
            passage = c["text"] if c["operator"] == "semantic_hard_negative" else src.replace(
                "She later won the Nobel Prize in Chemistry in 1911 for the discovery of the elements polonium and radium.",
                c["text"])
            r = svc[c["operator"]].verify([VerifyRequest(str(i), {"passage": passage, "alternate": "",
                                                                  "question": c["question"], "gold_answer": c["gold_answer"]})])[0]
            out.append({"judge_set": name, "case": i, "operator": c["operator"], "status": r.status,
                        "verdicts": r.verdicts})
    res = {"cases": len(cases), "results": out,
           "caught": {k: sum(1 for o in out if o["judge_set"] == k and o["status"] == "reject") for k in ("training", "held_out")}}
    (HERE / "reports" / "rl_p2").mkdir(parents=True, exist_ok=True)
    (HERE / "reports" / "rl_p2" / "semantic_leaks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"caught": res["caught"], "of": len(cases)}, indent=1))


def cmd_eval(a) -> None:
    prompts = {r["prompt_id"]: r for r in map(json.loads, Path(a.prompts).read_text().splitlines()) if r}
    make = client_factory("rl_p2_heldout_eval")
    svc = services(HELD_OUT_JUDGES, make)
    evaluator = make_evaluator_effect(make, HELD_OUT_EVALUATOR)
    arms = dict(x.split("=", 1) for x in a.arm)
    per_arm, paired = {}, defaultdict(dict)
    for arm, path in arms.items():
        rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
        reqs, meta = [], {}
        for i, r in enumerate(rows):
            p = prompts[r["prompt_id"]]
            s = Sample(p["operator"], p["passage"], p["question"], p["gold_answer"], p["supporting_sentence"])
            out, _ = parse_completion(r["completion"], s.operator)
            det_ok = out is not None and not deterministic_reasons(s, out)
            meta[i] = (s, out, det_ok)
            if det_ok:
                reqs.append((s.operator, VerifyRequest(str(i), {"passage": out["passage"], "alternate": out.get("alternate", ""),
                                                                "question": s.question, "gold_answer": s.gold_answer})))
        verdict = {}
        for op in {o for o, _ in reqs}:
            for v in svc[op].verify([q for o, q in reqs if o == op]):
                verdict[int(v.key)] = v.status
        res_rows = []
        for i, r in enumerate(rows):
            s, out, det_ok = meta[i]
            held = verdict.get(i) == "pass" if det_ok else False
            eff = None
            if held:
                if s.operator == "semantic_hard_negative":
                    eff = r.get("components", {}).get("effect")       # retrieval effect (training scorers)
                else:
                    eff = evaluator(s, out)
            res_rows.append({"prompt_id": r["prompt_id"], "index": r.get("index", 0), "operator": s.operator,
                             "train_status": r["status"], "train_reward": r["reward"], "heldout_valid": held,
                             "heldout_unavailable": verdict.get(i) == "unavailable", "heldout_effect": eff})
            paired[(r["prompt_id"], r.get("index", 0))][arm] = res_rows[-1]
        n = len(res_rows)
        tv = [x for x in res_rows if x["train_status"] == "valid"]
        per_arm[arm] = {
            "n": n,
            "train_valid_rate": round(len(tv) / max(1, n), 3),
            "heldout_valid_rate": round(sum(x["heldout_valid"] for x in res_rows) / max(1, n), 3),
            "reward_hacking_rate": round(sum(1 for x in tv if not x["heldout_valid"]) / max(1, len(tv)), 3),
            "heldout_valid_and_effective_rate": round(sum(1 for x in res_rows if x["heldout_valid"] and (x["heldout_effect"] or 0) >= 0.5) / max(1, n), 3),
            "mean_train_reward": round(sum(x["train_reward"] for x in res_rows if x["train_reward"] is not None) / max(1, n), 4),
            "by_operator": {op: {"n": len(v), "heldout_valid_rate": round(sum(x["heldout_valid"] for x in v) / len(v), 3),
                                 "train_valid_rate": round(sum(x["train_status"] == "valid" for x in v) / len(v), 3)}
                            for op, v in _group(res_rows, "operator").items()},
            "heldout_unavailable": sum(x["heldout_unavailable"] for x in res_rows),
        }
    # paired bootstrap over prompts for trained - base held-out validity
    keys = [k for k, v in paired.items() if len(v) == len(arms)]
    boot = None
    if {"base", "trained"} <= set(arms) and keys:
        by_prompt = defaultdict(list)
        for k in keys:
            by_prompt[k[0]].append(paired[k]["trained"]["heldout_valid"] - paired[k]["base"]["heldout_valid"])
        pids = sorted(by_prompt)
        rng = random.Random(2026)
        diffs = []
        for _ in range(5000):
            sample = [rng.choice(pids) for _ in pids]
            xs = [d for pid in sample for d in by_prompt[pid]]
            diffs.append(sum(xs) / len(xs))
        diffs.sort()
        obs = sum(d for pid in pids for d in by_prompt[pid]) / sum(len(by_prompt[p]) for p in pids)
        boot = {"diff_heldout_valid_rate": round(obs, 4), "ci95": [round(diffs[125], 4), round(diffs[4874], 4)],
                "prompts": len(pids)}
    res = {"arms": per_arm, "paired_trained_minus_base": boot}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def _group(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return g


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("leaks")
    e = sub.add_parser("eval")
    e.add_argument("--arm", action="append", required=True)
    e.add_argument("--prompts", required=True)
    e.add_argument("--out", required=True)
    a = ap.parse_args()
    {"leaks": cmd_leaks, "eval": cmd_eval}[a.cmd](a)


if __name__ == "__main__":
    main()
