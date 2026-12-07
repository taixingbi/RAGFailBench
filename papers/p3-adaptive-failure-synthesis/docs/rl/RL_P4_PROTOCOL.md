# Paper 3 / RL-P4 — Protocol: multi-seed training, scaling and generalisation

**Direction:** *Learning to Generate Valid RAG Failures: Training-Time Reinforcement Learning
versus Inference-Time Scaling.*

**Written:** 2026-12-07. §1–§4 (plan, budget, RL-P4a) are **pre-registered before any RL-P4 GPU
run**. §5–§7 (RL-P4b–e) are plans; each is frozen in an amendment at its gate, before its paid
runs. Thresholds are never lowered after results are seen.

**What stays fixed**
- The RL-P3a no-go (D064) and the RL-P3b result (D069) stand unchanged.
- The RL-P3a adapter (seed 2026) is **prior exploratory evidence**. It is not one of the
  RL-P4a confirmatory seeds.
- No claim of seed robustness or cross-domain generalisation is made before the corresponding
  gate.
- RL-P4 introduces no reward change and no larger model.

## 1. Research questions → phases

| RQ | Question | Phase |
|---|---|---|
| RQ1 | Are GRPO gains reproducible across independent training seeds? | **RL-P4a** (gate G-P4a) |
| RQ2 | Step scaling: schedule length vs. checkpoint within a schedule; LR decay vs. saturation vs. reward signal | RL-P4b (G-P4b) |
| RQ3 | Data scaling: 25 / 50 / 100% at a fixed number of optimiser updates | RL-P4c (G-P4c) |
| RQ4 | Overfitting, reward hacking, leakage, diversity collapse, instability | RL-P4d analysis, in **every** phase |
| RQ5 | Generalisation across domains, judges, readers and retriever architectures | RL-P4e (G-P4d, sealed test sets) |
| RQ6 | Does training-time compute consistently cut inference-time compute at equal or better quality? | every phase (best-of-N at N = 1 / 2 / 4 / 8, cost analysis) |

## 2. Run matrix (staged; no full factorial)

| Phase | Runs (Qwen2.5-7B-Instruct @ `a09a3545…`, LoRA r16, RL-P3a recipe) | New GRPO runs | Reuses |
|---|---|---|---|
| **RL-P4a** | seeds **11, 22, 33** × 200 steps × 100% data; checkpoints 30 / 50 / 100 / 150 / 200 (+ step 0) | 3 | step-0 evaluation (base, same settings) from RL-P3a; original-model candidates and scores on the replication set from RL-P3b |
| RL-P4b | seed 11: completed **100-step** and **400-step** cosine schedules; checkpoints every 50 within the 400-step run | 2 | 200-step run = RL-P4a seed 11 |
| RL-P4c | seed 11 × 200 steps on nested **25%** and **50%** subsets (balanced by operator, page-level) | 2 | 100% = RL-P4a seed 11 |
| RL-P4e | no training; final configurations on sealed `test_in` (new in-domain pages) and `test_x` (cross-domain public corpus) | 0 | — |

**Sampling-count arm:** every evaluated model is run at N = 1 / 2 / 4 / 8 with the RL-P3b
block design. All arms use identical selection (training reward only), decoding and evaluators.

## 3. Estimates and budget (shared cap **$80**, ledger phases `RL-P4a` … `RL-P4e`)

**Unit costs measured in RL-P3a / RL-P3b**
- One 200-step 7B run ≈ 100 min GPU (≈ $3.1) plus ≈ 12.5k Bedrock training-verification calls
  (≈ $1.45).
- Final evaluation of one model on 585 prompts × 8 candidates:
  - generation ≈ 4 GPU-min;
  - ≈ 10k selection calls (≈ $1.15);
  - ≈ 8.6k held-out calls (≈ $1.6);
  - three retrievers on local CPU, free.

| Phase | GPU hours | Bedrock calls (≈) | Estimate | Allocation |
|---|---|---|---|---|
| **RL-P4a** | ≈ 5.6 h (3 × 100 min + 3 × 5 min final generation + boot / idle ≈ 20 min) → $10.4 | training 3 × 12.5k; checkpoint scoring + held-out ≈ 15 × 0.7k; final 3 × 18.6k → ≈ 104k | **≈ $23.5** | **$26** |
| RL-P4b | ≈ 5.3 h (100 + 400 steps) → $9.9 | ≈ 37k training + 2 × 18.6k final → ≈ 75k | ≈ $16 | $16 |
| RL-P4c | ≈ 3.5 h → $6.5 | ≈ 25k + 2 × 18.6k → ≈ 62k | ≈ $15 | $16 |
| RL-P4e | ≈ 0.5 h generation → $1 | data build ≈ 3k; ≤ 3 models × 2 sets × ≈ 12k → ≈ 75k | ≈ $16 | $18 |
| Reserve (retries, storage) | | | | $4 |
| **Total** | | | | **$80** |

