# Paper 2.1 — Research findings

Every result is recorded here, positive, negative or inconclusive, with the files that support it.
P1 results are about learning the methods on toy problems; they are not RAG findings.

Legend: ✅ expected result confirmed · ❗ surprising / worth remembering · ❌ negative · ❓ inconclusive

## P0 — Repository assessment (2026-12-06)

- ❗ The Paper 2.0 scoring rules can be gamed once they are a training target: a fixed sentence
  combining a conflict cue and an abstention marker counts as correct for missing evidence,
  hard negative and conflict items (H2 in RESEARCH_PLAN). Fine for scoring models not trained on
  them; not safe as an RL reward without clean items and penalties.
- ❗ Evaluation correctness uses an LLM judge, so any deterministic training reward is an
  approximation of the evaluation score; agreement must be measured (H1).
- ❗ Data from the Paper 2.0 corpus cannot be used for training without leakage: the 4 published
  runs' seeds use 459 of 768 pages, and failure contexts draw passages from the whole corpus (H5).
- Seed questions repeat across Paper 2.0's seeded runs (749 seeds, 636 unique), so the three runs
  are not independent samples of questions; relevant when pooling them as a final benchmark.

## P1-A — Bandits (2026-12-06)

Source: [`docs/p1/P1A_bandits.md`](p1/P1A_bandits.md), [`reports/p1/p1a/results.json`](../reports/p1/p1a/results.json).
10-armed testbed, 2,000 runs × 1,000 steps.

- ✅ Greedy locks onto an early favourite: 35.6% best-arm share, flat from step ≈ 150; linear
  regret (530 ± 26).
- ✅ UCB (c = 2) has the lowest and sub-linear regret: 148 ± 1.5 at 1,000 steps (×1.27 from step
  500 to 1,000), 85.6% best-arm share.
- ✅ ε = 0.1 learns quickly but explores forever: 80.1% share, regret still linear (235 ± 6).
- ❗ Too much exploration is as bad as none: ε = 0.5 earns less than greedy (0.75 vs 1.02 average
  reward); best ε ≈ 1/16, best c ≈ 0.5–1, and the textbook c = 2 is not optimal at this horizon.
- ❗ The average-reward curve of greedy looks converged while 64% of runs use a wrong arm: a flat
  reward curve says nothing about what was achievable.
- ❓ Method ranking depends on hyper-parameters and horizon (UCB c = 4 < ε-greedy ε = 1/16).

## P1-B — MDPs and Q-learning (2026-12-06)

Source: [`docs/p1/P1B_mdp_q_learning.md`](p1/P1B_mdp_q_learning.md), [`reports/p1/p1b/results.json`](../reports/p1/p1b/results.json).
3×4 gridworld (step −0.04, γ = 0.95), 20 seeds for Q-learning.

- ✅ Value iteration and policy iteration give identical values and actions; the chain's closed
  form is recovered exactly; Q-learning recovers Q* exactly on the deterministic chain.
- ✅ Stochastic moves (slip 0.2) change the optimal plan, not only its value: V*(start) 0.666 →
  0.531, and from the bottom-middle cell the policy detours away from the trap.
- ❗ Value iteration converged at a per-sweep rate of ≈ 0.44 for γ = 0.5, 0.9 and 0.99 alike
  (26 / 32 / 38 sweeps to 1e-10): the rate is the spectral radius of γP_π* over non-terminal
  states, because episodes end quickly. The γ bound is very loose when episodes are short.
- ❗ The greedy policy becomes near-optimal (within 0.01 of V* at the start state) after about
  350–600 episodes, while max |Q − Q*| is still 0.26–0.56 after 3,000 episodes: good behaviour
  with poor value estimates.
- ❗ Small value errors can produce large behaviour errors: one ε = 0.5 seed ended at value 0.111
  (V* = 0.531) because a near-tie flipped and the greedy action pointed into a wall.
- ❌/❓ More exploration (ε = 0.5) gave more accurate Q-values but a *less* reliable greedy policy
  (13/20 seeds optimal at the end vs 18/20 for ε = 0.05; 74% vs 92% of late checkpoints). Cause
  not isolated (candidate: constant α = 0.1 noise on near-tied actions).

## Carried forward as questions for later phases

- Does the "policy right, values wrong" gap matter for PPO's critic versus GRPO's critic-free
  baseline on RAG prompts? (P1-D, P2)
- Exploration in LLM RL comes from sampling several completions; how many generations per prompt
  are needed before abstention / conflict behaviours are sampled at all on the training mix? (P2–P4)
- Near-ties between behaviours (answer vs abstain) on borderline contexts may flip under small
  reward changes, the analogue of the gridworld result; worth checking in P4 reward sensitivity.
