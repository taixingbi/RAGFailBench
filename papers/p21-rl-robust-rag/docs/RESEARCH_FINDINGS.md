# Paper 2 (formerly Paper 2.1) — Research findings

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

## P1-C — Policy gradients (2026-12-06)

Source: [`docs/p1/P1C_policy_gradient.md`](p1/P1C_policy_gradient.md), [`reports/p1/p1c/results.json`](../reports/p1/p1c/results.json).
Every estimator was validated against the exact gradient (policy gradient theorem = finite
differences to 1e-9).

- ✅ REINFORCE, constant-baseline, value-baseline and exact-critic GAE estimators are unbiased
  (measured bias = Monte Carlo noise floor). Variance falls from REINFORCE to constant baseline
  (−52 to −62%), to value baseline (−61 to −66%), to the one-step TD advantage with an exact critic
  (−93 to −97%).
- ❗ A constant baseline gives most of the variance reduction of a state-value baseline (1.44 vs
  1.30; 0.285 vs 0.231).
- ❗ Shifting all bandit rewards by +4 drops REINFORCE without a baseline from 85% to 50%
  best-arm share; with a baseline it is unaffected (83%). Reward offsets must be centred out.
- ❗ A noisy critic (V^π + N(0, 0.3)) makes low-λ advantages strongly biased (2.0–2.7× the gradient
  norm at λ = 0); only λ = 1 stays unbiased; the smallest 32-episode error is at λ ≈ 0.75–0.9.
- ❗ Plain REINFORCE fails catastrophically above a narrow step-size range: at α ≥ 0.5 on the large
  grid, seeds collapse to a deterministic policy that walks into the trap (value −1) and cannot
  recover. Actor-critic with GAE(0.9) stays near-optimal for α = 0.2–2 (19–20 of 20 seeds).
- ❌ Policy gradient did not beat Q-learning on efficiency: Q-learning reached within 0.02 of V* in
  a median 3.7k environment steps, actor-critic 8.4k, REINFORCE + baseline 41k, REINFORCE 45k.
- ❗ Q-learning's greedy policy was the least stable at the end (worst fresh seed 0.375 vs
  actor-critic 0.765), and its performance on fresh seeds (0.742) was below that on the seeds
  used to choose its step size (0.770): a small-scale **selection effect** that supports the
  dev / final split of the protocol.
- ❓ Policy-gradient methods were scored by their stochastic policy and Q-learning by its greedy
  policy; the remaining entropy (0.55–0.69 nats) costs the PG methods a little value. Not a
  like-for-like comparison of final policies.

## AWS preflight (2026-12-06, read-only)

- ✅ `research-admin` profile assumes `ResearchAdmin` in the intended account (ID ends in 6513).
- ✅ g6e.xlarge (1× L40S) can be launched on-demand now: G/VT on-demand quota 4 vCPU, 0 in use.
- ❌ g6e.2xlarge needs the on-demand quota raised to 8 vCPU; spot G/VT quota is 0.
- ❗ Spot prices for g6e are only 4–8% below on-demand today ($1.86 vs $1.59–1.80 for
  g6e.xlarge), so spot is not worth its interruption handling; the cost estimate no longer
  assumes spot.
- ✅ On-demand prices from the AWS Price List API match the P0 third-party figures
  ($1.861 / $2.2421 per hour).

## Carried forward as questions for later phases

- Does the "policy right, values wrong" gap matter for PPO's critic versus GRPO's critic-free
  baseline on RAG prompts? (P1-D, P2)
- Exploration in LLM RL comes from sampling several completions; how many generations per prompt
  are needed before abstention / conflict behaviours are sampled at all on the training mix? (P2–P4)
- Near-ties between behaviours (answer vs abstain) on borderline contexts may flip under small
  reward changes, the analogue of the gridworld result; worth checking in P4 reward sensitivity.
- Reward designs that pay for both correct answers and correct abstentions shift the mean reward;
  does GRPO's group normalisation fully remove the effect seen in the bandit (E1), including for
  prompts where all generations get the same reward (zero advantage)? (P1-D, P4)
- How noisy is the GRPO gradient at the batch sizes affordable on one L40S? P1-C suggests
  measuring gradient noise, not only reward, in P2.
- Do policies collapse to one behaviour (always abstain, always answer) the way REINFORCE
  collapsed at large step sizes, and do KL / clipping prevent it? (P1-D, P4)
