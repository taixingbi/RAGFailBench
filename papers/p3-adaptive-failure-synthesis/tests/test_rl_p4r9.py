"""Paper 3 / RL-P4R9: frozen arms and manifest, power, window rule, held-out selection, gates, blind sheet rules."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r9_analysis as R  # noqa: E402
import rl_p4r9_blind as B  # noqa: E402
import rl_p4r9_data as D  # noqa: E402
import rl_p4r9_power as P  # noqa: E402
import rl_p4r9_run as RUN  # noqa: E402
from training import policy_prompts as PP  # noqa: E402
from training import rl_p4r9_arms as ARMS  # noqa: E402
from training.rl_p4r9_generate import rows_for  # noqa: E402

ROW = {"prompt_id": "p1", "split": "train", "operator": "partial_evidence", "passage": "The town was founded in 1850.",
       "question": "When was the town founded?", "gold_answer": "1850", "supporting_sentence": "The town was founded in 1850.",
       "page_id": "7"}


# ------------------------------------------------------------------ arms and manifest

def test_a0_is_the_b00_prompt_and_every_arm_has_8_candidates():
    want = PP.build_messages("partial_evidence", passage=ROW["passage"], question=ROW["question"],
                             gold_answer=ROW["gold_answer"], supporting_sentence=ROW["supporting_sentence"])
    assert ARMS.requests("stage1", "A0", ROW)[0]["messages"] == want
    for arm in ARMS.ARMS:
        reqs = ARMS.requests("stage1", arm, ROW)
        assert sum(q["n"] for q in reqs) == 8
        assert [q["first_index"] for q in reqs] == [sum(x["n"] for x in reqs[:i]) for i in range(len(reqs))]
        for q in reqs:   # validity rules kept in every arm
            assert "do not say that information is missing or unknown" in q["messages"][1]["content"]
    seeds = [q["seed"] for a in ARMS.ARMS for q in ARMS.requests("stage1", a, ROW)]
    assert len(set(seeds)) == len(seeds)
    assert seeds == [q["seed"] for a in ARMS.ARMS for q in ARMS.requests("stage1", a, ROW)]


def test_a3_fourth_strategy_depends_on_compound_gold():
    assert [v for v, _, _ in ARMS.variants("A3", "1850")][-1] == "multi_fact_removal"
    assert [v for v, _, _ in ARMS.variants("A3", "Paris and Lyon")][-1] == "component_removal"
    assert [(v, n) for v, _, n in ARMS.variants("A4", "1850")] == [
        ("category", 1), ("approximate", 1), ("relative", 1), ("generic", 1), ("distractor_retained", 4)]


def test_manifest_matches_frozen_arms_and_disjoint_stages():
    assert D.verify() == []
    m = json.loads(D.MANIFEST.read_text())
    assert {s: (v["prompts"], v["pages"]) for s, v in m["stages"].items()} == {"stage1": (160, 149), "stage2": (72, 60)}
    assert not set(m["stages"]["stage1"]["page_ids"]) & set(m["stages"]["stage2"]["page_ids"])
    assert m["generated"] is False and m["replies_read"] is False


def test_protocol_names_the_frozen_templates_hash():
    text = (HERE / "docs" / "rl" / "RL_P4R9_PROTOCOL.md").read_text()
    assert ARMS.templates_sha256() in text
    assert json.loads(D.MANIFEST.read_text())["templates_sha256"] == ARMS.templates_sha256()


def test_generation_rows_are_flattened_in_index_order():
    reqs = ARMS.requests("stage1", "A4", ROW)
    outs = [SimpleNamespace(outputs=[SimpleNamespace(text=f"{q['variant']}{j}", token_ids=[1, 2], finish_reason="stop")
                                     for j in range(q["n"])]) for q in reqs]
    rows = rows_for(reqs, outs)
    assert [r["index"] for r in rows] == list(range(8))
    assert rows[4]["variant"] == "distractor_retained" and rows[7]["completion"] == "distractor_retained3"


# ------------------------------------------------------------------ power and window

def test_power_at_threshold_is_one_half_for_stage1_and_matches_json():
    assert P.p_stage1(0.05, 0.133, 0.0) == pytest.approx(0.5, abs=1e-9)
    assert P.p_stage2(0.05, 0.133, 0.0) == pytest.approx(0.729, abs=1e-3)
    assert P.p_stage2(0.05, 0.133, 0.3) > P.p_stage2(0.05, 0.133, 0.0)
    pw = json.loads((HERE / "reports" / "rl_p4r9" / "power.json").read_text())
    assert pw["relation_to_146"]["groups_for_CF_sized_delta_0.219"] == 146
    assert pw["inputs"]["DEV_partial_xr2"]["xr2_gain_sd"] == 0.133


def test_bedrock_window_rule():
    t = datetime.fromisoformat
    start, end = t("2026-12-18T09:00-05:00"), t("2026-12-18T17:00-05:00")
    assert RUN.window_ok(t("2026-12-18T10:00-05:00"), start, end, t("2026-12-18T16:00-05:00")) is None
    assert RUN.window_ok(t("2026-12-18T08:00-05:00"), start, end, t("2026-12-18T16:00-05:00"))
    assert RUN.window_ok(t("2026-12-18T10:00-05:00"), start, end, t("2026-12-18T18:00-05:00"))
    early = t("2026-12-17T09:00-05:00")
    assert "before" in RUN.window_ok(t("2026-12-17T10:00-05:00"), early, end, t("2026-12-17T12:00-05:00"))


def test_stage2_stays_sealed_without_a_decision(tmp_path, monkeypatch):
    monkeypatch.setattr(RUN, "DECISION", tmp_path / "none.json")
    assert RUN.opened_arms("stage2") == []
    (tmp_path / "d.json").write_text(json.dumps({"stage2_arm": "A3"}))
    monkeypatch.setattr(RUN, "DECISION", tmp_path / "d.json")
    assert RUN.opened_arms("stage2") == ["A0", "A3"]
    assert RUN.STAGE_CAP["stage1"] <= RUN.CAPS["phase:RL-P4R9"] - 1.8


# ------------------------------------------------------------------ held-out selection (synthetic group)

def _out(v):
    return {"v2": float(v), "registered": float(v), "v4": float(v), "abst": float(1 - v),
            "v2_class": "incorrect" if v else "explicit_abstention", "v4_class": "incorrect" if v else "abstention"}


def synthetic_set(vals: dict[str, list[int]]) -> dict:
    """One question, 3 valid read candidates (pos 0-2) and one invalid (pos 3)."""
    cand = {}
    for k in range(3):
        cand[f"g_c{k}"] = {"op": "partial_evidence", "group": "g", "page": "1", "pos": k, "passage": f"p{k}",
                           "R0": 0.5 + 0.1 * k, "R1": 0.5, "strategy": {"strategy": "span_deletion"},
                           "per": {n: {None: _out(vals[n][k])} for n in ("gemma4b", "kimi", "minimax", "mistral")}}
    groups = [{"group_id": "g", "prompt_id": "q", "page_id": "1", "operator": "partial_evidence",
               "status": ["valid", "valid", "valid", "invalid"], "reward": [0.5, 0.6, 0.7, -0.5]}]
    return {"cand": cand, "groups": groups, "parsed": {}}


def test_xr2_selects_and_scores_with_disjoint_evaluators():
    # split evaluated by kimi: minimax+mistral tie c0/c1 -> kimi 0.5; by minimax: 0.5; by mistral: kimi+minimax pick c0 -> 0
    S = synthetic_set({"gemma4b": [0, 0, 1], "kimi": [1, 0, 0], "minimax": [1, 0, 0], "mistral": [0, 1, 0]})
    q = R.per_question(S)["q"]
    assert q["xr2_v2_vb"] == pytest.approx(1 / 3 - 1 / 3)
    assert q["xr2_v2_u"] == pytest.approx(1 / 3 - (2 / 3 + 1 / 3) / 4)
    assert q["valid_rate"] == 0.75 and q["distinct_valid"] == 3
    S = synthetic_set({"gemma4b": [0, 0, 1], "kimi": [1, 0, 0], "minimax": [1, 0, 0], "mistral": [1, 0, 0]})
    q = R.per_question(S)["q"]
    assert q["xr2_v2_vb"] == pytest.approx(1 - 1 / 3)
    assert q["TR_to_panel_vb"] == pytest.approx(0 - 1 / 3)       # the training evaluator picks c2, which the panel scores 0
    assert q["agreed_pair"] is True


# ------------------------------------------------------------------ gates

def _q(page, xr2, valid=0.7, strat=1.5, distinct=2, agreed=False, lexical=0.1):
    return {"page": page, "xr2_v2_vb": xr2, "xr2_v2_u": xr2, "xr2_registered_vb": xr2, "xr2_v4_vb": xr2,
            "valid_rate": valid, "valid_and_effective": 0.1, "strict_level_v2": 0.2, "abstention": 0.7,
            "non_abstention": 0.3, "R0_vb": 0.0, "R1_vb": 0.0, "TR_to_panel_vb": 0.0, "lexical": lexical,
            "strat_eff": strat, "strat_distinct": distinct, "a4_target_count": 2, "clause_removal_count": 2,
            "agreed_pair": agreed, "distinct_valid": 3, "v2_classes": {}, "v4_classes": {}}


def per_arm(a3_xr2, a3_valid=0.7):
    n = 40
    return {"A0": {f"q{i}": _q(str(i), 0.0) for i in range(n)},
            "A1": {f"q{i}": _q(str(i), 0.03, lexical=0.1 + 0.01 * (i % 5 + 1)) for i in range(n)},
            "A3": {f"q{i}": _q(str(i), a3_xr2 + 0.02 * (i % 3 - 1), valid=a3_valid, strat=3.2, distinct=4)
                   for i in range(n)},
            "A4": {f"q{i}": _q(str(i), 0.08, valid=0.5) for i in range(n)}}


def test_stage1_gates_and_decision():
    s1 = R.stage1(per_arm(0.08))
    g = {a: s1["comparisons"][a]["gates"] for a in R.TREATED}
    assert g["A3"]["passes_g1_g4"]
    assert not g["A1"]["g2_dxr2"]["pass"]                 # +0.03 < +0.05
    assert not g["A4"]["g3_validity"]["pass"]             # 0.5 < 0.7 - 0.10
    assert not g["A4"]["g1_manipulation"]["pass"]
    assert s1["sheet_arms"] == ["A0", "A3"]
    dec = R.decide_stage1(s1, {"A0": {"incorrect_share_random": 0.15}, "A3": {"incorrect_share_random": 0.12}})
    assert dec["stage2_arm"] == "A3" and dec["conditional_power_stage2_at_0.05"] is not None
    dec = R.decide_stage1(s1, {"A0": {"incorrect_share_random": 0.15}, "A3": {"incorrect_share_random": 0.09}})
    assert dec["stage2_arm"] is None and dec["outcome_so_far"] == "stops at G5 (G1-G4 passed)"
    assert dec["g5_only_failure"] and s1["human_annotation_needed"]
    s1_none = R.stage1(per_arm(0.0))
    assert s1_none["sheet_arms"] == ["A0"] and not s1_none["human_annotation_needed"]
    assert R.decide_stage1(s1_none, {})["outcome_so_far"] == "fails at stage 1"


def test_does_not_help_reading_and_stage2_replication():
    s1 = R.stage1(per_arm(0.0))
    assert R.interpretation(s1, None) == "generation_strategy_does_not_help"
    q0 = {f"q{i}": _q(str(i), 0.0) for i in range(30)}
    qa = {f"q{i}": _q(str(i), 0.06 if i % 2 else 0.04) for i in range(30)}
    s2 = R.stage2(qa, q0, qa, q0)
    assert s2["replicated"] and s2["pooled_232"]["n"] == 60
    assert R.interpretation(s1, s2) == "generation_strategy_helps"


def test_holm_and_paired_identity():
    assert R.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == {"a": 0.03, "c": 0.06, "b": 0.06}
    q = {f"q{i}": _q(str(i), 0.1 * (i % 3)) for i in range(20)}
    r = R.paired(q, q, "xr2_v2_vb")
    assert r["mean"] == 0 and r["p_two_sided"] == 1.0


# ------------------------------------------------------------------ blind sheet

def test_ai_assisted_labels_are_refused_and_gate5_uses_random_rows():
    rows = [{"annotation_id": "S1-001", "h_category": "incorrect", "h_provenance": "ai_assisted"},
            {"annotation_id": "S1-002", "h_category": "", "h_provenance": ""}]
    assert B.check_provenance(rows) == ["S1-001"]
    sheet = [{"annotation_id": f"S1-{k:03d}", "h_category": c, "h_confidence": "sure", "h_provenance": B.PROVENANCE}
             for k, c in enumerate(["incorrect", "abstention", "incorrect", "under_specified", "unclear"], 1)]
    ex = {"S1-001": "random", "S1-002": "random", "S1-003": "v2_v4_disagreement", "S1-004": "random", "S1-005": "random"}
    key = {"sheet_arms": ["A0"], "examples": []}
    exd = {a: {"arm": "A0", "stratum": s, "v2_strict": 1.0, "v4_strict": 0.0} for a, s in ex.items()}
    out = B.summarise(sheet, exd, key, "stage1")
    assert out["by_arm"]["A0"]["all"]["n"] == 3                       # random stratum, 'unclear' excluded
    assert out["by_arm"]["A0"]["incorrect_share_random"] == pytest.approx(1 / 3, abs=1e-4)
