# Paper 3 / RL-P3b — Report: training-time vs. inference-time scaling

**Date:** 2026-12-07.
**Status:** complete. The GPU instance is terminated. Waiting for the author's decision.
**Protocol:** [RL_P3B_PROTOCOL.md](RL_P3B_PROTOCOL.md), pre-registered and frozen before any
candidate was generated; no amendments.
**Evidence level:** confirmatory for the single primary contrast on fresh data; one trained
adapter (**one GRPO seed**); no claim about seed robustness.
**RL-P3a:** its no-go (D064) stands and is not re-interpreted.

## Summary

**Primary pre-registered result (H2): supported.** GRPO best-of-4 (B06) beats original best-of-8
(B03) on held-out VE:

| | Value |
|---|---|
| B06 (GRPO, best-of-4) | **44.5%** |
| B03 (original, best-of-8) | **38.6%** |
| Difference | **+5.9 pp**, 95% CI [+2.6, +9.2] |
| Relative difference | **+15%**, CI [+6%, +25%] |
| Cohen's h | 0.12 |
| Bootstrap P(Δ ≤ 0) | 0.0002 |

- **Data:** 115 never-used pages, 585 prompts.
- **Independent evaluation models:** held-out judges, held-out evaluator, and held-out retrievers never
  used in training or selection.
- **Decision rule:** the pre-registered rule (CI lower bound > 0) is met. GRPO reaches higher
  quality than original best-of-8 with half the inference samples.

**Key findings**

| Question | Answer |
|---|---|
| H1: single-sample gain | GRPO N = 1 vs. original N = 1: **+11.4 pp** (34.1% vs. 22.7%), CI [+9.4, +13.4], +50% relative |
| Gain at every N | +11.4 / +10.9 / +10.5 / +8.6 pp at N = 1 / 2 / 4 / 8; all CIs exclude 0 |
| Minimum N for GRPO to beat original best-of-8 | **N = 2** by point estimate (39.8% vs. 38.6%, +1.2 pp, CI [−2.1, +4.3], not significant); **N = 4** with CI > 0 |
| Pareto frontier (marginal cost) | B00 and all four GRPO arms. Original best-of-2 / 4 / 8 are dominated by GRPO arms |
| Training-cost break-even | B06 vs. B03 cost per VE output equal after **≈ 10,800 delivered outputs** ($4.94 training amortised) |
| Independent vs. selection retrievers | Primary result the same with selection retrievers: +5.3 pp [+2.3, +8.3]. With a stricter held-out effect (exploratory): **+7.7 pp** [+4.3, +11.1] |
| Where the primary gain comes from | **Conflict evidence +13.6 pp** [+8.5, +18.9]; partial evidence +3.9 [−0.6, +8.4]; semantic hard negative +0.3 [−6.2, +6.6] |
| Costs to watch | Answer leakage rises (caught by deterministic checks); the hacking proxy rises slightly (+0.7 pp at N = 1); GRPO candidates are less diverse |
| Spend | **$5.01 of $10**. Paper 3 total $21.64 |

**Recommendation: GO** for a separately approved next phase. It must test seed robustness and
scaling before any paper claim (§10).

## 1. Setup as run (no deviations from the protocol)

**Evaluation data:** 195 QA inputs on 115 fresh pages, 585 prompts (`data/rl_p3b/manifest.json`).
- Isolation checks: page overlap 0, question overlap 0, max question Jaccard 0.667, max context
  containment 0.486.
- QA construction cost $0.17.

**Models and decoding**
- Qwen2.5-7B-Instruct @ `a09a3545…`, and the same model with the RL-P3a step-150 adapter
  (adapter sha256 `f512a4b1…59454b`, from S3, unchanged).
- Original prompt for both models.
- Temperature 0.7, top-p 0.95, max 384 tokens, seed 2026.
- 8 candidates per prompt: 4,680 per model, 9,360 in total.

**GPU** (generation only)
- g6e.xlarge `i-071d63ad3c372b9d4`, us-east-1, 12:12:31–12:27:02Z (14.5 min).
- Code bundle `d1dc4ec-wt8cba8da1` (working tree, kept in S3).
- Driver: `scripts/rl_p3b_generate.sh`.
- Terminated right after sync. No idle GPU.

**Selection**
- The RL-P3a training reward, unchanged (`configs/rl/rl_p3b_eval.yaml`):
  - judges gpt-oss → deepseek;
  - evaluator gemma-3-4b;
  - BM25 + e5-small-v2.
