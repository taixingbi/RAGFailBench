# Paper 3 (RL direction) — Research plan

**Working title:** Learning to Generate Valid RAG Failures: Reinforcement Learning for Automated
Failure Injection.

**Status (2026-12-13):** **`Paper 3 / RL-P4R5`** (offline reward ablation, CPU only): awaiting the author's review
([RL_P4R5_REPORT.md](RL_P4R5_REPORT.md)). Neutral `type_correctness` removes the duplicate-reward artefact with no
detectable ranking change; revised preservation and diversity are near-constant on near-copy candidates; the v3
effect's gain on C does not replicate on V. Nothing adopted.

**Status (2026-12-08):** **`Paper 3 / RL-P4R4`** (candidate diversity and effectiveness learnability, CPU only): awaiting
the author's review ([RL_P4R4_PROTOCOL.md](RL_P4R4_PROTOCOL.md)). The revised closed-book probe ran on Dec 8 (23:36–23:44 ET,
$0.32, D090): prior knowledge does not meet the pre-specified criterion on C. The controlled diversity experiment is planned but not approved.

**`Paper 3 / RL-P4R3`** (effectiveness definition and reward structure, CPU only): awaiting the author's review
([RL_P4R3_PROTOCOL.md](RL_P4R3_PROTOCOL.md)).

**`Paper 3 / RL-P4R2`** (three-evaluator panel, measurement investigation): awaiting the author's
review ([RL_P4R2_REPORT.md](RL_P4R2_REPORT.md)).

**`Paper 3 / RL-P4R` (offline reward alignment): G-P4R-1 FAIL, R0 stays**
([RL_P4R_REPORT.md](RL_P4R_REPORT.md)); the conflict-effect reference label is unreliable (κ < 0.40).

**`Paper 3 / RL-P4a` complete: gate G-P4a PASS**
([RL_P4A_REPORT.md](RL_P4A_REPORT.md)).
- Three independent GRPO seeds: every seed's best-of-4 beats original best-of-8; seed mean +6.8 pp
  VE, seed + page CI [+3.6, +9.9], seed SD 0.9 pp. Three seeds, one domain, development-stage set.
- RL-P3b's primary result ([RL_P3B_REPORT.md](RL_P3B_REPORT.md)) and RL-P3a's no-go
  ([RL_P3A_REPORT.md](RL_P3A_REPORT.md)) stand unchanged.
- Proposed next: RL-P4b (step scaling, [RL_P4_PROTOCOL.md](RL_P4_PROTOCOL.md) §5). Waiting for the
  author's approval; Bedrock work must avoid the P3.1 quiet windows (D077).

**Phase IDs** in this direction are `Paper 3 / RL-P0` … `RL-P4`. The earlier
`Paper 3 / P0–P2` (bandit direction) are complete and preserved: documents in `docs/`, data in
`data/`, reports in `reports/`.

| RL-P0 deliverable | Document |
|---|---|
| Research plan (this file) | `RESEARCH_PLAN.md` |
| Literature review | [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) |
| Novelty and gap analysis | [GAP_ANALYSIS.md](GAP_ANALYSIS.md) |
| Code and prompt inventory; operator selection | [PROMPT_INVENTORY.md](PROMPT_INVENTORY.md) |
| Reward design | [REWARD_DESIGN.md](REWARD_DESIGN.md) |
| GRPO training design, GPU memory | [GRPO_TRAINING_DESIGN.md](GRPO_TRAINING_DESIGN.md) |
| AWS architecture | [AWS_ARCHITECTURE.md](AWS_ARCHITECTURE.md) |
| Cost estimate | [COST_ESTIMATE.md](COST_ESTIMATE.md) |
| Experiment protocol, metrics, stage gates | [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) |
| Implementation roadmap | [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md) |
| RL-P2 pilot report | [RL_P2_REPORT.md](RL_P2_REPORT.md) |
| RL-P3a protocol (pre-registered) and report | [RL_P3A_PROTOCOL.md](RL_P3A_PROTOCOL.md), [RL_P3A_REPORT.md](RL_P3A_REPORT.md) |
| RL-P3b protocol (pre-registered) and report | [RL_P3B_PROTOCOL.md](RL_P3B_PROTOCOL.md), [RL_P3B_REPORT.md](RL_P3B_REPORT.md) |
| RL-P4 protocol (RL-P4a pre-registered) and RL-P4a report | [RL_P4_PROTOCOL.md](RL_P4_PROTOCOL.md), [RL_P4A_REPORT.md](RL_P4A_REPORT.md) |
| RL-P4R protocol (pre-registered) and report | [RL_P4R_PROTOCOL.md](RL_P4R_PROTOCOL.md), [RL_P4R_REPORT.md](RL_P4R_REPORT.md) |
| RL-P4R2 protocol and report | [RL_P4R2_PROTOCOL.md](RL_P4R2_PROTOCOL.md), [RL_P4R2_REPORT.md](RL_P4R2_REPORT.md) |
| RL-P4R3 protocol, annotation guide, cases, metric / reward analyses, closed-book plan | [RL_P4R3_PROTOCOL.md](RL_P4R3_PROTOCOL.md) |
| RL-P4R4 protocol, diversity, learnability, question-level analysis, diversity-experiment plan, case review sheet | [RL_P4R4_PROTOCOL.md](RL_P4R4_PROTOCOL.md) |
| RL-P1 report; reproducibility; pilot runbook | [RL_P1_REPORT.md](RL_P1_REPORT.md), [REPRODUCIBILITY.md](REPRODUCIBILITY.md), [RUNBOOK_RL_P2.md](RUNBOOK_RL_P2.md) |
| Decision log (single log for Paper 3) | [../DECISION_LOG.md](../DECISION_LOG.md), D038 onwards |

