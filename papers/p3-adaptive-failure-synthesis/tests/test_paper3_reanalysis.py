"""Paper 3 / D112 re-analysis: reproducibility, exact identities, the TRL advantage formula, the Appendix G draw and
the figure-data provenance. CPU only, offline."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import paper3_case_sampling as CS  # noqa: E402
import paper3_decomposition as DE  # noqa: E402
import paper3_reanalysis as RA  # noqa: E402

R = json.loads(RA.OUT.read_text())
DEC = json.loads(DE.OUT.read_text())["validity_effectiveness"]["rl_p4a"]
W = R["within_operator_decomposition"]


@pytest.mark.parametrize("c", ["grpo4_vs_base8", "grpo1_vs_base1"])
def test_pooled_rows_reproduce_the_committed_decomposition(c):
    new, old = W[c]["hierarchical_pages_seeds"]["pooled"], DEC[c]["hierarchical"]
    assert new["delta_ve_pp"] == old["delta_ve_pp"]                       # registered VE estimate and CI
    assert new["validity_part_pp"] == old["ve_validity_part_pp"]
    assert new["effectiveness_part_pp"] == old["ve_effect_given_valid_part_pp"]
    assert R["reproduces_committed_pooled_decomposition"][c] is True


@pytest.mark.parametrize("c", ["grpo4_vs_base8", "grpo1_vs_base1"])
def test_within_operator_split_is_exact_and_reconstructs_the_registered_total(c):
    h = W[c]["hierarchical_pages_seeds"]
    assert h["identity_check_max_abs_error"] < 1e-12 and h["identity_check_bootstrap_max_abs_error"] < 1e-12
    w = h["within_operator"]
    assert abs(w["validity_part_pp"]["est"] + w["effectiveness_part_pp"]["est"] - w["delta_ve_pp"]["est"]) <= 0.011
    # equal operator sizes (195 each): the equal-weight total equals the registered pooled total
    assert set(h["prompts_per_operator"].values()) == {195}
    assert w["delta_ve_pp"]["est"] == h["pooled"]["delta_ve_pp"]["est"]
    comp = h["composition"]
    assert abs(comp["pooled_delta_effect_within_pp"]["est"] + comp["pooled_delta_effect_composition_pp"]["est"]
               - h["pooled"]["delta_effect_given_valid_pp"]["est"]) <= 0.011


def test_question_structure_and_question_clusters():
    q = R["question_structure_check"]
    assert q["distinct_question_ids"] == q["distinct_question_texts"] == 195 and q["prompts"] == 585
    assert q["questions_in_more_than_one_page"] == 0 and q["pages"] == 115
    assert W["grpo4_vs_base8"]["questions_seeds"]["clusters"] == 195
    assert W["grpo4_vs_base8"]["hierarchical_pages_seeds"]["clusters"] == 115


def test_simpson_reversal_is_explained_by_composition():
    h = W["grpo4_vs_base8"]["hierarchical_pages_seeds"]
    assert all(h["per_operator"][o]["delta_effect_given_valid_pp"]["est"] > 0 for o in RA.OPS)
    assert h["pooled"]["delta_effect_given_valid_pp"]["est"] < 0
    assert h["composition"]["pooled_delta_effect_composition_pp"]["ci95"][1] < 0


def test_trl_advantage_formula_and_exact_term_split():
    g = [{"status": "valid", "reward": None, "components": {"effect": e, "type_correctness": t, "preservation": 1.0,
                                                             "diversity": 0.5, "quality": 1.0}, "completion": "{}",
          "prompt_id": "x", "operator": "partial_evidence"} for e, t in ((1, .9), (0, .2), (1, .5))]
    g += [{"status": "invalid", "reward": -0.5, "components": {}, "completion": "{}", "prompt_id": "x",
           "operator": "partial_evidence"},
          {"status": "format_invalid", "reward": -1.0, "components": {}, "completion": "{", "prompt_id": "x",
           "operator": "partial_evidence"}]
    for x in g[:3]:
        x["reward"] = 0.2 + 0.8 * sum(RA.W[k] * v for k, v in x["components"].items()) - 0.1
    r, Z, st, err = RA.group_terms(g)
    assert err < 1e-12 and np.allclose(Z.sum(1), r) and np.allclose(Z[:3, 6], -0.1)
    A = RA.advantages(r)
    assert np.allclose(A, (r - r.mean()) / (r.std(ddof=1) + 1e-4))            # TRL 1.19.0, Bessel-corrected std
    rec = RA.group_record(g, "s", 0)
    assert abs(rec["C"].sum() - rec["energy"]) < 1e-9                        # attribution sums to sum_i A_i^2
    assert abs(rec["energy"] - 4 * r.std(ddof=1) ** 2 / (r.std(ddof=1) + 1e-4) ** 2) < 1e-9
    assert np.allclose(RA.advantages(np.full(8, -0.5)), 0.0)                 # zero-variance group: no signal


def test_normalized_shares_and_reconstruction():
    n = R["normalized_advantages"]
    assert n["reward_reconstruction_max_abs_error"] < 1e-9
    assert all(v["share_of_150_largest_gaps_on_step_boundaries"] == 1.0 for v in n["step_structure_check"].values())
    for o in RA.OPS:
        s = n["per_operator"][o]["normalized_energy_share"]
        assert abs(sum(s.values()) - 1) < 1e-3
        assert s["effect"] > 0.1                                               # D110 "almost no information" refuted
        assert abs(sum(n["per_operator"][o]["group_frequency"].values()) - 1) < 1e-3


def test_stage_split_matches_d108_where_it_overlaps():
    old = json.loads(DE.OUT.read_text())["validity_effectiveness"]["rl_p4a"]["validity_stages"]
    new = R["validity_stages_by_budget"]
    for c in ("grpo1_vs_base1", "grpo4_vs_base8"):
        for k in ("validity_part_format_valid_pp", "validity_part_deterministic_given_format_pp",
                  "validity_part_judge_given_deterministic_pp"):
            assert new[c]["overall"][k] == old[c]["overall"][k]


def test_appendix_g_draw_reproduces(tmp_path, monkeypatch):
    committed = CS.OUT.read_bytes()
    man = json.loads(CS.MANIFEST.read_text())
    assert man["seed"] == CS.APPROVED_SEED == 2467373847 and man["replacements"] == []
    assert man["rl_p4r9_accessed"] is False and not any("p4r9" in p for ps in CS.FILES.values() for p in ps)
    monkeypatch.setattr(CS, "OUT", tmp_path / "g.jsonl")
    monkeypatch.setattr(CS, "MANIFEST", tmp_path / "m.json")
    monkeypatch.setattr(sys, "argv", ["x", "--seed", str(CS.APPROVED_SEED), "--approved"])
    CS.main()
    assert (tmp_path / "g.jsonl").read_bytes() == committed
    rows = [json.loads(x) for x in committed.decode().splitlines()]
    assert len(rows) == 18 and all(abs(r["selection_probability"] * r["cell_size"] - 1) < 1e-12 for r in rows)
    assert sorted({r["prompt_id"] for r in rows}) == man["annotation_frame_exclusion_prompt_ids"]


def test_figure_a3_annotation_is_read_from_artifacts():
    src = (HERE / "scripts" / "paper3_figures.py").read_text()
    assert "A0 itself had 6" not in src
    assert R["figure_a3_provenance"]["A0"]["median_a4_target_count"] == 6.0


def test_reanalysis_figure_data_is_byte_stable(tmp_path, monkeypatch):
    import paper3_figures as FI
    import paper3_reanalysis_figures as RF
    committed = {p.name: p.read_bytes() for p in list(FI.FIG.glob("figR*.csv")) + list(FI.TAB.glob("TR*"))}
    monkeypatch.setattr(RF, "FIG", tmp_path)
    monkeypatch.setattr(RF, "TAB", tmp_path)
    RF.build(data_only=True)
    fresh = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert fresh == committed and len(committed) == 13
