# Paper 3 / RL-P3b — Pre-registered protocol: training-time vs. inference-time scaling

**Written:** 2026-12-07, after the evaluation set was built and frozen
(`data/rl_p3b/manifest.json`), before any candidate was generated. Changes after this point are
logged as amendments with reasons. Thresholds and selection rules are not changed.

**What does not change**
- The RL-P3a **no-go stands** ([RL_P3A_REPORT.md](RL_P3A_REPORT.md), D064). RL-P3b neither
  re-tests nor re-interprets that gate.
- The RL-P3a finding that motivates this phase (GRPO + best-of-4 at 48.1% vs. best-of-8 at 39.0%,
  D065) was exploratory. RL-P3b tests it as a **new** hypothesis on new data.

**Evidence level:** a single trained adapter (one GRPO seed), so this phase makes **no claim about
robustness across training seeds**.

## 1. Hypotheses

| ID | Hypothesis | Test |
|---|---|---|
| H1 | GRPO improves single-generation quality | VE(B04) − VE(B00), secondary |
| **H2** | GRPO reduces the inference-time samples needed for a quality target | **primary:** VE(B06, GRPO best-of-4) − VE(B03, original best-of-8); plus the minimum N (secondary) |
| H3 | GRPO + best-of-N gives a better quality–cost trade-off than inference-time scaling alone | Pareto frontier, cost per VE output, break-even, secondary |
| H4 | The gains generalise to unseen documents, independent judges and independent retrievers | by design: fresh pages, held-out judges / reader / retrievers; transfer analysis, secondary |

## 2. Evaluation data (frozen)

- **Size:** 195 verified QA inputs on **115 Paper 1 pages never used before**, 585 prompts (3
  operators each).
  - Files: `data/rl_p3b/eval_prompts_B00.jsonl`, sha256 `3b20408c…1fb462`.
  - Inputs: `eval_inputs.jsonl`, sha256 `41335dfc…72da1`.
- **Never used by:** GRPO training, prompt optimisation, checkpoint selection, reward /
  verifier calibration, P2 screening, or the RL-P3a expansion or evaluation (all 200 pages
  picked by the expansion are excluded).
- **Isolation** (`scripts/rl_p3b_data.py freeze`):

  | Check | Result |
  |---|---|
  | Page overlap with every earlier split | 0 |
  | Exact question overlap | 0 |
  | Maximum question token Jaccard vs. train / dev | 0.667 (limit 0.8) |
  | Maximum context char-5-gram containment vs. train / dev passages | 0.486 (limit 0.8) |

- **QA construction:** identical to the RL-P3a expansion. 250 candidates gave 195 accepted
  (78%), at $0.17.
- **Known shift:** only the categories still unused remain, namely person (106), historical event
  (73) and location (16). There are no science / technology or organisation / product pages,
  because the expansion used them up. This limits the generalisation claim to these categories.
- The Paper 3 test split (`test_in` / `test_x`) was never built and is not used.

## 3. Configurations

- **Models:**
  - "original" = Qwen2.5-7B-Instruct @ `a09a3545…`;
  - "GRPO" = the same model plus the **RL-P3a step-150 LoRA adapter, unchanged**.
- **Fixed for this phase:**
  - no new checkpoint, no training, no reward change;
  - the original prompt (`B00` set) for every arm.
- **Decoding** (identical for both models): temperature 0.7, top-p 0.95, max 384 tokens, seed 2026.
- **Candidates:** 8 per prompt (indices 0–7), so each model has 585 × 8 = 4,680 candidates.

| ID (`RL-P3b/…`) | Model | N |
|---|---|---|
| B00 | original | 1 |
| B01 | original | best-of-2 |
| B02 | original | best-of-4 |
| B03 | original | best-of-8 |
| B04 | GRPO | 1 |
| B05 | GRPO | best-of-2 |
| B06 | GRPO | best-of-4 |
| B07 | GRPO | best-of-8 |

**Blocks.** The 8 candidates of a prompt are split into predetermined disjoint blocks of size N:
{0}, {1}, … for N = 1; {0,1}, {2,3}, … for N = 2; {0–3}, {4–7} for N = 4; {0–7} for N = 8. Blocks
are nested across N.
- **Primary estimator:** the arm's VE for a prompt is the mean over its 8 / N blocks of the
  selected output's VE. That is the expected quality of one delivered output, estimated with all
  8 candidates for every N.
- **Sensitivity check:** block 0 only (nested prefix).

**Selection rule** (identical for every arm, the same as RL-P3a):
- The output is the candidate with the **highest training reward among training-valid
  candidates** in the block. Ties go to the lower index.
- If no candidate in the block is training-valid, the lowest-index candidate is delivered and
  evaluated as it is.
- **The selection signal** is the RL-P3a GRPO training reward, unchanged
  (`configs/rl/rl_p3b_eval.yaml`):
  - training judges gpt-oss → deepseek;
  - reader gemma-3-4b;
  - semantic-hard-negative effect from **BM25 + e5-small-v2** (the "selection retrievers").
- **Held-out isolation:** held-out judges, reader and retrievers are never visible to selection.
  `pick()` reads only `train_valid` and `train_reward` (unit-tested).

## 4. Held-out evaluation (independent of training and selection)

