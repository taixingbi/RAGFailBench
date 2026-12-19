# Paper 3 — Research consolidation

**D107 update (2026-12-19):**
- The decomposition is now a committed artifact (`reports/paper3/decomposition.json`). Its CIs are the seed + page
  hierarchical intervals of the primary analysis, so some CIs below are updated (marked "hier.").
- The ten documentation corrections are listed in [PAPER3_DOC_CORRECTIONS.md](PAPER3_DOC_CORRECTIONS.md).

Status: **effectiveness-focused RL under the current generator, evaluator and reward configuration is closed**
(D104, accepted by the author 2026-12-19). This document turns the completed experiments into one evidence-based
narrative. It does not add experiments.

**Companion documents:**
- [PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md): every claim with its artifact, n, effect, CI and
  status.
- [PAPER3_MANUSCRIPT_REVISION_PLAN.md](PAPER3_MANUSCRIPT_REVISION_PLAN.md): titles, structure, contributions,
  appendices.
- [PAPER3_LIMITATIONS.md](PAPER3_LIMITATIONS.md).
- [PAPER3_FIGURE_TABLE_PLAN.md](PAPER3_FIGURE_TABLE_PLAN.md).
- [PAPER3_RESEARCH_STATUS.md](PAPER3_RESEARCH_STATUS.md).

**Terminology** (D105): the generator, the evaluator (the model that answers from the evidence), the validity
judge, the answer matcher and the reward function. Phase reports before D105 say "reader" for the evaluator.

**Sources:**
- four evidence records extracted from the phase reports, decision log and JSON artifacts on 2026-12-19;
- headline numbers recomputed or located in committed JSON, with exceptions listed in §7.

Every number below carries its phase and, in the claim matrix, its artifact.

---

## 1. The research question as it now stands

Can reinforcement learning (GRPO) teach an LLM generator to produce RAG failure evidence that is
1. **valid**: it satisfies the failure operator's requirements, as judged by held-out judges; and
2. **behaviourally effective**: it changes what a downstream evaluator answers, reproducibly across evaluators?

**Scope:**

| Item | Value |
|---|---|
| Generator | Qwen2.5-7B-Instruct with LoRA |
| Operators | conflicting evidence, partial evidence, semantic hard negatives |
| Corpus | Wikipedia pages from Paper 1 |
| Training reward | R0: validity tier plus graded effect and auxiliary terms |
| Training evaluator | gemma-3-4b |
| Held-out evaluation models | judges mistral-large-3 and glm-4.7; evaluator Llama 3.3 70B; independent retrievers |
| Evaluator panel (from RL-P4R2) | Kimi K2.5, MiniMax M2.5, Mistral Large 3 |

The findings below are limited to this configuration.

## 2. Narrative in four findings (not a chronology)

### Finding 1 — GRPO reliably improves the validity of generated failure evidence

**Primary result (RL-P4a, pre-registered gate G-P4a, all six criteria pass):**
- Three independent seeds, 585 prompts on 115 never-trained pages.
- Valid-and-effective (VE) at GRPO best-of-4 vs the original model at best-of-8: **+6.78 pp, hierarchical
  seed + page 95% CI [3.61, 9.95]**.
- Every seed is positive (+7.78 / +6.32 / +6.24), with seed SD 0.86 pp.
- RL-P3b replicated the RL-P3a adapter's pre-registered test on fresh pages: +5.90 [2.58, 9.15]. It is +6.41
  [3.00, 9.78] in RL-P4a's single-cache re-analysis (D073).

**Where the gain comes from:**
- **Mostly validity.**
  - Held-out validity at N = 1 rises +19.9 pp, hier. [16.1, 23.7] (seed mean, RL-P4a), and +22.5 [19.4, 25.7] in
    RL-P3b.
  - Format-invalid output falls by about 16 pp.
  - In the primary contrast (+6.78), the validity part is +8.1 and the effect-given-valid part −1.3 (Shapley split).
  - These decompositions are post-hoc; see the matrix.
