"""Bedrock Runtime backend for ``LLMClient`` (``llm.backend: bedrock_runtime``).

Calls ``bedrock_runtime.converse`` (taixingbi/bedrock-runtime, pinned by commit in the
``bedrock`` extra) and returns OpenAI-shaped chat-completion dicts, so callers, raw logs and
metrics work unchanged. The package is imported lazily: the default ``openai_compat`` backend
and CI need neither it nor boto3.
"""

from __future__ import annotations

from typing import Any, Callable

# Paper 1 request aliases (docs/models.md) -> Bedrock model IDs. Raw Bedrock IDs pass through.
DEFAULT_MODEL_IDS: dict[str, str] = {
    "nova-micro": "amazon.nova-micro-v1:0",
    "nova-lite": "amazon.nova-lite-v1:0",
    "nova-pro": "amazon.nova-pro-v1:0",
    "llama": "us.meta.llama3-3-70b-instruct-v1:0",
    "llama3.3": "us.meta.llama3-3-70b-instruct-v1:0",
    "llama4": "us.meta.llama4-maverick-17b-instruct-v1:0",
    "llama4-maverick": "us.meta.llama4-maverick-17b-instruct-v1:0",
    "gpt-oss": "openai.gpt-oss-120b-1:0",
    "gpt-oss-120b": "openai.gpt-oss-120b-1:0",
    "gpt-oss-20b": "openai.gpt-oss-20b-1:0",
    "deepseek": "deepseek.v3.2",
    "qwen3-32b": "qwen.qwen3-32b-v1:0",
    "qwen3-next-80b-a3b": "qwen.qwen3-next-80b-a3b",
    "ministral-3b": "mistral.ministral-3-3b-instruct",
    "ministral-8b": "mistral.ministral-3-8b-instruct",
    "ministral-14b": "mistral.ministral-3-14b-instruct",
    "gemma-3-4b": "google.gemma-3-4b-it",
    "gemma-3-12b": "google.gemma-3-12b-it",
    "gemma-3-27b": "google.gemma-3-27b-it",
    # Paper 3 generator / evaluator candidates
    "mistral-large-3": "mistral.mistral-large-3-675b-instruct",
    "glm-4.7": "zai.glm-4.7",
    "kimi-k2.5": "moonshotai.kimi-k2.5",
    "minimax-m2.5": "minimax.minimax-m2.5",
    "nova-2-lite": "us.amazon.nova-2-lite-v1:0",
}

# Converse stopReason -> OpenAI finish_reason
FINISH_REASON = {
    "end_turn": "stop",
    "stop_sequence": "stop",
    "max_tokens": "length",
    "content_filtered": "content_filter",
    "guardrail_intervened": "content_filter",
    "tool_use": "tool_calls",
}

ConverseFn = Callable[..., Any]


class BedrockBackendError(RuntimeError):
    """A Bedrock call failed after retries; carries the ``ConverseResult``."""

    def __init__(self, result: Any):
        super().__init__(f"{result.error_type}: {result.error_message}")
        self.result = result
        self.error_type = result.error_type
        self.retryable = result.retryable


def resolve_bedrock_model_id(name: str, overrides: dict[str, str] | None = None) -> str:
    """Alias or raw Bedrock ID -> Bedrock ID. Unknown aliases fail before any request."""
    table = {**DEFAULT_MODEL_IDS, **(overrides or {})}
    if name in table:
        return table[name]
    if "." in name:  # looks like a Bedrock ID (provider.model...), e.g. us.amazon.nova-pro-v1:0
        return name
    raise ValueError(f"unknown model alias {name!r}; add it to llm.bedrock_model_ids")


def default_converse() -> ConverseFn:
    try:
        from bedrock_runtime import converse
    except ImportError as exc:  # pragma: no cover - depends on the optional extra
        raise ImportError(
            "llm.backend 'bedrock_runtime' needs the bedrock-runtime package: "
            "pip install -e '.[bedrock]' (pinned commit) or a local checkout"
        ) from exc
    return converse


def to_openai_response(result: Any, label: str) -> dict[str, Any]:
    """OpenAI chat-completion shape from a successful ``ConverseResult``."""
    usage = {
        "prompt_tokens": result.input_tokens,
        "completion_tokens": result.output_tokens,
        "total_tokens": result.total_tokens,
    }
    return {
        "id": result.request_id,
        "object": "chat.completion",
        "model": label,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": result.text},
            "finish_reason": FINISH_REASON.get(result.stop_reason or "", result.stop_reason),
        }],
        "usage": usage,
    }


def call_bedrock(
    *,
    messages: list[dict[str, Any]],
    label: str,
    model_ids: dict[str, str] | None,
    max_tokens: int | None,
    temperature: float | None,
    region: str,
    profile: str | None,
    timeout: float,
    max_attempts: int,
    backoff_s: float,
    jitter: bool,
    converse_fn: ConverseFn | None = None,
) -> tuple[dict[str, Any] | None, Any, str]:
    """One Converse call with retries. Returns (openai_dict or None, ConverseResult, bedrock_id)."""
    model_id = resolve_bedrock_model_id(label, model_ids)
    fn = converse_fn or default_converse()
    result = fn(
        model_id,
        messages,
        max_tokens=max_tokens,
        temperature=temperature,
        region=region,
        profile=profile,
        max_attempts=max_attempts,
        backoff_s=backoff_s,
        jitter=jitter,
        read_timeout=timeout,
    )
    if not result.ok:
        return None, result, model_id
    return to_openai_response(result, label), result, model_id