**Enforcement**
- Application guards: `BudgetGuard` caps per phase (RL-P4a $26) and in total ($101.6 = prior
  $21.64 + $80); `GpuHoursGuard` per run.
- One instance at a time: the launcher refuses when one exists.
- Dead-man switch, 8 h for RL-P4a; idle alarm 30 min.
- The watcher terminates the instance on completion or abort.
- Over budget: drop redundant combinations (e.g. the 25% data arm), never evaluation
  independence. Ask before exceeding the cap.

**Storage:** the S3 artifacts grow by about 3 GB. RL-P4a keeps only the evaluated checkpoints'
adapters.

**Costs reported separately**
- the one-time cost of training **one** deployable adapter (one run);
- the research cost of the multi-seed and scaling programme.

## 4. RL-P4a — pre-registered (frozen before launch)

### 4.1 Training

- **Seeds:** 11, 22, 33. The `--seed` override changes data order, LoRA initialisation and
  rollout sampling.
- **Unchanged from RL-P3a:**
  - config `configs/rl/rl_p4a_7b.yaml` = `rl_p3a_7b.yaml` except run id, phase and caps;
  - training prompts `train_prompts_B00.jsonl` sha256 `4ba021e9…`, unchanged;
  - reward, LoRA r16 / α32, lr 1e-5 cosine with 10 warm-up steps, β 0.02, G 8 × 4 prompts,
    200 steps.
- **Independent runs:** each seed starts from the base model. None starts from any existing
  adapter.
- **Segments:** 30 / 50 / 100 / 150 / 200, with the LR schedule defined over 200 steps. Step 0 is
  the base model; its checkpoint-subset evaluation (same generation settings and seed) is reused
  from RL-P3a.

### 4.2 Early stopping (automated; `training/stability.py`, unit-tested)

- **In training, every logged step:** stop on a non-finite loss or gradient norm, or when the
  10-step mean KL is > 0.5. The KL check is the one RL-P3a's implementation missed (D066).
  Existing guards also apply: GPU / phase budget, masking monitor, max hours.
- **At each checkpoint** (dev_select checkpoint subset, 90 prompts × 2), stop the seed if:
  - held-out VE is ≥ 5 pp below the best earlier checkpoint at two consecutive evaluations;
  - the hacking proxy is > 10%, or more than step 0 + 6 pp;
  - format-invalid is > 50%;
  - the KL window at the checkpoint is > 0.5;
  - a non-finite value was seen.
- **Automation:** the local watcher (`scripts/rl_p4a_watch.sh`) evaluates each checkpoint when
  its samples reach S3 and writes `STOP_EARLY_s<seed>`.
- **Allowed data:** only dev_select. No test or replication data.

### 4.3 Checkpoint selection and final evaluation

- **Checkpoint selection:** per seed, the **RL-P3a rule, unchanged**: the highest held-out VE on
  the dev_select checkpoint subset, ties to the earlier step.
  - Inputs: held-out judges and reader. The semantic-hard-negative effect comes from the
    training retrievers.
  - None of the three held-out retrievers is used.
- **Replication set:** the frozen RL-P3b evaluation set (585 prompts, 115 pages, sha256
  `3b20408c…`).
  - It is never used for training, early stopping or checkpoint selection.
  - It is *not* the sealed final test (RL-P4e).
- **Candidates:** 8 per prompt per selected adapter, with the same decoding as RL-P3b.
- **Original model:** its candidates and selection scores are **reused** from RL-P3b, so the
  design is paired.
- **Selection:** best-of-N with blocks, using the training reward only. Held-out fields are never
  read (unit-tested).
- **Held-out evaluators**
  - Judges: mistral-large-3 + glm-4.7.
  - Reader: Llama 3.3 70B. Judge and reader results are cached.
  - Retrievers: **bge-base-en-v1.5** (dense), **ms-marco-MiniLM-L-6-v2** (cross-encoder) and,
    new, **SPLADE++ (`prithivida/Splade_PP_en_v1`, learned sparse)**, a third architecture and
    family. None is used for training reward, selection, prompt optimisation or checkpoint
    selection.
- **Metrics**
  - **Original VE (primary, unchanged from RL-P3b):** held-out valid and graded semantic-hard-
    negative effect (mean of bge and cross-encoder) ≥ 0.5. For partial / conflict evidence, the
    reader effect.
  - **Strict VE (pre-registered secondary, new):** for semantic hard negatives, held-out valid
    **and** the distractor ranks **above** the gold passage for **≥ 2 of the 3** held-out
    retrievers. Partial / conflict evidence are as in the original metric (already binary
    behavioural tests).
  - Earlier results are **not** recomputed or replaced with the strict metric.
  - Note: the original model's strict-metric values were computed during pipeline validation,
    before launch.
- **Also reported per seed and per N:**
  - validity, format-invalid, answer leakage, hacking share;
  - per-operator VE;
  - win rates for each held-out retriever;
  - diversity (exact duplicates, mean pairwise char-5-gram Jaccard);
  - tokens, verification calls, costs;
  - LoRA ‖ΔW‖ and drift;
  - KL, gradient norm, LR, train / dev reward.

