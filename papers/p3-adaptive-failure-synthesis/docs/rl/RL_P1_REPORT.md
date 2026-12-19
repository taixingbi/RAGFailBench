# Paper 3 / RL-P1 — Offline implementation: report

Date: 2026-12-06. **Status: RL-P1 complete; gate G-RL1 met (offline). Waiting for approval of
RL-P2 (GPU pilot).**

During RL-P1: no paid inference, no GPU, no AWS resource created, no training.
- AWS calls were read-only: STS, quotas, prices, offerings, AMI / SSM parameters,
  `get-role` / `head-bucket`.
- Network downloads were free: PyPI metadata, a TRL wheel (read, not installed), Hugging Face
  model metadata, and two small CPU models in a scratch venv outside the repository.
- Nothing pushed.

## 1. Test results

| Suite | Tests | Result |
|---|---|---|
| Whole repository (`make test`, CI scope) | **283** | all pass |
| … of which new in RL-P1 | 73 | `test_rl_rewards.py` (34: invariants, 27 adversarial cases), `test_rl_infra_modules.py` (12), `test_infra_aws.py` (12), Paper 3 `tests/test_rl_training_offline.py` (10); 5 more from the extended operator tests |
| Paper 1 reproducibility (`make check-paper`, temporary copy) | — | text outputs byte-identical (run at the end of RL-P1) |
| Lint (`compileall`) | — | clean |

Invariants proven by tests:
- invalid samples never get a positive reward;
- format errors < invalid < every valid reward;
- service outages are masked (`None`), never scored;
- garbled or unparseable **judge replies** count as rejections, not outages, so a policy cannot
  escape penalties by breaking judges;
- deterministic failures are decided before verification availability matters.

## 2. Implementation status

| Deliverable | Where | Status |
|---|---|---|
| Reward functions + invariant tests | `src/ragfailbench/rl/rewards.py`; tests | ✅ |
| Reward-hacking / adversarial tests | 27 deterministic cases (leaks, variants, injection, gibberish, repetition, character runs, meta-language, near copies, sentence copies, off-topic, wholesale deletion, markup, conflict-specific, 9 format tricks) | ✅. Three **semantic** leak cases that deterministic checks miss are saved for the RL-P2 live judge test (`data/rl/adversarial_semantic_leaks.json`) |
| New operator: conflict evidence (LLM passage) + consistency judge | `failures/llm_operators.py` (`llm_ops_v2`; v1 unchanged) | ✅ |
| Verification adapters | `rl/verify_batch.py`: cascade (cheapest first, short-circuit), persistent cache, concurrency, optional pre-judge, outage vs. rejection, second pass for outages | ✅ |
| Retrieval scorers | `rl/retrieval.py`: pure-Python BM25; dense scorer (sentence-transformers, optional); graded effect | ✅ |
| Masking selection-bias checks | `rl/masking.py`: step mask rate, rolling rate, standardised mean differences of covariates | ✅ |
| Dataset preparation + isolation | `scripts/rl_data.py` → `data/rl/` (manifest with sha256) | ✅ train / dev; test-in / test-x pending (paid) |
| Prompt optimisation baseline (B01) | `training/prompt_opt.py` (GEPA-style reflective Pareto loop, rollout-counted) | ✅ offline-tested; optional switch to the official `gepa` package in RL-P3 |
| SFT (B04), GRPO (B02 / B03), generation / best-of-N (B00 / B01 / B05) | `training/sft_train.py`, `grpo_train.py`, `generate_eval.py`; `training/reward_bridge.py` | ✅ written and offline-tested (config / selection / reward paths). **Not executed: needs a GPU (RL-P2)** |
| Pinned versions | `training/requirements-rl-train.txt`; model and AMI pins in `configs/rl/common.yaml` | ✅ resolved from PyPI metadata (§5) |
| Checkpoint recovery | `rl/checkpoints.py` (complete-checkpoint detection, S3 sync, resume) + `--resume` | ✅ tested offline; live kill / resume test in RL-P2 |
| Cost estimation, budget guards | Bedrock `BudgetGuard` (P1) + `rl/gpu_budget.py` (GPU hours into the same ledger, phase cap) + run-level stops | ✅ |
| AWS scripts (shared by Papers 2 and 3) | `infra/aws/`: `iam_policy.py`, `setup_account.sh`, `launch.sh`, `user_data.sh.tmpl`, `run_job.sh`, `teardown.sh`, `preflight_gpu.py`, `lib.sh` | ✅ dry-run by default; mutation refused without `--execute --approved <PHASE>`; **nothing executed** |
| Reproducibility documentation | [REPRODUCIBILITY.md](REPRODUCIBILITY.md), [RUNBOOK_RL_P2.md](RUNBOOK_RL_P2.md) | ✅ |

