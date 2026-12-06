# Paper 3 / P1 — Bedrock Runtime integration and regression check: report

Date: 2026-12-06. Status: **P1 complete; Gate 1 partly met (runtime compatibility: yes;
verification reliability: not yet).** Waiting for the author's approval before `Paper 3 / P2`.

## 1. What was built

### bedrock-runtime (local checkout `model-serving/bedrock-runtime`, commit `29c0ab6`, not pushed)

`bedrock_runtime.converse()`, an installable package (`pyproject.toml`), sits next to the
unchanged `main.py` and `check_models.py`.

| Feature | Implementation |
|---|---|
| System prompts | `system=` argument and OpenAI-style `system` messages → Converse `system`; same-role messages merged |
| Inference parameters | `max_tokens`, `temperature`, `top_p`, `stop` → `inferenceConfig` |
| Token usage, latency | `input_tokens`, `output_tokens`, `total_tokens`, wall-clock and server latency, request ID, request hash |
| Structured errors | `ConverseResult.ok / error_type / error_message / retryable / attempt_errors`; API errors never raise; `raise_for_error()` |
| Retries | throttling, capacity, timeouts, HTTP 429 / 5xx; exponential backoff (2 s, cap 60 s, ±25% jitter); botocore retries off, so attempt counts are exact; other errors fail fast |
| Logging | optional JSONL: one record per failed attempt and one summary; no prompt or output text unless `log_content=True`; credentials never touched |
| Configuration | `profile=`, `region=` per call; cached clients |
| Reasoning models | reasoning blocks returned apart from text |
| Backward compatibility | `main.py` and `check_models.py` byte-identical; a test checks `ask()`'s signature and request |

**Tests:** 18 offline tests with a fake client, all passing.

### Platform (`src/ragfailbench/`)

| File | Change |
|---|---|
| `generation/bedrock_backend.py` (new) | alias → Bedrock ID map (Paper 1 aliases); OpenAI-shaped responses; lazy import of the package |
| `generation/llm_client.py` | `backend="openai_compat"` (default, unchanged) or `"bedrock_runtime"`; AWS profile / region; optional `budget_guard`; raw log records keep Paper 1's fields and add `bedrock_model_id`, `region`, `request_hash`, `server_latency_ms`, `stop_reason`, `attempt_errors`, `response_format_dropped` |
| `config.py` | `llm.backend`, `llm.aws_profile`, `llm.aws_region`, `llm.bedrock_model_ids` (defaults keep Paper 1 behaviour) |
| `budget.py` (new) | `PriceTable` (fails closed on unknown models), `BudgetGuard` |
| `pyproject.toml` | `bedrock` extra pinned to `bedrock-runtime @ git+https://github.com/taixingbi/bedrock-runtime.git@29c0ab65…` |

`BudgetGuard` works as follows:
- It reserves each call's worst-case cost (conservative input-token estimate plus the full
  `max_tokens` at the model's price).
- It refuses the call if spent + in-flight + this reservation would pass any cap, so it stops
  **before** a cap is exceeded.
- It commits the actual cost from the reported usage, or the worst case if usage is missing.
  Timed-out attempts count at worst case; throttling and validation errors cost $0.
- Its caps cover the phase, the run and the total, and persist across processes through the
  JSONL ledger.
- It also stops when the error rate exceeds 20% over the last 50 calls.

**Tests:** 24 new tests (bedrock backend and budget guard), with a fake Converse function, no
boto3 and no network. The whole repository runs 204 tests, all passing. `make check-paper` still
passes: Paper 1 text outputs are byte-identical and the Paper 1 folder is untouched.

### Paper 3 tooling

- `scripts/p1_regression.py`:
  - `select` (offline, hash manifest);
  - `run --dry-run` (offline, replays logged Paper 1 outputs through the real code path);
  - `run` (paid, budget-guarded);
  - `report` (offline).
- Makefile targets marked offline or PAID.
- Ledger: `data/cost_ledger.jsonl`.

## 2. Regression check

