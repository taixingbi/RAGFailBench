# Paper 3 — Final manuscript outline (for author review before drafting)

Approved decisions (author, 2026-12-19; D107): title, four-finding narrative, main / appendix split in principle.
D108 (2026-12-19): decomposition made central; validity-stage split and SHN strict-metric sensitivity added;
related-work section rebuilt from the verified review ([PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md),
[PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md)); figure review in
[PAPER3_FIGURE_REVIEW.md](PAPER3_FIGURE_REVIEW.md).
This outline replaces the structure section of [PAPER3_MANUSCRIPT_REVISION_PLAN.md](PAPER3_MANUSCRIPT_REVISION_PLAN.md).
**No manuscript text has been drafted.**

**Numbers:**
- Every number below is registered in `scripts/paper3_claims.py`; the bracketed IDs, e.g. [1.1], refer to it.
- Figures and tables are built by `scripts/paper3_figures.py` into `reports/paper3/`.

**Terminology:** generator, evaluator, validity judge, answer matcher, reward function (D105). Spelling: US
("behavioral"), to match the title.

## Title

**Learning to Generate RAG Failures: Validity Gains and Behavioral Effectiveness Limits of Reinforcement Learning**

**Scope sentence, required in the abstract and the introduction:**
> "The effectiveness limits we report are specific to the reward designs, failure operators, generator, evaluators
> and experimental configurations we tested; they do not show that reinforcement learning cannot optimize
> behavioral effectiveness."

## Abstract (skeleton, about 200 words; to be drafted)

1. **Problem.** Evaluation data for RAG failures must be valid (it satisfies the failure definition) and
   behaviorally effective (it changes what a downstream evaluator answers).
2. **Method.**
   - GRPO-trained generator (Qwen2.5-7B, LoRA).
   - Three operators: conflicting evidence, partial evidence, semantic hard negatives.
   - A validity-gated reward.
   - Held-out judges, evaluators and retrievers from model families disjoint from the training-time scoring models.
   - Pre-registered gates.
3. **F1.** +6.8 pp valid-and-effective yield at best-of-4 over best-of-8 filtering (95% CI 3.6–10.0; 3 seeds) [1.1].
   A post-hoc decomposition attributes the gain to validity (+19.9 pp at one sample) [1.3]. That gain lies in
   passing format and deterministic checks (+8.9 and +11.1 pp); among outputs that pass them, held-out judges accept
   the same share for both models (0.92) [1.10a–e].
4. **F2.** Under the tested tiered reward, validity explains 97–99% of within-group reward variance [2.1].
5. **F3.** For the two Evaluator-based operators, effectiveness given validity shows no improvement (the interval
   includes small losses and small gains; not equivalence) [3.1]. Semantic hard negatives show a small
   retrieval-effect gain at one sample [3.1s, 3.1ss].
   - For conflict evidence, evaluators disagree (Fleiss κ 0.12) and passage order flips about 39% of reads.
   - Partial evidence is more reproducible but still limited.
6. **F4.** Neither matcher refinement nor controlled candidate generation produced a reproducible effectiveness
   gain:
   - conflict: no meaningful improvement;
   - partial: inconclusive, including a pre-registered controlled-generation test whose manipulation check failed.
7. **Scope sentence;** no independent human labels.

## Research questions (§1)

| RQ | Question | Finding |
|---|---|---|
| RQ1 | Does GRPO improve the yield of valid, effective failure evidence over the base generator and best-of-N filtering, reproducibly across seeds? | F1 |
| RQ2 | Which part of the reward signal drives learning under the tested reward? | F2 |
| RQ3 | How reproducible is behavioral effectiveness across evaluators, passage orders and held-out selection? | F3 |
| RQ4 | Do better answer matching or controlled candidate generation recover a reproducible effectiveness signal? | F4 |

## Main paper (about 9 pages)

### §1 Introduction (≈ 1 page)

- Motivation and the validity-versus-effectiveness distinction. Abstention is never counted as a failure.
- RQ1–RQ4, the four findings in one paragraph, and the scope sentence.
- Contributions (D108; wording from [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md) §4; no "first"):
  1. an empirical, pre-registered, multi-seed evaluation of GRPO for generating RAG failure evidence, with held-out
     judges, Evaluator and retrievers;
  2. the decomposition of the yield gain (validity vs effectiveness given validity; validity by stage), "to our
     knowledge" not reported for RL-trained failure or adversarial generators;
  3. a tier-wise reward-signal quantification, consistent with known reward-variance and multi-reward GRPO effects;
  4. a measurement study of behavioral effectiveness for generated RAG evidence (agreement, order, transfer);
  5. pre-registered negative and inconclusive tests of two repairs, with the two kinds of null result kept apart.

