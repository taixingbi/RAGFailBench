"""Paper 3 manuscript preparation (D107): decomposition, claim registry, figure data and tables are reproducible
from the committed artifacts, and the decomposition reproduces the registered headline numbers."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import paper3_claims as CL  # noqa: E402
import paper3_decomposition as DE  # noqa: E402
import paper3_figures as FI  # noqa: E402

DEC = json.loads(DE.OUT.read_text())
P4A = json.loads((HERE / "reports/rl_p4a/results.json").read_text())
P3B = json.loads((HERE / "reports/rl_p3b/results.json").read_text())
AUDIT = json.loads((HERE / "reports/rl_p4r/phase1_audit.json").read_text())["B_training_groups"]
A = DEC["validity_effectiveness"]


def _ve(node):
    return node["delta_ve_pp"]["est"], node["delta_ve_pp"]["ci95"]


# ------------------------------------------------------------------ decomposition

def test_decomposition_reproduces_registered_headlines():
    h = P4A["multi_seed"]["primary_hierarchical"]
    assert _ve(A["rl_p4a"]["grpo4_vs_base8"]["hierarchical"]) == (h["mean_diff_pp"], h["ci95_pp"])
    e = P4A["multi_seed"]["primary_eval_only"]
    assert _ve(A["rl_p4a"]["grpo4_vs_base8"]["eval_only"]) == (e["mean_diff_pp"], e["ci95_pp"])
    for op, n in P4A["multi_seed"]["per_operator"].items():
        assert _ve(A["rl_p4a"]["grpo4_vs_base8"]["per_operator"][op]) == (n["mean_diff_pp"], n["ci95_pp"])
    for n_, node in P4A["multi_seed"]["by_N_vs_base_same_N"].items():
        assert _ve(A["rl_p4a"]["by_N_same_budget"][n_]) == (node["mean_diff_pp"], node["ci95_pp"])
    for s in ("s11", "s22", "s33"):
        p = P4A["per_seed"][s]["primary"]
        assert _ve(A["rl_p4a"]["grpo4_vs_base8"]["per_seed"][s]) == (p["diff_pp"], p["ci95_pp"])
    p = P4A["per_seed"]["p3a"]["primary"]          # D073 single-cache re-analysis: +6.41
    assert _ve(A["rl_p4a"]["p3a_adapter_reanalysis_grpo4_vs_base8"]) == (p["diff_pp"], p["ci95_pp"])
    assert _ve(A["rl_p3b"]["B06_minus_B03"]["overall"]) == (P3B["primary"]["diff_pp"], P3B["primary"]["ci95_pp"])
    assert P3B["primary"]["diff_pp"] == 5.9 and p["diff_pp"] == 6.41   # registered vs re-analysis, both kept


def _nodes(d):
    if isinstance(d, dict):
        if "delta_ve_pp" in d:
            yield d
        for v in d.values():
            yield from _nodes(v)


def test_shapley_split_is_exact_and_ve_is_validity_times_effect():
    nodes = list(_nodes(A))
    assert len(nodes) >= 40
    for n in nodes:
        assert n["identity_check_max_abs_error"] < 1e-12
        parts = n["ve_validity_part_pp"]["est"] + n["ve_effect_given_valid_part_pp"]["est"]
        assert abs(parts - n["delta_ve_pp"]["est"]) <= 0.011
        b = n["base"]
        assert abs(b["V"] * b["EV"] - b["VE"]) <= 1e-3
        share = n["validity_share_of_delta_ve"]
        assert (share["est"] is None) == (n["delta_ve_pp"]["ci95"][0] <= 0)


def test_validity_stage_split_is_exact_and_matches_the_validity_rows():
    """D108: V = F x D|F x J|D, the 3-factor Shapley split sums to dV, and dV equals the D107 validity rows."""
    vs = A["rl_p4a"]["validity_stages"]
    pairs = [(vs["grpo1_vs_base1"]["overall"], A["rl_p4a"]["grpo1_vs_base1"]["hierarchical"]),
             (vs["grpo4_vs_base8"]["overall"], A["rl_p4a"]["grpo4_vs_base8"]["hierarchical"])]
    pairs += [(vs["grpo1_vs_base1"]["per_operator"][op], A["rl_p4a"]["grpo1_vs_base1"]["per_operator"][op])
              for op in DE.OPS]
    for st, ref in pairs:
        assert st["identity_check_max_abs_error"] < 1e-12
        for k in ("est", "ci95"):                                          # same estimator, same draws
            assert st["delta_validity_pp"][k] == ref["delta_validity_pp"][k]
        for side in ("base", "arm_seed_mean"):
            r = st[side]
            if side == "base":
                prod = r["format_valid"] * r["deterministic_given_format"] * r["judge_given_deterministic"]
                assert abs(prod - r["validity"]) <= 2e-4
        parts = sum(st[f"validity_part_{k}_pp"]["est"] for k in
                    ("format_valid", "deterministic_given_format", "judge_given_deterministic"))
        assert abs(parts - st["delta_validity_pp"]["est"]) <= 0.011
    reasons = vs["deterministic_reasons"]
    assert all(reasons[m]["det_valid_flag_mismatches"] == 0 for m in ("base", "s11", "s22", "s33"))


def test_annotation_power_reproduces_and_s0_matches_the_automatic_gain():
    import paper3_annotation_power as PW
    assert json.dumps(PW.build(), indent=1, sort_keys=True) + "\n" == PW.OUT.read_text()
    d = json.loads(PW.OUT.read_text())
    s0 = d["designs"]["full"]["scenarios"]["S0_automatic_labels_correct"]
    assert s0["human_delta_pp"] == s0["automatic_delta_pp"] == \
        A["rl_p4a"]["grpo1_vs_base1"]["hierarchical"]["delta_validity_pp"]["est"]
    for m in ("original", "grpo"):
        assert abs(sum(d["strata"][m]["share"].values()) - 1) < 1e-3
    # D109 validity-first designs: parseable-stage shares sum to 1; the automated parseable gain matches the records
    v = d["d109_validity_first"]
    for m, ops in v["parseable_weights"].items():
        for op, w in ops.items():
            assert abs(w["DR"] + w["JF"] + w["JP"] - 1) < 1e-3, (m, op)
    for row in v["designs"].values():
        assert row["validity_items"] == sum(sum(c.values()) for c in row["cells"].values())
        for s in row["scenarios"].values():
            assert s["deff=1.25"]["ci95_halfwidth_pp"] >= s["deff=1.0"]["ci95_halfwidth_pp"]
    assert v["automated_delta_population_pp"] == \
        A["rl_p4a"]["grpo1_vs_base1"]["hierarchical"]["delta_validity_pp"]["est"]


def test_reward_signal_matches_the_phase1_audit():
    rs = DEC["reward_signal"]
    assert rs["available"]
    for op, a in AUDIT.items():
        assert rs[op]["groups"] == a["groups"]
        assert round(rs[op]["validity_tier_share"]["est"], 3) == a["validity_tier_share"]
        assert round(rs[op]["effect_share"]["est"], 4) == a["effect_share_of_within_group_variance"]
        assert round(rs[op]["type_correctness_share"]["est"], 4) == a["type_correctness_share_of_within_group_variance"]
        lo, hi = rs[op]["validity_tier_share"]["ci95"]
        assert lo <= rs[op]["validity_tier_share"]["est"] <= hi


def test_provenance_hashes_match_committed_inputs():
    for rel, sha in DEC["provenance"]["inputs"].items():
        assert hashlib.sha256((HERE / rel).read_bytes()).hexdigest() == sha, rel
    man = json.loads(DE.ROLLOUT_MANIFEST.read_text())["source_rollouts"]
    assert {Path(k).stem: v for k, v in DEC["reward_signal"]["inputs"].items()} == man


def test_decomposition_rebuilds_identically():
    new = json.loads(json.dumps(DE.build(), sort_keys=True))
    old = json.loads(DE.OUT.read_text())
    for o in (old, new):
        o["provenance"].pop("python_used", None)
    assert new == old


# ------------------------------------------------------------------ claims, figures, tables

def test_every_registered_claim_matches_its_artifact():
    bad = [r for r in map(CL.check, CL.REGISTRY) if not r["ok"]]
    assert not bad, bad
    assert len({c["id"] for c in CL.REGISTRY}) == len(CL.REGISTRY)


def test_claim_checker_rejects_a_wrong_value():
    c = dict(next(c for c in CL.REGISTRY if c["id"] == "1.1"))
    assert CL.check(c)["ok"]
    assert not CL.check({**c, "expected": 6.79})["ok"]
    g = dict(next(c for c in CL.REGISTRY if c["id"] == "5.6g1"))
    assert not CL.check({**g, "expected": True})["ok"]


@pytest.mark.parametrize("name", sorted(FI.FIGDATA))
def test_figure_data_is_byte_stable(name):
    assert FI.write_csv(name, FI.FIGDATA[name]()) == (FI.FIG / f"{name}.csv").read_text()


def test_tables_are_byte_stable_and_keep_failed_thresholds_visible():
    for name, (h, r, cap) in FI.tables().items():
        assert FI.md_table(h, r, cap) == (FI.TAB / f"{name}.md").read_text()
        assert FI.tex_table(h, r, cap) == (FI.TAB / f"{name}.tex").read_text()
        assert FI.tex_tabular(h, r, cap) == (FI.TAB / f"{name}_tabular.tex").read_text()
    t5 = (FI.TAB / "T5_evaluator_agreement.md").read_text()
    assert "0.3995" in t5 and "| 0.400 [" not in t5          # partial kappa failed the 0.40 bar
    t6 = (FI.TAB / "T6_repair_tests.md").read_text()
    assert "inconclusive" in t6 and "G1:FAIL G2:pass G3:pass G4:pass" in t6


def test_palette_passes_the_colour_vision_check():
    assert FI.palette_check()["pass"]
    assert FI.rnd(0.4365, 3) == "+0.437" and FI.rnd(-0.0004, 3) == "0.000"


# ------------------------------------------------------------------ manuscript (D110)

def test_manuscript_audit_finds_no_problem():
    import paper3_manuscript_audit as MA
    res = MA.audit()
    assert res["problems"] == [], res["problems"][:5]
    s = res["summary"]
    assert s["failed"] == 0 and s["untagged_digit_lines"] == 0 and s["claim_values"] > 200
    assert all(a["exists"] for a in res["assets"])


def test_manuscript_audit_rejects_a_wrong_displayed_value():
    import paper3_manuscript_audit as MA
    vals = MA.registry_values()
    assert MA.agrees("+6.8", vals["1.1"]["value"])[0]
    assert MA.agrees("6.78", vals["1.1"]["value"])[0]
    assert not MA.agrees("+6.9", vals["1.1"]["value"])[0]
    assert MA.agrees("17.6", vals["1.1g"]["value"], 100.0)[0]
    assert not MA.agrees("$-1.3$", vals["1.3d"]["value"])[0]
    assert MA.agrees("10{,}000", 10000)[0] and MA.agrees("three", 3)[0]


def test_manuscript_bibliography_is_the_cited_subset_without_notes():
    import paper3_manuscript_audit as MA
    bib = (MA.PAPER / "references.bib").read_text()
    keys = set(__import__("re").findall(r"@\w+\{([^,]+),", bib))
    alltext = "".join(MA.strip_comments(f.read_text()) for f in MA.tex_files())
    cited = {k.strip() for m in __import__("re").finditer(r"\\cite[pt]?\{([^}]*)\}", alltext)
             for k in m.group(1).split(",")}
    assert keys == cited
    assert "\n  note" not in bib


# ------------------------------------------------------------------ Appendix G sampling plan (D111)

def test_case_sampling_frame_and_approval_guard(monkeypatch):
    import paper3_case_sampling as CS
    cells = CS.frame()
    per_model = {m: sum(len(v) for (o, mm, s), v in cells.items() if mm == m) for m in CS.FILES}
    assert per_model["original"] <= 585 * 8 and per_model["grpo"] <= 3 * 585 * 8
    assert all(cells.get((o, m, s)) for o in CS.OPERATORS for m in CS.FILES for s in CS.STAGES)
    # sub-streams are fixed by seed and cell, independent of other cells
    a = CS.substream(1, ("x", "y", "z")).random()
    assert a == CS.substream(1, ("x", "y", "z")).random() != CS.substream(2, ("x", "y", "z")).random()
    before = CS.OUT.read_bytes() if CS.OUT.exists() else None
    monkeypatch.setattr(sys, "argv", ["paper3_case_sampling.py", "--seed", "1"])
    with pytest.raises(SystemExit) as e:
        CS.main()
    assert "refusing to draw" in str(e.value)
    assert (CS.OUT.read_bytes() if CS.OUT.exists() else None) == before     # an unapproved call writes nothing
