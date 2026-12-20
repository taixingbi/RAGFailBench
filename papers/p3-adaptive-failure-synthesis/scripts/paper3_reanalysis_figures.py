"""Paper 3 / D112: figures and tables of the post-hoc re-analysis. CPU only, offline, $0.

Reads ``reports/paper3/reanalysis_d112.json`` and ``reports/paper3/decomposition.json`` only and writes

    reports/paper3/figures/figR<k>_<name>.{pdf,png,csv}
    reports/paper3/tables/TR<k>_<name>.{md,tex}

Same build rules and palette as ``paper3_figures.py`` (one axis per panel, a 95% CI on every estimate, colour follows
the operator, labels never by colour alone). The D110 figures are not changed by this script.

    python scripts/paper3_reanalysis_figures.py          # everything
    python scripts/paper3_reanalysis_figures.py --data   # CSV and tables only (no matplotlib)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
from paper3_claims import get  # noqa: E402
from paper3_figures import (COL, FIG, OP_LABEL, OPS, TAB, _mpl, _save, _vgrid, fmt_ci, md_table,  # noqa: E402
                            tex_tabular, write_csv)

R = "reports/paper3/reanalysis_d112.json"
DEC = "reports/paper3/decomposition.json"
W = "within_operator_decomposition"
CONTRASTS = (("grpo1_vs_base1", "GRPO@1 vs original@1 (matched)"),
             ("grpo4_vs_base8", "GRPO@4 vs original@8 (registered)"))


def e3(path: str, key: str):
    d = get(path, key)
    return d["est"], d["ci95"][0], d["ci95"][1]


# ------------------------------------------------------------------ data

def r1_data() -> list[dict]:
    rows = []
    for c, lab in CONTRASTS:
        base = f"{W}/{c}/hierarchical_pages_seeds"
        for o in OPS:
            for q, k in (("delta_effect_given_valid", "delta_effect_given_valid_pp"),
                         ("delta_validity", "delta_validity_pp"),
                         ("validity_part", "validity_part_pp"), ("effectiveness_part", "effectiveness_part_pp")):
                e, lo, hi = e3(R, f"{base}/per_operator/{o}/{k}")
                rows.append({"contrast": c, "scope": o, "quantity": q, "est_pp": e, "lo_pp": lo, "hi_pp": hi})
        for scope, sect, ks in (("within_operator", "within_operator",
                                 ("validity_part_pp", "effectiveness_part_pp", "delta_ve_pp")),
                                ("pooled", "pooled", ("validity_part_pp", "effectiveness_part_pp", "delta_ve_pp",
                                                      "delta_effect_given_valid_pp")),
                                ("composition", "composition", ("pooled_delta_effect_within_pp",
                                                                "pooled_delta_effect_composition_pp"))):
            for k in ks:
                e, lo, hi = e3(R, f"{base}/{sect}/{k}")
                rows.append({"contrast": c, "scope": scope, "quantity": k.replace("_pp", ""), "est_pp": e,
                             "lo_pp": lo, "hi_pp": hi})
    return rows


def r2_data() -> list[dict]:
    rows = []
    S = "validity_stages_by_budget"
    for c, lab in (("grpo1_vs_base1", "1 vs 1"), ("grpo2_vs_base2", "2 vs 2"), ("grpo4_vs_base4", "4 vs 4"),
                   ("grpo8_vs_base8", "8 vs 8"), ("grpo4_vs_base8", "4 vs 8 (registered)")):
        for st, k in (("format", "validity_part_format_valid_pp"),
                      ("rules", "validity_part_deterministic_given_format_pp"),
                      ("judges", "validity_part_judge_given_deterministic_pp")):
            e, lo, hi = e3(R, f"{S}/{c}/overall/{k}")
            rows.append({"contrast": lab, "stage": st, "scope": "all", "est_pp": e, "lo_pp": lo, "hi_pp": hi})
    for c, lab in (("grpo1_vs_base1", "1 vs 1"), ("grpo4_vs_base8", "4 vs 8 (registered)")):
        for o in OPS:
            for st, k in (("format", "validity_part_format_valid_pp"),
                          ("rules", "validity_part_deterministic_given_format_pp"),
                          ("judges", "validity_part_judge_given_deterministic_pp")):
                e, lo, hi = e3(R, f"{S}/{c}/per_operator/{o}/{k}")
                rows.append({"contrast": lab, "stage": st, "scope": o, "est_pp": e, "lo_pp": lo, "hi_pp": hi})
    return rows


def r3_data() -> list[dict]:
    rows = []
    for o in OPS:
        n = f"normalized_advantages/per_operator/{o}"
        for term, raw_key in (("tier", "validity_tier_share"), ("effect", "effect_share")):
            raw = get(DEC, f"reward_signal/{o}/{raw_key}")
            rows.append({"operator": o, "term": term, "measure": "raw within-group SS share (D107)",
                         "est": raw["est"], "lo": raw["ci95"][0], "hi": raw["ci95"][1]})
            b = get(R, f"{n}/bootstrap/{term}_share_ci95")
            rows.append({"operator": o, "term": term, "measure": "normalized advantage energy share (D112)",
                         "est": get(R, f"{n}/normalized_energy_share/{term}"), "lo": b[0], "hi": b[1]})
    return rows


# ------------------------------------------------------------------ tables

def tables() -> dict:
    out = {}
    head = ["Contrast", "Scope", "Validity part (pp)", "Effectiveness part (pp)", "ΔVE (pp)"]
    rows = []
    for c, lab in CONTRASTS:
        b = f"{W}/{c}/hierarchical_pages_seeds"
        for scope, nm in (("within_operator", "Within-operator, equal weights (primary, PH)"),
                          ("pooled", "Pooled (D107, secondary)")):
            rows.append([lab, nm, fmt_ci(*e3(R, f"{b}/{scope}/validity_part_pp")),
                         fmt_ci(*e3(R, f"{b}/{scope}/effectiveness_part_pp")),
                         fmt_ci(*e3(R, f"{b}/{scope}/delta_ve_pp"))])
        rows.append([lab, "Pooled ΔE|V: within-operator / composition",
                     fmt_ci(*e3(R, f"{b}/composition/pooled_delta_effect_within_pp")),
                     fmt_ci(*e3(R, f"{b}/composition/pooled_delta_effect_composition_pp")),
                     fmt_ci(*e3(R, f"{b}/pooled/delta_effect_given_valid_pp"))])
    out["TR1_within_operator_decomposition"] = (
        head, rows, "Post hoc (D112). Within-operator Shapley split of the valid-and-effective (VE) yield difference, "
        "equal operator weights, versus the pooled split. Third row of each contrast: the pooled change in "
        "effectiveness given validity (last column) split into the within-operator change and the operator-"
        "composition change (exact). 95% CIs: paired page-and-seed bootstrap, B = 10,000, seed 2026. The registered "
        "endpoint is the pooled ΔVE GRPO@4 - original@8, unchanged.")
    head = ["Contrast", "Operator", "ΔV (pp)", "ΔE|V (pp)", "Original V / E|V", "GRPO V / E|V",
            "Valid-share π original → GRPO"]
    rows = []
    for c, lab in CONTRASTS:
        b = f"{W}/{c}/hierarchical_pages_seeds"
        for o in OPS:
            rb = get(R, f"{b}/rates/base/{o}")
            ra = get(R, f"{b}/rates/grpo_seed_mean/{o}")
            p = get(R, f"{b}/per_operator/{o}/valid_share_pi")
            rows.append([lab, OP_LABEL[o], fmt_ci(*e3(R, f"{b}/per_operator/{o}/delta_validity_pp")),
                         fmt_ci(*e3(R, f"{b}/per_operator/{o}/delta_effect_given_valid_pp")),
                         f"{rb['V']:.3f} / {rb['E']:.3f}", f"{ra['V']:.3f} / {ra['E']:.3f}",
                         f"{p['base']:.3f} → {p['grpo']:.3f}"])
    out["TR2_operator_rates_and_composition"] = (
        head, rows, "Post hoc (D112). Per-operator held-out validity V and effectiveness given validity E|V, and each "
        "operator's share π of all valid picks. GRPO's validity gain is largest for the operators with the lowest "
        "E|V, so π moves away from SHN (E|V ≈ 0.95): the pooled E|V falls although E|V does not fall in any operator.")
    head = ["Contrast", "Scope", "Format (pp)", "Rules | format (pp)", "Judges | rules (pp)", "ΔV (pp)"]
    rows = []
    S = "validity_stages_by_budget"
    for c, lab in (("grpo1_vs_base1", "GRPO@1 vs original@1"), ("grpo2_vs_base2", "GRPO@2 vs original@2"),
                   ("grpo4_vs_base4", "GRPO@4 vs original@4"), ("grpo8_vs_base8", "GRPO@8 vs original@8"),
                   ("grpo4_vs_base8", "GRPO@4 vs original@8 (registered)")):
        scopes = [("overall", "All operators")]
        if c in ("grpo1_vs_base1", "grpo4_vs_base8"):
            scopes += [(f"per_operator/{o}", OP_LABEL[o]) for o in OPS]
        for sk, nm in scopes:
            p = f"{S}/{c}/{sk}"
            rows.append([lab, nm, fmt_ci(*e3(R, f"{p}/validity_part_format_valid_pp")),
                         fmt_ci(*e3(R, f"{p}/validity_part_deterministic_given_format_pp")),
                         fmt_ci(*e3(R, f"{p}/validity_part_judge_given_deterministic_pp")),
                         fmt_ci(*e3(R, f"{p}/delta_validity_pp"))])
    out["TR3_validity_stages_by_budget"] = (
        head, rows, "Post hoc (D112). Exact three-factor Shapley split of the held-out validity difference into "
        "format, deterministic rules given format and held-out judges given rules, by selection budget. The split "
        "depends on the budget because best-of-N selection uses the training reward, whose validity gate includes the "
        "same parser and rules. Do not combine rows of different contrasts.")
    head = ["Operator", "Tier share raw (D107)", "Tier share normalized", "Effect share raw (D107)",
            "Effect share normalized", "Effect share, all-valid groups", "Groups: all-valid / mixed / no valid / zero σ"]
    rows = []
    for o in OPS:
        n = f"normalized_advantages/per_operator/{o}"
        raw_t, raw_e = get(DEC, f"reward_signal/{o}/validity_tier_share"), get(DEC, f"reward_signal/{o}/effect_share")
        bt = get(R, f"{n}/bootstrap")
        gf = get(R, f"{n}/group_frequency")
        nov = gf["all_format_invalid"] + gf["all_rule_or_judge_invalid"] + gf["invalid_mixed_tiers"]
        rows.append([OP_LABEL[o],
                     f"{raw_t['est']:.3f} [{raw_t['ci95'][0]:.3f}, {raw_t['ci95'][1]:.3f}]",
                     f"{get(R, f'{n}/normalized_energy_share/tier'):.3f} [{bt['tier_share_ci95'][0]:.3f}, "
                     f"{bt['tier_share_ci95'][1]:.3f}]",
                     f"{raw_e['est']:.3f} [{raw_e['ci95'][0]:.3f}, {raw_e['ci95'][1]:.3f}]",
                     f"{get(R, f'{n}/normalized_energy_share/effect'):.3f} [{bt['effect_share_ci95'][0]:.3f}, "
                     f"{bt['effect_share_ci95'][1]:.3f}]",
                     f"{get(R, f'{n}/by_group_kind/all_valid/normalized_energy_share/effect'):.3f}",
                     f"{gf['all_valid']:.3f} / {gf['mixed_validity']:.3f} / {nov:.3f} / "
                     f"{get(R, f'{n}/zero_std'):.3f}"])
    out["TR4_normalized_advantages"] = (
        head, rows, "Post hoc (D112), RL-P4a training groups (3 seeds x 800 groups of 8, development prompts, "
        "automatic labels). Raw: share of the pooled within-group reward sum of squares (D107). Normalized: share of "
        "the advantage energy sum_i A_i^2 under TRL 1.19.0's group normalization, attributed to reward terms by "
        "C_j = sum_i A_i A_ij (sums to 1 over the seven terms; covariances split symmetrically). CIs: prompt bootstrap. "
        "Not a gradient measurement: token counts and log-probabilities were not saved.")
    head = ["Term removed", *[OP_LABEL[o] for o in OPS]]
    rows = []
    for t in ("tier", "effect", "type_correctness", "preservation", "diversity", "quality", "penalty"):
        cells = []
        for o in OPS:
            r = get(R, f"normalized_advantages/per_operator/{o}/component_removal/{t}")
            cells.append(f"top-1 {r['top1_changed']:.2f}; τ {r['mean_kendall_tau']:.2f}; Δ‖A‖² {r['mean_rel_change']:.2f}"
                         if r["top1_changed"] is not None else "n/a")
        rows.append([t.replace("_", " "), *cells])
    out["TR5_component_removal"] = (
        head, rows, "Post hoc (D112). Removing one reward term and re-normalizing within the group: share of groups "
        "whose top-advantage completion changes, mean Kendall τ-b between the original and the new advantages, and "
        "mean relative change of the advantage vector. Groups with nonzero reward variance.")
    return out


# ------------------------------------------------------------------ figures

def figR1(plt, rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"wspace": 1.25, "width_ratios": [1, 1]})
    a, b = axes
    # (a) per-operator ΔE|V, both contrasts; pooled ΔE|V in grey
    labels = []
    y = 0
    for c, lab in CONTRASTS:
        for o in OPS:
            r = next(x for x in rows if x["contrast"] == c and x["scope"] == o and
                     x["quantity"] == "delta_effect_given_valid")
            mk = "o" if c == "grpo4_vs_base8" else "s"
            a.errorbar(r["est_pp"], y, xerr=[[r["est_pp"] - r["lo_pp"]], [r["hi_pp"] - r["est_pp"]]], fmt=mk, ms=4,
                       color=COL[o], capsize=1.8, lw=1.2)
            labels.append(f"{OP_LABEL[o]}, {'@4 vs @8' if c == 'grpo4_vs_base8' else '@1 vs @1'}")
            y += 1
        r = next(x for x in rows if x["contrast"] == c and x["scope"] == "pooled" and
                 x["quantity"] == "delta_effect_given_valid")
        a.errorbar(r["est_pp"], y, xerr=[[r["est_pp"] - r["lo_pp"]], [r["hi_pp"] - r["est_pp"]]], fmt="D", ms=3.6,
                   color=COL["original"], capsize=1.8, lw=1.2)
        labels.append(f"Pooled, {'@4 vs @8' if c == 'grpo4_vs_base8' else '@1 vs @1'}")
        y += 1.4
    ys = [0, 1, 2, 3, 4.4, 5.4, 6.4, 7.4]
    a.set_yticks(ys, labels)
    a.set_ylim(8.1, -0.7)
    a.axvline(0, color="#555555", lw=0.6)
    a.set_xlabel("Δ effectiveness given validity, E|V (pp)")
    a.set_title("(a) Per operator vs pooled", loc="left")
    _vgrid(a)
    # (b) split of ΔVE: within-operator (primary) vs pooled, plus the composition part of the pooled effect term
    items = []
    for c, lab in CONTRASTS:
        tag = "@4 vs @8" if c == "grpo4_vs_base8" else "@1 vs @1"
        for scope, q, nm, col, mk in (
                ("within_operator", "validity_part", "Within: validity part", COL["grpo"], "o"),
                ("within_operator", "effectiveness_part", "Within: effectiveness part", COL["grpo"], "^"),
                ("pooled", "validity_part", "Pooled: validity part", COL["original"], "o"),
                ("pooled", "effectiveness_part", "Pooled: effectiveness part", COL["original"], "^"),
                ("composition", "pooled_delta_effect_composition", "Pooled ΔE|V: composition", COL["muted"], "x")):
            r = next(x for x in rows if x["contrast"] == c and x["scope"] == scope and x["quantity"] == q)
            items.append((f"{nm}, {tag}", r, col, mk))
    for i, (nm, r, col, mk) in enumerate(items):
        yy = i + (0.6 if i >= 5 else 0)
        b.errorbar(r["est_pp"], yy, xerr=[[r["est_pp"] - r["lo_pp"]], [r["hi_pp"] - r["est_pp"]]], fmt=mk, ms=4,
                   color=col, capsize=1.8, lw=1.2)
    b.set_yticks([i + (0.6 if i >= 5 else 0) for i in range(len(items))], [x[0] for x in items])
    b.set_ylim(len(items) + 0.2, -0.7)
    b.axvline(0, color="#555555", lw=0.6)
    b.set_xlabel("Contribution to ΔVE (pp); composition row: pp of E|V")
    b.set_title("(b) Split of the yield gain", loc="left")
    _vgrid(b)
    fig.text(0.5, -0.1, "Post hoc (D112). RL-P4a replication set, 3 GRPO seeds vs the original model, held-out "
                         "automatic labels; 95% CIs, paired page-and-seed bootstrap. Square: @1 vs @1; circle: @4 vs @8.",
             ha="center", fontsize=6.0, color="#555555")
    _save(fig, "figR1_within_operator_decomposition")
    plt.close(fig)


def figR2(plt, rows) -> None:
    fig, a = plt.subplots(figsize=(4.6, 2.6))
    contrasts = ["1 vs 1", "2 vs 2", "4 vs 4", "8 vs 8", "4 vs 8 (registered)"]
    stages = [("format", "o", "#444444"), ("rules", "s", "#888888"), ("judges", "^", "#BBBBBB")]
    for i, c in enumerate(contrasts):
        for k, (st, mk, col) in enumerate(stages):
            r = next(x for x in rows if x["contrast"] == c and x["stage"] == st and x["scope"] == "all")
            yy = i + (k - 1) * 0.24 + (0.4 if i == 4 else 0)
            a.errorbar(r["est_pp"], yy, xerr=[[r["est_pp"] - r["lo_pp"]], [r["hi_pp"] - r["est_pp"]]], fmt=mk, ms=3.8,
                       color=col, mec="#222222", mew=0.5, capsize=1.6, lw=1.1, label=st if i == 0 else None)
    a.set_yticks([0, 1, 2, 3, 4.4], [f"GRPO@{c.split()[0]} vs original@{c.split()[2]}" + (" (registered)"
                                     if "registered" in c else "") for c in contrasts])
    a.set_ylim(4.9, -0.6)
    a.axvline(0, color="#555555", lw=0.6)
    a.set_xlabel("Contribution to Δ held-out validity (pp)")
    a.legend(frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5), title="stage", title_fontsize=6.4)
    a.set_title("Validity stages by selection budget (all operators)", loc="left")
    _vgrid(a)
    fig.text(0.5, -0.1, "Post hoc (D112). Exact 3-factor Shapley split; 95% CIs, paired page-and-seed bootstrap.",
             ha="center", fontsize=6.0, color="#555555")
    _save(fig, "figR2_validity_stages_by_budget")
    plt.close(fig)


def figR3(plt, rows) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.2), gridspec_kw={"wspace": 0.6})
    for ax, term, title in ((axes[0], "tier", "(a) Validity-tier term"), (axes[1], "effect", "(b) Effect term")):
        for i, o in enumerate(OPS):
            for k, (m, mk, fill) in enumerate((("raw within-group SS share (D107)", "s", False),
                                                ("normalized advantage energy share (D112)", "o", True))):
                r = next(x for x in rows if x["operator"] == o and x["term"] == term and x["measure"] == m)
                yy = i + (k - 0.5) * 0.3
                ax.errorbar(r["est"], yy, xerr=[[r["est"] - r["lo"]], [r["hi"] - r["est"]]], fmt=mk, ms=4,
                            color=COL[o], mfc=COL[o] if fill else "white", capsize=1.6, lw=1.1)
        ax.set_yticks(range(3), [OP_LABEL[o] for o in OPS])
        ax.set_ylim(2.6, -0.6)
        ax.set_xlim(0, 1.02 if term == "tier" else 0.3)
        ax.set_xlabel("Share")
        ax.set_title(title, loc="left")
        _vgrid(ax)
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], marker="s", ls="", color="#555555", mfc="white", ms=4, label="raw SS share (D107)"),
          Line2D([], [], marker="o", ls="", color="#555555", ms=4, label="normalized advantage share (D112)")]
    fig.legend(handles=hs, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=6.4)
    fig.text(0.5, -0.2, "Post hoc (D112), RL-P4a training groups, automatic labels; prompt-bootstrap 95% CIs. "
                         "Open: raw reward variance; filled: TRL group-normalized advantages. Not a gradient measure.",
             ha="center", fontsize=6.0, color="#555555")
    _save(fig, "figR3_normalized_advantages")
    plt.close(fig)


def build(data_only: bool = False) -> None:
    data = {"figR1_within_operator_decomposition": r1_data(), "figR2_validity_stages_by_budget": r2_data(),
            "figR3_normalized_advantages": r3_data()}
    for name, rows in data.items():
        (FIG / f"{name}.csv").write_text(write_csv(name, rows))
    for name, (head, rows, cap) in tables().items():
        (TAB / f"{name}.md").write_text(md_table(head, rows, cap))
        (TAB / f"{name}.tex").write_text(tex_tabular(head, rows, cap))
    if data_only:
        return
    plt = _mpl()
    figR1(plt, data["figR1_within_operator_decomposition"])
    figR2(plt, data["figR2_validity_stages_by_budget"])
    figR3(plt, data["figR3_normalized_advantages"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true")
    build(ap.parse_args().data)
    print("wrote figR1-R3 and TR1-TR5")


if __name__ == "__main__":
    main()
