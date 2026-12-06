"""LLMClient with backend="bedrock_runtime" (offline: a fake converse function, no boto3)."""

import json
from types import SimpleNamespace

import httpx
import pytest

from ragfailbench.config import LLMConfig
from ragfailbench.generation.bedrock_backend import (
    BedrockBackendError,
    resolve_bedrock_model_id,
    to_openai_response,
)
from ragfailbench.generation.llm_client import LLMClient


def result(ok=True, text="Paris", tin=40, tout=2, stop="end_turn", attempts=1, errors=(),
           error_type=None, retryable=None):
    return SimpleNamespace(
        ok=ok, text=text, reasoning_text="", stop_reason=stop if ok else None,
        input_tokens=tin if ok else None, output_tokens=tout if ok else None,
        total_tokens=(tin + tout) if ok else None, latency_ms=120 if ok else None,
        server_latency_ms=100 if ok else None, attempts=attempts, request_id="r1",
        request_hash="abc", error_type=error_type, error_message="boom" if not ok else None,
        retryable=retryable, attempt_errors=list(errors))


class FakeConverse:
    def __init__(self, *results):
        self.results = list(results)
        self.calls = []

    def __call__(self, model_id, messages, **kw):
        self.calls.append({"model_id": model_id, "messages": messages, **kw})
        return self.results.pop(0)


def bedrock_client(tmp_path, *results, **kw):
    # default_model applies only when CHAT_MODEL is unset; tests pass model= where it matters
    cfg = LLMConfig(backend="bedrock_runtime", aws_profile="research-admin", default_model="qwen3-32b",
                    max_retries=4, retry_backoff_seconds=1.5, **kw)
    client = LLMClient.from_config(cfg, raw_log_path=tmp_path / "llm_raw.jsonl")
    client._converse_fn = FakeConverse(*results)
    return client


def test_alias_resolution():
    assert resolve_bedrock_model_id("qwen3-32b") == "qwen.qwen3-32b-v1:0"
    assert resolve_bedrock_model_id("llama") == "us.meta.llama3-3-70b-instruct-v1:0"
    assert resolve_bedrock_model_id("us.amazon.nova-pro-v1:0") == "us.amazon.nova-pro-v1:0"
    assert resolve_bedrock_model_id("mine", {"mine": "zai.glm-4.7"}) == "zai.glm-4.7"
    with pytest.raises(ValueError):
        resolve_bedrock_model_id("no-such-alias")


def test_openai_shape():
    d = to_openai_response(result(stop="max_tokens"), "qwen3-32b")
    assert d["choices"][0]["message"]["content"] == "Paris"
    assert d["choices"][0]["finish_reason"] == "length"
    assert d["usage"] == {"prompt_tokens": 40, "completion_tokens": 2, "total_tokens": 42}
    assert d["model"] == "qwen3-32b"


def test_bedrock_backend_needs_no_gateway_url(monkeypatch, tmp_path):
    for k in ("CHAT_BASE_URL", "EVAL_BASE_URL", "INFERENCE_URL"):
        monkeypatch.delenv(k, raising=False)
    client = bedrock_client(tmp_path, result())
    assert client.base_url == "" and client.api_key is None


def test_complete_passes_system_parameters_and_settings(tmp_path):
    client = bedrock_client(tmp_path, result())
    text = client.complete("Q?", system_content="Be brief.", max_tokens=64, temperature=0.0,
                           model="qwen3-32b")
    assert text == "Paris"
    call = client._converse_fn.calls[0]
    assert call["model_id"] == "qwen.qwen3-32b-v1:0"
    assert call["messages"] == [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Q?"}]
    assert (call["max_tokens"], call["temperature"]) == (64, 0.0)
    assert (call["profile"], call["region"]) == ("research-admin", "us-east-1")
    assert (call["max_attempts"], call["backoff_s"]) == (4, 1.5)


def test_raw_log_record_matches_paper1_shape_plus_bedrock_fields(tmp_path):
    client = bedrock_client(tmp_path, result(attempts=2, errors=["ThrottlingException"]))
    client.chat([{"role": "user", "content": "Q"}], model="llama", response_format={"type": "json_object"})
    rec = json.loads((tmp_path / "llm_raw.jsonl").read_text().splitlines()[0])
    for key in ("ok", "attempt", "latency_ms", "model", "response", "ts"):
        assert key in rec
    assert rec["ok"] and rec["attempt"] == 2 and rec["model"] == "llama"
    assert rec["bedrock_model_id"] == "us.meta.llama3-3-70b-instruct-v1:0"
    assert rec["attempt_errors"] == ["ThrottlingException"]
    assert rec["response_format_dropped"] is True
    assert rec["response"]["usage"]["prompt_tokens"] == 40


def test_failure_raises_and_is_logged(tmp_path):
    client = bedrock_client(tmp_path, result(ok=False, attempts=4, errors=["ThrottlingException"] * 4,
                                             error_type="ThrottlingException", retryable=True))
    with pytest.raises(BedrockBackendError) as e:
        client.complete("Q")
    assert e.value.error_type == "ThrottlingException"
    rec = json.loads((tmp_path / "llm_raw.jsonl").read_text().splitlines()[0])
    assert rec["ok"] is False and rec["attempt"] == 4 and "ThrottlingException" in rec["error"]


def test_complete_json_parses_fenced_json(tmp_path):
    client = bedrock_client(tmp_path, result(text='```json\n{"correct": true, "confidence": 0.9}\n```'))
    assert client.complete_json("judge") == {"correct": True, "confidence": 0.9}


def test_for_evaluation_uses_bedrock_backend(tmp_path):
    app = SimpleNamespace(
        llm=LLMConfig(backend="bedrock_runtime", aws_region="us-west-2"),
        evaluation=SimpleNamespace(models=["nova-pro"], default_model="nova-pro", max_tokens=1024,
                                   temperature=0.0, base_url_env="EVAL_BASE_URL",
                                   api_key_env="EVAL_API_KEY"))
    client = LLMClient.for_evaluation(app)
    assert client.backend == "bedrock_runtime" and client.aws_region == "us-west-2"


def test_default_backend_is_unchanged(monkeypatch):
    monkeypatch.setenv("CHAT_BASE_URL", "http://gateway.invalid")
    client = LLMClient.from_config(LLMConfig())
    assert client.backend == "openai_compat" and client.base_url == "http://gateway.invalid"
    assert LLMConfig().backend == "openai_compat"


def test_openai_compat_path_still_posts_chat_completions(monkeypatch):
    monkeypatch.setenv("CHAT_BASE_URL", "http://gateway.invalid")
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}],
                                         "usage": {"prompt_tokens": 5, "completion_tokens": 1}})

    client = LLMClient.from_config(LLMConfig(default_model="qwen3-32b"))
    client._client = httpx.Client(transport=httpx.MockTransport(handler))
    assert client.complete("hi", temperature=0.2) == "ok"
    assert seen["url"].endswith("/v1/chat/completions")
    assert seen["body"]["model"] == "qwen3-32b" and seen["body"]["temperature"] == 0.2


def test_unknown_backend_rejected():
    with pytest.raises(ValueError):
        LLMClient(backend="nope")
