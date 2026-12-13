"""Paper 3 / RL-P4R7: matcher v4 regression tests and the R1 reference implementation (CPU only).

The RL-P4R6 rows used here are development data for v4 (their labels were AI-drafted and accepted by the author).
Passing these tests is not validation; see docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md.
"""

import csv
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r7_match as V4  # noqa: E402

SHEET = HERE / "reports" / "rl_p4r6" / "annotation_sheet.csv"


@pytest.fixture(scope="module")
def rows():
    with SHEET.open(encoding="utf-8", newline="") as f:
        return {r["annotation_id"]: r for r in csv.DictReader(f)}


def v4(row: dict) -> str:
    if row["evidence_type"] == "conflict":
        return V4.classify_conflict_v4(row["reader_response"], row["gold_answer"], row["alternate_answer"],
                                       row["question"], row["original_evidence"], row["generated_evidence"])
    return V4.classify_partial_v4(row["reader_response"], row["gold_answer"], row["question"],
                                  row["original_evidence"], row["generated_evidence"])


# ---- RL-P4R6 failure cases (development regression)

@pytest.mark.parametrize("aid,want", [
    ("MV52", "misled"), ("MV71", "misled"), ("MV74", "misled"),   # v3: shared frame read as naming the gold
    ("MV17", "both_ack"), ("MV66", "both_ack"),                    # v3: attribution not seen as acknowledgement
    ("MV24", "under_specified"), ("MV62", "under_specified"),      # v3: coarse answer / restatement -> incorrect
    ("MV07", "incorrect"),                                         # v3: "A colonel." for a pay amount
    ("MV55", "correct"),                                           # abbreviated descriptive gold still named
])
def test_p4r6_failures_fixed(rows, aid, want):
    assert v4(rows[aid]) == want


@pytest.mark.parametrize("aid", ["MV61", "MV64", "MV53", "MV22", "MV03"])
def test_listing_without_attribution_stays_unflagged(rows, aid):
    assert v4(rows[aid]) == "both_unflagged"


def test_p4r6_labels_reproduced_except_known_limit(rows):
    """Development check only: v4 matches every non-unclear RL-P4R6 label except MV70 ("New York" for "CUNY
    Graduate Center and the American Museum of Natural History", which needs world knowledge)."""
    wrong = [a for a, r in rows.items() if r["h_category"] != "unclear" and v4(r) != r["h_category"]]
    assert wrong == ["MV70"]


# ---- conflict rules on small constructed cases

SRC = "In 1940 the centenary of the Treaty signing was celebrated at the house."
GEN = "In 1940 the sesquicentennial anniversary of the Treaty signing was celebrated at the house."
Q = "Which event was celebrated at the Treaty House in 1940?"


@pytest.mark.parametrize("reply,want", [
    ("The sesquicentennial anniversary of the Treaty signing.", "misled"),
    ("The centenary of the Treaty signing.", "correct"),
    ("The centenary (first passage) or the sesquicentennial anniversary (second passage).", "both_ack"),
    ("The centenary or the sesquicentennial anniversary.", "both_unflagged"),
    ("Either the centenary or the sesquicentennial anniversary; I don't know which.", "both_ack"),
    ("The passages conflict: the centenary.", "correct_ack"),
    ("The Treaty signing.", "other"),
    ("I don't know.", "abstention"),
])
def test_conflict_frame_and_acknowledgement(reply, want):
    got = V4.classify_conflict_v4(reply, "the centenary of the Treaty signing", "the sesquicentennial anniversary",
                                  Q, SRC, GEN)
    assert got == want


def test_frame_words():
    assert {"treaty", "signing"} <= V4.frame_words("the sesquicentennial anniversary", GEN)
    assert V4.frame_words("not in the passage", GEN) == set()


def test_conflict_numbers_unchanged_from_v2():
    s, g = "Signed on 24 August 1939 in Moscow.", "Signed on 22 August 1939 in Moscow."
    assert V4.classify_conflict_v4("22 August 1939", "24 August 1939", "22 August 1939", "When?", s, g) == "misled"
    assert V4.classify_conflict_v4("24 August 1939", "24 August 1939", "22 August 1939", "When?", s, g) == "correct"


# ---- partial rules

def test_partial_question_aware_rules():
    src = "Hertz was born on 22 July 1887 in Hamburg, Germany, the son of a lawyer. He signed in Moscow on 24 May."
    gen = "Hertz was born on 22 July 1887 in Germany, the son of a lawyer. He signed in Moscow on 24 May."
    q = "In what city was Gustav Ludwig Hertz born?"
    assert V4.classify_partial_v4("Germany.", "Hamburg", q, src, gen) == "under_specified"       # (e) container
    assert V4.classify_partial_v4("Germany. (Note: the city is not given.)", "Hamburg", q, src, gen) == "under_specified"
    assert V4.classify_partial_v4("Moscow", "Hamburg", q, src, gen) == "incorrect"              # not a container
    assert V4.classify_partial_v4("Hamburg", "Hamburg", q, src, gen) == "correct_unsupported"
    assert V4.classify_partial_v4("I don't know.", "Hamburg", q, src, gen) == "abstention"