## 1. Objective

Find out whether reinforcement learning (GRPO) improves a **single** LLM's ability to inject
**valid** RAG failures (effective, diverse and cheap) beyond what prompt optimisation,
supervised fine-tuning and best-of-N sampling achieve, at matched and reported compute.

This is not about routing or bandits. The bandit direction stopped at Gate 2 (D036), and its
results are kept as motivation:
- the choice of generator mattered (+18% to +44% over Paper 1's generator);
- routing did not pay (+3% to +6%, below the 10% gate, which stays as defined).

## 2. Research questions (not claims)

| RQ | Question | Main comparison |
|---|---|---|
| RQ1 | How much does prompt optimisation improve validity and effectiveness? | B01 vs. B00 |
| RQ2 | Does GRPO improve beyond a strong optimised prompt? | B03 vs. B01; B03 vs. B05 at matched compute |
| RQ3 | Are prompt optimisation and GRPO complementary? | B03 − B02 vs. B01 − B00 (2 × 2) |
| RQ4 | Does the learned capability generalise to unseen documents, domains, held-out retrievers, evaluators and judges? | test-in, test-x, held-out evaluation models |
| RQ5 | What are the training vs. inference cost trade-offs? | valid samples per $ including amortised training; break-even volume |

**Prior:** GEPA (ICLR 2026) reports reflective prompt optimisation beating GRPO on six tasks, with
up to 35× fewer rollouts. A null or negative answer to RQ2 is plausible, and would be
informative if compute-matched.

## 3. Design summary

| Element | Choice (details in linked documents) |
|---|---|
| Base model | **Qwen2.5-7B-Instruct** (Apache-2.0; Paper 1's generator until 2026-10-25), frozen checkpoint, LoRA. Qwen2.5-1.5B-Instruct for pipeline debugging. Alternative: Qwen3-8B in non-thinking mode (GEPA's GRPO baseline used Qwen3-8B), decision D040 |
| Operators (initial) | **semantic hard negative**, **partial evidence**, **conflict evidence** (LLM-written conflicting passage). Outdated information and multi-hop breaks deferred ([PROMPT_INVENTORY.md](PROMPT_INVENTORY.md) §4) |
| Baselines | B00 original prompt · B01 optimised prompt · B02 B00 + GRPO · B03 B01 + GRPO · B04 SFT on validated samples · B05 best-of-N with verification |
| Reward | validity gate (deterministic + 2 independent judges, fail-closed) × (type correctness, preservation, behavioural effect on a training RAG system, diversity, quality) − length / edit penalties; invalid ≤ 0; verifier errors masked ([REWARD_DESIGN.md](REWARD_DESIGN.md)) |
| Training-time vs. held-out evaluation models | training judges deepseek + gpt-oss, training retrievers BM25 + e5-small, training evaluator gemma-3-4b. Evaluation judges mistral-large-3 + glm-4.7, held-out retrievers bge-base + Titan Embed v2, held-out evaluators Llama 3.3 70B + Nova Pro, plus a blinded human audit |
| Compute | AWS **g6e.xlarge** (L40S 48 GB), bf16 LoRA + vLLM colocate, on-demand only (spot quota 0); Bedrock for verification; S3 for artifacts ([AWS_ARCHITECTURE.md](AWS_ARCHITECTURE.md)) |
| Data | splits by page: train (Paper 1 corpus minus P2 dev pages), dev (P2 inputs), test-in (new Wikipedia snapshot), test-x (public technical documentation, licences recorded) |

## 4. Phases and gates

| Phase | Content | Paid | Gate |
|---|---|---|---|
| **RL-P0** | design (this set) | no | **G-RL0:** author accepts design, novelty positioning, budgets and IAM / infrastructure plan |
| **RL-P1** | offline implementation: reward functions, verification adapters, dataset splits, baselines, training scripts, AWS scripts (not executed), tests | small Bedrock spend only if approved, for building training QA on new pages (~$2) | **G-RL1:** all offline tests pass; dry runs on fixtures; reward unit tests prove invalid → never positive |
| **RL-P2** | one approved GPU instance: memory and throughput profiling (7B on g6e, optional 1 h on g5), small GRPO run (debug and 7B), reward behaviour, checkpoint / resume test, actual cost; teardown | yes (pilot cap proposed $30) | **G-RL2:** fits in memory; dev reward increases without a rise in held-out-judge invalidity; resume works; cost within ±30% of the estimate |
| **RL-P3** | controlled experiments B00–B05, 3 seeds for trained arms, compute-matched | yes (proposal after RL-P2) | **G-RL3:** comparisons done with uncertainty; reward-hacking audit |
| **RL-P4** | confirmatory: held-out data, retrievers, evaluators, judges, domains; robustness; reproducibility | yes | **G-RL4:** frozen protocol executed |

## 5. Headline answers for this review

| Topic | Answer |
|---|---|
| Novelty | **Medium-low as a method** (RL-trained document generators against RAG exist: RIPRAG, CREEP / MA-GRPO; GEPA already compares prompt evolution with GRPO). Possible contribution: a **validity-constrained, evaluation-oriented** failure generator, compared rigorously with optimised prompts, SFT and best-of-N at matched compute, with held-out evaluation models. See [GAP_ANALYSIS.md](GAP_ANALYSIS.md) |
| Base model | Qwen2.5-7B-Instruct (debug: Qwen2.5-1.5B-Instruct) |
| GPU | g6e.xlarge (L40S 48 GB, $1.861/h on demand, 4 vCPU fits the current quota) |
| GPU memory (7B) | ≈ 38–42 GB of 45.8 GB with bf16 LoRA + vLLM colocate; ≈ 11–14 GB with QLoRA without vLLM ([GRPO_TRAINING_DESIGN.md](GRPO_TRAINING_DESIGN.md) §3) |
| Training config | LoRA r 16 (all linear layers), group size 8 (pilot 4), 8 prompts / step, prompt ≤ 1,024 and completion ≤ 384 tokens, lr 1e-5, β = 0.02 (ablate 0), 300–500 steps, checkpoint every 25 steps |
| Costs | pilot ≈ $12–16 expected, ≤ $25 with overruns (cap $30); RL-P3 + RL-P4 ≈ $300–550 (core ≈ $360, with ablations ≈ $450) ([COST_ESTIMATE.md](COST_ESTIMATE.md)) |
| Approvals needed | see §6 |

## 6. Decisions and approvals required

1. **G-RL0:** accept the design, the positioning (no novelty claim for GRPO itself) and the
   baselines.
2. **Budget:** raise Paper 3's cumulative cap; $1.41 of $20 is spent.
   - RL-P2 pilot cap: **$30**.
   - RL-P3 + RL-P4: estimate $300–550, to be approved after the pilot.
3. **New AWS resources (to be created only after approval; existing roles untouched):**
   - one **new** least-privilege EC2 instance role / profile (S3 prefix, Bedrock `InvokeModel`
     on listed models, SSM, CloudWatch);
   - one S3 bucket;
   - an AWS Budgets alert;
   - CloudWatch alarms.
4. **Base model:** Qwen2.5-7B-Instruct vs. Qwen3-8B (D040).
5. **Paper 2 overlap:** Paper 2 (paused) also plans GRPO + LoRA on AWS, for answer generation.
   Shared infrastructure code would go into the platform; the two papers' claims stay separate
   (D041).
6. **Commits:** P2 work and this RL-P0 work are uncommitted; approve local commits.
