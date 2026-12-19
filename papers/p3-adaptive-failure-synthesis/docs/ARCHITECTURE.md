# Paper 3 / P0 — Proposed system architecture

Design only; nothing here is implemented. Implementation starts in `Paper 3 / P1` after approval.

```
 Data sources ──► Chunks + context features ──► Synthesis controller ──► Synthesis engine ──► Verification layer ──► Accepted dataset
 (wiki, files,      (domain, length, type,        (bandit: picks an       (LLM operators via      (rules → judges →        │
  KBs, QA sets,      target operator /            action per request)     Bedrock Runtime;        operator checks →        │
  RAGFailBench)      severity, coverage)                ▲                 deterministic ops)      dedup; fail-closed)      ▼
                                                        │                                                │          Downstream evaluation
                                                        └──────── reward (verification + cost) ◄─────────┘          (held-out panel; separate
                                                                                                                     from controller training)
```

## 1. Data sources (`sources/`)

| Source | Status | Note |
|---|---|---|
| Wikipedia (MediaWiki API) | exists | dev and test corpora as disjoint page sets and domains |
| Enterprise documents (folder of txt / md / html / pdf→text) | new `FileSource` | the target workflow; P4 cross-domain test |
| Existing knowledge bases (JSONL of passages with IDs) | new `JsonlSource` | — |
| Public QA datasets | new adapter, optional | realism reference: real questions vs. synthetic |
| RAGFailBench datasets | exists (Paper 1 runs, read only) | regression items, verification calibration set |

All sources produce the platform's page and chunk schema, so the rest of the pipeline is
unchanged.

## 2. Synthesis engine

Two kinds of operator, kept apart in code and in logs:

| Kind | Operators | Routable by the controller |
|---|---|---|
| **LLM generation operators** | clean QA (question, gold answer, supporting evidence, difficulty); conflict alternate; **new:** outdated-information rewrite, partial-evidence rewrite, multi-hop QA across two chunks | yes (model, later prompt template) |
| **Deterministic injection operators** | missing evidence, hard negative, context noise, chunk boundary, evidence position; placement step of conflict | no; identical for every method |

Every sample carries the same schema as Paper 1:
- question, gold answer, supporting evidence;
- clean context and mutated context;
- failure label, severity, expected behaviour (answer / abstain / flag conflict);
- provenance: generator model ID, prompt version, inference parameters, controller decision ID.

## 3. Generator pool (frozen weights)

The pool is chosen in `Paper 3 / P2` from a screening on dev, not assumed. Screening candidates
(prices from `configs/bedrock_prices_us-east-1_2026-12-06.json`, USD per 1M input / output
tokens):

| Model | Family | Price | Why screen it |
|---|---|---|---|
| `qwen.qwen3-32b-v1:0` | Qwen | 0.15 / 0.60 | **B00 generator** (kept as baseline) |
| `mistral.ministral-3-14b-instruct` | Mistral | 0.20 / 0.20 | 7/9 grounded in Paper 1's 9-chunk trial; cheap |
| `google.gemma-3-27b-it` | Gemma | 0.23 / 0.38 | 8/9 in the same trial |
| `mistral.mistral-large-3-675b-instruct` | Mistral | 0.50 / 1.50 | strong non-reasoning model |
| `zai.glm-4.7` or `moonshotai.kimi-k2.5` | GLM / Kimi | 0.60 / 2.2–3.0 | strong, new families |

Evaluated models from Paper 1 (Nova Pro, Llama 3.3 70B, GPT-OSS 120B) are not assumed to be good
generators. They are better kept for the **held-out panel**, which also keeps continuity with
Paper 1. About three generators go forward to P3, selected on dev by valid-sample yield per
dollar per stratum.

## 4. Verification layer (fail-closed)

Order: cheap and deterministic first, LLM last. A sample is accepted only if every check returns
an explicit pass.

1. **Schema / parse:** valid JSON, required fields present; otherwise reject (`malformed`).
2. **Deterministic grounding:** answer is a substring of the supporting sentence, sentence is
   verbatim in the chunk, question does not contain the answer, no reference to "the passage",
   title leakage (Paper 1 rules).
3. **Deterministic operator checks:** Paper 1 `verify.py` (answer leakage in abstain cases,
   budget, position), plus checks for the new operators (e.g. the rewritten fact differs from the
   gold and is absent elsewhere).
