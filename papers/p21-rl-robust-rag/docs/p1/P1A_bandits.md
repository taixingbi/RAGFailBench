# P1-A — Multi-armed bandits: greedy, ε-greedy, UCB

Code: [`rl_fundamentals/bandits.py`](../../rl_fundamentals/bandits.py) ·
Tests: [`tests/test_p1a_bandits.py`](../../tests/test_p1a_bandits.py) (16) ·
Experiment: [`rl_fundamentals/experiments/p1a.py`](../../rl_fundamentals/experiments/p1a.py) ·
Outputs: [`reports/p1/p1a/`](../../reports/p1/p1a/)

Reproduce (CPU, about 70 s): `make p1a` from `papers/p21-rl-robust-rag/`.

## 1. Architecture and intuition

```
      ┌──────────── agent ────────────┐            ┌──── environment ────┐
      │ estimates Q(a), counts N(a)   │  arm A_t   │ k arms, arm a pays  │
      │ select(): which arm now?      │ ─────────► │ R ~ N(q*(a), 1)     │
      │ update(a, r): fold r into Q(a)│ ◄───────── │ (q* hidden)         │
      └───────────────────────────────┘  reward R_t └─────────────────────┘
```

One state, k actions, no consequences beyond the immediate reward. The only difficulty is that
the agent must **earn reward while it is still learning which arm is best**. Pulling the arm that
looks best (*exploit*) risks never discovering a better one; pulling others (*explore*) costs
reward now. Every RL algorithm in P1 has to resolve this tension somehow.

## 2. Mathematics

**Value estimate.** The sample average of the rewards seen from arm a, updated incrementally:

  Q_{n+1}(a) = Q_n(a) + (1/n) · (R_n − Q_n(a))

i.e. *estimate ← estimate + step size · (target − estimate)*. This "move toward a target" form is
the template for TD learning and Q-learning in P1-B (there the target is a bootstrapped estimate,
and the step size is a constant α).

**Greedy:** A_t = argmax_a Q_t(a) (ties broken at random).

**ε-greedy:** with probability ε pick a uniformly random arm, otherwise the greedy arm.
The greedy arm is chosen with probability 1 − ε + ε/k, so even with perfect estimates the share
of optimal actions is capped at 1 − ε(k−1)/k (0.91 for ε = 0.1, k = 10).

**UCB1:** A_t = argmax_a [ Q_t(a) + c · √( ln t / N_t(a) ) ], each arm pulled once first.
The bonus is an optimistic confidence width: it shrinks as N(a) grows and grows slowly (ln t) for
arms that are neglected, so exploration is *directed* at uncertain arms.

**Regret** after T steps: Σ_t ( q*(a*) − q*(A_t) ). Uniform exploration (fixed ε > 0) gives regret
linear in T; greedy can also be linear (it may lock onto a wrong arm forever); UCB's regret grows
like O(log T).

## 3. Minimal implementation

Each agent is a few lines (see `bandits.py`):

```python
def update(self, arm, reward):                 # sample average, all agents
    self.n[arm] += 1
    self.q[arm] += (reward - self.q[arm]) / self.n[arm]

def select(self):                              # ε-greedy
    if self.rng.random() < self.epsilon:
        return self.rng.integers(self.k)
    return argmax_random_tie(self.q, self.rng)

def select(self):                              # UCB1
    if (self.n == 0).any():
        return first untried arm
    return argmax_random_tie(self.q + self.c * np.sqrt(np.log(self.t) / self.n), self.rng)
```

## 4. Step-by-step numerical examples

Full traces (8 steps each, ε-greedy and UCB on a 3-armed bandit with q* = [0.2, 1.0, −0.5]) are
generated into [`reports/p1/p1a/worked_examples.md`](../../reports/p1/p1a/worked_examples.md).
A hand check of the UCB bonus (also a unit test): with c = 2, t = 10, N = [1, 9],

  bonus = 2·√(ln 10 / 1) = 3.035  and  2·√(ln 10 / 9) = 1.012.

With Q = [0.9, 1.0] the scores are 3.93 vs 2.01, so UCB pulls arm 0 even though its estimate is
lower: one sample is not enough evidence to give up on it.

## 5. Tests and learning curves

