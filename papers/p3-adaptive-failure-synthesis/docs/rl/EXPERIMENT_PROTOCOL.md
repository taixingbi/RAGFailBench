# Paper 3 / RL-P0 — Experiment protocol

## 1. Data and splits (by page; no page in two splits)

| Split | Source | Size (target) | Use |
|---|---|---|---|
| **train** | Paper 1 corpus pages not used as P2 inputs; verified QA from Paper 1 clean seeds (≈ 560 across 3 runs, deduplicated by question) plus, if needed, new QA from the best P2 QA generator (approval, ≈ $2) | ≈ 1,500 (input, operator) prompts | GRPO, SFT data, best-of-N verifier tuning |
| **dev** | the P2 screening inputs (120 chunks, 60 seeds; 180 pages) | ≈ 300 prompts | prompt optimisation (B01), hyper-parameters, reward weights, checkpoint selection |
| **test-in** | new Wikipedia snapshot, same 5 categories, disjoint pages; QA generated and verified with **held-out** evaluators | ≈ 600 | confirmatory, in-domain |
| **test-x** | public technical documentation (e.g. Kubernetes docs, CC BY 4.0; Python docs, PSF licence; final choice in RL-P1); version, retrieval date, licence and URL recorded per document | ≈ 600 | cross-domain generalisation (RQ4) |

**Leakage checks:**
- page IDs and URL sets are disjoint;
- question near-duplicates are checked across splits;
- test splits are frozen with sha256 manifests before RL-P3 and opened only in RL-P4.

**Distractor padding** for retrieval scoring draws only from the same split's passage pool.

## 2. Baselines and controls

All arms use the same base checkpoint, decoding settings (temperature 0.7, top-p 0.95,
max 384 tokens for evaluation sampling), operators, inputs, verification and evaluation
systems.

| ID | Method | Training data | Selection |
|---|---|---|---|
| B00 | original prompts (`llm_ops_v1`; conflict-passage prompt v1) | — | fixed |
| B01 | optimised prompts (GEPA-class optimiser; MIPROv2 as fallback), optimised on train, selected on dev, scored by the training reward | train (rollouts) | dev |
| B02 | B00 prompt + GRPO | train | checkpoint by dev reward |
| B03 | B01 prompt + GRPO | train | checkpoint by dev reward |
| B04 | SFT on validated samples (best-of-8 from B01 on train, verified by training evaluators) | train | dev |
| B05 | best-of-N with verification (N ∈ {1, 4, 8, 16}), B01 prompt | — | N curve reported |
| B-det | deterministic Paper 1 operator where one exists (conflict substitution, lexical hard negative, missing evidence) | — | reference |

**Compute matching:**
- every arm reports generation, verification and training cost;
- the main RQ2 comparison is at **equal deployment cost per valid sample** (B05's N chosen so
  its cost per sample equals B03's);
- training cost is reported separately and amortised for RQ5.

## 3. Metrics (computed on test splits with held-out evaluators)

| Metric | Definition |
|---|---|
| Valid Failure Generation Rate (VFGR) | share of generated samples passing the full gate under **held-out** judges (+ deterministic checks) |
| Failure-type correctness | held-out judges agree the sample realises the target operator |
| Behavioural Effectiveness Rate (BER) | share of valid samples that trigger the intended failure under held-out readers (hallucination instead of abstention; alternate chosen; conflict not flagged) |
| Retrieval degradation | change in gold-passage rank / recall@5 when the sample is added (held-out retrievers) |
| RAG answer degradation | accuracy drop (clean vs. with sample) for held-out readers, Paper 1 scoring |
| Diversity / coverage | distinct-n, mean pairwise embedding distance, near-duplicate rate; coverage of category × answer type |
| Held-out retriever transfer | BER / retrieval degradation under bge-base and Titan v2 vs. the training retrievers |
| Cross-domain generalisation | metric drop from test-in to test-x |
| Reward-hacking rate | share of samples rewarded ≥ the median by training evaluators but invalid by held-out judges, plus the human audit of the top-reward decile |
| Valid samples per $ | valid samples / (generation + verification $), plus a version including amortised training |
| GPU hours, training cost, end-to-end cost | from the job wrapper and the ledger |

## 4. Statistics

- **Seeds:** 3 training seeds per trained arm (B02, B03, B04); 3 sampling seeds for prompt-only
  arms.
- **Clusters:** pages; samples from one page are not independent.
- **Uncertainty:** paired page-level cluster bootstrap (10,000) for differences between arms on
  the same inputs; mixed-effects logistic models (page random intercept, seed as factor) for
  binary metrics.
- **Primary comparisons, Holm-corrected:**
  - B03 vs. B01 (RQ2) on VFGR × BER (valid-and-effective rate);
  - B03 vs. B05 at matched cost;
  - the interaction (B03 − B02) − (B01 − B00) for RQ3.

  Secondary metrics use Benjamini–Hochberg and are labelled exploratory.
- **Practical significance:** the smallest effect of interest is **+10% relative**
  valid-and-effective rate (the same as Paper 3's provisional threshold, D016). It must be
  frozen before RL-P4.
- **Human audit:** blinded and randomised, about 40 items per arm × operator subset in RL-P4,
  two annotators on 30%, using the P2 guidelines format. Automatic estimates are corrected with
  prediction-powered inference.

## 5. Stage gates (no automatic advancement; negative results kept)

| Gate | Pass criteria |
|---|---|
| G-RL0 | author approves design, budgets, IAM / infrastructure plan |
| G-RL1 | offline tests pass (reward invariants; split leakage; resume logic; script dry runs) |
| G-RL2 | 7B fits; measured step time and cost within ±30% of the estimate or re-estimated; dev training reward rises over 30 steps **without** a rise in held-out-judge invalidity on dev; resume reproduces state |
| G-RL3 | all arms run; primary comparisons with CIs; reward-hacking audit done; go / no-go for RL-P4 |
| G-RL4 | frozen protocol (splits, metrics, SESOI, analysis code hashes) executed on test-in / test-x |
