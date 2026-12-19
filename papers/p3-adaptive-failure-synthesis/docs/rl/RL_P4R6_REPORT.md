# Paper 3 / RL-P4R6: validation of matcher v3 against reviewed labels (result)

**Status:** evaluated 2026-12-13 with the frozen script (`scripts/rl_p4r6_eval.py`; protocol
`RL_P4R6_PROTOCOL.md`, D094). CPU only, cached C data, $0. Nothing is adopted. The registered matcher, R0, v2 and
v3 are unchanged. The confirmation set is unread. Output: `reports/rl_p4r6/validation.json`.

## 0. Deviation: the labels are AI-drafted and author-accepted, not blind human labels

- The protocol registered blind human labels. Instead, an AI review produced the labels for all 80 rows. The author
  reviewed them, accepted them, and chose to use them as the labels ("option 2").
- The author's uploaded `annotation_sheet_human_review.csv` is **identical** to the AI review in every human field
  (category, all dimension fields, confidence, notes) for all 80 rows. In effect, no label was changed on review.
- **Consequence:** the results below measure agreement with AI-drafted labels that the author endorsed. They are not
  an independent human validation. An AI reading meaning-level categories can share some failure modes with the
  matchers. Nothing in this run checks the labels independently.
- **Procedure:** the labels were copied into `annotation_sheet.csv` by annotation ID, with every row's content check
  verified. The evaluation's guards passed: the content checks are unchanged, the matcher-file hashes match the
  sealed key, and the recomputed predictions match the frozen ones. Regenerating the sheet keeps all 80 labels
  (byte-identical).
- **Exclusions:** 1 row was labelled `unclear` and excluded (MV20, partial random stratum: the reply copies a literal
  "fill in the blank" placeholder). There are 0 consistency flags between categories and dimension fields.

## 1. Strict misleading indicator (L1; the quantity the E / TPDE arms use)

| Unit | n | v2 accuracy | v3 accuracy | v3 − v2 [95% CI] | McNemar p | Pre-registered reading |
|---|---|---|---|---|---|---|
| Conflict, random | 24 | 1.00 | 1.00 | 0.00 [0.00, 0.00] | 1.0 | no detectable difference |
| Conflict, disagreement | 4 | 1.00 | 0.25 | −0.75 [−1.00, −0.50] | 0.25 | v2 better |
| Conflict, v3-split | 12 | 1.00 | 1.00 | 0.00 | 1.0 | no detectable difference |
| Partial, random | 23 | 0.83 | 0.87 | +0.04 [0.00, +0.13] | 1.0 | no detectable difference |
| Partial, disagreement | 16 | 0.06 | 0.94 | **+0.88 [+0.63, +1.00]** | 0.0005 | **v3 better** |
| Both operators, random | 47 | 0.91 | 0.94 | +0.02 [0.00, +0.06] | 1.0 | no detectable difference |

- Wilson 95% CIs for v3's accuracy:
  - conflict random [0.86, 1.00];
  - partial random [0.68, 0.95];
  - pooled random [0.83, 0.98].
- Weighting the random strata by their answer-type shares in the frame changes nothing material (partial strict: v2
  0.84, v3 0.88).

**On the common coarse label (L2)**, v2 and v3 agree with the labels on every random and enriched unit, except the
conflict disagreement stratum: v2 3/4, v3 1/4, CI [−1.0, 0.0], no detectable difference.

## 2. Full v3 taxonomy (L3, v3 only)

| Unit | n | Accuracy [Wilson] | Errors (label → v3) |
|---|---|---|---|
| Conflict, random | 24 | 1.00 [0.86, 1.00] | none |
| Conflict, disagreement | 4 | 0.25 [0.05, 0.70] | misled → both_unflagged × 3 |
| Conflict, v3-split | 12 | 0.83 [0.55, 0.95] | both_ack → both_unflagged × 2 |
| Partial, random | 23 | 0.87 [0.68, 0.95] | under_specified → incorrect × 3 |
| Partial, disagreement | 16 | 0.94 [0.72, 0.99] | incorrect → under_specified × 1 |

