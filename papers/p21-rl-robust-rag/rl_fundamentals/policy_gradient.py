"""P1-C: policy gradients — REINFORCE, baselines, advantage estimation, GAE.

Value-based methods (P1-B) learn Q and act greedily on it. Policy-based methods parameterise the
policy directly, here a tabular softmax  pi_theta(a|s) = exp(theta[s,a]) / sum_b exp(theta[s,b]),
and climb the gradient of the expected return

    J(theta) = V^{pi_theta}(s_0) = E[ sum_t gamma^t r_{t+1} ].

Chain of quantities (all exact here, because the MDPs are small):

    policy pi(a|s)  --rollout-->  rewards r_t  --discounted sum-->  return G_t
    value  V(s) = E[G_t | s_t = s]          Q(s,a) = E[G_t | s_t = s, a_t = a]
    advantage A(s,a) = Q(s,a) - V(s)        ("how much better than this policy's average")
    gradient  dJ/dtheta = sum_s d(s) sum_a pi(a|s) A(s,a) grad log pi(a|s)     (policy gradient theorem)

where d(s) = sum_t gamma^t P(s_t = s) is the discounted visitation of s from the start state.
For the tabular softmax, grad_{theta[s,:]} log pi(a|s) = onehot(a) - pi(.|s), so
    dJ/dtheta[s,a] = d(s) * pi(a|s) * A(s,a).

Sample-based estimators replace A by something computable from one episode:
    REINFORCE      G_t                  (unbiased, high variance)
    + baseline     G_t - b(s_t)         (unbiased for any b that does not depend on a_t)
    TD advantage   delta_t = r_t + gamma V(s_{t+1}) - V(s_t)        (unbiased only if V = V^pi)
    GAE(lambda)    sum_l (gamma lambda)^l delta_{t+l}               (lambda=0 -> delta_t, lambda=1 -> G_t - V(s_t))
Each term is weighted by gamma^t so the estimator matches the discounted objective J exactly.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .bandits import SampleAverageAgent
from .mdp import TabularMDP, evaluate_policy_exact, policy_matrices, q_from_v

# --------------------------------------------------------------------------- #
# Softmax policy
# --------------------------------------------------------------------------- #


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    z = x - x.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def grad_log_softmax(probs_s: np.ndarray, a: int) -> np.ndarray:
    """grad of log pi(a|s) w.r.t. theta[s, :]  =  onehot(a) - pi(.|s)."""
    g = -probs_s.copy()
    g[a] += 1.0
    return g


# --------------------------------------------------------------------------- #
# Exact quantities (validation)
# --------------------------------------------------------------------------- #


@dataclass
class ExactQuantities:
    pi: np.ndarray  # (S, A)
    V: np.ndarray  # (S,)
    Q: np.ndarray  # (S, A)
    A: np.ndarray  # (S, A) advantage
    d: np.ndarray  # (S,) discounted visitation from the start state
    J: float  # V(start)
    grad: np.ndarray  # (S, A) exact dJ/dtheta


def exact_quantities(mdp: TabularMDP, theta: np.ndarray) -> ExactQuantities:
    pi = softmax(theta, axis=1)
    V = evaluate_policy_exact(mdp, pi)
    Q = q_from_v(mdp, V)
    A = Q - V[:, None]
    P_pi, _ = policy_matrices(mdp, pi)
    start = np.zeros(mdp.n_states)
    start[mdp.start] = 1.0
    # d^T = e_start^T (I - gamma P_pi)^{-1}   <=>   (I - gamma P_pi)^T d = e_start
    d = np.linalg.solve((np.eye(mdp.n_states) - mdp.gamma * P_pi).T, start)
    grad = d[:, None] * pi * A
    return ExactQuantities(pi=pi, V=V, Q=Q, A=A, d=d, J=float(V[mdp.start]), grad=grad)


def objective(mdp: TabularMDP, theta: np.ndarray) -> float:
    return float(evaluate_policy_exact(mdp, softmax(theta, axis=1))[mdp.start])


def finite_difference_gradient(mdp: TabularMDP, theta: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Central differences of the exact objective: an independent check of the PG theorem."""
    g = np.zeros_like(theta)
    for idx in np.ndindex(theta.shape):
        tp, tm = theta.copy(), theta.copy()
        tp[idx] += eps
        tm[idx] -= eps
        g[idx] = (objective(mdp, tp) - objective(mdp, tm)) / (2 * eps)
    return g


# --------------------------------------------------------------------------- #
# Episodes and advantage estimators
# --------------------------------------------------------------------------- #


