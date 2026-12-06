.PHONY: test p1a p1b p1c p1 preflight

# Paper 2 (formerly 2.1; paused after P1-C) — run from this folder (or `make -C papers/p21-rl-robust-rag <target>`).
# CPU only. GPU phases (P2+) run on AWS, never on this machine.

ROOT := ../..
BIN := $(ROOT)/.venv/bin
PY := $(BIN)/python

test:
	cd $(ROOT) && .venv/bin/pytest -q papers/p21-rl-robust-rag/tests

p1a:
	$(PY) -m rl_fundamentals.experiments.p1a

p1b:
	$(PY) -m rl_fundamentals.experiments.p1b

p1c:
	$(PY) -m rl_fundamentals.experiments.p1c

p1: p1a p1b p1c

# Read-only AWS checks (identity, quotas, offerings, AMIs, prices, cost estimate).
# Defaults in infra/aws.env; override e.g. `make preflight AWS_PROFILE=x AWS_REGION=y`.
preflight:
	$(if $(AWS_PROFILE),AWS_PROFILE=$(AWS_PROFILE)) $(if $(AWS_REGION),AWS_REGION=$(AWS_REGION)) $(PY) infra/preflight.py