## 3. Reward-reliability findings (offline; `reports/rl_p1/`)

Sources: P2 logs (1,500 units, 5,422 calls) and local CPU models. Nothing was paid.

| Question | Finding |
|---|---|
| **Deterministic pre-filter** | stops 16–35% of outputs before any judge (semantic hard negative 35%, QA 23%, partial evidence 17%, conflict 16%). For a 7B policy the share should be higher |
| **Judge cascade** (cheapest first, stop at first rejection; same decision under the AND rule, verified identical) | saves only **0–8%** on P2 outputs (0–3.1% with DeepSeek first, 0.4–7.7% with gpt-oss first; *(Corrected 2026-12-19, D107: previously "0–4%"; `reports/rl_p1/reliability.json` → `B_cascade`)*, because 94–100% of deterministic passes were accepted by both judges. It pays off only when the rejection rate is high, as expected early in GRPO, so it stays on (no quality cost) |
| **Cache** | **10.4%** of P2 verification requests were exact duplicates (conflict alternates, partial-evidence rewrites). GRPO groups at temperature 1 will differ; expected hits are lower for long passages |
| **Local NLI pre-filter** (DeBERTa-v3-small, CPU) | **negative result:** caught **0 of 28** judge rejections and wrongly rejected 1 valid item. Label mapping was verified on sanity pairs. A small NLI model cannot replace semantic judges here; not used |
| **Local retrieval effect** | valid P2 semantic hard negatives outrank the gold passage in only **7.4% (BM25)** and **15.8% (e5-small)** of cases (median distractor rank 2). The binary signal is sparse, so the reward now uses a **graded** effect (1 / (1 + rank gap)) |
| **Semantic leaks** | 3 / 3 constructed indirect leaks ("eight years after her physics prize") **pass every deterministic check**. Validity depends on the judges for these; they will be tested live in RL-P2 (≈ $0.01) |
| **Judge agreement vs. correctness** | judges agree at κ 0.96 (P2), and disagree on 0–7.5% of screening items, yet both passed **5 of 7** human-flagged invalid items. Agreement is not treated as correctness: held-out judges from other families and a blinded human audit are kept for evaluation |
| **Masking bias** | P1 + P2: **0** verifier service failures in about 6,500 judge calls, so outages are rare. The monitor still checks the mask rate (skip a step above 5%, stop above 20% over 50 steps), compares masked and kept samples (SMD > 0.25 stops), and outages get a second verification pass before masking |

**Verification-cost implication:** on P2-like data the realistic savings are deterministic
filtering (already counted), about 10% caching, and evaluation on stratified subsamples (§6).
Cascade and NLI tricks do not help much. The dominant lever is **how much is verified**, not how.

## 4. Dataset readiness

| Split | Status | Size |
|---|---|---|
| train | ✅ built (`data/rl/train_inputs.jsonl`, `train_prompts_B00.jsonl`) | **243 inputs / 729 prompts** (204 pages): **below the design target** of about 500 inputs / 1,500 prompts |
| dev | ✅ built (P2 inputs) | 178 inputs / 534 prompts (178 pages) |
| calibration | ✅ excluded from training | 92 pages (Paper 1 human-audit items) |
| test-in, test-x | ❌ pending | need a new Wikipedia snapshot / technical docs plus QA verified by held-out judges (paid) |

All isolation checks pass: no page, question or passage overlap between train and dev, and no
train page in the calibration set.

**Gap:** 729 training prompts at 8 prompts per step give about 90 steps per epoch. The 300–500
planned steps would mean 3–5 epochs, with a risk of overfitting. Options:
- (a) add about 250–300 verified QA on new Paper 1 corpus pages (≈ $1–2 Bedrock; approval);
- (b) cap steps at about 200 (≈ 2 epochs) for RL-P3;
- (c) both.

The pilot (RL-P2) needs only 30–50 steps, so it is **not blocked**.

## 5. Pinned stack and expected GPU memory

**Software:**
- `torch==2.14.0`, `vllm==0.34.0`, `transformers==5.22.2`, `trl==1.19.0`, `peft==0.22.0`,
  `accelerate==1.16.0`, `datasets==5.2.0`, `bitsandbytes==0.50.2`,
  `sentence-transformers==6.3.0`, `bedrock-runtime@29c0ab6`.
- vLLM 0.34.0 requires `torch==2.14.0` and Transformers ≥ 5.16.1 and < 5.23 (so not the newest
  5.26); TRL 1.19.0 accepts vLLM 0.23–0.34.
- Python 3.12 venv via `uv`, independent of the AMI's Python.

**Models and AMI:**
- Qwen2.5-7B-Instruct `a09a3545…`; Qwen2.5-1.5B-Instruct `989aa798…`; e5-small-v2 `ffb93f3b…`;
  bge-base-en-v1.5 `a5beb1e3…`.
- DLAMI `ami-0bbbc42928d33e71c`: PyTorch 2.14, Ubuntu 26.04, 2026-11-28, deprecates 2028-11;
  fallback `ami-07529b450b39e7ce2`.

**TRL 1.19.0 facts that shaped the code** (read from the wheel):
- default `beta = 0.0`, which loads no reference model; we set 0.02 explicitly;
- default `loss_type = "dapo"`;
- `vllm_mode` defaults to `"colocate"`, with default memory share 0.3;
- **reward functions may return `None`**: TRL excludes such completions from the group baseline
  and zeroes their advantage. This is the masking mechanism.

**Expected GPU memory (7B, g6e.xlarge L40S 45.8 GB), unchanged from RL-P0, to be measured in
RL-P2:**
- bf16 LoRA + vLLM colocate: ≈ 38–42 GB, with `vllm_gpu_memory_utilization` 0.40;
- QLoRA fallback on 24 GB GPUs: ≈ 11–14 GB.

The 1.5B debug run needs ≈ 10–14 GB.

## 6. Proposed pilot configuration (`configs/rl/pilot_debug_1p5b.yaml`, `pilot_7b.yaml`)

| Setting | Debug (Qwen2.5-1.5B) | 7B |
|---|---|---|
| Steps | 50 | 30 |
| Group size G / prompts per step | 4 / 8 (32 completions) | 4 / 8 |
| Max completion / temperature | 384 / 1.0 | same |
| LoRA | r 16, α 32, all linear | same |
| LR / β / ε / loss | 1e-5 cosine / 0.02 / 0.2 / dapo | same |
| vLLM colocate memory share | 0.30 | 0.40 |
| Checkpoints | every 10 steps (S3 sync) | same |
| Reward judges (cascade) | gpt-oss → deepseek | same |
| Effect scorers | BM25 + e5-small (GPU) | same |
| Hard stops | phase cap $30 (GPU + Bedrock, shared ledger), max 1.5 h, mask-rate / bias stop | max 2.5 h |

Plus:
- a memory profile (G ∈ {4, 8}, completion ∈ {256, 384});
- a kill-and-resume test;
- B00 sanity generation on dev;
- the semantic-leak live judge test (≈ $0.01).

## 7. Estimated costs

**Pilot (RL-P2):** ≈ **$12–16 expected, ≤ $25 with overruns.** Proposed **incremental cap $30**,
separate from the $1.41 already spent (ledger `phase: RL-P2`; total cap $31.41).

| Item | Expected |
|---|---|
| GPU, g6e.xlarge, ≈ 4.5–6 h at $1.861 | $8.4–11.2 |
| Bedrock reward verification + judge tests | $1.5–2.5 |
| EBS / S3 / CloudWatch | $1–2 |
| Optional g5.xlarge QLoRA profiling (1.5 h) | $1.5 |

**Full RL-P3 + RL-P4 (not requested now):** RL-P0 estimated $300–550. RL-P1 measurements
change the verification / evaluation share:
- training-reward verification is mostly gated by the deterministic filter;
- caching ≈ −10%;
- the cascade saves little;
- the largest saving is **evaluating held-out evaluators / judges on a stratified 50% subsample**,
  ≈ −$45.

Revised verification + evaluation: **≈ $140–160** (from ≈ $205). Revised total: **≈ $260–500**.
It is re-estimated after the pilot measures step time.

## 8. Remaining blockers and risks

| Item | Type | Note |
|---|---|---|
| RL-P2 approval, $30 cap, creation of AWS resources | blocker | §9 |
| `NOTIFY_EMAIL` for the budget alert | blocker (minor) | goes in `papers/p3-adaptive-failure-synthesis/infra/aws.local.env` (git-ignored) |
| `user:Project` cost-allocation tag | risk | must be active in Billing, or the Budgets filter does not match; the GPU-hours guard and Bedrock ledger still enforce the cap |
| Training data below target (729 prompts) | risk for RL-P3 | §4 options |
| GPU stack never executed (TRL 1.19 + vLLM 0.34 + LoRA colocate on L40S) | risk | first real run is RL-P2; versions were resolved from metadata only |
| Semantic leaks depend on judges | risk | live test in RL-P2; human audit later |
| Sparse effect signal | risk | graded effect; validity will dominate early rewards |
| Bedrock calls from EC2 need the new instance role | dependency | the policy allows only the 3 training models |
| Private `bedrock-runtime` install on EC2 | handled | the instance has no GitHub credentials; `launch.sh` builds the pinned wheel (`29c0ab6`) locally and ships it via S3 |
| Another project's instance (`c7g.medium`, `p3-temporal-variability`) in the account | note | untouched; uses no GPU quota |

## 9. Exact AWS resources required for RL-P2

All are new and created only after approval, via
`infra/aws/setup_account.sh --env papers/p3-adaptive-failure-synthesis/infra/aws.env --execute --approved RL-P2`,
then `launch.sh`. No existing role is modified.

| # | Resource | Name / settings |
|---|---|---|
| 1 | IAM role (EC2 trust only) | `ragfailbench-p3-rl-instance` |
| 2 | Inline policy on that role | S3 Get / Put / Delete on `ragfailbench-p3-rl-<account>-use1/p3rl/*`, List on that prefix; `bedrock:InvokeModel` on `openai.gpt-oss-120b-1:0`, `deepseek.v3.2`, `google.gemma-3-4b-it` only; CloudWatch Logs on `/ragfailbench/p3-rl` |
| 3 | AWS managed policies attached to the new role | `AmazonSSMManagedInstanceCore`, `CloudWatchAgentServerPolicy` |
| 4 | Instance profile | `ragfailbench-p3-rl-instance` |
| 5 | S3 bucket | `ragfailbench-p3-rl-<account>-use1`: versioning, SSE-S3, public access blocked, non-current versions expire after 30 days, tag `Project=ragfailbench-p3-rl` |
| 6 | Security group | `ragfailbench-p3-rl-noinbound` (no inbound rules; SSM only) |
| 7 | CloudWatch log group | `/ragfailbench/p3-rl`, 30-day retention |
| 8 | AWS Budgets budget | `ragfailbench-p3-rl-RL-P2`: $30, filter `user:Project$ragfailbench-p3-rl`, e-mail alerts at 50 / 80 / 100% |
| 9 | EC2 instance (one, on demand) | g6e.xlarge, `ami-0bbbc42928d33e71c`, 200 GB gp3 encrypted (deleted on termination), IMDSv2 required, shutdown behaviour = terminate, dead-man switch ≤ 6 h, tags `Project` / `Phase` / `AutoStop` |
| 10 | CloudWatch alarm | `ragfailbench-p3-rl-idle-<instance-id>`: CPU < 5% for 30 min → terminate |

Quota: 4 vCPU of 4 available; no quota request needed.

**After the pilot:** `teardown.sh --execute --approved RL-P2` terminates the instance, deletes
the alarm and any leftover volume, and verifies that nothing tagged remains. The bucket is kept
until the author approves deletion.
