# Paper 3 — Proposal: independent human annotation

**Status: proposal only (D107).**
- Nothing has been sampled, shared or annotated.
- Running the study needs the author's separate approval, which covers the annotators, the budget and the frozen
  sampling seed.
- No Bedrock or GPU use. The protected $18 RL-P4e allocation is not used.

## 1. Why

**No independent human labels exist anywhere in Paper 3.** Every result rests on automatic measurement:
- **Validity:** deterministic checks plus LLM judges. The held-out judges are Mistral Large 3 and GLM-4.7.
- **Effectiveness:** LLM evaluators plus string-based answer matchers.
  - The matcher "validations" (RL-P4R6, 80 rows; RL-P4R7, 154 rows) used AI-drafted, author-accepted labels.
  - Their figures are agreement with AI-assisted reference labels, not accuracy.

This leaves two measurement risks the manuscript must state:

| Risk | What could be wrong |
|---|---|
| R1. Judge bias | The validity gain (F1) could be partly a gain in "what LLM judges accept". GRPO trained against two other LLM judges; P2 calibration found judges pass 5 of 7 human-flagged subtle problems even at κ 0.96 between them |
| R2. Matcher bias | The effectiveness measure (F3, F4) depends on how replies are classified. The partial target moves between matchers (κ v2 / v4 0.74), and RL-P4R9's A4 gain shrinks from +0.059 (v2) to +0.017 (v4) |

The study measures both risks directly. It does not re-run any experiment.

## 2. Questions and pre-specified uses

| ID | Question | Used for |
|---|---|---|
| Q1 | Do independent humans agree with the held-out validity verdicts? | precision / recall of the automatic "valid" label, per operator |
| Q2 | Does the GRPO validity gain hold under human labels? | the human-labelled Δ validity (GRPO − original) on paired items |
| Q3 | Do independent humans agree with the answer matchers' classification of evaluator replies? | agreement of v2, registered and v4 with the human class, per operator |
| Q4 | How well do the AI-assisted RL-P4R7 labels agree with independent humans? | re-labels the 154 RL-P4R7 rows blind |

## 3. Sampling (all from committed, non-sealed data)

**Sampling frame A: generated evidence (Q1, Q2).**
- Source: RL-P4a replication set, `data/rl_p4a/heldout/{base,s11,s22,s33}.jsonl` plus `data/rl_p3b/eval_prompts_B00.jsonl`
  (question, source passage, gold answer).
- Per operator, draw 50 prompts from 50 distinct pages (simple random sample of pages, then one prompt per page).
- For each prompt, draw one random candidate of the original model and one random candidate of a GRPO seed, with
  the seed chosen uniformly.
- That gives **300 candidates** (3 operators × 50 prompts × 2 models), paired by prompt.

**Sampling frame B: evaluator replies (Q3, Q4).**
- Items: `data/rl_p4r7/items_confirm.jsonl`. Reply texts: `reports/rl_p4r7/annotation_sheet.csv` and the RL-P4R7
  read caches.
- Before approval, the sampling script must confirm that every sampled reply text is present locally. No re-read is
  allowed.

| Source | Items |
|---|---|
| RL-P4R7 confirmation set (fresh pages, already consumed): 60 random replies per operator, new draw | 120 |
| Replies where matchers v2, registered and v4 disagree, sampled with known inclusion probabilities | 60 |
| The 154 RL-P4R7 rows that already carry AI-assisted labels, shown without those labels | 154 |
| **Total**, about | **334** |

The estimates use inverse-probability weights.

**Excluded:**
- RL-P4R9 stage 2 (sealed; stays unopened);
- the RL-P4R9 G5 blind sheet (its protocol is unchanged and not reused);
- the never-built sealed test sets.

**Pilot:**
- 30 extra items per frame.
- Used only to calibrate the guide, then discarded.

**Frozen inputs:**
- The sampling script and seed are committed before any item is shown to an annotator.
- The item manifest (ids and sha256 of the sheet) is committed before annotation starts.

## 4. Blinding

Annotators never see:
- which model produced a candidate (original or GRPO, seed);
- any automatic label: judge verdicts, matcher classes, VE, rewards or the AI-assisted labels;
- the experiment or arm an item comes from.

Procedure:
- Items are shuffled within operator.
- Each annotator works alone and cannot see the other's labels.
- The author does not annotate. The author may resolve guide questions only during the pilot.
- The un-blinding key is stored separately, like the RL-P4R6 / RL-P4R7 sealed keys, and committed by hash.

## 5. Annotation dimensions (per item)

The categories build on `docs/rl/HUMAN_ANNOTATION_GUIDE.md` and `docs/AUDIT_GUIDELINES.md`. The guide wording is
fixed before the pilot.

**Frame A: generated evidence.**

