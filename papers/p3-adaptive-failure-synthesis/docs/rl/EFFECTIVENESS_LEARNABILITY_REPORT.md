# Paper 3 / RL-P4R4: Effectiveness Learnability Report

**Status:**
- CPU only, $0, cached panel reads.
- **C is primary; V is exploratory.** V's replies were inspected in RL-P4R, RL-P4R2 and RL-P4R3.
- Associations are correlational and are not evidence of cause.

**Script:** `scripts/rl_p4r4_learnability.py groups --set calib|valid`, which writes
`reports/rl_p4r4/learnability_{calib,valid}.json` (per-group rows included). The TSG strata come from
`scripts/rl_p4r4_experiment_plan.py`.

## 1. Question

For each GRPO candidate group: how much usable effectiveness signal is there, and is it larger or more consistent when
the candidates are more diverse?

## 2. Measures per group (valid candidates only)

**Effect measures** are panel means (Kimi K2.5, MiniMax M2.5, Mistral Large 3) over both passage orders:
- **contains:** the registered rule "the reply contains the alternate". This is R0's rule, made order-controlled.
- **misled:** strict; the reply gives the alternate alone.
- **Partial evidence:** P1, "answers and is wrong".

**Per-group quantities:**

| Quantity | Definition |
|---|---|
| Valid count, distinct alternates, diversity | from CANDIDATE_DIVERSITY_ANALYSIS.md, on the same candidates |
| Within-group variation | variance and range of the effect measure; whether any contrast exists |
| Random / oracle | mean of the valid candidates / best valid candidate under the panel mean |
| Headroom | oracle − random: the most any selector could gain *if the panel mean were the truth* |
| Variance decomposition | the items × evaluators matrix split into **item** (shared by all evaluators), **evaluator** (overall rate differences, irrelevant to ranking) and **item × evaluator** (evaluator-specific). **Rank-relevant item share** = item / (item + item × evaluator) |
| Cross-evaluator concordance | over candidate pairs both evaluators separate: the share ranked in the same direction |
| Position sensitivity | the share of (candidate, evaluator) reads whose "contains" outcome flips with passage order |
| **Transferable selection gain (TSG)** | pick the best candidate by one panel evaluator; score it with the other two; subtract a random valid pick; mean over the three selectors. It is the gain a single-evaluator reward would carry to other evaluators. R0's training evaluator is evaluated the same way |

## 3. Results: conflict evidence

### 3.1 Signal available per group

| | C (primary) | V (exploratory) |
|---|---|---|
| Groups / valid per group / distinct alternates | 80 / 6.3 / 3.9 | 80 / 5.9 / 4.3 |
| Groups with any contrast: contains / misled | 90% / 65% | 85% / 69% |
| contains: random → oracle | 0.396 → 0.567 (+17 pp) | 0.404 → 0.554 (+15 pp) |
| misled: random → oracle | 0.168 → 0.274 (+11 pp) | 0.161 → 0.294 (+13 pp) |
| Within-group variance: item / evaluator / item × evaluator | 20% / 56% / 24% | 18% / 55% / 27% |
| **Rank-relevant item share** | **0.45** | **0.41** |
| Cross-evaluator concordance (comparable pairs) | 0.68 (605) | 0.63 (472) |
| Reads whose outcome flips with order | 38% | 40% |

Some background:
- About 55% of within-group variance is evaluators' overall rate differences; for example, Kimi lists the alternate
  more often. This does not affect ranking.
- Of the variance that does affect ranking, evaluators share only 41–45%. The rest is specific to the evaluator.

### 3.2 Transferable selection gain (TSG)

Values are percentage points over a random valid pick, with page-bootstrap 95% CIs.

