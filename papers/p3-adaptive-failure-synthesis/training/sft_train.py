"""SFT baseline (B04): LoRA fine-tuning on validated failure samples. Runs on AWS GPU only.

    python -m training.sft_train --config configs/rl/sft_7b.yaml

Training data: ``build_sft_rows`` turns verified best-of-N outputs on the **train** split (one
JSONL record per sample with ``prompt`` messages and the accepted ``completion``) into chat
examples. Only rows with ``status == "valid"`` under the training-time judges are used.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def build_sft_rows(records: list[dict], *, per_prompt: int = 1) -> list[dict]:
    """Best valid sample(s) per prompt (highest reward), as conversational SFT examples."""
    best: dict[str, list[dict]] = {}
    for r in records:
        if r.get("status") != "valid" or r.get("split") != "train":
            continue
        best.setdefault(r["prompt_id"], []).append(r)
    rows = []
    for pid, rs in sorted(best.items()):
        for r in sorted(rs, key=lambda x: -x["reward"])[:per_prompt]:
            rows.append({"messages": r["prompt"] + [{"role": "assistant", "content": r["completion"]}],
                         "prompt_id": pid})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    args = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(args.config).read_text())
    from datasets import Dataset
    from peft import LoraConfig
    from trl import SFTConfig, SFTTrainer

    from ragfailbench.rl.checkpoints import s3_sync

    records = [json.loads(line) for line in Path(cfg["data"]["verified_samples"]).read_text().splitlines() if line.strip()]
    rows = build_sft_rows(records, per_prompt=cfg["data"].get("per_prompt", 1))
    lo = cfg["lora"]
    trainer = SFTTrainer(model=cfg["model"]["name"], train_dataset=Dataset.from_list(rows),
                         args=SFTConfig(output_dir=cfg["io"]["output_dir"], num_train_epochs=cfg["sft"]["epochs"],
                                        learning_rate=cfg["sft"]["learning_rate"], bf16=True,
                                        per_device_train_batch_size=cfg["sft"]["batch_size"],
                                        gradient_checkpointing=True, seed=cfg.get("seed", 2026),
                                        model_init_kwargs={"revision": cfg["model"]["revision"]}),
                         peft_config=LoraConfig(r=lo["r"], lora_alpha=lo["alpha"], lora_dropout=lo.get("dropout", 0.05),
                                                target_modules=lo.get("target_modules", "all-linear"),
                                                task_type="CAUSAL_LM"))
    trainer.train()
    trainer.save_model(str(Path(cfg["io"]["output_dir"]) / "final_adapter"))
    if cfg["io"].get("s3_uri"):
        s3_sync(cfg["io"]["output_dir"], cfg["io"]["s3_uri"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
