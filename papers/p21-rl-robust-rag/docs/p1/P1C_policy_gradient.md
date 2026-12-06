# P1-C — Policy gradients: REINFORCE, baselines, advantage estimation, GAE

Code: [`rl_fundamentals/policy_gradient.py`](../../rl_fundamentals/policy_gradient.py) ·
Tests: [`tests/test_p1c_policy_gradient.py`](../../tests/test_p1c_policy_gradient.py) (19) ·
Experiment: [`rl_fundamentals/experiments/p1c.py`](../../rl_fundamentals/experiments/p1c.py) ·
Outputs: [`reports/p1/p1c/`](../../reports/p1/p1c/) (figures, CSVs, `worked_examples.md`, `results.json`)

Reproduce (CPU, about 4.5 min): `make p1c` from `papers/p21-rl-robust-rag/`.
Environments are the P1-A bandit testbed and the P1-B gridworlds; every sampled estimator is
checked against the **exact** gradient, computed from the model.

## 1. Architecture and intuition

```
             ┌──────────────── policy π_θ(a|s) = softmax(θ[s,:]) ────────────────┐
             │                                                                    │
    sample episodes ──► rewards r ──► returns G_t ──► advantage estimate Â_t ──► gradient ĝ = Σ γ^t Â_t ∇log π(a_t|s_t)
                                          ▲                   ▲                          │
                                          │      critic V(s) ─┘ (baseline / bootstrap)   │
                                          │                                              ▼
                                          └──────────────── θ ← θ + α ĝ ◄────────────────┘
```

Q-learning (P1-B) learns how good each action is and then acts greedily. A policy-gradient method
skips the "then": it adjusts action probabilities directly, making actions that turned out better
than expected more likely. Everything in this module is about **how to tell, from noisy samples,
whether an action was better than expected**: that is the advantage, and the quality of its
estimate decides how fast and how reliably learning works.

## 2. Policy, reward, return, value, advantage, gradient

| Quantity | Definition | Role | In LLM RL |
|---|---|---|---|
| Policy π_θ(a\|s) | action probabilities, here softmax of a table θ | the thing being learned | the language model's next-token distribution |
| Reward r_{t+1} | scalar from the environment after a_t | the only training signal | usually one score for the whole answer (verifier, rule, judge) |
| Return G_t | Σ_k γ^k r_{t+k+1} | what one trajectory earned from t on | the final reward (γ = 1, reward only at the end) |
| Value V^π(s) | E[G_t \| s_t = s] | what the policy earns *on average* from s | PPO's critic; GRPO replaces it by the group mean reward |
| Q^π(s,a) | E[G_t \| s_t = s, a_t = a] | average return after a particular action | rarely learned explicitly for LLMs |
| Advantage A^π(s,a) | Q^π(s,a) − V^π(s) | better or worse than the policy's average; E_π[A] = 0 | GRPO: (r − mean of group) / std of group |
| Gradient ∇_θ J | Σ_s d^π(s) Σ_a π(a\|s) A^π(s,a) ∇_θ log π(a\|s) | direction that raises expected return | backpropagated through the network from the log-probs of sampled tokens |

## 3. Mathematical derivation

**Objective.** J(θ) = V^{π_θ}(s_0) = E_τ[Σ_t γ^t r_{t+1}], τ a trajectory from the start state.

**Log-derivative (score-function) trick.** For any f, ∇_θ E_{x~p_θ}[f(x)] = E[f(x) ∇_θ log p_θ(x)],
because ∇p = p ∇log p. The probability of a trajectory is a product of policy and transition terms;
only the policy terms depend on θ, so ∇ log p_θ(τ) = Σ_t ∇ log π_θ(a_t|s_t). Rewards before time t
cannot depend on a_t, which removes them (causality) and gives **REINFORCE**:

  ∇J = E[ Σ_t γ^t G_t ∇ log π(a_t|s_t) ].

**Policy gradient theorem** (the same quantity in expectation, written over states):
∇J = Σ_s d^π(s) Σ_a π(a|s) Q^π(s,a) ∇ log π(a|s), with d^π(s) = Σ_t γ^t P(s_t = s) the discounted
visitation. In matrix form d^π = (I − γ P_π^T)^{-1} e_{s0}, which the code computes exactly.

