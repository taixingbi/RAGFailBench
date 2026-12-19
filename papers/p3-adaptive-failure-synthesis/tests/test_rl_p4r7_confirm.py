"""Paper 3 / RL-P4R7 confirmation: manifest, blind sheet and frozen evaluation logic (CPU only)."""

import json
import sys
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r7_blind as S3  # noqa: E402
import rl_p4r7_confirm as C  # noqa: E402
import rl_p4r7_eval as EV  # noqa: E402


def test_manifest_matches_protocol():
    m = json.loads((C.OUT / "manifest.json").read_text())
    assert m["summary"]["conflict_evidence"]["prompts"] == 106 and m["summary"]["conflict_evidence"]["pages"] == 94
    assert m["summary"]["partial_evidence"]["prompts"] == 44 and m["summary"]["partial_evidence"]["pages"] == 42
    assert m["page_overlap"] == {"calib_valid": 0, "dev_rl_p3b": 0}
    items, _ = C.load()                                         # also checks the file hashes
    assert len(items) == 875 and len({it["item_id"] for it in items}) == 875


def test_window_guard():
    from datetime import datetime
    inside = datetime.fromisoformat("2026-12-13T20:00-05:00")
    assert C.window_ok(inside, datetime.fromisoformat("2026-12-14T05:30-05:00"))
    assert not C.window_ok(inside, datetime.fromisoformat("2026-12-14T06:00-05:00"))       # deadline past window
    assert not C.window_ok(datetime.fromisoformat("2026-12-14T09:00-05:00"),
                           datetime.fromisoformat("2026-12-14T05:30-05:00"))


def test_allocate_minimum_three():
    a = S3.allocate(Counter({"date": 40, "entity": 30, "number": 20, "descriptive": 10, "compound": 6}), 60)
    assert sum(a.values()) == 60 and min(a.values()) >= 3
    assert S3.allocate(Counter({"date": 50, "compound": 2}), 10) == {"date": 8, "compound": 2}


def test_m_criteria():
    unit = {"v4": {"strict_accuracy": 0.93, "wilson": [0.84, 0.97]},
            "v4_minus_v2": {"ci": [-0.03, 0.05]}, "v4_minus_v3": {"ci": [-0.02, 0.06]}}
    assert EV.m_criteria(unit, "human") == {"M1": True, "M2": True, "labels_human": True, "validated": True}
    assert EV.m_criteria(unit, "ai_assisted")["validated"] is False
    low = {**unit, "v4": {"strict_accuracy": 0.93, "wilson": [0.79, 0.97]}}
    assert EV.m_criteria(low, "human")["M1"] is False
    worse = {**unit, "v4_minus_v3": {"ci": [-0.06, 0.02]}}
    assert EV.m_criteria(worse, "human")["M2"] is False


def test_paired_bootstrap():
    rows = [{"group_id": f"g{i}", "human_strict": i % 2, "v4_strict": i % 2, "v2_strict": 0} for i in range(30)]
    a = EV.paired(rows, "v4", "v2", reps=300)
    assert a == EV.paired(rows, "v4", "v2", reps=300) and a["diff"] == 0.5 and a["ci"][0] > 0


def test_sheet_blind_and_key_frozen():
    if not S3.KEY.exists():
        pytest.skip("sheet not generated yet")
    rows, key = EV.load()
    EV.check_frozen(rows, key, recompute=False)
    assert list(rows[0]) == S3.B6.SHOWN + S3.B6.HUMAN_FIELDS
    st = Counter((e["operator"], e["stratum"]) for e in key["examples"])
    for op in S3.OPS:
        assert st[(op, "random")] == 60 and st[(op, "v4_vs_v2")] <= 15 and st[(op, "v4_vs_v3")] <= 15
    conf = [e for e in key["examples"] if e["operator"] == "conflict_evidence" and e["stratum"] == "random"]
    assert Counter(e["alt_first"] for e in conf) == {False: 30, True: 30}
    assert max(Counter(e["group_id"] for e in conf).values()) == 1
    part = [e for e in key["examples"] if e["operator"] == "partial_evidence" and e["stratum"] == "random"]
    assert max(Counter(e["group_id"] for e in part).values()) <= 2
    for op in S3.OPS:
        types = Counter(e["answer_type"] for e in key["examples"] if e["operator"] == op and e["stratum"] == "random")
        assert min(types.values()) >= 3
    hidden = {"reader", "item_id", "group_id", "stratum", "answer_type", "v2", "v3", "v4", "registered"}
    assert not hidden & set(rows[0])
    evaluators = ("gemma", "kimi", "minimax", "mistral")
    assert not any(r.lower() in json.dumps(list(rows[0])).lower() for r in evaluators)


def test_explore_sensitivity_drops_unsure_and_counts_confusions():
    import rl_p4r7_explore as EX

    def row(i, op, stratum, hs, v4s, conf, fine="under_specified", v4="incorrect"):
        return {"annotation_id": i, "operator": op, "stratum": stratum, "group_id": i, "human_fine": fine,
                "human_strict": hs, "human_coarse": "x", "v2_strict": hs, "v3_strict": v4s, "v4_strict": v4s,
                "v2_coarse": "x", "v3_coarse": "x", "v4_coarse": "x", "v3": v4, "v4": v4, "_conf": conf}
    used = [row("A", "partial_evidence", "random", 0, 1, "unsure"),
            row("B", "partial_evidence", "random", 1, 1, "sure", "incorrect", "incorrect"),
            row("C", "partial_evidence", "random", 0, 0, "sure", "abstention", "abstention")]
    sheet = [{"annotation_id": r["annotation_id"], "h_confidence": r["_conf"]} for r in used]
    s = EX.sensitivity(used, sheet)
    assert s["unsure_ids"] == ["A"]
    assert s["partial_evidence"]["excluded"] == 1 and s["partial_evidence"]["random"]["n"] == 2
    assert s["partial_evidence"]["random"]["v4"]["strict_accuracy"] == 1.0
    c = EX.confusions(used)
    assert c["strict_errors"] == 1 and c["human_vs_v4"] == {"under_specified -> incorrect": 1} and c["ids"] == ["A"]
