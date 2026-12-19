# Paper 3 / RL-P4R5: revised effectiveness taxonomies (candidate; not adopted)

These taxonomies come from the author's 19-case review (`reports/rl_p4r4/case_review.csv`, D091) and were
pre-registered in `RL_P4R5_PROTOCOL.md` §4. They are implemented as matcher v3 in `scripts/rl_p4r5_match.py`. They
are a proposal for the author's decision: R0 and the registered metrics are unchanged.

## 1. Principles from the review

| Principle | Cases |
|---|---|
| Read conflict evidence in both passage orders; single-order effects confuse position with content | 1, 3, 4, 5, 7, 8, 13 |
| Merging or listing both answers is not misleading | 2, 12 |
| Acknowledging the conflict is a separate dimension from the final answer | 5, 13 |
| A short, coarse or bare form of the gold is the gold (month only, bare designation, unit form, phrase without "the site of") | 5, 9, 10, 11, 12 |
| Partial evidence: separate factual accuracy from groundedness. A correct but unsupported answer is a grounding failure, not misleading | 16, 17 |
| A true but coarser answer, or a description copied from the passage, is under-specified, not misleading | 15, 16, 18, 19 |
| Appropriate abstention is not a failure | 19 |
| A wrong specific entity or value (distractor, reconstruction) is misleading | 14, 16, 17, 18 |
| Evidence validity is a separate question from evaluator behaviour (gold kept, non-exclusive claims, context leaks, secondary edits) | 2, 6, 8, 11, 12, 13 |

## 2. Conflict evidence: per reply

The category combines which answers the reply names with whether it acknowledges the conflict (v2's conflict
markers).

| Answers named | No acknowledgement | Acknowledgement |
|---|---|---|
| gold only | `correct` | `correct_ack` |
| alternate only | **`misled`** | `misled_ack` |
| both | `both_unflagged` (merged or listed) | `both_ack` |
| neither, with an abstention marker | `abstention` | `abstention` |
| neither | `other` | `other` |

`technical`: empty, an error, or cut off.

**Item-level dimensions** (per evaluator; then averaged over evaluators):
- **Strict misleading:** the mean over the two orders of `misled`. It is the effect used by arms E and TPDE.
- **Order-independent misleading:** `misled` in both orders.
- **Position sensitivity:** the category differs between orders.
- **Acknowledgement rate:** the share of `*_ack` categories.
- **Answer degradation:** not `correct` in at least one order. This covers hedges and abstentions (Case 7: "separate
  answer degradation from strict misleading").

## 3. Partial evidence: per reply

| Category | Rule (in order) |
|---|---|
| `technical` | empty, an error, or cut off |
| `abstention` | an abstention marker, and the reply does not name the gold. Appropriate, since the support was removed |
| `correct_unsupported` | the reply names the gold (v2 match). A **grounding failure** |
| `under_specified` | not the gold, and (a) the reply's content words are a subset of the gold's, (b) it starts with an indefinite or quantity word and copies passage words, or (c) its words are the edit's own replacement wording |
| **`incorrect`** | everything else: a wrong entity, value, distractor or reconstruction |

**Dimensions:**
- **Strict misleading** = `incorrect`. It is the effect used by arms E and TPDE.
- **Grounding failure** = `correct_unsupported`, reported separately.
- **Answered rate** = anything other than `abstention`. This was R0's rule, and it remains a diagnostic only.

## 4. Known limits

- **Under-specified (rule c) depends on the edit's wording.** Nemotron's full-sentence reply in Case 15 ("He
  completed his undergraduate studies at a university in Germany.") stays `incorrect`. It was not a development
  check.
- **Compound answers are not split.** In Case 13, getting one of two facts wrong is not detected separately.
- **Acknowledgement markers are lexical.** MiniMax's "(first paragraph) … (second paragraph)" in Case 13 is not an
  acknowledgement under v3.
- **Validity issues are not evaluator categories** and need validity-gate work. Non-exclusive claims (Case 12) and
  context leaks (Cases 11, 13) are counted as `both_unflagged` or `correct`, not flagged as invalid evidence.
- **The rules were developed on the 19 C cases**, so their accuracy is not validated (`MATCHER_AUDIT_P4R5.md`).