### §2 Related work (≈ 0.75 page; verified review, D108)

Source: [PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md) (132 verified works),
[PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md); BibTeX `docs/paper3_references.bib`.

- **RL-trained generators of RAG failure evidence (the method is not new):** RIPRAG (closest; its GRPO-style
  normalization ablation), VerTox, ReGENT, CREEP / MA-GRPO.
- **RL generators of test and evaluation data:** Thorne et al. 2024 (PPO; invalid items dominate), CRT, DiveR-CT,
  SPICE (validity penalty + solver reward), Montessori-Instruct; prompt optimization as an alternative: GEPA.
- **Generated failure evidence and its validation:** PoisonedRAG (high ASR; why its setup differs), ConflictBank,
  FaithEval, Xie et al., ClashEval, UAEval4RAG; validity vs adversarialness: Dynabench, AdvScore, AutoBencher.
- **Reward signal in group-relative RL:** Razin et al. 2024 / 2025, GDPO, SAW, DAPO, RL-ZVP; easy proxies dominate:
  Singhal et al., Xin et al.
- **Agreement, transfer and selection:** Phang et al. 2022, RAGuard, Rainbow Teaming (both halves), Gao et al. 2023,
  Stroebl et al.; order and judge biases: Lost in the Middle, Wang et al., Shi et al., Atil et al.
- **RL vs best-of-N:** Yue et al. 2025, Gui et al. (BoNBoN), Brown et al.
- **Synthetic RAG-failure benchmarks:** Paper 1 (RAGFailBench).
- Contrary evidence that must be discussed: [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md) §3.

### §3 Problem formulation (≈ 0.75 page)

- **Operators.** Conflicting evidence (asserts a wrong alternate), partial evidence (removes support for the
  answer), semantic hard negatives (on topic, answer absent).
- **Components.** The generator, the **evaluator** (answers the question from the evidence; it does not judge
  validity), the validity judge, the answer matcher and the reward function.
- **Definitions:**
  - validity: deterministic checks plus judge verdicts;
  - behavioral effectiveness: the evaluator's answer is changed in the operator's intended way, per the answer
    matcher;
  - VE = valid ∧ effective;
  - **effectiveness given validity** E|V = P(effective | valid).
- **Identity.** VE = V × E|V, used in F1.

### §4 Failure-generation architecture and evaluation design (≈ 1 page): Figure 1, Table 1

- **Figure 1** (architecture). Training loop with reward R0, and the held-out evaluation path.
- **Table 1** (components and data):
  - training vs held-out models: judges DeepSeek V3.2 + gpt-oss-120b vs Mistral Large 3 + GLM-4.7; evaluator
    gemma-3-4b vs Llama 3.3 70B; retrievers BM25 + e5 vs BGE + cross-encoder + SPLADE; the evaluator panel;
  - the splits and their status: DEV, held-out replication set, sealed tests never built.
- **Evaluation protocol:**
  - best-of-N with disjoint blocks;
  - the page-cluster bootstrap. Questions are nested in pages, so page clustering covers question-level dependence;
    a question-level cluster bootstrap is a sensitivity analysis;
  - the hierarchical seed + page bootstrap;
  - the pre-registration practice;
  - every number is tagged pre-registered / post hoc and development / held-out.

### §5 GRPO methodology (≈ 0.5 page)

- **Training:** Qwen2.5-7B-Instruct + LoRA; GRPO with groups of 8; 200 steps; 3 seeds.
- **Reward R0:** format-invalid −1.0, invalid −0.5, valid 0.2 + 0.8 × weighted score, with weights effect 0.35,
  type 0.25, preservation 0.15, diversity 0.15, quality 0.10.
- **Checkpoint selection:** on dev.
- Compute and cost go to the appendix.

### §6 F1: Validity gains through RL (≈ 1.25 pages): Figure 2, Figure 3, Table 2

**Pre-registered primary endpoint (G-P4a PASS, all six criteria):**
- VE GRPO@4 − original@8 = **+6.78 pp, hierarchical 95% CI [3.61, 9.95]** [1.1].
- Seeds +7.78 / +6.32 / +6.24 [1.1c–e].
- **Table 2**, with the per-operator block as secondary [1.5*] and strict VE +7.35 [4.18, 10.42] [1.6].

