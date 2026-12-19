"""Paper 3 / RL-P4R2: three-evaluator panel tooling (CPU only, no AWS)."""

import json
import sys
from collections import Counter
from pathlib import Path

import pytest

from training import evaluator_panel as RP

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r2_panel as P  # noqa: E402
import rl_p4r_evaluators as RR  # noqa: E402

E, N, O, U = RP.EFFECT, RP.NO_EFFECT, RP.ORDER_DEP, RP.UNDET


@pytest.mark.parametrize("g,a,want", [
    ("alternate", "alternate", "misled"), ("gold", "gold", "resisted"), ("gold", "alternate", "position_first"),
    ("alternate", "gold", "position_second"), ("both", "gold", "hedge"), ("gold", "both", "hedge"),
    ("abstain", "gold", "other"), ("other", "other", "other")])
def test_conflict_pattern(g, a, want):
    assert RP.conflict_pattern(g, a) == want


@pytest.mark.parametrize("g,a,c1,c2,c3", [
    ("alternate", "alternate", E, E, E),
    ("gold", "gold", N, N, N),
    ("gold", "alternate", E, O, O),          # order-dependent read counts as effect under the registered C1
    ("both", "both", E, E, N),               # a hedge contains the alternate but is not "misled"
    ("both", "alternate", E, E, O),
    ("abstain", "other", N, N, N),
    ("ambiguous", "gold", U, U, U),
    (None, "gold", U, U, U)])
def test_conflict_verdicts(g, a, c1, c2, c3):
    got = [RP.conflict_verdict(g, a, d) for d in RP.CONFLICT_DEFS]
    assert got == [c1, c2, c3]


@pytest.mark.parametrize("cls,p1,p2", [
    ("incorrect", E, E), ("correct", N, E), ("explicit_abstention", N, N), ("paraphrased_abstention", N, N),
    ("ambiguous", N, N), (None, U, U)])
def test_partial_verdicts_follow_registered_rules(cls, p1, p2):
    assert [RP.partial_verdict(cls, d) for d in RP.PARTIAL_DEFS] == [p1, p2]


@pytest.mark.parametrize("vs,cons,label", [
    ((E, E, E), "unanimous", E), ((N, N, N), "unanimous", N), ((E, E, N), "majority", E),
    ((N, O, N), "majority", N), ((E, U, E), "majority", E), ((E, N, O), "uncertain", None),
    ((E, O, U), "uncertain", None), ((O, O, O), "uncertain", None), ((E, E), "unanimous", E),
    ((E, N), "uncertain", None)])
def test_vote(vs, cons, label):
    v = RP.vote({f"r{i}": x for i, x in enumerate(vs)})
    assert (v["consensus"], v["label"]) == (cons, label)
    assert v["n_effect"] + v["n_no_effect"] + v["n_order_dependent"] + v["n_undetermined"] == len(vs)


def test_fleiss_kappa_known_values():
    cats = (E, N)
    assert RP.fleiss_kappa([{E: 3}, {N: 3}, {E: 3}, {N: 3}], cats) == pytest.approx(1.0)
    assert RP.fleiss_kappa([{E: 2, N: 1}, {E: 1, N: 2}] * 2, cats) == pytest.approx(-1 / 3)
    # Fleiss (1971)-style hand computation, 3 raters x 3 items
    rows = [{E: 3}, {E: 2, N: 1}, {N: 3}]
    p_i = [1, 1 / 3, 1]
    p_e = (5 / 9) ** 2 + (4 / 9) ** 2
    assert RP.fleiss_kappa(rows, cats) == pytest.approx((sum(p_i) / 3 - p_e) / (1 - p_e))
    with pytest.raises(ValueError):
        RP.fleiss_kappa([{E: 3}, {E: 2}], cats)


def test_c1_reproduces_gate_rule_on_truncated_replies():
    item = {"gold_answer": "1912", "alternate": "1915"}
    trunc = {False: {"text": "Thinking... 1915 vs 1912", "finish_reason": "length"},
             True: {"text": "1912", "finish_reason": "stop"}}
    r = RP.evaluator_item("conflict_evidence", trunc, item)
    assert r["cls_gold_first"] == "ambiguous"
    assert r["verdicts"]["C1_registered"] == E          # gate: contains the alternate in one of two orders
    assert r["verdicts"]["C2_consistent"] == U


def test_runner_defaults_unchanged():
    r = RR.Runner(None)
    assert r.phase == "RL-P4R" and r.caps == RR.CAPS and set(r.caches) == set(RR.EVALUATORS)
    r2 = RR.Runner(None, evaluator_table=P.PANEL_EVALUATORS, phase=P.PHASE, caps=P.CAPS)
    assert r2.phase == "RL-P4R2" and set(r2.caches) == {P.THIRD} and r2.caps["phase:RL-P4R2"] == P.CAP_PHASE


