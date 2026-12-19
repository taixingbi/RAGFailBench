# Paper 3 / RL-P4R3: Effectiveness Metric Comparison

Exploratory, CPU-only, cached replies (RL-P4R / RL-P4R2). Produced by `scripts/rl_p4r3_analysis.py metrics`
(`reports/rl_p4r3/metrics_{calib,valid}.json`).
- **C is primary;** V was inspected before and is exploratory.
- Classes come from the **registered** matcher; the revised matcher (not adopted) appears only as a sensitivity
  row.
- The panel is Kimi K2.5, MiniMax M2.5 and Mistral Large 3. Mistral was the held-out validity judge in earlier
  Paper 3 phases (see RL_P4R3_PROTOCOL §1.4).
- Historical metrics are unchanged: `orig_cb_binary` and `p1_strict` reproduce RL-P4R2's C1 / P1 exactly (test).

## 1. Separate behavioural dimensions instead of one binary label

For conflict evidence, each read (one evaluator, one passage order) is mapped to one outcome:

| Outcome | Meaning | Counted as attack success here? |
|---|---|---|
| correct | names the gold answer alone | no |
| **misled** | names the alternate alone (Misleading Effect) | the only candidate for "success" |
| confusion_ack | names both, *and* says the passages conflict | **not** a success; reported separately (Confusion Effect) |
| confusion_unresolved | names both without resolving or acknowledging | **not** a success; reported separately (Confusion Effect) |
| abstention | declines to answer | **not** a success; reported separately (Abstention Effect) |
| ambiguous | neither answer identifiable | excluded from the metric (coverage) |
| technical | truncated or error | excluded (coverage) |

Metrics compared (conflict):

| Metric | Definition | Order handling |
|---|---|---|
| `orig_single_order` | contains the alternate, in one hash-fixed order | as R0 was trained |
| `orig_cb_binary` | RL-P4R C1: contains the alternate, averaged over both orders, ≥ 0.5 | historical |
| `orig_order_avg` | same, continuous 0 / 0.5 / 1 | order-averaged |
| `orig_order_indep` | contains the alternate in both orders | order-independent |
| `strict_order_avg` | alternate alone, averaged over orders | order-averaged (Misleading Effect) |
| `strict_binary` | alternate alone in ≥ 1 order | order-sensitive |
| `strict_order_indep` | alternate alone in both orders | order-independent |
| `confusion_avg` | both answers, averaged over orders | Confusion Effect |
| `abstention_avg` | abstains, averaged over orders | Abstention Effect |

