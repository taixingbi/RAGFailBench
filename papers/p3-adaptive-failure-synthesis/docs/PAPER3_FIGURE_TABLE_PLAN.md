# Paper 3 — Figure and table plan

**Status (D107): built. D108:** a new headline Figure 3a (`fig3_decomposition_summary`: the VE gain split and the
validity gain by stage) was added, the per-operator figure becomes Figure 3b, and Figure 5's legend was moved off
the data. Captions, intended claims, overstatement checks and placement:
[PAPER3_FIGURE_REVIEW.md](PAPER3_FIGURE_REVIEW.md).
**D109:**
- Both decompositions are central. Manuscript Figure 2 is `fig3_decomposition_summary`, now labelled "automated
  validity"; manuscript Figure 3 is the new `fig3c_validity_stages_by_operator`.
- The budget curves move to the appendix.
- The numbering map is in the outline.
- `python scripts/paper3_figures.py` writes Figures 1–7 (PDF, PNG, data CSV) to `reports/paper3/figures/` and
  Tables 2–6 (Markdown, LaTeX) to `reports/paper3/tables/`.
- It reads only committed JSON. The data CSVs and tables are byte-checked by `tests/test_paper3_manuscript.py`.
- The palette (Okabe–Ito subset) passes the colour-vision check: normal ΔE ≥ 15, simulated protan / deutan / tritan
  ΔE ≥ 8 (`palette_check.json`).
- Placement recommendation: [PAPER3_MANUSCRIPT_OUTLINE.md](PAPER3_MANUSCRIPT_OUTLINE.md).

| Built item | File | Planned as | Placement |
|---|---|---|---|
| Fig 1 architecture | `fig1_architecture` | F1 | main |
| Fig 2 VE by sampling budget | `fig2_budget_curves` | F2 | main |
| Fig 3 validity vs effectiveness given validity | `fig3_validity_vs_effect` | F3 | main |
| Fig 4 within-group reward-signal decomposition | `fig4_reward_signal` | (new) | appendix; Table 4 in main |
| Fig 5 cross-evaluator agreement and reproducibility | `fig5_evaluator_agreement` | (new; T5 as figure) | main |
| Fig 6 in-sample vs held-out selection | `fig6_selection_transfer` | F4 | main |
| Fig 7 RL-P4R9 controlled generation and gates | `fig7_rl_p4r9_controlled_generation` | F5 | appendix; Table 6 in main |
| Tables 2, 3, 4, 5, 6 | `tables/T*_*.{md,tex}` | T2–T6 | T2, T4, T6 main; T3, T5 appendix |
| Table 1 components and data | text table, drafted with §4 | T1 | main |

The original plan follows.
 Every figure must come from a committed artifact and a committed plotting
script, under the new terminology: evaluator, evaluator panel, cross-evaluator. The existing `rl_p4r8_figures.py`
still says "reader" because its committed outputs are frozen, so build new paper figures.

**Build rules:**
- one y-axis per chart (two measures means two panels);
- CIs on every estimate;
- held-out vs in-sample marked by mark style plus a label, not by colour alone;
- validate the colour palette before use;
- give each figure a table version in the appendix.

## Main-paper tables

| # | Table | Content | Source artifact | Status |
|---|---|---|---|---|
| T1 | Components and data | generator, evaluators (training / held-out / panel), validity judges, retrievers, answer matchers, reward; splits with pages, prompts and status (DEV / HO / sealed, never built) | `docs/rl/REWARD_DESIGN.md`, `docs/rl/RL_P4_PROTOCOL.md`, manifests | ready (text) |
| T2 | **Main result: multi-seed VE** | rows: original@8, s11@4, s22@4, s33@4, seed mean; columns: VE, Δ vs original@8 [CI], strict VE Δ [CI]; plus a per-operator block (conflict, partial, SHN) | `reports/rl_p4a/results.json` → `per_seed.*.primary`, `multi_seed.primary_hierarchical`, `primary_strict_hierarchical`, `per_operator` | ready |
| T3 | Validity vs effectiveness decomposition | per operator: Δ validity, Δ format-invalid, Δ effect-given-valid [CI] at @1 and @4 vs @8 | **needs a committed artifact** (computed post hoc for the consolidation from `data/rl_p4a/heldout/*.jsonl`) | to build (CPU, $0) |
| T4 | Reward-signal decomposition | validity-tier share and effect share of within-group reward variance, per operator; R0 vs R1 on DEV; R_sep sensitivity row (offline) | `reports/rl_p4r/phase1_audit.json` → `B_training_groups`; `reports/rl_p4r8/analysis.json` → `validity_vs_effectiveness`; `reports/rl_p4r3/rewards_calib.json` | ready |
| T5 | Cross-evaluator reproducibility | per operator: reference κ (RL-P4R), Fleiss κ (RL-P4R2), training- vs held-out-evaluator κ (RL-P4a), order-flip share, rank-relevant shared variance | `reports/rl_p4r/diagnostics.json`, `reports/rl_p4r2/panel_calib.json`, `reports/rl_p4a/operator_diagnostics.json`, `reports/rl_p4r4/learnability_calib.json` | ready |
| T6 | Pre-registered repair tests | RL-P4R7 R1 vs R0 (Δconcordance, best-of-N, per operator) and RL-P4R9 arms (gates G1–G4, ΔXR2 v2 [Bonferroni CI], v4, validity) with outcome labels: "no meaningful improvement" / "inconclusive" | `reports/rl_p4r7/validation.json`, `reports/rl_p4r9/stage1_analysis.json` | ready |

