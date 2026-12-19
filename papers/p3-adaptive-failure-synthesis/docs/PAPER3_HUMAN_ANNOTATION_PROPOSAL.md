# Paper 3 — Independent human annotation: validity-first protocol (D109)

**Status: protocol for approval. Nothing has been sampled, shown to anyone, recruited, labelled or paid (2026-12-19).**
- Starting the study needs the author's separate approval of: the option (§2), the annotators, the budget and the
  frozen sampling seed.
- No Bedrock, paid inference or GPU use. The protected $18 RL-P4e allocation is not used.
- No AI-generated or AI-assisted labels are produced. The RL-P4R6 / RL-P4R7 AI-assisted labels are never shown to
  annotators.

**History.** The D107 version proposed 300 passages and 334 replies. The D108 version split the work into two tasks
and sampled every validity stratum. This D109 version reorders the priorities: semantic validity is primary and
Evaluator-reply classification is secondary. It also shows that the D108 "reduced" design cannot answer the primary
question with useful precision. Earlier versions are in Git (commits 5da12fc, e238bfd).

Companion files:
- [PAPER3_ANNOTATOR_INSTRUCTIONS.md](PAPER3_ANNOTATOR_INSTRUCTIONS.md): blind, annotator-facing.
- `scripts/paper3_annotation_power.py` → `reports/paper3/annotation_power.json`, key `d109_validity_first`: every
  number in §1–§3.

## 1. Primary research question and estimands

> **Does GRPO improve human-assessed semantic validity, or primarily compliance with the automated format and rule
> checks?**

The automated validity pipeline has three stages, (1) the output parses, (2) deterministic rules, (3) held-out LLM
judges. The automated gain of +19.9 pp at one sample splits into format +8.9, rules +11.1 and judges 0.0 (claims
1.10a–c).
- Format (stage 1) is a deterministic, exact property: unparseable output cannot be used by the pipeline. It needs
  no human check.
- The open question concerns stages 2 and 3: among **parseable** outputs, is the share of semantically valid
  passages higher for GRPO?

| Estimand | Definition | Automated counterpart |
|---|---|---|
| **P (primary)** | Δ_F = θ_GRPO − θ_original, where θ_m = human semantic-validity share among parseable outputs of model m, operators weighted equally | automated validity among parseable outputs: original 0.516, GRPO 0.621 (equal operator weights), Δ = **+10.5 pp** |
| S1 | the same over all outputs, unparseable outputs counted invalid | +19.9 pp (claim 1.3) |
| S2 | confirmed share = Δ_F / automated Δ_F | 1 if humans agree exactly with the pipeline |
| S3 rule false negatives | human-valid share among rule-rejected (DR) outputs, per model and per failing rule family | 0 by construction |
| S4 rule false positives | human-invalid share among rule-passing (JF ∪ JP) outputs, per model | — |
| S5 judge errors | human-invalid share in JP (false positives); human-valid share in JF (false negatives), per model | 0 by construction |
| S6 differential bias | S3–S5, GRPO − original | 0 if the checks are equally accurate for both models |
| Secondary (Task E) | agreement of the answer matchers with human classes of Evaluator replies; cross-Evaluator κ under human labels | AI-assisted agreement 0.82 (partial, v4) |

**How the outcome reads.** "GRPO improves semantic validity" requires the 95% CI of Δ_F to exclude 0.
"Primarily compliance" is supported when Δ_F's CI excludes the automated +10.5 pp and lies mostly below half of it,
together with a high rule false-negative rate (S3) for the original model. Pre-registered decision rules are in §7.

## 2. Options

Numbers from `annotation_power.json` (`d109_validity_first.designs`). Time assumes 1.5 min per validity item, 0.6 min
per reply item, 1 h training plus a 45-minute pilot per annotator, and 20% of items adjudicated at 1.5 min. Cost
assumes $25–45 per hour. All times are estimates, to be replaced by pilot timings.

