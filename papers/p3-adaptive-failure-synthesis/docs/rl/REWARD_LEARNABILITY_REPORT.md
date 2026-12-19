# Paper 3 / RL-P4R8: Reward Learnability Report

**Status:**
- Offline (CPU, cached data, $0). Rules come from `RL_P4R8_PROTOCOL.md` §4 (D100).
- DEV (C ∪ V) is the main set; CF (RL-P4R7, consumed) is exploratory.
- **R1 = R1-E0**, a candidate that is not adopted.
- Targets: v2 primary, registered secondary, v4 exploratory.

**Output:** `reports/rl_p4r8/analysis.json` (keys `*.learnability`, `*.matcher_dependence`).

**Not repeated here:** RL-P4R4 (signal per group, TSG, leave-one-evaluator-out) and RL-P4R5 (arm ablation). What is new:
- component flip shares;
- the validity-versus-effectiveness split of the GRPO signal;
- the evaluator × evaluator and order × order matrices;
- the deduplicated sample size;
- R0 vs R1 under one frozen procedure across DEV and CF.

## 1. Effective sample size (valid candidates)

| | Conflict DEV | Partial DEV | Conflict CF | Partial CF |
|---|---|---|---|---|
| Valid candidates | 979 | 912 | 626 | 249 |
| Distinct passages | 719 (73%) | **390 (43%)** | 458 | 97 (39%) |
| Groups with ≥ 2 distinct passages | 153 / 160 | 124 / 160 | 102 / 106 | 28 / 44 |
| Distinct comparable pairs | 1,574 | **399** | 934 | 95 |

Partial groups compare about 2.4 distinct passages. Most of the nominal 8 candidates are exact duplicates and carry
no ranking information.

## 2. Validity-driven vs effectiveness-driven signal (full 8-rollout groups)

| | Conflict DEV | Partial DEV |
|---|---|---|
| Valid rate | 0.76 | 0.71 |
| Groups with both valid and invalid rollouts | 101 / 160 | 99 / 160 |
| Share of within-group reward variance that is *between* valid and invalid (R0 / R1) | **0.97 / 0.98** | **0.97 / 0.98** |

In mixed groups, almost all of GRPO's advantage signal says "be valid". Effectiveness learning relies on the small
spread among valid candidates, and on the 37–38% of groups in which every rollout is valid. CF gives the same picture
(0.97–0.98).

## 3. Within-valid contrast

| | Conflict DEV | Partial DEV | Conflict CF | Partial CF |
|---|---|---|---|---|
| Within-group reward variance, R0 / R1 (×10⁻³) | 8.9 / 5.7 | 5.2 / 3.9 | 8.6 / 4.8 | 6.1 / 4.5 |
| Groups with zero reward spread, R0 / R1 | 5% / 13% | 20% / **31%** | 5% / 13% | 36% / **48%** |
| Within-group panel-target variance (×10⁻³, v2) | 11.3 | 12.2 | 9.6 | 20.5 |
| Groups with panel range ≥ 1/3 (v2) | 41% | 35% | 29% | 57% |
| Groups with a **evaluator-agreed** contrast pair (v2) | 37% | **13%** | 25% | 21% |
| Same, registered / v4 | 37% / 37% | 16% / 8% | 26% / 25% | 18% / 14% |
| Identical pairs with different reward, R0 / R1 | 47% / **0%** | 15% / **0.3%** | 45% / 1.8% | 10% / **0%** |

- A *evaluator-agreed* pair is one that at least two panel evaluators order the same way and no evaluator orders the other
  way. Most groups have none: conflict 63% and partial 87% have no evaluator-agreed pair.
- R1 removes the duplicate-reward noise. Because of that, it also leaves more groups with no reward spread at all:
  one third of partial groups give GRPO nothing.

## 4. What decides the reward order? (share of within-group pairs that flip when one component is held at its group mean)

| Component | R0 conflict | R1 conflict | R0 partial | R1 partial |
|---|---|---|---|---|
| Effect (training evaluator, logged) | 0.12 | 0.15 | 0.12 | 0.17 |
| Type correctness (judge confidence) | **0.33** | 0 (neutralised) | **0.26** | 0 |
| Preservation | 0.06 | 0.03 | 0.19 | 0.14 |
| Intra-group diversity | 0.16 | **0.69** | 0.09 | **0.41** |
| Quality | 0 | 0 | 0 | 0 |

- **R0's within-group ranking is mostly judge-confidence noise.**
- **R1's within-group ranking is mostly the intra-group diversity term:** candidates that differ from their
  group-mates are preferred. The effect term decides only 12–17% of pairs under either reward.
