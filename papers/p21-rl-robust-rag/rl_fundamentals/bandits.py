"""P1-A: multi-armed bandits.

A k-armed bandit is the smallest RL problem: one state, k actions, a noisy reward per action,
and no consequences beyond the reward. The agent must learn which arm is best while it is
collecting reward, which forces the exploration / exploitation trade-off.

Notation (Sutton & Barto, ch. 2):
    q*(a)   true mean reward of arm a (unknown to the agent)
    Q_t(a)  agent's estimate after t pulls; N_t(a) pulls of arm a so far
    regret  sum over steps of q*(a*) - q*(A_t), the expected reward lost to not knowing a*
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np


# --------------------------------------------------------------------------- #
# Environment
# --------------------------------------------------------------------------- #


class GaussianBandit:
    """Arm ``a`` pays a reward drawn from N(q*(a), sigma^2)."""

    def __init__(self, means, sigma: float = 1.0, rng: np.random.Generator | None = None):
        self.means = np.asarray(means, dtype=float)
        if self.means.ndim != 1 or self.means.size < 2:
            raise ValueError("need a 1-D array of at least two arm means")
        self.sigma = float(sigma)
        self.rng = rng if rng is not None else np.random.default_rng()

    @classmethod
    def testbed(
        cls, k: int = 10, rng: np.random.Generator | None = None, mean_offset: float = 0.0
    ) -> "GaussianBandit":
        """The 10-armed testbed of Sutton & Barto: q*(a) ~ N(0, 1) + mean_offset, unit noise.
        (mean_offset = 4 is their fig. 2.5 setting for showing why baselines matter.)"""
        rng = rng if rng is not None else np.random.default_rng()
        return cls(rng.normal(0.0, 1.0, size=k) + mean_offset, sigma=1.0, rng=rng)

    @property
    def k(self) -> int:
        return self.means.size

    @property
    def optimal_arm(self) -> int:
        return int(np.argmax(self.means))

    @property
    def optimal_mean(self) -> float:
        return float(self.means.max())

    def pull(self, arm: int) -> float:
        return float(self.rng.normal(self.means[arm], self.sigma))


# --------------------------------------------------------------------------- #
# Agents
# --------------------------------------------------------------------------- #


def argmax_random_tie(values: np.ndarray, rng: np.random.Generator) -> int:
    """Argmax that breaks ties uniformly at random (np.argmax always picks the first)."""
    best = np.flatnonzero(values == values.max())
    return int(rng.choice(best))


class SampleAverageAgent:
    """Keeps Q(a) = mean of the rewards seen from arm a, updated incrementally.

    Incremental mean:  Q_{n+1} = Q_n + (R_n - Q_n) / n
    i.e. new estimate = old estimate + step size * (target - old estimate).
    The same "move toward a target" form reappears in TD learning and Q-learning (P1-B).
    """

    name = "sample-average"

    def __init__(self, k: int, rng: np.random.Generator | None = None, initial_value: float = 0.0):
        self.k = k
        self.rng = rng if rng is not None else np.random.default_rng()
        self.q = np.full(k, float(initial_value))
        self.n = np.zeros(k, dtype=int)
        self.t = 0  # total pulls so far
        self.last_explored = False

    def select(self) -> int:  # pragma: no cover - abstract
        raise NotImplementedError

    def update(self, arm: int, reward: float) -> None:
        self.t += 1
        self.n[arm] += 1
        self.q[arm] += (reward - self.q[arm]) / self.n[arm]


class EpsilonGreedy(SampleAverageAgent):
    """With probability epsilon pick a uniformly random arm, otherwise the best estimate.

    epsilon = 0 is the pure greedy agent. The random arm may also be the greedy one, so the
    greedy arm is chosen with probability 1 - epsilon + epsilon / k.
    """

    def __init__(self, k: int, epsilon: float, rng=None, initial_value: float = 0.0):
        super().__init__(k, rng, initial_value)
        if not 0.0 <= epsilon <= 1.0:
            raise ValueError("epsilon must be in [0, 1]")
        self.epsilon = float(epsilon)
        self.name = "greedy" if epsilon == 0 else f"ε-greedy ε={epsilon:g}"

    def select(self) -> int:
        self.last_explored = self.rng.random() < self.epsilon
        if self.last_explored:
            return int(self.rng.integers(self.k))
        return argmax_random_tie(self.q, self.rng)


class UCB1(SampleAverageAgent):
    """Upper confidence bound: pick argmax_a  Q(a) + c * sqrt(ln t / N(a)).

    The bonus is large for arms tried rarely and shrinks as N(a) grows, so exploration is
    directed at arms whose estimate is still uncertain instead of being spread uniformly.
    Each arm is pulled once first (its bonus is infinite while N(a) = 0).
    """

    def __init__(self, k: int, c: float = 2.0, rng=None):
        super().__init__(k, rng)
        self.c = float(c)
        self.name = f"UCB c={c:g}"

    def bonus(self) -> np.ndarray:
        with np.errstate(divide="ignore", invalid="ignore"):  # N(a)=0 is masked below
            b = self.c * np.sqrt(np.log(max(self.t, 1)) / self.n)
        return np.where(self.n == 0, np.inf, b)

    def select(self) -> int:
        untried = np.flatnonzero(self.n == 0)
        self.last_explored = untried.size > 0
        if untried.size:
            return int(untried[0])
        scores = self.q + self.bonus()
        choice = argmax_random_tie(scores, self.rng)
        # "Explored" = the bonus overrode the current best estimate.
        self.last_explored = bool(self.q[choice] < self.q.max())
        return choice


# --------------------------------------------------------------------------- #
# Running
# --------------------------------------------------------------------------- #


@dataclass
class RunResult:
    rewards: np.ndarray  # (steps,) observed rewards
    actions: np.ndarray  # (steps,) chosen arms
    optimal: np.ndarray  # (steps,) bool: chosen arm was the best arm
    regret: np.ndarray  # (steps,) expected regret per step: q*(a*) - q*(A_t)


def run(agent: SampleAverageAgent, bandit: GaussianBandit, steps: int) -> RunResult:
    rewards = np.empty(steps)
    actions = np.empty(steps, dtype=int)
    for t in range(steps):
        a = agent.select()
        r = bandit.pull(a)
        agent.update(a, r)
        rewards[t], actions[t] = r, a
    return RunResult(
        rewards=rewards,
        actions=actions,
        optimal=actions == bandit.optimal_arm,
        regret=bandit.optimal_mean - bandit.means[actions],
    )


AgentFactory = Callable[[int, np.random.Generator], SampleAverageAgent]


def run_many(
    make_agent: AgentFactory, *, n_runs: int, steps: int, k: int = 10, seed: int = 0,
    mean_offset: float = 0.0,
) -> dict[str, np.ndarray]:
    """Average over independent testbeds. Run i uses the same bandit for every agent factory
    given the same seed, so agents are compared on identical problems (common random numbers
    for the arm means; reward noise still depends on which arms each agent pulls)."""
    reward = np.zeros((n_runs, steps))
    optimal = np.zeros((n_runs, steps))
    regret = np.zeros((n_runs, steps))
    for i, ss in enumerate(np.random.SeedSequence(seed).spawn(n_runs)):
        bandit_ss, agent_ss = ss.spawn(2)
        bandit = GaussianBandit.testbed(k, rng=np.random.default_rng(bandit_ss), mean_offset=mean_offset)
        agent = make_agent(k, np.random.default_rng(agent_ss))
        res = run(agent, bandit, steps)
        reward[i], optimal[i], regret[i] = res.rewards, res.optimal, res.regret
    cum_regret = regret.cumsum(axis=1)
    return {
        "avg_reward": reward.mean(axis=0),
        "pct_optimal": optimal.mean(axis=0),
        "cum_regret": cum_regret.mean(axis=0),
        "cum_regret_se": cum_regret.std(axis=0, ddof=1) / np.sqrt(n_runs),
        "final_cum_regret_per_run": cum_regret[:, -1],
    }


def trace(agent: SampleAverageAgent, bandit: GaussianBandit, steps: int) -> list[dict]:
    """Step-by-step record for worked examples: what the agent knew, chose, and learned."""
    rows = []
    for t in range(1, steps + 1):
        q_before = agent.q.copy()
        bonus = agent.bonus().copy() if isinstance(agent, UCB1) else None
        a = agent.select()
        r = bandit.pull(a)
        agent.update(a, r)
        rows.append(
            {
                "t": t,
                "Q_before": q_before,
                "bonus": bonus,
                "explored": agent.last_explored,
                "action": a,
                "reward": r,
                "Q_after": agent.q.copy(),
                "N_after": agent.n.copy(),
            }
        )
    return rows