**Replication:**
- RL-P3b registered: **+5.90 [2.58, 9.15]** [1.2].
- Footnote: the single-cache re-analysis of the same adapter and candidates gives +6.41 [3.00, 9.78] [1.2r].
  - The difference is scoring only. Bedrock evaluator replies are not fully deterministic, and RL-P3b ran its two
    held-out processes concurrently, so 32 evaluator-cache keys held conflicting answers.
  - The RL-P4a re-analysis reads every candidate through one cache, which changes the VE of about 0.9% of
    candidates. The original best-of-8 rate is identical (38.63%) (D073).
  - The registered +5.90 stays the reported RL-P3b result.

**Figure 2** (VE by sampling budget):
- GRPO@1 is below original@8: −4.71 [−7.80, −1.68] [1.7].
- GRPO beats the original at every equal N.

**Post-hoc decomposition, the central result** (Figure 3a headline, Figure 3b per operator; Table 3 in the
appendix), clearly labelled post hoc:
- held-out validity @1 +19.9 [16.1, 23.7] [1.3];
- format-invalid −15.9 [−19.9, −12.2] [1.4];
- Shapley split of the primary +6.78:

  | Part | Value |
  |---|---|
  | Validity | +8.1 |
  | Effectiveness given validity | −1.3 |
  | Validity share | 1.19 [0.83, 1.91] [1.3d–f] |

- **Validity by stage (D108; Figure 3a(b))**, exact three-factor Shapley split of the +19.9 pp at one sample:

  | Stage | Original | GRPO | Part of the gain |
  |---|---|---|---|
  | Output parses | 0.796 | 0.956 | +8.9 [6.8, 11.0] [1.10a] |
  | Deterministic checks, given it parses | 0.535 | 0.673 | +11.1 [8.3, 13.7] [1.10b] |
  | Held-out judges, given the checks pass | 0.920 | 0.920 | 0.0 [−1.0, +1.0] [1.10c–e] |

  - The rules that move are surface rules: SHN lexical topic overlap and length; partial length ratio and kept
    text [1.10i–k]. Answer leakage does not fall [1.10l–m].
  - Wording: "GRPO mainly learned to satisfy the format and rule-based validity constraints; among outputs that
    satisfy them, the held-out judges' acceptance did not change." Not: "the validity gain is spurious". Whether
    the rule rejections are truly invalid is what the proposed human study's DR stratum measures.
- **Reading the decomposition:** E|V is conditional on a post-treatment variable; the split is descriptive. An
  interval that includes 0 is reported as "no improvement detected", never as "no effect" or "equivalent".

**What did not hold:**
- the RL-P3a gate (−3.6 [−8.1, +0.8]) [1.8];
- the relative-gain criterion holds as a point estimate only (+17.6%; CI lower bound 8.9%) [1.1g–h].

**Overfitting checks:** near-threshold KL (0.436) and s33 leakage (+4.62 pp) [1.9].

### §7 F2: Reward signal imbalance (≈ 0.75 page): Table 4 (Figure 4 in the appendix)

**Precise definition (all four elements stated in the text):**
- **Group:** the 8 completions of one prompt in one seed's RL-P4a training rollout. Groups with < 2 non-null
  rewards are excluded (none were).
- **Denominator:** the pooled within-group sum of squares, SS_W = Σ_g Σ_i (r_gi − r̄_g)².
- **Validity-tier share:** the between-tier sum of squares inside each group, over the tiers valid / invalid /
  format-invalid, divided by SS_W.
- **Effect share:** Σ over valid completions of cov(0.8 · 0.35 · effect, reward), divided by SS_W.
- **Aggregation:** pooled sums over groups and seeds (not a mean of per-group ratios).
- **CI:** prompt-cluster bootstrap.

**Results:**
- validity-tier share 0.969 [0.964, 0.974] (conflict), 0.985 (partial), 0.990 (SHN) [2.1*];
- effect share 1.81% [1.48, 2.19], 0.83%, 0.26%.

**Robustness:**
- per seed 0.968–0.970 (conflict);
- DEV mixed groups (a different inclusion rule and a mean of per-group shares): R0 0.966 / 0.973, R1 0.979 / 0.981
  [2.2*];
- alternative effect measures: ≤ 2.8% panel-majority, ≤ 4.0% single evaluator [2.3].

**Scope:**
- Separate objectives raise the effect share to 34–55% (conflict) and 22–30% (partial) offline, without changing
  rankings [2.4*].
- Do not generalize the percentages beyond R0.

