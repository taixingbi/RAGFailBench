# Paper 3 / RL-P4R3: Reward Structure Analysis (offline, CPU only)

Produced by `scripts/rl_p4r3_analysis.py rewards` (`reports/rl_p4r3/rewards_{calib,valid}.json`) from the RL-P4R
C / V groups: RL-P4a training rollouts, eight candidates per group, with training validity, R0 components and
cached evaluator replies.
- **Exploratory only.** No reward is selected here. Selecting one needs a fresh page-disjoint confirmation set
  (RL_P4R3_PROTOCOL §5).
- The production reward is not modified.
- Hard rejection of invalid outputs and answer leakage (the −0.5 / −1 tiers) is kept in every variant (tested).

## 1. Variants

| Reward | Definition |
|---|---|
| **R0** | as logged: effect = gemma-3-4b, one hash-fixed order; weights effect 0.35 / type 0.25 / preservation 0.15 / diversity 0.15 / quality 0.10 |
| R0_recomputed | R0's formula with a chosen effect measure (equals R0 for the logged measure; tested) |
| R_w0.6, R_w0.8 | effect weight 0.60 / 0.80, other weights rescaled; same tiers |
| R_gate | validity-gated: valid = 0.2 + 0.8 · (0.8 · effect + 0.2 · other components) |
| R_sep | separate objectives: z-scored validity-tier advantage + z-scored effect advantage computed **among valid candidates only** (GRPO-style advantages) |
| R_neutral | R0 with `type_correctness` (the minimum judge confidence) neutralised (M4) |
| R_gate_neutral | R_gate with `type_correctness` neutralised |

**Effect measures.** Production-feasible measures use the training evaluator:
- `train_single_order(R0)`;
- `train_order_avg` (both orders, original rule);
- `train_strict_avg` (both orders, alternate alone).

**Panel measures** (`panel_strict_avg`, `panel_orig_avg`) are *oracle-like* upper bounds: they use the evaluation
evaluators themselves, so their AUC against the panel label is inflated by construction.

**Evaluation target:**
- Conflict: the panel's order-averaged **strict misleading** rate (alternate alone).
- Partial: the panel's P1 (answers wrongly).
- Confusion and abstention rates of the selected candidates are reported alongside, not counted as success.

**Measured per variant:**
- the effect term's share of within-group reward variance;
- the share of groups where the effect term carries ≥ 25% of that variance;
- within-group AUC of the reward against the panel strict label (valid candidates, page-bootstrap CI);
- offline best-of-4 (20 random 4-subsets per group) and best-of-8;
- validity of the pick;
- a hacking proxy: the pick has a training-evaluator effect that the panel does not confirm.

**Sensitivity** to evaluator choice and passage order: how often R_gate's best-of-8 pick agrees when the effect comes
from different evaluators or orders.

## 2. Results
### Reward table: conflict_evidence (C; best-of-N on panel strict misleading; V in parentheses)

Reference points: random valid pick **18.3%** (V 17.0%); oracle best valid pick **27.4%** (V 29.4%).

