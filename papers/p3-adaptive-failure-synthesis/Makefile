.PHONY: help p0-audit p1-select p1-dry-run p1-report p1-regression-PAID

# Paper 3 — adaptive failure data synthesis. Run from this folder (or `make -C papers/p3-adaptive-failure-synthesis <target>`).
# Targets marked PAID call Amazon Bedrock and need the author's approval; they are budget-guarded
# (ledger: data/cost_ledger.jsonl; caps: P1 $1, cumulative $20).

PY := ../../.venv/bin/python

help:
	@echo "offline: p0-audit p1-select p1-dry-run p1-report    paid (approval needed): p1-regression-PAID"

# Offline audit of Paper 1 logs and pilot cost model (Paper 3 / P0)
p0-audit:
	$(PY) scripts/p0_audit.py

# Offline: pick the 50 regression items from Paper 1 (read only) with a hash manifest
p1-select:
	$(PY) scripts/p1_regression.py select

# Offline: whole regression procedure with a fake Bedrock client; call count and worst-case cost
p1-dry-run:
	$(PY) scripts/p1_regression.py run --dry-run

# Offline: comparison report from the latest live run
p1-report:
	$(PY) scripts/p1_regression.py report

# PAID (approved once for Paper 3 / P1, cap $1): needs the `bedrock` extra and the research-admin profile
p1-regression-PAID:
	$(PY) scripts/p1_regression.py run --reps 3 --paths gateway,bedrock