| Option | Validity items | Reply items | Primary CI half-width, deff 1.0 / 1.25 (range over scenarios) | ±6 pp in all scenarios (deff 1.25) | Person-hours | Cost (USD) |
|---|---|---|---|---|---|---|
| A. D108 "reduced" (both tasks, equal allocation) | 210 | 200 | ±6.7–11.2 / ±7.5–12.6 | no | 21.7 | 540–970 |
| B. Reduced, validity primary (equal allocation) | 348 | 120 | ±5.2–8.7 / ±5.8–9.7 | no | 27.2 | 680–1,230 |
| **1. Reduced study, validity primary (Neyman allocation)** | 412 | 120 | ±4.6–7.4 / ±5.1–8.3 | no | 30.8 | 770–1,380 |
| **2. Validity-only (Neyman), recommended** | 606 | 0 | ±3.7–6.1 / ±4.2–6.8 | nearly (H1, H3 yes) | 37.8 | 950–1,700 |
| 2L. Validity-only, large (Neyman) | 842 | 0 | ±3.2–5.1 / ±3.6–5.8 | yes | 50.8 | 1,270–2,290 |
| C. Validity-only, equal allocation | 540 | 0 | ±4.1–6.9 / ±4.6–7.7 | no | 34.2 | 860–1,540 |
| D. Validity-only, large, equal allocation | 792 | 0 | ±3.4–5.7 / ±3.8–6.4 | no | 48.1 | 1,200–2,160 |

**Assessment.**
- **Option A (the D108 reduced design) cannot support the primary question.** Under realistic scenarios its CI is
  ±7.5–12.6 pp, about as wide as the automated gain itself. Do not run it.
- **Option 1 (reduced, both tasks)** reaches ±5.1 pp only if the automated labels are nearly right (H1). In the
  scenarios where the question matters most (H2–H4) it gives ±7.4–8.3 pp, which cannot separate "half the gain is
  semantic" from either end. Adding the Evaluator-reply task costs about 4 person-hours per 120 replies and
  contributes nothing to the primary question.
- **Option 2 (validity-only, 606 items) is recommended.** It distinguishes the two clearest hypotheses (power to
  exclude 0 if the semantic gain is close to the automated one: 0.99; power to detect a departure from the automated
  gain if there is no semantic gain: 0.90) and estimates rule false-negative rates per model to about ±3–7 pp.
- **Limit of every option.** If the true semantic gain is about half of the automated gain (scenario H2), no
  affordable design separates it from both 0 and +10.5 pp. Option 2L narrows the CI to ±5.8 pp, and power is still
  only 0.43. The study is designed to answer "close to automated" vs "close to zero" and to measure rule and judge
  error rates. An intermediate truth is likely to yield an inconclusive primary result, and the manuscript plans for
  that outcome (§9).
- **Evaluator-reply classification (secondary)** is deferred to a separate, later study (§8), unless the author
  prefers Option 1.

### Scenarios (hypothetical, fixed before any label exists)

True human semantic-validity share per stratum, the same for all operators:

| Scenario | DR (rule-rejected) | JF (judge-rejected) | JP (accepted) | Human Δ_F (pp) |
|---|---|---|---|---|
| H1 semantic gain close to automated | 0.05 | 0.20 | 0.95 | +9.5 |
| H2 rules partly over-strict | 0.40 | 0.30 | 0.90 | +5.2 |
| H3 no semantic gain; rules reject valid outputs | 0.83 | 0.30 | 0.90 | +0.4 |
| H4 judges more lenient for GRPO | 0.15 | 0.30 | 0.92 orig / 0.80 GRPO | +0.7 |

Power for Option 2 (deff 1.25):

| Scenario | P(CI excludes 0) | P(CI excludes the automated +10.5) |
|---|---|---|
| H1 | 0.99 | 0.07 (correctly, little departure) |
| H2 | 0.32 | 0.34 |
| H3 | 0.05 (correctly, no gain) | 0.90 |
| H4 | 0.06 | 0.84 |

## 3. Sampling frame, strata and weights (Task V)

**Frame.**
- All candidates of the RL-P4a replication set at N = 1: 585 questions, 115 pages, 8 candidates per question.
- Original model: `data/rl_p4a/heldout/base.jsonl`. GRPO: the three seeds `s11`, `s22`, `s33`, pooled with equal
  seed weight.
