# Paper 3 / P0 — Existing component inventory

What Paper 3 can reuse, what must be extended, and what is missing. Paths are relative to the
repository root. "Reuse" means: imported as is, with no copy.

## 1. RAGFailBench platform (`src/ragfailbench/`)

| Component | Path | Paper 3 use | Action |
|---|---|---|---|
| MediaWiki ingest, page filter, dedup, chunker | `sources/mediawiki.py`, `processing/` | Wikipedia data source; new disjoint corpora | reuse; add page exclusion (already planned for Paper 2) |
| Source interface | `sources/base.py` (21 lines) | enterprise documents, knowledge bases, public QA sets | **extend**: file/folder and JSONL sources |
| QA generation + prompts (v3) | `generation/qa_generator.py`, `generation/prompts.py` | LLM generation operator (B00 = these prompts and settings) | reuse; generator model becomes a per-call **action** |
| LLM client (OpenAI-compatible, retries, raw logs with usage and latency) | `generation/llm_client.py` | interface the pipeline calls | **extend** with a Bedrock Runtime backend (§3); keep the default backend for Paper 1 |
| Rule validation, answerability judge, baseline test, quality score, dedup | `validation/` | verification layer, part 1 | reuse; make **fail-closed** explicit (missing or malformed judge output = reject) and add a second judge |
| Seed selection (stratified) | `validation/selection.py` | coverage quotas | reuse |
| Six failure operators + verification | `failures/` (`missing_evidence`, `hard_negative`, `conflict`, `context_noise`, `chunk_boundary`, `evidence_position`, `verify.py`) | deterministic operators, shared by all methods | reuse unchanged |
| Conflict alternates (LLM) | `failures/alternates.py` | LLM generation operator (routable) | reuse |
| Evaluation runner, generation metrics, failure metrics, judge-independence check | `evaluation/` | downstream evaluation layer | reuse; extend the independence check to **generator vs. judge vs. panel** families |
| Regression gate, multi-seed stability | `experiments/regression.py`, `experiments/stability.py` | utility metric: regression-detection power | reuse |
| Bootstrap statistics, human-review export, judge review, validation contribution | `reporting/` | statistics, blinded audit sheets | reuse; add cluster (page-level) bootstrap |
| Schemas | `schemas/`, `src/ragfailbench/schemas/` | output schemas | extend with synthesis-log and bandit-log records |
| Config system | `config.py` | Paper 3 configs | extend: `llm.backend`, generator pool, budget |

**Missing in the platform:** LLM-based failure operators (outdated information, partial evidence,
multi-hop); a document-file source; a budget and cost ledger; synthesis and controller logging;
contextual bandits; semantic embeddings (dedup is lexical, character n-grams).

## 2. Paper 2 RL fundamentals (`papers/p21-rl-robust-rag/rl_fundamentals/`)

| Component | Use | Gap |
|---|---|---|
| `bandits.py`: `EpsilonGreedy`, `UCB1`, `SampleAverageAgent` (`select()` / `update()`), `run_many`, testbeds | B04 non-contextual bandits; simulation harness | no **Thompson sampling**, no **LinUCB**, no action probabilities (propensities), no budget / cost-aware rewards |
| `policy_gradient.py`: `GradientBandit` (softmax policy, gives probabilities) | B04 variant with explicit propensities | — |
| `experiments/style.py` | figure style (validated palette, direct labels, CSV per figure) | reuse |
| Protocol lessons (Paper 2 / P1-C) | tune on seeds 0–19, report on fresh seeds; selection effect observed (0.742 fresh vs. 0.770 on selection seeds) | adopt in EXPERIMENT_PROTOCOL |
| `infra/preflight.py` pattern | read-only AWS calls, account masking | reuse the pattern for a Bedrock preflight (catalog, quotas, prices) |

Importing from another paper's folder breaks the "papers are self-contained" convention.
Proposal: move the bandit agents into the platform (`src/ragfailbench/rl/bandits.py`, torch-free).
Paper 2 then imports them from there, and its tests must still pass. This needs approval because
it touches the paused Paper 2.

## 3. `bedrock-runtime` (private repository; see [BEDROCK_RUNTIME_REVIEW.md](BEDROCK_RUNTIME_REVIEW.md))

| Item | State |
|---|---|
| `ask(model_id, prompt, max_tokens, client)` via Converse | single user turn; no system, temperature, top_p, stop; returns text only |
| Token usage / cost | **not returned** (Converse provides `usage`; `ask()` discards it) |
| Retry / throttling | none in `ask()`; `check_models.py` sets botocore retries = 3 |
| Error handling | exceptions propagate; `check_models.py` records them as strings |
| Logging / observability | none |
| Model version reproducibility | model IDs only; `models.json` is a dated snapshot of callable models and quotas; no per-call record of the resolved model or region |
| Catalog | 46 callable text models in us-east-1, with RPM / TPM quotas |
| Auth | default boto3 chain; region hard-coded |

## 4. Paper 1 artifacts: what can be reused without bias

| Artifact | Reuse | Bias risk / rule |
|---|---|---|
| Corpus (`pilot_stability_corpus`, 768 pages) | dev corpus for P1–P3 only if confirmatory evaluation uses **different pages and a different domain** | generators and judges tuned on it; keep the confirmatory corpus disjoint |
| Clean seeds, failure cases (3 seed runs) | P1 regression items; human-audited subset as a **verification calibration set** | never as confirmatory test data for Paper 3 methods (B00 produced them) |
| Prompts v3, configs | B00 definition | the config's `qa_generation.model` field disagrees with the logs (`qwen3-32b` was called); B00 uses the **logged** model |
| Raw LLM logs (usage, latency, attempts) | cost and latency priors, retry factor (1.024 in the final invocations) | append-only across invocations; use the last invocation per file; not usable for off-policy evaluation |
| Human audits (`reviews/audit_v2`: 50 clean + 54 failure cases, 2 annotators) | prior for verification reliability; part of the Gate 1 calibration set | small n; drawn from B00 outputs only |
| Judge review (`reviews/judge_review_v1`, κ 0.72) | prior for correctness-judge reliability | per-operator κ is low for some operators |
| Evaluation results | reference model behaviour | not comparable to Paper 3 runs unless P1 regression shows parity |

## 5. Offline audit results (P0, zero cost)

`scripts/p0_audit.py` writes these files to `reports/p0/`:
- `call_stats.csv`: per run, stage, model and scope (all logged / last invocation): calls,
  failed attempts, retries, tokens, latency p50 / p95, cost at current prices;
- `validation_by_stratum.csv`;
- `failure_verification.csv`;
- `pilot_cost_model.csv`;
- `summary.json`.

Highlights:
- **Spend:** about $39.8 per seed run over all logged invocations; about $12.1 for one final
  invocation; 96% of that is evaluation and its judge.
- **Errors and retries:** failed attempts were 4.2% for Nova Pro and 1.2% for Llama (throttling)
  over all invocations. The retry factor in the final invocations is 1.024.
- **Validity by stratum:** acceptance differs by answer type (42–91%) and difficulty (63–81%).
- **Automatic failure-verification pass rate by operator:**

  | Operator | Pass rate |
  |---|---|
  | conflict | 100% |
  | context noise | 100% |
  | evidence position | 100% |
  | hard negative | 95.4% |
  | missing evidence | 92.2% |
  | chunk boundary | 81.3% (high severity 69%) |
