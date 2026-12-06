"""P1-C tests: softmax policy, policy gradient theorem, estimators (REINFORCE, baselines,
TD advantage, GAE), unbiasedness and variance, and the learners."""

import numpy as np
import pytest

from rl_fundamentals.bandits import run_many
from rl_fundamentals.mdp import chain, gridworld, value_iteration
from rl_fundamentals.policy_gradient import (
    Episode,
    GradientBandit,
    Sampler,
    advantage_weights,
    discounted_returns,
    episode_gradient,
    exact_quantities,
    finite_difference_gradient,
    gae,
    grad_log_softmax,
    policy_entropy,
    policy_gradient_learning,
    rollout,
    softmax,
    td_errors,
)

GRID = ["...G", ".#.X", "S..."]


def _grid():
    return gridworld(GRID, slip=0.2)[0]


# --- softmax policy ------------------------------------------------------------


def test_softmax_normalised_and_shift_invariant():
    x = np.array([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]])
    p = softmax(x, axis=1)
    assert np.allclose(p.sum(axis=1), 1.0)
    assert np.allclose(softmax(x + 100.0, axis=1), p)
    assert np.allclose(p[1], 1 / 3)


def test_grad_log_softmax_matches_numerical_derivative():
    theta = np.array([0.3, -1.2, 0.8, 0.0])
    a, eps = 2, 1e-6
    num = np.zeros_like(theta)
    for i in range(theta.size):
        tp, tm = theta.copy(), theta.copy()
        tp[i] += eps
        tm[i] -= eps
        num[i] = (np.log(softmax(tp)[a]) - np.log(softmax(tm)[a])) / (2 * eps)
    assert np.allclose(grad_log_softmax(softmax(theta), a), num, atol=1e-8)


def test_score_function_has_zero_mean():
    """sum_a pi(a) grad log pi(a) = 0: why any action-independent baseline adds no bias."""
    pi = softmax(np.array([0.5, -0.3, 1.1]))
    total = sum(pi[a] * grad_log_softmax(pi, a) for a in range(3))
    assert np.allclose(total, 0.0, atol=1e-15)


# --- exact policy gradient -----------------------------------------------------


@pytest.mark.parametrize("which", ["chain", "grid"])
def test_policy_gradient_theorem_matches_finite_differences(which):
    mdp = chain(4, 0.9) if which == "chain" else _grid()
    theta = np.random.default_rng(0).normal(0, 0.7, (mdp.n_states, mdp.n_actions))
    ex = exact_quantities(mdp, theta)
    assert np.allclose(ex.grad, finite_difference_gradient(mdp, theta), atol=1e-7)


def test_exact_quantities_are_consistent():
    mdp = _grid()
    ex = exact_quantities(mdp, np.zeros((mdp.n_states, 4)))
    assert np.allclose((ex.pi * ex.A).sum(axis=1), 0.0, atol=1e-12)  # E_pi[A] = 0
    assert np.all(ex.d >= -1e-12) and ex.d[mdp.start] >= 1.0
    assert ex.J == pytest.approx(ex.V[mdp.start])


def test_gradient_vanishes_at_near_deterministic_optimal_policy():
    mdp = _grid()
    vi = value_iteration(mdp)
    theta = np.zeros((mdp.n_states, 4))
    theta[np.arange(mdp.n_states), vi.actions] = 30.0
    ex = exact_quantities(mdp, theta)
    live = ~mdp.terminal
    assert ex.J == pytest.approx(vi.V[mdp.start], abs=1e-6)
    assert np.abs(ex.grad).max() < 1e-6
    # Non-optimal actions have non-positive advantage under the optimal policy
    assert np.all(ex.A[live] <= 1e-9)


# --- returns, TD errors, GAE ---------------------------------------------------


def test_discounted_returns_hand_computed():
    G = discounted_returns(np.array([0.0, 0.0, 1.0]), 0.9)
    assert np.allclose(G, [0.81, 0.9, 1.0])
    assert np.allclose(discounted_returns(np.array([1.0]), 0.5, bootstrap=2.0), [2.0])


def _episode_on_chain(seed=0):
    mdp = chain(5, 0.9)
    pi = np.tile([0.3, 0.7], (5, 1))
    return mdp, pi, rollout(mdp, pi, np.random.default_rng(seed))


def test_gae_limits():
    mdp, pi, ep = _episode_on_chain()
    V = exact_quantities(mdp, np.log(pi)).V
    delta = td_errors(ep, V, mdp.gamma, mdp.terminal)
    assert ep.terminated
    assert np.allclose(gae(delta, mdp.gamma, 0.0), delta)  # lambda = 0: TD error
    G = discounted_returns(ep.rewards, mdp.gamma)
    assert np.allclose(gae(delta, mdp.gamma, 1.0), G - V[ep.states])  # lambda = 1: MC advantage


def test_gae_recursion_hand_computed():
    deltas = np.array([1.0, 2.0, 3.0])
    # A_2 = 3, A_1 = 2 + 0.5*3 = 3.5, A_0 = 1 + 0.5*3.5 = 2.75   (gamma*lambda = 0.5)
    assert np.allclose(gae(deltas, gamma=1.0, lam=0.5), [2.75, 3.5, 3.0])


