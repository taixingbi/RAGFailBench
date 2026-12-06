"""P1-B: finite Markov decision processes and dynamic programming.

An MDP adds state to the bandit: an action changes which situation you are in next.

    S states, A actions
    P[s, a, s']  probability of moving to s' after taking a in s   (each P[s, a, :] sums to 1)
    R[s, a]      expected immediate reward for taking a in s
    gamma        discount in [0, 1): reward k steps ahead is worth gamma^k now

A policy pi[s, a] gives action probabilities. Its value satisfies the Bellman expectation
equation

    V^pi(s) = sum_a pi(a|s) [ R(s,a) + gamma * sum_s' P(s'|s,a) V^pi(s') ]
            ->  V^pi = R_pi + gamma * P_pi V^pi      (linear: V^pi = (I - gamma P_pi)^-1 R_pi)

and the optimal value satisfies the Bellman optimality equation

    V*(s) = max_a [ R(s,a) + gamma * sum_s' P(s'|s,a) V*(s') ]     (non-linear: the max)

Value iteration applies the right-hand side repeatedly. It is a gamma-contraction in the
max norm, so it converges to V* from any start, with error shrinking at least by gamma per sweep.

Terminal states are absorbing (self-loop) with zero reward, so their value is 0.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

ACTIONS = ("up", "right", "down", "left")
ARROWS = ("↑", "→", "↓", "←")
_MOVES = ((-1, 0), (0, 1), (1, 0), (0, -1))


@dataclass
class TabularMDP:
    P: np.ndarray  # (S, A, S)
    R: np.ndarray  # (S, A)
    gamma: float
    terminal: np.ndarray = field(default=None)  # (S,) bool
    start: int = 0
    # Optional reward paid on *arriving* in s' (gridworlds). When set, ``step`` returns the
    # realized reward, and R must equal its expectation: R[s,a] = sum_s' P[s,a,s'] r(s').
    arrival_reward: np.ndarray | None = None

    def __post_init__(self) -> None:
        self.P = np.asarray(self.P, dtype=float)
        self.R = np.asarray(self.R, dtype=float)
        if self.terminal is None:
            self.terminal = np.zeros(self.P.shape[0], dtype=bool)
        self.terminal = np.asarray(self.terminal, dtype=bool)
        self.validate()

    @property
    def n_states(self) -> int:
        return self.P.shape[0]

    @property
    def n_actions(self) -> int:
        return self.P.shape[1]

    def validate(self) -> None:
        S, A, S2 = self.P.shape
        if S != S2 or self.R.shape != (S, A) or self.terminal.shape != (S,):
            raise ValueError("shape mismatch between P (S,A,S), R (S,A) and terminal (S,)")
        if (self.P < 0).any() or not np.allclose(self.P.sum(axis=2), 1.0):
            raise ValueError("each P[s, a, :] must be a probability distribution")
        if not 0.0 <= self.gamma < 1.0:
            raise ValueError("gamma must be in [0, 1) so values are finite")
        if self.arrival_reward is not None:
            self.arrival_reward = np.asarray(self.arrival_reward, dtype=float)
            live = ~self.terminal
            if not np.allclose((self.P @ self.arrival_reward)[live], self.R[live]):
                raise ValueError("R must equal the expected arrival reward")
        for s in np.flatnonzero(self.terminal):
            if not np.allclose(self.P[s, :, s], 1.0) or not np.allclose(self.R[s], 0.0):
                raise ValueError(f"terminal state {s} must self-loop with zero reward")

    def step(self, s: int, a: int, rng: np.random.Generator) -> tuple[int, float]:
        """Sample one transition (used by model-free learners, which never read P or R)."""
        s2 = int(rng.choice(self.n_states, p=self.P[s, a]))
        if self.arrival_reward is not None and not self.terminal[s]:
            return s2, float(self.arrival_reward[s2])
        return s2, float(self.R[s, a])


# --------------------------------------------------------------------------- #
# Policy evaluation (prediction)
# --------------------------------------------------------------------------- #


def policy_matrices(mdp: TabularMDP, pi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Collapse the MDP under policy pi into a Markov reward process (P_pi, R_pi)."""
    P_pi = np.einsum("sa,sat->st", pi, mdp.P)
    R_pi = (pi * mdp.R).sum(axis=1)
    return P_pi, R_pi


