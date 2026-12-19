# Paper 3 / RL-P4R5: offline reward ablation (report)

**Status (2026-12-13):** complete. CPU only, cached data, $0. No reward is adopted. Stopped for the author's
review.

- Rules were pre-registered in `RL_P4R5_PROTOCOL.md` (committed before the analysis, D092). There was one recorded
  development change to matcher v3 (see `MATCHER_AUDIT_P4R5.md`).
- C is primary. V was inspected before and is exploratory. Training rollouts are descriptive. The confirmation set
  and sealed sets were not read.
- G-P4R-1 stays FAIL, the RL-P4e budget is untouched, and no Bedrock, GPU or training was used.

Outputs: `reports/rl_p4r5/ablation.json`, `reports/rl_p4r5/matcher_audit.json`. Related documents:
`REVISED_EFFECTIVENESS_TAXONOMY.md`, `MATCHER_AUDIT_P4R5.md`.

## 1. Summary

- **T (neutral `type_correctness`) does what it was meant to do:**
  - Identical candidates stop getting different rewards: identical pairs with different rewards fall from 40.6% to
    1.0% in conflict rollouts, and from 12.2% to 0.5% in partial ones. The rest is the training evaluator's
    nondeterminism.
  - Ranking quality shows no detectable change.
  - Cost: about half of R0's within-group reward spread among valid candidates was judge noise. Without it, more
    groups have no spread at all, so they give GRPO no signal: conflict rollouts 4.5% → 14.4%, partial 27% → 36%.
- **P and D barely change anything, because the candidates are near copies.**
  - Monotonic preservation is 1.0 for almost every valid candidate (C means: conflict 1.000, partial 0.9996).
  - Intra-group diversity is close to 0 for almost all of them (C means 0.034 and 0.024).
  - So these components stop adding noise but add almost no signal. Neither improves ranking on C or V.
- **P_ta (target-aware preservation) catches secondary edits, and the top candidate is flagged less often.**
  - It flags a secondary number change in 0.8% of valid conflict and 11.3% of valid partial candidates on C.
  - The best candidate is flagged less often: conflict 6.3% → 3.8%, partial 12.5% → 7.5%. These are small numbers.
  - It shows no detectable ranking change.
- **E (v3 effect from the training evaluator, both orders) looks better on C but does not hold up.**
  - On C, against the v3 panel target, conflict concordance rises by +8.6 points (CI +2.9 to +15.0), and TPDE by
    +10.1 (CI +2.4 to +17.1).
  - It does **not** show against the registered target (conflict: E +0.6, CI −3.3 to +4.5; TPDE +1.7, CI −5.9 to
    +8.7).
  - It does **not** replicate on V (conflict E +0.3, CI −3.4 to +3.8).
  - v3 was developed on C cases and shares its taxonomy with the primary target. So the C gain is best read as
    agreement by construction plus in-sample fit, **not** as evidence that E improves the reward.
- **Best-of-N selection improves for no arm on C** for either target. Some small negative differences appear: P
  against the registered conflict target, −1.6 points (CI −4.0 to −0.03).
- **The validity gate is preserved by every arm** in every group: the lowest valid reward stays above the highest
  invalid one.

**Answer to the RL-P4R5 question:** the reward-hygiene changes (T, and P / D as written) remove documented artefacts
without hurting ranking. None of the arms makes the within-group reward measurably more faithful to the panel on
data not used for development. The binding constraint is still the same: within a group, the valid candidates
differ too little, and the evaluators disagree too much about which candidate is better (RL-P4R4).

## 2. Within-group ranking and best-of-N (C, primary)

Concordance is pooled pairwise concordance of the reward with the panel target. Δ is the difference from R0, with a
95% page-cluster bootstrap CI (2,000 resamples). Best-of-N is the target of the top-reward candidate minus the group
mean. The v3 target is primary; the registered target is the guard against agreement by construction.

### Conflict evidence (80 groups)