Tests cover: seeded environments, reward means, incremental mean = batch mean, random
tie-breaking, ε = 0 / ε = 1 limits, the 1 − ε + ε/k selection probability, the UCB hand-computed
bonus and initial sweep, reproducibility, regret ≥ 0 with equality iff optimal, and two
behavioural checks (exploration beats greedy on the testbed; UCB regret grows sub-linearly).

![learning curves](../../reports/p1/p1a/p1a_learning_curves.png)
![parameter study](../../reports/p1/p1a/p1a_parameter_study.png)

Data behind both figures: `p1a_learning_curves.csv`, `p1a_parameter_study.csv`, `results.json`.

## 6. Findings (10-armed testbed, 2,000 runs × 1,000 steps, seed 2026)

| Agent | Best-arm share, last 100 steps | Avg reward, last 100 | Cumulative regret at 1,000 (95% CI) | Regret at 500 |
|---|---|---|---|---|
| greedy | 35.6% | 1.00 | 530 ± 26 | 269 |
| ε-greedy ε = 0.01 | 60.0% | 1.29 | 356 ± 19 | 220 |
| ε-greedy ε = 0.1 | 80.1% | 1.35 | 235 ± 6 | 147 |
| UCB c = 2 | 85.6% | 1.47 | 148 ± 1.5 | 116 |

- **Greedy locks in early.** Its best-arm share is flat at about 35% from roughly step 150 on:
  whichever arm looked best after a few noisy samples is kept, and its regret grows linearly
  (269 → 530 from step 500 to 1,000).
- **ε = 0.1 learns fastest at first but plateaus**, below its 91% ceiling at 80% after 1,000
  steps; its regret keeps growing linearly (+88 in the second 500 steps) because it explores
  uniformly forever.
- **ε = 0.01 is still improving at step 1,000** (60% and rising): small ε is better in the long
  run but slow; which ε is "best" depends on the horizon.
- **UCB has the lowest regret and it is sub-linear**: 116 → 148 from step 500 to 1,000
  (×1.27 for ×2 time), versus ×1.6–2.0 for the others.
- **Parameter study (300 runs, average reward over 1,000 steps):** both methods show an
  inverted U. Best ε ≈ 1/16 (1.30); ε = 0.5 is worse than greedy (0.75 vs 1.02). Best c ≈ 0.5–1
  (1.44); the textbook c = 2 is not optimal for this horizon (1.35), and c = 4 drops to 1.13.
  Too much exploration is as harmful as none.

Negative / inconclusive: the ranking ε-greedy vs UCB depends on c and the horizon (UCB c = 4 is
worse than ε = 1/16). The parameter study uses different seeds and fewer runs than the main
curves, so its values differ slightly from the table (e.g. UCB c = 2: 1.35 averaged over all
steps vs 1.47 over the last 100 — different quantities).

## 7. Comparison

| | greedy | ε-greedy | UCB1 |
|---|---|---|---|
| Exploration | none | uniform, constant | directed by uncertainty, decays |
| Knob | — | ε | c |
| Regret | linear (can lock in) | linear (explores forever) | O(log T) |
| Needs counts per action | no | no | **yes**: impossible when actions can't be enumerated |

## 8. Relevance to LLM reinforcement learning

- **A single LLM answer scored by an outcome reward is a (contextual) bandit**: the prompt is the
  context, the whole completion is the "arm", the reward arrives once. RLVR-style training with
  GRPO treats it exactly this way; there are no state transitions beyond appending tokens.
- **The arm set is astronomically large**, so UCB's per-arm counts are impossible. LLM RL explores
  by *sampling* (temperature, several completions per prompt: GRPO's group), which is closer to a
  soft, stochastic version of ε-greedy than to UCB.
- **Greedy lock-in has an LLM analogue**: a policy that only reinforces what it already prefers
  loses diversity (entropy collapse) and stops discovering better answers.
- **Average reward ≠ what was achievable.** The reward curve of greedy looks "converged" at 1.0
  while 64% of runs use a wrong arm; regret needs the true optimum, which is only known in
  simulation. Same lesson as the plan's rule: rising training reward is not evidence of capability.
- **For RAG**, the arms of interest are behaviours (answer / abstain / flag conflict) and the
  context decides which is right: a contextual bandit. P1-D builds that toy problem.

## 9. Limitations

Stationary Gaussian rewards with known unit noise, k = 10, one horizon (1,000 steps), no
context, no non-stationarity, no Thompson sampling or gradient bandits. Regret uses the true
arm means, which only a simulator provides. Numbers are illustrative, not general.
