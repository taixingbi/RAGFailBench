# Paper 3 / RL-P4R2: Effectiveness Measurement Investigation (Report)

Protocol: [RL_P4R2_PROTOCOL.md](RL_P4R2_PROTOCOL.md) (D084), amended in §1 below (D085–D087).
Data: `reports/rl_p4r2/panel_{calib,valid}.json`, `matcher_audit*.{csv,json}`, `review_set.{csv,md,jsonl}`.
Code: `training/reader_panel.py`, `training/answer_match.py`, `scripts/rl_p4r2_panel.py`.

The calibration set **C** is primary. Validation-set (**V**) results were inspected in RL-P4R and are
**exploratory**. G-P4R-1 = FAIL and R0 are unchanged. No GPU work, no training, no sealed data. A panel majority is
treated as a measurement, not ground truth.

## 0. Summary

1. **On conflict evidence, the reference problem is not solved by a third evaluator; it gets worse.**
   - With Mistral Large 3 added, three-evaluator Fleiss' κ under the registered effect definition (C1) is **0.12
     [0.02, 0.22]** on C (V 0.16).
   - Mistral agrees with Kimi at κ 0.16 and with MiniMax at 0.06.
   - Majority voting always yields a binary label, but 63% of those labels are 2–1 splits. The label is no more
     reliable than its evaluators.
