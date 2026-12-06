# Paper 3 — Adaptive failure data synthesis (active)

**Working title:** Adaptive Failure Data Synthesis for RAG Evaluation via Contextual Bandits and
Reinforcement Learning. Venue TBD. Internal ID **Paper 3** (new on 2026-12-06), with its own phase
numbers: write them as `Paper 3 / P0`, `Paper 3 / P1`, and so on.

**Status:** Gate 0 approved (2026-12-06). **`Paper 3 / P1` complete** (Bedrock Runtime
integration, budget guard, regression check). Waiting for approval of `Paper 3 / P2`; see
[docs/P1_REPORT.md](docs/P1_REPORT.md).
- Spent so far: **$0.0666** of the $20 cumulative cap.
- No GPU work, AWS instances or training.

**Goal:** improve the validity, diversity, realism and cost efficiency of synthetic RAG failure
data, by choosing among frozen hosted LLMs and synthesis strategies with contextual bandits. LLM
training (GRPO) is an optional final phase that needs separate approval.

Builds on Paper 1 (RAGFailBench, [`../bigdata2026-ragfailbench/`](../bigdata2026-ragfailbench/)),
whose artifacts are read only and never modified. It reuses the platform (`src/ragfailbench/`) and
the RL fundamentals of Paper 2 ([`../p21-rl-robust-rag/`](../p21-rl-robust-rag/)). Hosted models
are called through AWS Bedrock, with
[taixingbi/bedrock-runtime](https://github.com/taixingbi/bedrock-runtime) as the preferred
invocation layer.

## Documents

| Document | Contents |
|---|---|
| [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md) | objective, hypotheses, P0 findings, phases and gates, implementation roadmap, risks |
| [docs/LITERATURE_REVIEW.md](docs/LITERATURE_REVIEW.md) | related work, with verification status per source |
| [docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md) | gap and novelty analysis, recommendation |
| [docs/COMPONENT_INVENTORY.md](docs/COMPONENT_INVENTORY.md) | reusable platform, Paper 2 and `bedrock-runtime` components; reuse rules for Paper 1 artifacts |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | data sources, synthesis engine, generator pool, verification, controller, downstream evaluation, code placement |
| [docs/EXPERIMENT_PROTOCOL.md](docs/EXPERIMENT_PROTOCOL.md) | hypotheses and decision rules, baselines B00–B07, splits, metrics, statistics, logging, `Paper 3 / P1` regression |
| [docs/REWARD_DESIGN.md](docs/REWARD_DESIGN.md) | validity-gated reward, variants, reward-hacking controls, sensitivity |
| [docs/COST_ESTIMATE.md](docs/COST_ESTIMATE.md) | prices, Paper 1 costs, the ≤ $20 pilot, budget controls |
| [docs/BEDROCK_RUNTIME_REVIEW.md](docs/BEDROCK_RUNTIME_REVIEW.md) | review of the private `bedrock-runtime` repository; integration options |
| [docs/P1_REPORT.md](docs/P1_REPORT.md) | P1 results: integration, tests, regression check, cost, limitations, Gate 1 status |
| [docs/DECISION_LOG.md](docs/DECISION_LOG.md) | decisions with dates and reasons; open ones are marked "awaiting author" |

## Layout

| Path | Contents |
|---|---|
| `configs/` | `bedrock_prices_us-east-1_2026-12-06.json` (Price List snapshot); run configs follow in `Paper 3 / P1` |
| `scripts/p0_audit.py` | offline audit of Paper 1 logs and pilot cost model (`make p0-audit`, about 2 s, $0) |
| `scripts/p1_regression.py` | regression check: `make p1-select`, `make p1-dry-run`, `make p1-report` (offline); `make p1-regression-PAID` |
| `data/cost_ledger.jsonl` | every paid call: tokens, USD, phase, run; read by the budget guard (caps P1 $1, P2 $10, total $20) |
| `data/regression/` | 50 regression items with hash manifest; run outputs |
| `reports/p1/` | regression comparison (`regression_summary.json`, per-item labels, token pairs) |
| `reports/p0/` | audit outputs: call stats, validation by stratum, failure verification, pilot cost model, summary |
| `data/` | Paper 3 outputs only; Paper 1 inputs are copied here with a hash manifest, never written in place |
| `reviews/`, `paper/`, `notes/` | as in the other papers |

## Rules (in addition to the root [CLAUDE.md](../../CLAUDE.md))

- Ask for approval before any paid Bedrock call; the proposed budget for the first paid pilot is $20 or less.
- Keep LLM weights frozen until `Paper 3 / P5` is approved separately.
- Choose models, prompts and policies on dev data only, and keep the final evaluation data apart.