def test_truncated_episode_bootstraps_with_value():
    mdp = chain(4, 0.9)
    ep = Episode(np.array([0]), np.array([1]), np.array([0.0]), np.array([1]), terminated=False)
    V = np.array([0.0, 0.9, 1.0, 0.0])
    assert advantage_weights(ep, mdp, "return", V=V)[0] == pytest.approx(0.9 * 0.9)


def test_sampler_matches_transition_probabilities():
    mdp, info = gridworld(["...", "...", "..."], slip=0.2)
    sp = Sampler(mdp)
    rng = np.random.default_rng(0)
    s = info.index[(1, 1)]
    hits = np.bincount([sp.step(s, 0, rng.random())[0] for _ in range(20_000)], minlength=mdp.n_states)
    assert np.allclose(hits / 20_000, mdp.P[s, 0], atol=0.01)


# --- estimators: unbiasedness and variance ------------------------------------


def _estimates(mdp, ex, n, seed, **kinds):
    rng = np.random.default_rng(seed)
    sp = Sampler(mdp)
    out = {k: [] for k in kinds}
    for _ in range(n):
        ep = rollout(mdp, ex.pi, rng, 200, sp)
        for k, kw in kinds.items():
            out[k].append(episode_gradient(ep, ex.pi, advantage_weights(ep, mdp, **kw), mdp.gamma))
    return {k: np.array(v) for k, v in out.items()}


def test_estimators_unbiased_and_baselines_reduce_variance():
    mdp = _grid()
    theta = np.random.default_rng(1).normal(0, 0.5, (mdp.n_states, 4))
    ex = exact_quantities(mdp, theta)
    n = 6000
    est = _estimates(
        mdp, ex, n, seed=2,
        reinforce=dict(kind="return"),
        value=dict(kind="value", V=ex.V),
        td=dict(kind="gae", V=ex.V, lam=0.0),
    )
    var = {}
    for k, g in est.items():
        mean, se = g.mean(axis=0), g.std(axis=0, ddof=1) / np.sqrt(n)
        z = np.abs(mean - ex.grad) / np.maximum(se, 1e-12)
        assert z.max() < 4.5, k  # unbiased: every component within ~4 SE (44 components)
        var[k] = g.reshape(n, -1).var(axis=0).sum()
    assert var["td"] < var["value"] < var["reinforce"]


def test_wrong_critic_biases_td_advantage_but_not_monte_carlo():
    mdp = chain(5, 0.9)
    theta = np.zeros((5, 2))
    ex = exact_quantities(mdp, theta)
    V_wrong = np.zeros(5)  # "no critic"
    n = 4000
    est = _estimates(
        mdp, ex, n, seed=3,
        td=dict(kind="gae", V=V_wrong, lam=0.0),
        mc=dict(kind="gae", V=V_wrong, lam=1.0),
    )
    rel = lambda g: np.linalg.norm(g.mean(axis=0) - ex.grad) / np.linalg.norm(ex.grad)  # noqa: E731
    assert rel(est["td"]) > 0.5
    assert rel(est["mc"]) < 0.1


# --- learners -----------------------------------------------------------------


def test_gradient_bandit_update_hand_computed():
    agent = GradientBandit(3, alpha=0.1, baseline=True, rng=np.random.default_rng(0))
    agent.update(1, 2.0)  # first reward: baseline before update is 0
    # H += 0.1 * (2 - 0) * (onehot(1) - [1/3, 1/3, 1/3])
    assert np.allclose(agent.h, [-2 / 30, 4 / 30, -2 / 30])
    assert agent.avg_reward == pytest.approx(2.0)


def test_baseline_matters_when_rewards_are_shifted():
    """Sutton & Barto fig. 2.5: with q* ~ N(4, 1) the gradient bandit needs its baseline."""
    kw = dict(n_runs=150, steps=500, seed=5, mean_offset=4.0)
    with_b = run_many(lambda k, rng: GradientBandit(k, 0.1, True, rng=rng), **kw)
    without_b = run_many(lambda k, rng: GradientBandit(k, 0.1, False, rng=rng), **kw)
    assert with_b["pct_optimal"][-100:].mean() > without_b["pct_optimal"][-100:].mean() + 0.2


def test_actor_critic_learns_near_optimal_policy():
    mdp = _grid()
    v_star = value_iteration(mdp).V[mdp.start]
    res = policy_gradient_learning(
        mdp, episodes=1500, method="actor_critic", alpha=0.5, alpha_v=0.2,
        rng=np.random.default_rng(0), eval_every=100,
    )
    assert res.J[-1] == pytest.approx(v_star, abs=0.02)
    assert res.J_greedy[-1] == pytest.approx(v_star, abs=1e-6)
    assert res.entropy[-1] < res.entropy[0]


def test_reinforce_learns_chain_and_is_reproducible():
    mdp = chain(5, 0.9)
    a = policy_gradient_learning(mdp, episodes=300, method="reinforce", alpha=0.5, rng=np.random.default_rng(4))
    b = policy_gradient_learning(mdp, episodes=300, method="reinforce", alpha=0.5, rng=np.random.default_rng(4))
    assert np.array_equal(a.theta, b.theta)
    assert (a.theta.argmax(axis=1)[:4] == 1).all()  # go right everywhere


def test_policy_entropy_bounds():
    live = np.array([True, True])
    assert policy_entropy(np.full((2, 4), 0.25), live) == pytest.approx(np.log(4))
    assert policy_entropy(np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0]]), live) == pytest.approx(0.0, abs=1e-9)