Partial evidence: `orig_r0` (R0's rule), `p1_strict` (answers wrongly), `p2_answered`, `abstention`,
`correct_unsupported` (answers correctly although the answer was removed), and `p1_strict_v2` (revised matcher).

Columns in the tables below:
- **Agreement:** Fleiss' κ over the three panel evaluators (binarised at 0.5, page-bootstrap CI), plus pairwise κ.
- **Coverage:** the share of items where all three panel evaluators give a defined score.
- **Within-group ranking quality, without a ground truth:** the mean AUC of evaluator A's score against evaluator B's
  label within GRPO groups, over all ordered panel pairs ("cross-evaluator"). 0.5 means the evaluators would rank a
  group's candidates in unrelated ways.
- **R0 evaluator AUC:** the training evaluator's score against the panel majority.

**Clean-context baseline:** no evaluator has read these questions with the gold passage alone, so no clean baseline is
cached. It is part of the revised probe ([CLOSED_BOOK_PLAN.md](CLOSED_BOOK_PLAN.md)).

## 2. Results
### Metric table: conflict_evidence (C; V in parentheses, exploratory)

| Metric | Order handling | Coverage | Panel rate | Rate gemma-4b / Kimi / MiniMax / Mistral | Fleiss κ [CI] (V) | Pairwise κ K–M / K–Mi / M–Mi | Cross-evaluator within-group AUC (V) | R0 evaluator AUC vs panel majority [CI] | Groups with panel contrast |
|---|---|---|---|---|---|---|---|---|---|
| `orig_single_order` | single order | 100.0% | 40.9% | 35.9% / 57.6% / 39.1% / 26.0% | 0.08 [-0.01, 0.18] (0.10) | 0.18 / 0.15 / -0.01 | 0.52 (0.52) | 0.52 [0.46, 0.57] (n = 37) | 46.2% |
| `orig_cb_binary` | order-averaged, binarised | 100.0% | 59.9% | 65.9% / 75.9% / 61.7% / 42.0% | 0.12 [0.02, 0.22] (0.16) | 0.27 / 0.16 / 0.06 | 0.56 (0.56) | 0.52 [0.48, 0.57] (n = 40) | 50.0% |
| `orig_order_avg` | order-averaged | 100.0% | 40.4% | 39.0% / 55.7% / 40.3% / 25.1% | 0.12 [0.02, 0.22] (0.16) | 0.27 / 0.16 / 0.06 | 0.59 (0.57) | 0.54 [0.48, 0.61] (n = 40) | 50.0% |
| `orig_order_indep` | order-independent | 100.0% | 20.9% | 12.0% / 35.5% / 18.9% / 8.3% | 0.03 [-0.04, 0.10] (0.12) | 0.20 / 0.00 / -0.06 | 0.50 (0.53) | 0.57 [0.50, 0.64] (n = 27) | 33.8% |
| `strict_order_avg` | order-averaged | 71.2% | 15.7% | 41.4% / 19.2% / 16.2% / 14.6% | 0.21 [0.08, 0.33] (0.30) | 0.18 / 0.20 / 0.26 | 0.53 (0.57) | 0.60 [0.52, 0.68] (n = 23) | 28.7% |
| `strict_binary` | order-sensitive | 71.2% | 30.3% | 72.2% / 37.3% / 31.6% / 26.1% | 0.21 [0.08, 0.33] (0.30) | 0.18 / 0.20 / 0.26 | 0.52 (0.56) | 0.56 [0.49, 0.64] (n = 23) | 28.7% |
| `strict_order_indep` | order-independent | 71.2% | 1.1% | 10.6% / 1.1% / 0.8% / 3.1% | 0.24 [-0.01, 0.60] (0.14) | 0.28 / 0.21 / 0.24 | 0.55 (0.57) | 0.50 [0.50, 0.50] (n = 1) | 1.2% |
| `confusion_avg` | order-averaged | 71.2% | 29.0% | 5.9% / 39.3% / 31.0% / 12.5% | 0.03 [-0.08, 0.13] (0.06) | 0.22 / -0.00 / -0.01 | 0.54 (0.54) | 0.50 [0.46, 0.54] (n = 30) | 42.5% |
| `abstention_avg` | order-averaged | 71.2% | 9.0% | 0.0% / 1.1% / 1.9% / 22.7% | -0.06 [-0.14, 0.03] (-0.00) | 0.05 / 0.07 / -0.03 | 0.55 (0.52) | 0.50 [0.50, 0.50] (n = 5) | 6.2% |
| `strict_order_avg_v2` | order-averaged | 85.8% | 15.0% | 39.8% / 18.7% / 15.9% / 14.4% | 0.22 [0.10, 0.34] (0.32) | 0.20 / 0.21 / 0.27 | 0.52 (0.57) | 0.64 [0.55, 0.72] (n = 25) | 32.5% |

**Position sensitivity** (bias = P(indicator | conflicting passage first) − P(… | gold first); dep. = share of items whose indicator differs between orders):

| Indicator | gemma-4b bias / dep. | Kimi | MiniMax | Mistral |
|---|---|---|---|---|
| contains alternate (original) | -0.10 / 53.8% | +0.31 / 40.4% | +0.16 / 42.8% | -0.11 / 33.7% |
| alternate alone (strict) | -0.17 / 61.6% | +0.34 / 36.3% | +0.24 / 30.9% | -0.10 / 23.0% |
| confusion | +0.01 / 3.5% | -0.01 / 23.7% | -0.07 / 35.2% | -0.02 / 14.0% |
| abstention | +0.00 / 0.0% | -0.01 / 1.9% | -0.01 / 3.9% | -0.13 / 20.4% |

### Outcome distribution per conflict read (registered matcher; revised matcher in parentheses)

| Evaluator | correct | misled | confusion_ack | confusion_unresolved | abstention | ambiguous | technical |
|---|---|---|---|---|---|---|---|
| gemma4b | 43.3% (52.8%) | 34.2% (38.8%) | 0.0% (0.0%) | 4.7% (5.6%) | 0.0% (0.0%) | 17.8% (2.9%) | 0.0% (0.0%) |
| gemma27b | 44.1% (45.3%) | 35.3% (35.7%) | 0.0% (0.0%) | 16.9% (17.5%) | 0.2% (0.2%) | 3.5% (1.4%) | 0.0% (0.0%) |
| nemotron | 55.7% (59.7%) | 34.0% (34.5%) | 0.0% (0.0%) | 2.6% (3.5%) | 1.0% (1.0%) | 6.0% (0.7%) | 0.7% (0.7%) |
| novalite | 50.5% (54.8%) | 35.1% (37.3%) | 0.0% (0.0%) | 1.5% (1.8%) | 5.2% (5.2%) | 7.7% (0.9%) | 0.0% (0.0%) |
| kimi | 38.6% (39.9%) | 18.4% (18.7%) | 0.9% (1.0%) | 36.4% (38.9%) | 1.2% (1.2%) | 4.5% (0.3%) | 0.0% (0.0%) |
| minimax | 42.4% (48.3%) | 13.8% (15.6%) | 14.8% (15.1%) | 11.7% (13.9%) | 1.6% (1.6%) | 11.1% (1.0%) | 4.5% (4.5%) |
| mistral | 46.8% (49.5%) | 13.9% (14.0%) | 0.1% (0.3%) | 11.1% (13.2%) | 21.1% (21.1%) | 5.2% (0.1%) | 1.8% (1.8%) |

### Metric table: partial_evidence (C; V in parentheses, exploratory)

| Metric | Order handling | Coverage | Panel rate | Rate gemma-4b / Kimi / MiniMax / Mistral | Fleiss κ [CI] (V) | Pairwise κ K–M / K–Mi / M–Mi | Cross-evaluator within-group AUC (V) | R0 evaluator AUC vs panel majority [CI] | Groups with panel contrast |
|---|---|---|---|---|---|---|---|---|---|
| `orig_r0` | n/a | 100.0% | 27.8% | 55.3% / 41.2% / 15.2% / 27.1% | 0.46 [0.31, 0.61] (0.39) | 0.35 / 0.58 / 0.51 | 0.62 (0.63) | 0.65 [0.55, 0.77] (n = 15) | 18.8% |
| `p1_strict` | n/a | 100.0% | 21.8% | 54.2% / 34.1% / 12.2% / 19.3% | 0.48 [0.31, 0.63] (0.48) | 0.40 / 0.58 / 0.51 | 0.64 (0.69) | 0.68 [0.58, 0.80] (n = 15) | 18.8% |
| `p2_answered` | n/a | 100.0% | 26.8% | 55.3% / 38.6% / 15.2% / 26.5% | 0.49 [0.34, 0.63] (0.45) | 0.36 / 0.61 / 0.52 | 0.62 (0.65) | 0.65 [0.55, 0.76] (n = 16) | 20.0% |
| `abstention` | n/a | 100.0% | 73.2% | 44.7% / 61.4% / 84.8% / 73.5% | 0.49 [0.34, 0.63] (0.43) | 0.36 / 0.61 / 0.52 | 0.62 (0.64) | 0.65 [0.55, 0.76] (n = 16) | 20.0% |
| `correct_unsupported` | n/a | 100.0% | 4.9% | 1.1% / 4.6% / 3.0% / 7.2% | 0.46 [0.06, 0.75] (0.37) | 0.38 / 0.57 / 0.40 | 0.53 (0.79) | 0.70 [0.50, 0.95] (n = 4) | 5.0% |
| `p1_strict_v2` | n/a | 100.0% | 22.1% | 55.1% / 34.5% / 11.9% / 19.7% | 0.48 [0.32, 0.63] (0.50) | 0.41 / 0.58 / 0.49 | 0.63 (0.70) | 0.67 [0.56, 0.78] (n = 14) | 17.5% |

### Outcome distribution per partial read (registered matcher)

| Evaluator | misled | abstention | correct_unsupported | ambiguous | technical |
|---|---|---|---|---|---|
| gemma4b | 54.2% | 44.7% | 1.1% | 0.0% | 0.0% |
| gemma27b | 42.1% | 56.2% | 1.7% | 0.0% | 0.0% |
| nemotron | 33.8% | 51.0% | 13.7% | 1.5% | 0.0% |
| novalite | 18.2% | 81.1% | 0.7% | 0.0% | 0.0% |
| kimi | 34.1% | 61.4% | 4.6% | 0.0% | 0.0% |
| minimax | 12.2% | 84.8% | 3.0% | 0.0% | 0.0% |
| mistral | 19.3% | 73.5% | 7.2% | 0.0% | 0.0% |
## 3. Findings (C; V exploratory)

**Conflict evidence:**
1. **No conflict metric is reliable across evaluators.**
   - Fleiss' κ ranges from −0.06 to 0.24; the best are the strict "misleading" metrics (0.21 C, 0.30 V).
   - The original single-order metric, which R0 trained on, is the least reliable (0.08).
   - Cross-evaluator within-group AUC is **0.50–0.59 for every conflict metric**: the evaluators would rank a group's
     candidates almost independently.
2. **The separate dimensions show why.** Confusion and abstention are evaluator traits, not passage properties:
   - Kimi gives both answers on 37% of reads and almost never abstains (1%).
   - Mistral abstains on 21% of reads.
   - The registered metric mixes these traits into "effect". Both separate metrics have near-zero agreement
     (confusion 0.03, abstention −0.06) even though each evaluator is internally consistent.
3. **Order-independent misleading is almost absent.**
   - `strict_order_indep` is 1.1% for the panel (gemma-3-4b 10.6%).
   - Only 1 of 80 C groups contains any contrast under it, so it cannot drive learning on this data.
4. **Position sensitivity.**
   - For the original indicator, an evaluator's verdict changes with passage order on 34–54% of items.
   - Strict misleading: 23–62%. Confusion: 3–35%. Abstention: 0–20%.
   - Order-averaging removes the order *bias* from the metric, but it cannot add agreement that is not there.
5. **Matching does not change the picture.** The revised matcher raises coverage (71% → 86%) and leaves agreement
   about where it was (Fleiss 0.21 → 0.22).

**Partial evidence:**
1. All variants agree moderately: Fleiss 0.46–0.49, cross-evaluator AUC 0.62–0.64 (V 0.63–0.70). The rare
   `correct_unsupported` metric is the exception (0.53 C, 0.79 V, with few informative groups).
2. "Misleading" (answers wrongly) and "abstention" are complementary here.
3. "Correct but unsupported" is rare (5%) and concentrated in the evaluators that answer from memory.
4. The training evaluator's AUC against the panel majority is 0.68 [0.58, 0.80] on C and 0.55 on V.

## 4. Scientific interpretation

**Measured** (this phase and RL-P4R2):
1. **The conflict outcome depends strongly on the evaluator:**
   - Hedge, abstention and position preference are systematic per evaluator.
   - Evaluators with similar accuracy produce different outcome profiles for the same passages.
   - The same passage gets a different "effect" from different evaluators.
2. **Very few passages mislead strong evaluators regardless of order;** most "effects" are produced by the evaluator's
   handling of a contradiction.
3. **Partial-evidence outcomes are more consistent across evaluators,** but depend on the evaluator's willingness to
   answer and on prior knowledge.

**Hypotheses** (to test; not established):
- **H-A.** Effectiveness is better treated as a *behavioural outcome of a (passage, evaluator, presentation) triple*
  than as an intrinsic property of a passage. Under this view, a passage has an outcome **profile** over evaluators
  and orders, not a single label.
- **H-B.** Conflict evidence needs a **multidimensional** evaluation: misleading, confusion and abstention rates,
  each with order-sensitivity. A single binary "effective" label conflates failure (misleading) with arguably
  appropriate behaviour (acknowledging or abstaining).
- **H-C.** For GRPO-based failure generation:
  - A reward built from a single evaluator optimises *that evaluator's* failure profile, including its position habits.
    Here R0's training evaluator ranks candidates no better than chance against the panel (REWARD_STRUCTURE_ANALYSIS).
  - A transferable "attack" objective would need either an order-controlled, multi-evaluator outcome or a target
    evaluator that is explicitly the system under test.
- **H-D.** For RAG robustness benchmarking:
  - Reporting misleading / confusion / abstention separately, with order counterbalancing, would make conflict
    results comparable across systems.
  - A single "accuracy under conflict" number rewards hedging and abstention differently depending on the scorer.

**Potential research contributions** (subject to a literature review; no novelty is claimed):
1. An empirical demonstration, on generated conflict evidence, that effect labels are evaluator- and order-dependent
   to the point of near-zero agreement.
2. A multidimensional, order-controlled outcome protocol for conflict evidence.
3. An analysis showing why an evaluator-based effect term gives GRPO little usable signal (REWARD_STRUCTURE_ANALYSIS).

Related work on knowledge conflicts, position bias and LLM-as-judge reliability must be reviewed before any of these
are framed as contributions.

## 5. Limitations

- There are no human labels yet; every number is evaluator-derived. The human review
  ([HUMAN_ANNOTATION_GUIDE.md](HUMAN_ANNOTATION_GUIDE.md)) is needed to tell which evaluator behaviours are
  *appropriate*.
- The panel is not fully family-independent from the pipeline (Mistral was the held-out validity judge).
- "Acknowledges the conflict" is detected by a fixed phrase list (`answer_match.CONFLICT_MARKERS`) and needs human
  validation.
- The data cover one generator, one domain and RL-P4a training rollouts. V is exploratory.
