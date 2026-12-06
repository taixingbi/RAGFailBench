"""P1-B tests: Q-learning update rule, convergence, and the bandit special case."""

import numpy as np
import pytest

from rl_fundamentals.mdp import TabularMDP, chain, gridworld, value_iteration
from rl_fundamentals.q_learning import epsilon_greedy_action, q_learning, q_update

GRID = ["...G", ".#.X", "S..."]


def test_q_update_hand_computed():
    Q = np.zeros((2, 2))
    Q[1] = [0.5, 2.0]
    delta = q_update(Q, s=0, a=1, r=1.0, s2=1, done=False, alpha=0.5, gamma=0.9)
    # target = 1 + 0.9 * 2.0 = 2.8 ; delta = 2.8 - 0 ; Q = 0 + 0.5 * 2.8
    assert delta == pytest.approx(2.8)
    assert Q[0, 1] == pytest.approx(1.4)


def test_q_update_ignores_next_state_when_terminal():
    Q = np.zeros((2, 2))
    Q[1] = [10.0, 10.0]
    q_update(Q, 0, 0, r=1.0, s2=1, done=True, alpha=1.0, gamma=0.9)
    assert Q[0, 0] == 1.0


def test_one_state_gamma_zero_reduces_to_bandit():
    """Bandit = one-state MDP with gamma = 0: Q-learning's update becomes Q += alpha (r - Q)."""
    Q = np.zeros((1, 3))
    rewards = [1.0, 0.0, 2.0, 1.0]
    for r in rewards:
        q_update(Q, 0, 2, r, s2=0, done=False, alpha=0.5, gamma=0.0)
    expected = 0.0
    for r in rewards:
        expected += 0.5 * (r - expected)
    assert Q[0, 2] == pytest.approx(expected)


def test_epsilon_greedy_action_respects_epsilon():
    rng = np.random.default_rng(0)
    row = np.array([0.0, 1.0, 0.0])
    assert all(epsilon_greedy_action(row, 0.0, rng) == 1 for _ in range(50))


def test_q_learning_solves_chain_exactly():
    mdp = chain(n=5, gamma=0.9)
    vi = value_iteration(mdp)
    res = q_learning(
        mdp, episodes=400, alpha=0.5, epsilon=0.3, rng=np.random.default_rng(0), Q_star=vi.Q,
        eval_every=50,
    )
    live = ~mdp.terminal
    assert np.array_equal(res.Q.argmax(axis=1)[live], vi.actions[live])
    assert np.max(np.abs(res.Q - vi.Q)[live]) < 1e-3  # deterministic env: exact in the limit


def test_q_learning_finds_optimal_policy_on_slippery_grid():
    mdp, _ = gridworld(GRID, slip=0.2)
    vi = value_iteration(mdp)
    res = q_learning(
        mdp, episodes=3000, alpha=0.1, epsilon=0.2, rng=np.random.default_rng(1),
        Q_star=vi.Q, eval_every=500,
    )
    # The greedy policy's true value from the start should be (near) optimal.
    assert res.greedy_start_value[-1] == pytest.approx(vi.V[mdp.start], abs=0.02)
    assert res.q_error[-1] < res.q_error[0]


def test_q_learning_is_reproducible():
    mdp, _ = gridworld(GRID, slip=0.2)
    a = q_learning(mdp, episodes=50, rng=np.random.default_rng(3)).Q
    b = q_learning(mdp, episodes=50, rng=np.random.default_rng(3)).Q
    assert np.array_equal(a, b)


def test_learner_uses_only_sampled_transitions():
    """Q-learning must work through ``step`` alone: corrupting R after building the simulator's
    arrival rewards does not change what it learns (it never reads R)."""
    mdp, _ = gridworld(GRID, slip=0.2)
    a = q_learning(mdp, episodes=100, rng=np.random.default_rng(7)).Q
    mdp.R = np.full_like(mdp.R, 123.0)
    b = q_learning(mdp, episodes=100, rng=np.random.default_rng(7)).Q
    assert np.array_equal(a, b)