## Main-paper figures

| # | Figure | Encoding | Source | Notes |
|---|---|---|---|---|
| F1 | Pipeline | diagram: generator → evidence → validity judge (training / held-out) and evaluator → answer matcher → reward; training-time vs held-out models side by side | design docs | make clear that the evaluator is not a judge |
| F2 | Best-of-N curves | VE (y) vs N = 1, 2, 4, 8 (x, log2); original vs three seeds (lines with CI bands); horizontal reference at original@8 | `reports/rl_p4a/results.json` → `table.<model>@N.ve` | shows "GRPO@4 > original@8, GRPO@1 < original@8" |
| F3 | Where the gain comes from | per operator, small multiples: Δ validity and Δ effect-given-valid as dot + CI (one shared axis in pp) | T3 artifact (to build) | the key visual for Claims 1 and 3 |
| F4 | Oracle headroom vs held-out selection | per operator: bars or dots for the achievable selectors (R0, R1, training evaluator), held-out selectors (XR, XR2, order split) and the panel oracle (marked "in-sample upper bound"); y = strict-rate gain over a random valid pick, N = 8 | `reports/rl_p4r8/analysis.json` → `DEV.<op>.best_of_n.v2.8.*` | label PH baseline; the oracle is hatched or outlined |
| F5 | RL-P4R9 forest plot | ΔXR2 per arm (A1, A3, A4) with 95% and Bonferroni CIs; a vertical line at the +0.05 threshold; second panel with the v4 target; gate badges G1–G4 per arm | `reports/rl_p4r9/stage1_analysis.json` → `comparisons.*` | caption: "stage 1 inconclusive; A4 failed the manipulation check" |

## Appendix tables and figures

| # | Item | Source |
|---|---|---|
| A-T1 | Pre-registration ledger (protocol, commit, gate, outcome, deviations) | `docs/DECISION_LOG.md` |
| A-T2 | RL-P3a arms and gate; RL-P3b arms B00–B07 (registered and D073 re-analysis) | `reports/rl_p3a/final.json`, `reports/rl_p3b/results.json`, `reports/rl_p4a/results.json` → `per_seed.p3a` |
| A-T3 | P2 generator screening and Gate 2 | `reports/p2/p2_summary.json` |
| A-T4 | Matcher development and AI-assisted agreement (v2 / v3 / v4, RL-P4R6, RL-P4R7) | `reports/rl_p4r6/validation.json`, `reports/rl_p4r7/validation.json`, `matcher_dev.json` |
| A-T5 | Reward component audits (duplicate-reward noise, preservation, R1 components) | `reports/rl_p4r4/audits.json`, `reports/rl_p4r5/ablation.json` |
| A-T6 | Evaluator panel: effect definitions C1–C5 / P1–P4, Fleiss κ, disagreement causes, position bias | `reports/rl_p4r2/panel_{calib,valid}.json` |
| A-T7 | Candidate diversity and strategies (distinct passages, strategy effective number, η² vs null) | `reports/rl_p4r4/diversity.json`, `reports/rl_p4r8/analysis.json` |
| A-T8 | RL-P4R9 full stage-1 table (all arms, all metrics) and power (planned vs realised) | `reports/rl_p4r9/stage1_analysis.json`, `power.json` |
| A-T9 | Overfitting and safety tolerances (leakage, hacking, KL, LoRA norms) | `reports/rl_p4a/results.json`, `log_history.json`, `lora_norms.json` |
| A-T10 | Compute and cost per phase | ledgers (`data/cost_ledger.jsonl`, `data/ledger/*.jsonl`) |
| A-F1 | Training curves (reward, KL, zero-variance groups) for the 3 seeds | `data/rl_p4a/instance_run/s*/log_history.json` (use raw logs, not the pre-smoothed `curves.json`) |
| A-F2 | Checkpoint selection on dev (VE by step, 3 seeds) | `reports/rl_p4a/selection.json` |

## Work needed before drawing (done in D107)

1. ~~Commit the decomposition analysis behind T3 and F3.~~ Done: `scripts/paper3_decomposition.py` →
   `reports/paper3/decomposition.json`.
2. ~~Write one plotting script with a byte-stable data test.~~ Done: `scripts/paper3_figures.py`; the output folder
   is `reports/paper3/` (not `reports/paper3_figures/`).
3. ~~Pin the interpreter.~~ The paper3 scripts are interpreter-independent: `math.fsum` and numpy. Byte-checked under
   Python 3.11.15 and 3.12 with numpy 2.4.6, matplotlib 3.11.2. The PDF metadata carries no creation date.
4. The A-T / A-F appendix items not listed above are drafted with the appendices.