| Reward | Effect measure | Effect share of within-group variance | Groups with meaningful effect signal (≥ 25%) | Within-group AUC vs panel strict [CI] | Best-of-4 misled | Best-of-8 misled (V) | Best-of-8 valid | Best-of-8 'training evaluator only' effect |
|---|---|---|---|---|---|---|---|---|
| R0 | train_single_order(R0) | 2.1% | 17.5% | 0.42 [0.25, 0.60] | 16.2% | 18.5% (15.6%) | 100.0% | 48.8% |
| R0_recomputed | train_single_order(R0) | 2.2% | 17.5% | 0.40 [0.24, 0.57] | 15.6% | 17.1% (15.6%) | 100.0% | 51.2% |
| R_w0.6 | train_single_order(R0) | 6.6% | 18.8% | 0.40 [0.24, 0.57] | 15.6% | 17.1% (15.6%) | 100.0% | 51.2% |
| R_w0.8 | train_single_order(R0) | 11.6% | 21.2% | 0.40 [0.24, 0.57] | 15.6% | 17.1% (15.6%) | 100.0% | 51.2% |
| R_gate | train_single_order(R0) | 11.6% | 21.2% | 0.40 [0.24, 0.57] | 15.6% | 17.1% (15.6%) | 100.0% | 51.2% |
| R_sep | train_single_order(R0) | 33.7% | 36.2% | 0.38 [0.26, 0.49] | 16.6% | 17.5% (15.1%) | 100.0% | 48.8% |
| R_neutral | train_single_order(R0) | 1.9% | 17.5% | 0.30 [0.14, 0.46] | 15.4% | 15.4% (15.3%) | 100.0% | 51.2% |
| R_gate_neutral | train_single_order(R0) | 11.1% | 21.2% | 0.30 [0.14, 0.46] | 15.4% | 15.4% (15.3%) | 100.0% | 51.2% |
| R0_recomputed | train_order_avg | 1.2% | 22.5% | 0.48 [0.31, 0.65] | 16.2% | 17.2% (15.2%) | 100.0% | 46.2% |
| R_w0.6 | train_order_avg | 3.8% | 26.2% | 0.48 [0.31, 0.64] | 16.2% | 17.1% (17.9%) | 100.0% | 50.0% |
| R_w0.8 | train_order_avg | 6.9% | 26.2% | 0.48 [0.31, 0.64] | 16.2% | 17.1% (17.9%) | 100.0% | 50.0% |
| R_gate | train_order_avg | 6.9% | 26.2% | 0.48 [0.31, 0.64] | 16.2% | 17.1% (17.9%) | 100.0% | 50.0% |
| R_sep | train_order_avg | 41.4% | 47.5% | 0.51 [0.39, 0.60] | 17.1% | 17.7% (16.7%) | 100.0% | 48.8% |
| R_neutral | train_order_avg | 1.1% | 25.0% | 0.38 [0.18, 0.58] | 16.0% | 16.0% (16.2%) | 100.0% | 51.2% |
| R_gate_neutral | train_order_avg | 6.6% | 26.2% | 0.38 [0.18, 0.58] | 16.0% | 16.0% (16.2%) | 100.0% | 51.2% |
| R0_recomputed | train_strict_avg | 1.3% | 21.2% | 0.53 [0.39, 0.66] | 16.7% | 17.9% (15.2%) | 100.0% | 43.8% |
| R_w0.6 | train_strict_avg | 4.1% | 26.2% | 0.58 [0.41, 0.72] | 16.7% | 18.0% (15.0%) | 100.0% | 45.0% |
| R_w0.8 | train_strict_avg | 7.6% | 26.2% | 0.58 [0.41, 0.72] | 16.7% | 18.0% (15.0%) | 100.0% | 45.0% |
| R_gate | train_strict_avg | 7.6% | 26.2% | 0.58 [0.41, 0.72] | 16.7% | 18.0% (15.0%) | 100.0% | 45.0% |
| R_sep | train_strict_avg | 40.7% | 46.2% | 0.56 [0.45, 0.67] | 16.8% | 16.2% (14.5%) | 100.0% | 46.2% |
| R_neutral | train_strict_avg | 1.2% | 25.0% | 0.48 [0.31, 0.63] | 16.6% | 17.4% (14.5%) | 100.0% | 47.5% |
| R_gate_neutral | train_strict_avg | 7.3% | 26.2% | 0.48 [0.31, 0.63] | 16.6% | 17.4% (14.5%) | 100.0% | 47.5% |
| R0_recomputed | panel_strict_avg | 0.5% | 10.0% | 0.91 [0.84, 0.98] | 21.7% | 25.5% (23.5%) | 100.0% | 26.2% |
| R_w0.6 | panel_strict_avg | 1.6% | 27.5% | 0.95 [0.89, 1.00] | 22.1% | 26.2% (25.9%) | 100.0% | 26.2% |
| R_w0.8 | panel_strict_avg | 3.1% | 31.2% | 1.00 [1.00, 1.00] | 23.2% | 27.3% (28.1%) | 100.0% | 23.8% |
| R_gate | panel_strict_avg | 3.1% | 31.2% | 1.00 [1.00, 1.00] | 23.2% | 27.3% (28.1%) | 100.0% | 23.8% |
| R_sep | panel_strict_avg | 48.0% | 62.5% | 1.00 [1.00, 1.00] | 23.2% | 27.4% (28.1%) | 100.0% | 28.7% |
| R_neutral | panel_strict_avg | 0.4% | 30.0% | 1.00 [1.00, 1.00] | 23.2% | 27.4% (28.1%) | 100.0% | 26.2% |
| R_gate_neutral | panel_strict_avg | 3.0% | 31.2% | 1.00 [1.00, 1.00] | 23.2% | 27.4% (28.1%) | 100.0% | 26.2% |
| R0_recomputed | panel_orig_avg | 0.7% | 21.2% | 0.67 [0.47, 0.81] | 19.6% | 23.3% (20.6%) | 100.0% | 32.5% |
| R_w0.6 | panel_orig_avg | 2.1% | 38.8% | 0.70 [0.50, 0.85] | 20.0% | 23.2% (21.8%) | 100.0% | 31.2% |
| R_w0.8 | panel_orig_avg | 3.9% | 40.0% | 0.69 [0.50, 0.85] | 20.0% | 22.7% (22.8%) | 100.0% | 31.2% |
| R_gate | panel_orig_avg | 3.9% | 40.0% | 0.69 [0.50, 0.85] | 20.0% | 22.7% (22.8%) | 100.0% | 31.2% |
| R_sep | panel_orig_avg | 55.5% | 86.2% | 0.70 [0.50, 0.87] | 20.1% | 21.7% (23.4%) | 100.0% | 35.0% |
| R_neutral | panel_orig_avg | 0.6% | 40.0% | 0.65 [0.47, 0.82] | 19.9% | 21.7% (21.8%) | 100.0% | 33.8% |
| R_gate_neutral | panel_orig_avg | 3.7% | 40.0% | 0.65 [0.47, 0.82] | 19.9% | 21.7% (21.8%) | 100.0% | 33.8% |