@dataclass
class Episode:
    states: np.ndarray  # s_0 .. s_{T-1}
    actions: np.ndarray  # a_0 .. a_{T-1}
    rewards: np.ndarray  # r_1 .. r_T
    next_states: np.ndarray  # s_1 .. s_T
    terminated: bool  # reached a terminal state (else cut at max_steps)

    def __len__(self) -> int:
        return len(self.actions)


class Sampler:
    """Fast transition sampling for rollouts (inverse-CDF on precomputed cumulative P)."""

    def __init__(self, mdp: TabularMDP):
        self.mdp = mdp
        self.cdf = np.cumsum(mdp.P, axis=2)
        self.cdf[..., -1] = 1.0

    def step(self, s: int, a: int, u: float) -> tuple[int, float]:
        s2 = int(np.searchsorted(self.cdf[s, a], u, side="right"))
        mdp = self.mdp
        r = mdp.arrival_reward[s2] if mdp.arrival_reward is not None else mdp.R[s, a]
        return s2, float(r)


def rollout(
    mdp: TabularMDP, pi: np.ndarray, rng: np.random.Generator, max_steps: int = 200,
    sampler: Sampler | None = None,
) -> Episode:
    sampler = sampler or Sampler(mdp)
    cpi = np.cumsum(pi, axis=1)
    cpi[:, -1] = 1.0
    S, Aa, Rr, S2 = [], [], [], []
    s, done = mdp.start, False
    for _ in range(max_steps):
        u1, u2 = rng.random(2)
        a = int(np.searchsorted(cpi[s], u1, side="right"))
        s2, r = sampler.step(s, a, u2)
        S.append(s), Aa.append(a), Rr.append(r), S2.append(s2)
        s = s2
        if mdp.terminal[s]:
            done = True
            break
    return Episode(np.array(S), np.array(Aa), np.array(Rr, float), np.array(S2), done)


def discounted_returns(rewards: np.ndarray, gamma: float, bootstrap: float = 0.0) -> np.ndarray:
    """G_t = r_{t+1} + gamma G_{t+1}, computed backwards."""
    G = np.empty(len(rewards))
    running = bootstrap
    for t in range(len(rewards) - 1, -1, -1):
        running = rewards[t] + gamma * running
        G[t] = running
    return G


def td_errors(ep: Episode, V: np.ndarray, gamma: float, terminal: np.ndarray) -> np.ndarray:
    """delta_t = r_{t+1} + gamma V(s_{t+1}) - V(s_t), with V(terminal) = 0."""
    v_next = np.where(terminal[ep.next_states], 0.0, V[ep.next_states])
    return ep.rewards + gamma * v_next - V[ep.states]


def gae(deltas: np.ndarray, gamma: float, lam: float) -> np.ndarray:
    """A_t = delta_t + gamma*lambda*A_{t+1}  (= sum_l (gamma lambda)^l delta_{t+l})."""
    A = np.empty(len(deltas))
    running = 0.0
    for t in range(len(deltas) - 1, -1, -1):
        running = deltas[t] + gamma * lam * running
        A[t] = running
    return A


def advantage_weights(
    ep: Episode, mdp: TabularMDP, kind: str, *, V: np.ndarray | None = None, lam: float = 1.0,
    b: float = 0.0,
) -> np.ndarray:
    """Per-step weight psi_t multiplying grad log pi(a_t|s_t).

    kind: "return" (G_t), "const" (G_t - b), "value" (G_t - V(s_t)), "gae" (GAE(lambda) with V).
    Truncated episodes bootstrap the return with V(s_T) when V is given.
    """
    boot = 0.0
    if not ep.terminated and V is not None:
        boot = float(V[ep.next_states[-1]])
    if kind == "return":
        return discounted_returns(ep.rewards, mdp.gamma, boot)
    if kind == "const":
        return discounted_returns(ep.rewards, mdp.gamma, boot) - b
    if kind == "value":
        return discounted_returns(ep.rewards, mdp.gamma, boot) - V[ep.states]
    if kind == "gae":
        return gae(td_errors(ep, V, mdp.gamma, mdp.terminal), mdp.gamma, lam)
    raise ValueError(f"unknown advantage kind {kind!r}")


def episode_gradient(ep: Episode, pi: np.ndarray, weights: np.ndarray, gamma: float) -> np.ndarray:
    """g = sum_t gamma^t psi_t grad log pi(a_t|s_t)  (an unbiased estimate of dJ/dtheta when
    E[psi_t | s_t, a_t] equals Q or A up to a term not depending on a_t)."""
    g = np.zeros_like(pi)
    disc = 1.0
    for t in range(len(ep)):
        s, a = ep.states[t], ep.actions[t]
        g[s] += disc * weights[t] * grad_log_softmax(pi[s], a)
        disc *= gamma
    return g


