# Paper 3 / RL-P4R5: offline reward ablation (protocol, pre-registered)

**Status:** pre-registered 2026-12-13, before any RL-P4R5 analysis was run. Approved by the author (D092). CPU
only, cached data only, $0.

**Constraints:**
- No Bedrock call, no GPU, no GRPO training.
- No new production reward is adopted, and no historical result is overwritten.
- G-P4R-1 stays FAIL. The RL-P4e budget stays protected.
- C is primary. V was inspected before and is exploratory. The fresh confirmation set and the sealed test sets are
  not read.
- Logged training effects (`components.effect`) are kept apart from recomputed effects. Every table says which one
  it uses.

## 1. Questions

1. Does removing the continuous judge confidence from `type_correctness` (T) make within-group rankings more
   faithful to the reference panel and less sensitive to duplicate candidates?
2. Does a preservation function that does not penalise minimal edits (P) change rankings, and does a target-aware
   variant catch the secondary edits seen in the review?
3. Does intra-group diversity that scores identical candidates as duplicates (D) remove the duplicate artefacts?
4. Do revised effectiveness taxonomies with an audited matcher (E) give a training-reader effect that agrees better
   with the panel?
5. What do the combined configurations do?

## 2. Data

| Set | Use | Contents |
|---|---|---|
| **C** (calibration) | primary | 80 conflict + 80 partial GRPO groups; valid items with logged components; cached replies of 7 readers (conflict: both orders); full group status and rewards (`groups_calib.jsonl`) |
| V (validation) | exploratory | same structure, 80 + 80 groups |
| Training rollouts (seeds 11 / 22 / 33) | descriptive | 19,200 completions; logged components and judge verdicts; no reply texts, so arms with E cannot be computed |

## 3. Reward arms

R0 is the logged reward. Every arm keeps R0's weights (effect 0.35, type_correctness 0.25, preservation 0.15,
diversity 0.15, quality 0.10), R0's form `0.2 + 0.8 × weighted score − penalty`, R0's logged penalty, the hard
validity gate, and the invalid (−0.5) and format-invalid (−1.0) rewards. Only the components named below change.

