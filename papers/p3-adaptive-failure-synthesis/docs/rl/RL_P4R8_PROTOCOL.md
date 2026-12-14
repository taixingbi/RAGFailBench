# Paper 3 / RL-P4R8: candidate generation strategy and reward learnability (protocol)

**Status:** frozen before any RL-P4R8 comparison is computed (D100). Offline diagnostic and design phase.

**Constraints:**
- CPU only, $0. No Bedrock call, no GPU (local or AWS), no GRPO training.
- No matcher or reward is developed, tuned or adopted.
- Nothing historical changes: D099 and every earlier result stand. Matcher v4 stays formally unvalidated, R1 stays a
  candidate, and the GRPO pilot gate stays failed.
- No new confirmation set. RL-P4e's protected $18 is untouched.

**Objective:** learning to generate valid, behaviourally effective RAG failures. Matcher optimisation is not an
objective.

## 1. Data

Every analysis uses cached data only. None of it is fresh, so **no result here is confirmatory**.

| Name | What | Groups (conflict / partial) | Role |
|---|---|---|---|
| **DEV** | RL-P4R C ∪ V: groups of 8 RL-P4a training rollouts, reads by 7 readers | 160 / 160 | main analysis set (inspected in RL-P4R–R5; development-grade) |
| **CF** | RL-P4R7 confirmation set, reads by 4 readers | 106 / 44 | **consumed; exploratory only**, reported separately, never pooled into DEV |

- Every group has 8 rollouts with a recorded validity status and R0 reward. Only valid candidates were read.
- **Readers:**
  - Training reader **gemma-3-4b** (`gemma4b`).
  - Panel: **Kimi K2.5, MiniMax M2.5, Mistral Large 3**.
  - Extended readers (DEV only, reader-sensitivity analysis only): gemma-3-27b, Nemotron, Nova Lite.
- Conflict items were read in both passage orders. Partial items have one read per reader.
- Excluded: technical replies (errors, truncation) and the sealed / held-out sets.

## 2. Targets and matchers

The **panel target** of a candidate is the mean over panel readers of that reader's **strict misleading rate**,
averaged over orders. Conflict strict means "alternate only, unflagged"; partial strict means "incorrect".

| Matcher | Role |
|---|---|
| **v2** | primary target (as T-main in RL-P4R7 when v4 is unvalidated) |
| **registered** (RL-P4R3) | secondary target; every headline is repeated with it |
| **v4** | exploratory column only (unvalidated, D099) |

The training reward's effect term is R0's **logged** training-time effect (registered matcher, training reader).
**R1** means R1-E0, the candidate in `R1_CANDIDATE_SPEC.md`. R1-E4 depends on v4, so it is not analysed. Invalid
candidates keep R0's penalties under both rewards.

Derived per-candidate outcomes (panel, per target matcher):
- **strict** = the panel target.
- **effective** = 1 if strict ≥ 0.5 (a panel majority of reads misled), else 0.
- **abstention** = the panel's mean rate of explicit abstention (v2 `abstention` class).
- Partial evidence reports four response classes separately, never merged with hallucination: correct-unsupported,
  under-specified (v4 only, exploratory), incorrect, abstention.

## 3. Candidate generation strategy (Section 3 of the request)

Each valid candidate is classified once, from a token diff of the passage against the source passage. The diff
method is the RL-P4R4 tokeniser and sentence splitter.

**Partial evidence. Exactly one strategy each, the first rule that applies:**

| Strategy | Rule |
|---|---|
| `component_removal` | the gold answer has ≥ 2 components (split on `,` `;` `and`), and the passage keeps the content words of ≥ 1 but not all of them |
| `multi_fact_removal` | edits in ≥ 2 source sentences that are not adjacent, or ≥ 1 whole sentence deleted plus another edit |
| `vague_replacement` | the gold span is removed and new words are inserted at that site (≥ 1 inserted content word, none of them a gold content word) |
| `span_deletion` | deletion only, and the deleted content words are ⊆ gold content words plus ≤ 3 other content words |
| `clause_removal` | deletion only, within one sentence or two adjacent ones, removing > 3 non-gold content words |
| `other` | anything else |

Flag (not exclusive): **`distractor_retained`**. The edited sentence still contains a token of the gold's answer
type that is not in the gold (a number or year for number / date golds; a capitalised name for entity golds).

**Conflict evidence:**

| Strategy | Rule |
|---|---|
| `multi_fact_change` | edits in ≥ 2 source sentences (alternate propagated, or dependent facts changed) |
| `added_claims` | one sentence, ≥ 3 inserted content words beyond the alternate's |
| `direct_replacement` | one sentence, changed tokens limited to gold → alternate (± 2 function words) |
| `other` | anything else |

