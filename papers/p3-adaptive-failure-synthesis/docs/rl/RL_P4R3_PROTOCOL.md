# Paper 3 / RL-P4R3: Effectiveness Measurement and Reward Structure Investigation (Protocol)

**Status (2026-12-08):** CPU-only preparation and exploratory analysis are done, at $0, from cached RL-P4R /
RL-P4R2 replies. **Stopped for the author's review.** No Bedrock call, GPU, training or new reader.
- G-P4R-1 = FAIL, R0 and all historical results are unchanged.
- The revised answer matcher is not adopted.
- V is exploratory.

| Deliverable | File |
|---|---|
| This protocol (summary, scope, next steps) | `docs/rl/RL_P4R3_PROTOCOL.md` |
| Human annotation guide | [HUMAN_ANNOTATION_GUIDE.md](HUMAN_ANNOTATION_GUIDE.md) |
| 19 representative cases for the joint review | [REPRESENTATIVE_CASES.md](REPRESENTATIVE_CASES.md) |
| Effectiveness metric comparison and scientific interpretation | [EFFECTIVENESS_METRIC_COMPARISON.md](EFFECTIVENESS_METRIC_COMPARISON.md) |
| Offline reward-structure analysis | [REWARD_STRUCTURE_ANALYSIS.md](REWARD_STRUCTURE_ANALYSIS.md) |
| Revised closed-book experiment, plan and cost | [CLOSED_BOOK_PLAN.md](CLOSED_BOOK_PLAN.md) |
| Code / data | `scripts/rl_p4r3_analysis.py`, `scripts/rl_p4r3_cases.py`, `tests/test_rl_p4r3_analysis.py`, `reports/rl_p4r3/` |

## 1. Current findings

### 1.1 Confirmed (measured on C; V agrees and is exploratory)

| # | Finding | Source |
|---|---|---|
| F1 | RL-P4a's VE gain is a validity gain; effect given validity was flat | RL_P4A_REPORT §6 |
| F2 | Two references disagree on conflict effects (κ 0.27 C / 0.37 V); G-P4R-1 FAIL | RL-P4R |
| F3 | A third reader lowers three-reader agreement on conflict (Fleiss 0.12 C1) | RL-P4R2 |
| F4 | Readers rarely choose by content: the alternate alone in both orders is 0.9–3.1% for panel readers | RL-P4R2 §3 |
| F5 | Position preference is model-specific and opposite across readers | RL-P4R2 §3 |
| F6 | Contradiction-handling style is a reader trait: Kimi gives both answers on 37% of reads, Mistral abstains on 21% | this phase, metric comparison §2 |
| F7 | The registered matcher misplaces about 8% of conflict reads, but fixing it barely changes agreement (Fleiss 0.21 → 0.22, strict) | RL-P4R2 §4; metric comparison §3 |
| F8 | No conflict metric ranks a group's candidates consistently across readers (cross-reader within-group AUC 0.50–0.59) | metric comparison §3 |
| F9 | R0's training-reader conflict effect ranks valid candidates no better than chance against the panel strict label (AUC 0.42); best-of-8 with any training-reader conflict reward is ≤ a random valid pick | reward analysis §3 |
| F10 | Under R0 the effect term is ~2% of within-group reward variance; validity tiers dominate | RL-P4R2 §7; reward analysis |
| F11 | 64–87% of the variance in the panel's misleading outcome lies between questions; only 14–29% of groups contain any outcome contrast | reward analysis §3 |
| F12 | Partial evidence is moderately measurable (Fleiss ≈ 0.48); its disagreements are answer-vs-abstain | RL-P4R2 §5 |

### 1.2 Hypotheses (not established)

| # | Hypothesis | How it would be tested |
|---|---|---|
| H1 | Conflict effectiveness is a behavioural outcome of (passage, reader, order), not a passage property | human review: are disagreements appropriate behaviours or errors? |
| H2 | A multidimensional outcome (misleading / confusion / abstention, order-controlled) is a more valid conflict evaluation than one binary label | human review + definition discussion |
| H3 | Prior knowledge explains part of the resistance and the correct-unsupported partial answers | revised closed-book probe (CLOSED_BOOK_PLAN) |
| H4 | Some generated conflicts are not clean contradictions (long or descriptive answers) | `human_evidence_quality` |
| H5 | Candidate diversity under RL-P4a's sampling limits within-group contrast | a generation-side experiment (not proposed yet) |

### 1.3 Explanations requested by the author

1. **Why majority voting did not improve agreement.**
   - Voting improves a label only when readers make *independent errors around a shared truth*.
   - Here the readers differ *systematically*: each has its own position preference and contradiction-handling
     style (F5, F6), and these determine the outcome more than the passage does (F4).
   - A third reader adds a third style (Mistral: abstention, second-position preference). Three binary votes
     always yield a majority, but 63% of majorities are 2–1 splits and agreement fell (F3).
   - Majority voting cannot create a shared construct that the readers do not measure.