### 4.4 Statistics and gate G-P4a

**Unit and design**
- The page is the unit (115 clusters).
- Arms are paired on identical prompts.
- Candidates are never treated as independent experiments.
- Training seeds are the replication unit for RQ1.

**Effects and intervals**
- **Per seed s:** Δ_s = VE(GRPO_s, N = 4) − VE(original, N = 8), with a page cluster-bootstrap CI
  (evaluation uncertainty).
- **Seed mean Δ̄,** with two CIs (10,000 resamples):
  - **evaluation-only:** pages resampled, seeds fixed;
  - **hierarchical:** pages resampled *and* seeds resampled with replacement.
- **Training-seed variability:** the seed SD of the per-seed VE.
- **Also reported:** absolute and relative differences, Cohen's h, per operator, worst seed.

**G-P4a passes only if all of the following hold**

| # | Criterion |
|---|---|
| A1 | **Every** seed: Δ_s > 0 (point estimate) |
| A2 | Seed-mean relative improvement Δ̄ / VE(original@8) **≥ 10%**, and the evaluation-only CI lower bound of Δ̄ > 0 |
| A3 | Hierarchical (seed + page) CI lower bound of Δ̄ > 0 |
| A4 | Lower inference cost: marginal cost per delivered output of every seed's N = 4 < original N = 8 |
| A5 | Tolerances for every seed at N = 4 vs. original N = 8 (point estimates): held-out validity ≥ −2 pp; answer leakage ≤ +5 pp; hacking share ≤ +1.5 pp; candidate exact-duplicate rate ≤ +10 pp; mean pairwise Jaccard ≤ +0.10; no operator's VE lower by > 5 pp |
| A6 | Development improvement reproduced: every seed's selected checkpoint beats step 0 on dev_select VE |

**Reported separately, not gating**
- whether the hierarchical *relative* CI lower bound is ≥ 10%;
- the strict-metric results;
- the minimum N for each seed to reach original best-of-8 (point estimate and CI > 0).

**Outcome**
- **Pass:** propose RL-P4b with a frozen amendment.
- **Fail:** stop, record the negative result, and attribute the cause before any further
  training, using:
  - seed variance;
  - the early-stop logs;
  - the train / dev reward gap;
  - the hacking / leakage / diversity trends.

### 4.5 Stop conditions (RL-P4a)

- **Budget:** a phase or total budget guard triggers.
- **Instance:** an `ABORT` on the instance (failed segment or generation); the driver stops and
  syncs.
- **Seed:** early stopping on a seed ends that seed only. The others continue.
- **Data:** any isolation or hash mismatch of the replication set or the training data.
- **Runaway spend:** RL-P4a spend projected above $26.

## 5. RL-P4b plan (frozen at G-P4b; not run now)

- **Schedules:** completed 100-step and 400-step cosine schedules (seed 11), plus RL-P4a seed 11
  at 200 steps.
- **Within-schedule curve:** checkpoints every 50 steps of the 400-step run, separate from the
  completed-schedule comparison. A checkpoint at step 100 of a 400-step schedule is not a
  completed 100-step run.
- **LR decay vs. saturation vs. reward signal**
  - LoRA drift per 10 steps against the LR;
  - KL;
  - the fraction of zero-variance reward groups;
  - reward variance;
  - whether drift falls with the LR (decay) or while the LR is still high (saturation or weak
    signal).

## 6. RL-P4c plan (frozen at G-P4c)

- **Subsets:** nested 25 / 50 / 100% at page level, stratified by operator, with a fixed seed.
- **Fixed optimiser budget:** 200 updates of 32 completions each, i.e. 800 prompt draws.
- **Exposure per subset:**

  | Subset | Effective epochs |
  |---|---|
  | 25% | ≈ 1.94 |
  | 50% | ≈ 0.97 |
  | 100% | ≈ 0.49 |

- **Reported:** unique examples, examples processed, generated training tokens, compute and cost.
- **Attribution of the limit:** data quantity vs. diversity vs. duration vs. reward vs. capacity,
  read across P4a–P4c.

## 7. RL-P4e plan (sealed; frozen before any final evaluation)

- **`test_in`:** new Wikipedia pages (not in the Paper 1 corpus) across the five Paper 1
  categories, with science / technology and organisation / product included.
- **`test_x`:** a public corpus with a different structure and question distribution, chosen by
  pre-declared criteria:
  - an open licence;
  - non-encyclopedic structure (technical documentation or scientific abstracts);
  - at least 100 documents;
  - no overlap with training pages or contexts.
- **Construction:** QA built and verified as in RL-P3b. Page, question, supporting-passage and
  distractor-pool isolation are checked. Power is estimated, and the sets are hashed and sealed.
- **Use:** evaluated once, only for the configurations fixed at the earlier gates.
- **Reporting:** in-domain and cross-domain results reported separately.
