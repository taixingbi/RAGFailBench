"""Budget guard: stops before a cap is exceeded, ledger persistence, fail-closed pricing."""

import json
import threading
from types import SimpleNamespace

import pytest

from ragfailbench.budget import (
    BudgetExceeded,
    BudgetGuard,
    PriceTable,
    StopConditionTriggered,
    estimate_input_tokens,
)
from ragfailbench.config import LLMConfig
from ragfailbench.generation.llm_client import LLMClient

PRICES = PriceTable({
    "qwen.qwen3-32b-v1:0": {"input": 0.15, "output": 0.60},
    "us.meta.llama3-3-70b-instruct-v1:0": {"input": 0.72, "output": 0.72},
    "pricey.model": {"input": 1000.0, "output": 1000.0},
}, source="test")
MSG = [{"role": "user", "content": "x" * 250}]   # ~100 estimated tokens + overhead


def guard(tmp_path, caps=None, **kw):
    return BudgetGuard(ledger_path=tmp_path / "ledger.jsonl", prices=PRICES,
                       caps=caps or {"total": 20.0, "phase:P1": 1.0}, phase="P1", run_id="r1", **kw)


def test_price_lookup_handles_cross_region_prefix_and_fails_closed():
    assert PRICES.lookup("us.qwen.qwen3-32b-v1:0")["input"] == 0.15
    assert PRICES.lookup("meta.llama3-3-70b-instruct-v1:0")["output"] == 0.72
    assert PRICES.cost("qwen.qwen3-32b-v1:0", 1_000_000, 1_000_000) == pytest.approx(0.75)
    with pytest.raises(KeyError):
        PRICES.lookup("unknown.model")


def test_estimate_is_conservative():
    assert estimate_input_tokens(MSG) >= 250 / 4


def test_commit_uses_reported_usage_and_writes_ledger(tmp_path):
    g = guard(tmp_path)
    r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    usd = g.commit(r, {"prompt_tokens": 1000, "completion_tokens": 100})
    assert usd == pytest.approx((1000 * 0.15 + 100 * 0.60) / 1e6)
    entry = json.loads((tmp_path / "ledger.jsonl").read_text())
    assert entry["basis"] == "reported_usage" and entry["phase"] == "P1" and entry["run_id"] == "r1"
    assert g.spent("phase:P1") == pytest.approx(usd)


def test_missing_usage_is_charged_at_worst_case(tmp_path):
    g = guard(tmp_path)
    r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    assert g.commit(r, None) == pytest.approx(r.worst_usd)


def test_refuses_call_that_could_exceed_cap(tmp_path):
    g = guard(tmp_path, caps={"phase:P1": 0.001})
    with pytest.raises(BudgetExceeded):
        g.reserve("pricey.model", MSG, 100)          # worst case far above the cap
    assert g.spent("phase:P1") == 0 and not (tmp_path / "ledger.jsonl").exists()


def test_stops_before_exceeding_and_never_overspends(tmp_path):
    cap = 0.0005
    g = guard(tmp_path, caps={"phase:P1": cap})
    calls = 0
    with pytest.raises(BudgetExceeded):
        while True:
            r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
            g.commit(r, {"prompt_tokens": r.est_input_tokens, "completion_tokens": 512})  # worst case
            calls += 1
    assert calls > 0 and g.spent("phase:P1") <= cap


def test_inflight_reservations_count_against_the_cap(tmp_path):
    g = guard(tmp_path)
    one = PRICES.cost("qwen.qwen3-32b-v1:0", estimate_input_tokens(MSG), 512)
    g2 = guard(tmp_path / "b", caps={"phase:P1": one * 1.5})
    g2.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    with pytest.raises(BudgetExceeded):
        g2.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    assert g.remaining("total") == pytest.approx(20.0)


def test_cumulative_caps_persist_across_guards(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text(json.dumps({"phase": "P0", "run_id": "old", "usd": 19.99999}) + "\n")
    g = guard(tmp_path)
    assert g.spent("total") == pytest.approx(19.99999) and g.spent("phase:P1") == 0
    with pytest.raises(BudgetExceeded):
        g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)


def test_failed_calls_free_the_reservation_and_timeouts_are_charged(tmp_path):
    g = guard(tmp_path)
    r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    assert g.release(r, error="ThrottlingException") == 0
    r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    assert g.release(r, error="ReadTimeoutError", possibly_billed_attempts=2) == pytest.approx(2 * r.worst_usd)
    r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
    assert g.commit(r, {"prompt_tokens": 10, "completion_tokens": 1},
                    possibly_billed_failed_attempts=1) > r.worst_usd


def test_error_rate_stop_condition(tmp_path):
    g = guard(tmp_path, max_error_rate=0.2, min_calls_for_error_rate=10)
    for _ in range(10):
        g.release(g.reserve("qwen.qwen3-32b-v1:0", MSG, 10), error="x")
    with pytest.raises(StopConditionTriggered):
        g.reserve("qwen.qwen3-32b-v1:0", MSG, 10)


def test_thread_safety_never_overspends(tmp_path):
    cap = 0.002
    g = guard(tmp_path, caps={"total": cap})
    def worker():
        while True:
            try:
                r = g.reserve("qwen.qwen3-32b-v1:0", MSG, 512)
            except BudgetExceeded:
                return
            g.commit(r, {"prompt_tokens": r.est_input_tokens, "completion_tokens": 512})
    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert g.spent("total") <= cap
    total = sum(json.loads(line)["usd"] for line in (tmp_path / "ledger.jsonl").read_text().splitlines())
    assert total == pytest.approx(g.spent("total"))


def _fake(ok=True):
    return SimpleNamespace(ok=ok, text="hi", reasoning_text="", stop_reason="end_turn", input_tokens=50,
                           output_tokens=5, total_tokens=55, latency_ms=10, server_latency_ms=9,
                           attempts=1, request_id="r", request_hash="h", error_type=None if ok else "X",
                           error_message=None, retryable=False, attempt_errors=[] if ok else ["X"])


def test_llm_client_charges_guard_and_blocks_over_cap(tmp_path):
    client = LLMClient.from_config(LLMConfig(backend="bedrock_runtime"))
    client._converse_fn = lambda *a, **k: _fake()
    client.budget_guard = guard(tmp_path)
    client.complete("hello", max_tokens=16, model="qwen3-32b")
    assert client.budget_guard.spent("phase:P1") == pytest.approx((50 * 0.15 + 5 * 0.60) / 1e6)
    client.budget_guard = guard(tmp_path / "tiny", caps={"total": 1e-9})
    called = []
    client._converse_fn = lambda *a, **k: called.append(1) or _fake()
    with pytest.raises(BudgetExceeded):
        client.complete("hello", max_tokens=16, model="qwen3-32b")
    assert called == []                                  # nothing was sent


def test_llm_client_unpriced_model_fails_closed(tmp_path):
    client = LLMClient.from_config(LLMConfig(backend="bedrock_runtime"))
    called = []
    client._converse_fn = lambda *a, **k: called.append(1) or _fake()
    client.budget_guard = guard(tmp_path)
    with pytest.raises(KeyError):
        client.complete("hello", model="gemma-3-27b")     # no price in the table
    assert called == []


def test_ledger_never_records_endpoint_urls(tmp_path):
    g = guard(tmp_path)
    g.release(g.reserve("qwen.qwen3-32b-v1:0", MSG, 10),
              error="HTTPStatusError: 403 Forbidden for url 'https://abc.lambda-url.us-east-1.on.aws/v1/chat'")
    assert "lambda-url" not in (tmp_path / "ledger.jsonl").read_text()
