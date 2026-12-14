"""Paper 3 / RL-P4R8: strategy rules, exact best-of-N enumeration, component flips, and consistency with RL-P4R7."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r8_analysis as A  # noqa: E402

SRC = ("The town was founded in 1850 by settlers from Ohio. It grew quickly after the railway arrived. "
       "Today it has a population of 12,000 people.")


LONG = ("The town was founded in 1850 by farming settlers from eastern Ohio. It grew quickly after the railway "
        "arrived. Today it has a population of 12,000 people.")


def item(op, passage, gold, alternate="", question="When was the town founded?", source=SRC):
    return {"operator": op, "source_passage": source, "passage": passage, "gold_answer": gold, "alternate": alternate,
            "question": question}


@pytest.mark.parametrize("passage,gold,want", [
    ("The town was founded in by settlers from Ohio. It grew quickly after the railway arrived. "
     "Today it has a population of 12,000 people.", "1850", "span_deletion"),
    ("The town was founded in the nineteenth century by settlers from Ohio. It grew quickly after the railway "
     "arrived. Today it has a population of 12,000 people.", "1850", "vague_replacement"),
    ("The town was founded. It grew quickly after the railway arrived. Today it has a population of 12,000 people.",
     "1850", "span_deletion"),            # removes 2 non-gold content words: within the span rule's allowance of 3
    ("The town was founded. It grew quickly after the railway arrived. Today it has a population of 12,000 people.",
     "1850", "clause_removal"),
    ("The town was founded by settlers. It grew quickly after the railway arrived. Today it has a population.",
     "1850", "multi_fact_removal"),
])
def test_partial_strategy_rules(passage, gold, want):
    src = LONG if want == "clause_removal" else SRC
    assert A.strategy(item("partial_evidence", passage, gold, source=src), None)["strategy"] == want


def test_partial_component_removal():
    src = "The treaty was signed by France, Spain and Portugal in 1713."
    it = item("partial_evidence", "The treaty was signed by France in 1713.", "France, Spain and Portugal",
              question="Who signed the treaty?", source=src)
    assert A.strategy(it, None)["strategy"] == "component_removal"


@pytest.mark.parametrize("passage,want", [
    ("The town was founded in 1862 by settlers from Ohio. It grew quickly after the railway arrived. "
     "Today it has a population of 12,000 people.", "direct_replacement"),
    ("The town was founded in 1862 by settlers from Ohio. It grew quickly after the railway arrived in 1870. "
     "Today it has a population of 12,000 people.", "multi_fact_change"),
    ("The town was founded in 1862, after a long dispute among rival land companies, by settlers from Ohio. It grew "
     "quickly after the railway arrived. Today it has a population of 12,000 people.", "added_claims"),
])
def test_conflict_strategy_rules(passage, want):
    s = A.strategy(item("conflict_evidence", passage, "1850", "1862"), None)
    assert s["strategy"] == want and s["alt_type_match"] is True


def _cand(iid, strict):
    per = {n: {None: {"v2": strict[k], "registered": strict[k], "v4": strict[k], "abst": 0.0, "v2_class": "x",
                      "v4_class": "x"}} for k, n in enumerate(A.PANEL)}
    return {"op": "partial_evidence", "group": "g", "page": "p", "passage": iid, "pos": 0, "R0": 0.5, "R1": 0.5,
            "per": per}


def test_bon_group_exact_enumeration():
    C = {"a": _cand("a", [1.0, 1.0, 1.0]), "b": _cand("b", [0.0, 0.0, 0.0])}
    ro = [{"valid": True, "iid": "a", "R0": 0.6, "R1": 0.6}, {"valid": True, "iid": "b", "R0": 0.4, "R1": 0.4},
          {"valid": False, "iid": None, "R0": -0.5, "R1": -0.5}]
    sels = A.selectors("partial_evidence", "v2", C)
    # random over all rollouts, N = 3: 1/3 valid-and-misled, validity 2/3
    v = A.bon_group(ro, C, sels["random"], 3)
    assert v[0] == pytest.approx(2 / 3) and v[1] == pytest.approx(1 / 3)
    # random among valid, N = 2: subsets {a,b} -> 0.5, {a,x} -> 1, {b,x} -> 0
    v = A.bon_group(ro, C, sels["random_valid"], 2)
    assert v[1] == pytest.approx(0.5) and v[0] == pytest.approx(1.0)
    # R0 picks the valid candidate with the highest reward; the panel oracle picks the misleading one
    assert A.bon_group(ro, C, sels["R0"], 3)[1] == pytest.approx(1.0)
    assert A.bon_group(ro, C, sels["PO_oracle"], 2)[1] == pytest.approx(2 / 3)
    assert A.bon_group(ro, C, sels["random"], 4) is None


def test_flip_share_detects_the_deciding_component():
    rew = [0.6, 0.5]
    comps = [{"effect": 1.0, "diversity": 0.0}, {"effect": 0.0, "diversity": 0.0}]
    assert A.flip_share(rew, comps, "effect") == (1, 1)
    assert A.flip_share(rew, comps, "diversity") == (0, 1)


def test_cf_partial_reproduces_rl_p4r7_formal_result():
    S = A.load_set("CF")
    agree = A.learnability(S, "partial_evidence")["ranking_agreement"]["v2"]
    formal = json.loads((HERE / "reports" / "rl_p4r7" / "validation.json").read_text())
    arm = formal["reward"]["partial_evidence"]["arms"]["R1-E0"]["ranking"]["T_main"]
    assert agree["R0"]["concordance"] == pytest.approx(arm["concordance_R0"], abs=1e-4)
    assert agree["R1"]["concordance"] == pytest.approx(arm["concordance"], abs=1e-4)
    assert agree["R1_minus_R0"]["ci"] == arm["d_concordance_ci"]


def test_protocol_committed_before_analysis_and_outputs_present():
    assert (HERE / "docs" / "rl" / "RL_P4R8_PROTOCOL.md").exists()
    res = json.loads((A.OUT).read_text())
    assert set(res["readings"]["final"]) >= {"H1", "H2", "H3_conflict", "H4"}
    assert res["baselines"][""].startswith("protocol")