- **The relative gain:** the pre-registered "≥ 10% relative" holds only as a point estimate (+17.6%); its CI lower
  bound is 8.9%.

**Per operator (RL-P4a, VE, seed mean):**

| Operator | Δ VE | 95% CI |
|---|---|---|
| Conflict | +12.5 pp | [7.9, 17.3] |
| Partial | +5.6 pp | [1.3, 10.3] |
| Semantic hard negatives (lenient primary metric) | +2.2 pp | [−3.4, 7.9] |

On the pre-registered strict secondary metric, which requires 2 of 3 held-out retrievers, semantic hard negatives
gain +7.35 pp [4.18, 10.42].

**What did not hold:**
- GRPO does not replace best-of-N: one GRPO sample is below the original best-of-8 by −4.71 pp [−7.80, −1.68].
- RL-P3a's own pre-registered gate (GRPO vs best-of-8 at equal footing) was NO-GO.

### Finding 2 — Under the current reward, validity dominates the learning signal

- **Variance share.** In RL-P4a training groups, the valid/invalid split explains **0.969–0.990** of within-group
  reward variance; the effect term explains 0.26–1.8% (RL-P4R Phase-1 audit). On DEV groups the valid/invalid share
  is 0.966–0.981 (RL-P4R8).
- **Structure.** A valid sample sits at least 0.6–0.7 reward units above an invalid one, while the effect term can
  move a valid sample by at most 0.28.
- **The training outcome matches this.** Effect given valid is flat or slightly negative:
  - RL-P4a seed mean −1.9 pp, hier. [−5.9, +2.0] at N = 4 vs N = 8;
  - RL-P3b best-of-4 vs best-of-8 −4.5 [−8.3, −0.7].
  - Both are post-hoc decompositions.
- **This is a property of the configuration, not of the task.** In offline re-weighting, separate objectives raise
  the effect share to 34–55% (conflict) and 19–30% (partial). Re-weighting alone does not change any ranking
  (RL-P4R3).

### Finding 3 — Behavioural effectiveness is far harder to obtain reproducibly than validity

**Conflict evidence, where the evidence is strongest:**
- Evaluators disagree about which candidate is effective.
  - Reference agreement κ(Kimi, MiniMax) 0.27 on the calibration set. The pre-registered reliability gate (κ ≥ 0.40)
    failed: G-P4R-1 FAIL.
  - Three-evaluator Fleiss κ 0.12–0.22.
  - Cross-evaluator within-group AUC 0.50–0.59.
- About 38–40% of reads flip with passage order.
- Only 41–45% of the rank-relevant variance is shared across evaluators.
- The training evaluator's conflict effect is independent of the held-out evaluator's (κ ≈ 0).
- Its best-of-group pick is no better than a random valid pick:
  - calibration AUC 0.42 [0.25, 0.60] vs 0.5;
  - validation 0.58.

**Partial evidence is more reproducible, but bounded:**
- Fleiss κ about 0.48.
- Positive transferable selection gains on calibration.
- The training evaluator over-credits it: 47–55% effect vs 25–30% for Llama 3.3 70B.

Everything here rests on LLM evaluators and automatic matching. **No independent human labels exist in any
phase.**

### Finding 4 — Neither better answer matching nor more varied candidates opened a reproducible effectiveness signal

**Matching (Claim 4).**
- The conflict target is nearly matcher-invariant: κ across matchers v2 / registered / v4 is 0.89–0.97.
- Matcher v2 changed 7.8% of conflict reads without changing agreement.
- Matcher v3's gain on calibration (+0.086 concordance) did not replicate on validation or on the registered
  target.
- **RL-P4R7** (pre-registered, fresh confirmation set of 106 conflict and 44 partial groups):
  - Reward R1 gave no ranking gain for conflict: −0.001 [−0.074, +0.071], a narrow CI around 0.
  - It gave a statistically inconclusive ranking gain for partial: +0.219 [−0.022, +0.437].
