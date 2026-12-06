# Paper 3 — Adaptive failure data synthesis (active)

**Working title:** Adaptive Failure Data Synthesis for RAG Evaluation via Contextual Bandits and
Reinforcement Learning. Venue TBD. Internal ID **Paper 3** (new on 2026-12-06), with its own phase
numbers: write them as `Paper 3 / P0`, `Paper 3 / P1`, and so on.

**Status:** `Paper 3 / P0` (literature review, gap analysis, research design) completed on
2026-12-06 and awaiting the author's review (Gate 0). No inference calls, AWS resources or
training have been used; all P0 work was offline.
- Recommendation: proceed with a revised question. The headline is generator complementarity for
  verified RAG failure data, with adaptive routing tested against strong static baselines.
  See [docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md).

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
| [docs/DECISION_LOG.md](docs/DECISION_LOG.md) | decisions with dates and reasons; open ones are marked "awaiting author" |

## Layout

| Path | Contents |
|---|---|
| `configs/` | `bedrock_prices_us-east-1_2026-12-06.json` (Price List snapshot); run configs follow in `Paper 3 / P1` |
| `scripts/p0_audit.py` | offline audit of Paper 1 logs and pilot cost model (`../../.venv/bin/python scripts/p0_audit.py`, about 2 s, $0) |
| `reports/p0/` | audit outputs: call stats, validation by stratum, failure verification, pilot cost model, summary |
| `data/` | Paper 3 outputs only; Paper 1 inputs are copied here with a hash manifest, never written in place |
| `reviews/`, `paper/`, `notes/` | as in the other papers |

## Rules (in addition to the root [CLAUDE.md](../../CLAUDE.md))

- Ask for approval before any paid Bedrock call; the proposed budget for the first paid pilot is $20 or less.
- Keep LLM weights frozen until `Paper 3 / P5` is approved separately.
- Choose models, prompts and policies on dev data only, and keep the final evaluation data apart.
