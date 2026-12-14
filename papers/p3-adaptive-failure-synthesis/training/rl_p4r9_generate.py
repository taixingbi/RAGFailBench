"""Paper 3 / RL-P4R9: candidate generation for every (stage, arm). AWS GPU only (never a local GPU).

    python -m training.rl_p4r9_generate --out runs/rl_p4r9/gen [--stages stage1,stage2] [--limit 2]

Builds the frozen requests (training/rl_p4r9_arms.py, scripts/rl_p4r9_data.py), refuses to run if the manifest
check fails, loads Qwen2.5-7B-Instruct (pinned revision, no adapter) once, and writes one file per (stage, arm):
``<out>/<stage>_<arm>.jsonl`` with 8 rows per question (index 0-7, sorted by prompt id), plus ``<stages>_gen_manifest.json`` (e.g. ``stage1_gen_manifest.json``)
with sha256 hashes, token counts and timings. Every request has its own seed; decoding is the frozen
temperature 1.0 / top-p 1.0 / 384 tokens. ``--limit`` keeps the first questions per stage (smoke test only; the
outputs are then labelled as such and are not analysis data).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from training import rl_p4r9_arms as ARMS  # noqa: E402


def rows_for(reqs: list[dict], outs: list) -> list[dict]:
    """Flatten vLLM outputs (one per request, n completions each) into candidate rows in index order."""
    rows = []
    for q, o in zip(reqs, outs):
        assert len(o.outputs) == q["n"], (q["prompt_id"], q["variant"])
        for j, c in enumerate(o.outputs):
            rows.append({"stage": q["stage"], "arm": q["arm"], "prompt_id": q["prompt_id"], "split": q["split"],
                         "operator": q["operator"], "variant": q["variant"], "index": q["first_index"] + j,
                         "seed": q["seed"], "completion": c.text, "tokens": len(c.token_ids),
                         "finish_reason": c.finish_reason})
    rows.sort(key=lambda r: (r["prompt_id"], r["index"]))
    return rows


def main(argv=None) -> int:
    import rl_p4r9_data as D

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--stages", default="stage1,stage2")
    ap.add_argument("--limit", type=int, default=None, help="smoke test: first N questions per stage")
    a = ap.parse_args(argv)
    bad = D.verify()
    if bad:
        raise SystemExit("manifest check failed: " + "; ".join(bad))
    from vllm import LLM, SamplingParams

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    llm = LLM(model=ARMS.MODEL["name"], revision=ARMS.MODEL["revision"], seed=2026, gpu_memory_utilization=0.85,
              max_model_len=2048)
    gm = {"model": ARMS.MODEL, "decoding": ARMS.DECODING, "templates_sha256": ARMS.templates_sha256(),
          "smoke_test_limit": a.limit, "load_seconds": round(time.time() - t0, 2), "files": {}}
    for stage in a.stages.split(","):
        rows_in = D.stage_prompts(stage)[: a.limit] if a.limit else D.stage_prompts(stage)
        for arm in ARMS.ARMS:
            reqs = D.all_requests(stage, arm, rows_in)
            sps = [SamplingParams(n=q["n"], seed=q["seed"], **ARMS.DECODING) for q in reqs]
            t1 = time.time()
            outs = llm.chat([q["messages"] for q in reqs], sps)
            rows = rows_for(reqs, outs)
            assert len(rows) == ARMS.K * len(rows_in)
            f = out / f"{stage}_{arm}.jsonl"
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
            gm["files"][f.name] = {"sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "rows": len(rows),
                                   "requests_sha256": ARMS.requests_sha256(reqs),
                                   "output_tokens": sum(r["tokens"] for r in rows),
                                   "truncated": sum(r["finish_reason"] == "length" for r in rows),
                                   "generate_seconds": round(time.time() - t1, 2)}
            (out / f"{a.stages.replace(',', '_')}_gen_manifest.json").write_text(json.dumps(gm, indent=1))
            print(stage, arm, gm["files"][f.name], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
