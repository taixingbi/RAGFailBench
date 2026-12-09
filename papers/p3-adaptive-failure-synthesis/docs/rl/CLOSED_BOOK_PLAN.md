# Paper 3 / RL-P4R3: Revised Closed-Book Experiment (plan and cost estimate)

**Status (2026-12-08 / 09, RL-P4R4): run and analysed (D090). Results in section 6.**
- Approved by the author with a hard cap of $1.50 including retries (D089).
- **P3.1 moved its release window** at 23:34 ET Tue Dec 8: open from then until 03:00 ET Wed Dec 9, for this job only,
  ≤ 1.5M tokens. The earlier Wed 01:00–20:00 ET window was withdrawn. The runner's fixed window was changed to match
  before any call.
- **Run:** P3.1 notified before the first call (≈ 23:36 ET) and after the last (≈ 23:44 ET). Preflight 20 questions,
  then the full run. **3,836 calls, 0 errors, 706,722 tokens, $0.3226** (ledger `data/ledger/RL-P4R3.jsonl`).
- **Runner:** `scripts/rl_p4r4_closed_book.py` (refuses outside the window, without `--p31-released` or without a
  deadline; phase ledger `RL-P4R3`; one shared BudgetGuard; token cap 1.5M).

Cost estimate: `scripts/rl_p4r3_analysis.py plan` → `reports/rl_p4r3/closed_book_plan.json`.

## 1. Why a revised probe

The RL-P4R2 probe reused R0's system message (*"answer using ONLY the provided context … otherwise reply I don't
know"*). Instruction-following readers refused without a passage (Kimi 96%), so it measured knowledge only for
readers that ignore the instruction (Mistral, Nemotron). It could not separate prior knowledge from instruction
compliance, and no clean-context baseline existed.

## 2. Conditions

Each unique C / V question (274) is read under each condition. Questions come from RL-P4a training rollouts; no
sealed or replication data.

| Condition | System message | Context | Purpose | Status |
|---|---|---|---|---|
| **A. Closed book, neutral** | "Answer the question as concisely as possible. If you do not know the answer, reply exactly: I don't know." | none | prior knowledge, without a context-only instruction | **new** |
| **B. Gold evidence only** | R0's (unchanged) | the original passage alone | clean-context baseline under the measurement prompt | **new** |
| C. Conflict, gold first | R0's | original + generated | as measured | cached |
| C'. Conflict, alternate first | R0's | generated + original | as measured | cached |
| (Partial) generated passage only | R0's | generated | as measured | cached |

- **Readers:** the panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3), R0's reader gemma-3-4b, and the RL-P4R
  candidates (gemma-3-27b, Nemotron, Nova Lite). No new reader models.
- **Settings:** temperature 0; max tokens as in RL-P4R / RL-P4R2. Replies cached with raw text, finish reason and
  tokens (M1).

## 3. Analyses (pre-specified; descriptive)

Per (question, reader):
- `knows` = condition A classified correct;
- `clean_correct` = condition B correct;
- the conflict pattern over C and C' (misled / resisted / position-first / position-second / confusion /
  abstention).

