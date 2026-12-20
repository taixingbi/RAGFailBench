"""Paper 3 manuscript: numerical claim registry and verifier (D107). CPU only, offline, $0.

Every number the manuscript plan uses (docs/PAPER3_CLAIM_EVIDENCE_MATRIX.md) is listed here with the committed
artifact and key that hold it. The verifier reads each value and checks it against the number written in the
documents, within the rounding used there.

    python scripts/paper3_claims.py            # verify; writes reports/paper3/claims_check.json
    python scripts/paper3_claims.py --list     # print the registry as a Markdown table

Paths are relative to the paper folder. A key path is a "/"-separated list of JSON keys (list indices as integers).
``derive`` entries compute a value from one or more keys (for example a difference of two rates).

Status codes follow the claim matrix: PR pre-registered, PH post hoc, C confirmatory, X exploratory, DEV development
data, HO held-out evaluation data, AUTO automatic labels, AI AI-assisted labels. No claim has independent human
labels (none exist in Paper 3).
"""
from __future__ import annotations

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "reports" / "paper3" / "claims_check.json"

DEC = "reports/paper3/decomposition.json"
P4A = "reports/rl_p4a/results.json"
P3B = "reports/rl_p3b/results.json"
P3A = "reports/rl_p3a/final.json"
P4R = "reports/rl_p4r/diagnostics.json"
P4R1 = "reports/rl_p4r/phase1_audit.json"
P4R2 = "reports/rl_p4r2/panel_calib.json"
P4R2V = "reports/rl_p4r2/panel_valid.json"
P4R3 = "reports/rl_p4r3/rewards_calib.json"
P4R3V = "reports/rl_p4r3/rewards_valid.json"
P4R4 = "reports/rl_p4r4/learnability_calib.json"
P4R4V = "reports/rl_p4r4/learnability_valid.json"
P4R7 = "reports/rl_p4r7/validation.json"
P4R8 = "reports/rl_p4r8/analysis.json"
P4R9 = "reports/rl_p4r9/stage1_analysis.json"
OPD = "reports/rl_p4a/operator_diagnostics.json"
P2 = "reports/p2/p2_summary.json"
ANN = "reports/paper3/annotation_power.json"
ANF = "d109_validity_first/designs/F_neyman_validity_only"
RE = "reports/paper3/reanalysis_d112.json"
GM = "reports/paper3/appendix_g_manifest.json"
W48 = "within_operator_decomposition/grpo4_vs_base8/hierarchical_pages_seeds"
W11 = "within_operator_decomposition/grpo1_vs_base1/hierarchical_pages_seeds"
ST = "validity_stages_by_budget"
NA = "normalized_advantages/per_operator"

VE = "validity_effectiveness/rl_p4a"
RS = "reward_signal"
B8 = "DEV/{op}/best_of_n/v2/8/{sel}/strict_rate_vs_random_vb"


def C(cid, finding, text, path, key, expected, tol=None, status="", derive=None):
    """One claim. ``tol`` defaults to half a unit in the last written digit of ``expected``."""
    if tol is None:
        s = repr(float(expected))
        dec = len(s.split(".")[1]) if "." in s and not s.endswith(".0") else 0
        tol = 0.5 * 10 ** (-dec) + 1e-9
    return {"id": cid, "finding": finding, "text": text, "artifact": path, "key": key, "expected": expected,
            "tol": tol, "status": status, "derive": derive}


def ci(cid, finding, text, path, key, lo, hi, status=""):
    return [C(cid + "/lo", finding, text + " (CI low)", path, key + "/0", lo, status=status),
            C(cid + "/hi", finding, text + " (CI high)", path, key + "/1", hi, status=status)]


def diff(path, a, b, scale=1.0):
    return lambda get: scale * (get(path, a) - get(path, b))


