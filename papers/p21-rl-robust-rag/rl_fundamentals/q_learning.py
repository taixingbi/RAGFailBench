"""P1-B: tabular Q-learning, i.e. control without a model.

Value iteration (mdp.py) needs P and R. Q-learning only samples transitions (s, a, r, s') and
moves its estimate toward a one-sample Bellman optimality target:

    Q(s,a) <- Q(s,a) + alpha * [ r + gamma * max_a' Q(s',a') - Q(s,a) ]      (max term = 0 if s' terminal)
                               \\_____________ TD target ____________/
                       \\__________________ TD error delta __________________/

It is off-policy: it acts with an epsilon-greedy behaviour policy (to keep exploring) but the
target uses max, i.e. the greedy policy, so Q converges to Q* (given every (s,a) is visited
infinitely often and step sizes decay suitably; with constant alpha it hovers near Q*).

With one state and gamma = 0 the target is just r, and the update is the bandit
estimate of P1-A with a constant step size: bandits are one-state MDPs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .bandits import argmax_random_tie
from .mdp import TabularMDP, deterministic_policy, evaluate_policy_exact, greedy_actions


@dataclass
class QLearningResult:
    Q: np.ndarray
    episode_returns: list[float] = field(default_factory=list)  # discounted return, behaviour policy
    episode_lengths: list[int] = field(default_factory=list)
    checkpoints: list[int] = field(default_factory=list)  # episode index of each evaluation
    greedy_start_value: list[float] = field(default_factory=list)  # V^{greedy(Q)}(start), exact
    q_error: list[float] = field(default_factory=list)  # max |Q - Q*| over non-terminal states


def epsilon_greedy_action(Q_row: np.ndarray, epsilon: float, rng: np.random.Generator) -> int:
    if rng.random() < epsilon:
        return int(rng.integers(Q_row.size))
    return argmax_random_tie(Q_row, rng)


def q_update(Q: np.ndarray, s: int, a: int, r: float, s2: int, done: bool, alpha: float, gamma: float) -> float:
    """Apply one Q-learning update in place; return the TD error."""
    target = r + (0.0 if done else gamma * Q[s2].max())
    delta = target - Q[s, a]
    Q[s, a] += alpha * delta
    return float(delta)


def q_learning(
    mdp: TabularMDP,
    *,
    episodes: int,
    alpha: float = 0.1,
    epsilon: float = 0.1,
    max_steps: int = 200,
    rng: np.random.Generator | None = None,
    Q_star: np.ndarray | None = None,
    eval_every: int = 0,
) -> QLearningResult:
    """Run episodes from ``mdp.start``; optionally record exact greedy-policy value and Q error.

    The learner never reads mdp.P or mdp.R except through ``mdp.step`` (a simulator). The
    evaluation at checkpoints uses the model, but only to *measure* progress.
    """
    rng = rng if rng is not None else np.random.default_rng()
    Q = np.zeros((mdp.n_states, mdp.n_actions))
    res = QLearningResult(Q=Q)
    live = ~mdp.terminal
    for ep in range(1, episodes + 1):
        s, G, discount = mdp.start, 0.0, 1.0
        for t in range(1, max_steps + 1):
            a = epsilon_greedy_action(Q[s], epsilon, rng)
            s2, r = mdp.step(s, a, rng)
            done = bool(mdp.terminal[s2])
            q_update(Q, s, a, r, s2, done, alpha, mdp.gamma)
            G += discount * r
            discount *= mdp.gamma
            s = s2
            if done:
                break
        res.episode_returns.append(G)
        res.episode_lengths.append(t)
        if eval_every and (ep % eval_every == 0 or ep == 1):
            pi = deterministic_policy(greedy_actions(Q), mdp.n_actions)
            res.checkpoints.append(ep)
            res.greedy_start_value.append(float(evaluate_policy_exact(mdp, pi)[mdp.start]))
            if Q_star is not None:
                res.q_error.append(float(np.max(np.abs(Q - Q_star)[live])))
    return res