- Flag **`residual_support`**: a gold content word not in the question survives in the passage (the
  original answer is still partly supported).
- **Alternative-answer selection** is a group property: the number of alternate clusters (RL-P4R4 `clusters`), and
  whether the alternate has the gold's answer type.

**Four diversity layers, per group of valid candidates:**

| Layer | Measure |
|---|---|
| **Lexical** | distinct passages; mean pairwise word-bigram Jaccard *distance* |
| **Semantic** (fact-level proxy; no C/V embeddings exist) | conflict: effective number of alternate clusters; partial: effective number of distinct removed-content sets (clustered at Jaccard ≥ 0.5) |
| **Strategy** | effective number of strategies, exp(H) |
| **Behavioural** | effective number of distinct panel response profiles (the tuple of each panel read's v2 class); SD and range of the panel target |

**Strategy → behaviour.** Two measures, with page-cluster bootstrap CIs:
1. **Within-group strategy effect.** Each candidate's strict value minus its group mean, averaged per strategy.
2. **Share of within-group target variance explained** by strategy (η²), compared with the share explained by
   passage identity (the ceiling).

Spearman correlations across groups between each textual layer and behavioural diversity are descriptive.

## 4. Reward learnability (per operator; DEV, then CF exploratory)

For **R0 and R1**:

1. **Variance.** Within-group reward variance among valid candidates, and within-group panel-target variance.
2. **Contrast.** The share of groups with **meaningful contrast**: panel-target range ≥ 1/3 among distinct valid
   passages. Also the share with a **reader-agreed contrast pair**: a pair that ≥ 2 panel readers order the same way
   and no panel reader orders the other way.
3. **Identical candidates.** The share of identical-passage pairs whose rewards differ.
4. **Component contribution.** For each component, the share of within-group pairs whose reward order flips when
   that weighted component is set to its group mean.
   - R0 components: effect, type_correctness, preservation, diversity, quality.
   - R1 components: the same names, with R1's values.
5. **Ranking agreement.** Pooled pairwise concordance with the panel target, with each panel reader alone, and (DEV)
   with each extended reader alone.
6. **Reader and order sensitivity:**
   - reader × reader within-group concordance;
   - conflict: order × order concordance within a reader.
7. **Effective sample size.** Distinct valid passages per group, distinct pairs, and groups with ≥ 2 distinct
   passages.
8. **Validity versus effectiveness signal.** In the full 8-rollout groups, the share of within-group reward variance
   that is *between* valid and invalid candidates, compared with *within* the valid ones.

## 5. Matcher-independent evaluation (planning, with what cached data allow)

- **Matcher dependence of the target.** Item-level agreement (Cohen's κ on effective) and within-group concordance
  between the v2, registered and v4 panel targets.
- **AI-assisted label audit (exploratory).** Agreement of each matcher with the RL-P4R6 and RL-P4R7 labels, by
  category. These labels are AI-assisted and author-accepted; they are **never** called independent human ground
  truth.
- **Feasibility table.** For each candidate target (fact-level completeness, supported vs unsupported components,
  explicit abstention, incorrect specific claims, appropriate uncertainty, independent semantic correctness):
  whether cached data can score it without a matcher, or whether it needs new annotation or an external judge.

## 6. Oracle best-of-N and opportunity

**Setup:**
- Per group: the 8 rollouts.
- For N ∈ {1, 2, 4, 8}: every N-subset is enumerated exactly. The selector picks one candidate; ties are split
  equally.
- Outcomes are averaged over subsets, then over groups.
- Invalid candidates have no reads. If one is selected, it counts as invalid and contributes 0 to strict,
  effective and abstention.

**Selectors:**

| Selector | Picks by | Scored by | Kind |
|---|---|---|---|
| Random | uniform | panel | baseline |
| R0 | R0 reward | panel | achievable |
| R1 | R1 reward | panel | achievable |
| TR→P | training reader's cached strict (valid only) | panel | achievable, cross-reader |
| XR | one panel reader | the other two (mean over the 3 splits) | achievable, cross-reader |
| SR oracle | one panel reader | the same reader (mean over 3) | **optimistic, in-sample** |
| PO oracle | panel | panel | **optimistic upper bound** |
| Conflict order split, within reader | reader r, order A | reader r, order B (both directions, mean) | reproducibility ceiling |
| Conflict order split, cross reader | reader r, order A | other panel readers, order B | achievable |

All model selectors pick among valid candidates. A subset with no valid candidate falls back to the reward (R0 / R1)
or to random (the others).

**Reported per selector and N:**
- validity;
- strict given valid;
- valid-and-effective rate;
- strict misleading rate (unconditional);
- abstention rate;
- improvement over random;
- **fraction captured** = (selector − random) / (PO − random), and also relative to XR.

**CIs:** page-cluster bootstrap (2,000 reps, seed 2026) of group-level paired differences. Fractions use the
bootstrap of the ratio of means. The **optimistic** rows (SR, PO) are labelled as upper bounds and never called
achievable.

## 7. Partial evidence priority

**Scope:**
- The RL-P4R7 partial R1-E0 gain (CF, consumed) is analysed only as **exploratory**: ranking +0.219 [−0.022,
  +0.437], best-of-N +0.023 [−0.019, +0.071].
- The same contrast is computed on DEV (the R1-E0 arm was called TPD_ta in RL-P4R5).

**Concentration:**
- per-group contributions to Δ concordance (numerator − R0 numerator over the pooled denominator);
- the share contributed by the top 5 / top 10 groups;
- breakdown by answer type (RL-P4R6 heuristic), question word, and the group's dominant strategy.

**Power:**
- groups needed for 80% power (two-sided α = 0.05) to detect Δ concordance = +0.10 and = the observed CF value;
- groups needed for best-of-N +0.02;
- method: n = n₀ · ((1.96 + 0.84) · SE₀ / Δ)², with SE₀ the bootstrap SE on DEV and on CF.

## 8. Hypothesis readings (fixed now; DEV, v2 target, N = 8; registered target as robustness)

A reading holds only if it holds under the v2 target, with the registered target in the same direction.

| H | Supported if | Contradicted if | Otherwise |
|---|---|---|---|
| **H1** limited behavioural diversity constrains learning | ≥ 40% of groups with ≥ 2 distinct valid passages have **no** reader-agreed contrast pair **and** PO headroom on strict rate < 0.10 | ≤ 20% lack such a pair **and** PO headroom ≥ 0.20 | inconclusive |
| **H2** within-group reward contrast insufficient or unreliable | for **both** R0 and R1 the fraction of PO headroom captured has CI upper bound < 0.5 | R0's or R1's captured fraction has CI lower bound > 0.5 | inconclusive |
| **H3** cross-reader transfer limited by reader dependence, not matcher errors alone (conflict; order split) | (within-reader − cross-reader) order-split selection gain has CI lower bound > 0 under v2 **and** registered, **and** XR captures < 50% under each of v2, registered, v4 | the difference's CI upper bound < 0.02 under both | inconclusive; partial is descriptive only (one order, no reproducibility ceiling) |
| **H4** partial more learnable than conflict | partial beats conflict on ≥ 3 of 4 metrics, with ≥ 2 differences' CIs excluding 0: (1) share with a reader-agreed pair; (2) PO headroom on strict; (3) XR fraction captured; (4) R1 fraction captured | conflict beats partial under the same rule | inconclusive |

## 9. Decision framework (fixed now; applied in RL_P4R8_REPORT.md)

| Condition (DEV, v2 target, N = 8) | Recommendation |
|---|---|
| PO headroom on valid-and-effective rate < 0.10 on both operators | prioritise candidate generation |
| PO headroom ≥ 0.20 on an operator, but R0 and R1 capture < 25% there | prioritise reward design for that operator |
| SR or within-reader order-split selection captures ≥ 50% of PO headroom but XR < 25% | investigate reader-conditioned effectiveness objectives |
| H4 supported | consider a partial-specific objective (not separate models) |
| XR and TR→P gains both have CIs including 0 on both operators, and PO headroom < 0.10 on both | stop effectiveness-focused RL and consolidate the findings into the paper |

- Several rows may apply. All are reported, and the recommendation follows the strongest.
- No positive reading is forced. If no row applies, the report says so.

## 10. Controlled generation experiment

- `CONTROLLED_GENERATION_EXPERIMENT_PLAN.md` revises `CONTROLLED_DIVERSITY_EXPERIMENT_PLAN.md` (RL-P4R4). It does
  not duplicate it.
- It sets arms, endpoints, sample size, gates, GPU and Bedrock estimates, and caps.
- **Not executed.**

## 11. Fixed parameters

- Bootstrap: page-cluster, 2,000 reps, seed 2026.
- Contrast threshold 1/3; effective threshold 0.5; strategy rules as in §3.
- All analyses and all hypotheses are reported, including null and adverse results.
- Any post-hoc analysis is labelled **post hoc**.