**Items:** 50 items from Paper 1 seed run `pilot_stability_s42`, copied with a sha256 manifest
(`data/regression/manifest.json`):

| Stratum | Items |
|---|---|
| QA generation | 10 (4 easy, 4 medium, 2 hard) |
| Validation | 10 (5 accepted, 5 rejected) |
| Conflict alternates | 6 (4 ok, 2 not ok) |
| Evaluation | 18 (3 models × 6 conditions, severities rotated) |
| Closed-book | 6 |

**Method:** the same platform functions as the Paper 1 pipeline built every prompt, and each item
ran 3 times. Run `p1_regression_20261206_165309`; results are in
`data/regression/runs/p1_regression_20261206_165309/` and `reports/p1/`.

**Old gateway path: unavailable.** The Paper 1 Lambda gateway URL returned **HTTP 403
Forbidden** to the connectivity probe, and the script dropped that path, as planned. The
comparison is therefore Bedrock Runtime (3 replicates) against the one logged Paper 1 output.
Model drift since October 2026 and path differences cannot be separated.

### Results against the pre-registered criteria (EXPERIMENT_PROTOCOL §9)

| Quantity | Result | Criterion | Verdict |
|---|---|---|---|
| Model IDs | `qwen.qwen3-32b-v1:0`, `us.amazon.nova-pro-v1:0`, `us.meta.llama3-3-70b-instruct-v1:0`, `openai.gpt-oss-120b-1:0`, `deepseek.v3.2`, exactly as Paper 1 logged them | identical | **pass** |
| Inference parameters, message split | identical by construction (same platform code; system → Converse `system`). The gateway's own mapping could not be inspected (403) | identical | pass (on our side) |
| Prompt tokens vs. Paper 1 logs (QA generation, the only stage with item-level logged usage) | **30 / 30 identical** (relative difference 0.0) | within ±2% | **pass** |
| Parse / schema | 100% parse (QA generation, judges, alternates); 0 empty outputs | 100% | **pass** |
| Evaluation labels (correct, abstained, judge verdict, conflict outcome; 24 items) | disagreement with logged **0%**; within replicates 0% | ≤ within + 10 pp | **pass** |
| Evaluation prediction text | 13.9% vs. logged; 15.3% within replicates | ≤ within + 10 pp | pass |
| QA generation question / gold answer (T = 0.2) | 56.7% / 36.7% vs. logged; 50.0% / 30.0% within | ≤ within + 10 pp | pass |
| Validation labels (10 items) | answer supported 16.7% vs. logged (6.7% within, **at the margin**); answer unique 3.3% (6.7%); baseline correct 13.3% (13.3%); answerable and question clear 0% | ≤ within + 10 pp | pass (one borderline label, one item) |
| Conflict alternates (T = 0) | text 38.9% vs. logged (33.3% within); acceptance check 0% | ≤ within + 10 pp | pass |
| Errors, throttles, retries | **0** failed calls, 0 retries, 0 empty outputs (261 calls) | no new error class | **pass** |

### Findings

1. **Paper 1's prompts reach the models unchanged through Bedrock Runtime.** Identical prompt
   token counts and identical model IDs confirm template, system-prompt and model parity.
2. **Bedrock is not deterministic at temperature 0** for `qwen3-32b`. Repeated identical requests
   gave different conflict alternates, judge verdicts and baseline answers (e.g. "Syracuse" vs.
   "Buffalo, New York"; "University of Leiden" vs. "Utrecht University"). All disagreements
   with Paper 1's logs are of the same size as this replicate-to-replicate variation, and they
   sit on borderline items: rejected validation candidates and alternates.
   **Consequence for P2 onward:** single-run labels from LLM verifiers carry noise. Validity
   rates need replicates or majority votes on borderline items, and must be reported with
   uncertainty.
3. **One difference is by design:** item 25 (alternate). Paper 1 retried the alternate prompt with
   feedback after a rejected first answer; the regression makes one attempt only.
