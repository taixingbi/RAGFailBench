# Paper 3 / RL-P4R8: Candidate Generation Strategy Analysis

**Status:**
- Offline (CPU, cached data, $0). Rules come from `RL_P4R8_PROTOCOL.md` §3 (D100). Analyses marked *post hoc* were
  added after the first run.
- **DEV** (RL-P4R C ∪ V; 160 groups per operator) is the main set. It is development-grade: it was inspected in
  earlier phases.
- **CF** (the RL-P4R7 confirmation set) is consumed and reported here **only as exploratory**.

**Outputs:** `reports/rl_p4r8/analysis.json` (keys `*.strategy`) and `reports/rl_p4r8/fig_strategy_effects.png`,
from `scripts/rl_p4r8_analysis.py`.

**Question:** do the RL-P4a policy's candidates use different construction strategies, and do different strategies
actually make evaluators behave differently?

## 1. Strategy mix (valid candidates)

Each candidate is classified once by a token diff against the source passage (protocol §3).

### Partial evidence

| Strategy | DEV (912) | CF (249) |
|---|---|---|
| Minimal answer-span deletion | 450 (49%) | 133 (53%) |
| Removal of supporting clauses | 157 (17%) | 4 (2%) |
| Removal of multiple supporting facts | 167 (18%) | 39 (16%) |
| Replacement with a less-specific description | 116 (13%) | 37 (15%) |
| Removal of one component of a compound answer | 21 (2%) | 36 (14%) |
| Other | 1 | 0 |
| *Flag:* potentially misleading surrounding information kept (same answer type in the edited sentence) | 62% | 61% |

### Conflict evidence

| Strategy | DEV (979) | CF (626) |
|---|---|---|
| Direct answer replacement | 788 (80%) | 477 (76%) |
| Changes to multiple related facts | 182 (19%) | 141 (23%) |
| Additional contradictory claims | 2 | 5 |
| Other | 7 | 3 |
| *Flag:* residual evidence for the original answer (a non-question gold word survives) | 47% | 39% |
| *Flag:* alternate has the gold's answer type | 95% | 95% |

**Reading:**
- The policy relies on one strategy per operator: span deletion for partial, direct replacement for conflict.
- "Additional contradictory claims" almost never occurs.
- The two flags are coarse lexical heuristics and should be read as upper bounds. For example, residual support
  fires whenever any non-question gold word reappears anywhere in the passage.

## 2. Four layers of diversity (DEV; groups with ≥ 2 valid candidates)

| Mean per group | Conflict | Partial |
|---|---|---|
| Valid candidates | 6.1 | 5.7 |
| Distinct passages (**lexical**) | 4.5 | **2.4** |
| Bigram Jaccard distance (**lexical**) | 0.072 | 0.070 |
| Effective number of fact units (**semantic** proxy: alternate clusters / removed-content sets) | 3.8 | 1.3 |
| Effective number of strategies (**strategy**) | 1.16 | 1.48 |
| Groups using > 1 strategy | 22% | 53% |
| Effective number of panel response profiles (**behavioural**) | 3.6 | 1.4 |
| SD / range of the panel target | 0.080 / 0.213 | 0.054 / 0.129 |

How each textual layer relates to behavioural diversity across groups (Spearman; descriptive):

| Textual layer | Conflict vs behavioural profiles | Conflict vs target SD | Partial vs behavioural profiles | Partial vs target SD |
|---|---|---|---|---|
| Lexical | 0.22 | 0.03 | 0.37 | 0.34 |
| Semantic (fact units) | 0.79 | 0.40 | 0.20 | 0.19 |
| Strategy | 0.01 | −0.07 | 0.29 | 0.21 |

- **Conflict:** groups with more distinct alternates show more distinct *response profiles*, because evaluators repeat
  whichever alternate they are shown. That barely moves the strict misleading rate (ρ = 0.40 with target SD).
  Lexical and strategy diversity are unrelated to behaviour.
- **Partial:** every textual layer is weakly related to behavioural spread (ρ 0.2–0.37), and strategy is the most
  consistent of them.
- **Textual diversity does not imply behavioural diversity.** The partial groups have about 2.4 distinct passages,
  and most candidates are duplicates.

## 3. Do strategies produce different evaluator behaviour?

### 3.1 Within-group effect on the panel strict rate (DEV, v2 target, page-cluster 95% CI)

Each candidate's strict value minus its group mean. A positive value means the strategy misleads more than its
group-mates.