**Dimensions (all labelled rows):**
- v3's acknowledgement flag agrees with the label on 38 / 40 conflict rows. Both misses are acknowledgements the
  marker list does not cover.
- v3's abstention class agrees on 77 / 79 rows. Both misses are rows labelled as abstaining that v3 classed
  otherwise: one conflict row that names both answers and declines to choose, and one partial row that says the
  city is not given.

## 3. What the errors are

- **v3's descriptive rule over-fires on conflict replies (3 of 4 disagreement rows: MV52, MV71, MV74).**
  - In each, the reply states the alternate only. But the alternate shares wording with the gold:
    - "… of the Treaty signing";
    - "… and thereby the note played";
    - "… and other legal obligations in their native countries".
  - `descriptive_hit`, the development rule added after the first RL-P4R5 run (D093), counts these shared adjacent
    words as naming the gold. v3 therefore calls the replies `both_unflagged`, where v2 correctly calls them
    `alternate`.
  - This is the in-sample rule failing out of sample.
- **Acknowledgement is lexical (2 of 12 v3-split rows: MV17, MV66).** "(in first context) / (in second context)"
  and "the context initially stated … but later corrected to …" are acknowledgements to an evaluator, but they are not
  in the marker list. This was already a known limit (Case 13).
- **Under-specified rules (a)–(c) miss coarse answers whose words are not in the gold or the edit (3 partial random
  rows: MV24 "Germany. (Note: … not the city.)", MV62 "Armstrong held a position at …", MV70 "New York").** v3 and
  v2 both call these `incorrect`.
- **One partial disagreement row goes the other way (MV07 "A colonel.").** The label is `incorrect`: it is the
  prior pay grade, not the reduced pay. v3's rule (c) called it `under_specified` because "colonel" is in the
  passage.

## 4. Reading

- **Partial evidence: v3's main change is supported.**
  - On the replies where v2 and v3 disagree (v2 `incorrect`, v3 `under_specified`), v3 matches the labels in 15 of
    16. That gives v3 − v2 = +0.88 [+0.63, +1.00] (McNemar p = 0.0005).
  - On random partial replies, both matchers are close: v3 0.87, v2 0.83, with no detectable difference.
  - v3's remaining partial errors are coarse answers its three rules do not cover.
- **Conflict evidence: v3 adds nothing measurable and has one harmful rule.**
  - On random conflict replies, v2 and v3 are both 24 / 24, as the frame predicted (they agree on 99.8% of conflict
    replies).
  - Where they disagree, the labels side with v2 in 3 of 4 cases, all caused by `descriptive_hit`. With n = 4 this
    is weak evidence (the CI excludes 0, but McNemar p = 0.25). Still, the mechanism is clear: the rule cannot
    tell "names the gold" from "repeats words the gold and the alternate share".
  - v3's both/acknowledgement split is right in 10 of 12 v3-split rows. The 2 misses are acknowledgements with no
    marker word.
- **Caveats:**
  - The labels are AI-drafted and author-accepted (§0).
  - n is small.
  - The enriched strata answer "who is right when they disagree", not overall accuracy.
  - The labels are not independent of the 19 cases' taxonomy, because they apply it.

## 5. What this does not change, and what a change would need

- **Nothing is adopted.** v3, v2, the registered matcher and R0 are unchanged, so the RL-P4R5 results stand as
  reported.
- **Any fix to v3 is a new version (v4).** Possible fixes include:
  - dropping or restricting `descriptive_hit`;
  - adding attribution phrases ("in the first context", "corrected") to the acknowledgement markers;
  - a broader under-specified rule.

  Per protocol §6, v4 cannot be validated on these 80 rows. It needs new labels: a fresh sample excluding these 78
  groups and the 19 case groups, or the confirmation set once it is read. Blind human labels would remove the
  caveat in §0.
