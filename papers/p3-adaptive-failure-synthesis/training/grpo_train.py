"""GRPO training of a failure-injection policy (Paper 3, B02 / B03). Runs on AWS GPU only.

    python -m training.grpo_train --config configs/rl/pilot_7b.yaml [--resume]

- **Policy:** frozen base checkpoint (pinned revision) + LoRA (PEFT); TRL ``GRPOTrainer`` with
  vLLM colocate.
- **Reward:** ``training.reward_bridge.FailureInjectionReward`` (verification on Bedrock through
  the platform's budget-guarded client; masked outages).
- **Guards** (callback, every step): GPU-hours / phase cap (``GpuHoursGuard``), masking monitor
  stop, wall-clock limit.
- **Checkpoints:** every ``save_steps``, synced to S3; ``--resume`` pulls the newest complete
  checkpoint from S3.

Heavy imports happen inside ``main`` so the config / argument logic is testable offline.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

REQUIRED = ("run_id", "phase", "model", "data", "lora", "grpo", "reward", "budget", "io")


def load_config(path: str | Path) -> dict[str, Any]:
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    validate_config(cfg)
    return cfg


def validate_config(cfg: dict[str, Any]) -> None:
    missing = [k for k in REQUIRED if k not in cfg]
    if missing:
        raise ValueError(f"config lacks {missing}")
    m, g, b = cfg["model"], cfg["grpo"], cfg["budget"]
    if not m.get("revision"):
        raise ValueError("model.revision (a pinned Hugging Face commit) is required")
    if "beta" not in g:
        raise ValueError("grpo.beta must be set explicitly (TRL's default changed across versions)")
    if g["per_device_train_batch_size"] * g.get("gradient_accumulation_steps", 1) % g["num_generations"]:
        raise ValueError("per_device_train_batch_size * gradient_accumulation_steps must be divisible by num_generations")
    if b["phase_cap_usd"] <= 0 or b["gpu_price_per_hour"] <= 0:
        raise ValueError("budget.phase_cap_usd and budget.gpu_price_per_hour must be positive")
    if cfg["reward"]["judges"] and len(set(cfg["reward"]["judges"])) != len(cfg["reward"]["judges"]):
        raise ValueError("duplicate judges")


def grpo_args(cfg: dict[str, Any]) -> dict[str, Any]:
    """Keyword arguments for ``trl.GRPOConfig`` (TRL 1.19.0 field names)."""
    g, io = cfg["grpo"], cfg["io"]
    return {
        "output_dir": io["output_dir"],
        "run_name": cfg["run_id"],
        "learning_rate": g["learning_rate"],
        "lr_scheduler_type": g.get("lr_scheduler_type", "cosine"),
        "warmup_steps": g.get("warmup_steps", 10),
        "max_steps": g["max_steps"],
        "per_device_train_batch_size": g["per_device_train_batch_size"],
        "gradient_accumulation_steps": g.get("gradient_accumulation_steps", 1),
        "num_generations": g["num_generations"],
        "max_completion_length": g["max_completion_length"],
        "temperature": g.get("temperature", 1.0),
        "top_p": g.get("top_p", 1.0),
        "beta": g["beta"],
        "epsilon": g.get("epsilon", 0.2),
        "loss_type": g.get("loss_type", "dapo"),
        "scale_rewards": g.get("scale_rewards", "group"),
        "mask_truncated_completions": g.get("mask_truncated_completions", True),
        "use_vllm": g.get("use_vllm", True),
        "vllm_mode": g.get("vllm_mode", "colocate"),
        "vllm_gpu_memory_utilization": g.get("vllm_gpu_memory_utilization", 0.40),
        # without this vLLM sizes its KV cache for the model's 32k context (RL-P3a bug, D062)
        "vllm_max_model_length": g.get("vllm_max_model_length", 2048),
        "bf16": g.get("bf16", True),
        "gradient_checkpointing": g.get("gradient_checkpointing", True),
        "save_steps": g["save_steps"],
        "save_total_limit": g.get("save_total_limit", 3),   # None keeps every checkpoint
        "logging_steps": 1,
        "log_completions": g.get("log_completions", False),
        "seed": cfg.get("seed", 2026),
        "report_to": g.get("report_to", ["tensorboard"]),
    }


def lora_kwargs(cfg: dict[str, Any]) -> dict[str, Any]:
    lo = cfg["lora"]
    return {"r": lo["r"], "lora_alpha": lo["alpha"], "lora_dropout": lo.get("dropout", 0.05),
            "target_modules": lo.get("target_modules", "all-linear"), "task_type": "CAUSAL_LM"}


def load_rows(path: str | Path, limit: int | None = None) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return rows[:limit] if limit else rows


def build_reward(cfg: dict[str, Any], *, pool: list[str], ledger_path: Path):
    """Reward object with Bedrock-backed verification guarded by the phase budget."""
    from ragfailbench.budget import BudgetGuard, PriceTable
    from ragfailbench.config import LLMConfig
    from ragfailbench.generation.llm_client import LLMClient
    from ragfailbench.rl.retrieval import DenseScorer, sentence_transformers_encoder
    from ragfailbench.rl.verify_batch import VerdictCache, VerificationService
    from training.reward_bridge import (FailureInjectionReward, FaultInjectingClient, judge_steps,
                                        make_evaluator_effect)

    r, b = cfg["reward"], cfg["budget"]
    guard = BudgetGuard(ledger_path=ledger_path, prices=PriceTable.from_json(b["price_table"]),
                        caps={f"phase:{cfg['phase']}": b["phase_cap_usd"], "total": b["total_cap_usd"]},
                        phase=cfg["phase"], run_id=cfg["run_id"])

    def client():
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile=r.get("aws_profile"),
                                            aws_region=r.get("aws_region", "us-east-1"), max_retries=5))
        c.budget_guard = guard
        return c

    def judge_client():
        c = client()
        rate = float(r.get("fault_injection_rate", 0.0))
        return FaultInjectingClient(c, rate) if rate > 0 else c

    cache = VerdictCache(Path(cfg["io"]["output_dir"]) / "verdict_cache.jsonl")
    services = {op: VerificationService(judge_client, steps, cache=cache, max_workers=r.get("max_workers", 32))
                for op, steps in judge_steps(r["judges"]).items()}
    dense = DenseScorer(sentence_transformers_encoder(r["dense_model"], device=r.get("dense_device", "cuda")),
                        query_prefix="query: ", doc_prefix="passage: ") if r.get("dense_model") else None
    evaluator = make_evaluator_effect(client, r["reader_model"]) if r.get("reader_model") else None
    return FailureInjectionReward(services, pool=pool, dense=dense, evaluator_effect=evaluator,
                                  log_path=Path(cfg["io"]["output_dir"]) / "rollouts.jsonl"), guard


def apply_overrides(cfg: dict[str, Any], args) -> dict[str, Any]:
    import copy

    cfg = copy.deepcopy(cfg)
    if getattr(args, "max_steps", None):
        cfg["grpo"]["max_steps"] = args.max_steps
    if getattr(args, "output_dir", None):
        cfg["io"]["output_dir"] = args.output_dir
        cfg["run_id"] = f"{cfg['run_id']}__{Path(args.output_dir).name}"
    if getattr(args, "num_generations", None):
        cfg["grpo"]["num_generations"] = args.num_generations
    if getattr(args, "max_completion_length", None):
        cfg["grpo"]["max_completion_length"] = args.max_completion_length
    if getattr(args, "seed", None) is not None:                 # RL-P4a: independent training seeds
        cfg["seed"] = args.seed
    if getattr(args, "fault_injection_rate", None) is not None:
        cfg["reward"]["fault_injection_rate"] = args.fault_injection_rate
    validate_config(cfg)
    return cfg


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--max-steps", type=int, help="override grpo.max_steps (profiling, kill/resume test)")
    ap.add_argument("--output-dir", help="override io.output_dir")
    ap.add_argument("--num-generations", type=int, help="override grpo.num_generations (memory profiling)")
    ap.add_argument("--max-completion-length", type=int)
    ap.add_argument("--seed", type=int, help="override the training seed (data order, LoRA init, sampling)")
    ap.add_argument("--fault-injection-rate", type=float, help="pilot test of the verifier-outage path")
    ap.add_argument("--stop-at-step", type=int, help="save and stop at this global step (segmented training for "
                                                     "checkpoint evaluation / early stopping; the LR schedule "
                                                     "stays defined over grpo.max_steps)")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    cfg = apply_overrides(cfg, args)

    import torch  # noqa: F401  (GPU stack, AWS only)
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainerCallback
    from trl import GRPOConfig, GRPOTrainer

    from ragfailbench.rl.checkpoints import resume_point, s3_sync
    from ragfailbench.rl.gpu_budget import GpuHoursGuard

    io, b = cfg["io"], cfg["budget"]
    out = Path(io["output_dir"])
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    ledger = out / "cost_ledger.jsonl"
    rows = load_rows(cfg["data"]["train_prompts"], cfg["data"].get("limit"))
    pool = sorted({r["passage"] for r in rows})
    reward, _ = build_reward(cfg, pool=pool, ledger_path=ledger)
    gpu_guard = GpuHoursGuard(ledger_path=ledger, phase=cfg["phase"], run_id=cfg["run_id"],
                              price_per_hour=b["gpu_price_per_hour"], phase_cap_usd=b["phase_cap_usd"],
                              margin_usd=b.get("margin_usd", 1.0), instance_type=b.get("instance_type", ""))
    deadline = time.time() + b["max_hours"] * 3600

    metrics_path = out / "metrics.jsonl"
    t_last = [time.time()]
    from training.stability import InstabilityMonitor
    monitor = InstabilityMonitor()                         # RL-P4 (D066): non-finite loss / grad, KL window

    class Guards(TrainerCallback):
        def on_log(self, a, state, control, logs=None, **kw):
            import torch as _t
            rec = {"step": state.global_step, "ts": time.time(), **(logs or {})}
            if _t.cuda.is_available():
                rec.update(max_mem_alloc_gb=round(_t.cuda.max_memory_allocated() / 2**30, 2),
                           max_mem_reserved_gb=round(_t.cuda.max_memory_reserved() / 2**30, 2))
            with metrics_path.open("a") as f:
                f.write(json.dumps(rec, default=str) + "\n")
            why = monitor.update(logs or {})
            if why:
                (out / "STOP_REASON").write_text(why)
                control.should_save, control.should_training_stop = True, True
            return control

        def on_step_end(self, a, state, control, **kw):
            if args.stop_at_step and state.global_step >= args.stop_at_step:
                control.should_save, control.should_training_stop = True, True
            now = time.time()
            with metrics_path.open("a") as f:
                f.write(json.dumps({"step": state.global_step, "step_seconds": round(now - t_last[0], 2)}) + "\n")
            t_last[0] = now
            t = gpu_guard.tick()
            reason = t.reason if t.stop else (reward.stop_reason or ("max_hours" if time.time() > deadline else ""))
            if reason:
                (out / "STOP_REASON").write_text(reason)
                control.should_save, control.should_training_stop = True, True
            return control

        def on_save(self, a, state, control, **kw):
            if io.get("s3_uri"):
                s3_sync(str(out), io["s3_uri"].rstrip("/") + "/")
            return control

    model_id, rev = cfg["model"]["name"], cfg["model"]["revision"]
    tok = AutoTokenizer.from_pretrained(model_id, revision=rev)
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=rev, dtype="bfloat16")
    ds = Dataset.from_list([{k: r[k] for k in ("prompt", "operator", "passage", "question", "gold_answer",
                                                 "supporting_sentence", "prompt_id")} for r in rows])
    if cfg["reward"].get("prefetch_overlap", False):
        reward.set_prompt_index(rows)

        class OverlapGRPOTrainer(GRPOTrainer):
            """Starts reward evaluation right after generation, so verification overlaps the
            log-probability passes of the same step (same completions, same policy)."""

            def _generate(self, prompts):
                out = super()._generate(prompts)
                if self.model.training:
                    reward.prefetch(prompts, out[3])          # out[3] = completions (TRL 1.19.0 order)
                return out
        trainer_cls = OverlapGRPOTrainer
    else:
        trainer_cls = GRPOTrainer
    trainer = trainer_cls(model=model, processing_class=tok, reward_funcs=[reward], args=GRPOConfig(**grpo_args(cfg)),
                          train_dataset=ds, peft_config=LoraConfig(**lora_kwargs(cfg)), callbacks=[Guards()])
    ckpt = resume_point(out, io.get("s3_uri")) if args.resume else None
    trainer.train(resume_from_checkpoint=str(ckpt) if ckpt else None)
    trainer.save_model(str(out / "final_adapter"))
    (out / "log_history.json").write_text(json.dumps(trainer.state.log_history, indent=1, default=str))
    if io.get("s3_uri"):
        s3_sync(str(out), io["s3_uri"].rstrip("/") + "/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
