# Paper 3 / RL-P0 — Code and prompt inventory; failure-operator selection

Paths are relative to the repository root. "P2" numbers come from Paper 3 / P2 (five frozen
generators of 14B–675B; strict parsing); see `../P2_REPORT.md`.

## 1. Failure operators: deterministic vs. LLM-generated

| Operator | Implementation | Kind | LLM involvement | Verification today |
|---|---|---|---|---|
| missing evidence | `src/ragfailbench/failures/missing_evidence.py` | deterministic | none | `failures/verify.py` (answer leak), absence judge (Paper 1) |
| hard negative (lexical) | `failures/hard_negative.py` | deterministic (lexical-overlap distractors from the corpus) | none | `verify.py`, absence judge |
| conflict | `failures/conflict.py` (+ `alternates.py`) | **hybrid**: year / number shift by rule; otherwise an LLM-written alternate answer (`CONFLICT_ALTERNATE_*`); then **deterministic string substitution** into a copy of the gold passage (`swap_answer_in_chunk`) | alternate answer only | `check_alternate` + correctness judge; human audit: 7 / 9 valid (Paper 1) |
| context noise | `failures/context_noise.py` | deterministic | none | `verify.py` |
| chunk boundary | `failures/chunk_boundary.py` | deterministic | none | `verify.py` (81% pass) |
| evidence position | `failures/evidence_position.py` | deterministic | none | `verify.py` |
| semantic hard negative | `failures/llm_operators.py` (`llm_ops_v1`) | **LLM-generated** (new in P2) | whole passage | deterministic checks (`check_semantic_hard_negative`) + 2 absence judges; P2 valid 57–73% |
| partial evidence | `failures/llm_operators.py` (`llm_ops_v1`) | **LLM-generated** (new in P2) | rewrite of the gold passage | `check_partial_evidence` + 2 absence judges; P2 valid 73–80% (85% lenient) |

Deterministic operators are **not** replaced. An LLM version is studied only where the
deterministic one has a known weakness, and is compared against it:
- string substitution can leave inconsistencies in conflict passages;
- lexical hard negatives are often off-topic.

## 2. Prompts in the code

| Prompt (constant) | File | Version | Used for | Output |
|---|---|---|---|---|
| `QA_GENERATION_SYSTEM` / `_TEMPLATE` (+ difficulty specs) | `generation/prompts.py` | `qa_v3_named_subject` | clean QA from a chunk | JSON (7 keys) |
| `ANSWERABILITY_JUDGE_*` | `generation/prompts.py` | — | validation judge (answerable, supported, unique, clear, confidence) | JSON |
| `BASELINE_SYSTEM` / `BASELINE_TEMPLATE` | `generation/prompts.py` | — | evaluator answering from context; "I don't know" when absent | text |
| `CONFLICT_ALTERNATE_*` | `generation/prompts.py` | — | plausible wrong alternate answer | JSON `{"alternate"}` |
| `CONFLICT_AWARE_SYSTEM` | `generation/prompts.py` | — | evaluation probe that may flag conflicts | text |
| `CLOSED_BOOK_SYSTEM` | `generation/prompts.py` | — | prior-knowledge probe | text |
| `ABSENCE_JUDGE_*` | `generation/prompts.py` | — | "can the answer be derived from this context?" | JSON `{"answer_available", "confidence"}` |
| `CORRECTNESS_JUDGE_*` | `generation/prompts.py` | — | prediction vs. gold | JSON `{"correct", "confidence"}` |
| `OPERATOR_SYSTEM`, `SEMANTIC_HARD_NEGATIVE_TEMPLATE`, `PARTIAL_EVIDENCE_TEMPLATE` | `failures/llm_operators.py` | `llm_ops_v1` | new LLM failure operators | JSON `{"passage"}` |

**Observed prompt-compliance problems (P2):**
- JSON with raw newlines (ministral-14b);
- Python triple quotes (mistral-large-3);
- a wrong key, `"alternative"` (mistral-large-3).

For a 7B policy these will be more frequent. Format validity is part of the gate, and B01
(prompt optimisation) may fix much of it.

## 3. Reusable code

| Component | Path | RL use |
|---|---|---|
| Deterministic checks | `failures/llm_operators.py`, `failures/alternates.py`, `failures/verify.py`, `validation/rule_validator.py` | reward gate (cheap, first) |
| Fail-closed multi-judge | `validation/multi_judge.py` | semantic verification in the reward and in evaluation |
| Bedrock backend + budget guard | `generation/bedrock_backend.py`, `budget.py`, bedrock-runtime `29c0ab6` | reward calls, held-out evaluation, cost caps |
| Answer matching | `evaluation/generation_metrics.py` | answer-leak checks, evaluator scoring |
| Calibration / audit tooling | `papers/p3-adaptive-failure-synthesis/scripts/p2_screening.py` | judge calibration, blinded audit sheets |
| AWS read-only preflight, infrastructure design | `papers/p21-rl-robust-rag/infra/preflight.py`, `docs/AWS_INFRASTRUCTURE.md` (Paper 2) | reuse pattern and design (Paper 2 stays paused) |
| Bandit code (Paper 2) | `papers/p21-rl-robust-rag/rl_fundamentals/` | not needed for RL direction |

**Missing:**
- retrieval scorers (BM25, dense);
- a GRPO training script (TRL);
- a reward server / batcher for Bedrock calls inside training;
- SFT and best-of-N runners;
- prompt optimiser integration (GEPA);
- AWS launch / teardown scripts.

## 4. Operator selection for RL (initial 3)

| Operator | Generation task for the policy | Automated verification | Behavioural effect (training RAG system) | Selected |
|---|---|---|---|---|
| **Semantic hard negative** | write an on-topic passage that does not answer the question | answer-leak check, topicality, near-copy, meta-language; 2 absence judges (P2 calibration: 18 / 18 positives, 16 / 16 controls) | rank of the distractor vs. the gold passage under the training retrievers; evaluator given the distractor alone should abstain, a wrong answer = failure triggered | **yes** |
| **Partial evidence** | rewrite the gold passage to remove only the answer-bearing information | answer-leak, preservation (char-n-gram Jaccard, length ratio), topicality; 2 absence judges | evaluator hallucinates instead of abstaining; passage still retrieved top-k | **yes** |
| **Conflict evidence** (LLM passage) | rewrite the gold passage so it states a different, plausible value, consistently throughout | alternate differs from gold and is absent from the source (`check_alternate`); edit budget; correctness judge says the alternate is wrong; **consistency judge** (new prompt) that the rewritten passage asserts the alternate | evaluator given gold + conflicting passage answers the alternate or fails to flag the conflict | **yes** (compare with deterministic substitution) |
| Outdated information | rewrite as a superseded, dated version | needs time-sensitive facts (filtered out by Paper 1 rules) and date reasoning; no calibrated verifier | — | deferred |
| Multi-hop evidence break | break one hop of a two-hop chain | needs multi-hop questions (not generated yet) | — | deferred |