**Softmax score.** For π = softmax(θ[s,:]), ∇_{θ[s,:]} log π(a|s) = onehot(a) − π(·|s). So the exact
gradient of the tabular policy is ∂J/∂θ[s,a] = d^π(s) π(a|s) A^π(s,a) — checked against central
finite differences of the exact J to 1e-9.

**Baselines are free.** For any b(s) that does not depend on the action,
Σ_a π(a|s) b(s) ∇ log π(a|s) = b(s) ∇ Σ_a π(a|s) = b(s) ∇ 1 = 0. Subtracting b(s_t) from G_t leaves
the expectation unchanged and can reduce variance. The best simple choice is close to V^π(s),
which turns G_t − V(s_t) into an estimate of the advantage.

**TD error as an advantage estimate.** δ_t = r_{t+1} + γ V(s_{t+1}) − V(s_t). If V = V^π exactly,
E[δ_t | s_t, a_t] = Q^π(s_t,a_t) − V^π(s_t) = A^π(s_t,a_t): unbiased, and it uses one reward instead
of a whole noisy return. If V is wrong, δ_t is biased by γ E[V(s')] − V(s) errors that **do**
depend on the action (through s'), so the bias does not cancel.

**GAE(λ).** Average the k-step advantage estimates Â^(k) = Σ_{l<k} γ^l δ_{t+l} with weights
(1−λ)λ^{k−1}:

  Â_t^{GAE(γ,λ)} = Σ_l (γλ)^l δ_{t+l},   computed backwards as Â_t = δ_t + γλ Â_{t+1}.

λ = 0 gives δ_t (lowest variance, fully reliant on V); λ = 1 telescopes to G_t − V(s_t) (Monte Carlo:
unbiased for any V because V(s_t) is a baseline, highest variance). λ trades bias for variance.

**Why γ^t.** The γ^t factor makes the sample estimator match the discounted objective exactly; many
implementations drop it (a different, slightly biased objective). Here it is kept so that every
estimator can be validated against the exact gradient.

## 4. Step-by-step numerical examples

Generated into [`reports/p1/p1c/worked_examples.md`](../../reports/p1/p1c/worked_examples.md):

1. **One REINFORCE step on a bandit.** Uniform π over 3 arms, arm 1 sampled, R = 2, α = 0.1:
   without a baseline π(1) rises 0.333 → 0.379; with b = 1.5 it rises to 0.345; with b = 2.5 it
   *falls* to 0.322. The baseline turns "reward was positive" into "reward beat expectation".
2. **Exact chain quantities** under the uniform policy: V, Q, A, d and ∂J/∂θ per state, with the
   finite-difference column agreeing to 1e-9. Example: state 2 has A(right) = +0.264, d = 0.858,
   π = 0.5, so ∂J/∂θ[2,right] = 0.858 · 0.5 · 0.264 = +0.113.
3. **One episode** with G_t, V(s_t), δ_t and GAE for λ = 0, 0.5, 1; the λ = 0 column equals δ_t and
   the λ = 1 column equals G_t − V(s_t).

## 5. Minimal implementation

```python
pi = softmax(theta, axis=1)
ep = rollout(mdp, pi, rng)                              # (s_t, a_t, r_{t+1}, s_{t+1})
G = discounted_returns(ep.rewards, gamma)               # REINFORCE weights
delta = r + gamma * V[s_next] * (1 - terminal) - V[s]   # TD errors
A = gae(delta, gamma, lam)                              # A_t = delta_t + gamma*lam*A_{t+1}
g[s_t] += gamma**t * A_t * (onehot(a_t) - pi[s_t])      # episode_gradient
theta += alpha * g
```

Learners: `GradientBandit` (REINFORCE on a bandit, with / without running-mean baseline);
`policy_gradient_learning(method=...)` with `reinforce` (ψ = G_t), `baseline` (ψ = G_t − V(s_t),
V learned by Monte Carlo) and `actor_critic` (ψ = GAE(0.9) with V learned towards λ-returns).
One episode per update, constant step sizes, no optimiser tricks.

## 6. Tests

19 tests: softmax normalisation and shift invariance; the score function against a numerical
derivative; E_π[∇ log π] = 0; the policy gradient theorem against finite differences (chain and
grid); E_π[A] = 0, d ≥ 0; zero gradient and non-positive advantages at the optimal policy;
returns and the GAE recursion by hand; GAE λ = 0 → δ and λ = 1 → G − V; bootstrapping of truncated
episodes; the fast sampler against P; **unbiasedness** of REINFORCE, value-baseline and TD estimators
(every component within 4.5 standard errors over 6,000 episodes) and their variance ordering;
**bias** of the TD estimator with a wrong critic while λ = 1 stays unbiased; the gradient-bandit
update by hand; the baseline result on shifted rewards; actor-critic reaching V* on the grid;
reproducibility.

## 7. Experiments and findings

### E1 — Baselines on the bandit (500 runs × 1,000 steps, α = 0.1)

![E1](../../reports/p1/p1c/p1c_e1_bandit_baseline.png)

| q*(a) | Gradient bandit + baseline | Gradient bandit, no baseline | ε-greedy 0.1 (P1-A) | UCB c=2 (P1-A) |
|---|---|---|---|---|
| N(0, 1): best-arm share, last 100 / regret | 85.4% / 177 | 84.8% / 180 | 79.9% / 232 | 85.7% / 148 |
| N(4, 1) | 82.8% / 185 | **50.0% / 464** | 79.4% / 270 | 85.7% / 148 |

- ✅ When rewards are centred near 0, the baseline hardly matters. Adding +4 to every reward (a
  change that does not alter which arm is best) breaks REINFORCE without a baseline: every
  sampled arm gets reinforced, whatever it pays.
- ❗ With a baseline, the policy-gradient bandit matches UCB on best-arm share and beats
  ε-greedy, despite never estimating arm values explicitly.
- ❓ ε-greedy is not perfectly shift-invariant either (regret 232 → 270): its estimates start at 0,
  which is pessimistic when all arms pay about 4.

### E2 — Gradient bias and variance against the exact gradient (small grid, 10,000 episodes)

![E2](../../reports/p1/p1c/p1c_e2_gradient_bias_variance.png)

Total variance of a one-episode gradient estimate (sum over the 44 parameters) and mean cosine
between a single-episode estimate and the true gradient:

| Estimator | Variance, uniform policy | Variance, partly trained | Cosine (uniform / trained) | Episodes for 50% relative noise (uniform / trained) |
|---|---|---|---|---|
| REINFORCE (G_t) | 3.82 | 0.595 | 0.12 / 0.26 | 538 / 874 |
| constant baseline (G_t − J) | 1.44 | 0.285 | 0.12 / 0.31 | 203 / 418 |
| value baseline (G_t − V^π(s_t)) = GAE λ=1 | 1.30 | 0.231 | 0.16 / 0.39 | 184 / 339 |
| GAE λ=0.9, exact V | 0.43 | 0.129 | 0.30 / 0.43 | 61 / 190 |
| TD advantage (GAE λ=0), exact V | **0.107** | **0.043** | 0.49 / 0.45 | **15 / 64** |

- ✅ All estimators with the exact V are unbiased: their measured bias equals the Monte Carlo
  noise floor (e.g. REINFORCE 0.118 vs floor 0.116).
- ✅ Variance falls REINFORCE > constant baseline > value baseline > GAE(λ<1): a constant baseline
  alone removes 52–62%, the state-value baseline 61–66%, and the one-step TD advantage with an exact
  critic 93–97%.
- ❗ The value baseline is only slightly better than a single constant baseline here (1.30 vs 1.44;
  0.231 vs 0.285). Most of the gain comes from centring the return at all.
- ❗ With a **noisy critic** (V^π + N(0, 0.3)), small λ is badly biased: at λ = 0 the expected
  gradient is off by 2.0–2.7 times the true gradient's norm. Bias falls to the noise floor only at
  λ = 1. The error of a 32-episode batch is smallest at an intermediate λ (0.75 for the trained
  policy, 0.9 for the uniform one): the bias/variance trade-off that GAE is designed for.
- ❗ Even the best estimator needs tens of episodes before noise falls to half the gradient's size;
  REINFORCE needs hundreds. Most single 32-episode gradients point mostly in noise directions
  (relative error > 1), and learning still works because many small steps average them.

### E3 — Step-size sensitivity versus Q-learning (20 seeds per setting)

![E3](../../reports/p1/p1c/p1c_e3_step_size_sensitivity.png)

Final value (mean / worst seed / seeds within 0.02 of V*), policy-gradient methods scored by their
stochastic policy, Q-learning (ε = 0.1) by its greedy policy:

| Large grid (22 states, γ = 0.99, V* = 0.773), 3,000 episodes | α = 0.05 | 0.1 | 0.2 | 0.5 | 1 | 2 |
|---|---|---|---|---|---|---|
| REINFORCE | 0.705 / 0.654 / 0 | 0.724 / 0.660 / 3 | 0.740 / 0.603 / 11 | 0.462 / −1.0 / 1 | 0.298 / −1.0 / 0 | −0.014 / −1.0 / 0 |
| REINFORCE + baseline | 0.719 / 0.707 / 0 | 0.742 / 0.730 / 0 | 0.756 / 0.752 / 18 | 0.726 / 0.550 / 14 | 0.461 / −1.0 / 6 | 0.106 / −1.0 / 3 |
| actor-critic GAE(0.9) | 0.717 / 0.714 / 0 | 0.743 / 0.739 / 0 | 0.756 / 0.754 / 20 | 0.764 / 0.763 / 20 | **0.767 / 0.766 / 20** | 0.761 / 0.632 / 19 |
| Q-learning | **0.770 / 0.769 / 20** | 0.708 / −0.486 / 19 | 0.751 / 0.534 / 18 | 0.491 / −1.0 / 12 | 0.632 / −1.0 / 11 | — |

On the small grid (V* = 0.531, 1,500 episodes) the picture is milder: actor-critic stays within
0.02 of V* in 19–20 seeds for α = 0.5–2 (17 at α = 0.2). REINFORCE and +baseline peak at α = 0.5 (17–18 seeds).
Q-learning is best at α = 0.05–0.1 (0.523–0.524 mean) but has a worst seed of 0.39–0.47, and it
degrades from α = 0.2.

- ❗ **Plain REINFORCE has a narrow usable step-size range** and fails catastrophically above it:
  at α ≥ 0.5 on the large grid seeds converge to a near-deterministic policy that walks into the
  trap (value −1). Once the softmax saturates, its gradient vanishes and it cannot recover.
- ✅ The Monte Carlo baseline widens the stable range (α = 0.5 still works in 14/20 seeds);
  the actor-critic stays near-optimal in 19–20 of 20 seeds for α = 0.2–2 on the large grid and
  α = 0.5–2 on the small one.
- ❌ **Policy gradient did not beat Q-learning on final value**: Q-learning with α = 0.05 matches
  or exceeds every policy-gradient setting on the large grid on the selection seeds. Q-learning is
  also sensitive to α, with failing seeds from α = 0.1.

### E4 — Learning curves at each method's best α (chosen by AUC on seeds 0–19, shown on fresh seeds 100–119)

![E4](../../reports/p1/p1c/p1c_e4_learning_curves.png)

| Method (α) | Median env steps to within 0.02 of V* | Seeds that get there | Final value mean / worst | Entropy at 38k steps (uniform = 1.39) |
|---|---|---|---|---|
| Q-learning (0.05) | **3.7k** | 20 / 20 | 0.742 / **0.375** | — |
| actor-critic GAE(0.9) (1.0) | 8.4k | 20 / 20 | **0.767 / 0.765** | 0.55 |
| REINFORCE + baseline (0.2) | 40.7k | 18 / 20 | 0.756 / 0.752 | 0.69 |
| REINFORCE (0.2) | 45.1k | 15 / 20 | 0.730 / 0.477 | 0.68 |

- ❌ **Q-learning is the most sample-efficient method here**, by about 2× over actor-critic and
  more than 10× over REINFORCE. With a small discrete state space, bootstrapping from a table
  reuses every transition very efficiently.
- ❗ But Q-learning's greedy policy is **unstable late**: its worst fresh seed ends at 0.375, and its
  mean on fresh seeds (0.742) is below its mean on the selection seeds (0.770). This repeats P1-B's
  "small Q errors flip the argmax". It is also a **selection effect**: choosing α on the same seeds
  overstated its performance, which is exactly why the protocol keeps dev and final evaluation separate.
- ✅ Actor-critic with GAE is the most reliable method: every seed near-optimal, and the narrowest
  spread.
- ❓ The policy-gradient methods keep some entropy (0.55–0.69 nats), so their stochastic policies
  sit slightly below V*; scoring their greedy policies would raise them. The comparison mixes
  two scoring rules (stochastic vs greedy policy), stated in every figure.

## 8. Comparison with Q-learning

| | Q-learning (P1-B) | REINFORCE | + baseline | actor-critic GAE |
|---|---|---|---|---|
| Learns | Q*(s,a) | π directly | π, plus V for centring | π and V (critic) |
| Uses | bootstrapped TD targets, off-policy | full Monte Carlo returns, on-policy | same | TD errors mixed by λ, on-policy |
| Bias / variance | biased while Q is wrong; low variance | unbiased, very high variance | unbiased, lower variance | biased if V is wrong (λ < 1), low variance |
| Here: sample efficiency | best (3.7k steps) | worst (45k) | 41k | 8.4k |
| Here: reliability | unstable greedy policy | collapses at large α | better | best |
| Action space | needs max over actions | any differentiable π | any | any |
| Stochastic policies | no (greedy + ε) | yes | yes | yes |

## 9. Relevance to LLM reinforcement learning

- **The objects are the same.** An LLM's next-token distribution is a softmax; the score
  onehot(token) − π over the vocabulary is exactly `grad_log_softmax`, backpropagated into the
  network instead of a table. RLVR-style training with one reward per answer is REINFORCE with
  G_t = final reward for every token (γ = 1).
- **Baselines are not optional.** E1 shows that a reward offset breaks un-centred REINFORCE.
  Reward designs for RAG (e.g. +1 for a correct answer *and* +1 for a correct abstention) shift
  the mean reward by construction. GRPO subtracts the per-prompt group mean and divides by the group
  std, which makes it invariant to per-prompt shifts and scales; RLOO uses a leave-one-out mean.
- **Constant versus learned baselines.** In E2 a single constant baseline gave most of the
  variance reduction of a state-value baseline. That is consistent with critic-free methods (GRPO,
  RLOO) being competitive when the reward arrives only at the end. PPO's token-level critic is
  the analogue of the GAE(λ) estimators, but an LLM-sized critic is expensive, and E2 shows what
  a wrong critic does with small λ: biased gradients. This is one reason LLM practice uses λ close
  to 1 or no critic.
- **Premature collapse.** REINFORCE at a large step size drove the policy to a deterministic bad
  action with no way back (E3). LLM analogues are entropy / mode collapse; P1-D covers the standard
  remedies (clipped ratios, KL to a reference policy).
- **Batch size and noise.** A 32-episode gradient was mostly noise even for good estimators. GRPO
  uses several completions per prompt and many prompts per step for this reason; P2 should
  measure gradient noise, not only reward.
- **Value-based is not worse by nature.** Q-learning was the most sample-efficient method in this
  small discrete setting. LLM RL uses policy gradients because max_a over sequences and a Q-table
  over contexts are intractable, not because policy gradients are always more efficient.

## 10. Limitations

Tabular softmax (no shared parameters, no function approximation, no generalisation across
states); tiny MDPs; one-episode updates with constant step sizes (no Adam, no batching, no
gradient clipping); the "noisy critic" is i.i.d. noise, unlike a learned critic's structured
errors; step sizes from coarse grids; 20 seeds; Q-learning scored by its greedy policy and the
policy-gradient methods by their stochastic policy; ε fixed at 0.1 for Q-learning. None of these
results transfers quantitatively to LLMs; they show mechanisms to watch for.
