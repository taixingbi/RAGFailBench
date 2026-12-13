# Paper 3 / RL-P4R6: blind human validation of matcher v3 (protocol, frozen before annotation)

**Status:** frozen 2026-12-13, before any human annotation. Approved by the author as Step 1 after RL-P4R5 (D094).
CPU only, cached C data only, $0.

**Constraints:**
- No Bedrock call, no GPU, no training.
- Neither the registered matcher nor R0 is changed, and matcher v3 is not adopted.
- The untouched confirmation set and the sealed test sets are not read. V is not used.
- Matcher v3 (`scripts/rl_p4r5_match.py`) is frozen. Section 6 explains how this is enforced.

## 1. Question

How well do matcher v2 (`training/answer_match.py`) and matcher v3 reproduce a human's reading of reader replies, on
replies that neither matcher was developed on? v3 was developed on the 19 reviewed cases (52 in-sample checks), so
those cases and their GRPO groups are excluded.

## 2. Frame

- **Source:** C items (`data/rl_p4r/items_calib.jsonl`) and the cached replies of the 7 readers used in RL-P4R5
  (gemma-3-4b, gemma-3-27b, Nemotron, Nova Lite, Kimi K2.5, MiniMax M2.5, Mistral Large 3). Conflict items were
  read in both passage orders.
- **Exclusions:**
  - every item in the 19 reviewed cases' GRPO groups;
  - replies that are technical under either matcher (empty, an error, cut off).
- **Unit:** one reply, that is, one item × reader × passage order.

| Operator | Replies | GRPO groups | v2 ≠ v3 on the strict indicator | v2 ≠ v3 on the coarse label |
|---|---|---|---|---|
| Conflict | 5,786 | 67 | 8 | 13 (5 items, 3 groups) |
| Partial | 2,961 | 74 | 293 | 0 |

**Consequence for the design.** Outside the reviewed cases, v2 and v3 almost never disagree on conflict replies.
A conflict disagreement stratum can therefore hold at most 5 examples. The remaining enriched conflict slots go to a
**v3-split stratum**: replies that v2 lumps together as `both_or_conflict` and that v3 splits into
`both_unflagged`, `both_ack` or `correct_ack`. That split is v3's main new conflict distinction. It can only be
checked against the full v3 taxonomy, because v2 cannot express it.

## 3. Sampling (seed 20261213; `scripts/rl_p4r6_blind.py`)

80 replies: 40 conflict and 40 partial.

| Operator | Stratum | n | Rule |
|---|---|---|---|
| Conflict | `random` | 24 | Groups are drawn without replacement within answer types: proportional allocation, at least 2 per type. Then one item, reader and reply are drawn uniformly. Passage order is 12 / 12, assigned at random |
| Conflict | `disagreement` | ≤ 16 | Every reply where v2 and v3 differ on the coarse label or the strict indicator. At most one per item, cycling over answer types, and items already in `random` are skipped |
| Conflict | `v3_split` | rest of 16 | v2 = `both_or_conflict`. In order: `correct_ack` up to 1, `both_ack` up to 5, then `both_unflagged`. One per group, cycling over answer types, and groups already used are skipped |
| Partial | `random` | 24 | As for conflict (partial has no order) |
| Partial | `disagreement` | 16 | v2 and v3 differ on the strict indicator. One per group, cycling over answer types, and groups already used are skipped |

- **Answer type** is a heuristic on the gold answer, used for coverage only. Its classes are date, number, entity,
  descriptive and compound. Every item of a GRPO group has the same question, so answer type is a group property.
- **Resulting sample:**
  - Conflict: random 24, disagreement 4, v3-split 12. One of the 5 disagreement items had already been drawn in
    `random`.
  - Partial: random 24, disagreement 16.
  - Every answer type appears at least 3 times per operator. The 80 replies come from 78 GRPO groups.
- **Shuffling:** rows are shuffled with the seed and then numbered MV01–MV80. Neither the ID nor the row position
  carries the stratum.
- **Before freezing:** two dry runs of the sampler were made. They showed only stratum, answer-type, reader and
  matcher-class counts; no reply text was read and no human label existed. The first dry run gave 0 compound
  answers among conflict replies and 1 among partial ones. Two changes followed, both before the frame was frozen:
  - the random stratum was stratified by answer type;
  - the compound rule was fixed ("X and Y" with names or short parts).

  The seed was not changed.

