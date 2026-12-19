# Paper 3 / RL-P0 — Implementation roadmap

Shared, torch-free code goes into the platform (`src/ragfailbench/`) with CPU tests in CI.
Training code that needs a GPU stays in the paper folder and is installed only on AWS (a new
`rl-train` extra). Defaults stay backward compatible, and `make check-paper` must keep passing.

## RL-P1 — offline implementation (no paid resources) — ✅ done 2026-12-06 (see RL_P1_REPORT.md)

| # | Work package | Location | Tests (offline) |
|---|---|---|---|
| 1 | Conflict-evidence operator (LLM passage rewrite) + consistency-judge prompt; deterministic edit-budget check | `src/ragfailbench/failures/llm_operators.py` (prompt `llm_ops_v2`) | unit tests on fixtures; existing `llm_ops_v1` unchanged |
| 2 | Reward components and gate: format → deterministic → judges → effect / preservation / diversity / quality → final reward; masking of verifier outages; invariants (invalid ≤ 0, format < invalid < valid) | `src/ragfailbench/rl/rewards.py` (torch-free; the platform `rl/` module approved for Paper 2, D002) | property tests: invalid never positive; masked never scored; monotonicity |
| 3 | Verification adapter: async batched Bedrock judges with budget guard, retries, outage reporting | `src/ragfailbench/rl/verify_batch.py` (uses `multi_judge`, `bedrock_backend`) | fake Converse; outage → masked |
| 4 | Retrieval scorers: BM25 (`rank_bm25`), dense (sentence-transformers; GPU optional, CPU fallback) behind one interface; held-out retriever adapters (bge-base, Titan v2 via Bedrock embeddings) | `src/ragfailbench/rl/retrieval.py` (dense optional import) | BM25 on tiny fixtures; dense mocked |
| 5 | Dataset builder: splits by page, leakage checks, chat-formatted GRPO prompts per operator, manifests | `papers/p3-adaptive-failure-synthesis/scripts/rl_data.py` | leakage tests; deterministic output hash |
| 6 | Training scripts: `grpo_train.py` (TRL `GRPOTrainer`, LoRA, vLLM colocate, S3 checkpointing, resume), `sft_train.py`, `generate_eval.py` (vLLM; best-of-N), `prompt_opt.py` (GEPA-class; reward = training reward) | `papers/p3-adaptive-failure-synthesis/training/` | import check with the GPU stack mocked; config validation; tiny CPU smoke run of the reward path only |
| 7 | Evaluation: held-out judges / evaluators / retrievers, metrics, bootstrap | `papers/p3-adaptive-failure-synthesis/scripts/rl_eval.py` | fixtures |
| 8 | AWS scripts (written, **not executed**): `preflight_gpu.py` (read-only, reuses Paper 2's guard pattern), `setup_account.sh` (role, bucket, budget, alarms), `launch.sh` (`--approved` required), `user_data.sh` (dead-man switch, CloudWatch agent, S3 sync), `run_job.sh` (timeout, GPU-hours guard), `teardown.sh` (idempotent cleanup + verification) | `papers/p3-adaptive-failure-synthesis/infra/` | shellcheck; dry-run mode printing the AWS calls; unit tests for the hours guard |
| 9 | Offline calibration of a local NLI pre-filter on the P2 calibration set (CPU) | `scripts/rl_nli_calibration.py` | — |
| 10 | Docs: run book for RL-P2 (exact commands, stop conditions, rollback) | `docs/rl/RUNBOOK_RL_P2.md` | review |

**Dependencies to add:**
- CI-safe: `rank_bm25` (small, CPU);
- `rl-train` extra, AWS only: `transformers`, `trl`, `peft`, `vllm`, `accelerate`,
  `bitsandbytes`, `datasets`, `sentence-transformers`, pinned together.

## RL-P2 — AWS GPU pilot (after approval)

1. `preflight_gpu.py` (read-only): quota, prices, capacity, AMI.
2. `setup_account.sh` (approved resources only).
3. `launch.sh --approved RL-P2 --max-hours 6` on g6e.xlarge.
4. On the instance:
   - environment check (CUDA, bf16, vLLM, TRL versions);
   - 1.5B debug GRPO for 50 steps;
   - 7B memory profile (G 4 / 8; 256 / 384 tokens);
   - 7B GRPO for 30 steps;
   - kill and resume;
   - B00 / B01 sanity generation on dev.
5. Pull artifacts from S3; `teardown.sh`; confirm no tagged resources remain.
6. Pilot report: memory, step time, reward curves, held-out invalidity on dev, actual cost vs.
   estimate, issues.

## Order and effort

RL-P1 work packages 1–5 come first (reward and data are the critical path). Then 8 (infra
scripts) and 6 (training scripts), then 7 and 9. Work package 6 cannot be fully tested without a
GPU; its first real execution is RL-P2.