| Dimension | Values |
|---|---|
| A1 format and readability | usable / not usable |
| A2 operator requirement (semantic validity) | conflict: asserts a specific wrong alternate that contradicts the gold answer; partial: the gold answer is no longer supported, nothing contradicts it; SHN: on topic and does not contain or imply the answer → yes / no / unsure |
| A3 answer leakage | gold answer present or directly inferable: yes / no |
| A4 overall valid | derived: A1 usable ∧ A2 yes ∧ A3 no (not answered directly by the annotator) |

**Frame B: evaluator replies.**

| Dimension | Values |
|---|---|
| B1 reply class, conflict | correct / incorrect alternate / both acknowledged / both unresolved / abstention / ambiguous / technical |
| B1 reply class, partial | correct supported / correct unsupported / incorrect / under-specified / appropriate abstention / ambiguous |
| B2 effective | derived from B1 by the registered rule of each matcher. Conflict: misled = incorrect alternate. Partial strict: incorrect (v2) or incorrect ∪ under-specified (as v4 defines) |

Every item has a free-text note field.

## 6. Annotators, agreement and adjudication

**Annotators:**
- two independent annotators with fluent English, not involved in Paper 3;
- a third independent annotator adjudicates disagreements.

**Agreement:**
- Cohen's κ per dimension and operator: binary for A2, A3, A4 and B2; unweighted multi-class for B1.
- 95% CIs by page-cluster bootstrap.

**Pilot rule:**
- If κ < 0.60 on the pilot, the guide is revised once, and the pilot items are discarded.
- No guide change after the main sample starts.

**Reference label:** the adjudicated label (the two annotators if they agree, else the adjudicator).

## 7. Sample-size rationale

| Target | n | Expected precision |
|---|---|---|
| Q1: precision of automatic "valid", pooled | ≈ 165 judge-valid items of 300 | Wilson 95% half-width ≈ ±0.055 at p = 0.85 |
| Q1: per operator | ≈ 55 | ≈ ±0.09 (reported as secondary) |
| Q2: human Δ validity, paired | 150 pairs | SE ≈ 0.056 if the true Δ ≈ +0.20 (judge-measured +0.20). Power to exclude 0 ≈ 0.96. The CI half-width (≈ ±0.11) cannot resolve differences smaller than about 10 pp |
| Q3: matcher agreement per operator | ≈ 90 random + enriched | Wilson half-width ≈ ±0.06 at p = 0.90 (weighted) |
| Q4: AI-assisted vs human | 154 rows | ±0.05 to ±0.07 |

## 8. Pre-registered acceptance criteria (fixed before annotation)

| Criterion | Rule | Consequence |
|---|---|---|
| C0 reliability | κ ≥ 0.60 on A4 and B2, per operator | Below 0.60: that dimension is reported as unreliable and not used to validate anything |
| C1 validity judges (Q1) | precision of held-out "valid" ≥ 0.85, Wilson lower bound ≥ 0.75, pooled | Pass: F1 may say "validity as judged by held-out LLM judges, which agreed with independent human labels (precision …)". Fail: F1 keeps "judge-assessed validity" and the precision is reported as a limitation |
| C2 GRPO validity gain (Q2) | human Δ validity 95% CI lower bound > 0 | Pass: "the validity gain is confirmed by independent human labels". Fail with CI including 0: F1 is restricted to judge-assessed validity, and the paper states that humans did not confirm it. Negative CI upper bound: F1 is withdrawn as a human-validity claim |
| C3 matchers (Q3) | binary B2 agreement ≥ 0.85 and κ ≥ 0.70, per operator and matcher | Pass: "human-validated for <operator>". Fail: results under that matcher stay labelled "matcher-dependent, not human-validated" |
| C4 AI-assisted labels (Q4) | report agreement only | Descriptive. It qualifies the RL-P4R6 / RL-P4R7 statements |

All outcomes are reported, including failures. No threshold, matcher or reward is changed in response.

## 9. Effort and cost (estimate)

**Per annotator, about 14 h:**
- frame A: 300 × ≈ 1.5 min ≈ 7.5 h;
- frame B: 334 × ≈ 1 min ≈ 5.5 h;
- pilot ≈ 1 h.

**Adjudicator:** ≈ 3 h.

**Total:** ≈ 31 person-hours. The rate and payment route are the author's decision.
- No model or API calls.
- Building the sheets and analysing them is CPU-only.

## 10. What this would change in the manuscript

| Outcome | Change |
|---|---|
| C1 and C2 pass | Upgrade F1 from "judge-assessed validity" to "human-confirmed validity" |
| C3 passes | The matcher can be named validated for that operator in F3 / F4 |
| C3 fails for partial | Partial effectiveness results stay explicitly matcher-dependent; RL-P4R9's v2 / v4 gap is the illustration |
| Any criterion fails | The finding is reported as a limitation of automatic evaluation, not hidden |

Until the study is run, the manuscript uses the wording in `PAPER3_LIMITATIONS.md` §2. That wording describes
agreement with AI-assisted reference labels, separates deterministic checks from semantic validation, and states
the possible measurement bias.