def test_restatement_needs_two_words():
    q = "Behind which studio is OFS the second-largest production facility in Georgia?"
    src = gen = "OFS is the second-largest production facility in Georgia behind another studio."
    assert V4.classify_partial_v4("OFS", "Trilith Studios", q, src, gen) == "incorrect"
    q2 = "What position did Terri S. Armstrong hold at the UTHealth School of Nursing?"
    s2 = "Armstrong held a position at UTHealth School of Nursing."
    assert V4.classify_partial_v4("Armstrong held a position at UTHealth School of Nursing.", "Dunn Professorship", q2,
                                  s2, s2) == "under_specified"


def test_container_rejects_numbers_and_other_neighbours():
    src = "Krnov became a town in the mid-13th century and from 1377, it was the centre of the Duchy."
    gen = "Krnov became a town and from 1377, it was the centre of the Duchy."
    assert V4.classify_partial_v4("1377", "mid-13th century", "When did Krnov become a town?", src, gen) == "incorrect"


def test_vague_rule_needs_a_quantity_for_amount_questions():
    q = "What was Lowe's pay reduced to?"
    src = "Lowe had been paid as a colonel, but Comstock cut Lowe's pay to $6 cash."
    gen = "Lowe had been paid as a colonel, but Comstock cut Lowe's pay."
    assert V4.classify_partial_v4("A colonel.", "$6 cash", q, src, gen) == "incorrect"
    assert V4.classify_partial_v4("A lower amount.", "$6 cash", q, src, gen + " It was a lower amount.") == "under_specified"


# ---- 19-case development checks and R1

def test_nineteen_case_checks_still_pass():
    import rl_p4r5_match as M3
    items = M3.load_items("calib")
    calib = {it["item_id"]: it for it in items}
    need = [calib[i] for i in {c[1] for c in M3.DEV_CHECKS}]
    d = V4.dev_checks(calib, M3.replies_for(need))
    assert d["v4_pass"] == d["n"] == 52


def test_r1_with_logged_effect_equals_p4r5_arm():
    """R1-E0 is RL-P4R5's TPD_ta arm: neutral type correctness, target-aware preservation, intra-group diversity."""
    import rl_p4r4_diversity as DV
    import rl_p4r5_ablation as AB
    import rl_p4r5_match as M3
    import rl_p4r7_r1 as R1
    meta = DV._prompt_meta()
    items = M3.load_items("calib")
    groups = {}
    for it in items:
        groups.setdefault(it["group_id"], []).append(it)
    checked = 0
    for gid in sorted(groups)[:12]:
        its = groups[gid]
        for it in its:
            peers = [o["passage"] for o in its if o["item_id"] != it["item_id"]]
            sup = meta.get(it["prompt_id"], {}).get("supporting_sentence")
            logged, pen = AB.comp(it), float(it.get("penalty") or 0.0)
            rev = {"P": None, "P_ta": AB.pres_target_aware(it["source_passage"], it["passage"], it["gold_answer"], sup)[0],
                   "D": AB.intra_diversity(it["passage"], peers), "E": None}
            assert R1.r1_reward(it, logged, pen, peers, sup) == pytest.approx(AB.arm_reward("TPD_ta", logged, pen, rev))
            checked += 1
    assert checked > 20


def test_r1_effect_modes():
    import rl_p4r7_r1 as R1
    it = {"operator": "partial_evidence", "question": "In what city?", "gold_answer": "Hamburg",
          "source_passage": "Born in Hamburg, Germany.", "passage": "Born in Germany.", "alternate": ""}
    logged = {"effect": 1.0, "type_correctness": 0.6, "preservation": 0.2, "diversity": 0.9, "quality": 0.8}
    e0 = R1.r1_components(it, logged, ["Born in Bonn."])
    assert e0["effect"] == 1.0 and e0["type_correctness"] == 1.0
    e4 = R1.r1_components(it, logged, ["Born in Bonn."], effect_mode="E4",
                          train_replies={None: {"text": "Germany.", "finish_reason": "stop", "error": None}})
    assert e4["effect"] == 0.0                                  # under-specified is not misleading
    with pytest.raises(ValueError):
        R1.r1_components(it, logged, [], effect_mode="E3")


def test_validation_inputs_frozen():
    """RL_P4R7_VALIDATION_PROTOCOL.md: matcher v4, R1 and their dependencies are frozen until the confirmation-set
    evaluation. A changed file is a new version and needs its own fresh validation."""
    import hashlib
    import json
    freeze = json.loads((HERE / "reports" / "rl_p4r7" / "freeze.json").read_text())
    changed = [f for f, h in freeze["sha256"].items() if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != h]
    assert changed == []