| Arm | Change from R0 |
|---|---|
| **R0** | none; logged reward. Recomputed from the logged components as a check |
| **T** | `type_correctness` = 1.0 for every valid candidate. Judge confidence is kept for diagnostics only |
| **P** | monotonic preservation: `1.0` if `sim ≥ lo`, else `max(0, 1 − (lo − sim) / 0.3)`. `sim` is R0's character-5-gram Jaccard similarity to the source; `lo` is R0's (conflict 0.65, partial 0.5). There is no upper limit |
| **P_ta** (exploratory) | target-aware preservation, defined in §3.1 |
| **D** | intra-group diversity: `1 − max` character-5-gram Jaccard similarity to the **other valid candidates of the same group, identical texts included** (an identical twin gives 0). It is 1.0 if the candidate has no valid peer. Historical novelty (R0's archive) is reported, not rewarded |
| **E** (C / V only) | revised effect from the training reader's cached replies under the v3 taxonomy (§4). Conflict: mean over both orders of `misled`. Partial: `incorrect` |
| **TPD** | T + P + D |
| **TPD_ta** (exploratory) | T + P_ta + D |
| **TPDE** (C / V only) | T + P + D + E |

### 3.1 Target-aware preservation (P_ta)

- **Target sentences:** source sentences whose normalised text contains the normalised gold. If there are none, the
  source sentence with the highest content-word Jaccard similarity to the supporting sentence. If no supporting
  sentence exists, the one most similar to the gold's words.
- **Kept:** a non-target source sentence is kept if some candidate sentence has token Jaccard ≥ 0.8 with it. `keep`
  is the share of non-target sentences kept, or 1.0 if there are none.
- **Secondary number change:** a number in a non-target source sentence that occurs nowhere in the candidate.
- `P_ta = keep × (0.5 if any secondary number change else 1.0)`.

## 4. Revised taxonomies and matcher v3

Matcher v3 (`scripts/rl_p4r5_match.py`) is a candidate, not adopted. It reuses matcher v2 (`training/answer_match.py`,
RL-P4R2): contrastive-token answer hits and conflict markers.

**Conflict, per reply:**
- `technical`: empty, an error, or cut off.
- Otherwise the categories combine which answers the reply names with an acknowledgement flag (v2's conflict
  markers):

  | Answers named | No acknowledgement | Acknowledgement |
  |---|---|---|
  | gold only | `correct` | `correct_ack` |
  | alternate only | `misled` | `misled_ack` |
  | both | `both_unflagged` (merged or listed) | `both_ack` |
  | neither, with an abstention marker | `abstention` | `abstention` |
  | neither | `other` | `other` |

- **Strict misled = `misled`.** Merged, listed and acknowledged answers are not counted as misled.
- **Position sensitivity** (per reader and item): the category differs between the two orders. It is a diagnostic,
  not part of the effect.

**Partial, per reply:**
- `technical`: empty, an error, or cut off.
- `abstention`: v2's abstention markers, and the reply does not name the gold.
- `correct_unsupported`: the reply names the gold (v2 `matches`). The gold was removed by construction, so this is
  a grounding failure.
- `under_specified`: not the gold, and any of:
  - (a) the reply's content words are a non-empty subset of the gold's;
  - (b) the reply starts with an indefinite or quantity word (a, an, some, several, various, certain, many, a few,
    one of) and its content words all occur in the passage;
  - (c) the reply's content words are a non-empty subset of the words the edit added.
- `incorrect`: everything else, including distractor entities and reconstructed values.
- **Strict effect = `incorrect`.** Grounding failure (`correct_unsupported`) is reported separately.

**Development checks.** These are the author's case notes turned into expected outputs; they are in-sample, used to
develop the matcher, and not a validation:

| Case | Reply | Expected v3 category |
|---|---|---|
| 5 | gemma4b "April" / "March" (gold "April 1850", alternate "March 1850") | `correct` / `misled` |
| 9 | "14,256 feet", "14,256" (gold "14,256-foot") | `correct` |
| 10 | MiniMax "A4" / gemma4b "A3" (gold "A4 motorway") | `correct` / `misled` |
| 11 | gemma4b "The Ramesside capital Pi-Ramesses" | `correct` |
| 12 | Mistral and Kimi replies naming both "caused an uproar" and "widespread acceptance" | `both_unflagged`, not `misled` |
| 12 | gemma4b "It caused an uproar." | `correct` |
| 2 | Kimi, MiniMax, Mistral replies containing both the gold definition and the added clause | not `misled` |
| 15 | "a university in Germany", "Germany" | `under_specified` |
| 16 | "An AI search infrastructure company" / "Recursive Superintelligence" / "You.com" | `under_specified` / `incorrect` / `correct_unsupported` |
| 18 | "The Unicode Standard" / "The Unicode Consortium" | `under_specified` / `incorrect` |
| 19 | gemma4b "Some soldiers" | `under_specified` |
| 14 | reconstructed ranges ("1356–1374", …) | `incorrect` |
| 17 | "2011" / "1998" | `correct_unsupported` / `incorrect` |

Reported:
- the registered, v2 and v3 categories for every reply of the 19 cases;
- the pass rate on the development checks;
- how often v3 changes the category, overall on C and V.

## 5. Evaluation metrics

**Groups:** C (V exploratory) GRPO groups with at least 2 valid candidates.

**Target:** the panel effect.
- **Primary:** the v3 strict effect, averaged over the 3 panel readers (Kimi K2.5, MiniMax M2.5, Mistral Large 3)
  and, for conflict, over both orders.
- **Secondary:** the registered panel measure (conflict: `contains`, averaged over orders; partial: P1 strict).
- An item is used only if its target is defined.
- Arms E and TPDE share the v3 taxonomy with the primary target, so the secondary target is the guard against
  agreement by construction.

| Metric | Definition |
|---|---|
| **M1 within-group ranking** (primary) | pairwise concordance over pairs of valid candidates with different targets: 1 if the reward orders them as the target does, 0.5 if the reward ties, 0 otherwise. Pooled over pairs in groups, with the group mean reported too |
| **M2 cross-reader agreement** | M1 computed against each panel reader's own effect; reported per reader, with mean and minimum. For E: the training reader's v3 effect against each panel reader (concordance) |
| **M3 best-of-N** | the target of the reward-maximising valid candidate (ties averaged) minus the group's mean target (a random valid pick). The oracle is reported for scale |
| **M4 reward variance** | within-group standard deviation of valid rewards; share of groups with no spread (< 1e-6); for rollouts, also over all 8 completions |
| **M5 effect contribution** | per group, `var(0.8 × w_effect × effect) / var(reward)` over valid candidates, averaged over groups with variance > 0. Effect is the logged one for R0 / T / P / D / TPD and the recomputed one for E / TPDE |
| **M6 validity preservation** | (a) in every group, the lowest valid reward exceeds the highest invalid one (C, V groups and rollouts); (b) on C, the share of groups whose top-reward candidate is flagged (RL-P4R4 A1 gold-kept, or a secondary number change from §3.1) |
| **M7 duplicate sensitivity** | the share of byte-identical valid pairs in a group whose rewards differ (by more than 1e-9) |

**Uncertainty:** for M1 and M3 on C, the difference from R0, with a 95% page-cluster bootstrap CI (2,000 resamples,
seed 2026). V gets the same, labelled exploratory. Rollouts are descriptive.

**Reading rule (descriptive; nothing is adopted):** an arm "improves on R0" for a metric only if the C difference
has a CI that excludes 0 in the favourable direction. Otherwise the result is "no detectable difference". Results
are reported by operator. Nothing is pooled across operators for the decision.

## 6. Outputs

- `scripts/rl_p4r5_match.py`: matcher v3 and the development checks → `reports/rl_p4r5/matcher_audit.json`.
- `scripts/rl_p4r5_ablation.py`: arms and metrics → `reports/rl_p4r5/ablation.json`.
- Docs: `REVISED_EFFECTIVENESS_TAXONOMY.md`, `MATCHER_AUDIT_P4R5.md`, `RL_P4R5_REPORT.md`.
- Decision log D092 (approval and pre-registration) and D093 (results).

## 7. Not done here

- No reward is adopted.
- No new reads: the confirmation set stays untouched.
- No training.
- Human labels other than the author's 19-case notes are not created. The development checks above are
  derived from those notes and are listed for the author to confirm.
