# Paper 3 / P0 — Cost estimate

All figures come from `scripts/p0_audit.py` (offline). The inputs are Paper 1's logged token
counts and AWS Price List prices for us-east-1, retrieved 2026-12-06
(`configs/bedrock_prices_us-east-1_2026-12-06.json`, on-demand standard tier). Outputs are in
`reports/p0/` (`pilot_cost_model.csv`, `summary.json`). **No call has been made.** The $20 is a
planning ceiling, not an authorization to spend.

## 1. Prices used (USD per 1M tokens, input / output)

| Model | Price | Model | Price |
|---|---|---|---|
| qwen3-32b | 0.15 / 0.60 | deepseek v3.2 | 0.62 / 1.85 |
| ministral-3-14b | 0.20 / 0.20 | gpt-oss-120b | 0.15 / 0.60 |
| gemma-3-27b | 0.23 / 0.38 | gemma-3-12b | 0.09 / 0.29 |
| mistral-large-3 | 0.50 / 1.50 | nova-pro | 0.80 / 3.20 |
| glm-4.7 | 0.60 / 2.20 | llama 3.3 70B | 0.72 / 0.72 |
| kimi-k2.5 | 0.60 / 3.00 | nova-lite | 0.06 / 0.24 |

Prices are re-checked with the read-only Price List API before each approval request.

## 2. What Paper 1 actually cost (recomputed at today's prices)

| Scope | Per seed run |
|---|---|
| All logged invocations (2 generation, 3 validation and 7 evaluation sessions per seed) | **$39.8** |
| Final invocation only | **$12.1** |
| … QA generation (1,000 candidates; 2.0 calls / candidate; 567 in / 121 out tokens per call) | $0.32 |
| … validation (2.6 calls / candidate; 269 in / 25 out) | $0.14 |
| … conflict alternates + absence judge | $0.02 |
| … evaluation (3 models) + correctness judge | $11.69 |

Generation is about 3% of the cost of a full run; evaluation dominates. Retry factor in the final
invocations: 1.024 attempts per successful call (throttling on Nova Pro and Llama).

## 3. Proposed live pilot (≤ $20 ceiling)

| Step | What | Calls | Expected | Max (×1.5 safety) |
|---|---|---|---|---|
| `Paper 3 / P1` regression | 50 items + 24 judge calls, 3 replicates × 2 paths | 504 | **$0.15** | **$0.23** |
| `Paper 3 / P2` screening | 5 generators × 120 dev chunks (full feedback) | ≈ 21,900 | **$4.78** | **$7.16** |
| Total | | | **$4.93** | **$7.39** |

### P2 screening details (pessimistic assumptions)

| Item | Calls | Priced as | Expected $ |
|---|---|---|---|
| Generation, 600 candidates × 2.0 calls, output ×3 (longer or reasoning outputs) | 1,200 | nova-pro (most expensive candidate) | 1.99 |
| Judge A (2.6 calls / candidate) | 1,563 | deepseek v3.2 | 0.34 |
| Judge B (second independent judge) | 1,563 | deepseek v3.2 | 0.34 |
| Conflict alternates (1 per accepted candidate; acceptance prior 0.75) | 450 | nova-pro | 0.22 |
| Absence judge (2 per accepted candidate) | 900 | deepseek v3.2 | 0.08 |
| Downstream probe: 30 seeds / generator × 18.1 cases × 3 cheap models | 8,130 | gemma-3-12b | 1.06 |
| Correctness judge on the probe | 8,130 | deepseek v3.2 | 0.74 |

**Assumptions and their direction:**
- Acceptance prior 0.75, from Paper 1's 74.8%. Fail-closed two-judge verification will likely
  lower it, which lowers alternate and probe cost.
- Generator output ×3: reasoning models (GLM, Kimi, GPT-OSS) may write more hidden tokens. Each
  generator's real tokens are measured in the first 20 calls; the run stops if the projection
  exceeds the cap.
- Retries are billed as attempts. Throttled attempts are probably not billed, so this
  over-estimates.
- Embeddings for novelty and dedup are not included. The platform's dedup is lexical
  (character n-grams). Semantic novelty would use a small open embedding model on local CPU, at
  $0; this is a new optional dependency, decision D019.

The remaining ~$12.6 of the ceiling is held back, not planned. It covers either a second prompt
template, or a pilot of one new LLM-based operator, each with a separate cost request.

## 4. Targeted reruns of Paper 1 (only if the P1 regression finds material differences)

Costs of the final invocation, per seed run:

| Rerun | Per seed | 3 seeds |
|---|---|---|
| QA generation only | $0.32 | $0.96 |
| Validation only | $0.14 | $0.42 |
| Evaluation of one model + its judge calls | ≈ $3.9 (average; Nova Pro costs more, GPT-OSS less) | ≈ $11.7 |
| Full evaluation (3 models + judge) | $11.69 | $35.1 |
| Full pipeline | $12.1 | $36.5 |

None is proposed now. Paper 3 baselines are recomputed in Paper 3's environment, so a Paper 1
rerun would serve only to explain a discrepancy.

## 5. Later phases (order of magnitude, not requested)

- **P3** bandit tuning: $0, by offline replay on the P2 full-feedback data.
- **P4** confirmatory: generation and verification for 5 methods × 5 seeds × 2–3 test splits at
  about 1,000 requests each is roughly $40–80, dominated by verification. Downstream evaluation
  on ≥ 3 held-out models and 2 RAG configurations is roughly $30–120, depending on panel prices.
  A costed proposal follows P3.
- **P5:** AWS GPU (see Paper 2's infrastructure document for g6e prices), separate approval.

## 6. Budget controls (implemented in P1, before any live call)

- A per-run hard cap in the config (`budget.max_usd`). The guard stops new requests when
  committed spend plus in-flight worst-case spend reaches the cap.
- A ledger: every call's tokens × snapshot price is appended to `data/runs/<run_id>/cost_ledger.jsonl`.
  Totals are reported against AWS Cost Explorer afterwards.
- Stop conditions:
  - error rate > 20% over 50 calls;
  - verifier error rate > 5%;
  - token projection above cap after the first 20 calls of any model;
  - throttling backoff exceeding 10 minutes.
- Caps per approval: P1 regression $1, P2 screening $10, cumulative Paper 3 pilot $20.

## 7. Actual spend (ledger `data/cost_ledger.jsonl`)

| Date | Phase | Run | Calls | USD | Estimate | Cap |
|---|---|---|---|---|---|---|
| 2026-12-06 | P1 | `p1_regression_20261206_165309` (Bedrock path only; gateway 403) | 262 | **0.0666** | 0.15 (two paths) | 1.00 |
| 2026-12-06 | P2 | `p2_calibration_20261206_173902` | 816 | 0.2419 | 0.43 (dry run) | 10.00 (P2) |
| 2026-12-06 | P2 | `p2_screen_20261206_174254` (smoke, 40 units) | — | 0.0277 | | |
| 2026-12-06 | P2 | `p2_screen_20261206_174341` (1,500 units) | 5,422 | 1.0723 | 2.29 (dry run) | |
| 2026-12-06 | P2 | `p2_rescue_*` (format sensitivity) | 42 | 0.0044 | 0.012 | |
| | | **P2 total** | | **1.3463** | 4.78 (P0 estimate) | 10.00 |
| | | **Cumulative** | | **1.4129** | | 20.00 |

The ledger cost is reported tokens × the 2026-12-06 price snapshot. Check it against AWS Cost
Explorer once billing data is available (about 24 h).

