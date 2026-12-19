# Paper 3 / RL-P4R7: confirmation-set result for matcher v4 and candidate R1

Date: 2026-12-13. CPU only for this step; the Bedrock read (S2, $1.679) is recorded in D098. Nothing adopted. R0, the
frozen matcher, the R1 specification and the protocol are unchanged. No GRPO training.

Formal results: `reports/rl_p4r7/validation.json` (`scripts/rl_p4r7_eval.py --provenance ai_assisted`, the
pre-registered script, committed before any label existed). Exploratory results: `reports/rl_p4r7/exploratory.json`
(`scripts/rl_p4r7_explore.py`, written after the formal run). Protocol: `RL_P4R7_VALIDATION_PROTOCOL.md` (D097).

## 0. Label provenance (deviation)

The protocol asks for independent human labels (§3). All 154 rows of the returned sheet carry the note
"AI-assisted": the labels were drafted with AI help and accepted by the author. They are not independent human
annotation. The author chose to run the evaluation on them anyway (option 1, D099). The consequences, accepted in
advance:

- The labels are recorded as `ai_assisted`. Under §3, matcher v4 is **not validated** on either operator, whatever the
  numbers say.
- Where the protocol needs a validated v4, v2 is used: the panel target is v2 (alternative: registered), and the
  R1-E4 arm is not evaluated.
- The matcher predictions are now unsealed, so this confirmation set can no longer serve a blind validation.

Like RL-P4R6, every accuracy below is agreement with author-endorsed, AI-assisted labels. It is not accuracy against
independent human judgement.

All integrity checks passed before evaluation: the sheet's 154 rows match the frozen sheet in every displayed field,
the freeze hashes match, and the v2 / v3 / v4 predictions recomputed from the frozen code match the sealed key. No row
was labelled `unclear`.

## 1. Matcher accuracy (formal; §4)

Strict indicator (conflict: misled; partial: incorrect) against the labels, with Wilson 95% intervals. Paired
differences use the group-cluster bootstrap (2,000 reps, seed 2026).