| Arm | Concordance (v3 target) | Δ vs R0 [95% CI] | Best-of-N Δ [CI] | Δ concordance, registered target [CI] | Best-of-N Δ, registered [CI] |
|---|---|---|---|---|---|
| R0 | 0.467 | — | — (0.009) | — | — |
| T | 0.482 | +0.016 [−0.043, 0.069] | −0.003 [−0.023, 0.016] | −0.009 [−0.067, 0.045] | +0.006 [−0.030, 0.042] |
| P | 0.456 | −0.011 [−0.039, 0.019] | −0.002 [−0.014, 0.007] | −0.002 [−0.023, 0.020] | **−0.016 [−0.040, −0.000]** |
| P_ta | 0.478 | +0.012 [−0.022, 0.046] | +0.004 [−0.010, 0.018] | +0.020 [−0.007, 0.048] | +0.001 [−0.028, 0.030] |
| D | 0.480 | +0.013 [−0.001, 0.031] | −0.001 [−0.004, 0.000] | +0.006 [−0.013, 0.027] | +0.004 [−0.006, 0.016] |
| E | 0.553 | **+0.086 [0.029, 0.150]** | +0.004 [−0.009, 0.019] | +0.006 [−0.033, 0.045] | +0.002 [−0.024, 0.028] |
| TPD | 0.500 | +0.034 [−0.035, 0.104] | −0.007 [−0.028, 0.015] | +0.004 [−0.054, 0.057] | −0.003 [−0.041, 0.037] |
| TPD_ta | 0.524 | +0.057 [−0.016, 0.134] | −0.004 [−0.025, 0.018] | +0.034 [−0.019, 0.087] | −0.003 [−0.041, 0.036] |
| TPDE | 0.567 | **+0.101 [0.024, 0.171]** | −0.015 [−0.035, 0.004] | +0.017 [−0.059, 0.087] | −0.003 [−0.046, 0.040] |

Oracle best-of-N for scale: 0.106 (v3 target), 0.171 (registered).

### Partial evidence (80 groups)

There are few pairs with different targets, so the CIs are wide.

| Arm | Concordance (v3 target) | Δ vs R0 [CI] | Best-of-N Δ [CI] | Δ concordance, registered [CI] | Best-of-N Δ, registered [CI] |
|---|---|---|---|---|---|
| R0 | 0.497 | — | — (0.008) | — | — |
| T | 0.557 | +0.060 [−0.071, 0.222] | +0.008 [−0.008, 0.025] | +0.055 [−0.040, 0.173] | −0.000 [−0.025, 0.021] |
| P | 0.631 | +0.134 [−0.076, 0.385] | +0.016 [−0.003, 0.040] | +0.091 [−0.059, 0.273] | +0.020 [−0.002, 0.048] |
| P_ta | 0.611 | +0.114 [−0.152, 0.389] | +0.018 [−0.002, 0.042] | +0.082 [−0.105, 0.275] | +0.022 [0.000, 0.050] |
| D | 0.483 | −0.013 [−0.042, 0.000] | 0.000 [0.000, 0.000] | −0.017 [−0.040, 0.000] | 0.000 [0.000, 0.000] |
| E | 0.527 | +0.030 [−0.092, 0.178] | +0.015 [−0.003, 0.041] | −0.139 [−0.314, 0.035] | −0.011 [−0.045, 0.018] |
| TPD | 0.678 | +0.181 [−0.041, 0.383] | +0.018 [−0.010, 0.046] | +0.127 [−0.039, 0.290] | +0.020 [−0.010, 0.053] |
| TPD_ta | 0.577 | +0.081 [−0.231, 0.318] | +0.014 [−0.014, 0.042] | +0.055 [−0.171, 0.235] | +0.012 [−0.020, 0.046] |
| TPDE | 0.648 | +0.151 [−0.110, 0.388] | +0.020 [−0.025, 0.061] | −0.075 [−0.329, 0.168] | −0.011 [−0.064, 0.037] |

Oracle best-of-N: 0.058 (v3 target), 0.101 (registered).

