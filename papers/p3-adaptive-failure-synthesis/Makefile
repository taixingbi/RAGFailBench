.PHONY: help p0-audit p1-select p1-dry-run p1-report p1-regression-PAID p2-select p2-dry-run p2-analyze p2-audit-sheet p2-calibrate-PAID p2-screen-PAID

# Paper 3 — adaptive failure data synthesis. Run from this folder (or `make -C papers/p3-adaptive-failure-synthesis <target>`).
# Targets marked PAID call Amazon Bedrock and need the author's approval; they are budget-guarded
# (ledger: data/cost_ledger.jsonl; caps: P1 $1, cumulative $20).

PY := ../../.venv/bin/python

help:
	@echo "offline: p0-audit p1-select p1-dry-run p1-report p2-select p2-dry-run p2-analyze p2-audit-sheet"
	@echo "paid (approval needed): p1-regression-PAID p2-calibrate-PAID p2-screen-PAID"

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

# ---- Paper 3 / P2 (caps: P2 $10, cumulative $20)
p2-select:
	$(PY) scripts/p2_screening.py select

p2-dry-run:
	$(PY) scripts/p2_screening.py calibrate --dry-run
	$(PY) scripts/p2_screening.py screen --dry-run

p2-analyze:
	$(PY) scripts/p2_screening.py analyze

p2-audit-sheet:
	$(PY) scripts/p2_screening.py audit-sheet

p2-calibrate-PAID:
	$(PY) scripts/p2_screening.py calibrate

p2-screen-PAID:
	$(PY) scripts/p2_screening.py screen
