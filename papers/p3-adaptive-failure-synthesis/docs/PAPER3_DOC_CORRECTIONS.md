# Paper 3 — Documentation correction report (D107)

Date: 2026-12-19. CPU only, $0. No experiment, threshold, protocol, manifest, hash or result was changed.

**Accepted by the author (D108)**, on the condition that no frozen artifact or registered protocol is affected. The
condition was checked:
- None of the ten corrected files appears in any freeze manifest, sealed key, or hash list in the paper folder (searched
  every `*.json`, `*.sha256`, `*.yaml` and `*.txt` outside `reports/paper3/`).
- The `HUMAN_ANNOTATION_GUIDE.md` row-count change (137 → 110 reads) edits one descriptive line. The guide is a
  deliverable of the exploratory RL-P4R3 phase (linked from `RL_P4R3_PROTOCOL.md`). No labels were ever collected
  with it, and no registered rule, threshold or gate changed.
- The original wording stays visible in each "Corrected … previously …" note, and the history is in commit 5da12fc.

## Rules followed

- **Committed artifacts are the reference.** Where a document and an artifact disagree, the document is corrected.
- **Corrections are made in place and stay visible.** Each corrected sentence carries a note of the form
  *"(Corrected 2026-12-19, D107: previously …)"*, so the earlier wording stays traceable in the text and in git.
- **Frozen and historical records are not rewritten.** These are recorded here and in D107 instead:
  - pre-registered protocols (e.g. `RL_P4R4_PROTOCOL.md`);
  - historical decision-log entries (D087, D088);
  - hash-frozen files.
- **Terminology.** New text uses "evaluator" (D105).

## The ten corrections

| # | Document(s) | Previous statement | Corrected statement | Artifact checked |
|---|---|---|---|---|
| 1 | `docs/rl/RL_P4R2_REPORT.md` (§ summary item 7, § results) | the effect term is ≤ 2.8% of within-group reward variance "for *every* measure … single evaluator or panel majority" | ≤ 2.8% for panel-majority measures and the logged R0 measure. A single evaluator reaches more: MiniMax 3.2% (C1) and 3.98% (C5), conflict, calibration. Every single-evaluator measure is ≤ 4.0% | `reports/rl_p4r2/panel_calib.json` → `conflict_evidence.learning_signal.minimax\|C5_misled_v2_order_sensitive` = 0.0398 |
| 2 | `RL_P4R2_REPORT.md` (3 places), `HUMAN_ANNOTATION_GUIDE.md` | `matcher_audit.csv` has 137 reads | 110 reads: 80 changed by the revised matcher plus 30 unchanged; never labelled | `reports/rl_p4r2/matcher_audit.csv` (110 rows; only committed version 6278358) |
| 3 | `docs/rl/REWARD_STRUCTURE_ANALYSIS.md` (2 places) | separate objectives (R_sep) raise the effect share to 34–55% (operator not stated) | 34–55% for conflict (V 33–49%), 22–30% for partial (V 19–21%) | `reports/rl_p4r3/rewards_{calib,valid}.json` → `<op>.results.R_sep\|*.effect_share_of_within_group_variance` |
| 4 | `REWARD_STRUCTURE_ANALYSIS.md` (verdict table) | "best-of-8 ≤ random" (operator not stated) | conflict only; for partial, production-feasible picks are 3–5 pp above a random valid pick | `rewards_calib.json` → `partial_evidence.results.*.best_of_8` |
| 5 | `REWARD_STRUCTURE_ANALYSIS.md` (§ findings) | the training evaluator ranks valid conflict candidates "below chance" | "no better than chance": AUC 0.42 [0.25, 0.60] on calibration (CI includes 0.5); 0.58 [0.42, 0.71] on validation | `rewards_{calib,valid}.json` → `conflict_evidence.results.R0\|train_single_order(R0).auc_vs_panel_strict` |
| 6 | `docs/rl/EFFECTIVENESS_LEARNABILITY_REPORT.md` (§4 table and text) | R0's training evaluator transfers a selection gain on partial evidence (validation range +1.2 to +3.1 without caveat) | holds on calibration (+3.4 [1.3, 5.9]); on validation the training evaluator's gain is +1.2 [−0.4, +3.3], which includes 0 | `reports/rl_p4r4/learnability_valid.json` → `partial_evidence.leave_one_reader_out_selection.misled.gemma4b` |
| 7 | `docs/rl/RL_P1_REPORT.md`, `docs/rl/COST_ESTIMATE.md` | the judge cascade saves 0–4% | 0–8%: 0–3.1% with DeepSeek first, 0.4–7.7% with gpt-oss first (7.7% on QA) | `reports/rl_p1/reliability.json` → `B_cascade.*.saving_vs_both` |
| 8 | `docs/rl/CANDIDATE_DIVERSITY_ANALYSIS.md` | partial strategy effective number (valid), original model: 1.05 | 1.03 (JSON 1.026) | `reports/rl_p4r4/diversity.json` → `heldout.partial_evidence.valid.by_model.base.strategy_eff` = 1.0262 |
| 9 | `training/evaluator_panel.py` (module docstring) | panel = Kimi K2.5, MiniMax M2.5, **Claude Sonnet 5.5** | Kimi K2.5, MiniMax M2.5, **Mistral Large 3** (D086); Claude Sonnet was blocked (D085). Docstring only; no code change; the file is not hash-frozen | `scripts/rl_p4r2_panel.py` (third panel evaluator), D085–D086 |
| 10 | `docs/rl/QUESTION_LEVEL_ANALYSIS.md` | the per-question correlation between the original model and the seeds is computed "on the 195 replication prompts" | on the 110–111 conflict questions matched between models (of the 195) | `reports/rl_p4r4/diversity.json` → `heldout.conflict_evidence.question_effect_consistency.question_rate_correlation_across_generators.*.n` |