| Component | Held-out instrument |
|---|---|
| Validity | deterministic checks + **both** held-out judges (mistral-large-3, glm-4.7), as in RL-P3a |
| Effect, semantic hard negative | **held-out retrievers:** BAAI/bge-base-en-v1.5 (dense bi-encoder) and cross-encoder/ms-marco-MiniLM-L-6-v2 (cross-encoder, a different architecture). Graded effect (as in training) averaged over the two; same pool (50 other evaluation passages) |
| Effect, partial / conflict evidence | held-out reader Llama 3.3 70B (as in RL-P3a); reader results cached so re-analysis is deterministic |
| **VE (primary metric)** | held-out valid **and** held-out effect ≥ 0.5 |

**Run conditions**
- Every candidate of both models is evaluated, at about $1.7. Arm metrics are computed on the
  selected outputs.
- Retrieval and scoring run on CPU (local, `device="cpu"`; local GPUs are never used).
- **Reported separately:**
  - semantic-hard-negative VE with the **selection** retrievers (BM25 + e5), not the primary
    metric;
  - win and effective rates for each held-out retriever.

## 5. Statistics

- **Unit:** the page (115 clusters). Rates are prompt-weighted. 95% CIs come from a **page-level
  cluster bootstrap** of paired differences: 10,000 resamples, seed 2026, percentile intervals.
  All prompts and candidates of a page move together. Arms share the same prompts.
- **Reported for each comparison:**
  - absolute pp;
  - relative difference (with bootstrap CI);
  - Cohen's h;
  - bootstrap P(Δ ≤ 0).
- **Primary (confirmatory, one test):**

  > **H2: VE(B06) − VE(B03).** Supported **iff the 95% CI lower bound is > 0.** The relative
  > difference is reported but not thresholded.

- **Secondary (pre-specified, unadjusted 95% CIs, reported as secondary):**
  - **H1:** B04 − B00.
  - **Same-N contrasts:** B05 − B01, B06 − B02, B07 − B03.
  - **Fewer samples:** B05 − B03, B04 − B03.
  - **Primary contrast broken down:**
    - per operator;
    - nested-prefix estimator;
    - with the selection retrievers for semantic hard negatives.
  - **Minimum N:** the smallest N for which GRPO's VE ≥ VE(B03) (point estimate), and the
    smallest N with CI lower bound > 0.
  - **Marginal gain:** VE gain per extra sample for each model.
  - **Decomposition:** format-invalid, held-out validity given parseable, effect given valid.
  - **Leakage:** answer-leakage rate (deterministic `answer_present`).
  - **Hacking proxy:** training-valid but not held-out valid, among selected outputs.
  - **Diversity:** exact-duplicate rate and mean pairwise char-5-gram Jaccard among a prompt's
    candidates.
- **Not claimed:**
  - robustness across training seeds;
  - categories outside person / historical event / location;
  - other corpora.

## 6. Costs and latency

**Experimental cost** (actual, shared ledger, phase `RL-P3b`) is reported separately from the
**simulated deployment cost** of each configuration.

**Deployment simulation, per delivered output**
- **Generation:** N × measured GPU-seconds per candidate × $1.861/h (g6e.xlarge on demand), from
  `generate_seconds` / outputs, excluding model load (reported separately).
- **Verification / selection:** N × measured training-reward cost per candidate (ledger run
  `rl_p3b_selection_<model>`). This includes rejected candidates and retries. N = 1 needs no
  selection, so it is charged generation only; the "N = 1 with verification" variant is also
  reported.
- **One-time GRPO training:** $4.94 (RL-P3a: GPU $3.49 + training verification $1.45),
  amortised over 10⁴, 10⁵ and 10⁶ outputs.
- **Break-even:** M at which GRPO-arm cost per VE output ≤ base-arm cost per VE output.
- **Marginal vs. amortised:** marginal inference cost is reported separately from amortised
  total cost.
- **Cost uncertainty:** cost per VE output with the VE CI.
- **Throughput figures:**
  - generated tokens and verification calls per delivered output;
  - GPU-seconds per output;
  - verification seconds per candidate at the fixed concurrency of 32 workers;
  - the median 64-candidate batch latency.
- **Latency limitation:** latency is throughput-based (offline batched vLLM and batched
  verification). Online per-request latency is not measured.

**Pareto analysis:** VE vs. N; VE vs. marginal cost; VE vs. time; cost per VE; the Pareto
frontier on (marginal cost, VE); training amortisation and break-even.

## 7. Infrastructure and budget

- **Budget cap:** **$10** for the phase, ledger phase `RL-P3b`, including the $0.17 data build.
  The estimate is ≈ $5:

  | Item | Estimate |
  |---|---|
  | GPU generation | ≈ $1.2 |
  | Selection scoring | ≈ $1.8 |
  | Held-out evaluation | ≈ $1.8 |

  If the cap cannot support this design, work stops and the author is asked before more is spent.
- **GPU:** one g6e.xlarge, **generation only**: both models, 8 candidates, then sync to S3 and
  **terminate immediately**. Dead-man switch 2 h; idle alarm.
- **Scoring:** all scoring and evaluation run locally on CPU, so there is no idle GPU (RL-P3a
  lesson).
- **Unchanged:** no IAM change, no training, no new checkpoint.