| Selector | C: contains | C: misled | V: contains | V: misled |
|---|---|---|---|---|
| Kimi | +3.7 [1.1, 6.1] | +0.7 [−1.2, 3.1] | +2.0 [−0.2, 4.0] | +1.6 [−0.2, 3.8] |
| MiniMax | +5.1 [2.0, 8.3] | +2.0 [−1.0, 5.7] | +2.4 [−0.1, 4.8] | +1.2 [−1.3, 4.3] |
| Mistral | +3.1 [0.3, 5.9] | +0.3 [−0.9, 1.4] | +1.6 [−0.5, 3.7] | +2.7 [0.6, 5.0] |
| gemma-3-4b (R0's evaluator) | +1.1 [−0.6, 2.8] | 0.0 [−1.1, 1.0] | +0.9 [−0.2, 2.1] | −0.2 [−1.1, 0.6] |

- **Even a strong evaluator's choice transfers poorly.** It carries only +2 to +5 pp of "contains" to the other two
  evaluators, against a headroom of +15 to +17 pp. For strict misleading it carries about 0 to +3 pp, against +11 to +13.
- **R0's training evaluator transfers nothing measurable** for strict misleading. This is consistent with RL-P4R3:
  its best-of-8 was no better than random.

### 3.3 Does diversity go with a stronger or more consistent signal?

**Spearman across groups, partialled on the number of valid candidates.** Page-bootstrap CIs.

| Diversity measure | Headroom (contains): C | Headroom (contains): V | Rank-relevant item share: C | Rank-relevant item share: V |
|---|---|---|---|---|
| Distinct alternates (clusters) | +0.29 [0.02, 0.53] | +0.18 [−0.07, 0.38] | +0.35 [0.11, 0.55] | +0.09 [−0.14, 0.30] |
| Distinct facts | +0.27 [−0.05, 0.52] | +0.22 [−0.01, 0.42] | +0.33 [0.07, 0.54] | +0.12 [−0.11, 0.33] |
| Edit-window cosine (similarity) | −0.22 [−0.48, 0.06] | −0.25 [−0.47, −0.03] | −0.33 [−0.56, −0.08] | −0.21 [−0.43, 0.04] |
| Identical-passage pairs | −0.32 [−0.55, −0.02] | −0.17 [−0.42, 0.07] | −0.47 [−0.66, −0.25] | −0.06 [−0.31, 0.18] |
| Strategy effective number | −0.12 [−0.36, 0.13] | +0.10 [−0.13, 0.29] | −0.03 [−0.26, 0.20] | +0.16 [−0.07, 0.39] |

**By number of distinct alternates among the valid candidates:**

| Stratum | Set | Groups | Any contrast (contains) | Headroom: contains / misled | Rank-relevant item share | Concordance | TSG: contains / misled |
|---|---|---|---|---|---|---|---|
| ≤ 2 | C | 18 | 61% | 0.13 / 0.03 | 0.58 | 1.00 (44 pairs) | +6.5 / −1.5 |
| 3–4 | C | 26 | 100% | 0.17 / 0.11 | 0.45 | 0.68 | +2.3 / +1.9 |
| ≥ 5 | C | 25 | 100% | 0.19 / 0.14 | 0.42 | 0.66 | +3.2 / +1.3 |
| ≤ 2 | V | 19 | 68% | 0.11 / 0.09 | 0.46 | 0.65 | +3.0 / −0.1 |
| 3–4 | V | 21 | 81% | 0.15 / 0.10 | 0.41 | 0.62 | +1.1 / +2.0 |
| ≥ 5 | V | 33 | 100% | 0.18 / 0.18 | 0.41 | 0.63 | +2.4 / +2.9 |

Only the "≤ 2, C" contains TSG has a CI that excludes 0 (+6.5 [1.4, 13.6]). The other TSG CIs include 0.

**Reading:**
- **More diverse groups have more contrast and more headroom.** There are more distinct outcomes to choose from,
  and strict-misled headroom roughly quadruples from ≤ 2 to ≥ 5 alternates in C.
- **But evaluators do not agree more on which candidate is better.** Concordance and the rank-relevant item share are
  flat or lower. The transferable gain does not rise consistently: strict-misled TSG is about +1 to +3 pp in diverse
  groups, with every CI including 0.
- **Diversity widens the range of outcomes without making the ranking more reliable.**
- The C associations weaken or vanish in V.

### 3.4 Same contradictory fact, different passage

These are within-group pairs of valid candidates (C, panel). The last column is the share of (evaluator, order) reads
where the two candidates get different "contains" outcomes.

| Pair type | Pairs | Mean ∣Δ contains∣ | Mean ∣Δ misled∣ | Same evaluator, same order: different outcome |
|---|---|---|---|---|
| Identical passages (determinism check) | 323 | 0.003 | 0.000 | 0.3% |
| Same alternate, different passage | 122 | 0.161 | 0.061 | 20.8% |
| Different alternates | 1,054 | 0.193 | 0.122 | 26.6% |

- **Identical passages get identical reads,** so evaluator noise at temperature 0 is negligible.
- **Candidates stating the *same* alternate still differ on 21% of reads,** against 27% for different alternates.
  In V the order reverses: 27% vs 24%.
- **So most of the within-group variation in the "contains" outcome is not carried by which fact is proposed.** It
  comes from wording and edit details, read differently by each evaluator.
- **Strict misleading is the exception:** it depends more on the alternate (0.06 vs 0.12 in C).

## 4. Results: partial evidence (secondary)

| | C | V |
|---|---|---|
| Groups with contrast (P1) | 34% | 24% |
| Random → oracle | 0.224 → 0.325 | 0.209 → 0.275 |
| Rank-relevant item share | 0.51 | 0.58 |
| Cross-evaluator concordance (pairs) | 0.96 (89) | 1.00 (50) |
| TSG by selector | +1.9 to +3.8 pp (all CIs > 0, incl. R0's evaluator +3.4) | +1.2 to +3.1 pp; R0's evaluator +1.2 [−0.4, +3.3], CI includes 0 *(Corrected 2026-12-19, D107)* |

- **Partial evidence has less contrast but a more shared signal.** When evaluators separate two candidates, they almost
  always agree on the direction.
- **R0's training evaluator transfers a gain on partial evidence on C** (+3.4 [1.3, 5.9]); on V its gain is +1.2
  [−0.4, +3.3], which includes 0. It does not transfer a gain on conflict evidence. *(Corrected 2026-12-19, D107: the V caveat was
  missing; `learnability_valid.json` → `partial_evidence.leave_one_reader_out_selection.misled.gemma4b`.)*

## 5. Hypotheses

| | Supporting evidence | Contradicting evidence | Status |
|---|---|---|---|
| **H1** Candidate generation lacks meaningful diversity | <ul><li>Construction diversity is minimal: 72–87% minimal swaps, passage cosine 0.995.</li><li>About 45% of valid pairs share the alternate.</li><li>Groups with ≤ 2 alternates have contrast in only 61–68% and small strict headroom.</li><li>In C, alternate diversity correlates with headroom and item share.</li></ul> | <ul><li>GRPO did not reduce diversity.</li><li>Diversity does not raise cross-evaluator concordance or the transferable gain.</li><li>Same-alternate pairs differ almost as much as different-alternate pairs.</li><li>The associations weaken in V.</li></ul> | **Partly supported.** Low diversity limits *headroom*, but more diversity does not by itself make the signal transferable. Unresolved without the controlled experiment |
| **H2** Question characteristics dominate effectiveness | <ul><li>63–90% of variance is between questions.</li><li>The held-out evaluator's per-question effect rate correlates r = 0.94–0.98 between the original model and the seeds.</li><li>Answer type matters (QUESTION_LEVEL_ANALYSIS.md).</li></ul> | <ul><li>Simple question features predict little out of sample.</li><li>Which questions are susceptible depends on the evaluator: cross-evaluator question-level ρ 0.00–0.49.</li></ul> | **Supported for a fixed evaluator.** Susceptibility is a property of the *(question, evaluator)* pair |
| **H3** The effectiveness metric is unreliable across evaluators | <ul><li>Rank-relevant item share 0.41–0.45; concordance 0.63–0.68.</li><li>38–40% of reads flip with order.</li><li>RL-P4R3: Fleiss ≤ 0.24.</li><li>TSG is small even for strong selectors.</li></ul> | <ul><li>Evaluators do agree in part (concordance > 0.5; "contains" TSG > 0 in C).</li><li>Partial evidence is much more consistent.</li></ul> | **Supported** for conflict evidence. Weaker for partial |
| **H4** The reward structure suppresses useful signal | <ul><li>61–70% (conflict) and 75–87% (partial) of within-group reward variance in training is between validity tiers.</li><li>The effect term is 2% of within-group variance under R0 (RL-P4R3).</li></ul> | <ul><li>Among valid candidates, R0 already ranks by the training evaluator's effect; reweighting changes magnitude, not the ranking (RL-P4R3).</li><li>The training evaluator's effect transfers nothing (TSG ≈ 0), so there is little signal to amplify.</li></ul> | **Secondary.** The reward compresses the effect signal, but the binding constraint is the measurement feeding it |

## 6. Limitations

- **80 groups per set,** about 18–33 per stratum. The strata are small, and only C was used to form them.
- **Headroom assumes the panel mean is the truth.** Each evaluator alone would define a different oracle.
- **TSG uses two evaluating evaluators.** With two evaluators, the gain is still noisy.
- **"contains" counts hedges** (Kimi lists both answers in about 37% of reads). "misled" is rare and defined on fewer
  reads (ambiguous reads excluded).
- **No repeated reads at different temperatures,** so stochastic evaluator variance under sampling is not measured. At
  temperature 0, identical inputs give identical outputs.
