"""Verification cascade / cache / outages, masking monitor, retrieval, GPU guard, checkpoints."""

import json
import threading

import pytest

from ragfailbench.rl.checkpoints import latest_complete_checkpoint, resume_point, s3_sync
from ragfailbench.rl.gpu_budget import GpuHoursGuard
from ragfailbench.rl.masking import MaskMonitor, standardized_mean_difference
from ragfailbench.rl.retrieval import BM25, DenseScorer, distractor_effect, rank_of
from ragfailbench.rl.verify_batch import JudgeStep, VerdictCache, VerificationService, VerifyRequest
from ragfailbench.validation.multi_judge import decide_answer_absent

ABSENT = '{"answer_available": false, "confidence": 0.9}'
PRESENT = '{"answer_available": true, "confidence": 0.9}'


class FakeClient:
    """Per-model scripted replies; an Exception instance raises (service failure)."""
    calls: dict = {}

    def __init__(self, replies):
        self.replies = replies
        self.lock = threading.Lock()

    def complete(self, prompt, *, system_content, max_tokens, temperature, model):
        with self.lock:
            FakeClient.calls[model] = FakeClient.calls.get(model, 0) + 1
        r = self.replies[model]
        r = r(prompt) if callable(r) else r
        if isinstance(r, Exception):
            raise r
        return r


def service(replies, **kw):
    FakeClient.calls = {}
    steps = [JudgeStep("gpt-oss", "s", lambda r: r.fields["p"], decide_answer_absent),
             JudgeStep("deepseek", "s", lambda r: r.fields["p"], decide_answer_absent)]
    return VerificationService(lambda: FakeClient(replies), steps, max_workers=4, **kw)


def test_cascade_passes_only_if_all_pass_and_short_circuits():
    svc = service({"gpt-oss": ABSENT, "deepseek": ABSENT})
    assert svc.verify_one(VerifyRequest("a", {"p": "x"})).status == "pass"
    svc = service({"gpt-oss": PRESENT, "deepseek": ABSENT})
    r = svc.verify_one(VerifyRequest("a", {"p": "x"}))
    assert r.status == "reject" and r.decided_by == "gpt-oss" and FakeClient.calls == {"gpt-oss": 1}


def test_unparseable_judge_reply_is_rejection_not_outage():
    svc = service({"gpt-oss": "I cannot comply", "deepseek": ABSENT})
    r = svc.verify_one(VerifyRequest("a", {"p": "x"}))
    assert r.status == "reject" and r.verdicts[0]["error"] == "judge_unparseable"


def test_service_failure_is_unavailable_and_retried_once():
    state = {"n": 0}

    def flaky(_prompt):
        state["n"] += 1
        return RuntimeError("throttled") if state["n"] == 1 else ABSENT
    svc = service({"gpt-oss": flaky, "deepseek": ABSENT})
    r = svc.verify([VerifyRequest("a", {"p": "x"})])[0]
    assert r.status == "pass"                        # transient outage recovered by the second pass
    svc = service({"gpt-oss": RuntimeError("down"), "deepseek": ABSENT})
    r = svc.verify([VerifyRequest("a", {"p": "x"})])[0]
    assert r.status == "unavailable"


def test_cache_answers_identical_requests(tmp_path):
    cache = VerdictCache(tmp_path / "cache.jsonl")
    svc = service({"gpt-oss": ABSENT, "deepseek": ABSENT}, cache=cache)
    reqs = [VerifyRequest(str(i), {"p": "same"}) for i in range(5)]
    for r in reqs:                                    # sequential, so every repeat hits the cache
        svc.verify_one(r)
    assert FakeClient.calls == {"gpt-oss": 1, "deepseek": 1}
    reloaded = VerdictCache(tmp_path / "cache.jsonl")
    assert len(reloaded) == 2


def test_prelim_judge_reject_final():
    FakeClient.calls = {}
    steps = [JudgeStep("deepseek", "s", lambda r: r.fields["p"], decide_answer_absent)]
    prelim = JudgeStep("gemma-3-4b", "s", lambda r: r.fields["p"], decide_answer_absent)
    svc = VerificationService(lambda: FakeClient({"gemma-3-4b": PRESENT, "deepseek": ABSENT}), steps,
                              prelim=prelim, prelim_reject_final=True)
    r = svc.verify_one(VerifyRequest("a", {"p": "x"}))
    assert r.status == "reject" and "deepseek" not in FakeClient.calls


