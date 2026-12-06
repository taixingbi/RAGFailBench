# Paper 2 (formerly Paper 2.1) — Research plan: reinforcement learning for robust RAG

> **Identifiers (2026-12-06):** this project is now **Paper 2** (previously Paper 2.1), and the
> BigData 2026 paper is **Paper 1** (previously Paper 2.0). Text written before the change keeps the
> old names. Phase IDs are unchanged; write them qualified, e.g. `Paper 2 / P1-D`.

Status: **paused 2026-12-06 after P1-C** (D019–D021). Done: P0 · P1-A · P1-B · P1-C · read-only AWS preflight.
Not started: P1-D, P2–P5. The plan below is kept as approved, with its original phase numbers.
Owner of decisions: the author. Decisions are recorded in [DECISION_LOG.md](DECISION_LOG.md).

## 1. Objective

Find out, with reproducible experiments, whether and how reinforcement learning changes the
behaviour of a small instruction model under the controlled RAG failures of RAGFailBench
(Paper 2.0, IEEE BigData 2026), and which research questions are worth a paper.

Process: **Fundamentals → Implementation → Experiments → Discovery → Research Questions → Paper.**
Failure-aware RL is a hypothesis to test, not an assumed contribution. Positive, negative and
inconclusive results are all recorded ([RESEARCH_FINDINGS.md](RESEARCH_FINDINGS.md)).

## 2. Exploratory questions (not claims)

- Q1 Can RL improve behaviour under failure conditions without reducing clean accuracy?
- Q2 Does RL beat supervised fine-tuning with comparable data exposure and compute?
- Q3 Does reward optimisation cause excessive abstention or other reward hacking?
- Q4 Does learned behaviour transfer to failure operators never seen in training?
- Q5 How sensitive are conclusions to reward design and to the scoring rules?

## 3. Starting point (P0 assessment, summarised)

Reusable from the platform: MediaWiki ingest and chunking, QA generation, rule / judge / baseline
validation, the six failure operators with verification, the OpenAI-compatible evaluation runner,
EM / F1 / answer-variant matching, conflict outcome classification
(gold / alternate / both / abstain / other), failure metrics (FRS, paired drop, prior-knowledge
split via the closed-book probe), the regression gate and multi-seed reporting.

Gaps and hazards found in P0, each handled by a later phase:

| # | Finding | Consequence | Handled in |
|---|---|---|---|
| H1 | Evaluation correctness = EM or F1 ≥ 0.6 or an LLM judge | the training reward must be deterministic, so it differs from the evaluation score; measure agreement on dev | P4 |
| H2 | Abstention = substring markers; conflict acknowledgement = regex; abstain + acknowledgement counts as conflict handled | one fixed sentence ("the sources conflict, there is not enough information") scores on missing evidence, hard negative and conflict | P1-D (toy), P4 |
| H3 | Judge and evaluated model share one endpoint | a model served on EC2 cannot be judged by the Bedrock judge | P3 platform change |
| H4 | `evaluate` writes into the run folder | running it on Paper 2.0 configs would modify published results | P3: frozen copy with hash manifest |
| H5 | Failure contexts draw padding/distractors from the whole 768-page corpus | training data from the same corpus would share passages with evaluation | P3: disjoint new corpus |
| H6 | Paper 2.0 evaluated 70B-class hosted models | a 1.5B model may be too weak for 8-passage contexts | P3 capability screening on dev |
| H7 | Wikipedia is in pretraining data | correct answers without evidence may be memory | all phases: closed-book split |

## 4. Architecture

```
src/ragfailbench/rl/            platform, torch-free (CI-tested) — created in P3
  records.py   CleanSeed / FailureCase → prompt + target, same prompt templates as evaluation
  rewards.py   deterministic rewards from generation_metrics + conflict_outcome
  splits.py    page- and parent-level splits, cross-split leakage checks
papers/p21-rl-robust-rag/       everything specific to Paper 2.1
  docs/            this plan and the other five documents, per-module notes (docs/p1/)
  rl_fundamentals/ P1 NumPy implementations + experiment scripts
  tests/           CPU tests, run in CI
  training/        TRL SFT / GRPO scripts (P2+, run on AWS only)
  infra/           AWS CLI + shell scripts (after infrastructure approval)
  configs/ data/ reports/ notes/
```

Backward-compatible platform changes (approved for later phases), each with tests and a check
that Paper 2.0 tables still rebuild byte-identical:
1. optional separate judge endpoint for evaluation (default = current behaviour);
2. page exclusion for MediaWiki ingest (for the disjoint corpus);
3. the torch-free `rl/` module.

