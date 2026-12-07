"""Generation for evaluation and best-of-N (B00, B01, B05; B02–B04 with a LoRA adapter). AWS GPU only.

    python -m training.generate_eval --model Qwen/Qwen2.5-7B-Instruct --revision <sha> \\
        --prompts data/rl/dev_prompts_B00.jsonl --n 8 --out runs/<id>/samples.jsonl [--adapter <dir>]

Decoding: same parameters for every arm (temperature 0.7, top-p 0.95, max 384 tokens, fixed
seeds). Best-of-N selection (``select_best``) is a pure function: the highest training-reward
valid sample, ties broken by sample index; if none is valid, the prompt counts as a failure for
the arm. Cost accounting: N generations plus verification of every candidate.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DECODING = {"temperature": 0.7, "top_p": 0.95, "max_tokens": 384}


def select_best(candidates: list[dict]) -> dict | None:
    """candidates: [{"index", "status", "reward", ...}] for one prompt -> best valid or None."""
    valid = [c for c in candidates if c.get("status") == "valid" and c.get("reward") is not None]
    if not valid:
        return None
    return sorted(valid, key=lambda c: (-c["reward"], c["index"]))[0]


def rebuild_prompts(rows: list[dict], prompt_set_path: str) -> list[dict]:
    import sys as _s
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parent.parent))
    from training.policy_prompts import build_messages, load_prompt_set

    ps = load_prompt_set(prompt_set_path)
    return [{**r, "prompt": build_messages(r["operator"], passage=r["passage"], question=r["question"],
                                           gold_answer=r["gold_answer"],
                                           supporting_sentence=r.get("supporting_sentence", ""), prompt_set=ps)}
            for r in rows]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--adapter")
    ap.add_argument("--prompt-set", help="optimised prompt set JSON (B01); messages are rebuilt from row fields")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    rows = [json.loads(line) for line in Path(args.prompts).read_text().splitlines() if line.strip()]
    if args.prompt_set:
        rows = rebuild_prompts(rows, args.prompt_set)
    import time
    t0 = time.time()
    llm = LLM(model=args.model, revision=args.revision, enable_lora=bool(args.adapter), seed=args.seed,
              gpu_memory_utilization=0.85, max_model_len=2048)
    t1 = time.time()
    sp = SamplingParams(n=args.n, seed=args.seed, **DECODING)
    lora = LoRARequest("adapter", 1, args.adapter) if args.adapter else None
    outs = llm.chat([r["prompt"] for r in rows], sp, lora_request=lora)
    t2 = time.time()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for r, o in zip(rows, outs):
            for i, c in enumerate(o.outputs):
                f.write(json.dumps({**{k: r[k] for k in ("prompt_id", "split", "operator")}, "index": i,
                                    "completion": c.text, "tokens": len(c.token_ids),
                                    "finish_reason": c.finish_reason}) + "\n")
    # timing for cost / latency accounting (RL-P3b): load vs. generation wall time, output tokens
    n_out = sum(len(o.outputs) for o in outs)
    Path(args.out + ".timing.json").write_text(json.dumps({
        "prompts": len(rows), "n": args.n, "outputs": n_out, "adapter": args.adapter,
        "load_seconds": round(t1 - t0, 2), "generate_seconds": round(t2 - t1, 2),
        "output_tokens": sum(len(c.token_ids) for o in outs for c in o.outputs),
        "prompt_tokens": sum(len(o.prompt_token_ids or []) for o in outs)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
