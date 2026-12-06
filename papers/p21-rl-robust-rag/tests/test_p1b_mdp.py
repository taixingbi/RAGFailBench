"""P1-B tests: MDP validity, Bellman equations, value iteration, policy iteration."""

import numpy as np
import pytest

from rl_fundamentals.mdp import (
    TabularMDP,
    chain,
    deterministic_policy,
    evaluate_policy_exact,
    evaluate_policy_iterative,
    gridworld,
    policy_iteration,
    q_from_v,
    render_policy,
    value_iteration,
)

GRID = ["...G", ".#.X", "S..."]


def test_invalid_transition_rejected():
    P = np.array([[[0.5, 0.4]], [[0.0, 1.0]]])  # P[0, 0, :] sums to 0.9
    with pytest.raises(ValueError):
        TabularMDP(P, np.zeros((2, 1)), 0.9)
    with pytest.raises(ValueError):  # gamma = 1 would make values infinite
        TabularMDP(np.ones((1, 1, 1)), np.zeros((1, 1)), gamma=1.0)


def test_terminal_must_be_absorbing():
    P = np.zeros((2, 1, 2))
    P[0, 0, 1] = 1.0
    P[1, 0, 0] = 1.0  # "terminal" state 1 leaves
    with pytest.raises(ValueError):
        TabularMDP(P, np.zeros((2, 1)), 0.9, terminal=np.array([False, True]))


def test_chain_closed_form():
    mdp = chain(n=4, gamma=0.9)
    vi = value_iteration(mdp)
    # V*(s) = gamma^(n-2-s) for s < n-1; terminal = 0
    assert np.allclose(vi.V, [0.81, 0.9, 1.0, 0.0])
    assert vi.actions[:3].tolist() == [1, 1, 1]  # always go right


def test_bellman_expectation_exact_equals_iterative():
    mdp, _ = gridworld(GRID, slip=0.2)
    rng = np.random.default_rng(0)
    pi = rng.dirichlet(np.ones(mdp.n_actions), size=mdp.n_states)  # random stochastic policy
    exact = evaluate_policy_exact(mdp, pi)
    iterative, n_iter = evaluate_policy_iterative(mdp, pi, tol=1e-12)
    assert np.allclose(exact, iterative, atol=1e-9)
    assert n_iter > 1


def test_value_satisfies_bellman_equations():
    mdp, _ = gridworld(GRID, slip=0.2)
    vi = value_iteration(mdp, tol=1e-12)
    # Optimality: V* is a fixed point of the max backup.
    assert np.allclose(q_from_v(mdp, vi.V).max(axis=1), vi.V, atol=1e-9)
    # Expectation: V of the greedy policy equals V*.
    v_greedy = evaluate_policy_exact(mdp, deterministic_policy(vi.actions, mdp.n_actions))
    assert np.allclose(v_greedy, vi.V, atol=1e-8)


def test_value_iteration_is_a_gamma_contraction():
    mdp, _ = gridworld(GRID, slip=0.2, gamma=0.9)
    d = value_iteration(mdp, tol=1e-12).deltas
    ratios = np.array(d[1:]) / np.array(d[:-1])
    assert np.all(ratios <= 0.9 + 1e-9)


def test_value_iteration_matches_policy_iteration():
    for slip in (0.0, 0.2):
        mdp, _ = gridworld(GRID, slip=slip)
        vi = value_iteration(mdp, tol=1e-12)
        V_pi, actions, n = policy_iteration(mdp)
        assert np.allclose(vi.V, V_pi, atol=1e-8)
        assert np.array_equal(vi.actions, actions)
        assert n < 20  # policy iteration needs few improvement steps


def test_gridworld_slip_probabilities():
    mdp, info = gridworld(["...", "...", "..."], slip=0.2)
    centre = info.index[(1, 1)]
    up = 0
    probs = {info.coords[s]: p for s, p in enumerate(mdp.P[centre, up]) if p > 0}
    assert probs == pytest.approx({(0, 1): 0.8, (1, 2): 0.1, (1, 0): 0.1})


def test_gridworld_walls_block_movement():
    mdp, info = gridworld(["S#G"], slip=0.0)
    s = info.index[(0, 0)]
    assert mdp.P[s, 1, s] == 1.0  # moving right into the wall stays put


def test_realized_reward_has_expected_value():
    mdp, info = gridworld(GRID, slip=0.2)
    s = info.index[(1, 2)]  # left of the trap
    rng = np.random.default_rng(0)
    rewards = [mdp.step(s, 1, rng)[1] for _ in range(20_000)]  # try to move right, into the trap
    assert set(np.round(rewards, 2)) <= {-1.0, -0.04, 1.0}
    assert abs(np.mean(rewards) - mdp.R[s, 1]) < 0.02


def test_slip_makes_policy_avoid_trap():
    """Classic result: with slippery moves the optimal path from the cell below the trap's
    neighbour avoids walking next to the trap."""
    det, info = gridworld(GRID, slip=0.0)
    slp, _ = gridworld(GRID, slip=0.2)
    a_det = value_iteration(det).actions
    a_slp = value_iteration(slp).actions
    assert not np.array_equal(a_det, a_slp)
    assert value_iteration(slp).V[slp.start] < value_iteration(det).V[det.start]
    assert len(render_policy(info, a_det)) == 3
