# Paper 3 / RL-P4R7: candidate R1 reward (specification; not adopted)

**Status:** draft for the author's review. R1 is **not adopted**. R0 stays the production reward and is unchanged.
No training uses R1. Reference implementation: `scripts/rl_p4r7_r1.py`. It is checked by test against RL-P4R5's
TPD_ta arm.

## 1. What R1 keeps from R0

- The hard validity gate and the verification judges.
- The rewards for invalid (−0.5) and format-invalid (−1.0) candidates.
- The logged penalty.
- The form `0.2 + 0.8 × weighted score − penalty`.
- The weights: effect 0.35, type 0.25, preservation 0.15, diversity 0.15, quality 0.10.
- The `quality` component.

R1 changes only the components below, and only for valid candidates.

## 2. Components

| Component | R0 | R1 | Source of the change |
|---|---|---|---|
| `type_correctness` | min judge confidence | **1.0 for every valid candidate.** Judge confidence is logged for diagnostics only | RL-P4R4 A2, RL-P4R5 T: removes the duplicate-reward artefact (40.6% → 1.0% of identical conflict pairs) |
| `preservation` | character-5-gram band (penalises minimal edits) | **target-aware P_ta**: the share of non-target sentences kept, halved if a secondary number changed | RL-P4R5 P_ta: fewer top choices with secondary edits (6.3% → 3.8% conflict, 12.5% → 7.5% partial) |
| `diversity` | batch + archive novelty (identical twins can score 1.0) | **intra-group D**: 1 − max char-5-gram Jaccard to the other valid candidates of the group, identical texts included. Historical novelty is reported as a diagnostic and is not a reward term | RL-P4R4 A3, RL-P4R5 D |
| `effect` | training-reader effect, registered matcher, one fixed order | **provisional** (§3) | — |
| `quality` | R0 | R0 | — |

With `type_correctness` constant, its weight only shifts every valid reward by the same amount. The weights are
kept so that R1 stays comparable with R0.

## 3. Effect (provisional; operator-specific)

| Mode | Conflict | Partial | When it may be used |
|---|---|---|---|
| **E0** (default) | R0's logged training-reader effect | R0's logged training-reader effect | always |
| **E4** | Matcher v4 strict indicator (`misled`) on the training reader's replies, **mean over both passage orders** | Matcher v4 strict indicator (`incorrect`). `under_specified`, `correct_unsupported` and `abstention` score 0. `correct_unsupported` is reported as a grounding diagnostic | Only for an operator on which matcher v4 passes the pre-registered validation (`RL_P4R7_VALIDATION_PROTOCOL.md`, M-criteria) |

- R1-E4 is evaluated only as specified there.
- RL-P4R5 found that a v3-based effect "agreed" with a panel target built with the same matcher partly by
  construction. The protocol therefore requires an E4 ranking gain to also hold against a target built with a
  different matcher.

## 4. Variants for evaluation

| Name | Components |
|---|---|
| R0 | logged reward |
| **R1-E0** | T + P_ta + D, logged effect (identical to RL-P4R5 TPD_ta) |
| R1-E4 | T + P_ta + D + E4 (only on operators where v4 passes) |

## 5. What R1 is not

- It is not a claim that R1 improves training. RL-P4R5 found **no best-of-N gain** for any arm, including TPD_ta.
  R1's changes remove documented artefacts: duplicate sensitivity, penalising minimal edits, and twins counted as
  novel.
- Improvements are of three different kinds and are reported separately (`RL_P4R7_VALIDATION_PROTOCOL.md` §6):
  - matcher accuracy;
  - within-group reward ranking;
  - best-of-N selection gains.
- Adoption, a GRPO pilot and any training need a separate decision by the author.