4. **Independent LLM judges:** answerability, answer supported, uniqueness / ambiguity, question
   clarity, failure-label consistency, realism (1–5).
   - Two judges from **families disjoint from all generator arms** (e.g. DeepSeek V3.2 and
     GPT-OSS 120B if neither is a generator).
   - Accept only if both pass. Disagreement goes to a third judge or to the human audit queue.
     A timeout or unparsable verdict counts as **reject** and is logged as `verifier_error`.
5. **Baseline answer test:** a fixed cheap evaluator answers from the clean context; it must be
   correct.
6. **Dedup / near-duplicates:** against everything accepted so far (embedding and lexical).
7. **Blinded human audit:** stratified sample per generator and operator. It measures judge
   precision and recall and calibrates estimates (prediction-powered inference).

The generator never verifies its own output, and judges never come from a generator's family.

## 5. Adaptive synthesis controller

- **Decision unit:** one synthesis request = (chunk, target operator, target severity, target
  difficulty). The request stream is produced by a **coverage scheduler** that enforces quotas
  per operator × severity × domain. Coverage is a constraint, so the controller cannot drift
  toward the easiest failure types.
- **Context features** (all known before generation):
  - domain or category;
  - chunk length, entity and number density;
  - answer-type hint;
  - target operator, severity and difficulty;
  - running per-arm validity and cost estimates (as controller state, not as features).
- **Actions:**
  - **stage 1:** generator model only;
  - **stage 2** (after a reliable baseline): model × prompt template;
  - **later:** generation configuration such as temperature.

  Severity is never chosen by the controller; the scheduler assigns it.
- **Algorithms:** ε-greedy and UCB1 (from Paper 2, moved into the platform), Thompson sampling
  (Beta-Bernoulli on validity, with a Gaussian cost model), LinUCB and linear Thompson sampling.
  Sequential RL is not used: a request's outcome does not change future contexts, except through
  the coverage state, which the scheduler handles.
- **Logging (every decision):** request ID, context vector, available arms, chosen arm, **action
  probability** (exact for ε-greedy and softmax; Monte Carlo estimate for Thompson sampling;
  deterministic 1/0 for UCB / LinUCB, so those runs cannot be re-weighted offline), verification outcome per check, reward components, tokens, cost,
  latency, retries, controller state hash, random seed.
- **Budget guard:** hard stop when committed plus in-flight spend reaches the run's budget; also
  stop on error rate > 20% over 50 calls, throttle storms, or verifier error rate > 5%.

## 6. Downstream evaluation layer (confirmatory only)

- **Held-out panel:** evaluated models from families disjoint from generators and judges (e.g.
  Nova Pro, Llama 3.3 70B, plus one or two new families).
- **Independent RAG systems:** at least two retrieval setups (e.g. BM25 and dense top-k) over the
  same corpus.
- **Measures:**
  - failure-specific error rates;
  - model-ranking separation and stability;
  - regression-gate power on a known injected degradation (e.g. a retriever top-k change, as in
    Paper 1 `regress_b_s42_topk4`);
  - realism audit.

  Never fed back into the controller.

## 7. Code placement (follows repository conventions)

The brief's proposed layout (`src/synthesis`, `verification`, `routing`, `rewards`,
`evaluation`, `experiments/`, `results/`) is mapped onto the existing convention: shared code in
the platform, paper outputs in the paper folder.

| Brief | Proposed location | Why |
|---|---|---|
| `src/synthesis/` | `src/ragfailbench/generation/` (+ new LLM operators in `src/ragfailbench/failures/`) | reusable by any paper; tested in CI |
| `src/verification/` | `src/ragfailbench/validation/` (extended) | same |
| `src/routing/`, `src/rewards/` | `src/ragfailbench/synthesis_control/` (controller, scheduler, rewards, budget guard) and `src/ragfailbench/rl/bandits.py` | torch-free, CPU-tested |
| `src/evaluation/` | `src/ragfailbench/evaluation/` (reuse) | — |
| Bedrock client | `bedrock-runtime` extended upstream + thin backend in `llm_client.py` (option B) | no second Bedrock client |
| `tests/` | `tests/unit/` (platform) + `papers/p3-adaptive-failure-synthesis/tests/` (paper analysis only) | — |
| `experiments/`, `results/` | `configs/` and `data/runs/<run_id>/`, `reports/<run_id>/` in the paper folder | existing convention |
| research documents (`research_plan.md` …) | `docs/RESEARCH_PLAN.md` … | same convention as Paper 2 |

Paper 1 stays reproducible: every platform change keeps defaults unchanged, and `make check-paper`
must pass.