REGISTRY: list[dict] = [
    # ---------------------------------------------------------------- F1 validity gains
    C("1.1", "F1", "VE GRPO@4 - original@8, seed mean, pp", P4A, "multi_seed/primary_hierarchical/mean_diff_pp", 6.78,
      status="PR C HO AUTO"),
    *ci("1.1ci", "F1", "VE primary hierarchical CI", P4A, "multi_seed/primary_hierarchical/ci95_pp", 3.61, 9.95, "PR C"),
    C("1.1a", "F1", "VE GRPO@4 rate, seed mean", P4A, "multi_seed/primary_hierarchical/per_seed_rate/0", 0.4641),
    C("1.1b", "F1", "VE original@8 rate", P4A, "multi_seed/primary_hierarchical/base_rate", 0.3863),
    C("1.1c", "F1", "seed s11 primary diff pp", P4A, "per_seed/s11/primary/diff_pp", 7.78),
    C("1.1d", "F1", "seed s22 primary diff pp", P4A, "per_seed/s22/primary/diff_pp", 6.32),
    C("1.1e", "F1", "seed s33 primary diff pp", P4A, "per_seed/s33/primary/diff_pp", 6.24),
    C("1.1f", "F1", "seed SD pp", P4A, "multi_seed/primary_hierarchical/seed_sd_pp", 0.86),
    C("1.1g", "F1", "relative gain (point)", P4A, "multi_seed/primary_hierarchical/mean_relative", 0.1755),
    C("1.1h", "F1", "relative gain CI low (does not support >= 10%)", P4A, "multi_seed/primary_hierarchical/relative_ci95/0",
      0.0888),
    C("1.1i", "F1", "G-P4a PASS", P4A, "gate/PASS", True, tol=0, status="PR C"),
    C("1.2", "F1", "RL-P3b registered B06 - B03 pp", P3B, "primary/diff_pp", 5.90, status="PR C HO"),
    *ci("1.2ci", "F1", "RL-P3b registered CI", P3B, "primary/ci95_pp", 2.58, 9.15),
    C("1.2r", "F1", "RL-P3a adapter, single-cache re-analysis (D073) pp", P4A, "per_seed/p3a/primary/diff_pp", 6.41,
      status="PH re-analysis"),
    *ci("1.2rci", "F1", "re-analysis CI", P4A, "per_seed/p3a/primary/ci95_pp", 3.00, 9.78),
    C("1.3", "F1", "held-out validity GRPO@1 - original@1, seed mean, pp", DEC,
      f"{VE}/grpo1_vs_base1/hierarchical/delta_validity_pp/est", 19.94, status="PH HO AUTO"),
    *ci("1.3ci", "F1", "validity @1 hierarchical CI", DEC, f"{VE}/grpo1_vs_base1/hierarchical/delta_validity_pp/ci95",
        16.14, 23.74, "PH"),
    C("1.3b", "F1", "held-out validity GRPO@4 - original@8 pp", DEC,
      f"{VE}/grpo4_vs_base8/hierarchical/delta_validity_pp/est", 13.05, status="PH"),
    *ci("1.3bci", "F1", "validity @4 vs @8 hierarchical CI", DEC,
        f"{VE}/grpo4_vs_base8/hierarchical/delta_validity_pp/ci95", 8.60, 17.44, "PH"),
    C("1.3c", "F1", "RL-P3b validity B04 - B00 pp", DEC,
      "validity_effectiveness/rl_p3b/B04_minus_B00/overall/delta_validity_pp/est", 22.48, status="PH"),
    *ci("1.3cci", "F1", "RL-P3b validity @1 CI", DEC,
        "validity_effectiveness/rl_p3b/B04_minus_B00/overall/delta_validity_pp/ci95", 19.37, 25.66, "PH"),
    C("1.3d", "F1", "validity part of the VE gain @4 vs @8 pp (Shapley)", DEC,
      f"{VE}/grpo4_vs_base8/hierarchical/ve_validity_part_pp/est", 8.08, status="PH"),
    C("1.3e", "F1", "effect-given-valid part of the VE gain @4 vs @8 pp", DEC,
      f"{VE}/grpo4_vs_base8/hierarchical/ve_effect_given_valid_part_pp/est", -1.30, status="PH"),
    C("1.3f", "F1", "validity share of the VE gain @4 vs @8", DEC,
      f"{VE}/grpo4_vs_base8/hierarchical/validity_share_of_delta_ve/est", 1.1915, status="PH"),
    *ci("1.3fci", "F1", "validity share CI", DEC, f"{VE}/grpo4_vs_base8/hierarchical/validity_share_of_delta_ve/ci95",
        0.833, 1.9134, "PH"),
    C("1.4", "F1", "format-invalid GRPO@1 - original@1 pp", DEC,
      f"{VE}/grpo1_vs_base1/hierarchical/delta_format_invalid_pp/est", -15.95, status="PH"),
    *ci("1.4ci", "F1", "format-invalid @1 CI", DEC, f"{VE}/grpo1_vs_base1/hierarchical/delta_format_invalid_pp/ci95",
        -19.86, -12.21, "PH"),
    # D108: validity split into format / deterministic / judge stages (post hoc, descriptive)
    C("1.10a", "F1", "format stage part of the validity gain @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_format_valid_pp/est", 8.86, status="PH D108"),
    *ci("1.10aci", "F1", "format stage part CI", DEC,
        f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_format_valid_pp/ci95", 6.79, 11.03, "PH"),
    C("1.10b", "F1", "deterministic-check stage part of the validity gain @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_deterministic_given_format_pp/est", 11.07,
      status="PH D108"),
    *ci("1.10bci", "F1", "deterministic stage part CI", DEC,
        f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_deterministic_given_format_pp/ci95", 8.33, 13.68,
        "PH"),
    C("1.10c", "F1", "LLM-judge stage part of the validity gain @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_judge_given_deterministic_pp/est", 0.0, tol=0.05,
      status="PH D108"),
    *ci("1.10cci", "F1", "LLM-judge stage part CI", DEC,
        f"{VE}/validity_stages/grpo1_vs_base1/overall/validity_part_judge_given_deterministic_pp/ci95", -1.03, 1.02,
        "PH"),
    C("1.10d", "F1", "judge pass rate given deterministic checks, original", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/base/judge_given_deterministic", 0.9203),
    C("1.10e", "F1", "judge pass rate given deterministic checks, GRPO seed mean", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/arm_seed_mean/judge_given_deterministic", 0.9203),
    *ci("1.10fci", "F1", "judge-stage pass-rate difference CI pp", DEC,
        f"{VE}/validity_stages/grpo1_vs_base1/overall/delta_judge_given_deterministic_pp/ci95", -1.92, 1.94, "PH"),
    C("1.10g", "F1", "deterministic pass rate given format, original", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/base/deterministic_given_format", 0.5353),
    C("1.10h", "F1", "deterministic pass rate given format, GRPO seed mean", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/arm_seed_mean/deterministic_given_format", 0.6725),
    C("1.10i", "F1", "SHN off-topic rule failure rate, original (format-valid)", DEC,
      f"{VE}/validity_stages/deterministic_reasons/base/semantic_hard_negative/fail_rate/off_topic", 0.3436),
    C("1.10j", "F1", "SHN length rule failure rate, original", DEC,
      f"{VE}/validity_stages/deterministic_reasons/base/semantic_hard_negative/fail_rate/length_out_of_range", 0.2053),
    C("1.10k", "F1", "partial length-ratio rule failure rate, original", DEC,
      f"{VE}/validity_stages/deterministic_reasons/base/partial_evidence/fail_rate/length_ratio_out_of_range", 0.3926),
    C("1.10l", "F1", "partial answer-leak rate, original", DEC,
      f"{VE}/validity_stages/deterministic_reasons/base/partial_evidence/fail_rate/answer_present", 0.2),
    C("1.10m", "F1", "partial answer-leak rate, s11", DEC,
      f"{VE}/validity_stages/deterministic_reasons/s11/partial_evidence/fail_rate/answer_present", 0.2131),
    # D109: stage split per operator
    C("1.10n", "F1", "conflict: format part of the automated-validity gain @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/conflict_evidence/validity_part_format_valid_pp/est", 22.56,
      status="PH D109"),
    C("1.10o", "F1", "partial: rules part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/partial_evidence/validity_part_deterministic_given_format_pp/est",
      11.68, status="PH D109"),
    C("1.10p", "F1", "partial: format part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/partial_evidence/validity_part_format_valid_pp/est", 7.72,
      status="PH D109"),
    C("1.10q", "F1", "SHN: rules part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/semantic_hard_negative/validity_part_deterministic_given_format_pp/est",
      16.8, status="PH D109"),
    C("1.10r", "F1", "conflict: judge part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/conflict_evidence/validity_part_judge_given_deterministic_pp/est",
      0.54, status="PH D109"),
    C("1.10s", "F1", "automated validity among parseable outputs, GRPO - original (equal operator weights) pp",
      "reports/paper3/annotation_power.json", "d109_validity_first/automated_delta_parseable_pp", 10.51,
      status="PH D109"),
    C("1.5c", "F1", "VE conflict pp", P4A, "multi_seed/per_operator/conflict_evidence/mean_diff_pp", 12.48),
    *ci("1.5cci", "F1", "VE conflict CI", P4A, "multi_seed/per_operator/conflict_evidence/ci95_pp", 7.91, 17.28),
    C("1.5p", "F1", "VE partial pp", P4A, "multi_seed/per_operator/partial_evidence/mean_diff_pp", 5.64),
    *ci("1.5pci", "F1", "VE partial CI", P4A, "multi_seed/per_operator/partial_evidence/ci95_pp", 1.28, 10.25),
    C("1.5s", "F1", "VE SHN (lenient) pp", P4A, "multi_seed/per_operator/semantic_hard_negative/mean_diff_pp", 2.22),
    *ci("1.5sci", "F1", "VE SHN CI", P4A, "multi_seed/per_operator/semantic_hard_negative/ci95_pp", -3.39, 7.94),
    C("1.6", "F1", "strict VE pp (2 of 3 held-out retrievers)", P4A,
      "multi_seed/primary_strict_hierarchical/mean_diff_pp", 7.35, status="PR secondary"),
    *ci("1.6ci", "F1", "strict VE CI", P4A, "multi_seed/primary_strict_hierarchical/ci95_pp", 4.18, 10.42),
    C("1.7", "F1", "GRPO@1 - original@8 pp", P4A, "multi_seed/by_N_vs_base_8/1/mean_diff_pp", -4.71),
    *ci("1.10ci", "F1", "GRPO@1 - original@8 CI", P4A, "multi_seed/by_N_vs_base_8/1/ci95_pp", -7.80, -1.68),
    C("1.8", "F1", "RL-P3a GRPO@1 - original@8 pp (gate 2 NO-GO)", P3A, "comparisons/B04_vs_B03/diff_pp", -3.6,
      status="PR X DEV"),
    *ci("1.8ci", "F1", "RL-P3a gate-2 CI", P3A, "comparisons/B04_vs_B03/ci95_pp", -8.05, 0.76),
    C("1.8b", "F1", "RL-P3a GRPO - original prompt @1 pp", P3A, "comparisons/B04_vs_B01/diff_pp", 12.12),
    C("1.9", "F1", "leakage s33@4 - original@8 pp", P4A, "", 4.62,
      derive=diff(P4A, "table/s33@4/answer_present", "table/base@8/answer_present", 100)),
    C("1.9b", "F1", "max KL over 10-step windows (s11)", "reports/rl_p4a/curves.json", "seeds/s11/curves/kl/175/1", 0.436),
    # ---------------------------------------------------------------- F2 reward-signal imbalance
    C("2.1c", "F2", "validity-tier share, conflict (pooled)", P4R1, "B_training_groups/conflict_evidence/validity_tier_share",
      0.969, status="PH X DEV AUTO"),
    C("2.1p", "F2", "validity-tier share, partial", P4R1, "B_training_groups/partial_evidence/validity_tier_share", 0.985),
    C("2.1s", "F2", "validity-tier share, SHN", P4R1, "B_training_groups/semantic_hard_negative/validity_tier_share", 0.990),
    C("2.1ce", "F2", "effect share, conflict", P4R1,
      "B_training_groups/conflict_evidence/effect_share_of_within_group_variance", 0.0181),
    C("2.1pe", "F2", "effect share, partial", P4R1,
      "B_training_groups/partial_evidence/effect_share_of_within_group_variance", 0.0083),
    C("2.1se", "F2", "effect share, SHN", P4R1,
      "B_training_groups/semantic_hard_negative/effect_share_of_within_group_variance", 0.0026),
    C("2.1r", "F2", "recomputed validity-tier share, conflict", DEC, f"{RS}/conflict_evidence/validity_tier_share/est",
      0.9693),
    *ci("2.1rci", "F2", "validity-tier share conflict, prompt-cluster CI", DEC,
        f"{RS}/conflict_evidence/validity_tier_share/ci95", 0.9639, 0.9739),
    *ci("2.1reci", "F2", "effect share conflict, prompt-cluster CI", DEC, f"{RS}/conflict_evidence/effect_share/ci95",
        0.0148, 0.0219),
    C("2.1z", "F2", "share of conflict groups with zero reward variance", DEC,
      f"{RS}/conflict_evidence/share_groups_zero_reward_variance", 0.184),
    C("2.2c", "F2", "RL-P4R8 R0 validity share, conflict (mean over mixed groups)", P4R8,
      "DEV/conflict_evidence/learnability/validity_vs_effectiveness/R0/between_validity_share_mean", 0.966),
    C("2.2p", "F2", "RL-P4R8 R0 validity share, partial", P4R8,
      "DEV/partial_evidence/learnability/validity_vs_effectiveness/R0/between_validity_share_mean", 0.973),
    C("2.2c1", "F2", "RL-P4R8 R1 validity share, conflict", P4R8,
      "DEV/conflict_evidence/learnability/validity_vs_effectiveness/R1/between_validity_share_mean", 0.979),
    C("2.2p1", "F2", "RL-P4R8 R1 validity share, partial", P4R8,
      "DEV/partial_evidence/learnability/validity_vs_effectiveness/R1/between_validity_share_mean", 0.981),
    C("2.3", "F2", "single-evaluator MiniMax effect share (C5), conflict", P4R2,
      "conflict_evidence/learning_signal/minimax|C5_misled_v2_order_sensitive/effect_share_of_within_group_reward_variance",
      0.0398, status="X DEV AUTO"),
    C("2.4c", "F2", "R_sep effect share, conflict, low end (calibration)", P4R3,
      "conflict_evidence/results/R_sep|train_single_order(R0)/effect_share_of_within_group_variance", 0.337),
    C("2.4c2", "F2", "R_sep effect share, conflict, high end (calibration)", P4R3,
      "conflict_evidence/results/R_sep|panel_orig_avg/effect_share_of_within_group_variance", 0.555),
    C("2.4p", "F2", "R_sep effect share, partial, low end (calibration)", P4R3,
      "partial_evidence/results/R_sep|train_r0_rule(R0)/effect_share_of_within_group_variance", 0.218),
    C("2.4p2", "F2", "R_sep effect share, partial, high end (calibration)", P4R3,
      "partial_evidence/results/R_sep|panel_p1_strict/effect_share_of_within_group_variance", 0.301),
    # ---------------------------------------------------------------- F3 effectiveness and reproducibility
    C("3.1", "F3", "effect given valid GRPO@4 - original@8 pp", DEC,
      f"{VE}/grpo4_vs_base8/hierarchical/delta_effect_given_valid_pp/est", -1.89, status="PH HO AUTO"),
    *ci("3.1ci", "F3", "effect given valid @4 vs @8 hierarchical CI", DEC,
        f"{VE}/grpo4_vs_base8/hierarchical/delta_effect_given_valid_pp/ci95", -5.86, 2.04, "PH"),
    # D108: contrary evidence, semantic hard negatives (retrieval-based effect)
    C("3.1s", "F3", "SHN effect given valid GRPO@1 - original@1 pp (lenient metric)", DEC,
      f"{VE}/grpo1_vs_base1/per_operator/semantic_hard_negative/delta_effect_given_valid_pp/est", 1.44,
      status="PH D108 contrary"),
    *ci("3.1sci", "F3", "SHN lenient E|V @1 CI", DEC,
        f"{VE}/grpo1_vs_base1/per_operator/semantic_hard_negative/delta_effect_given_valid_pp/ci95", 0.26, 2.73, "PH"),
    C("3.1sb", "F3", "SHN lenient effect-given-valid rate, original @1 (near ceiling)", DEC,
      f"{VE}/grpo1_vs_base1/per_operator/semantic_hard_negative/base/EV", 0.9545),
    C("3.1ss", "F3", "SHN effect given valid @1 pp, strict metric (>= 2 of 3 retrievers)", DEC,
      f"{VE}/shn_strict_effect_sensitivity/grpo1_vs_base1/delta_effect_given_valid_pp/est", 4.97,
      status="PH D108 contrary"),
    *ci("3.1ssci", "F3", "SHN strict E|V @1 CI", DEC,
        f"{VE}/shn_strict_effect_sensitivity/grpo1_vs_base1/delta_effect_given_valid_pp/ci95", 0.96, 9.19, "PH"),
    C("3.1ssb", "F3", "SHN strict effect-given-valid rate, original @1", DEC,
      f"{VE}/shn_strict_effect_sensitivity/grpo1_vs_base1/base/EV", 0.2519),
    C("3.1ss4", "F3", "SHN strict E|V GRPO@4 - original@8 pp (inconclusive)", DEC,
      f"{VE}/shn_strict_effect_sensitivity/grpo4_vs_base8/delta_effect_given_valid_pp/est", 4.78, status="PH"),
    *ci("3.1ss4ci", "F3", "SHN strict E|V @4 vs @8 CI", DEC,
        f"{VE}/shn_strict_effect_sensitivity/grpo4_vs_base8/delta_effect_given_valid_pp/ci95", -2.01, 11.3, "PH"),
    C("3.1b", "F3", "effect given valid GRPO@1 - original@1 pp", DEC,
      f"{VE}/grpo1_vs_base1/hierarchical/delta_effect_given_valid_pp/est", -1.04, status="PH"),
    *ci("3.1bci", "F3", "effect given valid @1 CI", DEC,
        f"{VE}/grpo1_vs_base1/hierarchical/delta_effect_given_valid_pp/ci95", -4.23, 2.23, "PH"),
    C("3.1c", "F3", "RL-P3b effect given valid B06 - B03 pp", DEC,
      "validity_effectiveness/rl_p3b/B06_minus_B03/overall/delta_effect_given_valid_pp/est", -4.48, status="PH"),
    *ci("3.1cci", "F3", "RL-P3b effect given valid CI", DEC,
        "validity_effectiveness/rl_p3b/B06_minus_B03/overall/delta_effect_given_valid_pp/ci95", -8.34, -0.71, "PH"),
    C("3.2a", "F3", "training vs held-out evaluator kappa, conflict, original model", OPD,
      "base/conflict_evidence/reader_agreement/cohens_kappa", -0.0355, status="X HO"),
    C("3.2b", "F3", "training vs held-out evaluator kappa, partial, original model", OPD,
      "base/partial_evidence/reader_agreement/cohens_kappa", 0.4821),
    C("3.2c", "F3", "training evaluator partial effect, original model", OPD,
      "base/partial_evidence/reader_agreement/train_reader_effect", 0.4712),
    C("3.2d", "F3", "held-out evaluator partial effect, original model", OPD,
      "base/partial_evidence/reader_agreement/heldout_reader_effect", 0.2537),
    C("3.3c", "F3", "reference kappa (Kimi, MiniMax), conflict, calibration", P4R, "calib/conflict_evidence/primary/kappa",
      0.2724, status="PR C DEV AUTO; G-P4R-1 FAIL"),
    *ci("3.3cci", "F3", "reference kappa conflict CI", P4R, "calib/conflict_evidence/primary/ci", 0.1411, 0.3979),
    C("3.3p", "F3", "reference kappa partial, calibration", P4R, "calib/partial_evidence/primary/kappa", 0.3995),
    C("3.3cv", "F3", "reference kappa conflict, validation", P4R, "valid/conflict_evidence/primary/kappa", 0.3659),
    C("3.3pv", "F3", "reference kappa partial, validation", P4R, "valid/partial_evidence/primary/kappa", 0.4456),
    C("3.4c", "F3", "Fleiss kappa conflict C1 (calibration)", P4R2,
      "conflict_evidence/definitions/C1_registered/fleiss_binary/kappa", 0.1241, status="X DEV AUTO"),
    C("3.4c5", "F3", "Fleiss kappa conflict C5 (calibration)", P4R2,
      "conflict_evidence/definitions/C5_misled_v2_order_sensitive/fleiss_binary/kappa", 0.2216),
    C("3.4p", "F3", "Fleiss kappa partial P1 (calibration)", P4R2,
      "partial_evidence/definitions/P1_strict/fleiss_binary/kappa", 0.4832),
    C("3.4pv", "F3", "Fleiss kappa partial P1 (validation)", P4R2V,
      "partial_evidence/definitions/P1_strict/fleiss_binary/kappa", 0.4835),
    C("3.5", "F3", "conflict reads that flip with passage order (calibration)", P4R4,
      "conflict_evidence/summary/position_dependent_share", 0.3849, status="X DEV"),
    C("3.5v", "F3", "conflict reads that flip with passage order (validation)", P4R4V,
      "conflict_evidence/summary/position_dependent_share", 0.3992),
    C("3.6", "F3", "rank-relevant item share, conflict (calibration)", P4R4,
      "conflict_evidence/summary/item_share_of_rank_relevant_variance", 0.4477),
    C("3.6v", "F3", "rank-relevant item share, conflict (validation)", P4R4V,
      "conflict_evidence/summary/item_share_of_rank_relevant_variance", 0.4083),
    C("3.6t", "F3", "training-evaluator transferable selection gain, conflict 'contains'", P4R4,
      "conflict_evidence/leave_one_reader_out_selection/contains/gemma4b/mean_gain_over_random", 0.0106),
    C("3.7", "F3", "R0 conflict AUC vs panel strict (calibration): no better than chance", P4R3,
      "conflict_evidence/results/R0|train_single_order(R0)/auc_vs_panel_strict", 0.4248),
    C("3.7v", "F3", "R0 conflict AUC vs panel strict (validation)", P4R3V,
      "conflict_evidence/results/R0|train_single_order(R0)/auc_vs_panel_strict", 0.583),
    C("3.8", "F3", "between-question share of conflict outcome variance (calibration)", P4R3,
      "conflict_evidence/diagnostics/between_question_share_of_variance(ICC)", 0.7823),
    # ---------------------------------------------------------------- F4 matcher refinement and controlled generation
    C("4.1c", "F4", "kappa(effective) v2 | registered, conflict", P4R8,
      "DEV/conflict_evidence/matcher_dependence/v2|registered/kappa_effective", 0.8921, status="X DEV AUTO"),
    C("4.1c4", "F4", "kappa(effective) v2 | v4, conflict", P4R8,
      "DEV/conflict_evidence/matcher_dependence/v2|v4/kappa_effective", 0.9649),
    C("4.1p", "F4", "kappa(effective) v2 | v4, partial", P4R8,
      "DEV/partial_evidence/matcher_dependence/v2|v4/kappa_effective", 0.7407),
    C("4.3c", "F4", "RL-P4R7 R1 - R0 concordance, conflict", P4R7,
      "reward/conflict_evidence/arms/R1-E0/ranking/T_main/d_concordance", -0.0014, status="PR C HO AUTO"),
    *ci("4.3cci", "F4", "RL-P4R7 conflict CI", P4R7, "reward/conflict_evidence/arms/R1-E0/ranking/T_main/d_concordance_ci",
        -0.0737, 0.071),
    C("4.3p", "F4", "RL-P4R7 R1 - R0 concordance, partial (inconclusive)", P4R7,
      "reward/partial_evidence/arms/R1-E0/ranking/T_main/d_concordance", 0.2188),
    *ci("4.3pci", "F4", "RL-P4R7 partial CI", P4R7, "reward/partial_evidence/arms/R1-E0/ranking/T_main/d_concordance_ci",
        -0.0217, 0.4365),
    C("4.3b", "F4", "RL-P4R7 best-of-N R1 - R0, conflict", P4R7,
      "reward/conflict_evidence/arms/R1-E0/best_of_n/T_main/d_best_of_n", 0.0025),
    C("4.4", "F4", "v4 partial agreement with AI-assisted labels", P4R7,
      "matcher/partial_evidence/random/v4/strict_accuracy", 0.8167, status="AI"),
    C("5.1c", "F4", "same-panel oracle gain, conflict (in-sample upper bound)", P4R8,
      B8.format(op="conflict_evidence", sel="PO_oracle"), 0.1166, status="PH X DEV"),
    C("5.1cx", "F4", "held-out selection XR2 gain, conflict", P4R8, "", 0.021,
      derive=lambda get: get(P4R8, "DEV/conflict_evidence/best_of_n/v2/8/XR2_heldout/strict_rate")
      - get(P4R8, "DEV/conflict_evidence/best_of_n/v2/8/random_valid/strict_rate")),
    C("5.1p", "F4", "same-panel oracle gain, partial", P4R8,
      "DEV/partial_evidence/best_of_n/v2/8/PO_oracle/strict_rate_vs_random_vb", 0.078),
    C("5.2", "F4", "distinct valid passages per group of 8, partial", P4R8,
      "DEV/partial_evidence/strategy/diversity_per_group/distinct", 2.44),
    C("5.3", "F4", "partial strategy eta^2", P4R8, "DEV/partial_evidence/strategy/eta2_strategy", 0.490),
    C("5.3n", "F4", "partial strategy eta^2 permutation null mean", P4R8,
      "DEV/partial_evidence/strategy/eta2_permutation_null_post_hoc/mean", 0.177),
    C("5.3c", "F4", "conflict strategy eta^2", P4R8, "DEV/conflict_evidence/strategy/eta2_strategy", 0.024),
    C("5.6", "F4", "RL-P4R9 A4 dXR2 (v2, primary)", P4R9, "comparisons/A4/primary_dxr2_v2_vb/mean", 0.0588,
      status="PR stage 1 DEV AUTO; inconclusive"),
    *ci("5.6ci", "F4", "A4 Bonferroni CI", P4R9, "comparisons/A4/primary_dxr2_v2_vb/ci_bonf3", 0.0198, 0.1029),
    C("5.6a1", "F4", "A1 dXR2", P4R9, "comparisons/A1/primary_dxr2_v2_vb/mean", 0.0285),
    C("5.6a3", "F4", "A3 dXR2", P4R9, "comparisons/A3/primary_dxr2_v2_vb/mean", 0.0349),
    C("5.6v4", "F4", "A4 dXR2 under the exploratory v4 target", P4R9, "comparisons/A4/dxr2_v4_vb/mean", 0.0167),
    *ci("5.6v4ci", "F4", "A4 v4 CI", P4R9, "comparisons/A4/dxr2_v4_vb/ci95", -0.0076, 0.0424),
    C("5.6g1", "F4", "A4 failed G1 (manipulation)", P4R9, "comparisons/A4/gates/g1_manipulation/pass", False, tol=0),
    C("5.6m", "F4", "A4 median target strategies of 8", P4R9,
      "comparisons/A4/gates/g1_manipulation/median_target_of_8", 5.0),
    C("5.6sd", "F4", "A4 paired SD of dXR2", P4R9, "comparisons/A4/primary_dxr2_v2_vb/sd", 0.2171),
    C("5.6o", "F4", "frozen outcome when no arm passes", P4R9, "interpretation_if_no_arm_passes", "inconclusive", tol=0),
    # ---------------------------------------------------------------- D110 manuscript additions
    *ci("1.3dci", "F1", "validity part of the VE gain @4 vs @8, CI", DEC,
        f"{VE}/grpo4_vs_base8/hierarchical/ve_validity_part_pp/ci95", 5.33, 10.87, "PH D110"),
    *ci("1.3eci", "F1", "effect-given-valid part of the VE gain @4 vs @8, CI", DEC,
        f"{VE}/grpo4_vs_base8/hierarchical/ve_effect_given_valid_part_pp/ci95", -3.94, 1.37, "PH D110"),
    C("1.10t", "F1", "format pass rate, original @1", DEC, f"{VE}/validity_stages/grpo1_vs_base1/overall/base/format_valid",
      0.7964, status="PH D110"),
    C("1.10u", "F1", "format pass rate, GRPO seed mean @1", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/arm_seed_mean/format_valid", 0.9559, status="PH D110"),
    C("1.10v", "F1", "automated validity, original @1", DEC, f"{VE}/validity_stages/grpo1_vs_base1/overall/base/validity",
      0.3923, status="PH D110"),
    C("1.10w", "F1", "automated validity, GRPO seed mean @1", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/overall/arm_seed_mean/validity", 0.5917, status="PH D110"),
    C("1.10x", "F1", "conflict: automated-validity gain @1 pp", DEC,
      f"{VE}/grpo1_vs_base1/per_operator/conflict_evidence/delta_validity_pp/est", 23.87, status="PH D110"),
    C("1.10y", "F1", "SHN: format part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/semantic_hard_negative/validity_part_format_valid_pp/est",
      0.20, status="PH D110"),
    C("1.10z", "F1", "partial: judge part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/partial_evidence/validity_part_judge_given_deterministic_pp/est",
      -0.35, status="PH D110"),
    C("1.10zs", "F1", "SHN: judge part @1 pp", DEC,
      f"{VE}/validity_stages/grpo1_vs_base1/per_operator/semantic_hard_negative/validity_part_judge_given_deterministic_pp/est",
      -0.09, status="PH D110"),
    C("3.1pc", "F3", "conflict effect given valid @1 pp", DEC,
      f"{VE}/grpo1_vs_base1/per_operator/conflict_evidence/delta_effect_given_valid_pp/est", -1.46, status="PH D110"),
    *ci("3.1pcci", "F3", "conflict effect given valid @1 CI", DEC,
        f"{VE}/grpo1_vs_base1/per_operator/conflict_evidence/delta_effect_given_valid_pp/ci95", -6.32, 3.57, "PH D110"),
    C("3.1pp", "F3", "partial effect given valid @1 pp", DEC,
      f"{VE}/grpo1_vs_base1/per_operator/partial_evidence/delta_effect_given_valid_pp/est", 2.20, status="PH D110"),
    *ci("3.1ppci", "F3", "partial effect given valid @1 CI", DEC,
        f"{VE}/grpo1_vs_base1/per_operator/partial_evidence/delta_effect_given_valid_pp/ci95", -4.94, 9.61, "PH D110"),
    C("3.2r", "F3", "training vs held-out evaluator kappa, conflict, max over original and seeds", OPD, "", 0.017,
      derive=lambda get: max(get(OPD, f"{m}/conflict_evidence/reader_agreement/cohens_kappa")
                             for m in ("base", "s11", "s22", "s33"))),
    C("3.5lo", "F3", "same-evaluator order concordance, conflict, min over 7 evaluators", P4R8, "", 0.494,
      derive=lambda get: min(v["concordance"] for v in get(P4R8, "DEV/conflict_evidence/learnability/order_x_order_v2").values())),
    C("3.5hi", "F3", "same-evaluator order concordance, conflict, max over 7 evaluators", P4R8, "", 0.592,
      derive=lambda get: max(v["concordance"] for v in get(P4R8, "DEV/conflict_evidence/learnability/order_x_order_v2").values())),
    C("2.1zp", "F2", "share of partial groups with zero reward variance", DEC,
      f"{RS}/partial_evidence/share_groups_zero_reward_variance", 0.374, status="PH D110"),
    C("2.1zs", "F2", "share of SHN groups with zero reward variance", DEC,
      f"{RS}/semantic_hard_negative/share_groups_zero_reward_variance", 0.120, status="PH D110"),
    C("5.1px", "F4", "held-out selection XR2 gain, partial", P4R8, "", 0.039,
      derive=lambda get: get(P4R8, "DEV/partial_evidence/best_of_n/v2/8/XR2_heldout/strict_rate")
      - get(P4R8, "DEV/partial_evidence/best_of_n/v2/8/random_valid/strict_rate")),
    C("J.1", "App", "validity-only Neyman design: validity items", ANN, f"{ANF}/validity_items", 606, status="plan D109"),
    C("J.2", "App", "validity-only design: CI half-width, H1, deff 1.25, pp", ANN,
      f"{ANF}/scenarios/H1_semantic_gain_close_to_automated/deff=1.25/ci95_halfwidth_pp", 4.18),
    C("J.3", "App", "validity-only design: max CI half-width over scenarios, deff 1.25, pp", ANN,
      f"{ANF}/max_halfwidth_deff125_pp", 6.79),
    C("J.4", "App", "validity-only design: power to exclude 0 under H1", ANN,
      f"{ANF}/scenarios/H1_semantic_gain_close_to_automated/deff=1.25/power_excludes_0", 0.994),
    C("J.5", "App", "validity-only design: power to detect departure from automated gain under H3", ANN,
      f"{ANF}/scenarios/H3_no_semantic_gain_rules_reject_valid/deff=1.25/power_detects_departure_from_automated", 0.902),
    C("J.6", "App", "validity-only design: person-hours", ANN, f"{ANF}/person_hours", 37.8),
    *ci("J.7", "App", "validity-only design: cost range USD", ANN, f"{ANF}/cost_usd_range", 950.0, 1700.0),
    C("J.8", "App", "D108 reduced design: max CI half-width, deff 1.25, pp", ANN,
      "d109_validity_first/designs/A_reduced_both_D108/max_halfwidth_deff125_pp", 12.56),
    *ci("I.1", "App", "VE @4 vs @8, question-cluster bootstrap CI (sensitivity)", DEC,
        f"{VE}/grpo4_vs_base8/question_cluster_sensitivity/delta_ve_pp/ci95", 3.99, 9.66, "PH D110"),
    *ci("I.2", "App", "effect given valid @4 vs @8, question-cluster bootstrap CI (sensitivity)", DEC,
        f"{VE}/grpo4_vs_base8/question_cluster_sensitivity/delta_effect_given_valid_pp/ci95", -5.50, 1.81, "PH D110"),
    *ci("I.3", "App", "validity @4 vs @8, question-cluster bootstrap CI (sensitivity)", DEC,
        f"{VE}/grpo4_vs_base8/question_cluster_sensitivity/delta_validity_pp/ci95", 8.80, 17.09, "PH D110"),
    # ---------------------------------------------------------------- D112 re-analysis (post hoc)
    C("R.0q", "D112", "distinct questions in the replication set", RE, "question_structure_check/distinct_question_ids",
      195, status="PH"),
    C("R.0p", "D112", "questions spanning more than one page", RE,
      "question_structure_check/questions_in_more_than_one_page", 0, status="PH"),
    C("R.1v", "D112", "within-operator validity part @4 vs @8, pp", RE, f"{W48}/within_operator/validity_part_pp/est",
      4.94, status="PH HO AUTO"),
    *ci("R.1vci", "D112", "within-operator validity part @4 vs @8", RE, f"{W48}/within_operator/validity_part_pp/ci95",
        2.65, 7.22, "PH HO AUTO"),
    C("R.1e", "D112", "within-operator effectiveness part @4 vs @8, pp", RE,
      f"{W48}/within_operator/effectiveness_part_pp/est", 1.84, status="PH HO AUTO"),
    *ci("R.1eci", "D112", "within-operator effectiveness part @4 vs @8", RE,
        f"{W48}/within_operator/effectiveness_part_pp/ci95", -0.43, 4.08, "PH HO AUTO"),
    C("R.1s", "D112", "within-operator validity share @4 vs @8", RE, f"{W48}/within_operator/validity_share/est",
      0.73, status="PH HO AUTO"),
    C("R.1id", "D112", "decomposition identity max abs error", RE, f"{W48}/identity_check_max_abs_error", 0.0,
      tol=1e-12, status="PH"),
    C("R.2c", "D112", "pooled dE|V composition change @4 vs @8, pp", RE,
      f"{W48}/composition/pooled_delta_effect_composition_pp/est", -4.61, status="PH HO AUTO"),
    *ci("R.2cci", "D112", "pooled dE|V composition change @4 vs @8", RE,
        f"{W48}/composition/pooled_delta_effect_composition_pp/ci95", -6.55, -2.82, "PH HO AUTO"),
    C("R.2w", "D112", "pooled dE|V within-operator change @4 vs @8, pp", RE,
      f"{W48}/composition/pooled_delta_effect_within_pp/est", 2.71, status="PH HO AUTO"),
    C("R.2pc", "D112", "conflict dE|V @4 vs @8, pp", RE,
      f"{W48}/per_operator/conflict_evidence/delta_effect_given_valid_pp/est", 4.17, status="PH HO AUTO"),
    C("R.2pp", "D112", "partial dE|V @4 vs @8, pp", RE,
      f"{W48}/per_operator/partial_evidence/delta_effect_given_valid_pp/est", 0.64, status="PH HO AUTO"),
    C("R.2ps", "D112", "SHN dE|V @4 vs @8 (lenient), pp", RE,
      f"{W48}/per_operator/semantic_hard_negative/delta_effect_given_valid_pp/est", 2.86, status="PH HO AUTO X"),
    *ci("R.2psci", "D112", "SHN dE|V @4 vs @8 (lenient)", RE,
        f"{W48}/per_operator/semantic_hard_negative/delta_effect_given_valid_pp/ci95", 0.11, 6.01, "PH HO AUTO X"),
    C("R.2pib", "D112", "SHN share of valid picks, original@8", RE,
      f"{W48}/per_operator/semantic_hard_negative/valid_share_pi/base", 0.454, status="PH"),
    C("R.2pia", "D112", "SHN share of valid picks, GRPO@4", RE,
      f"{W48}/per_operator/semantic_hard_negative/valid_share_pi/grpo", 0.374, status="PH"),
    C("R.3v", "D112", "within-operator validity part @1 vs @1, pp", RE, f"{W11}/within_operator/validity_part_pp/est",
      10.74, status="PH HO AUTO"),
    C("R.3e", "D112", "within-operator effectiveness part @1 vs @1, pp", RE,
      f"{W11}/within_operator/effectiveness_part_pp/est", 0.26, status="PH HO AUTO"),
    *ci("R.3eci", "D112", "within-operator effectiveness part @1 vs @1", RE,
        f"{W11}/within_operator/effectiveness_part_pp/ci95", -0.97, 1.49, "PH HO AUTO"),
    *ci("R.4qci", "D112", "within-operator effectiveness part @4 vs @8, 195-question bootstrap", RE,
        "within_operator_decomposition/grpo4_vs_base8/questions_seeds/within_operator/effectiveness_part_pp/ci95",
        -0.31, 3.95, "PH"),
    C("R.4lo", "D112", "effectiveness part @4 vs @8 without SHN, pp", RE,
      "within_operator_decomposition/grpo4_vs_base8/weight_sensitivity/leave_out_semantic_hard_negative/"
      "effectiveness_part_pp/est", 1.56, status="PH"),
    C("R.5f1", "D112", "format part of dV @1 vs @1, pp", RE,
      f"{ST}/grpo1_vs_base1/overall/validity_part_format_valid_pp/est", 8.86, status="PH HO AUTO"),
    C("R.5r1", "D112", "rules part of dV @1 vs @1, pp", RE,
      f"{ST}/grpo1_vs_base1/overall/validity_part_deterministic_given_format_pp/est", 11.07, status="PH HO AUTO"),
    C("R.5j1", "D112", "judges part of dV @1 vs @1, pp", RE,
      f"{ST}/grpo1_vs_base1/overall/validity_part_judge_given_deterministic_pp/est", 0.00, status="PH HO AUTO"),
    C("R.5f4", "D112", "format part of dV @4 vs @8, pp", RE,
      f"{ST}/grpo4_vs_base8/overall/validity_part_format_valid_pp/est", 11.55, status="PH HO AUTO"),
    C("R.5r4", "D112", "rules part of dV @4 vs @8, pp", RE,
      f"{ST}/grpo4_vs_base8/overall/validity_part_deterministic_given_format_pp/est", 1.99, status="PH HO AUTO"),
    C("R.5j4", "D112", "judges part of dV @4 vs @8, pp", RE,
      f"{ST}/grpo4_vs_base8/overall/validity_part_judge_given_deterministic_pp/est", -0.49, status="PH HO AUTO"),
    C("R.5b1", "D112", "original rules pass rate given format @1", RE,
      f"{ST}/stage_levels_by_budget/base@1/deterministic_given_format", 0.5353, status="PH"),
    C("R.5b8", "D112", "original rules pass rate given format @8", RE,
      f"{ST}/stage_levels_by_budget/base@8/deterministic_given_format", 0.7824, status="PH"),
    C("R.6ec", "D112", "normalized effect share, conflict", RE, f"{NA}/conflict_evidence/normalized_energy_share/effect",
      0.1734, status="PH DEV AUTO"),
    C("R.6ep", "D112", "normalized effect share, partial", RE, f"{NA}/partial_evidence/normalized_energy_share/effect",
      0.1314, status="PH DEV AUTO"),
    C("R.6es", "D112", "normalized effect share, SHN", RE,
      f"{NA}/semantic_hard_negative/normalized_energy_share/effect", 0.1579, status="PH DEV AUTO"),
    C("R.6tc", "D112", "normalized tier share, conflict", RE, f"{NA}/conflict_evidence/normalized_energy_share/tier",
      0.4797, status="PH DEV AUTO"),
    C("R.6tp", "D112", "normalized tier share, partial", RE, f"{NA}/partial_evidence/normalized_energy_share/tier",
      0.6077, status="PH DEV AUTO"),
    C("R.6ts", "D112", "normalized tier share, SHN", RE, f"{NA}/semantic_hard_negative/normalized_energy_share/tier",
      0.5413, status="PH DEV AUTO"),
    C("R.6av", "D112", "normalized effect share in all-valid conflict groups", RE,
      f"{NA}/conflict_evidence/by_group_kind/all_valid/normalized_energy_share/effect", 0.3724, status="PH DEV AUTO"),
    C("R.6ty", "D112", "normalized type-correctness share, conflict", RE,
      f"{NA}/conflict_evidence/normalized_energy_share/type_correctness", 0.2373, status="PH DEV AUTO"),
    C("R.6vp", "D112", "partial groups with any effect variation among valid", RE,
      f"{NA}/partial_evidence/effect_varies_among_valid", 0.0878, status="PH DEV AUTO"),
    C("R.6rec", "D112", "reward reconstruction max abs error", RE,
      "normalized_advantages/reward_reconstruction_max_abs_error", 0.0, tol=1e-9, status="PH"),
    C("R.7nw", "D112", "lenient SHN effects with no held-out retriever win, original", RE,
      "shn_lenient_vs_strict/base/lenient_effective_share_with_no_heldout_retriever_win", 0.4976, status="PH HO AUTO"),
    C("R.7st", "D112", "strict SHN effect share of valid, original (all candidates)", RE,
      "shn_lenient_vs_strict/base/strict_effective_share_of_valid", 0.2519, status="PH HO AUTO"),
    C("R.8tc", "D112", "training-proxy effect | train-valid, conflict, GRPO - original, pp", RE,
      "training_proxy_and_truncation/training_proxy_effect_given_train_valid/conflict_evidence/delta_pp/est", 2.92,
      status="PH AUTO"),
    C("R.8tp", "D112", "training-proxy effect | train-valid, partial, GRPO - original, pp", RE,
      "training_proxy_and_truncation/training_proxy_effect_given_train_valid/partial_evidence/delta_pp/est", 4.74,
      status="PH AUTO"),
    C("R.9tr", "D112", "original conflict format failures truncated by length", RE,
      "training_proxy_and_truncation/format_failures/base/conflict_evidence/finish_reason_length", 0, status="PH"),
    C("R.9q", "D112", "original conflict format failures with an unescaped quote", RE,
      "training_proxy_and_truncation/format_failures/base/conflict_evidence/decode_error/"
      "unescaped double quote inside a string (quote parity before the error)", 514, status="PH"),
    C("R.A3", "D112", "A0 median target count (Figure A3 annotation)", RE,
      "figure_a3_provenance/A0/median_a4_target_count", 6.0, status="PR stage 1"),
    C("R.G", "D112", "Appendix G sampling seed", GM, "seed", 2467373847, tol=0, status="approved D112"),
    # ---------------------------------------------------------------- appendix
    C("A.P2", "App", "P2 Gate 2: routing gain in valid per $ (mean)", P2,
      "complementarity/all_tasks/task/crossfit_valid_per_usd/mean_gain", 0.051, status="PR"),
]


@lru_cache(maxsize=None)
def _load(path: str):
    return json.loads((HERE / path).read_text())


def get(path: str, key: str):
    v = _load(path)
    for k in key.split("/"):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def check(c: dict) -> dict:
    try:
        val = c["derive"](get) if c["derive"] else get(c["artifact"], c["key"])
    except (KeyError, IndexError, FileNotFoundError, TypeError) as e:
        return {"id": c["id"], "ok": False, "error": f"{type(e).__name__}: {e}"}
    if isinstance(c["expected"], (bool, str)) or isinstance(val, (bool, str)):
        ok = val == c["expected"]
    else:
        ok = abs(float(val) - float(c["expected"])) <= c["tol"]
    return {"id": c["id"], "ok": bool(ok), "value": val, "expected": c["expected"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("| id | finding | claim | artifact | key | value | status |\n|---|---|---|---|---|---|---|")
        for c in REGISTRY:
            key = c["key"] or "(derived)"
            print(f"| {c['id']} | {c['finding']} | {c['text']} | `{c['artifact']}` | `{key}` | {c['expected']} | "
                  f"{c['status']} |")
        return
    res = [check(c) for c in REGISTRY]
    bad = [r for r in res if not r["ok"]]
    out = {"claims": len(res), "failed": len(bad), "results": res,
           "artifacts": sorted({c["artifact"] for c in REGISTRY})}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + "\n")
    print(f"{len(res)} claims checked, {len(bad)} failed")
    for r in bad:
        print("  FAIL", r)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
