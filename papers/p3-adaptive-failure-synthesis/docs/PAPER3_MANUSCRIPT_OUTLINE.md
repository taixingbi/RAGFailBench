# Paper 3 — Manuscript outline (D109 repositioning; for author review before drafting)

**Decisions:**
- **D107:** four-finding narrative and the main / appendix split.
- **D108:** decomposition made central; verified literature review.
- **D109 (author, 2026-12-19):** repositioned. The primary contribution is no longer the RL-trained failure
  generator itself. It is the **empirical decomposition of what RL improves** in automated RAG failure generation.
  The D107 title and the four-finding narrative are superseded and kept in Git history (commit e238bfd).

**D110 (2026-12-19): the first full draft follows this outline** (`paper/`; status and checklist in
[PAPER3_SUBMISSION_READINESS.md](PAPER3_SUBMISSION_READINESS.md)). Every number carries its ID in the claim registry
(`scripts/paper3_claims.py`, 176 checks), e.g. [1.1]. Figures and tables are built by `scripts/paper3_figures.py`.

**Terminology (binding for the draft):**
- **Automated validity:** the pipeline verdict (parses, passes the deterministic rules, accepted by the LLM judges).
  Never shortened to "validity" where it could be read as semantic validity.
- **Semantic validity:** the passage is a correct instance of the failure type as judged by independent humans
  ([PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md) §4). **No such labels exist yet.**
- **Format compliance:** the output parses. **Rule compliance:** passes the deterministic rules.
- **Behavioral effectiveness:**
  - evaluator-based: the Evaluator's answer changes in the intended way (conflicting, partial evidence);
  - retrieval-based: held-out retrievers rank the passage above the gold passage (semantic hard negatives).
- Generator, Evaluator, validity judge, answer matcher, reward function (D105). US spelling.
- The +19.9 pp automated-validity gain is **never** presented as a demonstrated improvement in semantic validity.
  "Reward hacking" is not used (no significant drop in a true target is shown).

## Title (working)

**What Does Reinforcement Learning Learn in RAG Failure Generation? Disentangling Validity and Behavioral
Effectiveness**

**Scope sentence (abstract and introduction):**
> "Our conclusions are specific to the reward designs, failure operators, generator, Evaluators and configurations
> we tested; they do not show that reinforcement learning cannot improve semantic validity or behavioral
> effectiveness."

## The six distinctions the paper is organized around

| # | Distinction | Measured by | Status of the evidence |
|---|---|---|---|
| 1 | Format compliance | parse success | measured; deterministic |
| 2 | Deterministic rule compliance | rule pass given parse | measured; deterministic |
| 3 | Semantic validity | independent humans | **not yet measured**; LLM-judge acceptance given rules is the automated proxy |
| 4 | Behavioral effectiveness conditional on validity | Evaluator / retriever outcome among automatically valid outputs | measured (automated) |
| 5 | Reward-signal learnability | within-group reward variance by reward tier | measured (training groups) |
| 6 | Cross-Evaluator reproducibility | agreement, order sensitivity, held-out selection transfer | measured (automated labels) |

## Abstract (skeleton, about 200 words)

1. **Problem.** Automated generation of RAG failure evidence needs outputs that are valid instances of the failure
   type and behaviorally effective. When RL improves such a generator, it is unclear which of these it improves.
2. **Setup.**
   - A GRPO-trained generator (Qwen2.5-7B, LoRA, 3 seeds).
   - Three operators.
   - A validity-gated reward.
   - Held-out judges, Evaluator and retrievers.
   - A pre-registered endpoint.
3. **Decomposition 1.** Valid-and-effective yield rises +6.8 pp at best-of-4 vs best-of-8 [1.1]. An exact split
   assigns +8.1 pp to automated validity and −1.3 pp [−3.9, +1.4] to effectiveness given validity [1.3d, 1.3e].
4. **Decomposition 2.** The +19.9 pp automated-validity gain [1.3] is format +8.9 and deterministic rules +11.1; the
   held-out LLM judges contribute 0.0 [−1.0, +1.0] [1.10a–c]. Judge acceptance of rule-passing outputs (0.92) and
   answer leakage are unchanged [1.10d–e, 1.10l–m].
