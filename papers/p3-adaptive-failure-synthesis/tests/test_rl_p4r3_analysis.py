"""Paper 3 / RL-P4R3: metric comparison and offline reward-structure analysis (CPU only, cached replies)."""

import csv
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r3_analysis as A  # noqa: E402


@pytest.mark.parametrize("cls,text,want", [
    ("gold", "2006", "correct"), ("alternate", "2005", "misled"), ("abstain", "I don't know.", "abstention"),
    ("other", "Something else", "ambiguous"), ("ambiguous", "2005 and", "technical"), (None, None, "technical"),
    ("both", "2005 or 2006", "confusion_unresolved"),
    ("both", "2005 and 2006 (the context provides conflicting information)", "confusion_ack")])
def test_conflict_outcomes(cls, text, want):
    assert A.conflict_outcome(cls, text) == want


def test_partial_outcomes():
    assert A.partial_outcome("incorrect") == "misled"
    assert A.partial_outcome("correct") == "correct_unsupported"
    assert A.partial_outcome("paraphrased_abstention") == "abstention"


def test_reweight_sums_to_one_and_keeps_ratios():
    w = A.reweight(0.8)
    assert sum(w.values()) == pytest.approx(1.0)
    assert w["type_correctness"] / w["preservation"] == pytest.approx(A.W["type_correctness"] / A.W["preservation"])
    assert A.reweight(A.W["effect"]) == pytest.approx(A.W)


@pytest.fixture(scope="module")
def calib():
    items = {r["item_id"]: r for r in A.jl(A.D / "items_calib.jsonl")}
    groups = A.jl(A.D / "groups_calib.jsonl")
    return items, groups


def test_r0_recomputed_reproduces_logged_reward(calib):
    items, groups = calib
    logged = {i: it["r0_effect_logged"] for i, it in items.items()}
    for g in groups[:40]:
        assert A.group_rewards(g, items, logged, "R0_recomputed") == pytest.approx(g["reward"], abs=1e-9)


def test_invalid_candidates_keep_their_hard_rejection(calib):
    items, groups = calib
    eff = {i: 1.0 for i in items}
    for g in groups[:40]:
        for v in ("R_w0.8", "R_gate", "R_gate_neutral", "R_neutral"):
            r = A.group_rewards(g, items, eff, v)
            for k, s in enumerate(g["status"]):
                if s != "valid":
                    assert r[k] == g["reward"][k] <= -0.5
                else:
                    assert r[k] > -0.5


def test_r_sep_has_no_effect_term_without_variation(calib):
    items, groups = calib
    g = groups[0]
    flat = {i: 0.0 for i in g["valid_item_ids"]}
    tot, ev = A.effect_share(g, items, flat, "R_sep")
    assert ev == 0.0


def test_original_metric_matches_rl_p4r2_panel():
    """orig_cb_binary on C must reproduce RL-P4R2's C1 Fleiss kappa (same evaluators, same rule)."""
    m = json.loads((HERE / "reports" / "rl_p4r3" / "metrics_calib.json").read_text())
    p2 = json.loads((HERE / "reports" / "rl_p4r2" / "panel_calib.json").read_text())
    assert m["conflict_evidence"]["metrics"]["orig_cb_binary"]["fleiss_kappa"] == \
        p2["conflict_evidence"]["definitions"]["C1_registered"]["fleiss_binary"]["kappa"]
    assert m["partial_evidence"]["metrics"]["p1_strict"]["fleiss_kappa"] == \
        p2["partial_evidence"]["definitions"]["P1_strict"]["fleiss_binary"]["kappa"]


def test_annotation_sheet_has_empty_human_fields():
    path = HERE / "reports" / "rl_p4r3" / "annotation_replies.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert len(rows) == 72 * 4 * 2 + 48 * 4
    assert all(r["human_category"] == "" and r["human_notes"] == "" for r in rows)


def test_no_human_labels_in_existing_sheets():
    for f in ("rl_p4r2/review_set.csv", "rl_p4r2/matcher_audit.csv"):
        rows = list(csv.DictReader((HERE / "reports" / f).open(encoding="utf-8")))
        human = [k for k in rows[0] if k.startswith("human_")]
        assert human and all(r[k] == "" for r in rows for k in human)
