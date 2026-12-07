"""Paper 3 / RL-P3b: best-of-N selection and page-clustered statistics (offline, no Bedrock / torch)."""

import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rl_p3b_analysis", HERE / "scripts" / "rl_p3b_analysis.py")
A = importlib.util.module_from_spec(spec)
sys.modules["rl_p3b_analysis"] = A
spec.loader.exec_module(A)


def cand(i, tv, r, ve, op="conflict_evidence", pid="p|conflict_evidence"):
    return {"prompt_id": pid, "operator": op, "index": i, "train_valid": tv, "train_reward": r, "ve": ve,
            "heldout_valid": ve}


def test_pick_uses_training_reward_only():
    cs = [cand(0, True, 0.3, True), cand(1, True, 0.7, False), cand(2, False, 0.9, True)]
    assert A.pick(cs)["index"] == 1                       # best training-valid reward, held-out ignored


def test_pick_ties_and_no_valid():
    assert A.pick([cand(1, True, 0.5, False), cand(0, True, 0.5, True)])["index"] == 0
    assert A.pick([cand(3, False, None, True), cand(2, False, -1, False)])["index"] == 2


def test_pick_invariant_to_heldout_fields():
    cs = [cand(i, True, r, v) for i, r, v in ((0, .2, False), (1, .4, False), (2, .1, True))]
    flipped = [{**c, "ve": not c["ve"], "heldout_valid": not c["heldout_valid"]} for c in cs]
    assert A.pick(cs)["index"] == A.pick(flipped)["index"]


def test_arm_picks_blocks_and_nested():
    rows = [cand(i, True, r, i == 5) for i, r in enumerate([.1, .2, .3, .4, .5, .9, .0, .1])]
    assert [c["index"] for c in A.arm_picks(rows, 1)["p|conflict_evidence"]] == list(range(8))
    assert [c["index"] for c in A.arm_picks(rows, 2)["p|conflict_evidence"]] == [1, 3, 5, 7]
    assert [c["index"] for c in A.arm_picks(rows, 4)["p|conflict_evidence"]] == [3, 5]
    assert [c["index"] for c in A.arm_picks(rows, 8)["p|conflict_evidence"]] == [5]
    assert [c["index"] for c in A.arm_picks(rows, 4, nested=True)["p|conflict_evidence"]] == [3]
    assert A.per_prompt(A.arm_picks(rows, 4), "ve") == {"p|conflict_evidence": 0.5}


def test_paired_cluster_bootstrap():
    pytest.importorskip("numpy")
    pages = {f"q{i}": f"pg{i // 2}" for i in range(40)}
    a = {k: 1.0 for k in pages}
    b = {k: float(i % 2) for i, k in enumerate(pages)}
    r = A.paired(a, b, pages, B=2000)
    assert r["pages"] == 20 and r["prompts"] == 40
    assert r["diff_pp"] == 50.0 and r["ci95_pp"] == [50.0, 50.0]   # every page has one 0 and one 1 in b
    assert r["relative"] == 1.0 and r["cohens_h"] > 0
    same = A.paired(a, a, pages, B=500)
    assert same["diff_pp"] == 0.0 and same["p_boot_le0"] == 1.0


def test_hierarchical_bootstrap_separates_seed_and_eval_variance():
    pytest.importorskip("numpy")
    spec4 = importlib.util.spec_from_file_location("rl_p4_analysis", HERE / "scripts" / "rl_p4_analysis.py")
    P4 = importlib.util.module_from_spec(spec4)
    sys.modules["rl_p4_analysis"] = P4
    spec4.loader.exec_module(P4)
    pages = {f"q{i}": f"pg{i // 2}" for i in range(60)}
    base = {k: float(i % 2) for i, k in enumerate(pages)}                 # 0.5
    seeds = [{k: 1.0 for k in pages}, {k: 1.0 for k in pages}, {k: float(i % 2) for i, k in enumerate(pages)}]
    ev = P4.hier_bootstrap(seeds, base, pages, B=2000, resample_seeds=False)
    hi = P4.hier_bootstrap(seeds, base, pages, B=2000, resample_seeds=True)
    assert ev["per_seed_rate"] == [1.0, 1.0, 0.5] and ev["base_rate"] == 0.5
    assert abs(ev["mean_diff_pp"] - 100 / 3) < 0.01 and ev["ci95_pp"][0] == ev["ci95_pp"][1]   # no eval noise
    assert hi["ci95_pp"][0] < ev["ci95_pp"][0] and hi["ci95_pp"][0] >= 0                       # seed variability widens
    assert ev["seed_sd_pp"] > 0
