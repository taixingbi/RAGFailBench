.PHONY: setup test lint smoke seeds ping-llm smoke-models export-schemas new-paper check-paper clean

# Platform-level targets. Paper-specific targets live in papers/<paper>/Makefile
# (run them with `make -C papers/<paper> <target>`).

PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin
UV ?= uv

setup:
	@if command -v $(UV) >/dev/null 2>&1; then \
		$(UV) venv $(VENV); \
		$(UV) pip install -e ".[dev]"; \
	else \
		$(PYTHON) -m venv $(VENV); \
		$(BIN)/pip install -U pip; \
		$(BIN)/pip install -e ".[dev]"; \
	fi

test:
	$(BIN)/pytest -q

lint:
	$(BIN)/python -m compileall -q src tests scripts papers

# Small end-to-end run of M1 (writes to ./data and ./reports, which are git-ignored)
smoke:
	$(BIN)/python -m ragfailbench pipeline --config configs/smoke.yaml

# M2+M3+M4 on the smoke set (requires chunks.jsonl from `make smoke`)
seeds:
	$(BIN)/python -m ragfailbench seed-pipeline --config configs/smoke.yaml

ping-llm:
	$(BIN)/python -m ragfailbench ping-llm --config configs/smoke.yaml

# One real call per selected model (generator, evaluated models, judge); see docs/models.md
SMOKE_MODELS_CONFIG ?= configs/smoke.yaml
smoke-models:
	$(BIN)/python scripts/smoke_test_model.py --config $(SMOKE_MODELS_CONFIG)

export-schemas:
	$(BIN)/python -m ragfailbench export-schemas --output-dir schemas

# Rebuild a published paper's tables in a temporary copy and diff with the committed files
PAPER ?= bigdata2026-ragfailbench
check-paper:
	scripts/check_paper_repro.sh $(PAPER)

# Scaffold a new paper workspace: make new-paper NAME=venue2027-topic
new-paper:
	@test -n "$(NAME)" || (echo "usage: make new-paper NAME=<venue><year>-<short-title>" && exit 1)
	@test ! -e papers/$(NAME) || (echo "papers/$(NAME) already exists" && exit 1)
	cp -R papers/_template papers/$(NAME)
	sed -i.bak 's/__PAPER__/$(NAME)/g' papers/$(NAME)/README.md papers/$(NAME)/Makefile papers/$(NAME)/configs/base.yaml
	rm -f papers/$(NAME)/*.bak papers/$(NAME)/configs/*.bak
	@echo "Created papers/$(NAME); add it to the table in papers/README.md"

# Remove scratch outputs of the smoke runs (never touches papers/)
clean:
	rm -rf data reports