## 4. Blinding and the sheet

- **`reports/rl_p4r6/annotation_sheet.csv`** (for the reviewer) has these columns: annotation ID, evidence type,
  question, gold answer, alternate answer (conflict only; this is the generated evidence's target), original
  evidence, generated evidence, passage order, the exact reader input (R0's system message and user prompt), the raw
  reply, a content check, and empty human fields. `annotation_view.md` holds the same content in readable form.
- **Hidden in `reports/rl_p4r6/sealed/sampling_key.json`:** reader, item and group IDs, stratum, answer type, and the
  registered, v2 and v3 labels. The reviewer does not open this file before the sheet is complete.
- **Residual cues:** the raw reply's formatting may hint at a reader (for example MiniMax's leading blank lines).
  Replies are shown raw, as requested.
- **Regeneration** keeps filled human fields, matched on annotation ID. It refuses to write if an annotated row would
  disappear or if its content check changed.

## 5. Evaluation (`scripts/rl_p4r6_eval.py`; frozen now, run only on a complete sheet)

**Human label:** `h_category`, in the revised taxonomy (`REVISED_EFFECTIVENESS_TAXONOMY.md` §2–3; guide
`MATCHER_V3_ANNOTATION_GUIDE.md`). Rows labelled `unclear` are excluded and counted, and they are reported for each
stratum. The dimension fields (names gold or alternate, acknowledgement, abstention, factual correctness,
groundedness, completeness) are recorded separately. Where they contradict the category, the row is listed as a
consistency flag. It is not corrected.

**Three levels:**

| Level | Labels | Matchers |
|---|---|---|
| L1 strict indicator (the quantity arms E / TPDE use) | conflict: `misled` vs not; partial: `incorrect` vs not (v2: `alternate` / `incorrect`) | v2 and v3 |
| L2 common coarse label | conflict: gold / alternate / both_or_ack / abstention / other; partial: gold_named / answer_not_gold / abstention | v2 and v3 |
| L3 full v3 taxonomy | 9 conflict and 5 partial categories | v3 only |

**Metrics, per operator × stratum** (strata are never pooled; the two random strata are also pooled for L1):
- accuracy with a Wilson 95% CI;
- macro-F1: the mean F1 over the classes present in the human labels or the predictions, with F1 = 0 where it is
  undefined;
- per-category precision and recall;
- the confusion matrix (human → prediction).

**Paired comparison (L1, L2):**
- v3 − v2 accuracy and macro-F1, each with a percentile 95% CI from a GRPO-group cluster bootstrap (2,000 reps,
  seed 2026);
- an exact two-sided McNemar test on accuracy.

**Pre-registered reading:**
- "v3 better" only if the accuracy-difference CI lies above 0;
- "v2 better" only if it lies below 0;
- otherwise "no detectable difference".
- On the enriched strata, the result is read as "which matcher is right when they disagree". It is not an estimate
  of overall accuracy.

**Further outputs:**
- **Sensitivity check (random strata):** accuracy with answer-type cells weighted by their share of frame groups.
- **Dimension agreement:** v3's acknowledgement flag against `h_acknowledges_conflict`, and v3's abstention class
  against `h_abstains`.

**What this can and cannot show:**
- n is small: 24 random replies per operator.
- On random conflict replies, v2 and v3 agree on 99.8% of the frame, so their paired difference is near 0 by
  construction. The random strata mainly give **absolute** accuracy.
- The comparative evidence comes from the partial disagreement stratum (v3 `under_specified` vs v2 `incorrect`) and
  from L3 on the v3-split stratum.
- No adoption threshold is set. Adopting v3 is the author's decision.

## 6. No tuning on this set

- The sealed key stores sha256 hashes of `scripts/rl_p4r5_match.py`, `training/answer_match.py` and
  `training/reader_effect.py`. The evaluation script refuses to run if any of them has changed, if a row's content
  check changed, or if the recomputed predictions differ from the frozen ones.
- If the labels prompt a change to v3, the changed matcher is a new version (v4). Its accuracy is measured only on
  new labels, from a fresh sample that excludes these 78 groups and the 19 case groups, or from the confirmation set
  once it is read. Results on this set are never reported as independent validation of a changed matcher.
