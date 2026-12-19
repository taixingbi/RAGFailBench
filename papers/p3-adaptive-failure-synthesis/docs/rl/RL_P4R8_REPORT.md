# Paper 3 / RL-P4R8: Candidate Generation Strategy and Reward Learnability (report)

**Status (2026-12-13):** offline analysis and experimental design complete. Stopped for the author's review.

**Constraints observed:**
- CPU only, $0: no Bedrock, no GPU, no training.
- No matcher or reward was developed, tuned or adopted.
- D099 and every earlier result stand: v4 is unvalidated, R1 is a candidate, and the GRPO pilot gate stays failed.
- The consumed RL-P4R7 confirmation set (CF) is used **only as exploratory**. RL-P4e's $18 is untouched.

**Protocol:** `RL_P4R8_PROTOCOL.md`, committed before any comparison (`f00d964`, D100). Deviations are in §5.

**Deliverables:**

| Document | Content |
|---|---|
| `CANDIDATE_STRATEGY_ANALYSIS.md` | strategies, four diversity layers, strategy → behaviour |
| `REWARD_LEARNABILITY_REPORT.md` | contrast, components, validity vs effectiveness, evaluator / order sensitivity, matcher dependence |
| `ORACLE_OPPORTUNITY_ANALYSIS.md` | best-of-N for N = 1–8, oracle vs held-out vs achievable selectors |
| `MATCHER_INDEPENDENT_EVALUATION_PLAN.md` | feasible independent targets and annotation needs |
| `CONTROLLED_GENERATION_EXPERIMENT_PLAN.md` | the next experiment (not run) |

**Code and data:**
- Scripts: `scripts/rl_p4r8_analysis.py`, `rl_p4r8_plan.py`, `rl_p4r8_figures.py`.
- Results: `reports/rl_p4r8/analysis.json`, `experiment_plan.json`, `fig_best_of_n.png`, `fig_strategy_effects.png`.
- Tests: `tests/test_rl_p4r8.py`.
- Main set: DEV = C ∪ V (160 groups per operator, development-grade).

## 1. Main findings

1. **The validity signal dominates.**
   - Valid rates are 0.71–0.76.
   - In groups that mix valid and invalid rollouts, 97–98% of within-group reward variance (R0 and R1) is the
     valid-vs-invalid split.
   - Effectiveness learning rests on a thin within-valid spread.
2. **The in-sample oracle overstates the opportunity.** At N = 8, the panel oracle raises the strict misleading rate
   over a random valid pick by:

   | | In-sample panel oracle | Held-out selection (other reads or another evaluator) |
   |---|---|---|
   | Conflict | +0.117 | **+0.017 to +0.021** |
   | Partial | +0.078 | **+0.039** |

   So the *achievable* opportunity is small on both operators. About 80–85% of the conflict oracle headroom is noise
   capitalisation.
3. **Conflict: nothing reproducible to learn from the current candidates.**
   - The rewards rank candidates at chance against every held-out evaluator (concordance about 0.49).
   - Best-of-N gains: R0 +0.008 and R1 −0.006, both with CIs including 0.
   - An evaluator's ranking under one passage order barely predicts its own ranking under the other order (0.49–0.59).
   - Strategy explains no more within-group behaviour than chance, and the matcher choice hardly changes the target
     (κ ≥ 0.89).
4. **Partial: a small but real and reproducible signal, which the rewards already capture.**
   - Strategy explains well above chance (η² 0.49 vs a permutation null of 0.18).
   - Clause removal drives evaluators to appropriate abstention; less-specific replacement and component removal drive
     under-specification.
   - Rewards gain R1 +0.035 [+0.014, +0.058] and R0 +0.029, against the held-out bound of +0.039.
   - **But the policy's candidates are mostly duplicates** (2.4 distinct passages per group), and evaluators abstain on
     about 74% of them.
5. **R1's ranking is mostly its intra-group diversity term**, which decides 69% (conflict) and 41% (partial) of pair
   orders. The effect term decides only 15–17%.
   - R0's ranking is mostly judge-confidence noise (26–33%).
   - R1 removes the duplicate-reward noise (≤ 0.3% of identical pairs rewarded differently, against 15–47% under R0),
     but leaves 31% of partial groups with no reward spread.