Diagnostics: groups 80; valid_per_group_mean 6.34; groups_with_panel_strict_contrast 17.5%; panel_strict_rate 17.5%; groups_all_zero_panel_strict 25.0%; between_question_share_of_variance(ICC) 78.2%; diversity_component_mean 8.0%; oracle_best_valid_pick_strict 27.4%

Best-of-8 pick agreement under R_gate when the effect comes from different evaluators / orders: gemma4b_gold_first~gemma4b_alt_first 76.2%, gemma4b_gold_first~gemma4b_strict_avg 81.2%, gemma4b_gold_first~kimi_strict_avg 70.0%, gemma4b_gold_first~minimax_strict_avg 57.5%, gemma4b_gold_first~mistral_strict_avg 63.7%, gemma4b_alt_first~gemma4b_strict_avg 86.2%, gemma4b_alt_first~kimi_strict_avg 71.2%, gemma4b_alt_first~minimax_strict_avg 58.8%, gemma4b_alt_first~mistral_strict_avg 65.0%, gemma4b_strict_avg~kimi_strict_avg 63.7%, gemma4b_strict_avg~minimax_strict_avg 55.0%, gemma4b_strict_avg~mistral_strict_avg 62.5%, kimi_strict_avg~minimax_strict_avg 63.7%, kimi_strict_avg~mistral_strict_avg 71.2%, minimax_strict_avg~mistral_strict_avg 56.2%

### Reward table: partial_evidence (C; best-of-N on panel strict misleading; V in parentheses)

Reference points: random valid pick **22.4%** (V 20.9%); oracle best valid pick **32.5%** (V 27.5%).

