# Paper 3 / RL-P2 — AWS GPU pilot: report

Date: 2026-12-07 (UTC). **Status: RL-P2 complete. The GPU instance is terminated; artifacts are
in S3. Recommendation (§9): do not start the full $260–500 programme yet; run a staged,
compute-matched RL-P3a first.** Waiting for the author's decision.

## 1. What ran

| Step | Run | Result |
|---|---|---|
| Resources | `setup_account.sh --execute --approved RL-P2` | new instance role + profile, bucket, security group (0 inbound rules), log group, budget (**no e-mail subscriber**: the author's address was not used without explicit consent) |
| Instance | `launch.sh --mode setup --working-tree` | g6e.xlarge `i-0f60d3f728b9c8eed`, launched 00:44:17 UTC, **terminated 01:53:17 UTC (69 min)**; dead-man switch 6 h; idle alarm |
| Environment | uv venv, Python 3.12 | torch 2.14.0+cu130, vLLM 0.34.0, Transformers 5.22.2, TRL 1.19.0, PEFT 0.22.0, bedrock-runtime 0.2.0; L40S bf16 OK. **Setup took ≈ 3 min** |
| Debug | Qwen2.5-1.5B, 50 steps, G 4 | completed (720 s) |
| Outage test | 1.5B, 6 steps, 30% injected judge-call failures | completed; masking verified |
| Memory profile | Qwen2.5-7B, 3 steps, G 8 | completed |
| 7B pilot | Qwen2.5-7B, 30 steps, G 4, killed at step 21, resumed from checkpoint-20 | completed |
| Base vs. trained | same 60 dev prompts (20 per operator) × 4 samples, same decoding | training-reward scoring on the instance; **held-out** scoring locally |
| Indirect leaks | 3 constructed cases through training and held-out judges | locally |

**Deployed code:**
- the working-tree bundle `a69d850-wt381990c0` (RL-P1 commit + pilot additions);
- **patch 1** (price-table entry for gemma-3-4b; evaluator-failure visibility), pushed through S3
  after the debug run.

Both are recorded in S3 under `p3rl/code/`.

## 2. GPU memory and throughput (measured)

| Configuration | Peak allocated | Peak reserved | GPU memory in use (nvidia-smi) | Step time | Completions / step |
|---|---|---|---|---|---|
| 1.5B, G 4 | 18.3 GB | 19.9 GB | ≈ 21 GB | **13 s** median (first step incl. start-up) | 32 |
| 7B, G 4 (pilot) | 36.8 GB | — | — | **48.5 s** median | 32 (8 prompts) |
| 7B, G 8 (profile) | 36.0 GB | 37.3 GB | max **41.2 GB of 46.1 GB** | **40.7 s** median | 32 (4 prompts) |

- RL-P0 estimated 38–42 GB for 7B bf16 LoRA + vLLM colocate. **Measured: 36–37 GB by PyTorch,
  41.2 GB in total; it fits with about 5 GB headroom.**
- Start-up (7B download, vLLM init): ≈ 3 min (first step 185 s).
- **GPU utilisation:**
  - 92% while busy;
  - during the 7B pilot window only **51% on average** (busy in 53% of 5-second samples);
  - 34.5% over the whole instance session (model loading, evaluation, gaps).

  The GPU waits for Bedrock verification between generation and update, so asynchronous
  verification is the largest efficiency lever (§8).
- **Cost per 7B step:** GPU 48.5 s × $1.861/h ≈ **$0.025**, plus Bedrock ≈ $0.006, so ≈
  **$0.031 / step**. RL-P0 estimated $0.034–0.057.

## 3. Training curves (`reports/rl_p2/training_curves.json`)

| Run | Reward, first → last third | Valid fraction | Format-invalid | KL (last) |
|---|---|---|---|---|
| 1.5B debug (50 steps) | −0.66 → −0.48 | 0.04 → 0.08 | **0.39 → 0.12** | 0.008 |
| 7B pilot (30 steps) | −0.001 → −0.045 | 0.49 → 0.46 | 0.09 → 0.13 | 0.001 |

- **1.5B:** the reward rose, mostly because the model learned the output format. Validity
  barely moved.
- **7B:** **no increase in training reward over 30 steps.** Per-step rewards range from −0.43 to
  +0.26 (8 prompts per step), so 30 steps are far too few to read a trend. The policy barely
  moved (KL ≈ 0.001).

**LoRA updates were real** (`training/verify_lora.py`). PEFT initialises `lora_B` to zero, and
all 196 `lora_B` matrices became non-zero in both models:
- 7B: mean norm 0.0067 at step 10 → 0.0112 at step 30;
- 1.5B: 0.0136 at step 30 → 0.0143 at step 50.

## 4. Base vs. trained 7B on the same dev samples (60 prompts × 4)

Training-time scoring models (gpt-oss + deepseek judges, BM25 + e5 effect, gemma-3-4b evaluator):

| Arm | Valid | Format-invalid | Mean reward | SHN / PE / CE valid |
|---|---|---|---|---|
| Base Qwen2.5-7B | 37.9% | 7.9% | −0.116 | 42.5 / 20.0 / 51.2% |
| Trained (30 steps) | 41.7% | 8.3% | −0.078 | 50.0 / 22.5 / 52.5% |

**Held-out evaluation models** (judges mistral-large-3 + glm-4.7, evaluator Llama 3.3 70B;
`reports/rl_p2/heldout_eval.json`):

| Arm | Held-out valid | Held-out valid **and** effective | Reward-hacking rate (training-valid, held-out-invalid) |
|---|---|---|---|
| Base | 37.1% | 24.6% | 2.2% |
| Trained | 40.4% | 28.3% | 3.0% |
| **Trained − base (paired, prompt-level bootstrap)** | **+3.3 pp, 95% CI −1.3 to +7.9** | | |

**Reading:**
- the difference is **not significant** after 30 steps;
- reward hacking stays low and roughly unchanged;
- held-out and training validity agree closely, because most rejections are deterministic (see
  §5);
- per the author's rule, rising training reward alone is not evidence, and here even the
  training reward did not rise.

## 5. Reward reliability (pilot)

| Check | Result |
|---|---|
| **Indirect answer leakage** (3 constructed cases) | **3 / 3 rejected** by the training judges and **3 / 3** by the held-out judges. In one case gpt-oss passed the leak and deepseek caught it: the second judge mattered |
| **Verification-service failures** (30% injected) | 14 / 192 completions masked (reward `None`); TRL excluded them from the group baseline and **training completed**. Per-step mask rate 0–16%, rolling 7% (below the 20% stop). The second verification pass recovered most injected failures. Not exercised: the bias check (needs ≥ 20 masked) and step skipping (the monitor only logs; TRL masking already removes the samples) |
| **Natural service failures** | 0 in 2,770 instance calls and 444 local calls |
| **Silent failure found and fixed** | in the debug run, every evaluator call for partial / conflict evidence failed because **gemma-3-4b had no entry in the price snapshot**; the budget guard correctly refused it, but the evaluator turned the refusal into "no effect" without reporting. Fixed (price added from the same 2026-12-06 Price List extract; failures now counted and logged as `reader_failures_total`). The 7B pilot ran with the fix |
| **What decides validity** | 1.5B debug: most rejections deterministic (answer present 836, length ratio 359, alternate not stated 267, excessive edit 188, …); judges rejected only 58 of 1,600. Weak policies fail cheap checks first |
| **Reward-hacking resistance** | no new hacking pattern seen in 30 steps; the held-out hacking rate stayed at 2–3%. 30 steps are too few to stress the reward |

## 6. Actual costs (RL-P2, incremental to the $1.41 spent before)

| Item | USD |
|---|---|
| GPU, g6e.xlarge on demand, 69 min (per-second billing) | **2.14** |
| EBS 200 GB gp3 for 69 min | 0.03 |
| Bedrock from the instance (2,770 calls: reward verification, evaluators, dev scoring) | 0.32 |
| Bedrock locally (444 calls: held-out evaluation, leak test) | 0.08 |
| S3 transfer to the local machine (29 MB) | < 0.01 |
| **RL-P2 total** | **≈ $2.58 of the $30 cap** |
| Cumulative Paper 3 | ≈ $3.99 |

These are ledger costs (tokens × snapshot prices) plus GPU time × on-demand price. Check them
against Cost Explorer after about 24 h.

## 7. Remaining AWS resources and recurring costs

| Resource | State | Recurring cost |
|---|---|---|
| EC2 instance, its EBS volume, idle alarm | **deleted** (teardown verified: 0 instances, 0 alarms, 0 volumes tagged) | none |
| S3 bucket `ragfailbench-p3-rl-<account>-use1` | kept: 214 objects, **3.25 GB** (checkpoints, adapters, logs, rollouts, code bundles) | **≈ $0.075 / month**; old versions expire after 30 days |
| IAM role + instance profile, security group | kept (for RL-P3) | none |
| CloudWatch log group `/ragfailbench/p3-rl` | kept, empty | none |
| AWS Budgets budget `ragfailbench-p3-rl-RL-P2` | kept, without notifications | none (the first budgets are free) |

The other project's `c7g.medium` was not touched.

## 8. Failures, deviations and risks

**Failures and fixes:**
1. **Wheel build** failed on the first launch attempt (the local venv has no `pip`). No
   instance was started; fixed with `uvx --from pip pip wheel`.
2. **Silent evaluator failure** (§5); fixed and covered by tests.

**Deviations from the runbook:**
- setup mode with steps driven via SSM, instead of one job;
- deployment of the working tree plus one patch, instead of a clean commit (both recorded);
- the optional g5 profiling was skipped.

**Risks for full-scale GRPO:**
- **noisy, sparse reward:** 8 prompts per step; per-step reward s.d. is large;
- **low GPU utilisation (≈ 51%):** fix with asynchronous verification or larger batches before
  scaling;
- **validity is dominated by deterministic failures** (length ratio, answer present): an
  optimised prompt (B01) may fix much of it more cheaply, which is the GEPA risk;
- **partial evidence stays weak** for 7B (20–22% valid);
- **small training set** (729 prompts; expansion plan prepared, §10);
- **held-out judges agree closely with the training judges** on judge-level decisions, so the
  human audit remains necessary.

## 9. Is full-scale GRPO justified?

**Not yet as a full programme; yes as a staged, compute-matched next step.**

The pilot shows:
- the infrastructure works: memory fits; ≈ $0.031 / step; checkpoint resume; outage masking;
  leak detection; held-out evaluation;
- a full 400-step run costs only about $12–15 per seed in GPU + verification;
- but there is no evidence yet that GRPO improves generation: held-out +3.3 pp, CI including 0,
  after 30 steps.

**Recommended RL-P3a:** approve before running; estimated **$35–55**.
1. Expand the training data (+250–300 verified QA, ≈ $1; §10).
2. Implement asynchronous verification (target GPU utilisation > 75%).
3. Run in parallel on the same dev subset:
   - **B01** prompt optimisation (GEPA-style, ≈ 1,000 rollouts);
   - **B05** best-of-N (N = 4 / 8);
   - **one 7B GRPO run** (B02, G 8, about 200 steps).
4. **Go / no-go for the full 3-seed programme:**
   - B02 or B03 must beat B01 and matched-cost B05 on **held-out valid-and-effective rate** by
     ≥ 10% relative, with the 95% CI excluding 0;
   - with no rise in the held-out reward-hacking rate.

   Otherwise, report that prompt optimisation / best-of-N suffices (a valid negative RQ2 result).

## 10. Training-data expansion plan for RL-P3 (prepared, not executed)

- **Source:** **325** Paper 1 corpus pages not used by train, dev, P2 or calibration have
  usable chunks (3,589 chunks): person 107, historical event 97, location 54, organization 35,
  science / technology 32.
- **Generation:** **2 chunks per page on 200 pages (400 candidates)**, stratified by category
  and difficulty. Generator: **gemma-3-27b**, the best QA generator in P2 (75% valid), Paper 1
  QA prompt v3, temperature 0.2.
- **Verification:**
  - Paper 1 rules + answer-uniqueness check;
  - the two training judges (deepseek, gpt-oss) with the fail-closed AND rule;
  - evaluator nova-lite with lexical scoring (as in P2).

  Expected ≈ 300 valid at a P2-like 75% rate.
- **Isolation:** new pages only; the `rl_data.py` isolation checks are extended (page and
  question overlap with dev, calibration and P2 = 0); manifest with sha256.
- **Cost:**
  - estimated **≈ $0.6–1.0** (P2: $0.0013 per valid QA, generation and verification);
  - cap **$2** under a separate data phase ledger;
  - no GPU.
- **Approval needed before running.**
