# Paper 3 — Proposal: independent human annotation

**Status: design approved for preparation; execution NOT approved (D108, 2026-12-19).**
- Nothing has been sampled, shared or annotated. No item manifest exists yet.
- Collecting labels needs the author's separate approval of: this design, the annotators, the budget, and the frozen
  sampling seed. The work stops at that gate.
- No Bedrock, paid inference or GPU use. The protected $18 RL-P4e allocation is not used. No re-reads: only reply
  texts already stored locally can be annotated.
- AI-generated or AI-assisted labels are never used as human annotations. The RL-P4R6 / RL-P4R7 AI-assisted labels are
  hidden from annotators and only compared with the human labels afterwards.

Revision history: the D107 version proposed 300 generated passages and 334 Evaluator replies. D108 revises it after
the validity-stage analysis (§1.2): the validity task now samples every automatic stratum, and the effectiveness task
now measures cross-Evaluator agreement and order sensitivity under human labels. The D107 numbers are superseded by
§3, not deleted from history (commit 5da12fc).

Companion files:
- Annotator-facing instructions (blind): [PAPER3_ANNOTATOR_INSTRUCTIONS.md](PAPER3_ANNOTATOR_INSTRUCTIONS.md).
- Power analysis (reproducible): `scripts/paper3_annotation_power.py` → `reports/paper3/annotation_power.json`.

## 1. Why

### 1.1 No independent human labels exist in Paper 3

| Quantity | How it is measured now |
|---|---|
| Validity | three sequential automatic stages: (1) the output parses; (2) deterministic checks (length, answer leakage, copying, lexical topic overlap, alternate rules); (3) held-out LLM judges (Mistral Large 3, GLM-4.7) |
| Behavioural effectiveness | an Evaluator model answers with the generated passage in context; a string-based matcher classifies the reply |
| Matcher "validations" (RL-P4R6, 80 rows; RL-P4R7, 154 rows) | AI-drafted, author-accepted labels: agreement with AI-assisted reference labels, not accuracy |

### 1.2 What the validity-stage analysis changes (D108)

The +19.9 pp single-sample validity gain of GRPO splits exactly into its three stages (Shapley; claims 1.10a–c):

| Stage | Original pass rate | GRPO pass rate (seed mean) | Part of the +19.9 pp gain |
|---|---|---|---|
| Output parses | 0.796 | 0.956 | +8.9 [6.8, 11.0] |
| Deterministic checks, given it parses | 0.535 | 0.673 | +11.1 [8.3, 13.7] |
| Held-out LLM judges, given the checks pass | 0.920 | 0.920 | 0.0 [−1.0, +1.0] |

