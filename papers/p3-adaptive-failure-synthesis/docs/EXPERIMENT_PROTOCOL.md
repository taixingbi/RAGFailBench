# Paper 3 / P0 — Experiment protocol

Covers baselines, datasets and splits, the evaluation strategy, the statistical analysis plan,
bandit logging, and the `Paper 3 / P1` regression experiment. The reward design is in
[REWARD_DESIGN.md](REWARD_DESIGN.md) and costs are in [COST_ESTIMATE.md](COST_ESTIMATE.md).

## 1. Hypotheses and decision rules

Each hypothesis has a pre-stated test. They are confirmed or rejected only on data not used for
selection.

| ID | Hypothesis | Test (data) | Supported if |
|---|---|---|---|
| H1 | Generators have different strengths across failure types and document characteristics (complementarity) | full-feedback screening on dev (§4): mixed-effects logistic regression of validity on generator × stratum, random intercept per page; plus the **oracle gain** of per-stratum best generator over the best single generator, in valid samples per $ | interaction likelihood-ratio test p < 0.05 **and** oracle gain ≥ SESOI (10%, decision D016) with 95% CI excluding 0 |
| H2 | Contextual-bandit routing raises valid yield or lowers cost per valid sample vs. strong fixed routing | test corpus, matched budget: B05 vs. B03-ETC and B05 vs. B01 | ratio of valid samples at budget > 1 with Holm-adjusted 95% CI above 1, **and** coverage quotas met |
| H3 | Adaptively generated datasets have greater downstream evaluation utility at matched budget and coverage | held-out panel and RAG systems: ranking separation, ranking stability, regression-gate power (§6) | B05 better than B01 and B03-ETC on ≥ 2 of the 3 utility measures, with CIs |
| H4 | The learned policy keeps its advantage on unseen documents, domains and evaluation models | transfer the dev-trained policy and static tables to the in-domain test and the cross-domain test | H2's effect is present (CI above 1) on the cross-domain test, or its loss is reported with a CI |
| H5 | An RL-trained generator improves further (optional) | separate protocol, separate approval | not part of the initial research |

**SESOI** (smallest effect size of interest): +10% valid samples per dollar. It is proposed and
needs approval (D016).

## 2. Baselines

All methods use the same request stream (same chunks, targets and order), the same verification,
the same deterministic operators, the same coverage quotas and the same dollar budget.

| ID | Method | Selection |
|---|---|---|
| **B00** | Original Paper 1 pipeline: `qwen3-32b`, prompts v3, T = 0.2, Paper 1 validation | fixed (logged settings) |
| **B01** | Strongest single generator | dev: best valid yield per $ overall |
| **B02** | Uniform random routing over the pool | fixed; also the **logging policy** for offline evaluation |
| **B03** | Static routing: best generator per stratum (operator × answer type × difficulty) | dev (full-feedback screening) |
| **B03-ETC** | Explore-then-commit static routing on the **test** corpus: uniform for the first ρ of the budget, then the best arm per stratum | ρ tuned on dev; the fair cold-start comparator for bandits |
| **B04** | Non-contextual bandits: ε-greedy, UCB1, Thompson sampling | hyper-parameters on dev |
| **B05** | Contextual bandits: LinUCB, linear Thompson sampling | hyper-parameters on dev |
| **B06** | Offline oracle: best realised arm per request (full-feedback data) | diagnostic upper reference, **not deployable** |
| **B07** | GRPO-trained generator | optional; separate approval |

The comparison separates the sources of benefit:
- multiple models: B02 vs. B01;
- fixed intelligent routing: B03 / B03-ETC vs. B02;
- learning: B04 / B05 vs. B03-ETC;
- context: B05 vs. B04;
- training: B07 vs. B05.

## 3. Datasets and splits

| Split | Content | Used for |
|---|---|---|
| **Dev** | Wikipedia pages from Paper 1's corpus (5 categories), read-only copy | generator screening, H1, reward normalisation, hyper-parameters, B01 / B03 selection |
| **Test-in** | a new Wikipedia snapshot, pages disjoint from dev, same 5 categories | confirmatory H2 and H3 |
| **Test-x** | one or two other domains (candidates: permissively licensed technical documentation, public government reports; or an enterprise corpus from the author) | confirmatory H4 |
| **Calibration** | Paper 1 human-audited items + a new blinded audit of P2 outputs | verification precision and recall (Gate 1) |

- Pages are split **before** chunking, and failure padding and distractors draw only from pages of
  the same split.
- Test splits are frozen with a hash manifest before P4 and opened only for confirmatory runs.
- The unit of statistical independence is the **page**: multiple samples from one page are not
  independent.

## 4. Full-feedback screening design (P2)

On a dev subsample, run **every** generator on **every** request. This costs G× in generation,
which is cheap ([COST_ESTIMATE.md](COST_ESTIMATE.md)). It gives:

- H1 directly (generator × stratum interaction);
- the B06 oracle and the B01 / B03 selections;
- **exact offline replay of any bandit policy** in P3, since every arm's outcome is known for
  every request. Bandit hyper-parameters can then be tuned with no extra calls and no
  propensity assumptions.

Online bandit runs (P4) are still needed for confirmation on the test splits.

## 5. Metrics

**Primary** (pre-registered):
1. valid failure cases at budget B (equivalently, cost per valid sample);
2. cost per valid sample, including generation, verification, rejected samples and retries;
3. failure-injection validity rate (automatic, calibrated by the human audit);
4. downstream utility (§6).

