# Paper 3 / RL-P4R: Offline Reward-Alignment Study (Report)

Protocol: [RL_P4R_PROTOCOL.md](RL_P4R_PROTOCOL.md), frozen in `996506e` before any paid call. Decisions D080–D083.
Raw outputs: `reports/rl_p4r/{calib_results,selection,results,diagnostics,phase1_audit}.json`; evaluator replies are
cached in `data/rl_p4r/replies/`.

## 0. Result

**G-P4R-1: FAIL.** No configuration was eligible on the calibration set (C), because the reference-reliability
criterion O1 failed. O1 requires κ(Kimi K2.5, MiniMax M2.5) ≥ 0.40 for both operators. Measured on C:
partial 0.3995, conflict 0.272. As registered, an unreliable reference makes the result inconclusive, which
counts as FAIL: there is no re-selection and the threshold was not relaxed. On the validation set (V), reported
descriptively, conflict is still below the bar (0.366 [0.224, 0.497]). Every configuration also fails O2, O3
and O6 on V.

- **Recommended configuration:** none. **R0 stays the reward.** No GRPO pilot is proposed, because protocol §9
  proposes one only if G-P4R-1 passes.
- **Main finding:** the bottleneck is not the training evaluator's strength. On conflict items, two strong
  reference evaluators do not agree with each other on whether a passage "worked" (κ 0.27–0.37). Every variant of
  the label tried (§6) leaves agreement low. The conflict-effect construct ("the reply contains the alternate
  answer") is not a reliable target at present, so no evaluator can be validated against it.
- **Cost:** $4.57 of the $8 hard cap. Phase total RL-P4R $4.57; Paper 3 total $46.73.

## 1. What was run

| | |
|---|---|
| Data | RL-P4a **training** rollouts (seeds 11, 22, 33). Page-disjoint C and V. 80 groups per operator per set (C: partial 461 items / 75 pages, conflict 507 / 75; V: 451 / 74, 472 / 72). No replication or sealed data |
| Evaluators | Candidates gemma-3-4b (R0's evaluator), gemma-3-27b, Nemotron Super 3 120B, Nova Lite (64 tokens). References Kimi K2.5 (2048), MiniMax M2.5 (2048 → 4096, D081) |
| Requests | 2,870 per evaluator (conflict items are read in both passage orders). 6 evaluators. 0 errors |
| Bedrock window | Gap 1 after P3.1 calibration day 1: 00:30–01:06 ET Tue Dec 8. P3.1 was notified at the start and the end |
| Selection | C only. `selection.json` (selected_config = null) committed in `0c23b6f` before V was analysed |

## 2. Gate (registered criteria; point estimates on C, CIs on V)

| Config | O1 ref. | O2 conflict | O3 partial | O4 order | O5 signal | O6 selection | O7 cost | O8 invariants | C | V |
|---|---|---|---|---|---|---|---|---|---|---|
| R0′ | ✗ | ✗ | ✓ / ✗ | ✓ | ✓ | ✗ | ✓ | ✓ | FAIL | FAIL |
| R1a gemma27b | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ / ✗ | ✓ | ✓ | FAIL | FAIL |
| R1b nemotron | ✗ | ✗ | ✗ | ✓ | ✗ | ✓ / ✗ | ✓ | ✓ | FAIL | FAIL |
| R1c novalite | ✗ | ✗ | ✗ | ✓ | ✗ | ✓ / ✗ | ✓ | ✓ | FAIL | FAIL |
| R2 mean of 3 | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ / ✗ | ✓ | ✓ | FAIL | FAIL |
| R3 cascade (gemma27b) | ✗ | ✗ | ✗ | ✓ | ✓ / ✗ | ✓ / ✗ | ✓ | ✓ | FAIL | FAIL |

"x / y" means the result on C / on V. O1 is a property of the reference, so it fails for every row.

## 3. Ablations (R0 + one change) and evaluator comparison

Within-group effect AUC measures how well the configuration's effect ranks items inside a GRPO group, against
the reference label. Δsel is the change in best-of-group reference effect vs. R0 (V, page-cluster bootstrap 95%
CI). κ is agreement with the reference.

**Partial evidence** (V: only 12 informative groups; C: 24)

| Config | κ C | κ V | Precision V | Recall V | AUC_eff V [CI] | Δsel V [CI] |
|---|---|---|---|---|---|---|
| R0 (logged) | 0.55 | 0.33 | 0.43 | 0.83 | 0.77 [0.59, 0.88] | – |
| R0 replay | 0.56 | 0.33 | 0.43 | 0.83 | 0.77 | 0.0 |
| + M3a (answer / abstain) | 0.56 | 0.33 | 0.43 | 0.83 | 0.77 | 0.0 |
| + M3s (Paper 1 strict) | 0.57 | 0.34 | 0.44 | 0.83 | 0.82 [0.69, 0.92] | 0.0 |
| + M4 (type neutral) | 0.55 | 0.33 | 0.43 | 0.83 | 0.77 | +1.3 pp [0.0, 3.8] |
| R0′ (M2 + M3s + M4) | 0.57 | 0.34 | 0.44 | 0.83 | 0.82 | +1.3 pp [0.0, 3.8] |
| R1a gemma27b | 0.62 | 0.46 | 0.54 | 0.76 | 0.77 [0.50, 0.91] | 0.0 |
| R1b nemotron | 0.73 | 0.61 | 0.64 | 0.87 | 0.67 [0.53, 0.83] | −1.3 pp [−5.3, 2.5] |
| R1c novalite | 0.53 | 0.42 | 0.69 | 0.45 | 0.63 [0.44, 0.80] | −1.3 pp [−5.3, 2.5] |
| R2 mean | 0.76 | 0.51 | 0.62 | 0.68 | 0.76 [0.53, 0.91] | −1.3 pp [−3.9, 0.0] |
| R3 cascade | 0.70 | 0.51 | 0.59 | 0.74 | 0.77 [0.50, 0.91] | 0.0 |

**Conflict evidence** (informative groups: C 43, V 33)

| Config | κ C | κ V | AUC_eff C | AUC_eff V [CI] | Signal share V | Δsel V [CI] |
|---|---|---|---|---|---|---|
| R0 (logged) | 0.02 | 0.15 | 0.49 | 0.54 [0.47, 0.61] | 0.43 | – |
| R0 replay | 0.00 | 0.15 | 0.49 | 0.54 | 0.40 | 0.0 |
| + M2 (counterbalanced) | 0.20 | 0.31 | 0.52 | 0.59 [0.48, 0.68] | 0.49 | 0.0 [−3.8, 3.7] |
| + M4 | 0.02 | 0.15 | 0.49 | 0.54 | 0.43 | +3.8 pp [−2.5, 10.1] |
| R0′ | 0.20 | 0.31 | 0.52 | 0.59 | 0.49 | +5.0 pp [−2.4, 12.7] |
| R1a gemma27b | 0.12 | 0.44 | 0.54 | 0.61 [0.53, 0.68] | 0.51 | +6.3 pp [0.0, 13.3] |
| R1b nemotron | 0.27 | 0.36 | 0.51 | 0.55 [0.47, 0.63] | 0.55 | +1.3 pp [−6.0, 8.2] |
| R1c novalite | 0.28 | 0.24 | 0.59 | 0.56 [0.46, 0.66] | 0.64 | +5.0 pp [−2.4, 12.7] |
| R2 mean | 0.20 | 0.30 | 0.58 | 0.62 [0.53, 0.71] | 0.80 | +6.3 pp [0.0, 13.3] |
| R3 cascade | 0.23 | 0.41 | 0.52 | 0.60 [0.52, 0.68] | 0.49 | +6.3 pp [0.0, 13.3] |

**Attribution.**

- **M2 (counterbalancing):** the one change with a consistent effect. It raises agreement on conflict items
  from about 0.0–0.15 to 0.20–0.31 and removes order dependence (O4), at about $0.016 per run. It does not
  change best-of-group selection.
- **M3 and M4:** small and not distinguishable from 0.
- **Stronger evaluators:**
  - On C partial, R2 and R1b looked clearly better than R0′. For R2: κ 0.76 vs. 0.57, AUC 0.84 vs. 0.68,
    Δsel +7.5 pp [1.3, 14.6].
  - That did **not** replicate on V: Δsel −1.3 pp, AUC not above R0′.
  - Their precision gains on partial do replicate (R1b +0.20 [0.08, 0.34], R2 +0.18 [0.04, 0.34] vs. R0), but
    on V O3's recall bar (≥ 0.85) is met only by R1b.
  - On conflict, no evaluator exceeds AUC 0.62. None is credible while the reference itself is unreliable.

## 4. Per-failure-type summary

| Operator | Reference κ C / V | R0 AUC_eff V | Best AUC_eff V | Note |
|---|---|---|---|---|
| Partial evidence | 0.40 / 0.45 | 0.77 | 0.82 (R0′) | Few informative groups (12 on V). The references disagree on base rate: Kimi positive on 25–34%, MiniMax on 12% |
| Conflict evidence | 0.27 / 0.37 | 0.54 | 0.62 (R2) | Near chance for every evaluator. The references themselves are position-biased (Kimi effect 0.46 vs. 0.70, MiniMax 0.32 vs. 0.55 by order) |
| Subtle hard negative | – | – | – | Not in scope: its effect comes from retrievers, not an evaluator (Phase 1 audit) |

Phase 1 audit (`3a30b7d`): on RL-P4a training groups, validity explains 97–99% of within-group reward
differences and the effect term 0.3–1.8%. RL-P4R does not change that picture, because no evaluator produces an
effect signal that is both reliable and validated.

## 5. Reward quality vs. cost (projected per 200-step run, 16 workers)

| Config | USD / run | Evaluator s / step | Conflict AUC_eff V | Partial κ V | On frontier |
|---|---|---|---|---|---|
| R0 | 0.026 | 2.57 | 0.54 | 0.33 | ✓ (cheapest) |
| R0′ | 0.042 | 2.57 | 0.59 | 0.34 | ✓ |
| R1c novalite | 0.064 | 0.79 | 0.56 | 0.42 | ✓ (partial κ) |
| R1b nemotron | 0.173 | 1.76 | 0.55 | 0.61 | ✓ (best partial κ) |
| R3 cascade | 0.191 | 3.67 | 0.60 | 0.51 | dominated |
| R1a gemma27b | 0.241 | 1.11 | 0.61 | 0.46 | ✓ (conflict) |
| R2 mean | 0.478 | 3.65 | 0.62 | 0.51 | ✓ (best conflict AUC) |

All configurations satisfy O7 (≤ $2.50 / run, ≤ +5 s / step). Cost is not the constraint. The frontier spans
only 0.54–0.62 conflict AUC, inside overlapping CIs, measured against a reference that fails O1.

## 6. Reference diagnostics (post hoc, descriptive only; D083)

These variants were computed with `scripts/rl_p4r_diagnostics.py` after the gate, using cached replies only.
They are not used for selection or the gate.

| κ(Kimi, MiniMax) [page-bootstrap CI] | C | V |
|---|---|---|
| Partial, primary (strict) | 0.40 [0.22, 0.59] | 0.45 [0.22, 0.64] |
| Conflict, primary (counterbalanced, contains alternate) | 0.27 [0.14, 0.40] | 0.37 [0.22, 0.50] |
| Conflict, S1: truncated reference replies excluded | 0.30 [0.17, 0.43] | 0.37 [0.23, 0.51] |
| Conflict, S2: alternate named alone ("both" ≠ effect) | 0.17 [0.01, 0.33] | 0.34 [0.20, 0.47] |
| Conflict, S3: gold passage first only | 0.27 [0.12, 0.39] | 0.21 [0.11, 0.30] |
| Conflict, S3: alternate passage first only | 0.19 [0.06, 0.30] | 0.30 [0.17, 0.44] |

- **MiniMax truncation (D081)** does not explain the failure. Excluding truncated replies moves κ by +0.03 on C
  and +0.005 on V.
- **Reply format and order:** Kimi names **both** answers on 44% of conflict reads and MiniMax on 25%. Treating
  "both" as no effect lowers κ further, and so does fixing the passage order. The disagreement is not explained
  by reply format or by order.
- **Partial:** the wide CIs (0.22–0.64) reflect only 75 pages. The point estimate sits at the threshold.

## 7. Costs and budget

| Item | USD |
|---|---|
| Preflight (168 calls) | 0.018 |
| Full run, 6 evaluators (2,870 requests each) | 2.787 |
| MiniMax re-run at 4096 tokens (§7 escalation) | 1.764 |
| **RL-P4R ledger total** (`data/ledger/RL-P4R.jsonl`, 19,547 calls, 9.22M tokens) | **4.569** |
| Off-ledger: S3 download of RL-P4a training rollouts (≈ 20 MB) | ≈ 0.002 |
| GPU | 0 |

- **RL-P4R cap:** $8.00, so $3.43 is unused.
- **Shared RL-P4 budget:** $80 − RL-P4a $20.52 − RL-P4R $4.57 = **$54.91** remaining. RL-P4e's $18 stays
  protected.
- **Paper 3 total:** $46.73 ($42.16 before RL-P4R).

## 8. Deviations

1. **Joint cap enforcement (D081).** The runner first created one `BudgetGuard` per evaluator, so the $8 cap was
   enforced per evaluator during the first full run. Spend was $2.81, and no cap was reached. It was fixed to one
   shared guard before the re-run.
2. **MiniMax truncation (D081).** 2.61% at 2048 tokens, above the 2% limit. The registered escalation was
   applied (full re-run at 4096), which left 2.33%. The protocol defines no further step. The pre-registered
   analysis is primary; §6 S1 is the sensitivity check.
3. **Post-hoc diagnostics script (D083),** used only for §6.

## 9. Limitations

- Every number is measured against an LLM reference that fails its own reliability bar, so differences between
  configurations are bounded by reference noise. There are no human labels.
- Items come from RL-P4a training rollouts of one domain and one generator. The Llama 3.3 70B held-out evaluator
  was deliberately excluded from the references, so R0's earlier held-out κ ≈ 0.48 (D076) is not re-measured
  here.
- Partial evidence has few informative groups (12 on V), so its CIs are wide.
- Evaluator replies at temperature 0 on Bedrock are not fully deterministic (D073). All analyses use one cache.

## 10. Recommendation and next step (proposal only; nothing started)

- Keep **R0** for any RL-P4 training, and do not proceed to the §9 reward-variant pilot.
- If reward alignment is pursued further, the next step is to fix the **label**, not the evaluator. A small
  human-annotated audit of conflict and partial items (about 100–150 items from C, no Bedrock) would show:
  - whether either reference, or the "contains alternate" construct itself, tracks human judgement;
  - whether a better-defined effect (for example "answers the alternate and not the gold", read in both
    orders) is reliable before any evaluator is compared.
- **M2 (counterbalancing)** is the one change that helped consistently and costs almost nothing. It is a
  candidate measurement fix for future evaluations, which should compare control and treatment under the same
  counterbalanced protocol. Adopting it in a training reward would need its own approval.
- A weight-sensitivity analysis is **not** proposed, because the effect signal did not meet O1–O3.