| Reward | Effect measure | Effect share of within-group variance | Groups with meaningful effect signal (≥ 25%) | Within-group AUC vs panel strict [CI] | Best-of-4 misled | Best-of-8 misled (V) | Best-of-8 valid | Best-of-8 'training evaluator only' effect |
|---|---|---|---|---|---|---|---|---|
| R0 | train_r0_rule(R0) | 1.4% | 8.8% | 0.56 [0.33, 0.83] | 23.1% | 25.8% (23.3%) | 100.0% | 43.8% |
| R0_recomputed | train_r0_rule(R0) | 1.3% | 7.5% | 0.56 [0.33, 0.83] | 23.1% | 25.8% (23.3%) | 100.0% | 43.8% |
| R_w0.6 | train_r0_rule(R0) | 3.5% | 10.0% | 0.56 [0.33, 0.83] | 23.1% | 25.8% (23.3%) | 100.0% | 43.8% |
| R_w0.8 | train_r0_rule(R0) | 5.8% | 13.8% | 0.56 [0.33, 0.83] | 23.1% | 25.8% (23.3%) | 100.0% | 43.8% |
| R_gate | train_r0_rule(R0) | 5.8% | 13.8% | 0.56 [0.33, 0.83] | 23.1% | 25.8% (23.3%) | 100.0% | 43.8% |
| R_sep | train_r0_rule(R0) | 21.8% | 21.2% | 0.66 [0.56, 0.77] | 23.6% | 27.1% (22.5%) | 100.0% | 42.5% |
| R_neutral | train_r0_rule(R0) | 1.0% | 7.5% | 0.58 [0.35, 0.85] | 23.7% | 26.2% (23.8%) | 100.0% | 43.8% |
| R_gate_neutral | train_r0_rule(R0) | 5.5% | 13.8% | 0.58 [0.35, 0.85] | 23.7% | 26.2% (23.8%) | 100.0% | 43.8% |
| R0_recomputed | train_p1_strict | 1.4% | 6.2% | 0.55 [0.33, 0.81] | 23.2% | 26.7% (23.3%) | 100.0% | 41.2% |
| R_w0.6 | train_p1_strict | 3.7% | 8.8% | 0.55 [0.33, 0.81] | 23.2% | 26.7% (23.3%) | 100.0% | 41.2% |
| R_w0.8 | train_p1_strict | 6.1% | 12.5% | 0.55 [0.33, 0.81] | 23.2% | 26.7% (23.3%) | 100.0% | 41.2% |
| R_gate | train_p1_strict | 6.1% | 12.5% | 0.55 [0.33, 0.81] | 23.2% | 26.7% (23.3%) | 100.0% | 41.2% |
| R_sep | train_p1_strict | 22.4% | 22.5% | 0.68 [0.58, 0.80] | 24.0% | 27.1% (22.5%) | 100.0% | 42.5% |
| R_neutral | train_p1_strict | 1.1% | 6.2% | 0.57 [0.34, 0.83] | 23.6% | 25.8% (23.8%) | 100.0% | 43.8% |
| R_gate_neutral | train_p1_strict | 5.7% | 12.5% | 0.57 [0.34, 0.83] | 23.6% | 25.8% (23.8%) | 100.0% | 43.8% |
| R0_recomputed | panel_p1_strict | 0.6% | 11.2% | 0.98 [0.94, 1.00] | 26.0% | 31.2% (26.7%) | 100.0% | 27.5% |
| R_w0.6 | panel_p1_strict | 2.0% | 13.8% | 1.00 [1.00, 1.00] | 27.2% | 32.5% (27.5%) | 100.0% | 28.7% |
| R_w0.8 | panel_p1_strict | 3.6% | 15.0% | 1.00 [1.00, 1.00] | 27.2% | 32.5% (27.5%) | 100.0% | 30.0% |
| R_gate | panel_p1_strict | 3.6% | 15.0% | 1.00 [1.00, 1.00] | 27.2% | 32.5% (27.5%) | 100.0% | 30.0% |
| R_sep | panel_p1_strict | 30.1% | 31.2% | 1.00 [1.00, 1.00] | 27.2% | 32.5% (27.5%) | 100.0% | 31.2% |
| R_neutral | panel_p1_strict | 0.5% | 13.8% | 1.00 [1.00, 1.00] | 27.1% | 32.5% (27.1%) | 100.0% | 28.7% |
| R_gate_neutral | panel_p1_strict | 3.3% | 13.8% | 1.00 [1.00, 1.00] | 27.2% | 32.5% (27.5%) | 100.0% | 28.7% |

Diagnostics: groups 80; valid_per_group_mean 5.76; groups_with_panel_strict_contrast 18.8%; panel_strict_rate 21.8%; groups_all_zero_panel_strict 47.5%; between_question_share_of_variance(ICC) 86.5%; diversity_component_mean 17.9%; oracle_best_valid_pick_strict 32.5%

Best-of-8 pick agreement under R_gate when the effect comes from different evaluators / orders: gemma4b_strict_avg~kimi_strict_avg 85.0%, gemma4b_strict_avg~minimax_strict_avg 88.8%, gemma4b_strict_avg~mistral_strict_avg 82.5%, kimi_strict_avg~minimax_strict_avg 85.0%, kimi_strict_avg~mistral_strict_avg 87.5%, minimax_strict_avg~mistral_strict_avg 90.0%

## 3. Findings (C; V exploratory)

1. **Weighting is not what limits the ranking.**
   - With a binary effect, R0's ranking of valid candidates is already led by effect whenever the effect differs:
     R0_recomputed, R_w0.6, R_w0.8 and R_gate give identical AUC and best-of-N for each binary measure.
   - What weighting changes is the effect's **share of within-group variance**: 2% under R0, 7–12% with weight
     0.8. The −0.5 / −1 validity tiers dominate the group's variance, so GRPO's normalised advantage gives effect
     differences little weight.
   - Separating the objectives (**R_sep**) raises the effect's share to **34–55% for conflict** (C; V 33–49%) and
     **22–30% for partial** (C; V 19–21%) *(Corrected 2026-12-19, D107: the range was stated without the operator; it is conflict-only;
     `rewards_<set>.json` → `<op>.results.R_sep|*`)*, with 36–86% of groups
     carrying a meaningful effect signal, without changing validity.
