"""B01: optimise the policy prompts of the base model (GEPA-style loop in prompt_opt.py). AWS GPU.

    python -m training.run_prompt_opt --config configs/rl/rl_p3a_7b.yaml --rollouts-per-operator 330 \
        --out runs/rl_p3a_b01/b01_prompt_set.json

Policy: the frozen base model (same checkpoint as GRPO) on vLLM, temperature 0.7 (evaluation
decoding). Score: the TRAINING reward (training judges, retrievers, evaluator); held-out
evaluation models never enter optimisation. Reflection LM: kimi-k2.5 (Moonshot; a family used by no
judge, evaluator or generator). Training rows: train split. Final candidate selection: the fixed
dev_select checkpoint subset (30 per operator). Every rollout is counted.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

TASKS = {
    "semantic_hard_negative": "write an on-topic passage that a retriever would return for the question but that "
                              "does not answer it (valid, realistic RAG distractor)",
    "partial_evidence": "rewrite a passage so it keeps everything except the information that answers the question",
    "conflict_evidence": "rewrite a passage so it consistently states a different, plausible answer",
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--rollouts-per-operator", type=int, default=330)
    ap.add_argument("--reflection-model", default="kimi-k2.5")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    from vllm import LLM, SamplingParams

    from ragfailbench.config import LLMConfig
    from ragfailbench.generation.llm_client import LLMClient
    from ragfailbench.rl.rewards import Sample
    from training.grpo_train import build_reward, load_config
    from training.policy_prompts import B00, OPERATORS
    from training.prompt_opt import optimise

    cfg = load_config(a.config)
    out_dir = Path(a.out).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg["io"]["output_dir"] = str(out_dir)
    train = [json.loads(l) for l in Path("data/rl/train_inputs.jsonl").read_text().splitlines() if l.strip()]
    dev = [json.loads(l) for l in Path("data/rl/dev_select_ckpt_subset.jsonl").read_text().splitlines() if l.strip()]
    pool = sorted({r["passage"] for r in train})
    reward, guard = build_reward(cfg, pool=pool, ledger_path=out_dir / "cost_ledger.jsonl")
    llm = LLM(model=cfg["model"]["name"], revision=cfg["model"]["revision"], seed=cfg.get("seed", 2026),
              gpu_memory_utilization=0.85, max_model_len=2048)
    sp = SamplingParams(n=1, temperature=0.7, top_p=0.95, max_tokens=384, seed=cfg.get("seed", 2026))
    refl = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_region="us-east-1", max_retries=5))
    refl.budget_guard = guard

    def policy(msgs):
        return [o.outputs[0].text for o in llm.chat(msgs, sp, use_tqdm=False)]

    def score(op, rows, completions):
        samples = [Sample(op, r["passage"], r["question"], r["gold_answer"], r.get("supporting_sentence", ""))
                   for r in rows]
        return [(rw, reasons) for rw, reasons, _ in reward.score_batch(samples, completions)]

    def reflect(text):
        try:
            return refl.complete(text, max_tokens=1500, temperature=0.7, model=a.reflection_model).strip()
        except Exception as exc:  # noqa: BLE001
            print("reflection failed:", type(exc).__name__, exc, flush=True)
            return ""

    result, log = {}, []
    for op in OPERATORS:
        t0 = time.time()
        res = optimise(op, TASKS[op], B00[op]["template"], B00[op]["system"], train,
                       [r for r in dev if r["operator"] == op], policy=policy, reflect=reflect, score=score,
                       max_rollouts=a.rollouts_per_operator, minibatch=8,
                       log=lambda d, op=op: log.append({"operator": op, **d}))
        result[op] = {"system": B00[op]["system"], "template": res.best_template}
        log.append({"operator": op, "final": True, "best_dev_score": res.best_dev_score,
                    "seed_dev_score": res.dev_scores[0], "candidates": len(res.candidates),
                    "optimisation_rollouts": res.optimisation_rollouts,
                    "dev_selection_rollouts": res.dev_selection_rollouts, "minutes": round((time.time() - t0) / 60, 1),
                    "chose_seed_prompt": res.best_template == B00[op]["template"]})
        print(json.dumps(log[-1]), flush=True)
    Path(a.out).write_text(json.dumps(result, indent=1))
    (out_dir / "b01_log.jsonl").write_text("".join(json.dumps(x) + "\n" for x in log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