**Records not rewritten:**
- Corrections 1, 3, 4 and 5 also apply to the historical decision-log entries D087 and D088 and to the
  pre-registered `RL_P4R4_PROTOCOL.md` (background table). Those are left as written; D107 records the correction.

## Checked and found already correct (no change)

- **Closed-book probe (RL-P4R4, D090).**
  - The consolidation listed "prior knowledge does not explain resistance" as a calibration-only finding.
  - `CLOSED_BOOK_PLAN.md`, `QUESTION_LEVEL_ANALYSIS.md` and D090 already state that on validation Kimi
    (+22.3 pp) and Mistral (+32.5 pp) meet the criterion.
  - Only the manuscript must keep that qualification.
- **RL-P4R9 corrections.** The A0 median target count of 6 and the paired-SD comparison (≈ 0.157 implied) were
  corrected in f0f3d05.

## Numbers that remain document-only (not to be used in the manuscript without an artifact)

| Item | Status |
|---|---|
| RL-P3a gate-5 cost criterion ($0.0015 vs $0.0047 per VE output; break-even ≈ 2,600) | `final.json` stores `gate.5_quality_cost: null`; hand-computed in the report |
| RL-P2 VE change 24.6% → 28.3% | the rates are in JSON; no paired CI was ever computed. Do not report it as an effect |
| Matcher development counts "registered 13/52, v2 32/52" | `matcher_dev.json` stores only the v3 and v4 counts |
| RL-P4a training cost per adapter ($4.4), idle-tail cost ($0.81), RL-P4R9 GPU cost (≈ $0.47) | ledger or doc only |
| Cross-evaluator question ρ (0.00–0.49), answer-type misled rates | doc only, not re-extracted |

## Corrections to the consolidation documents themselves (D106 → D107)

- **Decomposition CIs.**
  - The first consolidation quoted eval-only bootstrap CIs (seeds fixed) for the validity / effect-given-valid
    split. The committed artifact reports the seed + page hierarchical CIs used for the primary endpoint.
  - The point estimates are unchanged. The CIs are slightly wider:

    | Quantity | Before (eval-only) | Now (hierarchical) |
    |---|---|---|
    | Validity @1 | [17.1, 22.8] | **[16.1, 23.7]** |
    | Validity @4 vs @8 | [9.4, 16.7] | **[8.6, 17.4]** |
    | Effect given valid @4 vs @8 | [−5.5, +1.6] | **[−5.9, +2.0]** |
    | Effect given valid @1 | [−3.6, +1.4] | **[−4.2, +2.2]** |
    | Format-invalid @1 | −16.0 [−19.3, −12.8] | **−15.9 [−19.9, −12.2]** |

  - The eval-only rows are also in the artifact (`eval_only`).
- **RL-P4R8 validity share (0.966 / 0.973).** It is a mean of per-group shares over mixed groups only, which is a
  different inclusion rule and aggregation from the pooled 0.969–0.990 of the training groups. The claim matrix now
  states this.

## How the corrections were verified

- Each corrected value was read from the artifact named above.
- The values used by the manuscript are now in the claim registry (`scripts/paper3_claims.py`; 139 checks,
  0 failures). The registry runs in the test suite (`tests/test_paper3_manuscript.py`).