- So R1 does not rank by effectiveness. It ranks by being unlike the group's modal (duplicated) candidate. For
  partial, the modal candidate is usually a span or clause deletion that makes evaluators abstain (see
  `CANDIDATE_STRATEGY_ANALYSIS.md` §3). That is a plausible, *post hoc* mechanism for R1's partial ranking gains.

## 5. Agreement with held-out evaluator effectiveness (pooled pairwise concordance, chance = 0.5)

| | Conflict DEV | Partial DEV | Conflict CF | Partial CF |
|---|---|---|---|---|
| R0 vs panel (v2) [95% CI] | 0.491 [0.438, 0.547] | 0.640 [0.500, 0.769] | 0.473 [0.406, 0.542] | 0.656 [0.395, 0.927] |
| R1 vs panel (v2) | 0.489 [0.434, 0.544] | 0.684 [0.544, 0.807] | 0.471 [0.402, 0.548] | 0.875 [0.770, 0.968] |
| R1 − R0 (v2) | −0.003 [−0.054, +0.049] | +0.044 [−0.111, +0.184] | −0.001 [−0.074, +0.071] | +0.219 [−0.022, +0.437] |
| R1 − R0 (registered) | +0.010 [−0.042, +0.061] | +0.035 [−0.117, +0.172] | −0.022 [−0.091, +0.046] | +0.229 [−0.128, +0.471] |

Per evaluator (v2, DEV, R0 / R1):

| Evaluator | Conflict | Partial |
|---|---|---|
| Kimi | 0.52 / 0.47 | 0.71 / 0.72 |
| MiniMax | 0.49 / 0.51 | 0.77 / 0.73 |
| Mistral | 0.42 / 0.43 | 0.46 / 0.71 |
| gemma-3-27b (extended) | 0.44 / 0.48 | 0.70 / 0.78 |
| Nemotron (extended) | 0.46 / 0.48 | 0.69 / 0.70 |
| Nova Lite (extended) | 0.51 / 0.51 | 0.75 / 0.86 |
| gemma-3-4b (training evaluator) | 0.72 / 0.73 | 0.99 / 1.00 |

- **Conflict:** neither reward ranks candidates better than chance for any held-out evaluator. The only above-chance
  agreement is with the training evaluator itself, whose logged effect is part of the reward.
- **Partial:** both rewards agree with most held-out evaluators above chance (0.64–0.86). R1 is higher for 5 of 6
  evaluators, but the pooled difference is not distinguishable from 0 on DEV.

## 6. Sensitivity to evaluator identity and passage order (within-group concordance, v2, DEV)

| | Conflict | Partial |
|---|---|---|
| Evaluator × evaluator (21 pairs), range | **0.47 – 0.60** | 0.57 – 0.83 |
| Same evaluator, order A vs order B (7 evaluators), range | **0.49 – 0.59** | (one order only) |

- **Conflict:** an evaluator's ranking of candidates under one passage order barely predicts its own ranking under the
  other order, and barely predicts any other evaluator's ranking.
- **Partial:** rankings are moderately shared across evaluators.

## 7. Matcher dependence of the target

Item-level κ on "effective" (panel strict ≥ 0.5) and within-group concordance between targets (DEV):

| | Conflict κ / concordance | Partial κ / concordance |
|---|---|---|
| v2 vs registered | 0.89 / 0.94 | 0.99 / 0.98 |
| v2 vs v4 | 0.96 / 0.98 | **0.74 / 0.92** |
| registered vs v4 | 0.91 / 0.95 | 0.73 / 0.92 |

- For **conflict**, the choice of matcher hardly changes the target, so matcher error is **not** what limits conflict
  learnability.
- For **partial**, v4 lowers the strict rate (0.21 → 0.14) by moving under-specified answers out of "incorrect". That
  is the only matcher-sensitive boundary.

## 8. Summary

| Question | Conflict | Partial |
|---|---|---|
| Is there within-valid contrast evaluators agree on? | in 37% of groups | in 13% of groups (few distinct candidates) |
| Does the reward rank by held-out effectiveness? | no (≈ 0.49) | moderately (0.64–0.68); R1 ≈ R0 |
| What decides the reward order? | judge noise (R0), diversity (R1) | judge noise (R0), diversity (R1) |
| Is the effect reproducible across orders / evaluators? | barely (≈ 0.5–0.6) | moderately (0.57–0.83) |
| Is the matcher the bottleneck? | no | partly (the under-specified boundary) |

Formal hypothesis readings (H2–H4) and the decision framework are in `RL_P4R8_REPORT.md`.