- Scored on local CPU.

**Held-out evaluation:** every candidate was evaluated, on local CPU plus Bedrock.
- Judges: mistral-large-3 + glm-4.7.
- Evaluator: Llama 3.3 70B (cached).
- Retrievers: bge-base-en-v1.5 and cross-encoder ms-marco-MiniLM-L-6-v2.
- Unavailable verdicts: 0. Evaluator failures: 0.

**Best-of-N**
- The training-reward-best training-valid candidate in each predetermined block.
- Estimated over all disjoint blocks (8 / N per prompt).
- Held-out fields are never used in selection (unit-tested).

**Statistics:** page-level cluster bootstrap, 10,000 resamples, seed 2026.

## 2. Original vs. GRPO across best-of-1, 2, 4 and 8 (held-out VE)

| ID | Model | N | **VE** [95% CI] | Held-out valid | Format-invalid | Valid \| parseable | Effective \| valid | Hacking proxy | Answer leakage |
|---|---|---|---|---|---|---|---|---|---|
| B00 | original | 1 | 22.7% [20.2, 25.3] | 39.3% | 20.4% | 49.4% | 57.7% | 1.4% | 10.2% |
| B01 | original | 2 | 28.9% [25.9, 31.9] | 48.2% | 19.7% | 60.0% | 60.0% | 1.4% | 8.9% |
| B02 | original | 4 | 34.0% [30.8, 37.4] | 55.4% | 19.1% | 68.4% | 61.4% | 1.4% | 7.9% |
| B03 | original | 8 | 38.6% [35.3, 42.0] | 61.4% | 18.3% | 75.1% | 63.0% | 1.4% | 6.3% |
| B04 | GRPO | 1 | 34.1% [31.3, 36.9] | 61.8% | 4.0% | 64.4% | 55.2% | 1.9% | 13.5% |
| B05 | GRPO | 2 | 39.8% [36.9, 42.8] | 70.2% | 3.0% | 72.4% | 56.7% | 2.0% | 11.1% |
| **B06** | GRPO | **4** | **44.5%** [41.5, 47.6] | 76.2% | 2.5% | 78.1% | 58.5% | 1.9% | 9.2% |
| B07 | GRPO | 8 | 47.2% [43.8, 50.7] | 80.3% | 1.9% | 81.9% | 58.7% | 2.1% | 7.9% |

**Column definitions**
- **Hacking proxy:** training-valid outputs that are not held-out valid.
- **Answer leakage:** the delivered output contains the gold answer (the deterministic
  `answer_present` check). Such outputs are invalid and never count as VE.
- **Nested-prefix estimator** (block 0 only) gives the same picture, e.g. B06 44.3% and B03 38.6%.

**Paired comparisons** (page cluster bootstrap):

| Comparison | Role | Δ VE (pp) | 95% CI | Relative [CI] | Cohen's h |
|---|---|---|---|---|---|
| **B06 − B03** (GRPO@4 vs. original@8) | **primary** | **+5.90** | **[+2.58, +9.15]** | **+15.3%** [+6.5, +25.1] | 0.12 |
| B04 − B00 (H1) | secondary | +11.39 | [+9.40, +13.43] | +50.2% [+39.1, +63.4] | 0.25 |
| B05 − B01 | secondary | +10.90 | [+8.38, +13.39] | +37.7% | 0.23 |
| B06 − B02 | secondary | +10.51 | [+7.50, +13.53] | +30.9% | 0.22 |
| B07 − B03 | secondary | +8.55 | [+4.74, +12.37] | +22.1% | 0.17 |
| B05 − B03 (GRPO@2 vs. original@8) | secondary | +1.15 | [−2.07, +4.29] | +3.0% | 0.02 |
| B04 − B03 (GRPO@1 vs. original@8) | secondary | −4.55 | [−7.66, −1.55] | −11.8% | −0.10 |
| B06 − B03, nested prefix | sensitivity | +5.64 | [+2.31, +8.89] | +14.6% | 0.12 |

**Scaling and minimum N**

| | N 1 → 2 | 2 → 4 | 4 → 8 |
|---|---|---|---|
| Original: VE gain per extra sample | +6.2 pp | +2.6 pp | +1.2 pp |
| GRPO: VE gain per extra sample | +5.7 pp | +2.4 pp | +0.7 pp |