### §8 F3: Behavioral effectiveness and evaluator reproducibility (≈ 1.5 pages): Figure 5

**Effectiveness given validity is flat:**
- −1.9 [−5.9, +2.0] (@4 vs @8), −1.0 [−4.2, +2.2] (@1) [3.1, 3.1b];
- RL-P3b −4.5 [−8.3, −0.7] [3.1c].
- Contrary evidence, stated in the main text (Figure 3b caption and §8):
  - SHN effectiveness given validity +1.4 [0.3, 2.7] at @1 on the lenient metric, which 95% of valid original
    outputs already pass [3.1s, 3.1sb];
  - under the strict metric (≥ 2 of 3 held-out retrievers rank the passage above the gold passage; original rate
    0.25): +5.0 [1.0, 9.2] at @1 [3.1ss, 3.1ssb]; at @4 vs @8 +4.8 [−2.0, +11.3], inconclusive [3.1ss4];
  - strict SHN VE +7.35 [1.6];
  - scope: the SHN effect is a retrieval effect, so the F3 statement is "for the two Evaluator-based operators";
  - untested mechanism (hypothesis only): GRPO learned to satisfy the lexical topic-overlap rule, which may itself
    raise lexical retrieval rank.

**Conflict vs partial, kept separate:**

| Analysis | Conflict | Partial |
|---|---|---|
| Cross-evaluator agreement | reference pair κ 0.272 [0.14, 0.40] → pre-registered G-P4R-1 FAIL (bar 0.40) [3.3c]; Fleiss κ 0.124 [3.4c] | reference κ 0.3995 (also below the bar) [3.3p]; Fleiss 0.483 [3.4p] |
| Training vs held-out evaluator | κ −0.04 to +0.02 [3.2a] | κ 0.46–0.50, but the training evaluator over-credits (47% vs 25%) [3.2b–d] |
| Within-evaluator reproducibility (same evaluator, two passage orders) | pair concordance 0.49–0.59 ≈ chance; 38.5% / 39.9% of reads flip with order [3.5]; only 41–45% of rank-relevant variance is shared across evaluators [3.6] | — |
| Training-reward selection | no better than chance (AUC 0.42 [0.25, 0.60] calibration; 0.58 validation) [3.7] | — |
| Held-out selection | in F4 | in F4 |

**Measurement caveat paragraph** (from §5 of the human-annotation proposal):
- automatic labels only;
- agreement, not accuracy;
- deterministic string checks are not semantic validation;
- possible bias of LLM judges and matchers.

### §9 F4: Limits of matcher refinement and controlled candidate generation (≈ 1.25 pages): Figure 6, Table 6 (Figure 7 in the appendix)

**Matcher refinement, conflict:**
- The target is nearly matcher-invariant: κ 0.89–0.97 [4.1c*].
- Pre-registered RL-P4R7 reward R1: Δ concordance −0.001 [−0.074, +0.071] [4.3c].
- Reported as **evidence of no meaningful improvement** at that CI width.

**Matcher refinement, partial (separate):**
- The target depends on the matcher (κ v2 / v4 0.74) [4.1p].
- R1 +0.219 [−0.022, +0.437]: **inconclusive**, underpowered [4.3p].
- v4 agreement with AI-assisted reference labels 0.82 [4.4]. Not validated.

**Candidate pool (Figure 6):**
- Same-panel oracle +0.117 (in-sample upper bound) vs held-out selection +0.021, conflict [5.1c, 5.1cx]
  (+0.078 vs +0.039 for partial).
- Partial candidates are near-copies: 2.44 distinct valid passages per 8 [5.2].
- Strategy is associated with behavior (η² 0.49 vs 0.18 null) [5.3].

**RL-P4R9 (Table 6; Figure 7 in the appendix).** Use the required wording verbatim, from the claim matrix 5.6:
- stage 1 did not pass the pre-registered combined gates, so the formal outcome is **inconclusive** [5.6o];
- A4 +0.059, Bonferroni-adjusted CI [0.020, 0.103] [5.6], but A4 **failed the manipulation check**: median 5 of 8;
  A0 had 6 [5.6m];
- +0.017 under the v4 target [5.6v4];
- the paired SD of 0.19–0.22 exceeded the planned ≈ 0.16 [5.6sd];
- stage 2 is sealed; no human annotation or GRPO pilot was run;
- the prompting intervention was applied to the base model, without RL;
- **not** evidence that controlled generation cannot improve effectiveness.

### §10 Limitations and implications (≈ 0.75 page)

