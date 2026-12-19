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
3. tests transfer to **held-out retrievers, evaluators, judges and domains** (RQ4), and measures
   reward hacking as disagreement between training-time and held-out evaluation models.

This gap is real but narrow. The contribution would be **empirical and methodological**, not a
new algorithm. Its strength depends on the outcome and on the rigour of the comparison. A
negative RQ2 ("an optimised prompt or best-of-N is as good per dollar") would also be a useful
result for practitioners, and would agree with GEPA's direction.

## 3. Threats to novelty and to the claims

| Threat | Mitigation |
|---|---|
| Reviewers see "GRPO for adversarial RAG documents" (RIPRAG) | position as evaluation-data generation with validity constraints, labels and held-out evaluation models; cite and contrast directly; compare against an attack-style reward ablation (effect only, no gate) to show what the gate changes |
| GEPA-style results make RQ2 predictable | use GEPA (or MIPROv2) as B01; report rollouts and cost; frame RQ3 (complementarity) as the main question |
| Training reward = evaluation metric (circularity) | separate training-time from held-out evaluation models (judges, retrievers, evaluators); human audit |
| Single base model | the brief specifies a single model; a second model family for one key comparison is an option for RL-P4 if the budget allows |
| Small effect at pilot scale | gates; power estimate after RL-P2 from observed variance |

## 4. Explicit comparison with RIPRAG and GEPA (required by G-RL0)

Sources: arXiv abstracts and summaries (RIPRAG 2510.10008; GEPA 2507.19457, ICLR 2026). Details
are to be verified against the full papers before submission.

| Dimension | RIPRAG | GEPA | This work (Paper 3, RL direction) |
|---|---|---|---|
| Goal | attack: make a black-box RAG system give a target wrong answer | general prompt optimisation for compound AI systems | **evaluation data**: valid, labelled RAG failure cases (expected behaviour: abstain / flag / answer) |
| What is optimised | a small poisoning generator (RL, "RLBF"; plain GRPO reported fragile when retrieval depth changed) | prompts (reflective, Pareto-based evolution); compared with GRPO on Qwen3-8B | a 7B generator via GRPO (B02 / B03) **and** prompts (B01, GEPA-style), SFT (B04), best-of-N (B05) |
| Reward / signal | target RAG behaviour (attack success) | task metric + natural-language reflection on traces | **validity gate first** (deterministic + independent judges; invalid ≤ 0; outages masked), then effect on a training RAG system, preservation, diversity, quality |
| Validity of outputs | not a constraint (attack) | not applicable | hard constraint; reward-hacking rate measured against held-out judges + human audit |
| Evaluation | attack success against target systems | task benchmarks; rollouts to reach a score | held-out judges, retrievers, evaluators and domains; valid-and-effective rate; cost per valid sample incl. amortised training |
| Compute comparison | — | GEPA up to 35× fewer rollouts than GRPO | rollouts and $ reported for every arm; B03 vs. B01 at matched rollouts; B03 vs. B05 at matched deployment cost |
| Expected relation | closest RL method; we add the validity gate and an ablation **R-attack** (effect reward without the gate) to show what changes | strongest prior evidence that prompts may suffice; B01 uses the same loop style, so RQ2 directly tests whether GEPA's finding holds here | |

**Positioning sentence:** "Unlike RIPRAG, we train generators of *valid evaluation* failures
under a fail-closed verification gate, and unlike GEPA's general-task comparison, we test
whether RL beats strong prompt optimisation for this data-generation task at matched compute,
including held-out evaluation models."

## 5. Recommendation

Proceed to RL-P1 (offline implementation) with:
- B01 as a **GEPA-class** optimiser;
- the 2 × 2 design B00–B03 as the core;
- B05 (best-of-N) as the main cost-matched competitor.

Do not claim novelty for GRPO or for RL-trained RAG document generators. State the contribution
as a controlled, validity-constrained comparison for evaluation-data generation.
