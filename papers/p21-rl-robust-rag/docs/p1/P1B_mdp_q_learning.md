# P1-B — MDPs, Bellman equations, value iteration, Q-learning

Code: [`rl_fundamentals/mdp.py`](../../rl_fundamentals/mdp.py),
[`rl_fundamentals/q_learning.py`](../../rl_fundamentals/q_learning.py) ·
Tests: [`tests/test_p1b_mdp.py`](../../tests/test_p1b_mdp.py) (11),
[`tests/test_p1b_q_learning.py`](../../tests/test_p1b_q_learning.py) (8) ·
Experiment: [`rl_fundamentals/experiments/p1b.py`](../../rl_fundamentals/experiments/p1b.py) ·
Outputs: [`reports/p1/p1b/`](../../reports/p1/p1b/)

Reproduce (CPU, about 15 s): `make p1b` from `papers/p21-rl-robust-rag/`.

## 1. Architecture and intuition

```
 model known (P, R)                         model unknown: only samples
 ┌───────────────────────────┐             ┌───────────────────────────────────────┐
 │ Bellman equations         │             │ agent: Q table, ε-greedy behaviour    │
 │  ├ policy evaluation  V^π │             │   a ──► environment.step(s, a)        │
 │  ├ value iteration    V*  │  same fixed │   ◄── (r, s')                          │
 │  └ policy iteration   π*  │◄── point ──►│ Q(s,a) += α [r + γ max Q(s') − Q(s,a)] │
 └───────────────────────────┘             └───────────────────────────────────────┘
       dynamic programming                          Q-learning (TD control)
```

The bandit (P1-A) had one state. An MDP adds **state**: an action now changes which situation you
are in next, so a good action is one that is good *now and for what it leads to*. The value of a
state summarises everything that follows; the Bellman equation says that value equals immediate
reward plus the discounted value of where you land. Dynamic programming solves it with the model;
Q-learning approximates the same fixed point from sampled transitions only.

## 2. Mathematics