**Reading rule (§5): no arm improves on R0 for either operator,** except E and TPDE on the conflict v3 target, which
§1 explains. In partial evidence, P and TPD point upward, but their CIs include 0.

### V (exploratory)

- **Conflict:** no arm differs from R0 in concordance against either target. E +0.003 [−0.034, 0.038]; TPDE −0.014
  [−0.086, 0.051]. E's best-of-N is slightly lower: −0.012 [−0.025, −0.000].
- **Partial:** T +0.041 [0.000, 0.125]; the CI touches 0. Everything else includes 0. E is lower against the
  registered best-of-N: −0.021 [−0.044, −0.004].

## 3. Cross-evaluator agreement (C)

**Concordance of each arm's reward with each panel evaluator's own v3 effect (Kimi / MiniMax / Mistral):**

| Arm | Conflict (min) | Partial (min) |
|---|---|---|
| R0 | 0.50 / 0.45 / 0.41 (0.41) | 0.47 / 0.50 / 0.50 (0.47) |
| T | 0.47 / 0.50 / 0.40 (0.40) | 0.55 / 0.62 / 0.46 (0.46) |
| TPD | 0.48 / 0.50 / 0.46 (0.46) | 0.65 / 0.47 / 0.74 (0.47) |
| E | 0.53 / 0.55 / 0.47 (0.47) | 0.57 / 0.38 / 0.54 (0.38) |
| TPDE | 0.49 / 0.54 / 0.55 (0.49) | 0.67 / 0.44 / 0.72 (0.44) |

All values are near 0.5, which is chance.

**Training evaluator's effect against each panel evaluator (within-group concordance):**

| Effect | Conflict, C | Partial, C | Conflict, V | Partial, V |
|---|---|---|---|---|
| Logged R0 effect | 0.46 / 0.50 / 0.48 | 0.56 / 0.50 / 0.55 | 0.52 / 0.51 / 0.49 | 0.68 / 0.57 / 0.55 |
| v3 recomputed, both orders | 0.48 / 0.57 / 0.59 | 0.56 / 0.44 / 0.58 | 0.51 / 0.55 / 0.49 | 0.78 / 0.61 / 0.68 |

Reading both orders with v3 helps somewhat on conflict C and partial V. It is still close to chance for several
evaluator pairs. This is the RL-P4R4 finding again: the evaluators disagree about which candidate is better.

## 4. Reward variance, effect contribution, duplicates, validity

**C:**

| Arm | Within-group SD (conflict / partial) | Groups with no spread | Effect share of reward variance | Identical pairs with different reward | Top candidate flagged | Validity gate kept |
|---|---|---|---|---|---|---|
| R0 | 0.077 / 0.052 | 7.5% / 16.3% | 0.43 / 0.47 | 46.9% / 12.1% | 6.3% / 12.5% | 100% / 100% |
| T | 0.043 / 0.033 | 20.0% / 23.8% | 0.44 / 0.40 | **0.0% / 0.6%** | 6.3% / 13.8% | 100% |
| P | 0.077 / 0.053 | 7.5% / 31.3% | 0.43 / 0.55 | 46.9% / 12.1% | 6.3% / 9.4% | 100% |
| P_ta | 0.077 / 0.056 | 7.5% / 27.5% | 0.44 / 0.75 | 46.9% / 12.1% | **3.8% / 7.5%** | 100% |
| D | 0.077 / 0.054 | 5.0% / 12.5% | 0.42 / 0.40 | 46.9% / 12.1% | 6.3% / 12.5% | 100% |
| E | 0.074 / 0.054 | 6.3% / 17.5% | 0.42 / 0.51 | 46.9% / 11.5% | 3.8% / 15.0% | 100% |
| TPD | 0.043 / 0.034 | 15.0% / 28.8% | 0.41 / 0.35 | 0.0% / 0.6% | 6.3% / 10.6% | 100% |
| TPDE | 0.040 / 0.035 | 10.0% / 28.8% | 0.57 / 0.41 | 0.0% / 0.0% | 6.3% / 14.4% | 100% |

