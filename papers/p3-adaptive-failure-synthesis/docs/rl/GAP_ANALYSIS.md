# Paper 3 / RL-P0 — Novelty and gap analysis

## 1. What is already done

| Component of the proposal | Covered by | Status |
|---|---|---|
| RL (incl. GRPO variants) to train an LLM that writes documents which make RAG fail | RIPRAG, CREEP / MA-GRPO | **done** (attack framing) |
| Prompt optimisation vs. GRPO on the same base model | GEPA (Qwen3-8B; 6 tasks; GEPA wins) | **done** for other tasks |
| RL-trained, document-grounded challenger / data generator | SPICE, Montessori-Instruct (DPO), CRT (red teaming) | **done** in adjacent settings |
| LLM-written hard negatives / misleading passages without RL | SyNeg, "Don't Retrieve, Generate", PoisonedRAG | done |
| Validity-constrained synthesis of RAG **evaluation** failures with expected-behaviour labels | RAGFailBench (Paper 1, deterministic operators); Paper 3 / P2 (frozen LLM operators) | ours, without RL |

## 2. Gap that remains (narrow, empirical)

No study was found that, **for RAG evaluation data** (not attacks):
1. trains a failure-injection generator with RL under a **hard validity gate** (fail-closed,
   independent verification, invalid never rewarded);
2. compares it with **optimised prompts, SFT and best-of-N at matched compute**, including
   training cost amortised over the number of generated samples (RQ5);
3. tests transfer to **held-out retrievers, readers, judges and domains** (RQ4), and measures
   reward hacking as disagreement between training and held-out evaluators.

This gap is real but narrow. The contribution would be **empirical and methodological**, not a
new algorithm. Its strength depends on the outcome and on the rigour of the comparison. A
negative RQ2 ("an optimised prompt or best-of-N is as good per dollar") would also be a useful
result for practitioners, and would agree with GEPA's direction.

## 3. Threats to novelty and to the claims

| Threat | Mitigation |
|---|---|
| Reviewers see "GRPO for adversarial RAG documents" (RIPRAG) | position as evaluation-data generation with validity constraints, labels and held-out evaluators; cite and contrast directly; compare against an attack-style reward ablation (effect only, no gate) to show what the gate changes |
| GEPA-style results make RQ2 predictable | use GEPA (or MIPROv2) as B01; report rollouts and cost; frame RQ3 (complementarity) as the main question |
| Training reward = evaluation metric (circularity) | separate training evaluators from held-out evaluators (judges, retrievers, readers); human audit |
| Single base model | the brief specifies a single model; a second model family for one key comparison is an option for RL-P4 if the budget allows |
| Small effect at pilot scale | gates; power estimate after RL-P2 from observed variance |

## 4. Recommendation

Proceed to RL-P1 (offline implementation) with:
- B01 as a **GEPA-class** optimiser;
- the 2 × 2 design B00–B03 as the core;
- B05 (best-of-N) as the main cost-matched competitor.

Do not claim novelty for GRPO or for RL-trained RAG document generators. State the contribution
as a controlled, validity-constrained comparison for evaluation-data generation.
