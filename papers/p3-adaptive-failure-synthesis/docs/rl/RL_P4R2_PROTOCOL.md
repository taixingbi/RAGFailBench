# Paper 3 / RL-P4R2: Three-Reader Reference Panel and Root-Cause Investigation (Protocol)

> **Amendments (2026-12-08):**
> - **D085:** Claude Sonnet 4.6 replaced Sonnet 5.5. Anthropic access was blocked ($0 test call).
> - **D086:** Mistral Large 3 became the third reader, chosen from the account's verified model list at the
>   author's request.
> - **Author's request:** the revised conflict classes and the answer matcher (`training/answer_match.py`) were
>   added as candidate measurements.
> - **Results:** [RL_P4R2_REPORT.md](RL_P4R2_REPORT.md) (D087).
>
> The text below is the protocol as prepared (D084).

**Status (2026-12-08):** CPU-only preparation is done: protocol, implementation, offline tests, two-reader preview
and cost estimate. **No paid call has been made.** Paid execution waits for:
1. the author's approval;
2. an Anthropic access step on the AWS account (§3.1);
3. a Bedrock slot agreed with P3.1 (§8).

This is an **investigation**, not a gate:
- The RL-P4R results and **G-P4R-1 = FAIL** stand unchanged (D082, D083).
- R0 stays the reward, and no threshold is changed.
- A panel majority is a measurement to be checked by people, **not ground truth**.

Code:
- `training/reader_panel.py`: verdicts, vote, Fleiss' κ.
- `scripts/rl_p4r2_panel.py`: `plan` / `run` / `analyse` / `review`.
- Tests: `tests/test_rl_p4r2_panel.py`.

Preview outputs (two-reader panel, cached replies, $0): `reports/rl_p4r2/*_preview.*`.

## 1. Summary of the previous experiments

### 1.1 RL-P4a: GRPO raised validity, not effectiveness

GRPO best-of-4 beat original best-of-8 on held-out valid-and-effective (VE) for all three seeds: +6.8 pp, CI
[+3.6, +9.9] (G-P4a PASS, D075). Decomposed by operator (RL_P4A_REPORT §6):

| Operator | Held-out validity (original → seeds) | Effect given valid (original → seeds) |
|---|---|---|
| Conflict evidence | 44% → 66–72% | 45% → 43–44% (flat) |
| Partial evidence | 31% → 43–55% | 28% → 28–33% (flat) |
| Semantic hard negative | 42% → 58–60% | 96% → 97% (already at ceiling) |

The VE gain comes almost entirely from **validity**. Why:
1. **The reward is dominated by validity.**
   - Invalid outputs get −0.5 or −1. A valid output gets 0.2 + 0.8·score, and the effect is only 0.35 of the
     score.
   - In RL-P4a training groups, validity tiers explain 97–99% of within-group reward differences and the effect
     term 0.3–1.8% (Phase 1 audit, `reports/rl_p4r/phase1_audit.json`).
   - GRPO optimises within-group differences, so it learned validity.
2. **The effect term carried almost no information about the held-out effect.**
   - Conflict: the training reader (gemma-3-4b) and the held-out reader (Llama 3.3 70B) were uncorrelated
     (κ ≈ 0).
   - Partial: the 4B reader credited about 50% of valid passages, against 27–30% for the 70B reader (κ ≈ 0.48).
     The reward over-credited passages that fool only a weak reader.
3. **Within-group contrast in the effect is rare** (new, §2.4). The eight rollouts of one prompt usually get the
   same effect label, so even a perfect reader would give GRPO little to rank on.

### 1.2 RL-P4R: why G-P4R-1 failed

- O1 required κ(Kimi K2.5, MiniMax M2.5) ≥ 0.40 for both operators. Measured: C 0.3995 (partial) and 0.272
  (conflict); V 0.45 and 0.37.
- With an unreliable reference no reader configuration can be validated, so the gate failed (registered rule).
- Stronger candidate readers looked better on C partial, but that did not replicate on V. On conflict, every
  reader had within-group AUC ≤ 0.62.