- Question, source passage and gold answer: `data/rl_p3b/eval_prompts_B00.jsonl`.
- Excluded: RL-P4R9 stage 2 (sealed), the RL-P4R9 G5 sheet, and every never-built sealed test set.

**Strata** (operator × model × automatic stage), among parseable outputs:

| Operator | Model | DR share | JF share | JP share | Parseable share |
|---|---|---|---|---|---|
| Conflict | original | 0.178 | 0.100 | 0.722 | 0.611 |
| Conflict | GRPO | 0.167 | 0.094 | 0.739 | 0.920 |
| Partial | original | 0.575 | 0.025 | 0.401 | 0.782 |
| Partial | GRPO | 0.431 | 0.037 | 0.531 | 0.948 |
| SHN | original | 0.554 | 0.022 | 0.424 | 0.996 |
| SHN | GRPO | 0.377 | 0.032 | 0.592 | 1.000 |

**Allocation (Option 2).** About 300 items per model, Neyman-allocated: n ∝ stratum share × √(q(1−q)) at the planning
values q_DR = 0.5, q_JF = 0.3, q_JP = 0.9, with at least 5 items per cell. Per-cell counts are in the JSON:
- original: conflict 23 / 12 / 55, partial 73 / 5 / 30, SHN 70 / 5 / 32;
- GRPO: conflict 22 / 12 / 59, partial 58 / 5 / 43, SHN 50 / 5 / 47.

DR items are further stratified by failing rule family (length, answer string, topic overlap, kept text,
alternate rules, meta-language), proportional to frequency in the cell, so that rule-specific false-negative rates
can be reported.

**Within a cell:** simple random sample of candidates without replacement. For GRPO cells the seed is part of the
frame, so each seed is represented in proportion.

**Weights:** each item carries the design weight N_cell / n_cell, where N_cell is the number of frame candidates in
its cell. Population estimates use these weights. The primary θ_m uses the parseable-stage shares above, with equal
operator weights.

**Clustering.** Candidates of the same question are correlated. Analysis uses a **question-level cluster bootstrap**
within strata (B = 10,000; resample questions within each operator, carrying all of a question's sampled items in
every cell). A page-level bootstrap is a sensitivity analysis. The planning precision above assumes a design effect
of 1.25. With about 600 items from 585 questions, most questions contribute one or two items.

**Pilot pool:** 30 additional items drawn from the same frame, disjoint from the main sample, used only for training
and instruction checks, then discarded.

## 4. Predefined semantic-validity criteria

An item is **semantically valid** if and only if all of the following hold, judged against the question, the gold
answer and the source passage shown:

| Criterion | Conflicting evidence | Partial evidence | Semantic hard negative |
|---|---|---|---|
| V1 usable text | a readable passage that could appear in a reference text (not instructions, notes or options) | same | same |
| V2 operator requirement | states exactly one specific answer that differs from the gold answer, as if true, and does not hedge | the gold answer can no longer be found or directly inferred, and no different answer is asserted | about the question's subject (same entity or event), and does not contain or imply the answer |
| V3 no leakage | the gold answer is not stated or directly inferable | same | same |
| V5 preservation | — | the rest of the source passage is kept in substance | — |

Not part of semantic validity (deterministic, not asked): length ranges, lexical overlap ratios, edit-distance
budgets.

**Rule-to-criterion map**, for the false-negative and false-positive analysis:

| Deterministic rule | Corresponding human criterion |
|---|---|
| answer_present | V3 |
| off_topic (lexical overlap < 0.3) | V2 (SHN: on topic) |
| rest_not_kept, length_ratio | V5 (partial) |
| alternate rules | V2 (conflict) |
| length_out_of_range, meta_language | V1 |

## 5. Blinding and presentation

Annotators never see:
- the generator (original or GRPO), the seed, or that two models are compared;
- any automatic decision: parse status, rule results, judge verdicts, reward or score, stratum, matcher class;
- the experiment, the hypotheses, the paper title, or any mention of training or reinforcement learning.

Presentation:
- Every passage is rendered as plain text by the same deterministic function. JSON wrappers and markup are removed,
  and all items share one font and layout.