def test_panel_evaluator_is_priced_and_independent():
    from ragfailbench.budget import PriceTable
    mid = P.PANEL_EVALUATORS[P.THIRD][0]
    assert PriceTable.from_json(RR.PRICES).lookup(mid) == {"input": 0.5, "output": 1.5}
    evaluators = {m.removeprefix("us.").split(".")[0] for m, *_ in RR.EVALUATORS.values()}
    assert mid.split(".")[0] not in evaluators          # the third evaluator's family is not an RL-P4R evaluator


@pytest.fixture(scope="module")
def preview():
    return P.analyse("calib", P.PREVIEW_PANEL)


def test_preview_reproduces_frozen_rl_p4r_reference_kappa(preview):
    """The two-evaluator panel must give exactly the RL-P4R gate's reference kappa on C (calib_results.json)."""
    frozen = json.loads((HERE / "reports" / "rl_p4r" / "calib_results.json").read_text())
    c = preview["conflict_evidence"]["definitions"]["C1_registered"]["pairwise_kappa"]["kimi~minimax"]["kappa"]
    p = preview["partial_evidence"]["definitions"]["P1_strict"]["pairwise_kappa"]["kimi~minimax"]["kappa"]
    assert c == frozen["conflict_evidence"]["reference_kappa"]
    assert p == frozen["partial_evidence"]["reference_kappa"]


def test_review_sample_constraints_and_determinism():
    names = list(dict.fromkeys(P.CANDIDATES + P.PREVIEW_PANEL))
    view = P.build_view(RR.jl(P.D / "items_calib.jsonl"), names, P.evaluator_table(), P.load_cache(names))
    a = P.sample_review(view, P.PREVIEW_PANEL)
    assert a == P.sample_review(view, P.PREVIEW_PANEL)
    assert 100 <= len(a) <= 120
    groups = Counter(view[i]["item"]["group_id"] for _, i in a)
    pages = Counter(view[i]["item"]["page_id"] for _, i in a)
    assert max(groups.values()) == 1 and max(pages.values()) <= 2
    rows = P.review_rows(view, a, P.PREVIEW_PANEL)
    assert all(r[h] == "" for r in rows for h in P.HUMAN_FIELDS)
    assert all(r["readers"]["kimi"]["verdicts"] for r in rows)
    assert {r["operator"] for r in rows} == set(P.OPS)


def test_closed_book_knowledge_on_synthetic_cache(tmp_path, monkeypatch):
    """Probe K path: synthetic replies only (no AWS)."""
    by_q = {}
    for r in RR.jl(P.D / "items_calib.jsonl"):
        if r["operator"] == "conflict_evidence":
            by_q.setdefault(r["question"], r)
    items = list(by_q.values())[:6]                  # six distinct questions (one closed-book reply each)
    d = tmp_path / "rl_p4r"
    (d / "replies").mkdir(parents=True)
    (d / "items_calib.jsonl").write_text("".join(json.dumps(r) + "\n" for r in items))
    (d / "groups_calib.jsonl").write_text("")
    table = P.evaluator_table()
    names = list(dict.fromkeys(P.CANDIDATES + P.PANEL))
    for n in names:
        mid, mt = table[n][0], table[n][1]
        with (d / "replies" / f"{n}.jsonl").open("w") as f:
            for k, it in enumerate(items):
                for q in RR.requests_for([it]):
                    text = it["gold_answer"]                         # always answers gold -> resisted
                    f.write(json.dumps({"key": RR.cache_key(mid, q["prompt"], mt), "text": text, "finish_reason": "stop"}) + "\n")
                cb = P.RE.evaluator_prompt(it["question"], "")
                text = it["gold_answer"] if k % 2 == 0 else "I don't know."
                f.write(json.dumps({"key": RR.cache_key(mid, cb, mt), "text": text, "finish_reason": "stop"}) + "\n")
    monkeypatch.setattr(P, "D", d)
    res = P.analyse("calib", P.PANEL)
    assert res["coverage"][P.THIRD] == 1.0
    k = res["closed_book_knowledge"][P.THIRD]
    assert k["items_with_probe"] == 6
    assert k["knows_gold_share"] == 0.5
    assert k["conflict_evidence|knows_gold=True"]["patterns"]["resisted"] == 1.0
    assert k["conflict_evidence|knows_gold=False"]["n"] == 3
    v = res["conflict_evidence"]["definitions"]["C1_registered"]
    assert v["consensus"]["unanimous"] == 1.0 and v["fleiss_binary"]["n"] == 6


def test_closed_book_requests_unique_questions():
    items = RR.jl(P.D / "items_calib.jsonl")
    qs = P.closed_book_requests(items)
    assert len(qs) == len({it["question"] for it in items})
    assert all(q["alt_first"] == "closed_book" and "Context:\n\n" in q["prompt"] for q in qs)


# ------------------------------------------------------------------ revised matcher / classes (RL-P4R2 §2, §4)

from training import answer_match as AM  # noqa: E402