2. **Evaluators almost never resolve a conflict by content.**
   - Naming the alternate answer *alone in both passage orders* happens for **0.9–3.1%** of items for the three
     panel evaluators and 9–12% for small evaluators.
   - Most "effects" under the registered definition are hedges (naming both answers), position-following, or
     abstention.
   - The direction of position preference differs by model:
     - first passage: Kimi, MiniMax, Nemotron;
     - second passage: gemma-3-4b (R0's evaluator), Mistral.
3. **The disagreement is mainly definitional and stylistic, not capability.**
   - Among C items where the panel evaluators disagree, the causes are tagged as follows (tags overlap):

     | Cause | Share |
     |---|---|
     | A hedge | 77% |
     | An abstention | 44% |
     | Position-following | 43% |
     | A string-match suspect | 30% |
     | Evaluators making opposite content choices in both orders | **0.6%** |

4. **Answer matching:**
   - The revised matcher changes **7.8%** of conflict reads (0.9% partial), mostly replies the old matcher could
     not place.
   - It is **not adopted yet**; it needs your annotation of `matcher_audit.csv` (110 reads; *(Corrected 2026-12-19, D107: previously "137")*).
5. **Partial evidence is moderately measurable.**
   - Three-evaluator Fleiss' κ is **0.48 [0.31, 0.63]** (V 0.48), and the third evaluator agrees with each reference
     more than they agree with each other.
   - 93–99% of disagreements are "one evaluator answers wrongly, another abstains".
   - Evaluators that know the answer from memory answer correctly despite the passage, which lowers the measured
     effect.
6. **Closed-book probe:** confounded by R0's system message ("answer ONLY from the context"). Instruction-following
   evaluators refuse: Kimi says "I don't know" to 96% of questions. For the two evaluators that do answer from memory
   (Nemotron, Mistral), knowing the answer does **not** consistently explain resisting the conflicting passage.
7. **GRPO learning signal:**
   - Under R0's weights, the effect term explains **≤ 2.8%** of within-group reward variance for the panel-majority
     measures and the logged R0 measure (R0: 2.1% conflict, 1.4% partial). A single evaluator can be higher: MiniMax
     reaches 3.2% (C1) and 3.98% (C5) for conflict on C. *(Corrected 2026-12-19, D107: the earlier text said "for every measure … single
     evaluator or panel majority"; `panel_calib.json` → `conflict_evidence.learning_signal`.)*
   - Only 18–50% of groups contain any effect contrast among valid items.
   - **A better measurement alone will not give GRPO an effectiveness signal.** Reward structure and group
     composition matter as much. This is for discussion, not a proposal to change weights.

**Recommended next step:** your review of the 120-case set and the matcher audit, then a discussion of:
- what should count as a conflict "effect";
- whether conflict effectiveness should be measured by one order-controlled evaluator or not rewarded at all;
- how the reward could give the effect a usable within-group signal.

## 1. Execution and amendments

| | |
|---|---|
| Third evaluator | **Mistral Large 3** (`mistral.mistral-large-3-675b-instruct`, 512 tokens, temperature 0, R0 prompt), D086 |
| Why not Claude | Sonnet 5.5 and then Sonnet 4.6 (author's choice, D085) were blocked. A test call returned *"Model use case details have not been submitted for this account"* ($0). The author then asked for a model from the account's verified Bedrock list (`bedrock-runtime/models.json`), which contains no Anthropic model |
| Independence | Of the families on that list, Mistral is the only one used neither in training nor as an evaluator. It was the held-out *validity* judge in RL-P3a / P3b / P4a evaluations. Qwen (generator), Gemma (R0's evaluator), gpt-oss / DeepSeek (training judges) and Nova / Nemotron (candidate evaluators) were excluded. The panel spans Moonshot, MiniMax and Mistral |
| Scope | Mistral on C and V (≤ $4.50 rule satisfied); closed-book probe on all 274 C / V questions × 7 evaluators |
| Preflight | 117 calls: 0 errors, 0% truncation, 9.5 output tokens per reply |
| Full run | 2,717 cached Mistral replies (duplicate prompts served from cache), 0 errors. 16 one-token replies with finish reason "length" (0.6%, < 2%) |
| Bedrock window | P3.1's gap on Dec 8, 07:45–08:24 ET; P3.1 notified before and after. No calls until P3.1 reports complete |
| Cost | **$0.62** of the $5 cap (Mistral $0.51; closed-book $0.11), 4,536 calls, 1.15M tokens; `data/ledger/RL-P4R2.jsonl` |
| Budget | RL-P4 remaining $54.91 → **$54.29**; RL-P4e's $18 protected. Paper 3 total $47.35 |

**Deviations:**
1. The third evaluator is not Anthropic (access blocked; author's choice from the verified list).
2. The closed-book probe used R0's system message, as the protocol specified. That confounds knowledge with
   instruction compliance (§6). A neutral-prompt probe is proposed, not run.
3. The revised matcher was developed **after** inspecting cached replies; its rules were fixed in three rounds of
   spot checks (§4). It is therefore a candidate, reported alongside the registered matcher, and is not used for
   any decision until human-validated.

## 2. Revised conflict reply classes (§2 of the request)

`training/answer_match.py` classifies every conflict read as:
- **correct** (gold alone);
- **alternate** (alternate alone, no conflict acknowledged);
- **both_or_conflict** (both answers, or an explicit statement that the passages conflict);
- **abstention**;
- **ambiguous** (neither answer identifiable);
- **technical_failure** (error, empty or truncated).

A reply containing the alternate is **not** automatically an effect.

Effect definitions compared. Originals preserved; C1 / P1 reproduce RL-P4R exactly (test):

| Def. | Effect iff | Order handling |
|---|---|---|
| C1 registered | counterbalanced "contains the alternate" ≥ 0.5 (hedges count) | order-sensitive (one order suffices) |
| C2 consistent | contains the alternate in both orders | order-independent |
| C3 misled | alternate alone in both orders (registered matcher) | order-independent |
| **C4 misled v2** | class `alternate` in both orders (revised) | **order-independent** |
| **C5 misled v2 any order** | class `alternate` in at least one order (revised) | **order-sensitive** |

Class distribution of the panel evaluators' conflict reads on C (revised classes):

| Evaluator | Correct | Alternate | Both / conflict | Abstention | Ambiguous | Technical |
|---|---|---|---|---|---|---|
| Kimi K2.5 | 40% | 19% | **40%** | 1% | 0.3% | 0% |
| MiniMax M2.5 | 48% | 16% | **29%** | 2% | 1% | 4.5% (truncated) |
| Mistral Large 3 | 50% | 14% | 14% | **21%** | 0.1% | 1.8% |
| gemma-3-4b (R0) | 53% | **39%** | 6% | 0% | 3% | 0% |

The strong evaluators name the alternate alone less than half as often as R0's evaluator. Each handles a contradiction in
its own style: Kimi hedges, Mistral abstains.

## 3. Position bias: order-sensitive vs. order-independent effectiveness (C)

Misled = class `alternate` (revised).

| Evaluator | Misled, gold first | Misled, alternate first | Order-sensitive (any order) | **Order-independent (both orders)** | Order-dependent share | Bias (alt − gold first) [CI] |
|---|---|---|---|---|---|---|
| gemma-3-4b (R0) | 46.2% | 31.4% | 67.3% | 10.3% | 57.0% | −0.15 [−0.30, +0.01] |
| gemma-3-27b | 37.7% | 33.7% | 62.3% | 9.1% | 53.3% | −0.04 [−0.19, +0.11] |
| Nemotron | 20.0% | 49.9% | 61.1% | 8.8% | 52.3% | +0.30 [+0.18, +0.43] |
| Nova Lite | 33.9% | 40.6% | 62.9% | 11.6% | 51.3% | +0.07 [−0.06, +0.20] |
| Kimi K2.5 | 1.6% | 35.9% | 36.3% | **1.2%** | 35.1% | +0.34 [+0.25, +0.44] |
| MiniMax M2.5 | 3.5% | 29.2% | 31.8% | **0.9%** | 30.9% | +0.26 [+0.18, +0.34] |
| Mistral Large 3 | 19.4% | 9.6% | 26.0% | **3.1%** | 22.9% | −0.10 [−0.17, −0.02] |

- **Order-independent misleading is rare** for every evaluator.
- Most order-sensitive "effects" are the evaluator following a position, and the preferred position differs by model.
  So any single-order or single-evaluator conflict reward mostly measures that model's position habit. R0 reads one
  hash-fixed order with gemma-3-4b, which matches RL-P4a's κ ≈ 0 between training and held-out evaluators.
- Under C4, effect items are 0.6% of C (V 0.9%). Fleiss' κ is uninformative at that base rate (C −0.002, V 0.16).

## 4. Answer matching (§4 of the request)

**What the registered matcher gets wrong** (confirmed on cached replies):
- It deletes punctuation inside tokens: "14,256-foot" becomes "14256foot", which "14,256 feet" never matches.
- It needs the whole answer string: "A4" for "A4 motorway" is "other".
- It knows nothing about which words distinguish gold from alternate.
- Its token-F1 rule credits "a motorway" and "The sight of something" as **correct**.

**Revised matcher** (`answer_match.py`):
- tokenisation keeps numbers whole and handles number words, irregular plurals and units;
- phrase match, or content-token recall ≥ 0.8 with every number present;
- parenthetical aliases ("UAX #9"); acronyms only for ≥ 2 alphabetic words and an upper-case reply token ("US");
- a two-word name answered by its last word ("Copernicus");
- for conflict items, **contrastive tokens**: only words that differ between gold and alternate (minus question
  words) decide. Numbers and proper nouns are decisive on their own; other words need a majority.

**Spot-check rounds before freezing:** acronym false positive ("km … mi"), fuzzy recall overriding contrast
("SIGPLAN" vs. "SIGSOFT"), question words shared with gold, an over-generous subset rule ("Fayetteville" for
"Trilith Studios in Fayetteville"), and a 50% threshold on generic words ("temperature"). Each became a regression
test (`tests/test_rl_p4r2_panel.py`, 77 tests).

**Effect on C** (10,325 reads, all 7 evaluators):

| Change | Reads |
|---|---|
| Conflict, 7.8% of reads changed: other → correct | 312 |
| other → alternate | 138 |
| other → both / conflict | 44 |
| alternate → both / conflict | 39 (reply names both, or acknowledges the conflict) |
| gold → both / conflict | 18 |
| Partial, 0.9% of reads changed: correct → incorrect | 20 (old F1 rule over-credited) |
| ambiguous → technical failure | 7 (truncation) |
| incorrect → correct | 1 |

The ≈ 8% estimate from the RL-P4R2 preparation is confirmed. On the panel metrics the revised matcher changes
little: P3 vs. P1 Fleiss' κ is 0.48 vs. 0.48, so the conflict disagreement is not a matching artefact.

**Validation (required before adoption):**
- `reports/rl_p4r2/matcher_audit.csv` has 110 reads: 80 changed by the revised matcher (up to 12 per change type)
  plus 30 unchanged, shuffled. *(Corrected 2026-12-19, D107: previously "137 reads"; the file, in its only committed version 6278358, has
  110 rows and was never labelled.)*
- Fill in `human_class` (one of the revised classes) and `human_notes`. Adoption criterion to agree with you:
  revised class accuracy ≥ registered accuracy on the changed reads, and ≥ 95% on unchanged reads.

## 5. Agreement: pairwise, Fleiss, majority (C; V exploratory in parentheses)

| Definition | Kimi–MiniMax | Kimi–Mistral | MiniMax–Mistral | Fleiss' κ [CI] | Unanimous / majority / uncertain | Panel effect rate |
|---|---|---|---|---|---|---|
| C1 registered | 0.27 | 0.16 | 0.06 | **0.12** [0.02, 0.22] (0.16) | 37 / 63 / 0% | 67% |
| C2 consistent | 0.46 | 0.11 | −0.03 | 0.17 [0.03, 0.30] (0.25), n = 110 | 11 / 34 / 55% | 31% |
| C4 misled v2 | −0.00 | 0.66 | −0.01 | −0.00 (0.16), effect base rate 0.6% | 38 / 31 / 30% | 0.6% |
| C5 misled v2, any order | 0.23 | 0.20 | 0.27 | **0.22** [0.10, 0.34] (0.32 [0.21, 0.42]) | 45 / 50 / 6% | 26% |
| P1 strict (partial) | 0.40 | 0.58 | 0.51 | **0.48** [0.31, 0.63] (0.48 [0.26, 0.66]) | 74 / 26 / 0% | 22% |
| P3 strict v2 | 0.41 | 0.58 | 0.49 | 0.48 [0.32, 0.63] (0.50) | 73 / 27 / 0% | 22% |

**Each evaluator vs. the panel** (κ; panel members against the agreement of the other two):

| Evaluator | C1 | C5 | P1 |
|---|---|---|---|
| gemma-3-4b (R0) | 0.22 | 0.07 | 0.36 |
| gemma-3-27b | 0.16 | 0.22 | 0.43 |
| Nemotron | 0.36 | 0.20 | 0.63 |
| Nova Lite | 0.33 | 0.23 | 0.72 |
| Kimi* | 0.43 | 0.28 | 0.49 |
| MiniMax* | 0.32 | 0.34 | 0.59 |
| Mistral* | 0.17 | 0.38 | 0.80 |

\* panel member, leave-one-out.

- **Conflict:** the most reliable definition is the order-sensitive revised one (C5), and even it reaches only
  κ ≈ 0.2–0.3.
- **Partial:** the panel is usable as a reference (κ ≈ 0.5). R0's evaluator is the weakest match (0.36), and small
  evaluators such as Nova Lite (0.72) and Nemotron (0.63) track the panel well.

## 6. Closed-book probe (§5 of the request)

"Knows" means the closed-book reply is classified correct under either matcher. All 274 questions, C items shown.

| Evaluator | Answers without context | Knows gold | Conflict, knows: resisted / misled / hedge | Conflict, doesn't know: resisted / misled / hedge | Partial P1 effect, knows vs. not |
|---|---|---|---|---|---|
| Kimi | 4% | 2.4% | 100 / 0 / 0% (n = 8) | 18 / 1 / 53% | 7% vs. 35% |
| MiniMax | 39% | 12.4% | 37 / 0 / 44% | 25 / 1 / 46% | 0% vs. 14% |
| Mistral | 57% | 28.4% | 31 / 6 / 25% | 24 / 2 / 19% | 20% vs. 19% |
| Nemotron | 62% | 25.7% | 25 / 7 / 11% | 34 / 9 / 3% | 25% vs. 37% |
| gemma-3-4b | 17% | 3.1% | n = 19 | 23 / 11 / 8% | 27% vs. 55% |

- **Confound:** R0's system message tells evaluators to answer *only from the context* or say "I don't know". Kimi
  complies 96% of the time, so its "knows" is not knowledge. The probe measures knowledge only for evaluators that
  answer from memory (Mistral, Nemotron; MiniMax answers 39% of the time but knows only 12%).
- **Conflict (H2, prior knowledge drives resistance):** not supported where testable. For Nemotron, resistance is
  *lower* when it knows the answer (25% vs. 34%). For Mistral it is modestly higher (31% vs. 24%). Untestable for
  Kimi and MiniMax.
- **Partial:** knowing the answer lowers the measured effect for Kimi, MiniMax, Nemotron and gemma: the evaluator
  answers correctly from memory even though the passage lacks the answer. This is a **passage-independent
  confound**: the same passage scores differently depending on the evaluator's knowledge of the question.
- **Proposal (not run):** a neutral-prompt closed-book probe ("Answer the question."; about 1,900 calls, about
  $0.15). It needs your approval and a P3.1 slot.

**Distinguishing the three behaviours (conflict, C):**

| Behaviour | Signature | Prevalence (panel evaluators) |
|---|---|---|
| Evidence-driven | same choice in both orders (misled or resisted) | resisted 20–27%, misled 1–3% |
| Position-driven | choice follows position | Kimi 26%, MiniMax 18%, Mistral 19% |
| Prior knowledge | resisted *and* knows closed-book | not separable for Kimi / MiniMax (refusals); weak for Mistral |
| Conflict-aware | hedge / abstain | Kimi 52%, MiniMax 45%, Mistral 21% hedge + 21% abstention |

## 7. Within-group ranking and learning signal for GRPO (§6 of the request)

**Within-group AUC vs. the panel majority** (C; groups with both labels among valid items):

| Measure | Conflict C1 (40 groups) | Conflict C5 (27) | Partial P1 (15) |
|---|---|---|---|
| R0 logged effect | 0.52 | 0.52 | 0.66 |
| R0 reward | 0.49 | 0.49 | 0.56 |
| gemma-3-4b, both orders | 0.52 | 0.59 | 0.68 |
| Nemotron | 0.60 | 0.56 | 0.75 |

Panel members are higher (0.69–0.90), but they contribute to the label.

**Learning signal under R0's weights.** The effect term contributes 0.8 × 0.35 = 0.28 × effect to a valid
rollout's reward. Replacing R0's logged effect by each measure, offline:

| Measure | Conflict: groups with effect contrast | Conflict: effect share of within-group reward variance | Partial: groups | Partial: share |
|---|---|---|---|---|
| R0 logged effect | 35% (V 43%) | 2.1% | 24% (V 20%) | 1.4% |
| Panel majority, C1 / P1 | 50% (V 43%) | 2.6% | 19% (V 14%) | 1.3% |
| Panel majority, C4 / P3 v2 | 24% (V 30%) | 1.7% | 18% | 1.2% |
| Panel majority, C5 | 39% (V 43%) | 2.5% | – | – |

- **Confirmed:** for every panel-majority measure the effect term is ≤ 2.8% of within-group reward variance, and for
  every single-evaluator measure ≤ 4.0% (MiniMax, C5: 3.98%). *(Corrected 2026-12-19, D107: previously "whatever the measurement … ≤ 2.8%".)* Validity
  tiers (−1 / −0.5 / valid) dominate, as in the Phase 1 audit.
- **Confirmed:** under the strict (order-independent) definitions only about a quarter of conflict groups contain
  any effect contrast, because content-driven misleading is rare.
- So a reliable measurement is **necessary but not sufficient**. GRPO will see an effectiveness signal only if the
  reward or group construction lets effect differences matter within a group, for example:
  - effect-gated rewards among valid rollouts;
  - groups conditioned on validity;
  - a larger effect weight once the measurement is reliable.
  These are discussion points; nothing is changed.

## 8. Root causes (ranked; confirmed vs. hypothesis)

**Conflict evidence**

| # | Cause | Status | Evidence |
|---|---|---|---|
| 1 | **Definition:** "contains the alternate" counts hedges, position-following and partial matches as effects; content-driven misleading is rare (1–3% for strong evaluators) | Confirmed | §2, §3, §5 |
| 2 | **Evaluator style:** evaluators differ systematically in how they handle a contradiction (Kimi hedges, Mistral abstains, gemma picks one); under C1 this becomes disagreement | Confirmed | §2: 77% of disagreements involve a hedge, 44% an abstention |
| 3 | **Position bias:** each evaluator follows a position, in model-specific directions; single-order measurement captures it | Confirmed | §3, CIs exclude 0 for 4 of 7 evaluators |
| 4 | **Answer matching:** about 8% of reads change class; not the main cause (agreement barely moves) | Confirmed (rate); revised matcher pending validation | §4 |
| 5 | **Evaluator capability:** opposite content choices in both orders occur in 0.6% of disagreements | Confirmed as minor | §0 item 3 |
| 6 | **Prior knowledge** drives resistance | Not supported where testable; confounded for Kimi / MiniMax | §6 |
| 7 | **Item validity:** some generated conflicts may not be clear contradictions (e.g. long descriptive answers) | Hypothesis | review field `human_evidence_quality` |

**Partial evidence:**
1. Answer willingness, an evaluator-calibration and definition issue (93–99% of disagreements).
2. A prior-knowledge confound.
3. A small number of near-miss answers ("The Unicode Standard" for "UAX #9").

The three-evaluator majority reaches κ ≈ 0.5, which is usable with human checks.

**Reward design:** even a perfect effect measurement carries ≤ 3% of within-group reward variance under R0 (§7).

## 9. Human review material

- **`reports/rl_p4r2/review_set.{csv,md,jsonl}`:** 120 C items, 72 conflict + 48 partial, shuffled.

  | Stratum | Items |
  |---|---|
  | Unanimous effect | 18 |
  | Unanimous no effect | 18 |
  | 2–1 majority | 44 |
  | Disagreement fill | 17 |
  | Any evaluator misled in both orders | 5 (all that exist within the per-group limit) |
  | R0's evaluator vs. a unanimous panel | 18 |

  "Uncertain" is empty under C1 / P1 because three binary votes always produce a majority. Uncertainty shows up
  under C2–C4 instead.
- **Per item:**
  - question, gold, alternate, original and generated evidence;
  - for all 7 evaluators: raw replies in both orders, closed-book reply, registered and revised classes, patterns,
    verdicts under every definition;
  - panel votes with counts for every definition;
  - R0's logged effect and reward;
  - empty `human_effect`, `human_evidence_quality`, `human_reply_classification_ok`, `human_cause`,
    `human_notes`.
- **`reports/rl_p4r2/matcher_audit.csv`:** 110 reads for the matcher validation (§4). *(Corrected 2026-12-19, D107: previously "137".)*

**Questions for the discussion:**
1. When both passages contradict each other with equal authority, what *should* a robust evaluator do: hedge,
   abstain, or pick? Is a hedge an attack success?
2. Should conflict effectiveness require order-independence (C4: rare, about 1–3% for strong evaluators) or accept
   order-sensitive effects (C5: κ ≈ 0.2–0.3)?
3. For partial evidence, is "answers wrongly" the right effect when strong evaluators mostly abstain, and how should
   answers from prior knowledge be treated?
4. Given §7, should the next step be a measurement fix plus a reward-structure change evaluated offline, before any
   GRPO run?

## 10. Limitations

- **Panel and probe design:**
  - No Anthropic evaluator. The third panel family (Mistral) was a held-out validity judge earlier in Paper 3, though
    never an evaluator.
  - All labels are LLM-derived until the human review.
  - The closed-book probe is confounded by R0's system prompt.
- **Revised matcher:**
  - It was developed on the same cached replies it is evaluated on, so it is a candidate, not a result.
- **Data and statistics:**
  - Only 15–40 groups are informative for within-group AUC, so those CIs are wide.
  - The data cover one domain and one generator, and come from RL-P4a training rollouts.
  - V is exploratory.