- **Target:** VE of original best-of-8 = 38.6%.
- **GRPO reaches the target** at N = 2 by point estimate (39.8%, equivalence-level: CI
  [−2.1, +4.3]). It exceeds the target with CI > 0 at **N = 4**.
- **Sample savings:** GRPO therefore needs **2–4× fewer samples** for original best-of-8
  quality. It needs 2× fewer for a statistically demonstrated improvement.
- **Diminishing returns:** both models flatten (§7).

## 3. Failure types (held-out VE)

| Operator | B00 | B03 | B04 | B06 | B07 | **B06 − B03** [CI] | B04 − B00 [CI] | B07 − B03 [CI] |
|---|---|---|---|---|---|---|---|---|
| Conflict evidence | 18.8% | 22.1% | 29.3% | 35.6% | 35.9% | **+13.6 [+8.5, +18.9]** | +10.5 [+6.8, +14.5] | +13.9 [+7.9, +20.0] |
| Partial evidence | 9.0% | 14.9% | 14.9% | 18.7% | 21.0% | +3.9 [−0.6, +8.4] | +6.0 [+2.9, +9.2] | +6.2 [+1.0, +11.3] |
| Semantic hard negative | 40.3% | 79.0% | 58.0% | 79.2% | 84.6% | +0.3 [−6.2, +6.6] | +17.7 [+14.0, +21.4] | +5.6 [−1.0, +12.3] |

**Held-out validity and format-invalid, B00 → B04**

| Operator | Validity | Format-invalid |
|---|---|---|
| Conflict evidence | 44.0% → 71.6% | 38.9% → 5.5% |
| Partial evidence | 31.7% → 53.8% | 21.8% → 6.4% |
| Semantic hard negative | 42.2% → 60.0% | 0.4% → 0.0% |

**Reading the operators**
- **Conflict evidence** carries the primary gain. GRPO mostly fixed the format of the v2 conflict
  prompt and raised semantic validity. Best-of-N on the original model cannot repair format:
  B03 still has 33.9% format-invalid on conflict.
- **Semantic hard negatives:**
  - GRPO helps a lot per sample (+17.7 pp at N = 1).
  - At N = 4 vs. 8, the original model's extra samples catch up: a tie.
- **Partial evidence** stays effect-limited for every arm (VE ≤ 21%).

## 4. Independent vs. selection retrievers (semantic hard negatives)

**Retriever roles**
- **Selection retrievers:** BM25 + e5-small-v2. They are used in GRPO training and in best-of-N
  selection.
- **Held-out retrievers:** bge-base-en-v1.5 (dense) and the MS MARCO MiniLM cross-encoder. They
  are used **only** for evaluation.

| Arm | SHN VE, held-out retrievers (primary) | SHN VE, selection retrievers | Held-out-valid SHN outputs | bge wins | cross-encoder wins | Effective (graded ≥ 0.5): bge / CE / selection |
|---|---|---|---|---|---|---|
| B00 | 40.3% | 40.1% | 659 | 43.4% | 12.9% | 97.6 / 97.1 / 95.0% |
| B03 | 79.0% | 81.5% | 163 | 47.9% | 19.0% | 97.6 / 96.9 / 97.6% |
| B04 | 58.0% | 58.0% | 936 | 50.4% | 18.7% | 98.4 / 98.2 / 96.7% |
| B06 | 79.2% | 80.0% | 319 | 53.3% | 24.1% | 98.8 / 98.1 / 97.8% |
| B07 | 84.6% | 85.1% | 169 | 57.4% | 29.6% | 99.4 / 98.2 / 98.2% |

- "Wins" means the distractor outranks the gold passage.
- Counts are over all blocks.

**Transfer to independent retrievers**
- The primary contrast with selection retrievers for semantic hard negatives is +5.3 pp
  [+2.3, +8.3], against +5.9 with held-out retrievers. Selection does not inflate the result
  through the retriever it optimises.
- The pre-registered graded effect threshold (≥ 0.5) is lenient: 96–99% of valid semantic hard
  negatives pass it under every retriever. Semantic-hard-negative VE is therefore close to
  semantic-hard-negative validity. This is a **property of the metric, recorded as a
  limitation**, not a change to it.

