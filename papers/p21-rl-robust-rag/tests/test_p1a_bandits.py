"""P1-A tests: bandit environment, incremental estimates, action selection, learning behaviour."""

import numpy as np
import pytest

from rl_fundamentals.bandits import (
    UCB1,
    EpsilonGreedy,
    GaussianBandit,
    argmax_random_tie,
    run,
    run_many,
    trace,
)


def test_testbed_is_seeded():
    a = GaussianBandit.testbed(10, rng=np.random.default_rng(3))
    b = GaussianBandit.testbed(10, rng=np.random.default_rng(3))
    assert np.array_equal(a.means, b.means)
    assert a.optimal_arm == int(np.argmax(a.means))


def test_bandit_rejects_single_arm():
    with pytest.raises(ValueError):
        GaussianBandit([1.0])


def test_reward_mean_matches_arm_mean():
    bandit = GaussianBandit([0.0, 2.0], sigma=1.0, rng=np.random.default_rng(0))
    draws = [bandit.pull(1) for _ in range(20_000)]
    assert abs(np.mean(draws) - 2.0) < 0.03  # 3 standard errors ≈ 0.021


def test_incremental_mean_equals_batch_mean():
    agent = EpsilonGreedy(3, epsilon=0.0, rng=np.random.default_rng(0))
    rewards = [1.0, -2.0, 4.5, 0.25, 3.0]
    for r in rewards:
        agent.update(1, r)
    assert agent.q[1] == pytest.approx(np.mean(rewards))
    assert agent.n.tolist() == [0, 5, 0]
    assert agent.t == 5


def test_argmax_random_tie_covers_all_ties():
    rng = np.random.default_rng(0)
    picks = {argmax_random_tie(np.array([1.0, 3.0, 3.0, 0.0, 3.0]), rng) for _ in range(200)}
    assert picks == {1, 2, 4}


def test_epsilon_zero_is_greedy_and_one_is_uniform():
    greedy = EpsilonGreedy(4, epsilon=0.0, rng=np.random.default_rng(0))
    greedy.q[:] = [0.0, 0.0, 5.0, 0.0]
    assert all(greedy.select() == 2 for _ in range(100))

    uniform = EpsilonGreedy(4, epsilon=1.0, rng=np.random.default_rng(0))
    uniform.q[:] = [0.0, 0.0, 5.0, 0.0]
    counts = np.bincount([uniform.select() for _ in range(8_000)], minlength=4)
    assert np.all(np.abs(counts / 8_000 - 0.25) < 0.02)


def test_epsilon_greedy_picks_greedy_arm_with_expected_probability():
    # P(greedy arm) = 1 - eps + eps/k = 0.9 + 0.025 = 0.925 for eps=0.1, k=4
    agent = EpsilonGreedy(4, epsilon=0.1, rng=np.random.default_rng(1))
    agent.q[:] = [0.0, 1.0, 0.0, 0.0]
    frac = np.mean([agent.select() == 1 for _ in range(20_000)])
    assert abs(frac - 0.925) < 0.01


def test_epsilon_validation():
    with pytest.raises(ValueError):
        EpsilonGreedy(3, epsilon=1.5)


def test_ucb_tries_every_arm_once_first():
    bandit = GaussianBandit([0.0, 1.0, 2.0, 3.0], rng=np.random.default_rng(0))
    agent = UCB1(4, c=2.0, rng=np.random.default_rng(0))
    res = run(agent, bandit, steps=4)
    assert res.actions.tolist() == [0, 1, 2, 3]


def test_ucb_bonus_hand_computed():
    agent = UCB1(2, c=2.0, rng=np.random.default_rng(0))
    agent.t, agent.n[:] = 10, [1, 9]
    # c * sqrt(ln 10 / N): ln 10 = 2.302585
    expected = 2.0 * np.sqrt(np.log(10) / np.array([1, 9]))
    assert np.allclose(agent.bonus(), expected)
    assert agent.bonus()[0] == pytest.approx(3.034854, abs=1e-6)


def test_ucb_prefers_uncertain_arm_when_estimates_are_close():
    agent = UCB1(2, c=2.0, rng=np.random.default_rng(0))
    agent.t, agent.n[:], agent.q[:] = 10, [1, 9], [0.9, 1.0]
    assert agent.select() == 0  # 0.9 + 3.03 > 1.0 + 1.01
    assert agent.last_explored


def test_run_is_reproducible():
    def once():
        bandit = GaussianBandit.testbed(10, rng=np.random.default_rng(5))
        return run(EpsilonGreedy(10, 0.1, rng=np.random.default_rng(6)), bandit, 200)

    a, b = once(), once()
    assert np.array_equal(a.actions, b.actions) and np.array_equal(a.rewards, b.rewards)


def test_regret_is_zero_iff_optimal():
    bandit = GaussianBandit.testbed(10, rng=np.random.default_rng(2))
    res = run(EpsilonGreedy(10, 0.1, rng=np.random.default_rng(2)), bandit, 300)
    assert np.all((res.regret == 0) == res.optimal)
    assert np.all(res.regret >= 0)


def test_exploration_beats_greedy_on_testbed():
    """The textbook result, seeded: after 1000 steps eps=0.1 and UCB pick the best arm far more
    often than greedy, which locks onto whichever arm looked good first."""
    kw = dict(n_runs=200, steps=1000, seed=11)
    greedy = run_many(lambda k, rng: EpsilonGreedy(k, 0.0, rng=rng), **kw)
    eps = run_many(lambda k, rng: EpsilonGreedy(k, 0.1, rng=rng), **kw)
    ucb = run_many(lambda k, rng: UCB1(k, 2.0, rng=rng), **kw)
    late = slice(-100, None)
    assert eps["pct_optimal"][late].mean() > greedy["pct_optimal"][late].mean() + 0.2
    assert ucb["pct_optimal"][late].mean() > greedy["pct_optimal"][late].mean() + 0.2
    assert ucb["cum_regret"][-1] < greedy["cum_regret"][-1]


def test_ucb_regret_grows_sublinearly():
    out = run_many(lambda k, rng: UCB1(k, 2.0, rng=rng), n_runs=100, steps=2000, seed=4)
    # Linear regret would double from T/2 to T; UCB's grows like log T.
    assert out["cum_regret"][-1] < 1.5 * out["cum_regret"][999]


def test_trace_records_each_step():
    bandit = GaussianBandit([0.0, 1.0, -1.0], rng=np.random.default_rng(0))
    rows = trace(UCB1(3, 2.0, rng=np.random.default_rng(0)), bandit, 5)
    assert [r["t"] for r in rows] == [1, 2, 3, 4, 5]
    assert [r["action"] for r in rows[:3]] == [0, 1, 2]
    assert rows[-1]["N_after"].sum() == 5
    assert np.isinf(rows[0]["bonus"]).all()