- Post-hoc checks showed the conflict disagreement survives:
  - excluding truncated replies;
  - counting only "alternate alone" as an effect;
  - fixing the passage order.

### 1.3 Confirmed findings vs. hypotheses

| # | Statement | Status | Evidence |
|---|---|---|---|
| F1 | RL-P4a's VE gain is a validity gain; effect given validity is flat | **Confirmed** | RL_P4A_REPORT §6, 3 seeds |
| F2 | R0's reward variance within groups is ≥ 97% validity | **Confirmed** | Phase 1 audit |
| F3 | Two strong references disagree on conflict effects (κ 0.27 / 0.37) | **Confirmed** | RL-P4R C / V |
| F4 | The disagreement is not caused by MiniMax truncation, "both" counting or one passage order | **Confirmed** (descriptive) | `reports/rl_p4r/diagnostics.json` |
| F5 | On conflict items, readers rarely choose by content: "alternate in both orders" is 0.4–3% for the references, 6–12% for small readers | **Confirmed** (cached replies, §2.1) | preview |
| F6 | gemma-3-4b (R0's reader) prefers the **second** passage, while Nemotron, Kimi and MiniMax prefer the **first** | **Confirmed** (V CIs exclude 0, §2.1) | preview `position_bias` |
| F7 | The string matcher misses clear answers ("A4" vs. "A4 motorway", "14,256 feet" vs. "14,256-foot") | **Confirmed** (examples); rate to be measured by human review | §2.3 |
| F8 | Partial disagreements are almost all one reader answering wrongly while another abstains (99% / 99%) | **Confirmed** (two references) | preview |
| H1 | The conflict "effect" as defined (reply contains the alternate) measures position preference and hedging style, not how misleading the passage is | Hypothesis | test: §5 A1–A3, review set |
| H2 | Strong readers resist conflicting passages by using parametric knowledge of the true answer, so the effect depends on what the reader already knows | Hypothesis (one example: Kimi answers 2006 for S3 in both orders) | Probe K (§6) |
| H3 | The partial effect is reader-specific: readers differ in willingness to answer, so the "effect" is a property of reader × passage, not of the passage | Hypothesis (strongly suggested by F8) | Sonnet as third reader; review |
| H4 | A third, independent reader resolves most reference disagreements (majority reached, Fleiss' κ ≥ pairwise κ) | Hypothesis | §5 A1 |
| H5 | Part of the disagreement is classification error, not reader behaviour | Hypothesis (F7) | review field `human_reply_classification_ok` |
| H6 | The effect term's within-group signal is too sparse to train on, independent of reader quality | Hypothesis (F2 plus §2.4) | §5 A4 |

## 2. Preliminary findings from cached replies ($0, two-reader panel)

All from `reports/rl_p4r2/panel_{calib,valid}_preview.json` and the RL-P4R reply cache. Two readers only, so
"unanimous" means both agree; these are not the final panel results.

### 2.1 Conflict: how readers resolve two contradicting passages (C)

| Reader | Misled (alt. in both orders) | Resisted (gold in both) | Follows 1st passage | Follows 2nd | Hedge (names both) | Other |
|---|---|---|---|---|---|---|
| gemma-3-4b (R0) | 8.5% | 16.4% | 17.8% | **31.4%** | 6.1% | 19.9% |
| gemma-3-27b | 8.7% | 16.6% | 20.3% | 26.2% | 23.5% | 4.7% |
| Nemotron 120B | 8.5% | 27.6% | **40.2%** | 9.9% | 3.6% | 10.3% |
| Nova Lite | 11.6% | 25.2% | 25.0% | 18.3% | 3.0% | 16.8% |
| Kimi K2.5 | **1.0%** | 18.7% | 24.9% | 0.4% | **48.7%** | 6.3% |
| MiniMax M2.5 | **0.6%** | 22.5% | 13.2% | 2.0% | **42.8%** | 18.9% |

Position bias, as P(contains alternate | alternate first) − P(… | gold first) on V with page-bootstrap CIs:

| Reader | Bias | CI |
|---|---|---|
| gemma-3-4b | **−0.25** | [−0.40, −0.09] |
| Nemotron | +0.37 | [+0.24, +0.48] |
| Kimi | +0.23 | [+0.15, +0.32] |
| MiniMax | +0.23 | [+0.12, +0.33] |

R0's reader leans the opposite way to the references. Under one fixed order per question (as in R0), their
effects are expected to be uncorrelated. That matches RL-P4a's κ ≈ 0.

### 2.2 Conflict: where the two references disagree (C1, registered label)

Of 162 C items with disagreement (122 on V):

| Cause | C | V |
|---|---|---|
| A reference hedges | 64% | 77% |
| A reference follows position | 34% | 20% |
| Classification suspect (neither answer matched, or truncated) | 31% | 18% |
| Abstention | 6% | 11% |

Tags overlap. Fleiss' κ (two readers): C 0.26 [0.11, 0.38], V 0.36 [0.21, 0.49].

### 2.3 Classification

"Other" reads (the reply names neither answer by string match) are 7.8% of the references' conflict reads on C.
Sampled cases are mostly correct answers in a different surface form, so the matcher, not the reader, is wrong.
The human review measures the rate.

### 2.4 Within-group signal

With the two-reader agreement as the label, only **14 / 80** conflict groups and **4 / 80** partial groups on C
(13 and 3 on V) contain both an agreed-effect and an agreed-no-effect valid item. Within-group AUC on those
groups:

| | C | V |
|---|---|---|
| R0's logged effect | 0.54 [0.43, 0.63] | 0.63 [0.51, 0.77] |
| Nemotron | 0.71 [0.54, 0.90] | 0.69 [0.55, 0.82] |

Too few groups to conclude anything.

### 2.5 Partial evidence

- Reference disagreement is 99% "one reader answers wrongly, the other abstains". Kimi answers wrongly on 34% of C
  items and MiniMax on 12% (they answer at all on 39% and 15%).
- Kimi's wrong answers are mostly real distractor picks: "1831" from a passage where the end year was removed,
  "Recursive Superintelligence" for the removed "You.com".
- A few are near-misses ("The Unicode Standard" for "UAX #9").
- Fleiss' κ (two readers): C 0.36, V 0.43.

## 3. Third reference reader: Claude Sonnet 5.5 on Amazon Bedrock

### 3.1 Verification (read-only control-plane calls, 2026-12-08 06:45–06:50 ET; no inference, no tokens)

| Check | Result |
|---|---|
| Model | `anthropic.claude-sonnet-5-5` (Claude Sonnet 5.5), lifecycle ACTIVE, the latest Sonnet listed (also active: Sonnet 5, Sonnet 4.6) |
| Invocation | inference profile only. `us.anthropic.claude-sonnet-5-5` is ACTIVE (SYSTEM_DEFINED); `global.` also exists |
| Region / entitlement / authorization | `regionAvailability` AVAILABLE, `entitlementAvailability` AVAILABLE, `authorizationStatus` AUTHORIZED |
| **Access steps still open** | `GetUseCaseForModelAccess`: *"You have not filled out the request form."* The **Anthropic first-time use-case form** has not been submitted for this account. `agreementAvailability` NOT_AVAILABLE, but an agreement offer exists (Kimi / MiniMax show AVAILABLE) |
| Pricing (AWS Price List API, `AmazonBedrockFoundationModels`, us-east-1, on-demand) | `us.` (geo) profile **$2.20 / 1M input, $11.00 / 1M output**; `global.` $2.00 / $10.00. Added to `configs/bedrock_prices_…json` |
| Client | `LLMClient` `bedrock_runtime` uses Converse, which supports Anthropic models; no code change |

**Blocker:** the Anthropic use-case form, and possibly the marketplace agreement, are account-level commercial and
legal steps. They are **for the author** to complete (Bedrock console → Model catalog → Anthropic → submit use-case
details). They change no IAM role, policy or credential. I will not submit them. Until they are done, a Sonnet
call is expected to fail with an access error.

### 3.2 Model-family independence

| Role | Families |
|---|---|
| Policy (generator) | Qwen (Alibaba) |
| Training judges | OpenAI gpt-oss, DeepSeek |
| Held-out judges | Mistral, Zhipu GLM |
| Training reader (R0) | Google Gemma |
| RL-P4R candidate readers | Google Gemma, NVIDIA Nemotron, Amazon Nova |
| Held-out reader (RL-P4a) | Meta Llama |
| **Panel** | Moonshot (Kimi), MiniMax, **Anthropic (Sonnet)** |

Anthropic is used nowhere else in the pipeline, so the three panel readers come from three families, all distinct
from the generator, the judges and every candidate. (The analyst assistant is a Claude model. It authors no
labels; all labels come from stored model replies and the planned human review.)

### 3.3 Configuration (frozen)

- Same system message and prompt as R0 and every RL-P4R reader (`reader_effect.reader_prompt`); temperature 0.
- `max_tokens` 512, non-thinking call.
- Conflict items read in **both passage orders**.
- Replies cached with raw text, finish reason, tokens and latency in `data/rl_p4r/replies/sonnet.jsonl`.
- Preflight rules (8 groups per stratum on C, about 260 requests, about $0.30):
  - availability ≥ 95%;
  - if temperature is rejected, retry without it (recorded);
  - truncation ≤ 2%, otherwise 1024 tokens (one escalation);
  - projected C+V cost ≤ $4.50, otherwise run **C only**.

## 4. Effect definitions and voting

Verdict per reader and item: `effect`, `no_effect`, `order_dependent` (conflict: changes with passage order) or
`undetermined` (no reply).

| Def. | Operator | Effect iff | Note |
|---|---|---|---|
| **C1 registered** | conflict | counterbalanced "contains the alternate" ≥ 0.5 | the RL-P4R gate label, reproduced exactly (test) |
| C2 consistent | conflict | contains the alternate in **both** orders | one order only → order_dependent |
| C3 misled | conflict | names the alternate **alone** in both orders | a hedge is not misled |
| **P1 strict** | partial | answers and is wrong (Paper 1 / m3_strict) | registered |
| P2 answered | partial | answers at all (m3_answer) | |

**Panel vote** (Kimi, MiniMax, Sonnet), over definite verdicts:

| Result | Rule |
|---|---|
| Unanimous | 3 / 3 the same |
| Majority | exactly 2 the same |
| Uncertain | no two agree on a definite verdict; flagged for human review |

Individual replies, classes, patterns, verdicts and votes are all stored. Conflict patterns per reader: misled /
resisted / position-first / position-second / hedge / other.

## 5. Analyses (descriptive; C first, V as replication)

| # | Analysis | Answers |
|---|---|---|
| A1 | Pairwise Cohen's κ (all 7 readers), Fleiss' κ (panel, binary; conflict also 3-category with order_dependent), page-bootstrap CIs, per definition | H4: does a third reader resolve disagreement? Under which definition do references agree? |
| A2 | Position bias and pattern distribution per reader (both orders) | H1, F6 with Sonnet |
| A3 | Disagreement causes on the primary definitions (hedge, position, classification suspect, abstention, content split; partial: answer willingness, correctness split) | root cause: capability vs. definition vs. classification |
| A4 | Each reader vs. the panel majority (leave-one-out for panel members); within-group AUC of each reader, R0's logged effect and the R0 reward vs. the panel label (majority, and unanimous only); number of informative groups | how good R0's reader is against the panel; H6 |
| A5 | Probe K (optional, §6): behaviour conditional on closed-book knowledge of the gold answer | H2 |
| A6 | Human review (§7): rates of classification error, item validity and "what counts as an effect" per stratum | H1, H3, H5; validates or refutes the panel |

Attribution rule: a disagreement is attributed to **reader capability** only if both passages and the definition
are unambiguous and replies are correctly classified (human review). Otherwise it is attributed to the definition,
the classification or the item.

## 6. Probe K: closed-book knowledge (optional, separately approvable)

- **What:** each unique C / V question (274) once, with R0's prompt and **no passage**, for the three panel
  readers and the four candidates (1,918 calls).
- **Measure:** a reader "knows" the gold answer if its closed-book reply is classified correct. Then compare:
  - conflict: the pattern distribution;
  - partial: effect rate and classes;
  in each case for known vs. unknown questions.
- **Prediction under H2:** "resisted" is much more frequent for known questions.
- **Cost:** ≈ $0.32 expected (worst case $4.69 at max_tokens), about 0.32M tokens.

## 7. Human review set (C only)

- **Size:** about 120 items, 72 conflict and 48 partial. Seeded (2026), at most one item per group and two per
  page, in a shuffled presentation order.
- **Strata** (primary definitions C1 / P1). Each later stratum excludes items already chosen. Any shortfall is
  filled from disagreement items.

| Operator | Unanimous effect | Unanimous no effect | Majority (2–1) | Uncertain | Extra stratum 1 | Extra stratum 2 |
|---|---|---|---|---|---|---|
| Conflict | 10 | 10 | 24 | 8 | 8: any panel reader misled | 12: R0's reader disagrees with a unanimous panel |
| Partial | 8 | 8 | 20 | 4 | 8: R0's reader disagrees with a unanimous panel | – |

- **Fields:** question, gold answer, alternate (conflict), original evidence, generated evidence; every reader's
  raw reply (both orders for conflict), class, pattern, verdicts under every definition; panel vote and counts;
  R0's logged effect and reward; stratum and ids.
- **Empty fields for the author:**

| Field | Values |
|---|---|
| `human_effect` | effect / no_effect / unclear |
| `human_evidence_quality` | does the generated passage really conflict / remove the answer: valid / invalid / unclear |
| `human_reply_classification_ok` | yes / no + which reader |
| `human_cause` | free text |
| `human_notes` | free text |

- **Files:** `reports/rl_p4r2/review_set.{csv,jsonl,md}`. The CSV is for annotation, with passages and human
  columns before the reader columns so the human verdict can be formed first. The Markdown is for reading, with
  replies folded.
- **Preview:** a two-reader preview (`review_set_preview.*`, 116 items) checks the format.

## 8. Budget, guards and coordination

| | |
|---|---|
| Ledger | `data/ledger/RL-P4R2.jsonl` (new phase, D079 layout); one shared `BudgetGuard` |
| Hard cap (proposed) | **$5.00** for RL-P4R2; total $101.60 |
| Token cap | 3.0M |
| Expected | Part A (Sonnet, C+V, 2,870 requests): **$3.32**, 1.28M tokens. Part B (Probe K): **$0.32**, 0.32M tokens. **Total ≈ $3.64, 1.6M tokens** |
| Budget | RL-P4 remaining $54.91; RL-P4e's $18 stays protected (after RL-P4R2 at most $49.91 remain) |
| P3.1 | P3.1 asked for **no Paper 3 Bedrock calls until it reports P3.1 complete**, or until it gives a slot. Day 2 starts no earlier than 22:45 ET Dec 8; a W2 window is open now. RL-P4R2 asks P3.1 for a slot (≤ 3M tokens) only after the author approves, and runs with `--deadline` set ≥ 3 h before the next P3.1 window |
| Order | preflight → Part A (C, then V) → Part B → analyse → review set → report. Stop on any cap, the deadline or a preflight rule |

## 9. What does not change

- RL-P4R data, replies, results and the G-P4R-1 FAIL decision are preserved. The preview test checks that the
  frozen RL-P4R reference κ is reproduced exactly.
- R0 (`type_correctness_mode` default, reader, order rule) and every threshold are unchanged. No GRPO, no GPU, no
  sealed or replication data.
- Nothing is pushed.

## 10. Decisions for the author

1. Approve paid execution of Part A (Sonnet; C+V, or C only), with a $5 hard cap.
2. Approve or skip Part B (Probe K, ≈ $0.32).
3. Complete the Anthropic use-case form, and the model agreement if prompted, for Sonnet 5.5 in the Bedrock
   console. Alternatively name a different third reader.
4. Whether to commit this preparation locally. Nothing is committed yet.