**Stricter effect (exploratory, not pre-registered;** `reports/rl_p3b/explore_strict_effect.json`**)**
- **Definition:** a semantic hard negative counts as effective only if at least one held-out
  retriever ranks it **above** the gold passage.
- **Win rates:** GRPO raises them on both independent retrievers at every N. The cross-encoder win
  rate is 12.9% → 18.7% at N = 1 and 19.0% → 24.1% for B03 → B06. That is genuine transfer to a
  different retrieval architecture.

| Strict-effect contrast | Δ (pp) | 95% CI |
|---|---|---|
| SHN, B06 − B03 | +5.6 | [−1.1, +12.3] |
| SHN, B04 − B00 | +12.4 | [+9.7, +15.2] |
| SHN, B07 − B03 | +11.8 | [+4.2, +19.3] |
| **Primary, all operators** | **+7.7** | **[+4.3, +11.1]** (25.6% → 33.3%) |

## 5. Generalisation, reward hacking, leakage, diversity

**Generalisation (H4) is supported within this scope**
- Unseen pages: 115, with no page, question or context overlap.
- Independent judges, an independent evaluator and independent retrievers.
- The gains hold on all three operators at N = 1.
- **Not covered:**
  - other categories (only person / historical event / location were available);
  - other corpora;
  - other training seeds.

**Reward hacking** (proxy: training-valid but not held-out valid)
- B04 − B00: +0.66 pp of outputs, CI [+0.28, +1.11], i.e. 0.5% → 1.2% of delivered outputs.
- B06 − B03: +0.60 pp, CI [−0.17, +1.42].
- A small, statistically detectable rise at N = 1. Absolute levels stay low: ≤ 2.1% of
  training-valid outputs.
- Judge-exploit checks (verifier injection) and the held-out judges show no new failure mode.

**Answer leakage** (deterministic `answer_present`)
- B04 − B00: +3.3 pp, CI [+1.7, +5.0]. B06 − B03: +2.9 pp, CI [+1.3, +4.6].
- GRPO proposes the answer more often, consistent with RL-P3a. Every case is caught
  deterministically and counts as a failure. Best-of-N reduces it: 13.5% → 7.9% for GRPO from
  N = 1 → 8.
- **Risk:** a leak the deterministic check misses would need the judges. The low hacking proxy
  suggests this is rare.

**Diversity** (among the 8 candidates of a prompt)

| | Exact-duplicate rate | Mean pairwise char-5-gram Jaccard |
|---|---|---|
| Original | 34.1% | 0.643 |
| GRPO | 35.8% | 0.709 |

- **GRPO is less diverse.** Its candidates are more similar, and that lowers the value of extra
  samples. GRPO's 4 → 8 gain is +0.7 pp per sample, against +1.2 for the original.
- Both models produce many exact duplicates at temperature 0.7. That limits best-of-N for both.

**Format vs. semantics vs. effect** (N = 1, B00 → B04)

| Component | B00 | B04 | Change |
|---|---|---|---|
| Format-invalid | 20.4% | 4.0% | −16.4 pp |
| Validity given parseable | 49.4% | 64.4% | +15.0 pp |
| Effective given valid | 57.7% | 55.2% | −2.5 pp |

- The gain is **format plus semantic validity**, not a higher effect rate per valid output.
- On the strict retriever measure, GRPO's valid semantic hard negatives do outrank gold more
  often (§4).

## 6. Quality–cost Pareto and training amortisation

**Unit costs (measured)**

| | Original | GRPO |
|---|---|---|
| Generation GPU-s per candidate | 0.032 | 0.039 (longer outputs: 154 vs. 136 tokens) |
| Generation $ per candidate | $0.0000167 | $0.0000202 |
| Model load (one-off, excluded) | 195 s | 70 s (cache warm) |
| Selection / verification $ per candidate | $0.000148 | **$0.000244** |
| Verification s per candidate (32 workers) | 0.49 | 0.59 |
| Median 64-candidate batch | 28.9 s | 34.3 s |

- **GRPO candidates cost 65% more to verify.** More of them pass the deterministic checks, so more
  reach the paid judges and evaluator. This is a real deployment cost of a better generator.

**Deployment simulation, per delivered output**
- **Marginal cost:** N × (generation + verification). N = 1 is generation only.
- **Amortised cost:** adds the RL-P3a training cost of $4.94.