# ------------------------------------------------------------------ masking monitor

def test_mask_monitor_rates_and_bias():
    m = MaskMonitor(step_skip_rate=0.05, stop_rate=0.2, smd_threshold=0.25, min_masked_for_bias=5)
    ok = m.record_step([False] * 20, [{"len": 100}] * 20)
    assert ok.ok and ok.mask_rate == 0
    bad = m.record_step([True] * 5 + [False] * 15, [{"len": 400}] * 5 + [{"len": 100 + i} for i in range(15)])
    assert not bad.ok
    chk = m.run_check()
    assert not chk.ok and any("len" in r for r in chk.reasons)     # masked samples are longer: biased
    assert standardized_mean_difference([1, 2, 3], [1, 2, 3]) == 0


# ------------------------------------------------------------------ retrieval

def test_bm25_and_effect():
    docs = ["Marie Curie won the chemistry prize in 1911", "Rivers and rice farming", "Curie radium Paris lab"]
    s = BM25(docs).scores("When did Curie win the chemistry prize?")
    assert rank_of(s, 0) == 1
    eff = distractor_effect("Which prize did Curie win in chemistry?", "Curie chemistry prize prize chemistry Curie",
                            "Marie Curie studied radium.", ["rice farming"])
    assert eff["bm25_win"] is True and eff["effect"] == 1.0 and eff["effect_graded"] == 1.0
    from ragfailbench.rl.retrieval import graded_effect
    assert graded_effect(2, 1) == 0.5 and graded_effect(5, 1) == 0.2 and graded_effect(1, 2) == 1.0
    dense = DenseScorer(lambda texts: [[1.0, 0.0] if "chemistry" in t else [0.0, 1.0] for t in texts])
    eff = distractor_effect("chemistry?", "chemistry text", "other text", [], dense=dense)
    assert eff["dense_win"] is True and eff["effect"] == 1.0


# ------------------------------------------------------------------ GPU guard

def test_gpu_guard_stops_before_cap(tmp_path):
    t = {"now": 0.0}
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text(json.dumps({"phase": "RL-P2", "usd": 5.0}) + "\n" + json.dumps({"phase": "P2", "usd": 9.0}) + "\n")
    g = GpuHoursGuard(ledger_path=ledger, phase="RL-P2", run_id="r", price_per_hour=2.0, phase_cap_usd=10.0,
                      margin_usd=1.0, check_interval_s=300, clock=lambda: t["now"])
    t["now"] = 3600
    r = g.tick()
    assert not r.stop and r.phase_spent_usd == pytest.approx(7.0)        # 5 Bedrock + 2 GPU; P2 not counted
    t["now"] = 3600 + 3400                  # spent 5 + 3.89 = 8.89; + next interval 0.17 >= 10 - 1
    r = g.tick()
    assert r.stop and "cap" in r.reason


# ------------------------------------------------------------------ checkpoints

def make_ckpt(d, step, complete=True):
    p = d / f"checkpoint-{step}"
    p.mkdir(parents=True)
    if complete:
        (p / "trainer_state.json").write_text("{}")
        (p / "adapter_model.safetensors").write_bytes(b"x")
    else:
        (p / "trainer_state.json").write_text("{trunc")
    return p


def test_latest_complete_checkpoint_skips_partial(tmp_path):
    make_ckpt(tmp_path, 10)
    make_ckpt(tmp_path, 25)
    make_ckpt(tmp_path, 30, complete=False)
    assert latest_complete_checkpoint(tmp_path).name == "checkpoint-25"
    assert latest_complete_checkpoint(tmp_path / "missing") is None


def test_resume_point_syncs_from_s3_first(tmp_path):
    seen = []

    def runner(cmd):
        seen.append(cmd)
        make_ckpt(tmp_path / "out", 50)
        return 0
    p = resume_point(tmp_path / "out", "s3://bucket/runs/r1/checkpoints", runner=runner)
    assert seen[0][:3] == ["aws", "s3", "sync"] and p.name == "checkpoint-50"
    with pytest.raises(RuntimeError):
        s3_sync("a", "b", runner=lambda c: 1)
