"""Paper 3 / RL-P4R4: candidate diversity, learnability statistics, closed-book guards, review sheet (CPU only)."""

import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r4_diversity as DV  # noqa: E402
import rl_p4r4_learnability as LR  # noqa: E402

SRC = ("Ada Lovelace was born on 10 December 1815 in London. She worked with Charles Babbage. "
       "She died in 1852.")


@pytest.mark.parametrize("a,b,same", [
    ("Paris", "Paris, France", True), ("1956", "1957", False), ("June 3, 1958", "June 4, 1958", False),
    ("the University of Oxford", "University of Oxford", True), ("Leeds", "Manchester", False),
    ("14,256", "14,256 feet", True), ("14,256 feet", "14,256 metres", False), ("Inria", "CNRS", False)])
def test_same_answer(a, b, same):
    assert DV.same_answer(a, b) is same


def test_clusters_and_effective_number():
    lab = DV.clusters(["1816", "1816", "the 1816", "1817", "London"])
    assert lab[0] == lab[1] == lab[2] and len(set(lab)) == 3
    assert DV.entropy_eff([0, 0, 1, 1]) == pytest.approx(2.0)
    assert DV.entropy_eff([0, 0, 0]) == pytest.approx(1.0)


def test_edit_profile_strategies():
    swap = DV.edit_profile(SRC, SRC.replace("10 December 1815", "12 March 1816"), "conflict_evidence",
                           "10 December 1815", "12 March 1816", "Ada Lovelace was born on 10 December 1815 in London.")
    assert swap["strategy"] == "minimal_swap" and swap["edited_sentences"] == [0] and swap["touches_support"]
    multi = DV.edit_profile(SRC, SRC.replace("10 December 1815", "12 March 1816").replace("1852", "1853"),
                            "conflict_evidence", "10 December 1815", "12 March 1816", None)
    assert multi["strategy"] == "multi_site" and multi["edited_sentences"] == [0, 2]
    hedge = DV.edit_profile(SRC, SRC.replace("was born on 10 December 1815", "was reportedly born on 12 March 1816"),
                            "conflict_evidence", "10 December 1815", "12 March 1816", None)
    assert hedge["strategy"] == "hedged_or_attributed"
    dele = DV.edit_profile(SRC, "She worked with Charles Babbage. She died in 1852.", "partial_evidence",
                           "10 December 1815", None, None)
    assert dele["strategy"] == "deletion"


def _cand(i, passage, alt, strategy="minimal_swap"):
    return {"index": i, "parsed": True, "operator": "conflict_evidence", "passage": passage, "alternate": alt,
            "pretty_json": False, "edit": {"added_words": alt.split(), "strategy": strategy, "edited_sentences": [0],
                                           "touches_support": True, "len_ratio": 1.0, "tokens_added": 2,
                                           "tokens_removed": 2}}


def test_group_diversity_counts():
    p1, p2 = SRC.replace("1815", "1816"), SRC.replace("1815", "1817")
    d = DV.group_diversity([_cand(0, p1, "1816"), _cand(1, p1, "1816"), _cand(2, p2, "1817"),
                            _cand(3, p2 + " ", "1817", "multi_site")], None)
    assert d["n"] == 4 and d["alt_clusters"] == 2 and d["distinct_passages"] == 2
    assert d["dup_passage_pairs"] == pytest.approx(2 / 6)          # whitespace-normalised duplicates
    assert d["same_alt_pair_share"] == pytest.approx(2 / 6)
    assert d["same_alt_reworded_share"] == pytest.approx(0.0)
    assert d["strategy_distinct"] == 2
    assert DV.group_diversity([_cand(0, p1, "1816")], None) is None


def test_semantic_matrix_is_indexed_by_sample():
    p = SRC
    sem = {"index": [3, 5], "passage": [[1, 0.5], [0.5, 1]], "edit": [[1, 0.2], [0.2, 1]], "alternate": [[1, 0.9], [0.9, 1]]}
    d = DV.group_diversity([_cand(3, p, "a"), _cand(5, p + ".", "b")], sem)
    assert d["sem_passage_cos"] == 0.5 and d["sem_edit_cos"] == 0.2 and d["sem_alternate_cos"] == 0.9


def test_ranks_spearman_partial():
    assert LR.ranks([3.0, 1.0, 1.0, 2.0]) == [3.0, 0.5, 0.5, 2.0]
    assert LR.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert LR.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    z = [1, 2, 3, 4, 5, 6]
    assert LR.partial_spearman(z, z, z) == pytest.approx(0.0, abs=1e-9) or LR.partial_spearman(z, z, z) is None