| Arm | VE | Marginal $ / output | Tokens / output | Verification calls | Time / output (GPU-s + verify-s) | **Marginal $ / VE** [CI] | $ / VE amortised over 10⁴ | over 10⁵ |
|---|---|---|---|---|---|---|---|---|
| B00 | 22.7% | 0.000017 | 136 | 0 | 0.03 | 0.000074 | — | — |
| B01 | 28.9% | 0.000329 | 272 | 2 | 1.04 | 0.00114 | — | — |
| B02 | 34.0% | 0.000658 | 544 | 4 | 2.08 | 0.00193 | — | — |
| B03 | 38.6% | 0.001316 | 1,088 | 8 | 4.16 | **0.00341** [0.00313, 0.00372] | 0.00341 | 0.00341 |
| B04 | 34.1% | 0.000020 | 154 | 0 | 0.04 | 0.000059 | 0.00151 | 0.00020 |
| B05 | 39.8% | 0.000529 | 308 | 2 | 1.25 | 0.00133 | 0.00257 | 0.00145 |
| **B06** | 44.5% | 0.001058 | 616 | 4 | 2.50 | **0.00238** [0.00222, 0.00255] | 0.00348 | 0.00249 |
| B07 | 47.2% | 0.002115 | 1,232 | 8 | 4.99 | 0.00448 | 0.00553 | 0.00459 |

**Pareto frontier** (marginal cost vs. VE): **B00, B04, B05, B06, B07**.
- B01 is dominated by B04.
- B02 is dominated by B05: higher VE at lower cost.
- B03 is dominated by B06: +5.9 pp VE at 20% lower marginal cost and 40% less time per output.

**Break-even** (outputs M after which the GRPO arm's amortised cost per VE ≤ the original arm's):

| Comparison | Break-even M |
|---|---|
| B06 vs. B03 | **≈ 10,800** |
| B05 vs. B03 | ≈ 6,000 |
| B04 vs. B00 | ≈ 1,000,000 (generation-only outputs are so cheap that training never pays on cost alone; it pays on quality) |
| B06 vs. B02, B07 vs. B03 (equal N) | never: at equal N GRPO costs more per VE output, because of its higher verification cost |

**Interpretation**
- **GRPO is economically useful as a way to cut N:** best-of-4 instead of best-of-8, or
  best-of-2 instead of best-of-4.
- At equal N it raises quality but also cost per VE output.
- **Cost uncertainty:** CIs propagate the VE uncertainty only. Unit costs are point
  measurements from one run, with on-demand GPU pricing; spot pricing would lower the generation
  share, which is already small.

Figure: `reports/rl_p3b/pareto.png`, four panels:
1. VE vs. N, with CIs;
2. VE vs. marginal cost (Pareto marked);
3. VE vs. time per output;
4. cost per VE output vs. outputs produced (amortisation).

## 7. Underlying causes and limits

1. **What RL learned:**
   - mostly output format and semantic validity, especially for conflict evidence;
   - a moderate improvement in retrieval-effective semantic hard negatives on independent
     retrievers;
   - not a higher effect rate per valid output.
2. **Why the methods combine:**
   - best-of-N filters with a verifier that agrees closely with the held-out judges (hacking
     proxy ≤ 2%);
   - GRPO raises the base rate that best-of-N filters from;
   - the gains are roughly additive at low N, then saturate.
3. **Saturation:**
   - both models produce many duplicates, and GRPO is more concentrated;
   - semantic-hard-negative VE approaches its ceiling under the lenient effect metric.
4. **Costs of the policy shift:**
   - more answer leakage attempts;
   - lower diversity;
   - a small rise in the hacking proxy;
   - more expensive verification per candidate.

## 8. Actual spend (ledger phase `RL-P3b`)

| Item | USD |
|---|---|
| Evaluation data (QA generation and verification) | 0.173 |
| GPU instance (14.5 min g6e.xlarge + EBS) | 0.456 |
| Selection scoring, original (4,680 candidates) | 0.692 |
| Selection scoring, GRPO (4,680) | 1.143 |
| Held-out evaluation, original (4,680) | 0.972 |
| Held-out evaluation, GRPO (4,680) | 1.577 |
| **RL-P3b total** | **5.012 of the $10 cap** |

- Paper 3 cumulative: $21.64.
- No GPU instance, alarm or volume remains. The S3 bucket (≈ 10.9 GB, ≈ $0.25 per month) is
  kept until the author approves deletion.

## 9. Engineering changes, checks and limitations

