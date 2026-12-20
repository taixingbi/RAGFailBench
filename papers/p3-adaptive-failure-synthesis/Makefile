.PHONY: rl-data rl-reliability rl-test rl-preflight rl-aws-dry-run help p0-audit p1-select p1-dry-run p1-report p1-regression-PAID p2-select p2-dry-run p2-analyze p2-audit-sheet p2-calibrate-PAID p2-screen-PAID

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

# ---- Paper 3 RL direction (RL-P1: offline; AWS targets are dry-run / read-only)
rl-data:
	$(PY) scripts/rl_data.py build

rl-reliability:
	$(PY) scripts/rl_reliability.py

rl-test:
	cd ../.. && .venv/bin/pytest -q tests/unit/test_rl_rewards.py tests/unit/test_rl_infra_modules.py tests/unit/test_infra_aws.py papers/p3-adaptive-failure-synthesis/tests

rl-preflight:
	$(PY) ../../infra/aws/preflight_gpu.py --env infra/aws.env

rl-aws-dry-run:
	bash ../../infra/aws/setup_account.sh --env infra/aws.env
	bash ../../infra/aws/launch.sh --env infra/aws.env --config configs/rl/pilot_debug_1p5b.yaml --max-hours 2

# ---- Paper 3 manuscript (D110; CPU only, offline except `manuscript-bib-verify`, which reads free arXiv / Crossref metadata)
.PHONY: manuscript manuscript-audit manuscript-bib manuscript-bib-verify
manuscript-bib:
	$(PY) scripts/paper3_manuscript_audit.py --write-bib

manuscript-bib-verify:
	$(PY) scripts/paper3_verify_bib.py paper/references.bib reports/paper3/manuscript_bib_verification.json

manuscript-audit:
	$(PY) scripts/paper3_claims.py
	$(PY) scripts/paper3_manuscript_audit.py

manuscript: manuscript-bib manuscript-audit
	cd paper && tectonic -X compile main.tex

# ---- Paper 3 D112 re-analysis (post hoc; CPU only, offline, $0; needs the S3-copied training rollouts for Part 3)
.PHONY: reanalysis reanalysis-check appendix-g
reanalysis:
	$(PY) scripts/paper3_reanalysis.py
	$(PY) scripts/paper3_reanalysis_figures.py
	$(PY) scripts/paper3_claims.py

reanalysis-check:
	$(PY) scripts/paper3_reanalysis.py --check
	$(PY) scripts/paper3_decomposition.py --check

appendix-g:   # seed 2467373847 approved for Appendix G only (D112)
	$(PY) scripts/paper3_case_sampling.py --seed 2467373847 --approved
	$(PY) scripts/paper3_case_sampling.py --render