**Secondary:**
- failure-type coverage, as the share of quota cells filled;
- semantic diversity (mean pairwise embedding distance; Vendi score);
- duplicate rate;
- evidence correctness;
- realism (judge and human);
- cross-model and cross-domain generalization;
- latency (p50 / p95);
- tokens in and out, per stage;
- verification cost;
- rejection rate by reason;
- learning curves;
- cumulative reward;
- regret against B06 (defensible here because full-feedback data makes the oracle computable).

## 6. Downstream utility (confirmatory only)

- **Ranking separation:** the number of model pairs on the held-out panel whose failure-robustness
  scores differ with a 95% CI excluding 0.
- **Ranking stability:** Kendall τ between model rankings on two independent halves of the
  dataset (split by page).
- **Regression-gate power:** detection rate of a known degradation (retriever top-k 8 → 4, as in
  Paper 1 `regress_b_s42_topk4`) at a fixed dataset size, using the Paper 1 gate.
- **Realism:** blinded human pairwise preference between samples from two methods.

Two independent RAG configurations (e.g. BM25 and dense retrieval) and ≥ 3 held-out models from
families disjoint from generators and judges.

## 7. Statistical analysis plan

- **Seeds:** ≥ 5 controller seeds per method per split. Seed 2026 and onward are reserved for
  confirmatory runs and never used for tuning (lesson from Paper 2 / P1-C).
- **Pairing:** methods share the request stream, so comparisons are paired by request and page.
- **Uncertainty:**
  - page-level cluster bootstrap (10,000 resamples) for all ratios and rates;
  - mixed-effects models with page random intercepts for per-sample outcomes.
- **Multiplicity:** Holm correction across the primary comparisons (B05 vs. B03-ETC, B05 vs. B01,
  per primary metric); Benjamini–Hochberg for secondary metrics. Secondary results are labelled
  exploratory.
- **Effect sizes:** valid-yield ratio and difference in cost per valid sample, with CIs; Cliff's δ
  for ordinal realism scores; κ for annotator and judge agreement.
- **Human audit:**
  - blinded: generator and method hidden, items shuffled;
  - stratified by generator × operator;
  - two annotators on a ≥ 30% overlap;
  - proposed size about 60 items per generator in P2 and about 50 per method in P4 (needs the
    author's time, D017).
  - Automatic validity estimates are corrected with prediction-powered inference using the
    audited subset.
- **Stopping and missing data:** runs stop at budget or on a guard condition. Partial runs are
  reported, not discarded. Verifier errors count as invalid (fail-closed) and are also reported
  separately.
- **Freeze:** before P4 the confirmatory protocol is frozen and hash-logged in DECISION_LOG: this
  file, configs, splits, reward weights, SESOI and analysis scripts. Deviations are logged as
  amendments.

## 8. Bandit logging and offline-evaluation rules

- Every decision record holds: context, available arms, chosen arm, action probability, reward
  components, verification outcomes, tokens, cost, latency, retries, controller state hash and
  seed. The schema is defined in P1.
- **Off-policy estimates** (IPS / doubly robust) are used only on logs from policies with logged,
  non-zero probabilities for every arm: B02, ε-greedy, Thompson sampling. UCB / LinUCB logs and
  Paper 1 logs are not re-weighted.
- Replay on full-feedback data is exact and preferred.

## 9. `Paper 3 / P1` regression experiment (prepared, not run)

**Goal:** check that the Bedrock Runtime path reproduces Paper 1's invocation layer closely
enough that Paper 1 settings are a valid B00. Paper 1 itself is not rerun.

**Sample (50 items)** from `pilot_stability_s42`. Items are copied with a hash manifest into
`data/regression/`; Paper 1 is read only.

| Stratum | Items | Model (logged) | Settings |
|---|---|---|---|
| QA generation | 10 chunks (4 easy, 4 medium, 2 hard; ≥ 3 categories) | `qwen3-32b` | T 0.2, 512 tokens |
| Validation (answerability judge and baseline) | 10 candidates (5 accepted, 5 rejected) | `qwen3-32b` | as logged |
| Conflict alternates | 6 | `qwen3-32b` | as logged |
| Evaluation | 18 = 3 models × 6 conditions | `us.amazon.nova-pro-v1:0`, `llama`, `gpt-oss` | T 0, 1024 tokens |
| Closed-book probe | 6 = 3 × 2 | same | same |

Each evaluation item adds a correctness-judge call (`deepseek`).

**Design:**
- 3 replicates on Bedrock Runtime.
- 3 replicates on the old gateway in the same session, if it is still deployed; otherwise compare
  with the one logged output.
- If `qwen3-32b` needs Paper 1's `response_format`, its handling is checked first offline from
  the gateway source.

**Compared quantities, with acceptance criteria:**

| Quantity | Criterion |
|---|---|
| Resolved model ID, region, inference parameters, message split (system / user) | identical (checked from request logs) |
| Prompt tokens per item | within ±2% of the logged value (a mismatch means a prompt or template difference) |
| Output schema / parse rate | 100% parse where Paper 1 parsed |
| Labels (validation verdict, EM / F1, judge correctness, abstention, conflict outcome) | cross-path disagreement ≤ within-path disagreement + 10 pp (descriptive; n is small) |
| Output tokens, latency | reported as distributions; no criterion |
| Errors, throttles, empty outputs | no new error class; rates reported |

**If differences are material:** propose targeted reruns of only the affected stage and model,
costed from the logged token counts ([COST_ESTIMATE.md](COST_ESTIMATE.md) §4). Paper 3 baselines
are recomputed in Paper 3's own environment in any case. Paper 1 numbers are never overwritten.