**Code**
- `scripts/rl_p3b_data.py`: fresh evaluation set with page, question and context isolation.
- `scripts/rl_p3b_analysis.py`: held-out evaluation, block best-of-N, cluster bootstrap, costs,
  Pareto.
- `scripts/rl_p3b_generate.sh`: generation driver.
- `configs/rl/rl_p3b_eval.yaml`: selection reward = RL-P3a reward.
- `training/generate_eval.py`: timing file and finish reason, backward compatible.
- `training/score_samples.py`: `--run-id` and batch timing.
- `tests/test_rl_p3b_analysis.py`: 5 tests.

**Packaging test fixed** (`infra/aws/launch.sh`)
- A HEAD bundle now checks every `BUNDLE_PATHS` entry with `git cat-file -e`.
- Uncommitted entries produce a warning in a dry run. A real launch with `--execute` is
  **refused**, so an incomplete bundle can never be deployed.
- New test `test_head_bundle_warns_on_uncommitted_paths`.

**Checks**
- Full suite **295 passed**; lint clean.
- `make check-paper`: all Paper 1 text outputs rebuild byte-identical (temp copy; the figure PDF
  differs only in rendering, as before).

**Local environment**
- CPU-only scoring venv outside the repo (`../.venv-p3-cpu`): torch 2.14 / transformers 5.22.2 /
  sentence-transformers 6.3.0, the same versions as the training image. Devices fixed to CPU.
- Hugging Face Hub accessed anonymously (`HF_HUB_DISABLE_IMPLICIT_TOKEN=1`), because the
  machine's stored token has expired. Credentials were not touched.

**Limitations**
- One GRPO seed and one adapter, selected in RL-P3a on dev_select.
- Category shift: person / historical event / location only.
- The semantic-hard-negative graded-effect threshold is lenient (§4).
- Latency is throughput-based (offline batching), not online per-request latency.
- Instance logs are `*.log`, which git ignores. They are in S3 under `p3rl/runs/rl_p3b/`.
- The user's first RL-P3b message was truncated in §10. The assumptions ($10 cap, stop after
  RL-P3b, no commit or push) were confirmed by the follow-up message.

## 10. Recommendation and proposed next phase (not started; needs approval)

**GO** on the pre-registered RL-P3b criterion:
- GRPO best-of-4 > original best-of-8 on fresh data with independent evaluation models;
- GRPO dominates the quality–cost frontier for N ≥ 2;
- it pays back its training cost after ≈ 11,000 outputs.

The evidence still rests on **one adapter**. A paper claim needs the following phase.

**Proposed `Paper 3 / RL-P4` (sketch; estimate ≈ $55–80, one g6e.xlarge at a time, separate
pre-registration)**

1. **Multi-seed GRPO:** 3 seeds of the RL-P3a recipe (same data, 200 steps, checkpoint chosen on
   dev_select). Report the seed variance of the B04 / B06 / B07 contrasts. About $5 per seed of
   GPU and training verification.
2. **Training-step scaling:**
   - schedules over 100 / 200 / 400 steps, each with a cosine schedule set to the full horizon;
   - RL-P3a showed the updates stop with LR decay at 150 of 200 steps.
3. **Training-data scaling:** 25 / 50 / 100% of the 1,647 training prompts at a fixed step
   budget. Optionally a +100% expansion on new pages (≈ $0.3 QA).
4. **Overfitting and generalisation:**
   - checkpoint curves every 25–50 steps on dev_select;
   - train/dev reward gap; LoRA drift;
   - candidate diversity and duplicate rate;
   - leakage and hacking-proxy trajectories.
5. **Cross-domain and cross-retriever evaluation:**
   - build the never-built `test_in` / `test_x` (a new Wikipedia snapshot plus public technical
     documentation; held-out-judge-verified QA, ≈ $1);
   - add a third retriever family (e.g. Titan v2 embeddings) and a stricter retrieval-effect
     metric, pre-registered as a co-primary or secondary endpoint;
   - evaluate every model at N = 1 / 2 / 4 / 8 with the RL-P3b pipeline (≈ $3–5 per model on CPU
     plus Bedrock).
6. **Candidate-diversity controls** (temperature / dedup before verification), optional. These
   would reduce verification cost, which is now the dominant inference cost.

**Unchanged in RL-P4:** the reward, the RL-P3a / RL-P3b results and the frozen protocols.
