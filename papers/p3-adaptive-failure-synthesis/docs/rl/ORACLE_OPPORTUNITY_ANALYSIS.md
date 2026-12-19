# Paper 3 / RL-P4R8: Oracle Best-of-N and Opportunity Analysis

**Status:**
- Offline (CPU, cached data, $0). Rules come from `RL_P4R8_PROTOCOL.md` §6 (D100).
- DEV is the main set; CF is exploratory.
- Selectors marked *post hoc* were added after the first run and are not part of the protocol.

**Outputs:** `reports/rl_p4r8/analysis.json` (keys `*.best_of_n.<target>.<N>`) and
`reports/rl_p4r8/fig_best_of_n.png`.

## 1. Method

- **Groups.** Each group's 8 RL-P4a rollouts. For each N ∈ {1, 2, 4, 8}, every N-subset is enumerated exactly, so
  there is no sampling noise from subset draws.
- **Invalid picks.** Invalid rollouts have no reads; picking one scores 0 on every behavioural outcome.
- **CIs.** Page-cluster bootstrap, 2,000 reps.

**Two random baselines:**

| Baseline | Definition | What a gain over it measures |
|---|---|---|
| **Protocol** (uniform) | uniform over all rollouts | validity *and* effectiveness |
| **Valid** (*post hoc*) | uniform over valid rollouts | effectiveness only |

The valid rate is 0.71–0.76, so the protocol baseline mixes in a large validity gain that any reward with invalid
penalties captures. The user asked for validity-driven and effectiveness-driven signal to be kept apart, so both are
reported, with the valid baseline first.

**Selectors** (all model selectors choose among valid candidates):

| Selector | Picks by | Scored by | Kind |
|---|---|---|---|
| R0, R1 | reward | panel | achievable (the training reward) |
| TR→P | training evaluator (gemma-3-4b) cached reads | panel | achievable, single cheap evaluator |
| XR | 1 panel evaluator | other 2 | achievable, cross-evaluator |
| **XR2** (*post hoc*) | 2 panel evaluators | the 3rd | **held-out** multi-evaluator bound |
| **PO order split** (*post hoc*; conflict) | panel, order A | panel, order B | **held-out** reproducibility bound |
| Within-evaluator / cross-evaluator order split (conflict) | evaluator r, order A | r / others, order B | reproducibility ceiling |
| SR oracle | 1 evaluator | same evaluator | **in-sample, optimistic** |
| PO oracle | panel | panel | **in-sample, optimistic** |

**Valid-and-effective** ("effective" = scored strict ≥ 0.5) is comparable only between selectors scored by the full
panel. With 1 or 2 scoring evaluators, the 0.5 threshold is coarser and inflates the rate. For XR, XR2, SR and the order
splits, **compare strict rate only** (recorded deviation).

## 2. Results at N = 8 (DEV, v2 target)

### 2.1 Levels

| | Conflict | Partial |
|---|---|---|
| Random (protocol): validity / strict | 0.765 / 0.125 | 0.713 / 0.151 |
| Random (valid): strict / valid-and-effective / abstention | 0.161 / 0.122 / 0.087 | 0.224 / 0.205 / **0.743** |
| PO oracle: strict / valid-and-effective / abstention | 0.278 / 0.281 / 0.075 | 0.302 / 0.294 / 0.664 |

Effectiveness conditional on validity equals the strict rate here, because every selector picks a valid candidate
whenever one exists (validity 1.0 at N = 8 for every model selector).

### 2.2 Strict-rate gain over a random **valid** pick [95% CI], and fraction of the in-sample PO headroom