def evaluate_policy_exact(mdp: TabularMDP, pi: np.ndarray) -> np.ndarray:
    """Solve the linear Bellman expectation equation (I - gamma P_pi) V = R_pi."""
    P_pi, R_pi = policy_matrices(mdp, pi)
    return np.linalg.solve(np.eye(mdp.n_states) - mdp.gamma * P_pi, R_pi)


def evaluate_policy_iterative(
    mdp: TabularMDP, pi: np.ndarray, tol: float = 1e-10, max_iter: int = 100_000
) -> tuple[np.ndarray, int]:
    """Apply V <- R_pi + gamma P_pi V until the largest change is below tol."""
    P_pi, R_pi = policy_matrices(mdp, pi)
    V = np.zeros(mdp.n_states)
    for i in range(1, max_iter + 1):
        V_new = R_pi + mdp.gamma * P_pi @ V
        if np.max(np.abs(V_new - V)) < tol:
            return V_new, i
        V = V_new
    return V, max_iter


# --------------------------------------------------------------------------- #
# Control
# --------------------------------------------------------------------------- #


def q_from_v(mdp: TabularMDP, V: np.ndarray) -> np.ndarray:
    """One-step lookahead: Q(s,a) = R(s,a) + gamma * sum_s' P(s'|s,a) V(s')."""
    return mdp.R + mdp.gamma * mdp.P @ V