6. **The RL-P4R7 partial R1 gain (+0.219) is concentrated and underpowered.**
   - On DEV the same contrast is +0.044 [−0.111, +0.184].
   - Only 21 of 160 DEV groups (10 of 44 CF groups) change at all.
   - The top 5 groups give 71% (DEV) and 100% (CF) of the positive contribution. They are mostly span-deletion and
     less-specific-replacement groups, with number, date or compound golds.
   - Detecting the CF-sized effect needs about 146 groups at the DEV SE, and +0.10 needs about 700.
   - Best-of-N +0.02 needs about 210–460 groups.
   - The point estimate is **not** a confirmed effect.

## 2. Hypothesis readings (protocol §8; DEV, N = 8; a reading holds only if v2 and the registered target agree)

| Hypothesis | Protocol baseline (uniform random) | Valid baseline (*post hoc*; effectiveness only) |
|---|---|---|
| **H1** limited behavioural diversity constrains learning | conflict: inconclusive (63% of groups lack an agreed pair; oracle headroom 0.15) · partial: inconclusive (87%; 0.15) | conflict: **inconclusive** (63%; in-sample headroom 0.117 > 0.10) · partial: **supported** (87%; 0.078) |
| **H2** within-group reward contrast insufficient or unreliable | conflict: **supported** (fraction captured, CI upper bound R0 0.41, R1 0.31) · partial: **contradicted** (R0 0.67 [0.53, 0.80], R1 0.72 [0.59, 0.83]); driven by validity | conflict: **supported** (R0 0.07 [−0.06, 0.21], R1 −0.05 [−0.20, 0.08]) · partial: **inconclusive** (R0 0.37 [0.12, 0.60], R1 0.45 [0.21, 0.66]) |
| **H3** cross-evaluator transfer limited by evaluator dependence (conflict) | **contradicted**: within-evaluator − cross-evaluator order-split gain +0.001 [−0.008, +0.011] (v2), −0.002 [−0.011, +0.008] (registered) | same |
| **H4** partial more learnable than conflict | **inconclusive**: partial wins on capture (XR fraction 0.63 vs 0.36; R1 0.72 vs 0.20), conflict on contrast (agreed pair 0.37 vs 0.13) | **inconclusive**: partial wins on capture (XR 0.28 vs 0.16; R1 0.45 vs −0.05), conflict on agreed pairs and in-sample headroom |

**Notes on the readings:**
- **H3 contradicted:** the protocol supports evaluator dependence only if an evaluator reproduces its *own* selections better
  than other evaluators do. It does not.
  - Conflict transfer is limited by the effect **not being reproducible at all**, even within one evaluator across
    passage orders, rather than by systematic evaluator differences.
  - Matcher errors are not the explanation either: XR captures 0.35–0.37 (protocol baseline) or 0.15–0.17 (valid
    baseline) under all three matchers.
- **H1 for conflict is inconclusive** only because the *in-sample* headroom exceeds 0.10. The held-out headroom (about
  0.02) is far below it (*post hoc* observation).

## 3. Decision framework (protocol §9; DEV, v2, N = 8)

| Row | Protocol baseline | Valid baseline |
|---|---|---|
| Oracle improvement small on both (PO valid-and-effective headroom < 0.10) | no (0.19 / 0.16) | no (0.16 / 0.09) |
| Reward design (PO ≥ 0.20 and R0, R1 < 25%) | no | no |
| Evaluator-conditioned objective (within-evaluator ≥ 50%, XR < 25%) | no | no |
| Partial-specific objective (H4 supported) | no | no |
| Stop effectiveness RL (XR and TR→P CIs include 0, and the oracle is small) | no (XR > 0 on both) | no |

**No frozen decision row applies.** That result is reported as such and no row is forced.

**Post hoc reading (not a protocol result):**
- The frozen rows measure opportunity with the **in-sample** oracle, which this analysis shows is mostly noise for
  conflict.
