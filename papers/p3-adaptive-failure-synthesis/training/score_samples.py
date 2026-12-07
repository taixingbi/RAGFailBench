"""Score generated samples with the TRAINING reward (same pipeline as GRPO). Runs on the instance.

    python -m training.score_samples --config configs/rl/pilot_7b.yaml --prompts data/rl/dev_subset.jsonl \
        --samples runs/eval/base.jsonl --out runs/eval/base_scored.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    by_op: dict[str, list[dict]] = {}
    for r in rows:
        by_op.setdefault(r["operator"], []).append(r)

    def stats(rs):
        rew = [r["reward"] for r in rs if r["reward"] is not None]
        valid = [r for r in rs if r["status"] == "valid"]
        eff = [r["components"].get("effect", 0.0) for r in valid]
        return {"n": len(rs), "status": dict(Counter(r["status"] for r in rs)),
                "valid_rate": round(len(valid) / max(1, len(rs)), 3),
                "mean_reward": round(sum(rew) / max(1, len(rew)), 4),
                "mean_effect_valid": round(sum(eff) / max(1, len(eff)), 3) if eff else None}
    return {"all": stats(rows), "by_operator": {k: stats(v) for k, v in sorted(by_op.items())}, "n": n}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--run-id", help="ledger run id (default: the config's)")
    a = ap.parse_args(argv)
    from training.grpo_train import build_reward, load_config

    cfg = load_config(a.config)
    if a.run_id:
        cfg["run_id"] = a.run_id
    # scoring may run next to training: keep its dense retriever off the GPU (RL-P3a, D062)
    cfg["reward"]["dense_device"] = "cpu"
    prompts = {r["prompt_id"]: r for r in map(json.loads, Path(a.prompts).read_text().splitlines()) if r}
    samples = [json.loads(l) for l in Path(a.samples).read_text().splitlines() if l.strip()]
    out_dir = Path(a.out).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg["io"]["output_dir"] = str(out_dir)
    pool = sorted({r["passage"] for r in prompts.values()})
    reward, _ = build_reward(cfg, pool=pool, ledger_path=out_dir / "cost_ledger.jsonl")
    rows, batch_seconds = [], []
    import time
    for i in range(0, len(samples), 64):
        tb = time.time()
        batch = samples[i:i + 64]
        pr = [prompts[s["prompt_id"]] for s in batch]
        before = Path(out_dir / "rollouts.jsonl").read_text().count("\n") if (out_dir / "rollouts.jsonl").exists() else 0
        rewards = reward(prompts=None, completions=[s["completion"] for s in batch],
                         operator=[p["operator"] for p in pr], passage=[p["passage"] for p in pr],
                         question=[p["question"] for p in pr], gold_answer=[p["gold_answer"] for p in pr],
                         supporting_sentence=[p["supporting_sentence"] for p in pr],
                         prompt_id=[s["prompt_id"] for s in batch])
        recs = Path(out_dir / "rollouts.jsonl").read_text().splitlines()[before:]
        from ragfailbench.rl.rewards import Sample, deterministic_reasons, parse_completion
        for s, r, rec, p in zip(batch, rewards, recs, pr):
            rec = json.loads(rec)
            # retrieval effect for every deterministically valid semantic hard negative (no Bedrock), so
            # held-out validity can be combined with an effect that does not depend on the training judges
            eff_any = None
            if p["operator"] == "semantic_hard_negative":
                smp = Sample(p["operator"], p["passage"], p["question"], p["gold_answer"], p["supporting_sentence"])
                out, _ = parse_completion(s["completion"], smp.operator)
                if out is not None and not deterministic_reasons(smp, out):
                    eff_any = reward.effect(smp, out)
            rows.append({**s, "reward": r, "status": rec["status"], "reasons": rec["reasons"],
                         "components": rec["components"], "verification": rec["verification"],
                         "retrieval_effect_any": eff_any})
        batch_seconds.append(round(time.time() - tb, 2))
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    summary = summarise(rows)
    summary["timing"] = {"batch_size": 64, "batch_seconds": batch_seconds, "total_seconds": round(sum(batch_seconds), 2)}
    Path(a.out).with_suffix(".summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