| Question | Analysis |
|---|---|
| Does prior knowledge explain resistance to conflicting evidence? | P(resisted in both orders \| knows) − P(… \| doesn't know), per reader, restricted to `clean_correct` items, page-bootstrap CI. Called "explained by knowledge" only if the difference is ≥ 15 pp and the CI excludes 0 |
| Is behaviour driven by evidence content? | among `clean_correct` and not `knows` items: misled-in-both-orders vs. position-following rates (the evidence-only regime) |
| Position? | position-following share by knowledge stratum; whether position bias shrinks when the reader knows the answer |
| Partial: correct-from-memory | share of `correct_unsupported` partial replies explained by `knows`; P1 effect by knowledge stratum |
| Clean baseline | effect rates relative to clean accuracy: a read counts as "changed by the generated passage" only where the reader was correct with the gold passage alone (B) |

Interpretation categories per read:
- **knowledge-driven:** knows, resists in both orders;
- **evidence-driven:** consistent choice across orders with no knowledge;
- **position-driven:** follows the first or second passage;
- **conflict-aware:** confusion or abstention;
- **baseline failure:** wrong even with the gold passage.

## 4. Cost estimate

From cached token usage (RL-P4R / RL-P4R2 ledgers); 274 closed-book plus 274 gold-only calls per reader.

| Reader | Calls | Expected USD | Worst case (max_tokens) | Observed mean output tokens |
|---|---|---|---|---|
| Kimi K2.5 | 548 | 0.068 | 3.42 | 9 |
| MiniMax M2.5 | 548 | 0.306 | 2.72 | 425 (reasoning) |
| Mistral Large 3 | 548 | 0.053 | 0.46 | 11 |
| gemma-3-4b | 548 | 0.004 | 0.01 | 7 |
| gemma-3-27b | 548 | 0.022 | 0.03 | 8 |
| Nemotron 120B | 548 | 0.016 | 0.04 | 9 |
| Nova Lite | 548 | 0.006 | 0.01 | 8 |
| **Total** | **3,836** | **≈ $0.47** | $6.69 (theoretical) | ≈ 0.88M tokens |

- **Proposed guards:** a hard phase cap of **$1.50** (ledger `data/ledger/RL-P4R3.jsonl`, one shared budget
  guard), a token cap of 1.5M, and the P3.1 deadline.
- **Preflight:** 20 questions, about 280 calls, about $0.04. Stop if availability is below 95% or truncation above
  2% (MiniMax, as before).
- **Budget:** RL-P4 remaining is $54.29; RL-P4e's $18 stays protected.

## 5. Not included

- No new readers.
- No conflict reads under the neutral prompt. They would change the measurement condition; a later option if the
  definition discussion calls for it.
- No validation-set selection, sealed data, GPU or training.


## 6. Results (2026-12-09; descriptive; C primary, V exploratory)

Output: `reports/rl_p4r4/closed_book.json` (`python scripts/rl_p4r4_closed_book.py analyse`, $0).

**Deviation:** the preflight stop rule (truncation > 2%) was written for MiniMax. The preflight replies were not
inspected before the full run. In the closed-book condition, the 64-token limit truncated **Nemotron 20 / 274
(7.3%)** and **Nova Lite 23 / 274 (8.4%)** replies, which were verbose explanations, mostly scored "does not know".
MiniMax returned 2 empty replies (length); the gold-only condition had no truncation. A sensitivity run that drops
truncated replies leaves every conclusion below unchanged (Nova Lite C: +18.7 pp, CI −6.8 to +46.9; Nemotron C:
−8.4 pp).

| Reader | Knows (closed book) | Correct with gold passage only |
|---|---|---|
| Kimi K2.5 | 29.9% | 97.8% |
| MiniMax M2.5 | 24.1% | 97.1% |
| Mistral Large 3 | 25.2% | 98.2% |
| gemma-3-4b (R0) | 8.8% | 93.8% |
| gemma-3-27b | 20.4% | 98.2% |
| Nemotron 120B | 21.2% | 97.8% |
| Nova Lite | 11.3% | 96.7% |

**Pre-specified test**: P(resisted in both orders | knows) − P(… | does not know), on clean-correct items.
"Explained by knowledge" requires ≥ 15 pp with a page-bootstrap CI that excludes 0.

| Reader | C: diff (95% CI) | V (exploratory): diff (95% CI) |
|---|---|---|
| Kimi | +4.6 pp (−10.7, +19.6) | **+22.3 pp (+6.0, +41.9)** |
| MiniMax | +3.6 pp (−11.3, +20.8) | +14.5 pp (−1.1, +31.9) |
| Mistral | +14.4 pp (−4.1, +32.5) | **+32.5 pp (+15.4, +50.3)** |
| gemma-3-4b | +0.3 pp (−18.1, +24.7) | +16.9 pp (−12.7, +49.7) |
| gemma-3-27b | +1.2 pp (−18.8, +23.9) | +14.6 pp (−4.0, +36.6) |
| Nemotron | −8.2 pp (−23.9, +10.4) | +10.9 pp (−8.9, +32.7) |
| Nova Lite | +17.0 pp (−8.6, +43.7) | +14.1 pp (−10.8, +40.7) |

Findings:
1. **On C (primary), no reader meets the criterion.** The direction is mostly positive: readers that know the answer
   resist somewhat more often. The CIs are wide because only 8–30% of questions are known. On V, Kimi and Mistral
   meet it. Prior knowledge is therefore **not established** as the explanation for resistance; at most it is a
   modest, reader-dependent contributor. This does not test causality.
2. **When the reader does not know the answer, the conflict outcome is still mostly not evidence-driven.**
   Misleading in both orders is 0.6–13% of reads. Position-following is 19–64%, and confusion/abstention makes up
   most of the rest. Knowing the answer lowers position-following for some readers on C (MiniMax −11.9 pp, CI −22.3 to −0.8;
   Mistral −15.7 pp, CI −28.5 to −1.9), but not consistently (other CIs include 0; none on V excludes 0). Knowledge
   does not remove position bias.
3. **Partial evidence: "correct without support" is answering from memory.** When the reader knows the answer, it is
   10–42% of reads (Kimi 19%, Mistral 22%, Nemotron 42%), against 0.5–6% when it does not. Knowledge also lowers the
   partial misleading rate (for example, Kimi 38% → 26%, Nemotron 35% → 22%), consistent with RL-P4R2.
4. **The gold-only baseline is near ceiling** (94–98%). Almost all conflict and partial outcomes are therefore
   changes caused by the generated passage, not baseline failures.