**Training rollouts** (descriptive; 554 conflict and 379 partial groups with at least 2 valid candidates; E not
computable because reply texts were not logged):

| Arm | Within-group SD, valid (conflict / partial) | SD, all 8 completions | Groups with no spread | Identical pairs with different reward | Validity gate kept |
|---|---|---|---|---|---|
| R0 | 0.079 / 0.046 | 0.304 / 0.222 | 4.5% / 27.2% | 40.6% / 12.2% | 100% |
| T | 0.044 / 0.029 | 0.317 / 0.245 | 14.4% / 35.9% | **1.0% / 0.5%** | 100% |
| P | 0.079 / 0.046 | 0.304 / 0.224 | 4.9% / 35.9% | 40.6% / 12.2% | 100% |
| P_ta | 0.079 / 0.049 | 0.303 / 0.222 | 4.9% / 33.5% | 40.6% / 12.2% | 100% |
| D | 0.079 / 0.047 | 0.305 / 0.223 | 4.0% / 24.0% | 40.6% / 12.2% | 100% |
| TPD | 0.044 / 0.029 | 0.318 / 0.248 | 14.1% / 38.0% | 1.0% / 0.5% | 100% |

- The spread over all 8 completions is dominated by valid vs invalid, as in RL-P4R3. T slightly *raises* it,
  because valid rewards rise relative to the invalid −0.5.
- **The effect share** is `var(effect term) / var(reward)` within a group. It is a ratio, not a variance
  decomposition, so it is not comparable with RL-P4R3's decomposition. It uses the logged effect except for E and
  TPDE.
- **About D on identical twins:** under D an identical twin's diversity is 0, not 1.0, so the Case 18 artefact is
  removed. D cannot remove reward differences between twins, because those come from `type_correctness`; only T does
  that.

## 5. What this means for the decisions

1. **T: supported as a hygiene change.** It removes the largest documented reward artefact and doesn't change
   ranking quality. The cost is less within-group spread. That spread was mostly judge noise, so GRPO was partly
   learning from noise.
2. **P (monotonic): harmless, but empty as a signal on these candidates.** It removes the penalty on minimal edits,
   and preservation then no longer ranks anything. P_ta is the more informative variant: it detects secondary edits
   and moves the top choice away from them. Its rules are new and unvalidated.
3. **D: removes the "identical = maximally diverse" artefact.** Intra-group diversity is near 0 for real groups, so
   it adds little signal. Historical novelty is computed but no longer rewarded.
4. **E: not supported on data it wasn't developed on.** The C gain doesn't replicate on V or against the registered
   target. The matcher needs labels it wasn't built from before any effect built on it can be trusted.
5. **None of these makes GRPO's comparison much better.** That still depends on candidates that differ in meaningful
   ways, the RL-P4R4 controlled-diversity plan, and on a cross-evaluator effect measure.

## 6. Limitations

- C holds only 80 groups per operator, and partial groups have few informative pairs. Most CIs are wide.
- The v3 rules, the development checks and the E arm all draw on the same 19 C cases. In-sample bias is the main
  threat to the E results, and it is disclosed above.
- P_ta's target-sentence and kept-sentence rules are heuristics, fixed in advance but not validated.
- The rollout results use logged values. Without reply texts, no recomputed effect is possible there.
- The diversity replay of RL-P4R4 matched 96.5%. D here is defined fresh on group peers and does not depend on that
  replay.

## 7. Next steps (each needs the author's approval)

- **Validate matcher v3** on labels it was not built from: an author-labelled sample from V, or a blind sample from
  new reads.
- **Read the untouched confirmation set** to test any arm chosen from these results. That needs Bedrock, which waits
  for P3.1's quiet period to end, about Dec 17.
- **Decide on adopting T** (and P / D as hygiene) for any future training run. Run the controlled diversity
  experiment before expecting the effect signal to improve.