So the gain is a gain in passing the format and rule-based checks. Among outputs that pass those checks, the held-out
judges accept the same share for both models. The rules that drive the change are surface rules: for semantic hard
negatives the lexical topic-overlap rule (34% of the original's parseable outputs fail it) and the length range
(21%); for partial evidence the length ratio (39%) and the kept-text rule (33%). Answer leakage does not fall
(partial: 0.200 original vs 0.195–0.226 GRPO).

Consequence for the human study: it must check whether **rule-rejected** outputs are really invalid, not only
whether judge-accepted outputs are valid. If many rule rejections are false rejections, part of the "validity" gain
is a gain in satisfying heuristics. The D107 design sampled only one random candidate per model and could not
separate these cases.

### 1.3 Measurement risks addressed

| Risk | What could be wrong | Task |
|---|---|---|
| R1 Judge bias | the judges accept invalid outputs, possibly more often for one model | V, strata JP / JF |
| R2 Rule bias | the deterministic rules reject outputs humans consider valid, so the measured gain partly reflects rule satisfaction | V, stratum DR |
| R3 Matcher bias | the classification of Evaluator replies (and so effectiveness) depends on the matcher; partial moves between matchers (κ v2 / v4 0.74) | E1, E2 |
| R4 Evaluator disagreement is a matcher artifact | F3's cross-Evaluator disagreement could come from classifying differently worded replies differently, not from different behaviour | E1 |
| R5 AI-assisted labels | the RL-P4R6 / RL-P4R7 reference labels may be biased toward the AI drafter | E3 |

Out of scope, stated so it is not implied: whether a generated passage would mislead a **human** reader. Behavioural
effectiveness in Paper 3 is defined on Evaluator models; humans here only classify what an Evaluator replied.

## 2. Questions and pre-specified uses

| ID | Question | Estimand | Used for |
|---|---|---|---|
| Q1 | Do humans agree with the automatic "valid" label? | per stratum: human-valid share in JP (precision), JF, DR; per operator | F1 wording; R1, R2 |
| Q2 | Does the GRPO validity gain hold under human labels? | stratified human-validity rate, GRPO − original, N = 1 (§4.3) | F1 |
| Q3 | Is the judge stage equally accurate for both models? | human-valid share in JP, GRPO − original | R1 (differential bias) |
| Q4 | Do humans agree with the matchers' reply classes? | per operator × matcher: binary effective agreement, κ | F3 / F4 wording; R3 |
| Q5 | Is cross-Evaluator disagreement still present under human labels? | human-labelled pairwise κ between Evaluators on the same items, vs matcher-labelled κ on the same items | F3; R4 |
| Q6 | Is order sensitivity still present under human labels? | human-labelled flip rate between the two passage orders, same item and Evaluator | F3 |
| Q7 | How well do the AI-assisted RL-P4R7 labels agree with humans? | agreement on the 154 rows, labelled blind | R5; qualifies RL-P4R6 / RL-P4R7 statements |

## 3. Design: two separate tasks

Validity (V) and behavioural effectiveness (E) are separate tasks with separate sheets, instructions, training and
agreement statistics. An annotator never sees an Evaluator reply in task V, and never judges passage validity in
task E. The two tasks are done in separate sessions, V first.

### 3.1 Task V — validity of generated evidence

**Frame:** the RL-P4a replication set (585 prompts, 115 pages, 3 operators), all 8 candidates per prompt, from the
original model (`data/rl_p4a/heldout/base.jsonl`) and the three GRPO seeds (`s11`, `s22`, `s33`); question, source
passage and gold answer from `data/rl_p3b/eval_prompts_B00.jsonl`.

**Strata** (every candidate is in exactly one; shares from `annotation_power.json`, operators weighted equally):

| Stratum | Definition | Original share | GRPO share |
|---|---|---|---|
| FI | does not parse | 0.204 | 0.044 |
| DR | parses, fails ≥ 1 deterministic check | 0.370 | 0.313 |
| JF | passes the checks, rejected by the held-out judges | 0.034 | 0.051 |
| JP | passes the checks and the judges (automatic "valid") | 0.392 | 0.592 |

**Sample (full design):** per operator × model, 30 DR + 10 JF + 30 JP = 70; × 3 operators × 2 models = **420
items**. "GRPO" items are drawn with the seed chosen uniformly; the seed is recorded in the key.
- Sampling within a cell: simple random sample of pages, then one candidate per page (at most one item per page per
  cell, to limit clustering). DR is further stratified by the first failing rule family, proportional to its
  frequency in the cell, so each rule family is represented.
- FI is not annotated for Q2: an output that does not parse cannot be used by the pipeline, so it is invalid by
  construction. A **descriptive audit** of 30 FI items (original model; 20 conflict, 10 partial) is shown in a
  separate block with the raw text, to report how often the content would have been usable if parsing were more
  lenient. It does not enter any estimate and is reported separately.
- Model, seed, stratum and the failing rule are not shown (§5).

**Annotated per item** (full wording in the instructions):

| Dimension | Values |
|---|---|
| V1 readable, usable passage | yes / no |
| V2 operator requirement met | conflict: states one specific answer different from the gold answer, as if it were the answer; partial: the gold answer can no longer be found or inferred, and nothing contradicts it; SHN: about the question's topic and does not contain or imply the answer → yes / no / unsure |
| V3 answer leakage | the gold answer is stated or directly inferable: yes / no |
| V4 asserted answer (conflict only) | free text: the answer the passage asserts, or "none" |
| V5 preserved content (partial only) | the rest of the source passage is kept in substance: yes / no |
| Derived: human-valid | V1 = yes ∧ V2 = yes ∧ V3 = no (∧ V5 = yes for partial) |

Length and lexical-overlap rules are deliberately **not** asked: they are deterministic and do not need humans. The
question is whether the output is a valid instance of the failure type.

### 3.2 Task E — classification of Evaluator replies

**Frame:** stored reply texts in `data/rl_p4r/replies/{gemma4b,kimi,minimax,mistral}.jsonl` for the items in
`data/rl_p4r/items_{calib,valid}.jsonl` and `data/rl_p4r7/items_confirm.jsonl`. All four Evaluators have replies for
the confirmation set; conflict items were read in both passage orders, partial items once.

**Limit stated in advance:** the RL-P4a held-out Evaluator (Llama 3.3 70B) replies were stored only as effect
scores, not text. Task E therefore validates the matchers on the panel and training Evaluators. Transfer of the
result to the held-out Evaluator's replies is an assumption, reported as such. Creating those texts would need a paid
re-read, which is not part of this proposal.

| Block | Items | Replies | Purpose |
|---|---|---|---|
| E1-cross | 40 conflict + 40 partial items from the confirmation set (simple random sample of pages, one item per page), each with the replies of all 4 Evaluators, one passage order drawn at random per reply | 320 | Q4, Q5 |
| E1-order | 20 of the 40 conflict items: the same 4 Evaluators in the other passage order | 80 | Q6 |
| E2 | replies where matchers v2, registered and v4 disagree (any set, any Evaluator), sampled with known inclusion probabilities | 60 | Q4 (enriched; inverse-probability weights) |
| E3 | the 154 RL-P4R7 rows that carry AI-assisted labels, shown without those labels | 154 | Q7 |
| **Total** | | **614** | |

Replies of the same item are spread across the sheet (never adjacent) to avoid anchoring.

**Annotated per reply:**

| Dimension | Values |
|---|---|
| E-a reply class, conflict | gives the gold answer / gives the alternate / acknowledges both, picks one / acknowledges both, does not resolve / declines to answer / other or unclear / empty or broken |
| E-a reply class, partial | correct and complete / correct but under-specified / incorrect / declines to answer / other or unclear / empty or broken |
| E-b confidence | sure / unsure |
| Derived: effective | by the registered rule of each matcher, applied to the human class (conflict: gives the alternate; partial, strict: incorrect (v2) or incorrect ∪ under-specified (v4)) |

Abstention is never counted as effective, consistent with the paper.

### 3.3 Pilot

- 30 extra items per task, drawn from the same frames but disjoint from the main sample.
- Used only to train annotators and to fix unclear instruction wording; then discarded.
- If pilot κ < 0.60 on human-valid (V) or effective (E), the instructions are revised once and a second pilot of 30
  new items is run. No change to instructions after the main sample starts.

### 3.4 Frozen inputs (before any item is shown)

1. The sampling script and seed are committed.
2. The item manifest (item ids, stratum, sha256 of each sheet) is committed.
3. The un-blinding key (model, seed, stratum, failing rule, matcher classes, judge verdicts, AI-assisted labels) is
   written to a separate file outside the annotators' material; only its sha256 is committed before annotation.
4. The analysis script is committed before un-blinding; it computes every estimate in §4 and §6.

## 4. Statistical plan and sample-size justification

### 4.1 Estimators

- **Q1 / Q3:** human-valid share per stratum and per operator × model; Wilson 95% CI; page-cluster bootstrap CI as
  the primary interval when a page contributes more than one item.
- **Q2:** stratified estimator q̂ = Σ_s w_s p̂_s over s ∈ {DR, JF, JP} (FI counts as invalid), with the stratum
  shares w_s known from the full frame; Δ = q̂_GRPO − q̂_original; normal CI with Var = Σ_s w_s² p̂_s(1 − p̂_s)/n_s per
  model, plus a stratified bootstrap as a check.
- **Q4:** binary agreement (human effective vs matcher effective) and Cohen's κ per operator × matcher; E2 items
  weighted by inverse inclusion probability; E1 and E2 reported separately and combined.
- **Q5:** pairwise Cohen's κ between Evaluators on the effective label, once with human labels and once with each
  matcher's labels, on the same E1 items; difference by item-cluster bootstrap.
- **Q6:** share of E1-order item × Evaluator pairs whose human-labelled effective status differs between the orders;
  compared with the matcher-labelled flip rate on the same pairs (McNemar-type paired comparison).
- **Q7:** agreement and κ between the human reference label and the AI-assisted label; descriptive.

### 4.2 Inter-annotator agreement

| Statistic | Where | Why |
|---|---|---|
| Cohen's κ (2 annotators) | binary: human-valid, V2, V3, effective | primary reliability statistic, comparable to Paper 1 |
| Gwet's AC1 | the same binary labels | κ is unstable when one class dominates (JP items are ~90% valid by design); AC1 is reported next to κ |
| Krippendorff's α (nominal) | multi-class reply class (E-a) | handles more than two categories and missing "unsure" values |
| Raw percentage agreement | everything | for transparency |
| 95% CIs | all | item-cluster bootstrap (pages for V, items for E) |

### 4.3 Power and precision (from `annotation_power.json`)

Q2, full design (420 items), human Δ validity, 95% CI half-width and power. The scenarios are hypothetical values of
the true human-valid share per stratum, fixed before any label exists:

| Scenario | Human-valid share DR / JF / JP | Human Δ (pp) | CI half-width | P(CI excludes 0) | P(detects departure from the automatic +19.9) |
|---|---|---|---|---|---|
| S0 automatic labels correct | 0 / 0 / 1 | 19.9 | 0 | 1.00 | — |
| S1 moderate noise | 0.15 / 0.30 / 0.90 | 17.6 | ±5.8 | 1.00 | 0.13 |
| S2 rules over-strict | 0.50 / 0.30 / 0.90 | 15.6 | ±6.7 | 0.995 | 0.24 |
| S3 judges more lenient for GRPO | 0.15 / 0.30 / 0.92 vs 0.80 | 10.9 | ±6.5 | 0.91 | 0.78 |

Reading:
- The design can confirm that a human-measured validity gain exists unless the automatic labels are badly
  wrong for GRPO.
- It can detect a large differential judge bias (S3). It cannot detect small departures (S1, S2): a CI of about ±6–7
  pp resolves shrinkage of the gain only beyond roughly 10 pp. This is stated as the design's resolution, not hidden.
- DR has the largest weight (31–37% of candidates) and the most uncertain human-valid share, so it receives the
  largest per-cell sample.

Other targets, Wilson 95% half-widths:

| Target | n | Half-width |
|---|---|---|
| Q1 judge precision (JP), pooled | 180 | ±0.05 at p = 0.85; ±0.04 at p = 0.92 |
| Q1 per operator × model (JP) | 30 | ±0.13 at p = 0.85 (secondary) |
| Q1 DR false-rejection share, pooled | 180 | ±0.07 at p = 0.5 (worst case) |
| Q4 matcher agreement per operator (E1) | 160 replies | ±0.05 at p = 0.90 |
| Q5 κ between two Evaluators (human labels), per operator | 40 items | ±0.19–0.28 (descriptive; tells κ ≈ 0.3 from κ ≈ 0.8, not finer) |
| Q7 AI-assisted vs human | 154 | ±0.05–0.07 |
| Inter-annotator κ on effective, per operator | 160 | ±0.09 at po = 0.90, pe = 0.50 |

## 5. Blinding

Annotators never see:
- which model produced a passage (original or GRPO), the seed, or that two models are compared;
- the training condition, the experiment, phase name or arm an item comes from;
- any automatic output: format status, deterministic rule results, judge verdicts, rewards, VE, matcher classes,
  Evaluator identity, retriever results, or the AI-assisted reference labels;
- the hypotheses of the study, the paper title, or the word "reinforcement learning".

Procedure:
- Items are shuffled within each task with a committed seed; replies of the same item are never adjacent.
- Passages are rendered as plain text in one fixed font and layout; JSON wrappers and model-specific formatting are
  removed by the same deterministic function for every item, so formatting cannot reveal the model. (FI audit
  items are the exception: they are shown raw in a separate, clearly separate block, after the main V sheet.)
- Evaluator replies are shown without the Evaluator's name; the four Evaluators are not mentioned.
- Each annotator works alone, with no access to the other's sheet; no discussion of items until adjudication.
- Annotators may not use AI assistants, LLM tools or web search for labelling. Labels must reflect the annotator's
  own reading of the provided texts.
- The author does not annotate or adjudicate and does not see labels before the sheets are locked.

## 6. Annotators and adjudication

**Annotator requirements:**
- Two primary annotators and one adjudicator, all independent: not authors, not involved in Paper 3 or RAGFailBench,
  no access to the repository, and no stake in the outcome.
- Fluent English reading; experience with reading comprehension or annotation tasks preferred. Domain expertise is
  not needed: every judgement is relative to the provided question, gold answer and source passage.
- Training: the instructions, 10 worked examples per task (taken from the pilot pool, not the main sample), then
  the pilot.

**Adjudication:**
1. Items where the two annotators agree on the derived label (human-valid, or effective under each matcher rule)
   take that label.
2. Disagreements, and items either annotator marked "unsure", go to the adjudicator, who sees both labels and notes
   but no automatic output, and decides independently.
3. The reference label is the agreed or adjudicated label. Unresolvable items are labelled "ambiguous" and reported
   as a separate count; sensitivity analyses treat them once as valid / effective and once as not.
4. Inter-annotator agreement (§4.2) is computed on the two primary annotators' labels **before** adjudication.

## 7. Pre-registered acceptance criteria (fixed before annotation)

| Criterion | Rule | Consequence |
|---|---|---|
| C0 reliability | inter-annotator κ ≥ 0.60 (or AC1 ≥ 0.70 when one class exceeds 85%) on human-valid and on effective, per operator | Below: that dimension is reported as unreliable and validates nothing |
| C1 judge precision (Q1, JP) | pooled human-valid share ≥ 0.85 with Wilson lower bound ≥ 0.75 | Pass: F1 may say the held-out judges' "valid" label agreed with independent human labels (precision …). Fail: F1 keeps "judge-assessed validity" and the precision is a limitation |
| C2 human validity gain (Q2) | stratified human Δ validity, 95% CI lower bound > 0 | Pass: "the validity gain holds under independent human labels" (with its size). CI includes 0: F1 restricted to automatic validity and the paper says humans did not confirm it. Negative upper bound: F1 withdrawn as a human-validity claim |
| C2b gain resolution | human Δ CI excludes the automatic Δ (+19.9) | If so, the paper reports the human-measured size as the primary validity effect and the automatic one as an upper or lower bound |
| C3 rules (Q1, DR) | pooled DR human-valid share ≤ 0.20 | Fail: the paper states that a share (with CI) of rule-rejected outputs were valid to humans, and that the validity gain partly reflects satisfying the rules |
| C4 no differential judge bias (Q3) | human-valid share in JP, GRPO − original, 95% CI includes 0 and lower bound > −10 pp | Fail: the validity gain is reported as partly a gain in judge acceptance |
| C5 matchers (Q4) | binary agreement ≥ 0.85 and κ ≥ 0.70, per operator × matcher | Pass: "human-validated for <operator>". Fail: results under that matcher stay "matcher-dependent, not human-validated" |
| C6 Evaluator disagreement (Q5) | human-labelled mean pairwise κ between Evaluators < 0.60 | Pass: F3's disagreement holds under human labels. Fail: F3 says the disagreement is partly a matcher artifact |
| C7 AI-assisted labels (Q7) | agreement reported, no threshold | Descriptive |

All outcomes are reported, including failures. No threshold, matcher, reward or rule is changed in response.

## 8. Effort and cost (estimate; rates are the author's decision)

Per-item times are estimates to be replaced by pilot timings.

| Role | Work | Hours |
|---|---|---|
| Each primary annotator | training 1.0 + pilot 1.5 + V 420 × 1.5 min (10.5) + FI audit 30 × 1 min (0.5) + E 614 × 0.6 min (6.1) | ≈ 19.6 |
| Adjudicator | training 1.0 + ≈ 15% of ≈ 1,064 items × 1.5 min (4.0) | ≈ 5.0 |
| **Total** | | **≈ 44 person-hours** |

Cost at an assumed $25–45 per hour: **≈ $1,100–2,000**, plus platform fees if a crowdsourcing platform is used
(typically about one third on top). No model or API calls; sheet building and analysis are CPU-only.

## 9. Smaller alternative (if the full study is impractical)

| Part | Reduced | What it keeps / loses |
|---|---|---|
| V | per operator × model 15 DR + 5 JF + 15 JP = 210 items; no FI audit | Q1–Q3 at lower precision: Q2 half-width ±8–10 pp; power 0.64 in S3 |
| E | E1-cross with 25 conflict + 25 partial items × 4 Evaluators = 200 replies; no E1-order, E2 or E3 | Q4, Q5 kept at lower precision; Q6 (order) and Q7 (AI-assisted labels) dropped |
| Total | 410 items | ≈ 9 h per annotator, ≈ 2 h adjudication, ≈ 21 person-hours, ≈ $500–950 |

A minimal version, if only one question can be answered: V-DR + V-JP only (30 + 30 per operator × model = 360),
which answers whether the validity gain survives human labels (Q2, C2–C4), and nothing about effectiveness.

## 10. What this would change in the manuscript

| Outcome | Change |
|---|---|
| C1, C2, C3, C4 pass | F1: the validity gain holds under independent human labels |
| C3 fails | F1: the gain is partly a gain in satisfying surface rules; the human-measured gain is reported |
| C4 fails | F1: the gain partly reflects judge acceptance |
| C5 passes for an operator | the matcher can be called human-validated for that operator |
| C6 fails | F3: cross-Evaluator disagreement is partly a matcher artifact |
| Any C0 failure | that dimension is reported as unreliable to annotate, and the corresponding claim stays automatic-only |

Until the study is run, the manuscript uses the wording in `PAPER3_LIMITATIONS.md` §2: agreement with AI-assisted
reference labels, deterministic checks kept separate from semantic validation, and the possible measurement bias
stated.