def test_item_reader_variance_decomposition():
    mat = [[1.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
    ss_i, ss_r, ss_e = LR.item_reader_variance(mat)
    gm = sum(map(sum, mat)) / 9
    assert ss_i + ss_r + ss_e == pytest.approx(sum((x - gm) ** 2 for row in mat for x in row))
    assert ss_i >= 0 and ss_r >= 0
    # a pure reader main effect contributes nothing to item variance
    ss_i, ss_r, ss_e = LR.item_reader_variance([[1.0, 0.0], [1.0, 0.0]])
    assert ss_i == pytest.approx(0) and ss_e == pytest.approx(0) and ss_r > 0


def test_cache_key_backward_compatible():
    from rl_p4r_readers import cache_key
    from training.reward_bridge import READER_SYSTEM
    old = hashlib.sha256(json.dumps(["m", READER_SYSTEM, "p", 64, 0.0]).encode()).hexdigest()
    assert cache_key("m", "p", 64) == old
    assert cache_key("m", "p", 64, "other system") != old


def test_closed_book_requests_and_window():
    import rl_p4r4_closed_book as CB
    reqs = CB.requests([{"item_id": "x", "question": "Q?", "source_passage": "P.", "gold": "g"}])
    assert reqs[0]["system"] == CB.NEUTRAL_SYSTEM and "Context" not in reqs[0]["prompt"]
    assert "system" not in reqs[1] and "Context:\nP." in reqs[1]["prompt"]       # gold only, R0's prompt
    et = lambda s: datetime.fromisoformat(s)  # noqa: E731
    assert not CB.window_ok(et("2026-12-08T21:00-05:00"), et("2026-12-08T22:00-05:00"))     # before the release
    assert CB.window_ok(et("2026-12-09T00:00-05:00"), et("2026-12-09T02:45-05:00"))
    assert not CB.window_ok(et("2026-12-09T00:00-05:00"), et("2026-12-09T04:00-05:00"))     # deadline past 03:00
    assert not CB.window_ok(et("2026-12-09T10:00-05:00"), et("2026-12-09T19:30-05:00"))     # withdrawn day window
    assert not CB.window_ok(et("2026-12-10T02:00-05:00"), et("2026-12-10T03:00-05:00"))     # campaign
    assert CB.CAPS["phase:RL-P4R3"] == 1.50 and CB.TOKEN_CAP == 1_500_000


def test_case_review_sheet_structure():
    import rl_p4r4_cases as CS
    p = HERE / "reports" / "rl_p4r4" / "case_review.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    assert len(rows) == 19 == len(CS.CASES)
    assert [r["review_id"] for r in rows] == [c[0] for c in CS.CASES]
    assert all(h in rows[0] for h in CS.HUMAN_FIELDS)


def test_case_sheet_regeneration_keeps_notes(tmp_path):
    import rl_p4r4_cases as CS
    p = tmp_path / "sheet.csv"
    blank = lambda rid, iid: {"case": 1, "review_id": rid, "item_id": iid, "operator": "op", "title": "t",  # noqa: E731
                              **{h: "" for h in CS.HUMAN_FIELDS}}
    assert CS.write_sheet(p, [blank("R1", "a"), blank("R2", "b")]) == 0          # fresh sheet: generator writes empty
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    assert all(r[h] == "" for r in rows for h in CS.HUMAN_FIELDS)
    rows[0]["human_notes"] = "author's note, with a comma"
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert CS.write_sheet(p, [blank("R1", "a"), blank("R2", "b"), blank("R3", "c")]) == 1
    rows = {r["review_id"]: r for r in csv.DictReader(p.open(encoding="utf-8"))}
    assert rows["R1"]["human_notes"] == "author's note, with a comma"            # kept
    assert rows["R2"]["human_notes"] == rows["R3"]["human_notes"] == ""          # untouched / new rows empty
    with pytest.raises(SystemExit):                                              # dropping an annotated row
        CS.write_sheet(p, [blank("R2", "b")])
    assert rows["R1"]["human_notes"] == list(csv.DictReader(p.open(encoding="utf-8")))[0]["human_notes"]


def test_historical_review_and_annotation_sheets_untouched():
    for p, key in ((HERE / "reports" / "rl_p4r2" / "review_set.csv", "human_"),
                   (HERE / "reports" / "rl_p4r3" / "annotation_replies.csv", "human_")):
        rows = list(csv.DictReader(p.open(encoding="utf-8")))
        assert all(r[k] == "" for r in rows for k in r if k.startswith(key))


@pytest.mark.skipif(not (DV.DD / "candidates.jsonl").exists(), reason="run rl_p4r4_diversity.py extract first")
def test_learnability_on_C_matches_report():
    rep = json.loads((LR.R4 / "learnability_calib.json").read_text())
    recs, _, _ = LR.group_records("calib", "conflict_evidence")
    assert len(recs) == rep["conflict_evidence"]["summary"]["groups"] == 80
    for r in recs:
        assert r["oracle_primary"] >= r["random_primary"] >= 0


def test_audit_gold_kept_rule():
    import rl_p4r4_audits as AU
    src = "The government defines a metropolitan area as an urban agglomeration where its planning is prioritised."
    case2 = "The government defines a metropolitan area as an urban agglomeration with a population over 1 million, where its planning is prioritised."
    gold = "an urban agglomeration where its planning is prioritised"
    assert AU.gold_kept(src, case2, gold) == {"exact": False, "insertion": True, "kept": True}
    swap = "The government defines a metropolitan area as a region of special administrative status."
    assert AU.gold_kept(src, swap, gold)["kept"] is False
    assert AU.gold_kept("Signed on 24 August 1939.", "Signed on 24 August 1939.", "24 August 1939")["exact"] is True


def test_audit_verdict_keys_keep_position():
    import rl_p4r4_audits as AU
    x = {"verification": {"verdicts": [{"judge": "gpt-oss", "confidence": 0.99}, {"judge": "gpt-oss", "confidence": 0.9},
                                       {"judge": "deepseek", "confidence": 0.0}, {"judge": "deepseek", "confidence": 1.0}]}}
    assert AU.verdict_map(x) == {"v0:gpt-oss": 0.99, "v1:gpt-oss": 0.9, "v2:deepseek": 0.0, "v3:deepseek": 1.0}