- Matcher v4 was not validated: its labels were AI-assisted, and partial accuracy was 0.817.
- The partial target **does** depend on the matcher (κ v2|v4 0.74). Partial effects measured under v2 shrink under
  v4.

**Diversity and reproducibility (Claim 5).**
- Same-panel oracle headroom vs held-out selection at N = 8 (RL-P4R8, DEV, post-hoc baseline):

  | Operator | In-sample panel-oracle gain | Held-out selection gain |
  |---|---|---|
  | Conflict | +0.117 | +0.017 to +0.021 |
  | Partial | +0.078 | +0.039 |

  About 80–85% of the conflict headroom is noise capitalisation.
- Partial candidates are near-copies: 2.44 distinct valid passages per group of 8.
- Partial strategies associate with evaluator behaviour (η² 0.49 against a 0.18 permutation null); conflict
  strategies do not (at chance).
- **RL-P4R9** (pre-registered controlled generation, partial only, base generator with prompting, not RL) asked
  whether deliberately varied partial strategies raise held-out selection gain.
  - **Stage 1 failed the frozen combined gates. The formal outcome is inconclusive.**
  - Arm A4 reached ΔXR2 **+0.059**, with Bonferroni-adjusted CI **[0.020, 0.103]**.
  - But A4 **failed the strategy manipulation check** (median 5 of 8 target strategies; A0's own median was 6).
  - Under the exploratory v4 target, A4's gain was only **+0.017** [−0.008, +0.042].
  - The observed paired variance (SD 0.19–0.22) exceeded the power-analysis assumption (about 0.16 implied).
  - Stage 2 remains sealed and was not evaluated. No human annotation and no GRPO pilot were performed.
  - A4 is **not** a successful controlled intervention, and the result is **not** evidence that targeted generation
    cannot help.

### Synthesis

GRPO learns what the reward measures reliably and at low variance: validity, which is mostly format and rule
compliance. It does not learn the behavioural effect the reward measures weakly:
- the effect term is a small share of within-group variance;
- it is evaluator-specific, order-dependent and noisy.

The two repairs we tested did not produce a reproducible effectiveness signal within this configuration:
- a better measurement of the effect (matchers, evaluator panels, an alternative reward);
- a richer candidate pool (controlled generation).

For conflict evidence, the evidence points towards a low ceiling. For partial evidence, it remains statistically
inconclusive.

## 3. Verdict per research claim

| # | Claim | Verdict | Strongest support | Main limitation / contrary evidence |
|---|---|---|---|---|
| 1 | RL improves the validity of generated failure evidence | **Supported** (confirmatory for VE; validity decomposition post hoc) | RL-P4a G-P4a PASS, 3 seeds, +6.78 [3.61, 9.95] VE; validity +19.9 hier. [16.1, 23.7] at N = 1 | one generator, one corpus, development-stage replication set (sealed test never built); judge-assessed validity, no human labels |
| 2 | Validity dominates the within-group reward signal under the current reward | **Supported** (descriptive, configuration-specific) | 0.969–0.990 validity share (RL-P4a groups), 0.966–0.981 (DEV) | an offline analysis; one MiniMax-only measure reaches 3.2–4.0% effect share; a different reward structure raises the effect share to 19–55% |
| 3 | Behavioural effectiveness is substantially harder to optimise reproducibly than validity | **Supported for conflict; partially for partial** | effect given valid flat; conflict cross-evaluator κ 0.12–0.27, training evaluator κ ≈ 0 with held-out; selection ≤ random | partial VE did improve (+5.6 [1.3, 10.3]); semantic-hard-negative strict effect improved (+7.35); all labels automatic |
| 4 | Improving automatic answer matching alone does not resolve effectiveness reward learnability | **Supported for conflict; inconclusive for partial** | matcher-invariant conflict target (κ 0.89–0.97); R1 conflict Δconcordance −0.001 [−0.074, +0.071] | partial is matcher-sensitive; no matcher validated with independent humans; partial R1 +0.219 inconclusive |
| 5 | Candidate diversity and behavioural reproducibility constrain the effectiveness-learning opportunity | **Supported descriptively; causal test inconclusive** | oracle +0.117 vs held-out +0.021 (conflict); partial near-copies; RL-P4R9 inconclusive | headroom estimates are post hoc on development data; RL-P4R9's manipulation failed, so the causal question is open |

## 4. Recommended paper narrative

1. **Problem.** Evaluation data for RAG failures must be both valid and behaviourally effective. RL with
   validity-gated, held-out-evaluated rewards is a natural candidate. Related RL-for-RAG-attack work exists (RIPRAG,
   CREEP), so the method itself is not new.
2. **Positive result.** GRPO improves valid failure evidence reproducibly across seeds, and on fresh pages it
   matches or beats best-of-8 filtering at best-of-4. Most of the gain is validity.
3. **Diagnosis.** The effect signal is small within groups, evaluator-dependent and order-dependent. The training
   evaluator does not predict held-out behaviour for conflict evidence.
4. **Two attempted repairs.**
   - Measurement: matchers, panels, R1.
   - Generation: diversity, controlled strategies.
   - Neither produced a reproducible effectiveness gain: a ceiling for conflict, inconclusive for partial.
5. **Implication.** Effectiveness-oriented RL for failure generation needs an effect target that evaluators agree on
   (and humans validate) before optimisation. Validity-oriented RL is already useful.

## 5. Contribution list (empirical, scoped; no novelty claim beyond the literature review)

1. A multi-seed, pre-registered evaluation of GRPO for generating RAG failure evidence. It uses held-out judges,
   evaluators and retrievers whose model families are disjoint from the training-time scoring models.
2. A decomposition of RL gains into validity and behavioural effectiveness, per operator, showing the gains are
   validity-driven.
3. A reward-learnability analysis: the within-group variance share, cross-evaluator agreement, order effects, and
   same-panel oracle vs held-out selection.
4. Negative and inconclusive pre-registered results:
   - the reference-reliability gate (RL-P4R);
   - the confirmation of an alternative reward (RL-P4R7);
   - a controlled-generation test (RL-P4R9).

   Each is reported with its frozen criteria and with insufficient evidence kept separate from evidence of no
   meaningful effect.
5. Practical guidance on what must hold before effectiveness-targeted RL is attempted: an evaluator-agreed target,
   human validation of the matcher, and a variance budget.

The literature review (`docs/rl/LITERATURE_REVIEW.md`) is abstract-level with several items cited from memory. It
must be completed before any "first" or novelty wording.

## 6. Resources and costs

**Paper 3 spending to date** (ledgers; GPU included where it was ledgered):

| Phase | Cost | Phase | Cost |
|---|---|---|---|
| P1 | $0.067 | RL-P4R | $4.569 |
| P2 | $1.346 | RL-P4R2 | $0.621 |
| RL-P2 | $2.569 | RL-P4R3 (closed-book probe) | $0.323 |
| RL-P3a | $12.645 | RL-P4R7 | $1.679 |
| RL-P3b | $5.012 | RL-P4R9 | $1.703 Bedrock + ≈ $0.47 GPU |
| RL-P4a | $20.523 | RL-P4R4–R6, RL-P4R8 | $0 |

- **Total ≈ $51.5.**
- RL-P4 envelope: ≈ $50.12 remaining, of which the **$18 RL-P4e allocation is protected and untouched**.

**S3 inventory** (read-only listing, 2026-12-19; nothing deleted). One bucket, `ragfailbench-p3-rl-<account>-use1`
(us-east-1, all objects STANDARD, versioning on):

| Prefix | Size | Objects | Content |
|---|---|---|---|
| `p3rl/runs/rl_p3a/` | 7.60 GB | 574 | GRPO checkpoints 10–200 (173 MB each) and `final_sync` (3.66 GB) |
| `p3rl/runs/rl_p4a/` | 3.40 GB | 355 | 3 seeds × checkpoints 30–200, logs |
| `p3rl/runs/rl_p2_pilot/` | 3.25 GB | 209 | pilot and profiling checkpoints |
| `p3rl/ledger/` | 53 MB | 1 | frozen cost ledger copy |
| `p3rl/runs/rl_p3b/`, `rl_p4r9/`, `code/` | 0.03 GB | 44 | outputs, logs, code bundles. **RL-P4R9 `gen_sealed/` (stage 2, 4 arms) is sealed and unopened** |
| **Current total** | **14.33 GB** | 1,183 | |
| Noncurrent versions | 5.86 GB | 639 | superseded 2026-12-07; expire after 30 days (≈ 2027-01-06) under the existing lifecycle rule |

**Estimated recurring cost:**
- Basis: S3 Standard list price $0.023 per GB-month, an estimate not checked against the bill.
- ≈ **$0.46 / month** now, falling to ≈ **$0.33 / month** after the noncurrent versions expire.
- Request costs are negligible.

**Retention recommendation (nothing deleted; any deletion needs the author's approval):**
1. **Keep until publication:**
   - the selected adapters (RL-P3a step 150; RL-P4a s11@150, s22@200, s33@100);
   - all logs, code bundles and the ledger;
   - all RL-P4R9 outputs, including the sealed stage-2 prefix.
2. **Candidates for removal after the manuscript is accepted, about 10 GB (about $0.23 / month):**
   - RL-P2 pilot and profiling checkpoints (3.25 GB);
   - non-selected intermediate checkpoints of RL-P3a and RL-P4a;
   - `final_sync` if it duplicates the checkpoints. That must be checked before any action.
3. Optionally move the kept adapters to an infrequent-access class after submission. At these sizes the saving is
   cents per month, so simplicity favours leaving everything as is until publication.

## 7. Reproducibility audit summary

- **Fully reproducible from committed artifacts:**
  - all pre-registered headline results (RL-P3a, RL-P3b, RL-P4a, RL-P4R, RL-P4R7, RL-P4R9);
  - the RL-P4R2–R8 analyses.
- Ten offline analyses rebuild byte-identically. Some need the Python version that produced them, because float
  `sum()` changed in 3.12:
  - RL-P4R4 / P4R5 / P4R8 reports: Python 3.11;
  - RL-P4R9 per-question file: Python 3.12.
- **Numbers that must not go into the manuscript until fixed or added as an artifact:**
  - ~~the validity and effect-given-valid decomposition CIs~~: committed in D107;
  - the RL-P3a gate-5 cost criterion (doc-only);
  - the RL-P2 VE change (no CI);
  - the RL-P4R2 matcher-audit size (docs said 137, the file has 110; corrected in D107);
  - the matcher development counts "13/52, 32/52" (doc-only).
- **Wording corrections required in the manuscript:**

  | Topic | Correct wording |
  |---|---|
  | Effect share | "≤ 2.8%" holds for panel-majority and logged measures, not every single evaluator (MiniMax reaches 3.98%) |
  | Separate-objective effect share | "34–55%" is conflict only (partial 19–30%) |
  | Best-of-8 vs random | "≤ random" is conflict only |
  | R0 conflict ranking | "no better than chance", not "below chance" |
  | RL-P4R4 closed-book finding | holds on calibration only; validation contradicts it |
  | RL-P1 cascade saving | up to 7.7%, not "0–4%" |
  | RL-P3b vs RL-P4a numbers | state which version is used (D073) |
  | Hacking proxy | not comparable between RL-P3b (share of train-valid) and RL-P4a (share of all) |
  | Strict SHN metric | not comparable between RL-P3b (1 of 2) and RL-P4a (2 of 3) |
  | Diversity | RL-P3b / RL-P4a show higher within-prompt similarity for GRPO; RL-P4R4 shows no diversity loss on another measure |
  | Panel docstring | the evaluator-panel module docstring named "Claude Sonnet 5.5"; the panel used Mistral Large 3 (corrected in D107) |
