.PHONY: build seeds evaluate report paper

# __PAPER__ — run from this folder (or `make -C papers/__PAPER__ <target>`).
# configs/, data/, reports/, reviews/ are relative to this folder.

ROOT := ../..
BIN := $(ROOT)/.venv/bin
RFB := $(BIN)/python -m ragfailbench
CONFIG ?= configs/base.yaml

# M1: corpus → filtered pages → chunks
build:
	$(RFB) pipeline --config $(CONFIG)

# M2–M3 (+ failure injection): QA → validate → seeds → inject → report
seeds:
	$(RFB) seed-pipeline --config $(CONFIG) --skip-evaluate

# M4
evaluate:
	$(RFB) evaluate --config $(CONFIG)

report:
	$(RFB) report --config $(CONFIG)

paper:
	cd paper && tectonic main.tex