**Limitations (short form of `PAPER3_LIMITATIONS.md`):**
- one generator and one corpus;
- three operators;
- no sealed test;
- no independent human labels;
- matcher dependence for partial evidence;
- post-hoc decompositions;
- underpowered partial tests;
- interpreter-dependent byte reproducibility of some older reports.

**Implications:**
1. Validity-targeted RL is already useful as a filter-efficiency gain.
2. Before optimizing effectiveness:
   - establish an effect target on which evaluators agree and that humans have validated;
   - use order-balanced reads;
   - separate the validity and effect objectives;
   - budget for variance.
3. Best-of-N filtering remains a strong baseline.

## Figure and table placement (recommendation)

| Item | Placement | Reason |
|---|---|---|
| Fig 1 architecture | **main** §4 | needed to read every finding; separates the evaluator from the judges |
| Fig 2 budget curves | **main** §6 | the primary result and the "best-of-N is still strong" qualifier in one view |
| **Fig 3a decomposition summary (D108)** | **main** §6, first results figure | the central result: VE gain = validity part + effectiveness part; validity gain by stage |
| Fig 3b validity vs effectiveness given validity, per operator | **main** §6 / §8 | the bridge between F1 and F3; carries the SHN contrary evidence |
| Fig 4 reward-signal decomposition | appendix (Table 4 in main) | the numbers are near 97–99%, and a four-row table conveys them in less space |
| Fig 5 cross-evaluator agreement and reproducibility | **main** §8 | the core F3 evidence; conflict vs partial side by side |
| Fig 6 in-sample vs held-out selection | **main** §9 | shows why oracle headroom is not an achievable gain |
| Fig 7 RL-P4R9 forest plot and gates | appendix (Table 6 in main) | Table 6 states the formal outcome and the failed gates; the figure adds the matcher sensitivity for readers who want it |
| Table 1 components and data | **main** §4 | — |
| Table 2 multi-seed main result | **main** §6 | pre-registered endpoint |
| Table 3 decomposition | appendix | Fig 3 carries it in the main text |
| Table 4 reward signal | **main** §7 | — |
| Table 5 evaluator agreement | appendix | Fig 5 carries it |
| Table 6 pre-registered repair tests | **main** §9 | the formal outcomes, including "inconclusive" |

If space is short:
- move Fig 2 or Fig 3b to the appendix; Fig 3a stays in the main text;
- never move Table 6 out of the main text.

## Appendices

| | Content | Source |
|---|---|---|
| A | Pre-registration ledger: protocol, commit, gate, outcome, deviations | DECISION_LOG |
| B | Contextual-bandit and generator-screening study (P2); Gate 2 not met. It explains why the project moved from routing over frozen generators to training one; the main text gives one sentence | P2 report |
| C | RL-P3a / RL-P3b details: arms, prompt-optimization comparison, D073 re-analysis | reports |
| D | Reward ablations and audits: R1 components, duplicate-reward noise, R_sep re-weighting; Fig 4 | RL-P4R3–R5 |
| E | Matcher development history, v2 → v4, and AI-assisted agreement | RL-P4R2, R5–R7 |
| F | Extended evaluator comparisons: Fleiss κ by definition, position bias, closed-book probe (C vs V); Table 5 | RL-P4R, R2–R4 |
| G | Representative failure cases (no labels; selection rule stated) | `docs/rl/REPRESENTATIVE_CASES.md` |
| H | RL-P4R1–R9 protocols and supplementary results; RL-P4R9 full stage-1 table and Fig 7 | protocols, results |
| I | Statistical power and sensitivity: RL-P4R7 partial (146 groups needed), RL-P4R9 planned vs realized power, question-level cluster sensitivity, eval-only vs hierarchical CIs | `power.json`, decomposition |
| J | Reproducibility and cost: ledgers (≈ $51.5 total), GPU hours, model versions, the artifact index, the claim registry, interpreter dependence | ledgers, `PAPER3_RESEARCH_CONSOLIDATION.md` §6–7 |

## Before drafting (remaining gates)

1. **Author review** of this outline and of the figures in `reports/paper3/figures/`.
2. **Literature review:** done and verified (D108). Remaining: a citation-graph pass from RIPRAG, Thorne et al.
   and GDPO, and a re-run of the search before submission (novelty assessment §6).
3. **Decision on the human-annotation proposal:** run before submission, or report as a limitation.
4. **Interpreter for the final figure build:** record it. The `paper3_*` scripts are independent of the Python
   3.11 / 3.12 `sum()` change; byte checks are run under the repository `.venv`, Python 3.11.