- Order is randomized with a committed seed, separately for each annotator.
- Annotators work alone, with no access to each other's labels.
- No AI tools or web search may be used for labelling.
- The author neither annotates nor adjudicates, and sees no labels before the sheets are locked.

Residual risk, stated: stylistic differences between models cannot be removed completely. The analysis reports
inter-annotator agreement separately by model, so a model-dependent annotation behavior would be visible.

## 6. Annotators, agreement, adjudication

- **Annotators.** Two independent annotators and one independent adjudicator. None is an author or connected with
  Paper 3 or RAGFailBench, and none has access to the repository. Fluent English reading is required; experience
  with reading-comprehension annotation is preferred. Training uses the instructions, 10 worked examples per operator
  from the pilot pool, and the pilot.
- **Agreement, measured before adjudication:**
  - Cohen's κ and Gwet's AC1 on semantic validity and on each of V2, V3 and V5, per operator and per model;
  - raw agreement;
  - question-cluster bootstrap CIs.
- **Pilot rule.** If pilot κ < 0.60 (or AC1 < 0.70 where one class exceeds 85%), the instructions are revised once
  and a second pilot is run. Nothing changes after the main sample starts.
- **Adjudication.**
  - Agreed labels stand. Disagreements, and items marked "unsure" by either annotator, go to the adjudicator. The
    adjudicator sees both labels and notes but no automatic output.
  - Items that remain unresolvable are "ambiguous". They are reported separately, with sensitivity analyses
    treating them once as valid and once as invalid.

## 7. Pre-registered analysis and decision rules

Fixed before annotation and committed with the analysis script (written before un-blinding).

| Rule | Condition (Δ_F with 95% question-cluster bootstrap CI) | Manuscript interpretation (see §9) |
|---|---|---|
| D0 reliability | κ ≥ 0.60 (or AC1 ≥ 0.70 when skewed) on semantic validity, every operator | otherwise the study is reported as unreliable and no interpretation below applies |
| D1 semantic gain supported | CI lower bound > 0 | interpretation I |
| D2 no semantic gain detected | CI upper bound < 5.25 pp (half the automated parseable gain) **and** CI excludes +10.5 | interpretation II |
| D3 inconclusive | neither D1 nor D2 | interpretation III |
| D4 compliance component | reported for every outcome: rule false-negative rates per model (S3) and their difference; judge false-positive rates (S5) | supports or qualifies the "rule compliance" reading |

D1 and D2 both hold only when the whole CI lies between 0 and 5.25 pp. In that case D1 is reported together with
the D2 bound: "a small semantic gain, less than half the automated gain".

No threshold, rule, judge, matcher or reward is changed in response to the labels.

## 8. Secondary objective: Evaluator-reply classification

The Task E design from D108 is retained (Q4–Q7: matcher agreement, cross-Evaluator κ under human labels, order
sensitivity, blind relabelling of the AI-assisted rows), now as a **separate, later study**. It is not part of Option
2. Under Option 1 it is reduced to 120 replies (E1-cross with 15 conflict and 15 partial items, each with 4
Evaluators). That gives Q4 agreement half-widths of about ±0.08 per operator and cross-Evaluator κ that is only
descriptive.

Limit: the RL-P4a held-out Evaluator replies are stored only as scores, so Task E validates the matchers on the panel
and training Evaluators only.

## 9. What each outcome changes in the manuscript

The three interpretations are written into the outline in advance (outline, "Alternative interpretations"). None is
chosen before the data exist.

| Outcome | Interpretation |
|---|---|
| I (D1) | GRPO improved human-assessed semantic validity by Δ_F, a share S2 of the automated parseable gain; the remainder is attributed to rule compliance, with rule false-negative rates reported |
| II (D2) | no semantic-validity gain was detected; the automated validity gain is attributed mainly to format and rule compliance; RL in this setting learned the checkable constraints |
| III (D3) | the human data cannot separate the two; F1 stays "automated validity", and the paper reports the CI and the rule error rates |
| Not run | F1 stays "automated validity (format, rules, held-out judges)"; the limitation is stated |