def greedy_actions(Q: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    """Greedy action per state; near-ties go to the lowest action index (deterministic)."""
    best = Q.max(axis=1, keepdims=True)
    return np.argmax(Q >= best - tol, axis=1)


def deterministic_policy(actions: np.ndarray, n_actions: int) -> np.ndarray:
    pi = np.zeros((actions.size, n_actions))
    pi[np.arange(actions.size), actions] = 1.0
    return pi


@dataclass
class ValueIterationResult:
    V: np.ndarray
    Q: np.ndarray
    actions: np.ndarray
    deltas: list[float]  # max |V_{k+1} - V_k| per sweep
    history: list[np.ndarray]  # V after each sweep (kept for worked examples)


def value_iteration(
    mdp: TabularMDP, tol: float = 1e-10, max_iter: int = 100_000, keep_history: bool = False
) -> ValueIterationResult:
    """V_{k+1}(s) = max_a [R(s,a) + gamma sum_s' P(s'|s,a) V_k(s')], synchronous sweeps."""
    V = np.zeros(mdp.n_states)
    deltas: list[float] = []
    history: list[np.ndarray] = [V.copy()] if keep_history else []
    for _ in range(max_iter):
        V_new = q_from_v(mdp, V).max(axis=1)
        deltas.append(float(np.max(np.abs(V_new - V))))
        V = V_new
        if keep_history:
            history.append(V.copy())
        if deltas[-1] < tol:
            break
    Q = q_from_v(mdp, V)
    return ValueIterationResult(V=V, Q=Q, actions=greedy_actions(Q), deltas=deltas, history=history)


def policy_iteration(mdp: TabularMDP, max_iter: int = 1_000) -> tuple[np.ndarray, np.ndarray, int]:
    """Alternate exact evaluation and greedy improvement until the policy stops changing."""
    actions = np.zeros(mdp.n_states, dtype=int)
    for i in range(1, max_iter + 1):
        V = evaluate_policy_exact(mdp, deterministic_policy(actions, mdp.n_actions))
        new_actions = greedy_actions(q_from_v(mdp, V))
        if np.array_equal(new_actions, actions):
            return V, actions, i
        actions = new_actions
    return V, actions, max_iter


# --------------------------------------------------------------------------- #
# Example environments
# --------------------------------------------------------------------------- #


def chain(n: int = 3, gamma: float = 0.9, goal_reward: float = 1.0) -> TabularMDP:
    """States 0..n-1 in a line; n-1 is terminal. Actions: 0 = left, 1 = right.
    Stepping right into the goal pays goal_reward; everything else pays 0.

    Optimal values have a closed form: V*(s) = gamma^(n-2-s) * goal_reward for s < n-1.
    """
    S, A = n, 2
    P = np.zeros((S, A, S))
    R = np.zeros((S, A))
    goal = n - 1
    for s in range(S):
        if s == goal:
            P[s, :, s] = 1.0
            continue
        P[s, 0, max(s - 1, 0)] = 1.0
        P[s, 1, s + 1] = 1.0
        if s + 1 == goal:
            R[s, 1] = goal_reward
    terminal = np.zeros(S, dtype=bool)
    terminal[goal] = True
    return TabularMDP(P, R, gamma, terminal, start=0)


@dataclass
class GridInfo:
    layout: list[str]
    coords: list[tuple[int, int]]  # state index -> (row, col)
    index: dict[tuple[int, int], int]  # (row, col) -> state index


def gridworld(
    layout: list[str],
    *,
    slip: float = 0.0,
    step_reward: float = -0.04,
    goal_reward: float = 1.0,
    trap_reward: float = -1.0,
    gamma: float = 0.95,
) -> tuple[TabularMDP, GridInfo]:
    """Grid from strings: '.' free, '#' wall, 'S' start, 'G' goal (terminal), 'X' trap (terminal).

    Moves are up/right/down/left. With probability ``slip`` the agent moves to one of the two
    perpendicular directions instead (split equally). Bumping into a wall or the edge keeps the
    agent in place. Reward is paid on arrival: goal_reward / trap_reward / step_reward.
    """
    if not 0.0 <= slip < 1.0:
        raise ValueError("slip must be in [0, 1)")
    coords = [(r, c) for r, row in enumerate(layout) for c, ch in enumerate(row) if ch != "#"]
    index = {rc: i for i, rc in enumerate(coords)}
    S, A = len(coords), len(ACTIONS)
    P = np.zeros((S, A, S))
    R = np.zeros((S, A))
    terminal = np.array([layout[r][c] in "GX" for r, c in coords])
    starts = [index[rc] for rc in coords if layout[rc[0]][rc[1]] == "S"]

    def arrive_reward(s2: int) -> float:
        ch = layout[coords[s2][0]][coords[s2][1]]
        return goal_reward if ch == "G" else trap_reward if ch == "X" else step_reward

    arrival = np.array([arrive_reward(s2) for s2 in range(S)])

    def move(s: int, d: int) -> int:
        r, c = coords[s]
        nr, nc = r + _MOVES[d][0], c + _MOVES[d][1]
        return index.get((nr, nc), s)  # walls / edges are not in index

    for s in range(S):
        if terminal[s]:
            P[s, :, s] = 1.0
            continue
        for a in range(A):
            outcomes = [(a, 1.0 - slip), ((a + 1) % 4, slip / 2), ((a + 3) % 4, slip / 2)]
            for d, p in outcomes:
                if p == 0.0:
                    continue
                s2 = move(s, d)
                P[s, a, s2] += p
                R[s, a] += p * arrive_reward(s2)
    mdp = TabularMDP(P, R, gamma, terminal, start=starts[0] if starts else 0, arrival_reward=arrival)
    return mdp, GridInfo(layout=layout, coords=coords, index=index)


def render_policy(info: GridInfo, actions: np.ndarray) -> list[str]:
    """Text rendering: arrows for free cells, G/X/# kept."""
    rows = []
    for r, row in enumerate(info.layout):
        out = []
        for c, ch in enumerate(row):
            if ch in "#GX":
                out.append(ch)
            else:
                out.append(ARROWS[actions[info.index[(r, c)]]])
        rows.append(" ".join(out))
    return rows