## 5. Compute policy

- **All GPU work runs on AWS EC2 only**: capability screening, GRPO smoke tests, rollouts, SFT and
  GRPO training, inference of trained models, GPU evaluation, ablations and baselines.
- **The local RTX 3090 machines are not used, accessed or modified** for this project.
- CPU work (fundamentals, development, unit tests, statistics, plotting) runs locally.
- No AWS resource is launched and no quota request is filed without explicit approval.
  Infrastructure and costs: [AWS_INFRASTRUCTURE.md](AWS_INFRASTRUCTURE.md).

## 6. Data policy (details in [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md))

- Paper 2.0's three seeded runs are a **frozen final benchmark**: copied with a hash manifest,
  opened only for final P5 evaluation, never for screening, model selection or reward tuning.
- Training, development and in-distribution test data come from a **new corpus with no pages in
  common** with Paper 2.0, split by page before QA generation.
- **Model selection and reward tuning use the independent development set only.**

## 7. Phases and stage gates

A phase starts only after its predecessor's gate passes and the author approves.

| Phase | Content | Compute | Gate |
|---|---|---|---|
| P0 | Repository assessment, plan | local CPU | ✅ approved 2026-12-06 |
| P1-A | Bandits: greedy, ε-greedy, UCB | local CPU | ✅ implemented, 16 tests, curves |
| P1-B | MDP, Bellman, value / policy iteration, Q-learning | local CPU | ✅ implemented, 19 tests, curves |
| P1-C | REINFORCE, policy gradient, baselines, advantage estimation, GAE | local CPU | ✅ implemented, 19 tests, validated against exact gradients |
| P1-D | PPO, GRPO, toy RAG reward hacking | local CPU | tests + curves; the toy tests whether the H2 loophole is learned and which fixes remove it; **not started; project paused** |
| P2 | Minimal GRPO with TRL + LoRA on Qwen2.5-1.5B-Instruct, 100 examples, 4 generations, deterministic reward, independent of RAG | **AWS** | rollouts, rewards, group advantages, loss, gradients and LoRA updates verified; checkpoint save / reload gives identical logits; memory and throughput recorded |
| P3 | Platform changes, disjoint corpus, splits, clean + missing evidence + conflict data, capability screening on dev | local CPU + Bedrock + **AWS** | leakage checks pass; verification rates comparable to Paper 2.0; screening decides whether 1.5B is viable |
| P4 | Reward design R0–R4, reward-hacking probes, reward–judge agreement on dev | **AWS** | fixed strategies cannot score well; reward and evaluation agree on dev |
| P5 | Baselines B01–B05 × 3 seeds, held-out operators, frozen benchmark | **AWS** + Bedrock judge | controlled comparisons with uncertainty; independent evaluation completed |

Baselines: B01 untrained instruction model · B02 prompt engineering · B03 SFT · B04 GRPO with a
correctness reward · B05 GRPO with failure-aware rewards.

## 8. Deliverables per phase

Each phase updates RESEARCH_FINDINGS (results, including negative ones), DECISION_LOG
(decisions and why), and, for GPU phases, the cost ledger in AWS_INFRASTRUCTURE.
Commits are local only until the author says otherwise.

## 9. Pause and resume

Paused on 2026-12-06 by the author's decision to give Paper 3 (adaptive failure data synthesis)
priority (D019–D021). Nothing was in progress at the pause: P1-D had not been authorized, so no
P1-D work existed to finish.

Checkpoint (commit `0b675c6` on `main`):

| Item | State |
|---|---|
| P1-A bandits, P1-B MDP / Q-learning, P1-C policy gradients / GAE | code in `rl_fundamentals/`, notes in `docs/p1/`, figures and CSVs in `reports/p1/`, 54 tests passing |
| P1-D PPO, GRPO, toy RAG reward hacking | not started; plan in [LEARNING_PLAN.md](LEARNING_PLAN.md), "Plan for P1-D" |
| AWS | read-only preflight only; nothing launched; no quota request filed; findings in [AWS_INFRASTRUCTURE.md](AWS_INFRASTRUCTURE.md) |
| Open author decisions | P1-D approval; on-demand G/VT quota 4 → 8 vCPU (D017); pinning the account ID; MFA on the CLI profile |

To resume: re-run `make test` and `make preflight` (quotas, AMIs and prices change), re-check that
the TRL / vLLM versions planned for P2 are still current, then ask for approval of `Paper 2 / P1-D`.
Paper 3 may reuse P1 code. If shared code moves into `src/ragfailbench/`, Paper 2 imports it from
there and its tests must keep passing.
