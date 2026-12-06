.PHONY: test p1a p1b p1

# Paper 2.1 — run from this folder (or `make -C papers/p21-rl-robust-rag <target>`).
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

p1: p1a p1b