4. **Operational:** latency p50 / p95 per model:

   | Model | p50 | p95 |
   |---|---|---|
   | Llama | 305 ms | 1,061 ms |
   | Nova Pro | 509 ms | 1,053 ms |
   | Qwen | 533 ms | 1,164 ms |
   | DeepSeek | 875 ms | 2,721 ms |
   | GPT-OSS | 1,045 ms | 2,696 ms |

   - GPT-OSS still spends about 151 output tokens per short answer on hidden reasoning (Paper 1:
     152), which Bedrock bills.
   - Nova Pro had no throttling at this sequential load. Paper 1 saw 4.2% failed attempts at
     9 concurrent calls.

**Conclusion:** no material difference between Paper 1's invocation layer and Bedrock Runtime was
found within the limits of this check. **No Paper 1 rerun is proposed.** Paper 3 baselines (B00)
will be recomputed in Paper 3's environment, as planned.

## 3. Actual cost

| Item | Amount |
|---|---|
| Live run: 262 Bedrock calls (261 regression + 1 probe) and 1 failed gateway probe at $0; 263 ledger entries | **$0.0666** |
| Worst-case reservations, never exceeded | $0.246 |
| `Paper 3 / P1` cap | $1.00 |
| Cumulative Paper 3 spend (ledger) | **$0.0666** of $20 |

- The cost is computed from the reported tokens × the 2026-12-06 Price List snapshot.
- AWS billing data lags about 24 h. Compare `data/cost_ledger.jsonl` with Cost Explorer
  (service Amazon Bedrock, 2026-12-06) after that.
- The offline dry run predicted 524 calls for two paths (262 per path), which matches what ran on the one available path.

## 4. Limitations

- **No live comparison with the old gateway (403).** Drift and path effects are confounded,
  but both are small here.
- **Small sample:** 50 items and 3 replicates detect only gross differences. The validation and
  alternate strata have 6–10 items.
- **Item-level prompt-token parity was checkable only for QA generation.** Paper 1's
  evaluation logs are not keyed by item. Evaluation prompt tokens per model are plausible
  (1,199–1,225 mean) but not paired.
- **Retries:** only the fake-client tests exercise the throttling retry path; the live run saw
  no throttling.
- **Python 3.9:** `bedrock-runtime` claims Python 3.9+ support, but its tests ran on 3.11 (this
  repository) and its import on 3.14; 3.9 is untested.
- **Pin location:** the `bedrock` extra pins a commit that exists only locally until
  `bedrock-runtime` is pushed. Locally it was installed from `git+file://…@29c0ab6`.
- **Version-less IDs:** model IDs without versions (`deepseek.v3.2`) may change behind the ID;
  each run records the IDs and date.

## 5. Gate 1 status

| Part | Status |
|---|---|
| Runtime compatibility | **met** (§2) |
| Verification reliability (precision ≥ 0.9 on a human-labelled calibration set) | **not yet** |

On verification reliability, the existing Paper 1 human audit (`reviews/audit_v2`, read only)
gives automatic-acceptance precision of:
- **0.84 / 0.86** for clean QA (two annotators, n = 50), **below the 0.9 target**;
- **0.96** for failure cases (n = 54), with conflict at 7/9.

Recall cannot be measured, because only accepted items were audited. Improving and calibrating
verification is the first task in P2:
- fail-closed verification with two independent judges;
- majority votes on borderline items, given finding 2;
- blinded audit sheets and guidelines for the author's review (D017).

## 6. Approved items deferred to later phases (not started)

| Item | Decision | Planned for |
|---|---|---|
| New LLM-based failure operators (≥ 2 of outdated information, partial evidence, multi-hop break, semantic hard negative) | D025 | P2 (small scale) |
| Blinded annotation sheets and guidelines | D017 | P2, with the first P2 outputs |
| Extract the Paper 2 bandit code into the platform | D020 | P3, when the controller is built |
| CPU embedding model for semantic dedup | D019 | P2 |
| Public technical documentation as the cross-domain corpus (versions, provenance, licences) | D024 | P2 selection, P4 use |
