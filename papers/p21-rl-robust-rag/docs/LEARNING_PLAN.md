# Paper 2 (formerly Paper 2.1) — Learning plan (P1: RL fundamentals, CPU only)

Goal: understand every quantity that appears in LLM RL training (rewards, values, returns,
advantages, policy gradients, importance ratios, clipping, KL, group baselines) by implementing
each one from scratch in NumPy on problems small enough to check by hand. Understanding over
optimisation; no GPU; reproducible with fixed seeds.

## Structure

| Stage | Modules | Status | Notes |
|---|---|---|---|
| **P1-A** | Multi-armed bandit, ε-greedy, UCB | ✅ 2026-12-06 | [P1A_bandits.md](p1/P1A_bandits.md) |
| **P1-B** | MDP, Bellman equations, value iteration (+ policy iteration), Q-learning | ✅ 2026-12-06 | [P1B_mdp_q_learning.md](p1/P1B_mdp_q_learning.md) |
| **P1-C** | REINFORCE, policy gradient theorem, baselines, advantage estimation, GAE | ✅ 2026-12-06 | [P1C_policy_gradient.md](p1/P1C_policy_gradient.md) |
| **P1-D** | PPO (ratio, clipping, KL), GRPO (group-normalised advantages), toy RAG reward hacking | ⏸ not started; Paper 2 paused 2026-12-06 | — |

## What every module delivers

1. High-level architecture and intuition (diagram + plain-language idea)
2. Mathematical explanation (definitions, update rules, the key property)
3. Minimal NumPy implementation (`rl_fundamentals/`)
4. Step-by-step numerical examples (generated tables, checked by hand)
5. Unit tests (`tests/`, in CI) and learning curves (`reports/p1/`, PNG + CSV)
6. Comparison with the previous algorithms
7. Relevance to LLM reinforcement learning
8. Experimental findings (positive, negative, inconclusive) and limitations

## P1-C (done; plan as approved)

| Module | Environment | Key checks |
|---|---|---|
| REINFORCE (softmax policy) | the P1-A testbed as a gradient bandit, then the P1-B chain/grid with a tabular softmax policy | score-function gradient matches finite differences; expected update direction is correct |
| Policy gradient theorem | the chain, exact gradient from P and R | Monte Carlo estimate converges to the exact gradient |
| Baselines | same | baseline leaves the gradient unbiased and lowers its variance (measured) |
| Advantage estimation, GAE(λ) | gridworld with a learned or exact V | λ = 0 gives the TD error, λ = 1 the Monte Carlo advantage; bias / variance curve over λ |

Link back: the bandit's incremental mean becomes the baseline; Q-learning's TD error becomes the
λ = 0 advantage.

## Plan for P1-D (proposed)

| Module | Key checks |
|---|---|
| PPO | the clipped objective's gradient is zero outside [1 − ε, 1 + ε] in the improving direction; several epochs on the same batch stay close to the old policy; KL penalty behaviour |
| GRPO | advantages are zero-mean per group; a group with identical rewards produces no update; equivalence to REINFORCE with a per-prompt mean baseline (+ std normalisation) |
| Toy RAG reward hacking | a contextual bandit with contexts {clean, missing evidence, conflict} and actions {answer gold, answer alternate, both, abstain, flag conflict, flag conflict + abstain}; with the Paper 2.0 scoring rules as reward, test whether GRPO drifts to the "flag + abstain" loophole and how that depends on the share of clean items; then test candidate fixes (more clean items, penalties) and record their trade-offs, whatever the outcome |

## Reading list (optional companions)

- Sutton & Barto, *Reinforcement Learning: An Introduction* (2nd ed.), ch. 2 (bandits), 3–4 (MDPs,
  DP), 6 (TD, Q-learning), 13 (policy gradient)
- Schulman et al., "High-Dimensional Continuous Control Using GAE" (2015); "Proximal Policy
  Optimization Algorithms" (2017)
- Shao et al., "DeepSeekMath" (2024), section on GRPO
- Hugging Face TRL documentation, `GRPOTrainer` (version to be pinned in P2)

## Running

```bash
cd papers/p21-rl-robust-rag
make test      # P1 unit tests (also in CI)
make p1a p1b p1c   # regenerate learning curves and worked examples into reports/p1/
```
