# Paper 3 / RL-P4R3: Revised Closed-Book Experiment (plan and cost estimate)

**Status (2026-12-08, RL-P4R4):**
- **Approved by the author** with a hard cap of $1.50 including retries (D089). **Not run yet.**
- **P3.1 released one window for this job only:** Wed Dec 9, from P3.1's "day 2 finished" message (expected about
  01:30 ET) until 20:00 ET; ≤ 1.5M tokens.
- Nothing runs before that message, and nothing during the P3.1 campaign (from about Thu Dec 10, 01:00 ET).
- **Runner:** `scripts/rl_p4r4_closed_book.py`. It refuses to run outside the window, without `--p31-released` or
  without a deadline. Phase ledger `RL-P4R3`; one shared BudgetGuard; token cap 1.5M.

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