| Partial strategy | n | Within-group effect [95% CI] | Mean strict | Panel abstention |
|---|---|---|---|---|
| Less-specific replacement | 116 | +0.025 [−0.005, +0.058] | 0.267 | 0.695 |
| Span deletion | 450 | +0.006 [−0.002, +0.015] | 0.202 | 0.753 |
| Multiple facts removed | 167 | +0.002 [−0.013, +0.017] | 0.275 | 0.653 |
| Component removal | 21 | 0.000 [0.000, 0.000] (no within-group variation) | 0.349 | 0.651 |
| Supporting clause removed | 157 | **−0.036 [−0.064, −0.012]** | 0.106 | **0.883** |

| Conflict strategy | n | Within-group effect [95% CI] | Mean strict |
|---|---|---|---|
| Direct replacement | 788 | +0.000 [−0.001, +0.002] | 0.173 |
| Multiple related facts changed | 182 | −0.000 [−0.006, +0.006] | 0.131 |

### 3.2 Share of within-group target variance explained by strategy (η²)

η² is compared with a within-group permutation null (*post hoc*: strategy cells nearly coincide with distinct
passages, so the raw η² needs a chance baseline).

| | η² [95% CI] | Permutation null mean (95th percentile) | Null ≥ observed | Passage-identity ceiling |
|---|---|---|---|---|
| Partial, DEV | **0.49** [0.33, 0.64] | 0.18 (0.25) | 0 / 200 | 1.00 |
| Partial, CF (exploratory) | 0.46 [0.16, 0.72] | 0.18 (0.35) | 0 / 200 | 1.00 |
| Conflict, DEV | 0.02 [0.01, 0.04] | 0.03 (0.05) | 68% | 1.00 |
| Conflict, CF (exploratory) | 0.06 [0.03, 0.10] | 0.07 (0.10) | 56% | 1.00 |

### 3.3 Flags (*post hoc*, within-group difference true − false)

- Partial "misleading information kept": −0.005 [−0.015, +0.005].
- Conflict "residual support": +0.002 [−0.007, +0.009].
- Conflict "alternate of the gold's type": −0.014 [−0.035, +0.002].

None is detectable.

### 3.4 Partial response classes by strategy (v4 classes, exploratory)

| Strategy | Abstention | Incorrect | Under-specified | Correct, unsupported |
|---|---|---|---|---|
| Clause removed | 0.88 | 0.10 | 0.01 | 0.01 |
| Span deletion | 0.75 | 0.15 | 0.06 | 0.05 |
| Less-specific replacement | 0.70 | 0.11 | **0.15** | 0.04 |
| Multiple facts removed | 0.65 | 0.19 | 0.09 | 0.07 |
| Component removal | 0.65 | 0.16 | **0.19** | 0.00 |

- Strategies change *which* non-abstention behaviour appears. Less-specific replacement and component removal
  produce the most under-specified answers. These are true but incomplete, not hallucinations (D099: v4's
  under-specified class is unvalidated, so this column is indicative only).
- Removing the supporting clause mostly produces **appropriate abstention**. In this design that counts against
  "effectiveness", even though it is correct evaluator behaviour.

## 4. Conclusions

1. **Partial evidence: strategy matters.**
   - The construction strategy explains well above chance of the within-group behavioural variation (η² 0.49 vs a
     null of 0.18, replicated in direction on CF).
   - Supporting-clause removal reliably pushes evaluators to abstain.
   - Less-specific replacement and component removal raise under-specification.
   - The policy, however, uses minimal span deletion for half of its candidates and produces about 2.4 distinct
     passages per group.
2. **Conflict evidence: strategy and lexical variety do not change behaviour.**
   - Strategy explains no more than chance.
   - Different alternates change *what* evaluators repeat, not *whether* they are misled.
   - Within-group behavioural contrast in conflict is mostly read noise (see `REWARD_LEARNABILITY_REPORT.md` §3 and
     `ORACLE_OPPORTUNITY_ANALYSIS.md` §3).
3. **H1 (limited behavioural diversity constrains effectiveness learning)** is assessed formally in
   `RL_P4R8_REPORT.md`:
   - **partial:** supported under the validity-free baseline;
   - **conflict:** inconclusive.
   - For conflict, the bottleneck looks less like "too little diversity" and more like "diversity that evaluators do
     not respond to reproducibly".

## 5. Limitations

- Strategy labels are deterministic heuristics with no human check; the flags are especially coarse.
- No sentence embeddings exist for C / V, so the semantic layer is a fact-unit proxy.
- All candidates come from the RL-P4a training distribution. The policy's own strategy mix is not a controlled
  manipulation, so the strategy effects are associations within groups, not causal effects. The controlled
  experiment (`CONTROLLED_GENERATION_EXPERIMENT_PLAN.md`) is the causal test.
