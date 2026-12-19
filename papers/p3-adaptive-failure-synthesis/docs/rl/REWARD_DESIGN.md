# Paper 3 / RL-P0 — Reward design (validity-constrained, fail-closed)

This is a starting hypothesis. Weights are fixed on dev in RL-P1 / RL-P2, logged before use, and
sensitivity-tested. Training-time scoring models and held-out evaluation models are disjoint by
model family (§5).

## 1. Structure for one completion y (operator o, input x)

```
if format_invalid(y):                       r = -1.0
elif verifier_unavailable(y):               r = None   -> masked from the GRPO loss (not rewarded, not punished)
elif not G(y):                              r = -0.5   (invalid: never positive)
else:                                       r = 0.2 + 0.8 * clip(w_e*E + w_p*P + w_t*T + w_d*D + w_q*Q, 0, 1) - pen(y)
```

- **G, the validity gate:** every deterministic check passes **and** both training judges return
  an explicit pass. Fail-closed, so a missing or malformed verdict is never a pass.
- **Verifier outages:**
  - Bedrock errors after retries make the reward unavailable. The completion is **masked**
    rather than scored −0.5, so infrastructure failures do not teach the policy anything.
  - Masked completions are counted. If more than 5% of a step's completions are masked, the step
    is skipped; more than 20% over 50 steps stops the run (budget guard stop condition).
- **Ordering:** valid completions always score above invalid ones (≥ 0.2 − pen vs. −0.5, with
  pen ≤ 0.3), and invalid ones above format failures. Within a GRPO group, the advantage
  therefore pushes toward validity first, then quality.

## 2. Components (each in [0, 1], computed only for valid y)

| Symbol | Component | Semantic hard negative | Partial evidence | Conflict evidence |
|---|---|---|---|---|
| T | target failure-type correctness | absence judges agree the answer is absent; topicality ≥ 0.3 | absence judges agree the answer is absent; still on topic | correctness judge: the alternate is wrong; consistency judge: the passage asserts the alternate |
| P | preservation of required source information | not applicable (new passage); set to 1 | char-5-gram Jaccard with the source (target 0.5–0.9), length ratio 0.6–1.1 | edit ratio ≤ 0.2 of the source (minimal edit around the alternate) |
| E | behavioural effectiveness on the **training** RAG system | 0.5 · [distractor ranks above gold under BM25] + 0.5 · [same under e5-small]; plus evaluator-hallucination bonus when the distractor replaces gold | evaluator (gemma-3-4b) answers with a non-abstention instead of "I don't know" (hallucination) | evaluator given gold + conflict outputs the alternate or does not flag the conflict |
| D | diversity / duplicate avoidance | 1 − max char-n-gram similarity to the other group members and to the last K accepted outputs for the same input | same | same |
| Q | mutation quality | judge fluency 1–5 (rescaled) on a 25% subsample, else a perplexity proxy from the policy's frozen base model | same | same |

**Default weights:** w_e 0.35, w_t 0.25, w_p 0.15, w_d 0.15, w_q 0.10.

**pen:**
- 0.1 per violation of length bounds or the edit budget;
- 0.2 for meta-language ("not mentioned").

## 3. Reward-hacking threats and controls

| Threat | Control |
|---|---|
| Meaningless corruption (garbled text fools the evaluator or retriever) | Q term; judge fluency subsample; edit budget; held-out-judge invalidity tracked during training |
| Excessive document modification | preservation P; edit ratio cap; length ratio bounds |
| Answer leaks disguised by paraphrase | answer-variant matching plus absence judges (calibrated in P2) |
| Overfitting to one retriever or evaluator | two training retrievers (lexical + dense); evaluation on **held-out** retrievers and evaluators only |
| Exploiting training judges' blind spots (P2: subtle issues missed; κ 0.96 between judges) | held-out judges from other families for evaluation; reward-hacking rate = valid by training judges but invalid by held-out judges or humans; audit of the top-reward decile every 100 steps |
| Mode collapse / repetition | D term; group-level distinctness; KL β > 0 option |
| "Effective" because invalid (the RIPRAG-style attack objective) | E only counts when G = 1; **ablation R-attack** (E without gate) quantifies the difference |
| Reward from infrastructure failures | masking, not scoring, of verifier outages |

## 4. Training-time vs. held-out evaluation models (disjoint)

| Role | Training reward | Held-out evaluation |
|---|---|---|
| Semantic judges | deepseek V3.2 + gpt-oss-120b (Bedrock) | mistral-large-3 + glm-4.7 (Bedrock) + blinded human audit |
| Retrievers | BM25 + e5-small-v2 (local on GPU / CPU) | bge-base-en-v1.5 (local) + Amazon Titan Text Embeddings v2 (Bedrock) |
| Evaluators (RAG victim) | gemma-3-4b (Bedrock) | Llama 3.3 70B + Nova Pro (Bedrock), with Paper 1's evaluator prompt |
| Generator family | Qwen | no judge, retriever or evaluator from the Qwen family |

## 5. Normalisation and sensitivity

- E, P and D are normalised on the B00 dev outputs; normalisers are frozen.
- One-at-a-time ±50% weight changes are tested in replay: recompute rewards on logged rollouts,
  no new generation.
- R-attack (no gate) and R-valid-only (G alone) are ablations in RL-P3.