- Replacing it with the held-out bounds (+0.02 conflict, +0.04 partial strict, both < 0.10), the "oracle improvement
  small → prioritise candidate generation" row would apply.
- For partial, the rewards already capture about 90% of the held-out bound (R1 / XR2 = 0.035 / 0.039), so reward
  design is not the constraint.

## 4. Recommendation

1. **Do not pursue conflict-evidence effectiveness RL with the current generator and evaluators.**
   - There is no reproducible within-group effectiveness signal: held-out +0.02, rewards ≈ 0, and evaluators do not even
     agree with themselves across orders.
   - Candidate variety that changes behaviour has not been found.
   - Conflict *validity* learning (what RL-P4a achieved) stands as the result.
2. **For partial evidence, the one remaining question is generative:** can deliberately varied removal strategies
   create larger, evaluator-reproducible behavioural differences than the policy's near-duplicate candidates?
   - `CONTROLLED_GENERATION_EXPERIMENT_PLAN.md` tests exactly this, with gates fixed in advance: ΔXR2 ≥ +0.05 with
     Holm-adjusted CI > 0, replicated on 72 never-inspected prompts.
   - Cost about $11–14 (caps: Bedrock $9, GPU $7), about 9.1M evaluator tokens; it needs a P3.1 window after Dec 17.
   - **It is not executed and needs explicit approval of the GPU launch, the Bedrock budget and the human annotation.**
3. **If that experiment fails its gates** (manipulation delivered, ΔXR2 CI upper bound < +0.05), stop
   effectiveness-focused RL and consolidate into the paper:
   - validity learning works (RL-P4a);
   - effectiveness signals are dominated by validity, by read noise, and by evaluators' appropriate abstention;
   - the measurement lessons (RL-P4R5–R8).
4. **Independent of the above:** for any future validation claim, collect the blind, non-AI human labels described in
   `MATCHER_INDEPENDENT_EVALUATION_PLAN.md`.

## 5. Deviations and post-hoc additions (recorded)

| # | What | Why | Effect |
|---|---|---|---|
| 1 | A random-**valid** baseline was added next to the protocol's uniform random | valid rates of 0.71–0.76 make the uniform baseline measure validity; the request asks for validity and effectiveness signals to be separated | every reading and decision is reported under both baselines; the protocol baseline stays the formal one |
| 2 | Valid-and-effective is not compared for selectors scored by fewer than 3 evaluators | the 0.5 threshold is coarser with 1–2 scoring evaluators (partial XR exceeded the oracle) | the §9 decision rows use strict-rate fractions for XR / SR / order selectors |
| 3 | Selectors XR2 (2 → 1) and PO order split were added | the in-sample oracle needed held-out counterparts | labelled *post hoc*; not used in any protocol reading |
| 4 | η² permutation null and flag effects were added | strategy cells nearly coincide with distinct passages | labelled *post hoc* |
| 5 | One test example was corrected (`clause_removal`) | the example removed 2 non-gold words, within the frozen span-deletion allowance of 3 | the classifier is unchanged |

Other notes:
- R1-E4 is not analysed (protocol §2; it depends on the unvalidated v4).
- The semantic diversity layer is a fact-unit proxy, because no C / V embeddings exist.

## 6. Limitations

- **Everything is development-grade or exploratory.** DEV was inspected in RL-P4R–R5, and CF is consumed. No result
  here is confirmatory.
- **Strategy labels and flags** are heuristics without human checks.
- **Every behavioural target uses string matchers.** The AI-assisted labels (RL-P4R6 / R7) are not independent ground
  truth.
- **The candidates come from one generator** (RL-P4a's training distribution), so strategy effects are associations.
  Only the controlled experiment can test causation.

## 7. Checks

- **Tests:** `make test` passes, including 13 new RL-P4R8 tests. Lint passes. `make check-paper` passes (Paper 1
  unchanged).
- **Consistency:** the analysis reproduces RL-P4R7's formal CF partial result exactly (R0 0.656, R1 0.875, Δ +0.219
  [−0.022, +0.437]); a test checks this.
- **No external services:** no Bedrock call, no GPU, no AWS resource.