# --------------------------------------------------------------------------- #
# Learners
# --------------------------------------------------------------------------- #


class GradientBandit(SampleAverageAgent):
    """REINFORCE on a bandit (Sutton & Barto 2.8): preferences H, pi = softmax(H),
    H += alpha (R - baseline) (onehot(A) - pi). Baseline = running mean reward, or 0."""

    def __init__(self, k: int, alpha: float, baseline: bool = True, rng=None):
        super().__init__(k, rng)
        self.alpha, self.use_baseline = float(alpha), baseline
        self.h = np.zeros(k)
        self.avg_reward = 0.0
        self.name = f"gradient bandit α={alpha:g}" + ("" if baseline else ", no baseline")

    @property
    def pi(self) -> np.ndarray:
        return softmax(self.h)

    def select(self) -> int:
        self.last_explored = False
        return int(self.rng.choice(self.k, p=self.pi))

    def update(self, arm: int, reward: float) -> None:
        super().update(arm, reward)  # keeps Q / N statistics for comparison
        pi = self.pi
        b = self.avg_reward if self.use_baseline else 0.0
        self.h += self.alpha * (reward - b) * grad_log_softmax(pi, arm)
        self.avg_reward += (reward - self.avg_reward) / self.t


@dataclass
class PGResult:
    theta: np.ndarray
    env_steps: list[int] = field(default_factory=list)  # cumulative env steps at each checkpoint
    episodes: list[int] = field(default_factory=list)
    J: list[float] = field(default_factory=list)  # exact value of the current stochastic policy
    J_greedy: list[float] = field(default_factory=list)  # exact value of argmax-theta policy
    grad_norm: list[float] = field(default_factory=list)
    entropy: list[float] = field(default_factory=list)  # mean policy entropy over non-terminal states (nats)


def policy_entropy(pi: np.ndarray, live: np.ndarray) -> float:
    p = np.clip(pi[live], 1e-12, 1.0)
    return float(-(p * np.log(p)).sum(axis=1).mean())


def policy_gradient_learning(
    mdp: TabularMDP,
    *,
    episodes: int,
    method: str = "reinforce",  # reinforce | baseline | actor_critic
    alpha: float = 0.1,
    alpha_v: float = 0.1,
    lam: float = 0.9,
    max_steps: int = 200,
    rng: np.random.Generator | None = None,
    eval_every: int = 50,
) -> PGResult:
    """Tabular softmax policy trained one episode at a time.

    reinforce:    psi_t = G_t
    baseline:     psi_t = G_t - V(s_t), V learned by Monte Carlo (V += alpha_v (G_t - V))
    actor_critic: psi_t = GAE(lambda) with V learned towards the lambda-return (A_t + V(s_t))
    """
    from .mdp import deterministic_policy  # local: avoid widening the module's public imports

    rng = rng if rng is not None else np.random.default_rng()
    theta = np.zeros((mdp.n_states, mdp.n_actions))
    V = np.zeros(mdp.n_states)
    sampler = Sampler(mdp)
    res = PGResult(theta=theta)
    steps = 0

    def checkpoint(ep_idx: int, gnorm: float) -> None:
        pi = softmax(theta, axis=1)
        res.episodes.append(ep_idx)
        res.env_steps.append(steps)
        res.J.append(float(evaluate_policy_exact(mdp, pi)[mdp.start]))
        greedy = deterministic_policy(theta.argmax(axis=1), mdp.n_actions)
        res.J_greedy.append(float(evaluate_policy_exact(mdp, greedy)[mdp.start]))
        res.grad_norm.append(gnorm)
        res.entropy.append(policy_entropy(pi, ~mdp.terminal))

    checkpoint(0, 0.0)
    for ep_idx in range(1, episodes + 1):
        pi = softmax(theta, axis=1)
        ep = rollout(mdp, pi, rng, max_steps, sampler)
        steps += len(ep)
        if method == "reinforce":
            w = advantage_weights(ep, mdp, "return")
        elif method == "baseline":
            G = advantage_weights(ep, mdp, "return")
            w = G - V[ep.states]
            for s, g in zip(ep.states, G):  # every-visit MC value update
                V[s] += alpha_v * (g - V[s])
        elif method == "actor_critic":
            w = advantage_weights(ep, mdp, "gae", V=V, lam=lam)
            targets = w + V[ep.states]  # lambda-returns
            for s, tgt in zip(ep.states, targets):
                V[s] += alpha_v * (tgt - V[s])
        else:
            raise ValueError(method)
        g = episode_gradient(ep, pi, w, mdp.gamma)
        theta += alpha * g
        if ep_idx % eval_every == 0:
            checkpoint(ep_idx, float(np.linalg.norm(g)))
    return res