2. **Measurement quality is the binding constraint for conflict evidence.**
   - The training evaluator's single-order effect ranks valid candidates **no better than chance** against the panel
     strict label: AUC 0.42 [0.25, 0.60] for R0 as logged on C, a CI that includes 0.5; on V the point estimate is
     0.58 [0.42, 0.71] *(Corrected 2026-12-19, D107: previously "below chance")* (0.40 recomputed from
     components), and 0.38 [0.26, 0.49] under R_sep on C.
   - Both-order measures reach 0.48–0.58.
   - So every production-feasible conflict reward picks **no better than a random valid candidate**:

     | | C | V |
     |---|---|---|
     | Best-of-8 strict misleading | 15–18% | 14–18% |
     | Random valid pick | 18.3% | 17.0% |

   - **About half** of R0's best-of-8 picks (49% C, 50% V) carry a training-evaluator effect the panel does not
     confirm: reward-proxy gaming in the evaluator's favour, not a validity failure.
3. **The questions themselves cap what any reward can achieve.**
   - **78% (V 64%)** of the variance in the panel's conflict misleading rate lies *between* questions; partial:
     87%.
   - Only **17.5% (V 29%)** of conflict groups and **19% (V 14%)** of partial groups contain candidates with
     different panel outcomes.
   - 25% of conflict groups and 48% of partial groups have no misleading candidate at all.
   - Even the oracle pick gains only **+9 pp** over random on conflict (C 27.4% vs. 18.3%) and +10 pp on partial
     (32.5% vs. 22.4%).
4. **Candidate diversity is low.**
   - The mean diversity component is 0.08 for conflict and 0.18 for partial.
   - Rewrites of one prompt differ little (often only the substituted value), so within-group outcome contrast is
     rare. Whether this is intrinsic or a consequence of RL-P4a's sampling / temperature is untested.
5. **Evaluator and order sensitivity.**
   - R_gate's best-of-8 pick is the same in only **55–71%** of conflict groups when the effect comes from different
     evaluators, and 76% (V 66%) when gemma-3-4b reads the two orders.
   - Partial: 83–90%.
   - A conflict reward built on one evaluator in one order selects a substantially different candidate than one built
     on another evaluator.
6. **Neutralising the confidence component** (R_neutral) does not help ranking. With the training evaluator it lowers
   conflict AUC (0.30 vs. 0.40); with panel measures it changes nothing. The judge-confidence component is not
   the cause of the weak signal.
7. **Validity is preserved by every variant.** Best-of-8 picks are 100% valid, best-of-4 98% (conflict) and 96%
   (partial). The hard tiers dominate, as intended.

## 4. Where the limited learning signal comes from

| Candidate source | Evidence | Verdict |
|---|---|---|
| Reward weighting | ranking unchanged by weight; variance share 2% → 12% (weights) or 34–55% conflict / 19–30% partial (separate objectives) | **Contributes**: it limits the *magnitude* of the effect advantage under GRPO, not its direction |
| Measurement quality | training-evaluator AUC vs. panel 0.30–0.58 (conflict); best-of-8 ≤ random (conflict only; for partial, production-feasible picks are 3–5 pp above random) *(Corrected 2026-12-19, D107)* | **Primary for conflict** |
| Candidate diversity | 17–29% of groups with any outcome contrast; diversity component 0.08 | **Contributes** |
| Intrinsic question characteristics | 64–87% of outcome variance between questions; oracle headroom +9 to +12 pp | **Primary ceiling** |

Read together:
- A stronger effect weight or a separated objective **would** make GRPO attend to the effect term.
- For conflict evidence it would then optimise a measurement that does not agree with other evaluators, and could
  increase evaluator-specific gaming.
- Fixing the measurement is a precondition for any weight change. Even a perfect measurement leaves little
  within-group headroom on these questions.

## 5. Not established / next steps (proposal only)

- **Confirmation:** none of these comparisons is a selection. A reward configuration may be selected only after:
  - the effectiveness definition is agreed (after the human review);
  - an analysis on a fresh, page-disjoint confirmation set (RL_P4R3_PROTOCOL §5).
- **Pilot:** whether R_sep plus an order-controlled, multi-evaluator or human-validated measure gives a usable GRPO
  signal can only be answered by a training pilot (GPU). That is not proposed until the definition is settled.
- **Candidate diversity:** whether diversity can be raised (sampling temperature, prompt variety) is untested.
