"""Paper 3 manuscript: figures and tables (D107). CPU only, offline, $0.

Reads committed JSON artifacts only (including ``reports/paper3/decomposition.json``) and writes

    reports/paper3/figures/fig<k>_<name>.{pdf,png}   publication figures
    reports/paper3/figures/fig<k>_<name>.csv         the plotted numbers (byte-stable; checked by the tests)
    reports/paper3/tables/T<k>_<name>.{md,tex}       manuscript tables
    reports/paper3/figures/palette_check.json        colour-vision check of the palette

    python scripts/paper3_figures.py            # build everything
    python scripts/paper3_figures.py --data     # CSV tables, Markdown / LaTeX tables and palette check only

Build rules (docs/PAPER3_FIGURE_TABLE_PLAN.md): one y-axis per panel; a 95% CI on every estimate; held-out vs
in-sample marked by marker style and label, never by colour alone; colours follow the entity (operator, model) in
every figure; the palette is checked for colour-vision deficiency below. Terminology: evaluator (D105).
PDFs are written without a creation date so that rebuilds differ only if the content does.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
from paper3_claims import get  # noqa: E402

FIG = HERE / "reports" / "paper3" / "figures"
TAB = HERE / "reports" / "paper3" / "tables"
DEC = "reports/paper3/decomposition.json"
P4A = "reports/rl_p4a/results.json"
P4R8 = "reports/rl_p4r8/analysis.json"
P4R9 = "reports/rl_p4r9/stage1_analysis.json"

OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
OP_LABEL = {"conflict_evidence": "Conflict", "partial_evidence": "Partial", "semantic_hard_negative": "SHN",
            "all": "All operators"}
# Entity colours (Okabe-Ito subset; checked below). Operators keep their colour in every figure.
COL = {"conflict_evidence": "#D55E00", "partial_evidence": "#0072B2", "semantic_hard_negative": "#009E73",
       "original": "#6E6E6E", "grpo": "#5E3C99", "ink": "#222222", "muted": "#8A8A8A", "grid": "#E4E4E4"}
PALETTE_SETS = {"operators": ["conflict_evidence", "partial_evidence", "semantic_hard_negative"],
                "models": ["original", "grpo"]}


# ------------------------------------------------------------------ palette check (CVD, OKLab)

def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex_lin(h: str) -> list[float]:
    return [_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]


def _oklab(rgb: list[float]) -> list[float]:
    r, g, b = rgb
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return [0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_]


MACHADO = {  # Machado, Oliveira & Fernandes (2009), severity 1.0, linear RGB
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]}


def _sim(rgb: list[float], m) -> list[float]:
    return [min(1.0, max(0.0, sum(m[i][j] * rgb[j] for j in range(3)))) for i in range(3)]


def _de(a: list[float], b: list[float]) -> float:
    return 100 * math.dist(_oklab(a), _oklab(b))


def palette_check() -> dict:
    """Pairwise OKLab distance x100 under normal vision and simulated protan / deutan / tritan vision.
    Targets: normal >= 15 (hard floor); CVD >= 8 (6-8 allowed only with secondary encoding, which every figure
    has: markers, line styles or direct labels)."""
    out = {"rule": "normal >= 15 required; CVD >= 8 target, >= 6 floor with secondary encoding", "sets": {}}
    ok = True
    for name, keys in PALETTE_SETS.items():
        rows = []
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a, b = _hex_lin(COL[keys[i]]), _hex_lin(COL[keys[j]])
                d = {"pair": f"{keys[i]}|{keys[j]}", "normal": round(_de(a, b), 1)}
                for k, m in MACHADO.items():
                    d[k] = round(_de(_sim(a, m), _sim(b, m)), 1)
                d["pass"] = d["normal"] >= 15 and min(d[k] for k in MACHADO) >= 6
                ok &= d["pass"]
                rows.append(d)
        out["sets"][name] = rows
    out["pass"] = ok
    return out


# ------------------------------------------------------------------ data

def ci_of(path: str, key: str, scale: float = 1.0) -> tuple[float, float, float]:
    """(estimate, low, high) for decomposition-style {est, ci95} or registered {mean_diff_pp, ci95_pp} nodes."""
    node = get(path, key)
    if "est" in node:
        e, (lo, hi) = node["est"], node["ci95"]
    elif "mean_diff_pp" in node:
        e, (lo, hi) = node["mean_diff_pp"], node["ci95_pp"]
    else:
        e, (lo, hi) = node["mean"], node["ci95"]
    return e * scale, lo * scale, hi * scale


def fig2_data() -> list[dict]:
    rows = []
    for n in (1, 2, 4, 8):
        b = get(P4A, f"table/base@{n}")
        rows.append({"series": "original", "N": n, "ve": b["ve"], "lo": b["ve_ci95"][0], "hi": b["ve_ci95"][1]})
        for s in ("s11", "s22", "s33"):
            t = get(P4A, f"table/{s}@{n}")
            rows.append({"series": f"grpo_{s}", "N": n, "ve": t["ve"], "lo": t["ve_ci95"][0], "hi": t["ve_ci95"][1]})
        for ref, key in (("same_N", f"validity_effectiveness/rl_p4a/by_N_same_budget/{n}/delta_ve_pp"),
                         ("original_at_8", f"validity_effectiveness/rl_p4a/by_N_vs_base8/{n}/delta_ve_pp")):
            e, lo, hi = ci_of(DEC, key)
            rows.append({"series": f"delta_vs_{ref}", "N": n, "ve": e, "lo": lo, "hi": hi})
    return rows


def fig3_data() -> list[dict]:
    rows = []
    for contrast, label in (("grpo1_vs_base1", "GRPO@1 vs original@1"), ("grpo4_vs_base8", "GRPO@4 vs original@8")):
        base = f"validity_effectiveness/rl_p4a/{contrast}"
        for scope in ("all",) + OPS:
            node = f"{base}/hierarchical" if scope == "all" else f"{base}/per_operator/{scope}"
            for m, mk in (("validity", "delta_validity_pp"), ("effect_given_valid", "delta_effect_given_valid_pp"),
                          ("ve", "delta_ve_pp")):
                e, lo, hi = ci_of(DEC, f"{node}/{mk}")
                rows.append({"contrast": label, "scope": scope, "metric": m, "est": e, "lo": lo, "hi": hi,
                             "interval": "seed+page hierarchical"})
    return rows


def fig4_data() -> list[dict]:
    rows = []
    for op in OPS:
        for m in ("validity_tier_share", "effect_share", "type_correctness_share"):
            n = get(DEC, f"reward_signal/{op}/{m}")
            rows.append({"source": "RL-P4a training groups (pooled)", "operator": op, "measure": m,
                         "est": n["est"], "lo": n["ci95"][0], "hi": n["ci95"][1]})
    for op in ("conflict_evidence", "partial_evidence"):
        for r in ("R0", "R1"):
            v = get(P4R8, f"DEV/{op}/learnability/validity_vs_effectiveness/{r}/between_validity_share_mean")
            rows.append({"source": f"RL-P4R8 DEV mixed groups, {r} (mean of group shares)", "operator": op,
                         "measure": "validity_tier_share", "est": v, "lo": "", "hi": ""})
    return rows


def fig5_data() -> list[dict]:
    P4R, P2C, P2V = "reports/rl_p4r/diagnostics.json", "reports/rl_p4r2/panel_calib.json", "reports/rl_p4r2/panel_valid.json"
    OPD = "reports/rl_p4a/operator_diagnostics.json"
    rows = []
    for op in ("conflict_evidence", "partial_evidence"):
        for s, lab in (("calib", "calibration"), ("valid", "validation")):
            n = get(P4R, f"{s}/{op}/primary")
            rows.append({"panel": "agreement", "measure": f"Reference pair kappa (Kimi, MiniMax), {lab}", "operator": op,
                         "est": n["kappa"], "lo": n["ci"][0], "hi": n["ci"][1]})
        d = "C1_registered" if op == "conflict_evidence" else "P1_strict"
        for path, lab in ((P2C, "calibration"), (P2V, "validation")):
            n = get(path, f"{op}/definitions/{d}/fleiss_binary")
            rows.append({"panel": "agreement", "measure": f"Three-evaluator Fleiss kappa, {lab}", "operator": op,
                         "est": n["kappa"], "lo": n.get("ci", ["", ""])[0], "hi": n.get("ci", ["", ""])[1]})
        for m in ("base", "s11", "s22", "s33"):
            k = get(OPD, f"{m}/{op}/reader_agreement/cohens_kappa")
            rows.append({"panel": "agreement", "measure": f"Training vs held-out evaluator kappa ({m})", "operator": op,
                         "est": k, "lo": "", "hi": ""})
    for s, path in (("calibration", "reports/rl_p4r4/learnability_calib.json"),
                    ("validation", "reports/rl_p4r4/learnability_valid.json")):
        rows.append({"panel": "order", "measure": f"Conflict reads that flip with passage order, {s}",
                     "operator": "conflict_evidence",
                     "est": get(path, "conflict_evidence/summary/position_dependent_share"), "lo": "", "hi": ""})
        rows.append({"panel": "order", "measure": f"Rank-relevant variance shared across evaluators, {s}",
                     "operator": "conflict_evidence",
                     "est": get(path, "conflict_evidence/summary/item_share_of_rank_relevant_variance"), "lo": "", "hi": ""})
    for ev, n in sorted(get(P4R8, "DEV/conflict_evidence/learnability/order_x_order_v2").items()):
        rows.append({"panel": "within", "measure": f"Same evaluator, two passage orders: pair concordance ({ev})",
                     "operator": "conflict_evidence", "est": n["concordance"], "lo": "", "hi": ""})
    return rows


SELECTORS = [("R0", "R0 reward", "achievable"), ("R1", "R1 reward", "achievable"),
             ("TR_to_panel", "Training evaluator", "achievable"), ("XR", "Cross-evaluator (1 to 2)", "held-out"),
             ("XR2_heldout", "Cross-evaluator (2 to 1)", "held-out"), ("PO_order_split", "Panel, order split", "held-out"),
             ("PO_oracle", "Same-panel oracle", "in-sample upper bound")]


def fig6_data() -> list[dict]:
    rows = []
    for op in ("conflict_evidence", "partial_evidence"):
        base = get(P4R8, f"DEV/{op}/best_of_n/v2/8")
        rv = base["random_valid"]["strict_rate"]
        for key, label, kind in SELECTORS:
            if key not in base:
                continue
            node = base[key]
            if "strict_rate_vs_random_vb" in node:
                e, (lo, hi) = node["strict_rate_vs_random_vb"], node["strict_rate_vs_random_vb_ci"]
            else:
                e, lo, hi = node["strict_rate"] - rv, "", ""
            rows.append({"operator": op, "selector": key, "label": label, "kind": kind, "est": round(e, 4),
                         "lo": lo, "hi": hi, "groups": base.get("groups", "")})
    return rows


def fig7_data() -> list[dict]:
    rows = []
    for arm in ("A1", "A3", "A4"):
        c = get(P4R9, f"comparisons/{arm}")
        for metric, lab in (("primary_dxr2_v2_vb", "v2 (primary)"), ("dxr2_registered_vb", "registered matcher"),
                            ("dxr2_v4_vb", "v4 (exploratory)")):
            n = c[metric]
            rows.append({"arm": arm, "target": lab, "mean": n["mean"], "lo95": n["ci95"][0], "hi95": n["ci95"][1],
                         "lo_bonf": n["ci_bonf3"][0], "hi_bonf": n["ci_bonf3"][1], "sd": n["sd"], "n": n["n"]})
        g = c["gates"]
        rows.append({"arm": arm, "target": "gates", "mean": "", "lo95": "", "hi95": "", "lo_bonf": "", "hi_bonf": "",
                     "sd": "", "n": "",
                     "G1": g["g1_manipulation"]["pass"], "G2": g["g2_dxr2"]["pass"], "G3": g["g3_validity"]["pass"],
                     "G4": g["g4_agreed_pairs"]["pass"]})
    return rows


def fig3s_data() -> list[dict]:
    """D108 headline: additive split of the registered VE gain and of the single-sample validity gain."""
    a = "validity_effectiveness/rl_p4a"
    spec = [("ve_gain", "total", "Δ VE (registered)", f"{a}/grpo4_vs_base8/hierarchical/delta_ve_pp"),
            ("ve_gain", "part", "automated-validity part", f"{a}/grpo4_vs_base8/hierarchical/ve_validity_part_pp"),
            ("ve_gain", "part", "effectiveness | valid part",
             f"{a}/grpo4_vs_base8/hierarchical/ve_effect_given_valid_part_pp"),
            ("validity_gain", "total", "Δ automated validity", f"{a}/validity_stages/grpo1_vs_base1/overall/delta_validity_pp"),
            ("validity_gain", "part", "format (output parses)",
             f"{a}/validity_stages/grpo1_vs_base1/overall/validity_part_format_valid_pp"),
            ("validity_gain", "part", "deterministic rules",
             f"{a}/validity_stages/grpo1_vs_base1/overall/validity_part_deterministic_given_format_pp"),
            ("validity_gain", "part", "held-out LLM judges",
             f"{a}/validity_stages/grpo1_vs_base1/overall/validity_part_judge_given_deterministic_pp")]
    rows = []
    for panel, kind, label, key in spec:
        e, lo, hi = ci_of(DEC, key)
        rows.append({"panel": panel, "kind": kind, "component": label, "est": e, "lo": lo, "hi": hi,
                     "interval": "seed+page hierarchical"})
    return rows


def fig3c_data() -> list[dict]:
    """D109: automated-validity gain by stage, per operator (GRPO@1 vs original@1)."""
    rows = []
    for op in OPS:
        base = f"validity_effectiveness/rl_p4a/validity_stages/grpo1_vs_base1/per_operator/{op}"
        for part, key in (("total", "delta_validity_pp"), ("format", "validity_part_format_valid_pp"),
                          ("rules", "validity_part_deterministic_given_format_pp"),
                          ("judges", "validity_part_judge_given_deterministic_pp")):
            e, lo, hi = ci_of(DEC, f"{base}/{key}")
            rows.append({"operator": op, "part": part, "est": e, "lo": lo, "hi": hi,
                         "interval": "seed+page hierarchical"})
    return rows


FIGDATA = {"fig3_decomposition_summary": fig3s_data, "fig3c_validity_stages_by_operator": fig3c_data, "fig2_budget_curves": fig2_data, "fig3_validity_vs_effect": fig3_data, "fig4_reward_signal": fig4_data,
           "fig5_evaluator_agreement": fig5_data, "fig6_selection_transfer": fig6_data,
           "fig7_rl_p4r9_controlled_generation": fig7_data}


def write_csv(name: str, rows: list[dict]) -> str:
    keys: list[str] = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})
    return buf.getvalue()


# ------------------------------------------------------------------ tables

def rnd(x: float, d: int, sign: bool = True) -> str:
    """Half-up decimal rounding of the stored value (0.4365 -> 0.437), as written in the documents."""
    from decimal import ROUND_HALF_UP, Decimal
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if q == 0:
        return f"{abs(q)}"
    return f"{q:+}" if sign else f"{q}"


def fmt_ci(e, lo, hi, d=2, sign=True):
    return f"{rnd(e, d, sign)} [{rnd(lo, d, sign)}, {rnd(hi, d, sign)}]"


def tables() -> dict[str, tuple[list[str], list[list[str]], str]]:
    T = {}
    # T2 main result
    rows = []
    b8 = get(P4A, "table/base@8")
    rows.append(["Original model, best-of-8", f"{100 * b8['ve']:.1f}", "—", "—"])
    for s in ("s11", "s22", "s33"):
        t, ps = get(P4A, f"table/{s}@4"), get(P4A, f"per_seed/{s}")
        rows.append([f"GRPO seed {s[1:]}, best-of-4", f"{100 * t['ve']:.1f}",
                     fmt_ci(ps["primary"]["diff_pp"], *ps["primary"]["ci95_pp"]),
                     fmt_ci(ps["primary_strict"]["diff_pp"], *ps["primary_strict"]["ci95_pp"])])
    h, st = get(P4A, "multi_seed/primary_hierarchical"), get(P4A, "multi_seed/primary_strict_hierarchical")
    rows.append(["**Seed mean (hierarchical CI)**", f"{100 * sum(h['per_seed_rate']) / 3:.1f}",
                 fmt_ci(h["mean_diff_pp"], *h["ci95_pp"]), fmt_ci(st["mean_diff_pp"], *st["ci95_pp"])])
    for op in OPS:
        n = get(P4A, f"multi_seed/per_operator/{op}")
        rows.append([f"  {OP_LABEL[op]} (secondary)", f"{100 * sum(n['per_seed_rate']) / 3:.1f}",
                     fmt_ci(n["mean_diff_pp"], *n["ci95_pp"]), "—"])
    T["T2_main_result"] = (["Generator, selection", "VE (%)", "Δ VE vs original@8, pp [95% CI]",
                            "Δ strict VE, pp [95% CI]"], rows,
                           "RL-P4a replication set (585 prompts, 115 pages). Pre-registered gate G-P4a: PASS. Per-seed "
                           "CIs: page bootstrap; seed mean: page + seed hierarchical bootstrap.")
    # T3 decomposition
    rows = []
    for contrast, lab in (("grpo1_vs_base1", "@1 vs @1"), ("grpo4_vs_base8", "@4 vs @8")):
        base = f"validity_effectiveness/rl_p4a/{contrast}"
        for scope in ("all",) + OPS:
            node = f"{base}/hierarchical" if scope == "all" else f"{base}/per_operator/{scope}"
            cells = [lab, OP_LABEL[scope]]
            for m in ("delta_ve_pp", "delta_validity_pp", "delta_format_invalid_pp", "delta_effect_given_valid_pp"):
                cells.append(fmt_ci(*ci_of(DEC, f"{node}/{m}"), d=1))
            sh = get(DEC, f"{node}/validity_share_of_delta_ve")
            cells.append(f"{sh['est']:.2f} [{sh['ci95'][0]:.2f}, {sh['ci95'][1]:.2f}]" if sh["est"] is not None else "—")
            rows.append(cells)
    T["T3_validity_effectiveness_decomposition"] = (
        ["Contrast", "Operator", "Δ VE", "Δ validity", "Δ format-invalid", "Δ effect given valid", "Validity share of Δ VE"],
        rows, "Post hoc (the pre-registered endpoint is VE). RL-P4a, seed mean of three seeds minus the original model; "
              "pp with 95% page + seed hierarchical bootstrap CI. Effect | valid is conditional on validity. Validity "
              "share: symmetric (Shapley) split, shown only when the Δ VE CI excludes 0.")
    # T5 agreement and reproducibility
    rows = []
    for r in fig5_data():
        if r["panel"] == "within":
            continue
        ci_ = f" [{rnd(r['lo'], 2, False)}, {rnd(r['hi'], 2, False)}]" if r["lo"] != "" else ""
        est = rnd(r["est"], 3, r["est"] < 0)
        if est == "0.400" and r["est"] < 0.40:       # never round a value onto the 0.40 gate it failed
            est = rnd(r["est"], 4, False)
        rows.append([OP_LABEL[r["operator"]], r["measure"], est + ci_])
    wi = [r for r in fig5_data() if r["panel"] == "within"]
    rows.append(["Conflict", "Same evaluator, two passage orders: pair concordance, range over 7 evaluators",
                 f"{rnd(min(r['est'] for r in wi), 2, False)}-{rnd(max(r['est'] for r in wi), 2, False)} (chance 0.5)"])
    T["T5_evaluator_agreement"] = (["Operator", "Measure", "Value [95% CI]"], rows,
                                   "Automatic labels only. Reference pair and three-evaluator panel: RL-P4R / RL-P4R2 "
                                   "calibration and validation sets (development data from RL-P4a training rollouts); "
                                   "training vs held-out evaluator: RL-P4a replication set, all candidates, per model. "
                                   "Pre-registered reliability bar: kappa >= 0.40 (G-P4R-1, failed).")
    # T4 reward signal
    rows = []
    for op in OPS:
        n = get(DEC, f"reward_signal/{op}")
        rows.append([OP_LABEL[op], str(n["groups"]), fmt_ci(n["validity_tier_share"]["est"], *n["validity_tier_share"]["ci95"], d=3, sign=False),
                     fmt_ci(100 * n["effect_share"]["est"], 100 * n["effect_share"]["ci95"][0], 100 * n["effect_share"]["ci95"][1], d=2, sign=False),
                     f"{100 * n['share_groups_zero_reward_variance']:.1f}"])
    T["T4_reward_signal"] = (["Operator", "GRPO groups", "Validity-tier share of within-group SS", "Effect share (%)",
                              "Groups with zero reward variance (%)"], rows,
                             "Reward R0, RL-P4a training rollouts (3 seeds x 800 prompts x 8 completions). Pooled sums "
                             "over groups; 95% CI from a prompt-cluster bootstrap. Configuration-specific: separate "
                             "objectives raise the effect share to 34-55% (conflict) and 19-30% (partial) offline.")
    # T6 repair tests
    rows = []
    R7 = "reports/rl_p4r7/validation.json"
    for op in ("conflict_evidence", "partial_evidence"):
        r = get(R7, f"reward/{op}/arms/R1-E0")
        verdict = "no meaningful improvement" if op == "conflict_evidence" else "inconclusive (underpowered)"
        rows.append([f"RL-P4R7 reward R1 vs R0, {OP_LABEL[op]}", "PR, fresh pages",
                     fmt_ci(r["ranking"]["T_main"]["d_concordance"], *r["ranking"]["T_main"]["d_concordance_ci"], d=3),
                     fmt_ci(r["best_of_n"]["T_main"]["d_best_of_n"], *r["best_of_n"]["T_main"]["d_best_of_n_ci"], d=3),
                     verdict])
    for arm in ("A1", "A3", "A4"):
        c = get(P4R9, f"comparisons/{arm}")
        g = c["gates"]
        gates = " ".join(f"{k}:{'pass' if g[v]['pass'] else 'FAIL'}" for k, v in
                         (("G1", "g1_manipulation"), ("G2", "g2_dxr2"), ("G3", "g3_validity"), ("G4", "g4_agreed_pairs")))
        p = c["primary_dxr2_v2_vb"]
        rows.append([f"RL-P4R9 arm {arm} vs A0 (partial)", "PR stage 1, DEV questions",
                     f"ΔXR2 {p['mean']:+.3f}, Bonferroni [{p['ci_bonf3'][0]:+.3f}, {p['ci_bonf3'][1]:+.3f}]",
                     f"v4 target {c['dxr2_v4_vb']['mean']:+.3f}", f"{gates}"])
    rows.append(["RL-P4R9 overall", "frozen rule", "no arm passed G1-G4", "stage 2 sealed", get(P4R9, "interpretation_if_no_arm_passes")])
    T["T6_repair_tests"] = (["Test", "Status", "Ranking / primary", "Selection / secondary", "Outcome"], rows,
                            "Pre-registered tests of the two repairs. RL-P4R7: Δ concordance and Δ best-of-N with 95% "
                            "CI (106 conflict groups, 44 partial groups). RL-P4R9: Δ held-out selection gain (XR2) vs "
                            "the original prompt, 160 development questions; Bonferroni-adjusted CI over 3 arms.")
    return T


def md_table(head, rows, cap) -> str:
    s = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    s += "".join("| " + " | ".join(r) + " |\n" for r in rows)
    return s + f"\n{cap}\n"


def tex_table(head, rows, cap) -> str:
    esc = lambda x: (x.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("**", "")    # noqa: E731
                     .replace("Δ", r"$\Delta$").replace("—", "--").replace("|", r"$\mid$"))
    s = "\\begin{table}[t]\n\\centering\\small\n\\caption{" + esc(cap) + "}\n"
    s += "\\begin{tabular}{" + "l" * len(head) + "}\n\\toprule\n" + " & ".join(map(esc, head)) + " \\\\\n\\midrule\n"
    s += "".join(" & ".join(map(esc, r)) + " \\\\\n" for r in rows)
    return s + "\\bottomrule\n\\end{tabular}\n\\end{table}\n"


def tex_tabular(head, rows, cap) -> str:
    """Tabular block only (D110): the manuscript inputs it with its own caption. Same cells as tex_table."""
    full = tex_table(head, rows, cap)
    return full[full.index("\\begin{tabular}"):full.index("\\end{tabular}") + len("\\end{tabular}")] + "\n"


# ------------------------------------------------------------------ figures

def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.8, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#555555", "axes.linewidth": 0.6,
                         "xtick.color": "#444444", "ytick.color": "#444444", "axes.labelcolor": COL["ink"],
                         "text.color": COL["ink"], "lines.linewidth": 1.6, "pdf.fonttype": 42, "svg.hashsalt": "p3",
                         "axes.grid": False})
    return plt


def _save(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None, "Producer": None,
                                                "Creator": "paper3_figures.py"}, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.png", dpi=300, bbox_inches="tight", metadata={"Software": None})


def _hgrid(ax) -> None:
    ax.yaxis.grid(True, color=COL["grid"], lw=0.5)
    ax.set_axisbelow(True)


def _vgrid(ax) -> None:
    ax.xaxis.grid(True, color=COL["grid"], lw=0.5)
    ax.set_axisbelow(True)


def fig1(plt) -> None:
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    ax.set_xlim(-0.5, 101)
    ax.set_ylim(-2, 48)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#FFFFFF", ec="#555555"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", fc=fc, ec=ec, lw=0.8))
        ax.text(x + w / 2, y + h - 1.3, title, ha="center", va="top", fontsize=6.9, fontweight="bold")
        ax.text(x + w / 2, y + h - 4.4, body, ha="center", va="top", fontsize=5.7, color="#333333", linespacing=1.3)

    def arrow(x1, y1, x2, y2, col="#444444", rad=0.0):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=7, lw=0.8, color=col,
                                     connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1))

    W, G = 17.4, 3.1                                  # box width and gap: five boxes per row
    xs = [0.6 + i * (W + G) for i in range(5)]
    ax.text(0.6, 47.5, "Training (GRPO with reward R0)", fontsize=7.4, fontweight="bold", va="top")
    top = [("Prompt", "Wikipedia passage,\nquestion, gold answer;\noperator: conflict,\npartial or SHN", None),
           ("Generator", "Qwen2.5-7B-Instruct\n+ LoRA policy;\n8 candidates per\nprompt form a group", COL["grpo"]),
           ("Validity gate", "deterministic checks\n+ two training judges\n(DeepSeek V3.2,\ngpt-oss-120b)", None),
           ("Effect", "training evaluator\n(gemma-3-4b) answers\nfrom the evidence;\nanswer matcher; for\nSHN: 2 retrievers", None),
           ("Reward R0", "format-invalid -1.0\ninvalid -0.5\nvalid 0.2 + 0.8 x score\n(effect 0.35, type 0.25,\nother terms 0.40)", None)]
    for x, (t, b, ec) in zip(xs, top):
        box(x, 26, W, 17, t, b, fc="#F1ECF8" if ec else "#FFFFFF", ec=ec or "#555555")
    for i in range(4):
        arrow(xs[i] + W, 34.5, xs[i + 1], 34.5)
    arrow(xs[4] + W / 2, 25.6, xs[1] + W / 2, 25.6, col=COL["grpo"], rad=-0.12)
    ax.text(xs[2] + W / 2, 18.4, "group-relative advantage updates the policy", ha="center", fontsize=5.9,
            color=COL["grpo"])
    ax.plot([0, 100.5], [17.2, 17.2], color="#BBBBBB", lw=0.6, ls=(0, (3, 2)))
    ax.text(0.6, 16.6, "Held-out evaluation (no model used in training)", fontsize=7.4, fontweight="bold", va="top")
    bot = [("Replication set", "115 fresh pages,\n585 prompts; original\nmodel vs 3 GRPO\nseeds; best-of-N"),
           ("Validity", "held-out judges\n(Mistral Large 3,\nGLM-4.7) + the\ndeterministic checks"),
           ("Effectiveness", "held-out evaluator\n(Llama 3.3 70B); for\nSHN: BGE, cross-\nencoder, SPLADE"),
           ("Evaluator panel", "Kimi K2.5, MiniMax\nM2.5, Mistral Large 3;\nboth passage orders\n(RL-P4R to R9)"),
           ("Metrics", "VE = valid and\neffective; validity;\neffect given valid;\nheld-out selection")]
    for x, (t, b) in zip(xs, bot):
        box(x, -1, W, 15, t, b)
    for i in range(4):
        arrow(xs[i] + W, 6.5, xs[i + 1], 6.5)
    _save(fig, "fig1_architecture")
    plt.close(fig)


def fig2(plt, rows) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw={"wspace": 0.32})
    Ns = [1, 2, 4, 8]
    x = [math.log2(n) for n in Ns]
    get_ = lambda s: [r for r in rows if r["series"] == s]                                 # noqa: E731
    o = get_("original")
    a.fill_between(x, [100 * r["lo"] for r in o], [100 * r["hi"] for r in o], color=COL["original"], alpha=0.15, lw=0)
    a.plot(x, [100 * r["ve"] for r in o], color=COL["original"], marker="o", ms=4, label="Original model")
    seeds = [get_(f"grpo_{s}") for s in ("s11", "s22", "s33")]
    for s in seeds:
        a.plot(x, [100 * r["ve"] for r in s], color=COL["grpo"], lw=0.7, alpha=0.45)
    mean = [100 * sum(s[i]["ve"] for s in seeds) / 3 for i in range(4)]
    a.plot(x, mean, color=COL["grpo"], marker="s", ms=4, label="GRPO, 3-seed mean\n(thin lines: seeds)")
    ref = 100 * o[3]["ve"]
    a.axhline(ref, color=COL["muted"], lw=0.7, ls=(0, (3, 2)))
    a.text(3.0, ref - 1.9, "original best-of-8", fontsize=6.3, color="#555555", ha="right")
    a.set_xticks(x, [str(n) for n in Ns])
    a.set_xlabel("Candidates sampled per prompt (best-of-N)")
    a.set_ylabel("Valid-and-effective rate (%)")
    a.set_title("(a) VE by sampling budget", loc="left")
    a.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.0))
    _hgrid(a)
    for k, (s, lab, mk) in enumerate((("delta_vs_same_N", "vs original at the same N", "s"),
                                      ("delta_vs_original_at_8", "vs original best-of-8", "D"))):
        d = get_(s)
        xs = [v + (k - 0.5) * 0.12 for v in x]
        b.errorbar(xs, [r["ve"] for r in d], yerr=[[r["ve"] - r["lo"] for r in d], [r["hi"] - r["ve"] for r in d]],
                   fmt=mk, ms=4, color=COL["grpo"], mfc=COL["grpo"] if k == 0 else "white", capsize=2, lw=0.9,
                   label=f"GRPO {lab}")
    b.axhline(0, color="#555555", lw=0.6)
    b.set_xticks(x, [str(n) for n in Ns])
    b.set_xlabel("GRPO candidates per prompt (N)")
    b.set_ylabel("Δ VE, percentage points")
    b.set_title("(b) Gain with 95% CI (pages + seeds)", loc="left")
    b.legend(frameon=False, loc="lower right")
    _hgrid(b)
    _save(fig, "fig2_budget_curves")
    plt.close(fig)


def fig3(plt, rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True, gridspec_kw={"wspace": 0.08})
    scopes = ["all", *OPS]
    metrics = [("validity", "Δ autom. validity", "o"), ("effect_given_valid", "Δ effect | valid", "s"), ("ve", "Δ VE", "^")]
    ypos = {}
    y = 0
    for sc in scopes:
        for m, _, _ in metrics:
            ypos[(sc, m)] = y
            y += 1
        y += 0.8
    for ax, contrast in zip(axes, ("GRPO@1 vs original@1", "GRPO@4 vs original@8")):
        for r in rows:
            if r["contrast"] != contrast:
                continue
            col = COL.get(r["scope"], COL["ink"])
            mk = dict((m, k) for m, _, k in metrics)[r["metric"]]
            yy = ypos[(r["scope"], r["metric"])]
            filled = r["metric"] != "effect_given_valid"
            ax.errorbar(r["est"], yy, xerr=[[r["est"] - r["lo"]], [r["hi"] - r["est"]]], fmt=mk, ms=4.2, color=col,
                        mfc=col if filled else "white", capsize=1.8, lw=0.9)
        ax.axvline(0, color="#555555", lw=0.6)
        ax.set_title(f"({'ab'[axes.tolist().index(ax)]}) {contrast}", loc="left")
        ax.set_xlabel("Difference, percentage points (95% CI)")
        _vgrid(ax)
    ticks, labels = [], []
    for sc in scopes:
        for m, lab, _ in metrics:
            ticks.append(ypos[(sc, m)])
            labels.append(f"{OP_LABEL[sc]}: {lab}" if m == "validity" else lab)
    axes[0].set_yticks(ticks, labels)
    axes[0].invert_yaxis()
    fig.text(0.5, -0.06, "Post-hoc decomposition, RL-P4a (3 seeds, 585 prompts). Filled markers: validity and VE; open "
                         "squares: effect conditional on validity. SHN uses the lenient effect metric.",
             ha="center", fontsize=6.2, color="#555555")
    _save(fig, "fig3_validity_vs_effect")
    plt.close(fig)


def fig3s(plt, rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 1.8), gridspec_kw={"wspace": 0.72})
    titles = {"ve_gain": "(a) VE yield, GRPO@4 vs original@8",
              "validity_gain": "(b) Automated validity, GRPO@1 vs original@1"}
    for ax, panel in zip(axes, ("ve_gain", "validity_gain")):
        rs = [r for r in rows if r["panel"] == panel]
        for i, r in enumerate(rs):
            y = i + (0.35 if r["kind"] == "part" else 0)
            col = COL["grpo"] if r["kind"] == "total" else "#B7A6D6"
            ax.barh(y, r["est"], height=0.55, color=col, edgecolor="none")
            ax.errorbar(r["est"], y, xerr=[[r["est"] - r["lo"]], [r["hi"] - r["est"]]], fmt="none",
                        ecolor=COL["ink"], elinewidth=0.8, capsize=1.8)
            lab = f"{rnd(r['est'], 1)} [{rnd(r['lo'], 1)}, {rnd(r['hi'], 1)}]"
            ax.text(max(r["hi"], 0) + 0.6, y, lab, va="center", ha="left", fontsize=6.4, color=COL["ink"])
        ax.set_yticks([i + (0.35 if r["kind"] == "part" else 0) for i, r in enumerate(rs)],
                      [r["component"] if r["kind"] == "total" else "  " + r["component"] for r in rs])
        for lab, r in zip(ax.get_yticklabels(), rs):
            lab.set_fontweight("bold" if r["kind"] == "total" else "normal")
        ax.invert_yaxis()
        ax.axvline(0, color="#555555", lw=0.6)
        hi = max(r["hi"] for r in rs)
        ax.set_xlim(min(-3, min(r["lo"] for r in rs) - 1), hi + 14)
        ax.set_xlabel("Percentage points (95% CI)")
        ax.set_title(titles[panel], loc="left")
        ax.tick_params(axis="y", length=0)
        _vgrid(ax)
    fig.text(0.5, -0.2, "Post hoc, exact additive (Shapley) splits; RL-P4a, 3 seeds, 585 prompts, 115 pages; seed + "
                        "page bootstrap. Registered endpoint: the VE difference in (a). Automated validity is not human-validated.",
             ha="center", fontsize=6.2, color="#555555")
    _save(fig, "fig3_decomposition_summary")
    plt.close(fig)


def fig3c(plt, rows) -> None:
    parts = [("total", "Δ automated validity", COL["grpo"]), ("format", "format", "#B7A6D6"),
             ("rules", "deterministic rules", "#8E7CC3"), ("judges", "held-out judges", "#D9D0EA")]
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 1.75), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, op in zip(axes, OPS):
        rs = {r["part"]: r for r in rows if r["operator"] == op}
        for i, (k, lab, col) in enumerate(parts):
            r = rs[k]
            ax.barh(i, r["est"], height=0.6, color=col, edgecolor="none")
            ax.errorbar(r["est"], i, xerr=[[r["est"] - r["lo"]], [r["hi"] - r["est"]]], fmt="none",
                        ecolor=COL["ink"], elinewidth=0.8, capsize=1.6)
            ax.text(max(r["hi"], 0) + 0.8, i, rnd(r["est"], 1), va="center", fontsize=6.3, color=COL["ink"])
        ax.axvline(0, color="#555555", lw=0.6)
        ax.set_xlim(-6, 42)
        ax.set_title(OP_LABEL[op], loc="left")
        ax.set_xlabel("pp (95% CI)")
        _vgrid(ax)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(parts)), [p[1] for p in parts])
    axes[0].get_yticklabels()[0].set_fontweight("bold")
    axes[0].invert_yaxis()
    fig.text(0.5, -0.22, "Exact Shapley split of the automated-validity gain at one sample, per operator; RL-P4a, 3 seeds, "
                         "195 prompts per operator; seed + page bootstrap; post hoc.",
             ha="center", fontsize=6.2, color="#555555")
    _save(fig, "fig3c_validity_stages_by_operator")
    plt.close(fig)


def fig4(plt, rows) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.2), gridspec_kw={"wspace": 0.55})
    for ax, m, scale, lab in ((a, "validity_tier_share", 100, "Validity-tier share of within-group\nreward variance (%)"),
                              (b, "effect_share", 100, "Effect-term share of within-group\nreward variance (%)")):
        rs = [r for r in rows if r["measure"] == m and r["source"].startswith("RL-P4a")]
        for i, r in enumerate(rs):
            ax.errorbar(scale * r["est"], i, xerr=[[scale * (r["est"] - r["lo"])], [scale * (r["hi"] - r["est"])]],
                        fmt="o", ms=4.5, color=COL[r["operator"]], capsize=2, lw=0.9)
            ax.text(scale * r["hi"] + (0.15 if m == "validity_tier_share" else 0.08), i,
                    f"{scale * r['est']:.1f}" if m == "validity_tier_share" else f"{scale * r['est']:.2f}",
                    va="center", fontsize=6.4)
        if m == "validity_tier_share":
            dev = [r for r in rows if r["measure"] == m and r["source"].startswith("RL-P4R8")]
            for r in dev:
                i = OPS.index(r["operator"]) + (0.22 if "R1" in r["source"] else -0.22)
                ax.plot(scale * r["est"], i, marker="|", ms=7, mew=1.2, color=COL[r["operator"]])
            ax.set_xlim(95.5, 100)
            ax.plot([], [], "o", color="#555555", ms=4, label="training groups (pooled, 95% CI)")
            ax.plot([], [], "|", color="#555555", ms=7, mew=1.2, label="RL-P4R8 DEV mixed groups\n(upper R0, lower R1)")
            ax.legend(frameon=False, loc="lower left", fontsize=6.0, handletextpad=0.4)
        else:
            ax.set_xlim(0, 4.5)
            ax.axvline(3.98, color=COL["muted"], lw=0.7, ls=(0, (3, 2)))
            ax.text(3.9, 1.6, "largest single-evaluator\nmeasure in RL-P4R2 (3.98)", fontsize=5.8, color="#555555",
                    ha="right", va="center")
        ax.set_yticks(range(3), [OP_LABEL[o] for o in OPS])
        ax.set_ylim(2.5, -0.5)
        ax.set_xlabel(lab)
        _vgrid(ax)
    a.set_title("(a) Validity tiers", loc="left")
    b.set_title("(b) Behavioral effect", loc="left")
    fig.text(0.5, -0.21, "Reward R0, RL-P4a training groups (3 seeds; 788-815 groups per operator); 95% CI from a "
                         "prompt-cluster bootstrap. Pooled sums of squares over groups.", ha="center", fontsize=6.2,
             color="#555555")
    _save(fig, "fig4_reward_signal")
    plt.close(fig)


def fig5(plt, rows) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.9), gridspec_kw={"wspace": 1.15, "width_ratios": [1.25, 1]})
    ag = [r for r in rows if r["panel"] == "agreement"]
    groups = ["Reference pair kappa (Kimi, MiniMax), calibration", "Reference pair kappa (Kimi, MiniMax), validation",
              "Three-evaluator Fleiss kappa, calibration", "Three-evaluator Fleiss kappa, validation"]
    labels = ["Reference pair, calibration", "Reference pair, validation", "Three evaluators, calibration",
              "Three evaluators, validation", "Training vs held-out evaluator"]
    for i, g in enumerate(groups):
        for r in ag:
            if r["measure"] != g:
                continue
            off = -0.15 if r["operator"] == "conflict_evidence" else 0.15
            has = r["lo"] != ""
            a.errorbar(r["est"], i + off, xerr=[[r["est"] - r["lo"]], [r["hi"] - r["est"]]] if has else None,
                       fmt="o" if r["operator"] == "conflict_evidence" else "s", ms=4, color=COL[r["operator"]],
                       capsize=1.8, lw=0.9)
    for r in ag:
        if r["measure"].startswith("Training vs held-out"):
            off = -0.15 if r["operator"] == "conflict_evidence" else 0.15
            a.plot(r["est"], 4 + off, "o" if r["operator"] == "conflict_evidence" else "s", ms=3.6,
                   color=COL[r["operator"]], alpha=0.85)
    a.axvline(0.40, ymax=0.88, color=COL["muted"], lw=0.7, ls=(0, (3, 2)))
    a.text(0.39, -0.62, "pre-registered bar 0.40", fontsize=5.8, color="#555555", va="center", ha="right")
    a.axvline(0, color="#555555", lw=0.6)
    a.set_yticks(range(5), labels)
    a.set_ylim(4.5, -1.55)
    a.set_xlim(-0.1, 0.72)
    a.set_xlabel("Cohen / Fleiss kappa (95% CI where available)")
    a.set_title("(a) Agreement on which candidate is effective", loc="left")
    a.plot([], [], "o", color=COL["conflict_evidence"], label="Conflict")
    a.plot([], [], "s", color=COL["partial_evidence"], label="Partial")
    a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=0.8,
             handletextpad=0.2, borderaxespad=0.2)
    _vgrid(a)
    # (b) conflict reproducibility, all shares in %
    od = [r for r in rows if r["panel"] == "order"]
    wi = [r for r in rows if r["panel"] == "within"]
    items = [(r["measure"].replace("Conflict reads that flip with passage order", "Reads flipping with order")
              .replace("Rank-relevant variance shared across evaluators", "Rank variance shared"), 100 * r["est"], "o")
             for r in sorted(od, key=lambda r: r["measure"])]
    lo_w, hi_w = min(r["est"] for r in wi), max(r["est"] for r in wi)
    for i, (lab, v, mk) in enumerate(items):
        b.plot(v, i, mk, ms=4.5, color=COL["conflict_evidence"])
        b.text(v - 2.5, i, f"{v:.1f}", va="center", ha="right", fontsize=6.4)
    i = len(items)
    b.plot([100 * lo_w, 100 * hi_w], [i, i], color=COL["conflict_evidence"], lw=2.2, solid_capstyle="butt")
    b.text(100 * hi_w + 2, i, f"{100 * lo_w:.0f}-{100 * hi_w:.0f} (7 evaluators)", va="center", fontsize=6.4)
    b.plot([50, 50], [i - 0.4, i + 0.4], color=COL["muted"], lw=0.7, ls=(0, (3, 2)))
    b.text(51, i - 0.45, "chance (50)", fontsize=5.8, color="#555555")
    b.set_yticks(range(i + 1), [lab for lab, _, _ in items] + ["Same evaluator, two orders:\npair concordance"])
    b.invert_yaxis()
    b.set_xlim(0, 100)
    b.set_xlabel("Percent (conflict evidence)")
    b.set_title("(b) Order sensitivity and reproducibility", loc="left")
    _vgrid(b)
    fig.text(0.5, -0.08, "Automatic labels only (LLM evaluators + answer matcher); no independent human labels. "
                         "Calibration and validation sets come from RL-P4a training rollouts (development data).",
             ha="center", fontsize=6.2, color="#555555")
    _save(fig, "fig5_evaluator_agreement")
    plt.close(fig)


def fig6(plt, rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True, sharex=True, gridspec_kw={"wspace": 0.08})
    sel = [s for s, _, _ in SELECTORS]
    lab = {s: l for s, l, _ in SELECTORS}
    kind_mk = {"achievable": ("o", True), "held-out": ("D", True), "in-sample upper bound": ("o", False)}
    for ax, op in zip(axes, ("conflict_evidence", "partial_evidence")):
        for r in rows:
            if r["operator"] != op:
                continue
            i = sel.index(r["selector"])
            mk, filled = kind_mk[r["kind"]]
            has = r["lo"] != ""
            ax.errorbar(100 * r["est"], i, xerr=[[100 * (r["est"] - r["lo"])], [100 * (r["hi"] - r["est"])]] if has else None,
                        fmt=mk, ms=4.8, color=COL[op], mfc=COL[op] if filled else "white", capsize=1.8, lw=0.9)
        ax.axvline(0, color="#555555", lw=0.6)
        ax.axhspan(5.5, 6.5, color="#F2F2F2", zorder=0)
        ax.set_title(f"({'ab'[('conflict_evidence', 'partial_evidence').index(op)]}) {OP_LABEL[op]} evidence",
                     loc="left")
        ax.set_xlabel("Strict-rate gain over a random valid pick (pp)")
        _vgrid(ax)
    axes[0].set_yticks(range(len(sel)), [f"{lab[s]}" for s in sel])
    axes[0].invert_yaxis()
    axes[0].plot([], [], "o", color="#555555", label="achievable selector")
    axes[0].plot([], [], "D", color="#555555", label="held-out selection (post hoc)")
    axes[0].plot([], [], "o", color="#555555", mfc="white", label="same-panel oracle: in-sample upper bound")
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, loc="lower center", ncol=3, fontsize=6.4,
               bbox_to_anchor=(0.55, -0.14))
    fig.text(0.5, -0.17, "RL-P4R8 development groups (160 per operator), best-of-8, matcher v2. Random-valid baseline "
                         "and held-out selectors are post hoc; the oracle picks and scores with the same panel.", ha="center", fontsize=6.2,
             color="#555555")
    _save(fig, "fig6_selection_transfer")
    plt.close(fig)


def fig7(plt, rows) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.5), gridspec_kw={"wspace": 0.45, "width_ratios": [1.3, 1]})
    arms = ["A1", "A3", "A4"]
    tg = [("v2 (primary)", "o", True), ("registered matcher", "s", True), ("v4 (exploratory)", "o", False)]
    for i, arm in enumerate(arms):
        for k, (t, mk, filled) in enumerate(tg):
            r = next(r for r in rows if r["arm"] == arm and r["target"] == t)
            y = i + (k - 1) * 0.22
            a.plot([r["lo_bonf"], r["hi_bonf"]], [y, y], color=COL["partial_evidence"], lw=0.8, alpha=0.55)
            a.errorbar(r["mean"], y, xerr=[[r["mean"] - r["lo95"]], [r["hi95"] - r["mean"]]], fmt=mk, ms=4,
                       color=COL["partial_evidence"], mfc=COL["partial_evidence"] if filled else "white", capsize=1.8,
                       lw=1.2, label=t if i == 0 else None)
    a.axvline(0, color="#555555", lw=0.6)
    a.axvline(0.05, color=COL["muted"], lw=0.7, ls=(0, (3, 2)))
    a.set_yticks(range(3), [f"Arm {x} vs A0" for x in arms])
    a.set_ylim(2.45, -0.62)
    a.text(0.0515, -0.5, "G2 threshold +0.05", fontsize=5.8, color="#555555", va="center")
    a.set_xlabel("Δ held-out selection gain (XR2); thick: 95% CI, thin: Bonferroni")
    a.set_title("(a) Primary contrast by answer-matching target", loc="left")
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=6.2,
             handletextpad=0.3, columnspacing=1.0)
    _vgrid(a)
    # (b) gate matrix: text + symbol, never colour alone
    b.axis("off")
    gates = ["G1\nmanip.", "G2\ngain", "G3\nvalidity", "G4\npairs"]
    b.set_xlim(-0.2, 4.6)
    b.set_ylim(3.4, -1.0)
    gx = [0.9 + 1.1 * j for j in range(4)]
    for x, g in zip(gx, gates):
        b.text(x, -0.55, g, ha="center", va="center", fontsize=6.2, fontweight="bold")
    for i, arm in enumerate(arms):
        r = next(r for r in rows if r["arm"] == arm and r["target"] == "gates")
        b.text(0.0, i, arm, ha="left", va="center", fontsize=7, fontweight="bold")
        for x, g in zip(gx, ("G1", "G2", "G3", "G4")):
            ok = r[g]
            b.text(x, i, "pass" if ok else "FAIL", ha="center", va="center", fontsize=6.6,
                   color="#1B5E20" if ok else "#B71C1C", fontweight="normal" if ok else "bold",
                   bbox=dict(boxstyle="round,pad=0.25", fc="#FFFFFF", ec="#1B5E20" if ok else "#B71C1C", lw=0.6))
    # D112: both medians are read from committed artifacts (previously typed in; values unchanged)
    m_a4 = get(P4R9, "comparisons/A4/gates/g1_manipulation/median_target_of_8")
    m_a0 = get("reports/paper3/reanalysis_d112.json", "figure_a3_provenance/A0/median_a4_target_count")
    b.text(2.3, 2.6, f"A4 failed G1: median {m_a4:g} of 8 target strategies (rule ≥ 6;\nA0 itself had {m_a0:g}). "
                      "No arm passed G1-G4: outcome inconclusive;\nstage 2 sealed and not evaluated.", ha="center",
           va="top",
           fontsize=6.0, color="#333333")
    b.set_title("(b) Pre-registered gates, stage 1", loc="left")
    fig.text(0.5, -0.2, "RL-P4R9: base generator with prompting (no RL), 160 development partial-evidence questions, "
                        "8 candidates per arm. Not evidence that targeted generation cannot help.", ha="center",
             fontsize=6.2, color="#555555")
    _save(fig, "fig7_rl_p4r9_controlled_generation")
    plt.close(fig)


# ------------------------------------------------------------------ main

def build(data_only: bool = False) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    pal = palette_check()
    (FIG / "palette_check.json").write_text(json.dumps(pal, indent=1) + "\n")
    if not pal["pass"]:
        raise SystemExit("palette check failed")
    data = {name: fn() for name, fn in FIGDATA.items()}
    for name, rows in data.items():
        (FIG / f"{name}.csv").write_text(write_csv(name, rows))
    for name, (h, r, cap) in tables().items():
        (TAB / f"{name}.md").write_text(md_table(h, r, cap))
        (TAB / f"{name}.tex").write_text(tex_table(h, r, cap))
        (TAB / f"{name}_tabular.tex").write_text(tex_tabular(h, r, cap))
    if data_only:
        return
    plt = _mpl()
    fig1(plt)
    fig2(plt, data["fig2_budget_curves"])
    fig3s(plt, data["fig3_decomposition_summary"])
    fig3(plt, data["fig3_validity_vs_effect"])
    fig3c(plt, data["fig3c_validity_stages_by_operator"])
    fig4(plt, data["fig4_reward_signal"])
    fig5(plt, data["fig5_evaluator_agreement"])
    fig6(plt, data["fig6_selection_transfer"])
    fig7(plt, data["fig7_rl_p4r9_controlled_generation"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true", help="CSV, tables and palette check only (no matplotlib)")
    build(ap.parse_args().data)
    print(f"wrote {FIG.relative_to(HERE)} and {TAB.relative_to(HERE)}")


if __name__ == "__main__":
    main()