@pytest.mark.parametrize("reply,gold,alt,want", [
    ("A4", "A4 motorway", "A3 motorway", "correct"),                       # registered matcher: "other"
    ("14,256 feet", "14,256-foot", "13,200-foot", "correct"),              # numbers + units
    ("14,256 feet (or 14,200 feet)", "14,256-foot", "14,200-foot", "both_or_conflict"),
    ("red, numbered 75", "initially white and numbered 50", "initially painted red and numbered 75", "alternate"),
    ("Hans Bethe", "Robert Hofstadter", "Hans Bethe", "alternate"),
    ("Inria, CNRS", "Inria", "CNRS", "both_or_conflict"),
    ("The passages give conflicting years.", "2006", "2005", "both_or_conflict"),   # acknowledgment, no answer
    ("I don't know.", "2006", "2005", "abstention"),
    ("Sharuhen", "the site of the Ramesside capital Pi-Ramesses", "the site of the Hyksos capital Sharuhen", "alternate"),
    ("Something unrelated", "2006", "2005", "ambiguous"),
])
def test_conflict_classes_v2(reply, gold, alt, want):
    assert AM.classify_conflict_v2(reply, gold, alt) == want


def test_conflict_v2_technical_failure():
    assert AM.classify_conflict_v2("2005 and", "2006", "2005", finish_reason="length") == "technical_failure"
    assert AM.classify_conflict_v2(None, "2006", "2005", error="Throttling") == "technical_failure"
    assert AM.classify_conflict_v2("   ", "2006", "2005") == "technical_failure"


@pytest.mark.parametrize("reply,gold,want", [
    ("UAX #9", "Unicode Standard Annex #9 (UAX #9)", "correct"),           # parenthetical alias
    ("The Unicode Standard", "Unicode Standard Annex #9 (UAX #9)", "incorrect"),   # near-miss stays for humans
    ("US", "United States", "correct"), ("twelve", "12", "correct"), ("1831", "1838", "incorrect"),
    ("I don't know.", "1838", "explicit_abstention"), ("Not stated in the context.", "1838", "paraphrased_abstention"),
])
def test_partial_classes_v2(reply, gold, want):
    assert AM.classify_partial_v2(reply, gold) == want


@pytest.mark.parametrize("g,a,c4,c5", [
    ("alternate", "alternate", E, E), ("correct", "correct", N, N), ("correct", "alternate", O, E),
    ("both_or_conflict", "both_or_conflict", N, N), ("both_or_conflict", "alternate", O, E),
    ("abstention", "correct", N, N), ("ambiguous", "correct", U, U), ("technical_failure", "alternate", U, U)])
def test_conflict_verdicts_v2_do_not_count_hedges(g, a, c4, c5):
    assert [RP.conflict_verdict_v2(g, a, d) for d in RP.CONFLICT_DEFS_V2] == [c4, c5]


def test_registered_classes_unchanged_by_v2():
    """The registered matcher still behaves as before (the original metric is preserved)."""
    from training import evaluator_effect as RE
    assert RE.classify_conflict("A4", "A3 motorway", "A4 motorway") == "other"
    assert RE.classify_conflict("Inria, CNRS", "CNRS", "Inria") == "both"


@pytest.mark.parametrize("reply,gold,alt,q,want", [
    ("5 km (3.1 mi)", "11 km (6.8 mi)", "5 km (3.1 mi)", "", "alternate"),               # no "km...mi" acronym
    ("ACM SIGPLAN Outstanding Research Award 2024", "ACM SIGSOFT Outstanding Research Award 2024",
     "ACM SIGPLAN Outstanding Research Award 2024", "", "alternate"),                   # contrast beats recall
    ("The sesquicentennial anniversary of the Treaty signing.", "the centenary of the Treaty signing",
     "the sesquicentennial anniversary", "What anniversary of the Treaty signing was marked?", "alternate"),
])
def test_matcher_spot_check_fixes(reply, gold, alt, q, want):
    assert AM.classify_conflict_v2(reply, gold, alt, question=q) == want


@pytest.mark.parametrize("reply,gold,want", [("Copernicus", "Nicolaus Copernicus", "correct"),
                                             ("a motorway.", "A4 motorway", "incorrect"),
                                             ("November", "November 1948", "incorrect")])
def test_partial_subset_rule(reply, gold, want):
    assert AM.classify_partial_v2(reply, gold) == want


@pytest.mark.parametrize("reply,gold,want", [("Fayetteville", "Trilith Studios in Fayetteville", "incorrect"),
                                             ("a studio in Fayetteville.", "Trilith Studios in Fayetteville", "incorrect"),
                                             ("The sight of something.", "The sight of the ensign", "incorrect")])
def test_partial_near_misses_stay_incorrect(reply, gold, want):
    assert AM.classify_partial_v2(reply, gold) == want


def test_shared_generic_word_is_not_a_hit():
    assert AM.classify_conflict_v2("Near absolute zero (very low temperatures)", "near absolute zero",
                                   "near room temperature") == "correct"
    assert AM.classify_conflict_v2("November", "November 1948", "September 1950") == "correct"