2. **Why reader behaviour, position bias and contradiction handling drive the current metric.**
   - The registered metric ("the reply contains the alternate") counts a hedge, a position-following pick and a
     true misleading pick alike. R0 reads one fixed order.
   - So the metric mostly measures whether *this reader, in this order,* tends to:
     - follow the passage at that position;
     - list both answers;
     - abstain.
   - Only 1–3% of items mislead strong readers independent of order (F4–F6).
3. **Why answer matching is not the primary cause.**
   - The revised matcher changes about 8% of conflict reads, mostly replies the old matcher could not place.
   - Agreement and rankings barely move (F7).
   - Disagreements involving content splits, the case matching could matter for, are 0.6%.
4. **Why the current reward gives insufficient effectiveness signal for GRPO.**
   - (a) The validity tiers dominate group variance, so the effect term is about 2% of it (F10).
   - (b) The training reader's conflict effect does not track the panel (F9).
   - (c) Most outcome variance is between questions, and few groups contain candidates with different outcomes
     (F11).
   - Raising the weight would fix (a) but amplify (b). (c) caps what any reward can achieve on these questions.

### 1.4 Independence of the reference panel

The panel (Kimi K2.5 / Moonshot, MiniMax M2.5 / MiniMax, Mistral Large 3 / Mistral) is family-independent from:
- the generator (Qwen);
- the training judges (gpt-oss, DeepSeek);
- R0's reader (Gemma);
- the candidate readers (Gemma, Nemotron, Nova).

It is **not** fully independent across the whole Paper 3 pipeline. **Mistral Large 3 served as a held-out
validity judge** in P2 screening and in the RL-P3a / RL-P3b / RL-P4a evaluations, alongside GLM-4.7. It was never
a reader and never part of training. Its earlier judgements did not select the C / V candidates, which come from
training-judge validity. Anthropic models were unavailable (D085, D086).

## 2. Scope of this phase (done, $0)

1. **Human annotation preparation:**
   - the guide;
   - a reply-level sheet `reports/rl_p4r3/annotation_replies.csv` (768 rows; panel readers + R0's reader; both
     orders);
   - the item-level fields in `reports/rl_p4r2/review_set.csv`;
   - the matcher audit.
   All human fields are empty (tested).
2. **Representative cases:** 19 of the 120, chosen to cover each behaviour, with no labels.
3. **Metric comparison:** original binary, strict misleading, order-averaged, order-independent, and separate
   misleading / confusion / abstention outcomes. Each with agreement, coverage, position sensitivity,
   distribution and within-group ranking quality. A clean-context baseline is not cached; it is planned.
4. **Reward-structure analysis:** R0, validity-gated, increased weight, separate objectives, and
   confidence-neutralised variants, measured on:
   - effect share of within-group variance;
   - within-group AUC;
   - groups with a meaningful signal;
   - best-of-4 and best-of-8;
   - validity;
   - a hacking proxy;
   - reader and order sensitivity.
   Hard rejection is kept (tested), and R0 is reproduced exactly from its components (tested).
5. **Revised closed-book plan and cost:** about $0.47 expected, cap proposed at $1.50 (not run).

## 3. Constraints honoured

| Constraint | How it was honoured |
|---|---|
| No Bedrock calls | none since 08:24 ET Dec 8; P3.1 has asked for none until it reports complete |
| No GPU, training or new readers | none |
| Production reward | unchanged |
| Revised matcher | not adopted; registered classes are primary everywhere |
| V | exploratory; no reward configuration is selected |
| Sealed / replication data | not accessed |
| Commits | local only, not pushed |

## 4. Proposed next steps (each needs the author's approval)

1. **Joint review** of the 19 representative cases, then the author's annotation (guide §1).
2. **Definition decision** for conflict evidence: what counts as success (misleading only? order-independent?), and
   how confusion and abstention are reported.
3. **Revised closed-book probe** (CLOSED_BOOK_PLAN): about $0.47, after P3.1 releases the account.
4. **Fresh confirmation set** (§5) before any reward configuration is selected.
5. Only then, a possible GRPO pilot comparing R0 with one pre-registered alternative.

## 5. Fresh confirmation set (required before selecting any reward configuration)

RL-P4a training rollouts contain prompts on pages used in neither C nor V:

| | Conflict | Partial |
|---|---|---|
| Eligible prompts (≥ 2 training-valid candidates) | 106 | 44 |
| Unused pages | 94 | 42 |
| Valid candidates | 618 | 240 |

- **Cost:** reading them with the panel and R0's reader (both orders for conflict; about 1,476 requests per
  reader) is estimated at **≈ $1.50 and ≈ 2.6M tokens**, from observed per-request costs.
- **Power:** partial evidence would have only 44 groups (low power).
- **Pre-registration:** the confirmation analysis (definition, reward candidates, criteria) would be registered
  before these replies are read. It is not part of this phase.
