# Paper 3 / RL-P0 — Literature review (RL for failure generation)

> **Superseded for the manuscript (D108, 2026-12-19)** by [PAPER3_LITERATURE_REVIEW.md](../PAPER3_LITERATURE_REVIEW.md), which re-verifies
> every cited work against its original source. Kept unchanged below as the historical record.


**Scope:** RL for generating test, adversarial or training data; RL-trained document generators
against RAG; prompt optimisation vs. RL; GRPO and its training stack; synthetic RAG failure data.

This extends [../LITERATURE_REVIEW.md](../LITERATURE_REVIEW.md) (bandit direction, P0), which
covers RAG data generators, RAG robustness benchmarks, routing and judge reliability.

**How sources were checked (2026-12-06):**
- **[V]:** located and summarised in a web search this session;
- **[M]:** cited from memory and must be checked before citing in a paper.

About 6 new searches were run; coverage is not exhaustive.

## 1. RL-trained document / passage generators against RAG (closest prior work)

| Work | What it does | Relation |
|---|---|---|
| **RIPRAG** (arXiv 2510.10008) [V, abstract] | trains a small poisoning model against a **black-box RAG** system with RL (they call it RLBF) to plant documents that cause a target wrong answer; reports that plain GRPO degraded when the retrieval depth changed, motivating a composite reward | **closest method**: RL-trained document generator, rewarded by RAG behaviour. Differences: attack goal (one target wrong answer), no validity requirement for evaluation use, no comparison with optimised prompts / SFT / best-of-N |
| **CREEP / MA-GRPO** (arXiv 2606.02643) [V, abstract] | GRPO with a memory buffer of top adversarial documents; generated documents raise RAG inference cost | GRPO for document generation against RAG; different target (cost), attack framing |
| Poisoning attacks, e.g. PoisonedRAG (Zou et al., 2024) [M]; DEJA soft-failure attacks (arXiv 2604.18663) [V] | optimisation or evolutionary search for misleading passages | effectiveness without validity constraints |

## 2. RL for test / data generation

| Work | Mechanism | Relation |
|---|---|---|
| Red teaming LMs with LMs (Perez et al., 2022) [M]; Curiosity-driven red teaming (ICLR 2024; arXiv 2402.19464) [V]; DiveR-CT (arXiv 2405.19026) [V] | RL generator rewarded by target failure; novelty bonuses fight mode collapse | the reward-hacking and diversity lessons apply directly |
| **SPICE** (arXiv 2510.24684) [V] | one model as corpus-grounded *Challenger* and *Reasoner*; Challenger rewarded by the variance of Reasoner success; a fixed Challenger learns more slowly | RL-trained, **document-grounded** task generator; reward = difficulty at the edge of a solver |
| **Montessori-Instruct** (ICLR 2025; arXiv 2410.14208) [V] | teacher (data generator) trained with DPO on student-influence preferences | generator optimisation by a downstream-utility signal; DPO, not GRPO |
| SynthRL (arXiv 2506.02096) [V], ReSyn (arXiv 2602.20117) [V], EigenData (2026) [V] | verifier-checked synthetic data; EigenData trains a user simulator with GRPO-style RL | verifiers in the loop; mostly not RL-trained generators |
| Prompted hard-negative generation: SyNeg (arXiv 2412.17250) [V]; "Don't Retrieve, Generate" (arXiv 2504.21015) [V] | LLM-written negatives for retriever training, without RL | B00 / B01-like baselines for semantic hard negatives |

## 3. Prompt optimisation vs. RL

| Work | Finding | Relation |
|---|---|---|
| **GEPA** (Agrawal et al., ICLR 2026 oral; arXiv 2507.19457) [V] | reflective, Pareto-based prompt evolution beats GRPO by about 6 pp on average (up to 19) across six tasks with up to 35× fewer rollouts (v2; v1 reported +10%); also beats MIPROv2 by over 10 pp; GRPO baseline: Qwen3-8B, 24,000 rollouts | **directly addresses RQ1–RQ3 for other tasks.** B01 should use a GEPA-class optimiser; compare at matched rollouts |
| MIPROv2 / DSPy (Khattab et al., 2023–24) [M]; OPRO (Yang et al., 2023) [M]; APE (Zhou et al., 2022) [M] | prompt search with LLM proposers | alternatives for B01 |
| OPTS (Thompson sampling over prompt strategies) [secondary source, P0 review] | bandit over prompt designs | link to the earlier bandit direction |

## 4. GRPO and the training stack

| Work | Relation |
|---|---|
| GRPO (Shao et al., 2024, DeepSeekMath) [M; cited as such in SynthRL, V] | group-relative advantages, no critic: matches "no separate critic unless justified" |
| DAPO / Dr. GRPO variants (2025) [M] | loss normalisation, clipping and KL choices; TRL exposes some as `loss_type` options |
| TRL `GRPOTrainer` with vLLM colocate (HF blog "No GPU left behind"; vLLM docs) [V] | vLLM inside the trainer process sharing GPU memory (`use_vllm=True, vllm_mode="colocate"`, `vllm_gpu_memory_utilization`). The supported vLLM version range differs across doc pages, so pin versions; the default `beta` must be checked in the pinned TRL version |
| LoRA (Hu et al., 2021) [M], QLoRA (Dettmers et al., 2023) [M] | parameter-efficient fine-tuning; QLoRA lowers memory but slows generation |

## 5. Verification and evaluation (carried over)

- **LLM-judge self-preference** (Wataoka et al., arXiv 2410.21819 [V]; arXiv 2601.22548 [V]):
  judges should not share a family with the generator. Here the generator is Qwen, and the
  judges are DeepSeek, OpenAI, Mistral and Z.ai.
- **Paper 3 / P2 calibration (ours):** two judges catch gross errors (50 / 50) but only 2 / 7
  subtle human-flagged issues; judge–judge κ 0.96, so they are correlated. A training reward
  built only on these judges inherits their blind spots, hence held-out judges and a human audit.
- **Prediction-powered inference** (ARES, NAACL 2024 [V]): correct automatic estimates with a
  small human audit.

## 6. Takeaways

1. RL-trained generators of RAG-breaking documents **exist** (RIPRAG, CREEP). "GRPO for failure
   injection" is not new as a method.
2. Prompt optimisation **can beat GRPO** at far lower cost (GEPA). B01 must be a strong
   optimiser, and RQ2 must be compute-matched; a null result is a real possibility.
3. Effectiveness-only rewards lead to attack-style, often invalid outputs. **Validity-gated
   rewards with held-out evaluators** are the distinguishing requirement for *evaluation data*,
   and were not found in the RL-for-RAG-attack papers seen (abstract-level check only).
4. Diversity needs explicit reward terms or archives (CRT, DiveR-CT, MA-GRPO's memory buffer).