MDP (S, A, P, R, γ): P(s'|s,a) transition probabilities, R(s,a) expected reward, γ ∈ [0, 1).
Return G_t = Σ_k γ^k R_{t+k+1}. Terminal states are absorbing with zero reward.

**Bellman expectation** (fixed policy π):

  V^π(s) = Σ_a π(a|s) [ R(s,a) + γ Σ_s' P(s'|s,a) V^π(s') ]  →  V^π = (I − γP_π)^{-1} R_π

A linear system: exact solve or repeated application (iterative policy evaluation).

**Bellman optimality:**

  V*(s) = max_a [ R(s,a) + γ Σ_s' P(s'|s,a) V*(s') ],  Q*(s,a) = R(s,a) + γ Σ_s' P(s'|s,a) max_a' Q*(s',a')

**Value iteration** applies the optimality backup T repeatedly. T is a γ-contraction in the max
norm (‖TV − TU‖∞ ≤ γ‖V − U‖∞), so V_k → V* from any start and the change per sweep shrinks by at
least a factor γ. **Policy iteration** alternates exact evaluation and greedy improvement; it
terminates in finitely many steps because there are finitely many deterministic policies and
each step does not decrease the value.

**Q-learning** (model-free, off-policy): after each sampled transition (s, a, r, s'),

  Q(s,a) ← Q(s,a) + α [ r + γ max_a' Q(s',a') − Q(s,a) ]   (the max term is 0 if s' is terminal)

The bracket is the TD error δ. The target uses the greedy max, while actions come from an
ε-greedy behaviour policy, hence *off-policy*. With every (s,a) visited infinitely often and
step sizes satisfying Σα = ∞, Σα² < ∞, Q → Q*. With constant α (used here) Q keeps fluctuating
around Q*.

**Link to P1-A:** with one state and γ = 0 the target is just r, and the update is the bandit
estimate with a constant step size (unit test `test_one_state_gamma_zero_reduces_to_bandit`).

## 3. Minimal implementation

```python
V_new = (R + gamma * P @ V).max(axis=1)                  # one value-iteration sweep (S,A,S)·(S,)
V_pi  = np.linalg.solve(I - gamma * P_pi, R_pi)          # exact policy evaluation
target = r + (0.0 if done else gamma * Q[s2].max())      # Q-learning
Q[s, a] += alpha * (target - Q[s, a])
```

The Q-learner only calls `mdp.step(s, a, rng)` (a simulator that returns the *realized* reward);
it never reads P or R. A test corrupts R and checks that learning is unchanged.

## 4. Step-by-step numerical examples

All generated into [`reports/p1/p1b/worked_examples.md`](../../reports/p1/p1b/worked_examples.md):

1. **Value iteration on a 4-state chain** (γ = 0.9, +1 for reaching the goal): the reward moves
   back one state per sweep, V = [0, 0, 1, 0] → [0, 0.9, 1, 0] → [0.81, 0.9, 1, 0], then no change.
2. **Bellman expectation** for "right with probability 0.7": V^π = [0.638, 0.739, 0.900, 0],
   with a hand check of state 2: 0.3·0.9·0.739 + 0.7·1 = 0.900.
3. **The first 19 Q-learning updates** on the chain with every TD target and TD error: the +1
   reaches state 2 in episode 1 (Q = 0.5), state 1 in episode 2 (0.225), state 0 in episode 3 (0.101).

## 5. Tests and learning curves

Tests cover: invalid MDPs rejected (non-stochastic P, γ = 1, non-absorbing terminal); the chain's
closed form; exact = iterative policy evaluation for a random stochastic policy; V* is a fixed
point of the optimality backup and equals the greedy policy's value; the contraction property
sweep by sweep; value iteration = policy iteration (values and actions); gridworld slip
probabilities, walls, realized rewards with the right mean; Q-learning's update by hand,
terminal handling, the bandit special case, exact convergence on the chain, near-optimal policy
on the slippery grid, reproducibility, and that it uses samples only.

![value maps](../../reports/p1/p1b/p1b_value_maps.png)
![value iteration convergence](../../reports/p1/p1b/p1b_value_iteration_convergence.png)
![Q-learning curves](../../reports/p1/p1b/p1b_q_learning_curves.png)

## 6. Findings (3×4 gridworld of Russell & Norvig: step reward −0.04, γ = 0.95)

- **Uncertainty changes the optimal plan, not only its value.** V*(start) drops from 0.666
  (deterministic moves) to 0.531 with slip 0.2. From the start both policies go up the left
  column, but the policy changes at the bottom-middle cell: without slip it takes the shortest
  path, right and then up past the trap; with slip it turns back left and goes round by the left
  column, accepting more −0.04 steps to stay away from the −1 cell. The bottom-right cell points
  left in both cases (moving up from it enters the trap).
- **Value iteration and policy iteration agree exactly.** Policy iteration needs 4–5 improvement
  steps; value iteration needs 6 sweeps without slip (the path length) and 36 sweeps to 1e-10
  with slip.
- **Convergence is far faster than the γ bound.** With slip 0.2, value iteration needs 26, 32 and
  38 sweeps for γ = 0.5, 0.9, 0.99, and the observed per-sweep rate is about 0.44 in all three
  cases, not γ. The rate equals the spectral radius of γP_π* restricted to non-terminal states
  (0.456, 0.438, 0.433): the optimal policy reaches a terminal state quickly, so the future is
  effectively short. The γ^k bound (0.99^40 ≈ 0.67) is very loose here.
- **The policy is right long before the values are** (20 seeds, 3,000 episodes, α = 0.1):

  | ε | Greedy value at start, final (V* = 0.531) | Seeds within 0.01 of V* | Mean first within 0.01 (episodes / env steps) | max \|Q − Q*\| final |
  |---|---|---|---|---|
  | 0.05 | 0.528 (min 0.506) | 18 / 20 | 600 / 4.5k | 0.56 |
  | 0.2 | 0.526 (min 0.489) | 17 / 20 | 450 / 3.9k | 0.44 |
  | 0.5 | 0.499 (min 0.111) | 13 / 20 | 350 / 4.4k | 0.26 |

  More exploration gives more accurate Q-values overall (less error on actions the greedy policy
  rarely takes), yet **a less reliable greedy policy**: with ε = 0.5 only 74% of the last 20
  checkpoints were optimal, versus 92% with ε = 0.05.
- **Tiny value errors can cause large behaviour errors.** The worst seed (ε = 0.5, final value
  0.111) learned Q-values within about 0.01 of Q* at the cells concerned, but one near-tie flipped
  so the greedy action at (row 1, col 2) points into the wall; the agent then leaves that cell
  only by slipping. The value of the greedy policy is a discontinuous function of Q.

Inconclusive: why higher ε makes the greedy policy less stable has not been isolated. Candidate
explanation: with constant α = 0.1 the Q estimates stay noisy, several cells have near-tied
actions (Q* gaps of about 0.01), and higher ε puts more noisy updates on those cells. Testing it
would need decaying α or per-cell update counts; not pursued in P1-B.

## 7. Comparison

| | Bandit (P1-A) | Value / policy iteration | Q-learning |
|---|---|---|---|
| States | 1 | many | many |
| Needs the model P, R | — | **yes** | no, samples only |
| What is learned | Q(a) | V* then π* | Q*(s,a), π = greedy(Q) |
| Target | observed r | full expectation over s' | one sample r + γ max Q(s') (bootstraps) |
| Exploration | ε / UCB | none needed (sweeps all states) | ε-greedy behaviour policy |
| Exact here? | — | yes (to 1e-10) | policy yes, values approximately |

## 8. Relevance to LLM reinforcement learning

- **Text generation is an MDP** with state = prompt + tokens so far, action = next token,
  deterministic transitions (append the token), and usually a single reward at the end
  (γ = 1, finite horizon: the episode ends at EOS or a token limit). The chain example is exactly
  the credit-assignment problem of a terminal reward: something must carry it back to earlier
  tokens.
- **PPO learns a value function (critic) for that purpose; GRPO does not**: it uses the mean
  reward of a group of sampled answers to the same prompt as the baseline. P1-C/P1-D build up to
  both.
- **Value-based control (Q-learning) is rarely used directly for LLMs**: the action space is the
  vocabulary (about 150k tokens) and states are unbounded, so Q must be approximated, and acting
  by argmax over approximate values is brittle; the bad-seed result above shows how small value
  errors flip behaviour. This motivates optimizing the policy directly (P1-C).
- **Off-policy vs on-policy**: Q-learning learns about the greedy policy from ε-greedy data. PPO
  and GRPO are (nearly) on-policy and correct for slightly stale samples with importance ratios
  and clipping (P1-D).
- **Good behaviour with poor value estimates, and vice versa**: here the policy was near-optimal
  while max |Q − Q*| was 0.26–0.56. For the RAG experiments this supports evaluating behaviour
  directly (abstention, conflict handling, accuracy) rather than trusting training reward or
  learned values.

## 9. Limitations

Tiny tabular problems (11 grid states), one layout, known model for dynamic programming,
constant α, ε fixed per run, 20 seeds. Function approximation, which every LLM setting
requires, is absent, and with it the instabilities it brings (the "deadly triad" of
bootstrapping, off-policy data and approximation). Results are illustrative only.
