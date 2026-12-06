.PHONY: pilot pilot-seeds pilot-all export-review export-review-s123 evaluate-llama-s42 evaluate-gpt-oss-s42 evaluate-all-s42 stability-freeze stability-run stability-report validation-contribution stability tables paper

# IEEE BigData 2026 — RAGFailBench. Run from this folder (or `make -C papers/bigdata2026-ragfailbench <target>`).
# All paths below (configs/, data/, reports/, reviews/) are relative to this folder.

ROOT := ../..
BIN := $(ROOT)/.venv/bin
RFB := $(BIN)/python -m ragfailbench

# Stability experiment seeds (paper: ≥3 independent M2–M4 runs on frozen M1)
STABILITY_SEEDS ?= 42,123,2026
STABILITY_CORPUS ?= pilot_stability_corpus
STABILITY_SOURCE ?= pilot_v1

pilot:
	$(RFB) pipeline --config configs/pilot.yaml

# M2+M3+M4 on the pilot set (requires chunks.jsonl from `make pilot`)
pilot-seeds:
	$(RFB) seed-pipeline --config configs/pilot.yaml

pilot-all: pilot pilot-seeds

# Human quality validation spreadsheets
export-review:
	$(RFB) export-review --config configs/pilot.yaml --output-dir reviews

export-review-s123:
	$(RFB) export-review --config configs/stability/pilot_stability_s123.yaml --output-dir reviews

# Bedrock eval models (EVAL_BASE_URL + EVAL_API_KEY; no EVAL_MODEL)
evaluate-llama-s42:
	$(RFB) evaluate --config configs/stability/pilot_stability_s42.yaml --models llama
	$(RFB) report --config configs/stability/pilot_stability_s42.yaml

evaluate-gpt-oss-s42:
	$(RFB) evaluate --config configs/stability/pilot_stability_s42.yaml --models gpt-oss
	$(RFB) report --config configs/stability/pilot_stability_s42.yaml

evaluate-all-s42:
	$(RFB) evaluate --config configs/stability/pilot_stability_s42.yaml --models nova-pro,llama,gpt-oss
	$(RFB) report --config configs/stability/pilot_stability_s42.yaml

# --- Stability experiment (freeze M1 once; 3× M2–M4) -----------------------
# Requires existing M1 under data/runs/$(STABILITY_SOURCE)/ (e.g. make pilot)
# and CHAT_* in the repo-root .env for LLM stages.
stability-freeze:
	$(RFB) stability-freeze --source-run $(STABILITY_SOURCE) --corpus-run $(STABILITY_CORPUS)

# Long-running: candidate QA → validate → seeds → inject (+ report). No evaluate.
stability-run:
	$(RFB) stability-run --config configs/pilot.yaml --corpus-run $(STABILITY_CORPUS) \
		--seeds $(STABILITY_SEEDS) --skip-evaluate

stability-report:
	$(RFB) stability-report --seeds $(STABILITY_SEEDS) --output-dir reports/pilot_stability

# Validation stage contribution from existing validation_results.jsonl (no re-LLM)
validation-contribution:
	$(RFB) validation-contribution --seeds $(STABILITY_SEEDS) --output-dir reports/pilot_stability

# Freeze + run + aggregate (hours of LLM time)
stability: stability-freeze stability-run stability-report

# Rebuild every paper table and figure from the committed run data (no model access)
tables:
	$(BIN)/python scripts/paper_tables.py
	$(BIN)/python scripts/paper_stats.py
	$(BIN)/python scripts/audit_tables.py
	$(MAKE) stability-report validation-contribution

paper:
	cd paper && tectonic "IEEE BigData2026 - RAGFailBench.tex"