| Operator, stratum | n | v2 | v3 | v4 | v4 − v2 [95% CI] | v4 − v3 [95% CI] |
|---|---|---|---|---|---|---|
| Conflict, random | 60 | 1.000 | 1.000 | 1.000 [0.940, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Conflict, v4 ≠ v2 | 5 | 0.40 | 0.60 | 1.00 | +0.60 [+0.20, +1.00] | +0.40 [0.00, +0.80] |
| Conflict, v4 ≠ v3 | 15 | 0.933 | 0.933 | 1.000 | +0.067 [0.00, +0.20] | +0.067 [0.00, +0.20] |
| Partial, random | 60 | 0.750 | 0.817 | 0.817 [0.701, 0.894] | +0.067 [+0.016, +0.133] | 0.000 [0.000, 0.000] |
| Partial, v4 ≠ v2 | 13 | 0.00 | 0.85 | 1.00 | +1.00 [+1.00, +1.00] | +0.15 [0.00, +0.38] |
| Partial, v4 ≠ v3 | 1 | 0 | 0 | 1 | — | — |

Criteria on the random stratum:

| Operator | M1 (acc ≥ 0.90, lower bound ≥ 0.80) | M2 (lower bounds > −0.05) | Labels human | Validated |
|---|---|---|---|---|
| Conflict | met | met | no | **no** |
| Partial | **not met** (0.817; lower bound 0.701) | met | no | **no** |

Readings:

- **Conflict.** All three matchers agree with every random-stratum label, so the random sample cannot separate
  them. In the small disagreement strata v4 matched every label (5 / 5 and 15 / 15), and v2 matched 2 / 5 where the
  two differ. Acknowledgement and abstention calls on the random stratum agree with all 60 labels.
- **Partial.** v4 is no better than v3 on fresh data: the two give the same strict prediction on all 60 random
  replies. Both beat v2 (+0.067, CI above 0). v4 misses M1 even on the numbers alone. Of its 11 strict errors, 10
  are replies labelled `under_specified` that v4 calls `incorrect`. That is 10 of the 14 under-specified replies in
  the random sample. The eleventh is an explanatory abstention (CF013). The question-aware under-specification rules
  built in development (D096) did not carry over: replies that restate the question, name a related event, or give a
  generic description are still scored as wrong answers.

## 2. Reward ranking and best-of-N (formal; §5–6)

v4 is not validated, so on both operators T-main is v2 and T-alt is the registered matcher. Only R1-E0 is compared
with R0. The panel target is the mean strict rate of Kimi, MiniMax and Mistral; the training evaluator (gemma-3-4b) is
excluded from it.

| Operator | Arm | Ranking Δ concordance vs R0, T-main [95% CI] | T-alt Δ | Best-of-N Δ vs R0, T-main [95% CI] |
|---|---|---|---|---|
| Conflict | R1-E0 | −0.001 [−0.074, +0.071] | −0.022 | +0.003 [−0.017, +0.024] |
| Partial | R1-E0 | +0.219 [−0.022, +0.437] | +0.229 | +0.023 [−0.019, +0.071] |

| Reading | Conflict R1-E0 | Partial R1-E0 |
|---|---|---|
| Ranking improvement (CI > 0 under T-main and T-alt ≥ 0) | no | no (lower bound −0.022) |
| Selection improvement (best-of-N CI > 0) | no | no |
| Harm (a CI wholly below 0, or a guard failing) | no | no |

**GRPO pilot proposable: no** (it needs a selection improvement on at least one operator).

Guards. R1-E0's top candidates are flagged as keeping the gold less often than R0's (conflict 0.019 vs 0.028;
partial 0.023 vs 0.068). Among identical candidate pairs, R0 gives different rewards in 150 of 334 conflict pairs and
48 of 466 partial pairs; R1-E0 does so in 6 and 0. This is the same dedup effect seen in RL-P4R5.

## 3. Three separate claims (§6)

1. **Matcher accuracy.** Measured against AI-assisted labels only. Conflict: no difference on random replies; v4
   better in the small disagreement strata. Partial: v4 = v3 > v2, but below the M1 bar. v4 is not validated on
   either operator.
2. **Reward ranking.** Not supported for R1-E0 on either operator. The partial point estimate is large (+0.22, and
   +0.23 under T-alt), but the interval includes 0 with 44 groups.
3. **Best-of-N.** No selection gain on either operator; every interval includes 0.

None of these is evidence for adopting R1 or for GRPO training.

## 4. Exploratory analyses (not pre-registered; not validation or adoption evidence)

Requested by the author after the formal run (D099). Same code, same seeds, same integrity checks.

### 4.1 Reward evaluation with v4 as the target (as if v4 were validated)

T-main is v4 and T-alt is v2; R1-E4 is included. E4 is the training evaluator's (gemma-3-4b) v4 strict rate; the
target is the other three evaluators' rate.

| Operator | Arm | Ranking Δ, v4 target [95% CI] | Ranking Δ, v2 target | Best-of-N Δ, v4 target [95% CI] | Best-of-N Δ, v2 target |
|---|---|---|---|---|---|
| Conflict | R1-E0 | −0.001 [−0.074, +0.071] | −0.001 | +0.003 [−0.017, +0.024] | +0.003 |
| Conflict | R1-E4 | −0.002 [−0.085, +0.081] | −0.002 | +0.003 [−0.017, +0.026] | +0.003 |
| Partial | R1-E0 | +0.188 [−0.076, +0.367] | +0.219 | +0.011 [−0.030, +0.060] | +0.023 |
| Partial | R1-E4 | +0.384 [−0.046, +0.651] | −0.019 | +0.027 [−0.019, +0.079] | −0.027 |

No arm meets the ranking or selection reading even under a v4 target, and none shows harm.

The partial R1-E4 row matters for the research objective. Its ranking gain appears only when the target uses the
same matcher as the effect term (v4: +0.38). Under a v2 target it disappears (−0.02), and its best-of-N sign flips.
The training evaluator and the panel are different models, but both are scored by v4. So the apparent cross-evaluator
agreement may come from the shared matcher, whose partial errors are systematic (§1), rather than from evaluators
behaving alike. Any test of reward learnability or cross-evaluator generalization that uses a matcher-based effect
term needs a target scored independently of that matcher.

### 4.2 Sensitivity: excluding `unsure` labels

26 of 154 labels are marked `unsure`: conflict 9 (random 3), partial 17 (random 10).

| Operator, random stratum | n | v2 | v3 | v4 | v4 − v2 [95% CI] | M1 / M2 on the numbers |
|---|---|---|---|---|---|---|
| Conflict, all labels | 60 | 1.000 | 1.000 | 1.000 | 0.000 | met / met |
| Conflict, excluding unsure | 57 | 1.000 | 1.000 | 1.000 | 0.000 | met / met |
| Partial, all labels | 60 | 0.750 | 0.817 | 0.817 | +0.067 [+0.016, +0.133] | not met / met |
| Partial, excluding unsure | 50 | 0.900 | 0.960 | 0.960 | +0.060 [0.000, +0.133] | met / met |

Nine of v4's 11 partial errors are on `unsure` rows, so dropping them brings v4 to 0.96 and M1 is met on the
numbers. This does not rescue v4. The excluded rows are exactly the under-specified versus incorrect boundary that
the partial matcher has to decide, so dropping them removes the contested cases, not noise. The labels also remain
non-human. The result shows that partial accuracy depends on how that boundary is drawn. It does not show that v4
draws it well.

## 5. What this means for the next step

- Matcher work stops here, as the author directed: the research objective is reward learnability and cross-evaluator
  generalization. v2 stays the registered matcher for any target that needs one. v4 is recorded as unvalidated, with
  its partial weakness documented (§1).
- The confirmation set is used up. A future formal validation of any matcher or reward would need new prompts and
  new reads, labelled blind by a person.
- R1 is not adopted and no GRPO pilot is proposed under the frozen rules. Partial R1-E0's large but uncertain ranking
  gain (§2), with no best-of-N gain, is the one direction the data leave open. Testing it would need more partial
  groups or a target that does not rest on the matcher being scored (§4.1).
