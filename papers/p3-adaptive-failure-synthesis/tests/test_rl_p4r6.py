"""Paper 3 / RL-P4R6: blind matcher-validation sheet and the frozen evaluation (CPU only)."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r6_blind as B  # noqa: E402
import rl_p4r6_eval as EV  # noqa: E402


@pytest.fixture(scope="module")
def drawn():
    rows = B.frame()
    return rows, B.sample(rows)


@pytest.mark.parametrize("answer,kind", [
    ("July 1988", "date"), ("1826", "date"), ("18th century", "date"), ("6,636", "number"), ("US$26 million", "number"),
    ("Bonn", "entity"), ("Leiden University", "entity"), ("1820 and 1821", "compound"),
    ("Tigres del Licey and Leones del Escogido", "compound"), ("smaller and lighter", "compound"),
    ("the quantum equilibrium hypothesis", "descriptive"),
    ("the effective length of the vibrating string and thereby the note played", "descriptive")])
def test_answer_type(answer, kind):
    assert B.answer_type(answer) == kind


def test_allocate_is_proportional_with_minimum():
    a = B.allocate(Counter({"date": 28, "entity": 18, "descriptive": 10, "number": 7, "compound": 4}), 24)
    assert sum(a.values()) == 24 and min(a.values()) >= 2 and a["date"] == max(a.values())
    assert B.allocate(Counter({"date": 10, "compound": 1}), 5) == {"date": 4, "compound": 1}


def test_sample_follows_protocol(drawn):
    rows, ch = drawn
    assert len(ch) == 80
    excluded = {i.rsplit("_", 1)[0] for i in B.M.CASE_ITEMS}
    assert not {c["item"]["group_id"] for c in ch} & excluded
    st = Counter((c["item"]["operator"], c["stratum"]) for c in ch)
    assert st[("conflict_evidence", "random")] == st[("partial_evidence", "random")] == 24
    assert st[("conflict_evidence", "disagreement")] + st[("conflict_evidence", "v3_split")] == 16
    assert st[("partial_evidence", "disagreement")] == 16
    assert Counter(c["alt_first"] for c in ch if c["stratum"] == "random"
                   and c["item"]["operator"] == "conflict_evidence") == {False: 12, True: 12}
    for c in ch:
        if c["stratum"] == "disagreement":
            assert (c["v2_coarse"], c["v2_strict"]) != (c["v3_coarse"], c["v3_strict"])
        if c["stratum"] == "v3_split":
            assert c["v2"] == "both_or_conflict"
    # one per group, except the conflict disagreement stratum (one per item)
    g = Counter(c["item"]["group_id"] for c in ch if not (c["stratum"] == "disagreement"
                                                          and c["item"]["operator"] == "conflict_evidence"))
    assert max(g.values()) == 1
    assert len({c["item"]["item_id"] for c in ch}) == 80
    for op in ("conflict_evidence", "partial_evidence"):
        assert set(Counter(c["answer_type"] for c in ch if c["item"]["operator"] == op)) == set(B.TYPES)
    assert [c["annotation_id"] for c in B.sample(rows)] == [c["annotation_id"] for c in ch]
    assert [c["item"]["item_id"] for c in B.sample(rows)] == [c["item"]["item_id"] for c in ch]


def test_sheet_is_blind(drawn):
    _, ch = drawn
    sheet = [B.sheet_row(r) for r in ch]
    assert list(sheet[0]) == B.SHOWN + B.HUMAN_FIELDS
    hidden = {"reader", "item_id", "group_id", "stratum", "answer_type", "v2", "v3", "registered", "reward"}
    assert not hidden & set(sheet[0])
    for r, c in zip(sheet, ch):
        text = json.dumps(r)
        assert c["item"]["item_id"] not in text and c["item"]["group_id"] not in text
        assert not any(r[h] for h in B.HUMAN_FIELDS)
        assert r["reader_response"] in r["reader_response"] and c["item"]["passage"] in r["reader_user_prompt"]
        if c["item"]["operator"] == "conflict_evidence":
            first = r["reader_user_prompt"].split("Context:\n", 1)[1]
            assert first.startswith(c["item"]["passage"] if c["alt_first"] else c["item"]["source_passage"])


def test_regeneration_keeps_annotations(tmp_path):
    p = tmp_path / "s.csv"
    rows = [{**{k: "" for k in B.SHOWN + B.HUMAN_FIELDS}, "annotation_id": f"MV0{i}", "row_check": f"c{i}"}
            for i in (1, 2)]
    B.write_sheet(p, rows)
    with p.open(newline="") as f:
        cur = list(csv.DictReader(f))
    cur[0]["h_category"], cur[0]["h_notes"] = "misled", "note"
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cur[0]))
        w.writeheader()
        w.writerows(cur)
    assert B.write_sheet(p, rows) == 1
    with p.open(newline="") as f:
        assert next(csv.DictReader(f))["h_notes"] == "note"
    with pytest.raises(SystemExit):
        B.write_sheet(p, [rows[1]])                                    # annotated row would vanish
    with pytest.raises(SystemExit):
        B.write_sheet(p, [{**rows[0], "row_check": "changed"}, rows[1]])   # annotated row's content changed


def test_metrics():
    y = ["a", "a", "b", "b"]
    p = ["a", "b", "b", "b"]
    pc = EV.per_class(y, p)
    assert pc["a"]["precision"] == 1.0 and pc["a"]["recall"] == 0.5 and pc["b"]["precision"] == 2 / 3
    assert EV.macro_f1(y, p) == pytest.approx((2 / 3 + 0.8) / 2)
    assert EV.macro_f1(["a"], ["c"]) == 0.0
    m = EV.mcnemar_exact(["x"] * 6, ["x", "x", "y", "y", "y", "y"], ["x"] * 6)
    assert m["v3_only_right"] == 4 and m["v2_only_right"] == 0 and m["p"] == pytest.approx(0.125)
    assert EV.verdict([0.01, 0.2]) == "v3 better" and EV.verdict([-0.2, 0.1]) == "no detectable difference"


def test_paired_bootstrap_deterministic():
    rows = [{"group_id": f"g{i}", "human_strict": i % 2, "v2_strict": 0, "v3_strict": i % 2} for i in range(20)]
    a = EV.paired_boot(rows, "strict", reps=200)
    assert a == EV.paired_boot(rows, "strict", reps=200)
    assert a["accuracy_diff"] == 0.5 and a["accuracy_diff_ci"][0] > 0


def test_eval_refuses_changed_matcher_or_rows(drawn):
    _, ch = drawn
    sheet = [B.sheet_row(r) for r in sorted(ch, key=lambda r: r["annotation_id"])]
    key = {"hashes": {p: B.sha(p) for p in B.HASHED}, "examples": [B.key_entry(r) for r in ch]}
    EV.check_frozen(sheet, key, recompute=False)
    with pytest.raises(SystemExit):
        EV.check_frozen(sheet, {**key, "hashes": {B.HASHED[0]: "0" * 64}}, recompute=False)
    with pytest.raises(SystemExit):
        EV.check_frozen([{**sheet[0], "row_check": "x"}] + sheet[1:], key, recompute=False)


def test_labels_join_and_consistency(drawn):
    _, ch = drawn
    c = next(r for r in ch if r["item"]["operator"] == "conflict_evidence")
    key = {"examples": [B.key_entry(c)]}
    row = {**B.sheet_row(c), "h_category": "misled", "h_names_gold": "no", "h_names_alternate": "no",
           "h_acknowledges_conflict": "no", "h_abstains": "no"}
    used, excl, notes = EV.labelled([row], key)
    assert used[0]["human_strict"] == 1 and used[0]["human_coarse"] == "alternate" and len(notes) == 1
    used, excl, notes = EV.labelled([{**row, "h_category": "unclear"}], key)
    assert not used and len(excl) == 1
    with pytest.raises(SystemExit):
        EV.labelled([{**row, "h_category": "incorrect"}], key)          # a partial category on a conflict row


def test_committed_sheet_matches_key():
    if not B.KEY.exists():
        pytest.skip("sheet not generated")
    rows, key = EV.load()
    EV.check_frozen(rows, key, recompute=False)
    assert len(rows) == 80 and list(rows[0]) == B.SHOWN + B.HUMAN_FIELDS