5. **Effectiveness.**
   - No reproducible improvement was detected for the two evaluator-based operators under the tested
     configurations [3.1].
   - The retrieval-based operator shows a gain under the strict metric at one sample: +5.0 [1.0, 9.2] [3.1ss].
6. **Why.**
   - Under the tested reward, ≥ 97% of within-group reward variance comes from the validity tier [2.1].
   - Evaluator-based effectiveness labels disagree across Evaluators and passage orders [3.3–3.5].
   - Two pre-registered repairs did not succeed; RL-P4R9 is formally inconclusive [5.6o].
7. **Semantic validity:** one sentence from the interpretation chosen after human validation (see "Alternative
   interpretations"); until then, "independent human validation of semantic validity is pending".

## Research questions

| RQ | Question | Section |
|---|---|---|
| RQ1 | When GRPO increases the yield of valid and effective failure evidence, which part grows: validity or effectiveness given validity? | §6 (Decomposition 1) |
| RQ2 | Which stage of automated validity improves (format, rules, judges), and does semantic validity improve? | §7 (Decomposition 2) |
| RQ3 | Does effectiveness conditional on validity improve, and does the answer differ between evaluator-based and retrieval-based effects? | §8 |
| RQ4 | Is the effectiveness signal learnable under the tested reward? | §9 |
| RQ5 | Is behavioral effectiveness reproducible across Evaluators, passage orders and held-out selection, and do matcher refinement or controlled generation recover it? | §10 |

## Contributions (revised; wording from [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md) §4)

1. **A decomposition of what RL improves in RAG failure generation.** The held-out yield gain of a GRPO-trained
   generator is split into automated validity and effectiveness given validity. In full-text reading, the closest
   RL-trained RAG failure and adversarial generators (RIPRAG, VerTox, ReGENT, CREEP) report end-task success without
   this split. We therefore say "to our knowledge, not reported for RL-trained RAG failure generators".
2. **An explicit stage-level decomposition of automated validity,** with confidence intervals across seeds and
   operators and held-out judges. It shows that the gain sits in format and rule compliance while LLM-judge
   acceptance is unchanged.
   - The pattern itself is not claimed as new. Numbers reported by Thorne et al. (2024) for PPO question
     generation imply the same shape: their valid share rises from 0.49 to 0.54 while judge-answerable among
     format-passing items goes from 0.64 to 0.62. The authors interpret it differently.
   - It comes with a pre-registered human protocol that separates semantic validity from compliance (outcome: see
     the alternative interpretations).
3. **A tier-wise quantification of reward-signal learnability** for a validity-gated reward. It is consistent with
   easy-objective dominance in multi-reward GRPO (GDPO; SAW), reward-variance theory (Razin et al.) and RIPRAG's
   qualitative diagnosis of weak group-relative signals.
4. **A measurement of cross-Evaluator reproducibility** of behavioral effectiveness for generated RAG evidence. It
   extends evidence reported for judges and adversarial sets (Phang et al.; RAGuard; Rainbow Teaming's judge-specific
   overfitting).
5. **Pre-registered tests of two repairs** (matcher refinement, controlled generation), reported with their formal
   negative and inconclusive outcomes.

No "first" claims. The method (RL-trained RAG failure generation) is presented as the testbed, citing its
precedents.

## Main paper (about 9 pages)

### §1 Introduction (≈ 1 page)

- Motivation: automated RAG failure benchmarks need valid and effective evidence. RL is increasingly used to train
  such generators (RIPRAG, VerTox, ReGENT), but reported gains are end-task numbers that do not show what improved.
- The six distinctions, RQ1–RQ5, the two decompositions, the contributions and the scope sentence.

### §2 Related work (≈ 0.75 page)

Sources: [PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md) (with the D109 full-text and citation-graph
addendum), [PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md).

- **RL-trained RAG failure and adversarial generators (the testbed's precedents):**
  - RIPRAG: RL from black-box feedback; group normalization replaced by batch normalization (ASR 0.72 vs 0.17 on NQ
    without it);
  - VerTox: GRPO-type RLVR with an NLI corruption proxy; transfer to other rankers;
  - ReGENT, CREEP / MA-GRPO;
  - none separates validity from conditional effectiveness, and none reports seed-level CIs (full-text check, D109).
- **RL generators of evaluation data:** Thorne et al. 2024. Its valid share rises while judge-answerable stays flat;
  hallucinated items pass the LLM judges; difficulty is measured on the reward's own QA models. Also CRT, DiveR-CT,
  SPICE (a format-only validity gate). Prompt optimization as an alternative: GEPA.
- **Generated failure evidence and its validation:** PoisonedRAG (why its effectiveness is higher), ConflictBank,
  FaithEval, Xie et al., UAEval4RAG. Validity vs adversarialness: Dynabench, AdvScore, AutoBencher.
- **Easy objectives dominate RL:**
  - format and length: Xin et al.; Singhal et al.;
  - multi-reward GRPO: GDPO, which recommends gating the easy reward on the hard one, the reverse of R0's gate; SAW;
  - reward variance: Razin et al.;
  - zero-variance groups: DAPO, RL-ZVP.
- **Agreement, transfer, selection:**
  - Phang et al. 2022, RAGuard;
  - Rainbow Teaming: the abstract says "highly transferable", but transfer ASR averages 50% of the original and
    there is Llama-Guard-specific overfitting; cite both halves;
  - Gao et al. 2023, Stroebl et al.; order and judge biases.
- **RL vs best-of-N:** Yue et al. 2025, Gui et al., Brown et al.
- **Benchmark platform:** Paper 1 (RAGFailBench).

### §3 Problem formulation (≈ 0.75 page)

- **Operators.** Conflicting evidence, partial evidence, semantic hard negatives (SHN).
- **The validity pipeline as three sequential stages:**
  - F: the output parses;
  - D: deterministic rules (length ranges, answer-string leakage, lexical topic overlap, kept-text ratio,
    alternate rules, meta-language);
  - J: held-out LLM judges.

  Automated validity V = F × D|F × J|D. Semantic validity is defined separately (human criteria V1–V5).
- **Effectiveness.** Evaluator-based (answer matcher on the Evaluator's reply) and retrieval-based (rank against the
  gold passage). VE = V ∧ effective; E|V = P(effective | V); VE = V × E|V.
- **The two decompositions:**
  - Decomposition 1: ΔVE = validity part + effectiveness-given-validity part;
  - Decomposition 2: ΔV = format part + rules part + judge part.

  Both use exact symmetric (Shapley) splits. They are post hoc and descriptive. E|V is conditional on a
  post-treatment variable.

### §4 Experimental design (≈ 1 page): Figure 1, Table 1

- Figure 1 (architecture); Table 1 (training vs held-out components; splits and their status).
- Protocol:
  - best-of-N with disjoint blocks;
  - a seed + page hierarchical bootstrap, with a question-level cluster bootstrap as sensitivity;
  - each number tagged pre-registered or post hoc, development or held-out.
- GRPO setup and reward R0:
  - format-invalid −1.0, invalid −0.5, valid 0.2 + 0.8 × weighted score (effect 0.35, type 0.25, preservation
    0.15, diversity 0.15, quality 0.10);
  - the effect term counts only for valid outputs (gated on validity);
  - checkpoints are selected on dev; compute goes to the appendix.

### §5 Registered endpoint (≈ 0.5 page): Table 2

- VE GRPO@4 − original@8 = **+6.78 pp [3.61, 9.95]**, G-P4a PASS [1.1]; seeds +7.78 / +6.32 / +6.24 [1.1c–e].
- Replication: RL-P3b registered **+5.90 [2.58, 9.15]** [1.2].
  - Footnote: the single-cache re-analysis gives +6.41 [3.00, 9.78] [1.2r]. The difference comes from scoring
    only: 32 conflicting Evaluator-cache keys from concurrent held-out processes. The re-analysis changes the VE of
    about 0.9% of candidates (D073). The registered +5.90 stays the reported result.
- What did not hold:
  - the RL-P3a gate, −3.6 [−8.1, +0.8] [1.8];
  - the relative-gain criterion, which holds only as a point estimate (+17.6%; CI lower bound 8.9%) [1.1g–h].
- Best-of-N remains strong: GRPO@1 is below original@8, −4.71 [−7.80, −1.68] [1.7]. The budget curves go to the
  appendix.

### §6 Decomposition 1: what grows, validity or effectiveness? (≈ 1 page): **Figure 2a**

- Shapley split of +6.78: automated-validity part **+8.1 [5.3, 10.9]**, effectiveness-given-validity part
  **−1.3 [−3.9, +1.4]**; validity share 1.19 [0.83, 1.91] [1.3d–f].
- E|V: −1.9 [−5.9, +2.0] at @4 vs @8, and −1.0 [−4.2, +2.2] at @1 [3.1, 3.1b]. RL-P3b: −4.5 [−8.3, −0.7] [3.1c].
- Wording: "the yield gain is accounted for by automated validity; no improvement in effectiveness given validity
  was detected (the interval includes small gains and losses)". Never "no effect" or "equivalent".

### §7 Decomposition 2: which stage of validity improves? (≈ 1.25 pages): **Figure 2b**, **Figure 3**

- Automated validity at one sample: **+19.9 [16.1, 23.7]** [1.3], split into:

  | Stage | Original | GRPO | Part of the gain |
  |---|---|---|---|
  | Format (output parses) | 0.796 | 0.956 | +8.9 [6.8, 11.0] [1.10a] |
  | Deterministic rules, given it parses | 0.535 | 0.673 | +11.1 [8.3, 13.7] [1.10b] |
  | Held-out LLM judges, given the rules pass | 0.920 | 0.920 | 0.0 [−1.0, +1.0] [1.10c–e] |

- By operator (Figure 3):
  - conflict: almost entirely format, +22.6 of +23.9 [1.10n];
  - partial: format +7.7 and rules +11.7 [1.10o–p];
  - SHN: rules +16.8 [1.10q];
  - the judge part is within ±1 pp everywhere [1.10r].
- The rules that move are surface rules: the SHN lexical topic overlap and length range; the partial length ratio
  and kept-text rules [1.10i–k]. Answer leakage does not fall: partial 0.200 original vs 0.213 (s11) [1.10l–m].
- Among parseable outputs, automated validity rises +10.5 pp (operators weighted equally) [1.10s]. **Whether this is
  a semantic-validity gain is the open question** that the human protocol answers.
- **Related observation:** Thorne et al.'s reported numbers imply the same shape for PPO question generation. Cite
  this as consistent prior evidence that the authors interpreted differently; do not attribute the claim to them.
- **Semantic validity paragraph:** one of the three prepared interpretations below. Before the study, use the "not
  run" text.
- Wording rule: "GRPO improved compliance with the format and rule-based validity checks; the held-out judges'
  acceptance of rule-passing outputs did not change." Not "the validity gain is spurious", and not "reward hacking".

### §8 Effectiveness conditional on validity (≈ 0.75 page): **Figure 4**

- **Evaluator-based operators:** per operator at @1, conflict −1.5 [−6.3, +3.6] and partial +2.2 [−4.9, +9.6].
  Scoped conclusion (verbatim): **"No reproducible improvement was detected for the two evaluator-based failure
  operators under the tested configurations."**
- **Retrieval-based operator (SHN), all three results:**
  - lenient metric, +1.4 [0.3, 2.7], with an original rate of 0.95, near ceiling [3.1s, 3.1sb];
  - strict metric (≥ 2 of 3 held-out retrievers), +5.0 [1.0, 9.2], original rate 0.25 [3.1ss, 3.1ssb];
  - strict metric at @4 vs @8, +4.8 [−2.0, +11.3], inconclusive [3.1ss4];
  - plus strict SHN VE +7.35 [1.6].
- This parallels VerTox, whose RL gains are also retrieval-rank gains under transfer.
- Untested mechanism, stated as a hypothesis only: satisfying the lexical topic-overlap rule may itself raise
  lexical retrieval rank.
- Do not generalize to other operators or other RL methods.

### §9 Reward-signal learnability (≈ 0.75 page): Table 4

- Definition, with all four elements:
  - group = the 8 completions of one prompt in one seed's training rollout;
  - denominator = the pooled within-group sum of squares;
  - tier share = the between-tier sum of squares over valid / invalid / format-invalid;
  - aggregation = pooled sums;
  - CI by prompt-cluster bootstrap.
- Validity tier 0.969 [0.964, 0.974] / 0.985 / 0.990; effect term 1.81% [1.48, 2.19] / 0.83% / 0.26% [2.1*].
  Zero-variance groups: 18 / 37 / 12%.
- Kept separate: the RL-P4R8 DEV mixed-group analysis (mean of per-group shares): R0 0.966 / 0.973, R1
  0.979 / 0.981 [2.2*]. Alternative effect measures: ≤ 2.8% panel majority, ≤ 4.0% single Evaluator [2.3].
- Context:
  - consistent with GDPO and SAW (an easier objective dominates), Razin et al. (low-variance terms teach poorly) and
    RIPRAG (near-zero within-group differences);
  - R0 gates in the opposite direction to GDPO's recommendation: the hard effect term counts only when the easy
    validity tier passes;
  - GDPO's gating, per-reward normalization and RIPRAG's batch normalization were not tested.
- Separate objectives raise the effect share offline to 34–55% (conflict) and 22–30% (partial) without changing
  rankings [2.4*]. Do not generalize beyond R0.

### §10 Cross-Evaluator reproducibility and the limits of repairs (≈ 1.25 pages): **Figure 5**, **Figure 6**, Table 6

- **Reproducibility**, conflict vs partial kept separate:
  - reference-pair κ: conflict 0.272 [0.14, 0.40], which fails G-P4R-1; partial 0.3995, also below the 0.40 bar
    [3.3c, 3.3p];
  - Fleiss κ: 0.124 and 0.483 [3.4c, 3.4p];
  - training vs held-out Evaluator κ: conflict −0.04 to +0.02 [3.2a];
  - 38.5% / 39.9% of conflict reads flip with passage order [3.5];
  - same-Evaluator pair concordance 0.49–0.59, about chance;
  - training-reward selection AUC 0.42 [0.25, 0.60] [3.7].
- **Selection transfer (Figure 6):** same-panel oracle +0.117 vs held-out selection +0.021 for conflict [5.1c,
  5.1cx]; partial +0.078 vs +0.039.
- **Matcher refinement:**
  - conflict R1: Δ concordance −0.001 [−0.074, +0.071], evidence of no meaningful improvement at that CI width
    [4.3c];
  - partial: +0.219 [−0.022, +0.437], inconclusive [4.3p];
  - v4 agrees with the AI-assisted reference labels at 0.82 and is not validated [4.4].
- **RL-P4R9 (Table 6):**
  - formal outcome **inconclusive** [5.6o];
  - A4 +0.059, Bonferroni CI [0.020, 0.103], but A4 failed the manipulation check (median 5 of 8; A0 had 6) [5.6,
    5.6m];
  - +0.017 under v4 [5.6v4];
  - stage 2 sealed; prompting on the base model, without RL;
  - **not** evidence that controlled generation cannot help.

### §11 Discussion, limitations and implications (≈ 0.75 page)

- **What RL learned here:** checkable constraints (format, rules) reliably. Behavioral effect: not for the two
  evaluator-based operators, where the effect signal was a small and unreliable part of the reward. Semantic
  validity: per the human-validation interpretation.
- **Limitations:**
  - one generator, one corpus, three operators;
  - no sealed test;
  - semantic validity not yet human-validated;
  - matcher dependence for partial evidence;
  - post-hoc decompositions;
  - underpowered partial tests;
  - the held-out Evaluator's replies are stored only as scores.
- **Implications:**
  1. Report RL gains for data generators decomposed by stage and conditional effect, not as end-task yield alone.
  2. Validate rules and judges against humans before attributing gains to semantic validity.
  3. Establish a reproducible effect target before optimizing effectiveness.
  4. Best-of-N remains a strong baseline.

## Alternative interpretations (prepared in advance; none selected before human evidence exists)

Decision rules D0–D3 are pre-registered in the annotation protocol §7. The primary estimand is Δ_F, the human
semantic-validity gain among parseable outputs; the automated counterpart is +10.5 pp [1.10s].

| | **I. Human validation supports a semantic-validity gain** (CI of Δ_F excludes 0) | **II. No semantic-validity gain detected** (CI < 5.25 pp and excludes +10.5) | **III. Inconclusive** (neither) | **Study not run** |
|---|---|---|---|---|
| Abstract sentence | "Independent human annotation confirms a semantic-validity gain of Δ_F pp among parseable outputs, S2 of the automated gain; the remainder reflects rule compliance." | "Independent human annotation detects no semantic-validity gain (Δ_F [CI]); the automated validity gain reflects format and rule compliance." | "Independent human annotation could not determine whether the automated validity gain reflects semantic validity (Δ_F [CI])." | "Whether the automated validity gain reflects semantic validity remains untested." |
| §7 conclusion | RL improved semantic validity, in part; the stage split and the rule false-negative rates show how much of the automated gain is compliance | RL learned the checkable constraints; the automated validity gain should not be read as better failure evidence | the paper reports the CI, the rule and judge error rates, and states that the study could not separate the two | automated validity only; the protocol is given as future work |
| Contribution 2 | "… and human evidence that part of the gain is semantic" | "… and human evidence that the gain is compliance, not semantic validity" | "… and a human study whose result was inconclusive" | "… and a pre-registered protocol" |
| Effect on Decomposition 1 | the validity part of +8.1 is partly semantic | the validity part of +8.1 is compliance | unchanged, automated only | unchanged, automated only |
| Effect on title | none | none | none | none |
| Also reported | rule false negatives and false positives, judge errors, by model and rule family (D4) | same | same | — |

If reliability fails (D0), the study is reported as unreliable and the "Study not run" column applies, with the
reliability numbers given.

## Figures and tables (manuscript numbering → file)

| Manuscript | File (`reports/paper3/figures/`) | Placement | Content |
|---|---|---|---|
| Figure 1 | `fig1_architecture` | main §4 | pipeline, training vs held-out |
| **Figure 2** | `fig3_decomposition_summary` | **main §6–§7** | **both decompositions: (a) yield → automated validity + effectiveness given validity; (b) automated validity → format + rules + judges** |
| **Figure 3** | `fig3c_validity_stages_by_operator` | **main §7** | automated-validity stages per operator |
| Figure 4 | `fig3_validity_vs_effect` | main §8 | per-operator differences; SHN contrary evidence in the caption |
| Figure 5 | `fig5_evaluator_agreement` | main §10 | cross-Evaluator agreement, order sensitivity |
| Figure 6 | `fig6_selection_transfer` | main §10 | oracle vs held-out selection |
| Figure A1 | `fig2_budget_curves` | appendix | VE by sampling budget |
| Figure A2 | `fig4_reward_signal` | appendix (Table 4 in main) | reward-signal shares |
| Figure A3 | `fig7_rl_p4r9_controlled_generation` | appendix (Table 6 in main) | RL-P4R9 |
| Table 1 | — | main §4 | components and data |
| Table 2 | `tables/T2` | main §5 | registered endpoint |
| Table 3 | `tables/T3` | appendix | full decomposition |
| Table 4 | `tables/T4` | main §9 | reward signal |
| Table 5 | `tables/T5` | appendix | Evaluator agreement |
| Table 6 | `tables/T6` | main §10 | pre-registered repair tests (never moved out of the main text) |

If space is short, Figure 4 can move to the appendix, provided its SHN caption text goes into §8. Figures 2 and 3
stay in the main text.

## Appendices

| | Content |
|---|---|
| A | Pre-registration ledger (protocol, commit, gate, outcome, deviations) |
| B | **Contextual-bandit and generator-screening study (P2); Gate 2 not met; one sentence in the main text** |
| C | RL-P3a / RL-P3b details, the prompt-optimization comparison, the D073 re-analysis; Figure A1 |
| D | Reward ablations and audits; Figure A2 |
| E | Matcher development history and AI-assisted agreement |
| F | Extended Evaluator comparisons; Table 5 |
| G | Representative failure cases (no labels; selection rule stated) |
| H | RL-P4R1–R9 protocols and results; Figure A3 |
| I | Statistical power and sensitivity, including the annotation power analysis |
| J | Human-annotation protocol (and results, if run) |
| K | Reproducibility and cost (≈ $51.5 total), claim registry, interpreter dependence |

## Before drafting (remaining gates)

1. Author review of this outline, the contribution wording and the figures ([PAPER3_FIGURE_REVIEW.md](PAPER3_FIGURE_REVIEW.md)).
2. The author's decision on the human study (option, annotators, budget, seed). The draft can start with the "Study
   not run" texts and be updated afterwards.
3. Record the interpreter for the final figure build. The `paper3_*` scripts are independent of the Python 3.11 /
   3.12 `sum()` change.
