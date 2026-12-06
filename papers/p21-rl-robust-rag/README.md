# Paper 2.1 — Reinforcement learning for robust RAG (in progress)

Working title, venue TBD. Built on the RAGFailBench platform and on Paper 2.0
([`../bigdata2026-ragfailbench/`](../bigdata2026-ragfailbench/)), whose artifacts this folder never
modifies.

**Status:** P0 approved · **P1-A, P1-B, P1-C done** (CPU) · read-only AWS preflight run · waiting for approval of P1-D.
No GPU work has run; all GPU work will run on AWS only (nothing launched yet).

## Documents

| Document | Contents |
|---|---|
| [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md) | objective, exploratory questions, architecture, phases and stage gates |
| [docs/LEARNING_PLAN.md](docs/LEARNING_PLAN.md) | P1 fundamentals: P1-A … P1-D and what each module delivers |
| [docs/EXPERIMENT_PROTOCOL.md](docs/EXPERIMENT_PROTOCOL.md) | data roles, splits, leakage checks, rewards vs evaluation, seeds, reporting |
| [docs/AWS_INFRASTRUCTURE.md](docs/AWS_INFRASTRUCTURE.md) | AWS-only GPU design, cost controls, P2–P5 cost estimate, cost ledger |
| [docs/RESEARCH_FINDINGS.md](docs/RESEARCH_FINDINGS.md) | every result, positive, negative or inconclusive |
| [docs/DECISION_LOG.md](docs/DECISION_LOG.md) | decisions with dates and reasons |
| [docs/p1/](docs/p1/) | module notes: [P1-A bandits](docs/p1/P1A_bandits.md), [P1-B MDPs and Q-learning](docs/p1/P1B_mdp_q_learning.md), [P1-C policy gradients](docs/p1/P1C_policy_gradient.md) |

## Layout

| Path | Contents |
|---|---|
| `rl_fundamentals/` | P1 NumPy implementations (`bandits.py`, `mdp.py`, `q_learning.py`, `policy_gradient.py`) and experiment scripts (`experiments/`) |
| `tests/` | CPU unit tests (collected by the repo's `pytest`, run in CI) |
| `reports/p1/` | learning curves (PNG + CSV), worked examples, `results.json` per stage |
| `infra/` | `aws.env` (settings, no secrets), `preflight.py` (read-only checks); output in `infra/preflight-out/` (git-ignored) |
| `configs/`, `data/`, `notes/` | used from P2 / P3 on |

## Run (CPU only)

```bash
# from the repo root, once: make setup && .venv/bin/pip install -e ".[rl-basics]"
cd papers/p21-rl-robust-rag
make test       # P1 unit tests
make p1a        # bandit learning curves, ~70 s
make p1b        # MDP / Q-learning curves, ~15 s
make p1c        # policy-gradient experiments, ~4.5 min
make preflight  # read-only AWS checks (profile/region from infra/aws.env)
```