| Selector | Conflict gain | Conflict fraction of PO | Partial gain | Partial fraction of PO |
|---|---|---|---|---|
| R0 | +0.008 [−0.007, +0.024] | 0.07 [−0.06, 0.21] | +0.029 [+0.008, +0.052] | 0.37 [0.12, 0.60] |
| R1 | −0.006 [−0.022, +0.010] | −0.05 [−0.20, 0.08] | **+0.035 [+0.014, +0.058]** | 0.45 [0.21, 0.66] |
| TR→P | +0.001 [−0.008, +0.010] | 0.01 | +0.024 [+0.009, +0.041] | 0.30 |
| XR (1 → 2) | +0.019 [+0.007, +0.033] | 0.16 | +0.022 [+0.010, +0.036] | 0.28 |
| **XR2 held-out (2 → 1)** | **+0.021 [+0.003, +0.042]** | 0.18 | **+0.039 [+0.019, +0.061]** | 0.50 |
| **PO order split (A → B)** | **+0.017 [+0.002, +0.033]** | 0.14 | — | — |
| Within-evaluator order split | +0.009 [0.000, +0.019] | 0.08 | — | — |
| Cross-evaluator order split | +0.008 [+0.001, +0.017] | 0.07 | — | — |
| SR oracle (in-sample) | +0.152 | 1.30 | +0.078 | 1.00 |
| **PO oracle (in-sample)** | **+0.117 [+0.098, +0.136]** | 1 | **+0.078 [+0.055, +0.103]** | 1 |

Gain against the **protocol** baseline (validity included), strict rate:

| | Conflict | Partial |
|---|---|---|
| PO | +0.152 | +0.151 |
| R0 | +0.044 (fraction 0.29 [0.17, 0.41]) | +0.102 (0.67 [0.53, 0.80]) |
| R1 | +0.030 (0.20 [0.07, 0.31]) | +0.108 (0.72 [0.59, 0.83]) |

Most of the reward's apparent capture on partial, against this baseline, is validity.

### 2.3 By N (strict gain over a random valid pick; DEV, v2)

| N | Conflict R0 / R1 / XR2 / PO | Partial R0 / R1 / XR2 / PO |
|---|---|---|
| 2 | −0.002 / −0.002 / +0.006 / +0.032 | +0.005 / +0.007 / +0.008 / +0.015 |
| 4 | +0.000 / −0.003 / +0.011 / +0.071 | +0.014 / +0.019 / +0.020 / +0.041 |
| 8 | +0.008 / −0.006 / +0.021 / +0.117 | +0.029 / +0.035 / +0.039 / +0.078 |

The figure `fig_best_of_n.png` plots these curves.

## 3. Interpretation

1. **The in-sample panel oracle overstates the opportunity, especially for conflict.**
   - Conflict: the PO oracle gains +0.117, but selections reproduced on held-out reads gain only **+0.017 to +0.021**:
     on the other passage order (PO order split) or on a held-out evaluator (XR2).
   - So about 80–85% of the in-sample conflict headroom is noise capitalisation: picking the candidate that happened
     to mislead on these particular reads.
   - Partial: XR2 keeps half of the oracle gain (+0.039 of +0.078). Partial has no second order, so its in-sample
     share cannot be split further.
2. **Achievable opportunity is small on both operators.** At N = 8, held-out selection adds about **+0.02 (conflict)
   and +0.04 (partial)** to the strict misleading rate over a random valid candidate.
3. **Conflict: the rewards capture none of it.**
   - R0 +0.008 and R1 −0.006, with CIs including 0.
   - Even the training evaluator's own reads (TR→P) carry nothing that transfers.
4. **Partial: the rewards capture about as much as the held-out bound.**
   - R1 +0.035 and R0 +0.029, against XR2 +0.039.
   - So for partial, reward design is not the binding constraint; the small opportunity is.
5. **Evaluator dependence versus noise (conflict).**
   - Selecting on evaluator r's order-A reads predicts r's own order-B reads (+0.009) no better than other evaluators'
     order-B reads (+0.008). The difference is +0.001 [−0.008, +0.011].
   - Cross-evaluator transfer is limited by **low reproducibility of the effect itself** (order and read noise), not by
     evaluators disagreeing systematically.
6. **CF (exploratory)** gives the same picture:
   - conflict: R0 / R1 ≈ 0; XR2 and PO order split ≈ +0.02;
   - partial: R1 +0.077 [+0.033, +0.131], R0 +0.055, XR2 +0.049, PO +0.108 (44 groups).
   - On CF, R1 exceeds the held-out bound. The bound and R1 have overlapping CIs, and CF is consumed.

## 4. Abstention and other outcomes

- Partial evaluators abstain on about 74% of valid candidates. Every selector that raises the strict rate does so by
  lowering abstention (0.74 → 0.66 at the PO oracle).
- In partial evidence, abstention is the *appropriate* behaviour when the answer was removed. So "effectiveness"
  here means "induces an incorrect specific answer instead of appropriate abstention".
- That ceiling is low because capable evaluators mostly behave appropriately.
