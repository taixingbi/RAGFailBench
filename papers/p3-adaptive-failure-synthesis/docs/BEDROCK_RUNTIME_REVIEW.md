# Paper 3 — Review of `bedrock-runtime` and compatibility with Paper 1's invocation layer

**Reviewed:** [taixingbi/bedrock-runtime](https://github.com/taixingbi/bedrock-runtime) at commit
`9170c00` (2026-12-02), re-checked on 2026-12-06 with no newer commit.

**Access:** the repository is **private** (`gh repo view`: `PRIVATE`). It was cloned read-only
into a temporary directory using the author's local git credentials. An unauthenticated access
attempt fails, so there is no access blocker for the author's machine; CI or other machines would
need credentials.

**Scope:** code was read only. Nothing was run, no model was called, and no request was made to
Bedrock. Correction to the 2026-12-06 status report: the repository is not public, so the note
about a publicly exposed `models.json` was wrong.

> **Update (Paper 3 / P1, 2026-12-06):** option B is implemented. `bedrock_runtime.converse()`
> is in local commit `29c0ab6` (not pushed), and the platform backend uses it. The old gateway
> returned HTTP 403 during the regression check. Results: [P1_REPORT.md](P1_REPORT.md).

## 1. Architecture

| File | Content |
|---|---|
| `main.py` (22 lines) | `ask(model_id, prompt="Hello!", max_tokens=300, client=None) -> str`. Calls the Bedrock **Converse** API through boto3 with one user message and `inferenceConfig.maxTokens`, and joins the reply's text blocks. `REGION = "us-east-1"` is a constant. CLI: `python main.py <model-id> [prompt]`. |
| `check_models.py` (213 lines) | Lists the region's text chat models (`bedrock:ListFoundationModels`; skips embedding, rerank, video and speech). Uses the `us.` inference-profile prefix for profile-only models. Sends "Hello!" to each (10 threads, botocore `max_attempts = 3`, `read_timeout = 120`), reads quotas from Service Quotas (name mapping in `QUOTA_NAMES`), and writes `models.json`. |
| `models.json` | Dated catalog: caller identity block, then per model `id`, `provider`, `region`, quota (`rpm`, `tpm`, `tpd`, codes, `scope` on-demand or cross-region), optional `note`. |
| `QUOTA_INCREASE.md` | Bedrock quota restoration through a support case. |
| `requirements.txt` | `boto3` only; there is no `pyproject.toml`, so it cannot be installed as a package. |

## 2. Review against the brief's criteria

| Criterion | Finding | Needed for Paper 3 |
|---|---|---|
| Invocation interface | `ask()`: one user turn, `maxTokens` only, returns joined text | messages + system, temperature, top_p, stop, max tokens; structured result |
| Supported models / inference profiles | 46 callable text models (§3); `us.` cross-region profiles used where on-demand is not offered | record which ID (base or `us.` profile) was called; it affects quotas and possibly latency |
| Authentication / configuration | default boto3 chain; no profile or region parameter; `models.json` was generated with **root** credentials | use the existing `research-admin` profile (role `ResearchAdmin`), passed explicitly; region configurable; no IAM changes |
| Token usage and cost tracking | **none**: Converse returns `usage.inputTokens` / `outputTokens` and `metrics.latencyMs`, but `ask()` discards them | return usage, latency and stop reason; cost = tokens × price snapshot (Paper 3 ledger) |
| Retry and throttling | none in `ask()`; `check_models.py` uses botocore standard retries (3 attempts) | explicit policy matching Paper 1 (5 tries, exponential backoff from 2 s, retry on `ThrottlingException`, `ServiceUnavailableException`, `ModelNotReadyException`, timeouts); count attempts per call |
| Error handling | exceptions propagate; `check_models.py` stores `"{type}: {message}"` | typed result with `ok`, `error_type`, `attempts`; non-retryable errors (validation, access denied, legacy model) fail fast and are logged |
| Logging / observability | none (`print` in `check_models.py`) | per-call JSONL compatible with Paper 1's `llm_raw*.jsonl` (`ok`, `attempt`, `latency_ms`, `model`, `response` with OpenAI-shaped `usage`), plus request parameters and region |
| Model version reproducibility | model IDs only. Some IDs carry a version (`…-v1:0`); others do not (`deepseek.v3.2`, `zai.glm-4.7`, `qwen.qwen3-coder-next`), so the provider can change the model behind them. Legacy models are cut off after 30 days of non-use. `models.json` is a dated snapshot | log exact model ID, region, profile vs. base, and date per call; snapshot the catalog and prices per run; re-check before each paid run; report version-less IDs as a reproducibility limitation |
| Reasoning content | text blocks joined; `reasoningContent` blocks dropped | keep visible text (as Paper 1); log reasoning-token counts separately if Converse reports them |
| Structured output | none | Paper 1 passed `response_format` to the gateway; how the gateway mapped it is unknown. Prompts already demand strict JSON, and parsing is tolerant of code fences. Verify in the P1 regression |

## 3. Supported models (from `models.json`, verified 2026-12-02, us-east-1)

**46 models** answered, from these providers:
- Amazon: Nova Micro, Lite, Pro, Nova 2 Lite, Ergo.
- DeepSeek: V3.2.
- Google: Gemma 3 4B, 12B, 27B.
- MiniMax: M2, M2.1, M2.5.
- Mistral: Ministral 3B, 8B, 14B; Magistral Small; Mistral Small; Mistral Large and Large 3;
  Devstral 2; Pixtral Large; Voxtral.
- Moonshot: Kimi K2 Thinking, K2.5, K3, K3.1.
- NVIDIA: Nemotron Nano and Super.
- OpenAI: GPT-OSS 20B and 120B, plus their safeguard variants.
- Qwen: Qwen3 32B, Coder, Coder Next, Next 80B, VL 235B.
- Meta (through `us.` profiles): Llama 3.3 70B, Llama 4 Maverick.
- Writer: Palmyra Vision.
- Z.ai: GLM-4.7, 4.7 Flash, GLM-5.

Notes:
- Anthropic models were not callable (their use-case form has not been submitted).
- Nemotron Nano 9B/12B v2 returned empty text to short prompts.
- All five Paper 1 models are present.
- These families allow disjoint generator, judge and held-out-panel sets.

## 4. Compatibility with Paper 1's invocation layer

Paper 1 called models through an OpenAI-compatible gateway on AWS Lambda
([taixingbi/bedrock-lambda](https://github.com/taixingbi/bedrock-lambda)), using
`src/ragfailbench/generation/llm_client.py` (httpx, `/v1/chat/completions`, Bearer key from `.env`).

| Aspect | Paper 1 (gateway) | Bedrock Runtime | Consequence |
|---|---|---|---|
| Transport, auth | HTTPS + API key; Lambda calls Bedrock | boto3 Converse, SigV4 from an AWS profile | no gateway key; IAM via `research-admin` |
| Model names | aliases (`qwen3-32b`, `nova-pro`, `llama`, `gpt-oss`, `deepseek`) + `model_routes` | raw Bedrock IDs | alias → ID map from [docs/models.md](../../../docs/models.md); results keep the labels |
| Messages | OpenAI `messages` incl. `system` | one user message | add `system` and multi-turn |
| Parameters | `temperature`, `max_tokens`, `response_format` | `maxTokens` only | add temperature (and top_p / stop if used) |
| Usage, latency | logged per call | not returned | add |
| Errors, retries | 429 / 5xx / queue pressure, 5 tries, backoff 2 s | none | add (§2) |
| Concurrency limit | Lambda: 10 concurrent executions | Bedrock RPM / TPM quotas | concurrency may change; results must not depend on it |
| Logged vs. configured model | config says `Qwen/Qwen2.5-7B-Instruct` for QA generation, but logs show `qwen3-32b` (via `llm.default_model`) | — | regression and B00 use the **logged** models |

## 5. Integration options

| Option | What | For | Against |
|---|---|---|---|
| A | Platform adapter that calls boto3 Converse itself; `models.json` as catalog | no change to the other repository | a second Bedrock client next to `ask()`, against the brief's "no duplication" |
| **B (recommended)** | Extend `bedrock-runtime` upstream: add `converse()` (§6), configurable profile and region, retry policy, packaging (`pyproject.toml`). The platform pins it by commit; a thin `llm.backend: bedrock_runtime` in `LLMClient` adapts results to the OpenAI-shaped dicts that logs and metrics already use | one invocation layer; Paper 1 default path untouched | changes the author's other repository; private git dependency needs credentials wherever installed (CI: stub it, see below) |
| C | Vendor a copy of `main.py` | quick | duplicates code that will drift; rejected |

With option B, the default backend stays `openai_compat`, so `make check-paper` is unaffected. CI
never calls Bedrock: platform tests use a stubbed Converse client, and the private package is an
optional dependency that CI does not install.

## 6. Proposed `converse()` interface (for option B; to be agreed before P1)

```python
def converse(model_id: str, messages: list[dict], *, system: str | None = None,
             max_tokens: int = 512, temperature: float | None = None, top_p: float | None = None,
             stop: list[str] | None = None, region: str = "us-east-1", profile: str | None = None,
             max_attempts: int = 5, backoff_s: float = 2.0, client=None) -> dict:
    """Returns {"ok", "text", "reasoning_text", "stop_reason", "usage": {"input_tokens", "output_tokens"},
    "latency_ms", "attempts", "model_id", "region", "error_type", "error"}; never logs credentials."""
```

`ask()` stays as is, as a thin wrapper, so existing users of the repository are unaffected.
