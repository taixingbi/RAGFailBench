"""Fail-closed multi-judge verification and the deterministic checks of the LLM operators."""

from types import SimpleNamespace

import pytest

from ragfailbench.config import LLMConfig
from ragfailbench.failures.llm_operators import (
    answer_leaks,
    check_partial_evidence,
    check_semantic_hard_negative,
    parse_passage,
)
from ragfailbench.generation.llm_client import LLMClient
from ragfailbench.validation.multi_judge import (
    check_role_separation,
    decide_alternate_wrong,
    decide_answer_absent,
    decide_answerability,
    model_family,
    run_multi_judge,
)


def client_returning(replies: dict):
    """LLMClient on the bedrock backend whose fake converse returns per-model text or fails."""
    def fake(model_id, messages, **kw):
        text = replies[model_id]
        if isinstance(text, Exception):
            return SimpleNamespace(ok=False, text="", reasoning_text="", stop_reason=None, input_tokens=None,
                                   output_tokens=None, total_tokens=None, latency_ms=None, server_latency_ms=None,
                                   attempts=1, request_id=None, request_hash="h", error_type="ThrottlingException",
                                   error_message="x", retryable=True, attempt_errors=["ThrottlingException"])
        return SimpleNamespace(ok=True, text=text, reasoning_text="", stop_reason="end_turn", input_tokens=10,
                               output_tokens=5, total_tokens=15, latency_ms=1, server_latency_ms=1, attempts=1,
                               request_id="r", request_hash="h", error_type=None, error_message=None,
                               retryable=None, attempt_errors=[])
    c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime"))
    c._converse_fn = fake
    return c


ANS_OK = '{"answerable": true, "answer_supported": true, "answer_unique": true, "question_clear": true, "confidence": 0.9}'
JUDGES = ["deepseek", "gpt-oss"]
IDS = {"deepseek": "deepseek.v3.2", "gpt-oss": "openai.gpt-oss-120b-1:0"}


def run(replies):
    c = client_returning({IDS[k]: v for k, v in replies.items()})
    return run_multi_judge(c, JUDGES, prompt="p", system="s", decide=decide_answerability(0.6))


def test_both_judges_must_pass():
    assert run({"deepseek": ANS_OK, "gpt-oss": ANS_OK}).passed
    r = run({"deepseek": ANS_OK, "gpt-oss": ANS_OK.replace('"answer_unique": true', '"answer_unique": false')})
    assert not r.passed and not r.unanimous and r.n_errors == 0


@pytest.mark.parametrize("bad", ["not json at all", '{"answerable": true}', RuntimeError("down")])
def test_errors_and_malformed_verdicts_fail_closed(bad):
    r = run({"deepseek": ANS_OK, "gpt-oss": bad})
    assert not r.passed and r.n_errors == 1
    v = r.verdicts[1]
    assert not v.ok and not v.passed and v.error in ("unparseable", "missing_fields", "call_failed: BedrockBackendError")


def test_low_confidence_fails():
    low = ANS_OK.replace("0.9", "0.3")
    assert not run({"deepseek": low, "gpt-oss": ANS_OK}).passed


def test_decision_rules():
    assert decide_answer_absent({"answer_available": False}) is True
    assert decide_answer_absent({"answer_available": "true"}) is False
    assert decide_answer_absent({}) is None
    assert decide_alternate_wrong({"correct": False}) is True
    assert decide_alternate_wrong({"correct": "maybe"}) is None


def test_role_separation():
    assert model_family("us.meta.llama3-3-70b-instruct-v1:0") == "meta"
    assert model_family("ministral-14b") == model_family("mistral.mistral-large-3-675b-instruct") == "mistral"
    check_role_separation(["qwen3-32b", "ministral-14b", "gemma-3-27b"], ["deepseek", "gpt-oss"], ["nova-lite"])
    with pytest.raises(ValueError):
        check_role_separation(["qwen3-32b"], ["qwen3-next-80b-a3b", "deepseek"])
    with pytest.raises(ValueError):
        check_role_separation(["qwen3-32b"], ["gpt-oss", "gpt-oss-20b"])


SOURCE = ("Marie Curie was a Polish and naturalised-French physicist and chemist. In 1903 she shared the "
          "Nobel Prize in Physics with Pierre Curie and Henri Becquerel. She later won the Nobel Prize in "
          "Chemistry in 1911 for the discovery of polonium and radium.")
Q = "In which year did Marie Curie win the Nobel Prize in Chemistry?"


def test_semantic_hard_negative_checks():
    good = ("Marie Curie founded the Curie Institutes in Paris and in Warsaw, which remain major centres of "
            "medical research. During the First World War she developed mobile radiography units that served "
            "field hospitals, and she trained women as radiological assistants. Her Nobel Prize work in "
            "chemistry is often discussed together with that of her daughter Irène Joliot-Curie.")
    assert check_semantic_hard_negative(good, question=Q, gold_answer="1911", source_passage=SOURCE,
                                        supporting_sentence="She later won ...") == []
    leak = good + " She received the chemistry prize in 1911."
    assert "answer_present" in check_semantic_hard_negative(leak, question=Q, gold_answer="1911",
                                                            source_passage=SOURCE, supporting_sentence="x")
    meta = good + " The year of the prize is not mentioned."
    assert "meta_language" in check_semantic_hard_negative(meta, question=Q, gold_answer="1911",
                                                           source_passage=SOURCE, supporting_sentence="x")
    assert check_semantic_hard_negative("", question=Q, gold_answer="1911", source_passage=SOURCE,
                                        supporting_sentence="x") == ["empty"]
    off = " ".join(["The river delta supports extensive rice farming and fishing communities."] * 5)
    assert "off_topic" in check_semantic_hard_negative(off, question=Q, gold_answer="1911", source_passage=SOURCE,
                                                       supporting_sentence="x")


def test_partial_evidence_checks():
    good = SOURCE.replace(" in 1911", "")
    assert check_partial_evidence(good, question=Q, gold_answer="1911", source_passage=SOURCE) == []
    assert "answer_present" in check_partial_evidence(SOURCE, question=Q, gold_answer="1911", source_passage=SOURCE)
    assert "rest_not_kept" in check_partial_evidence(
        "Marie Curie won a chemistry Nobel Prize for discovering elements; she was born in Warsaw to a family of "
        "teachers and studied in Paris at the Sorbonne alongside physicists.",
        question=Q, gold_answer="1911", source_passage=SOURCE)
    assert "source_lacks_answer" in check_partial_evidence(good, question=Q, gold_answer="1911",
                                                           source_passage=good)


def test_answer_leak_variants_and_parse():
    assert answer_leaks("born on 4 July 1990", "July 4, 1990") or answer_leaks("born on July 4, 1990", "July 4, 1990")
    assert parse_passage({"passage": "  x "}) == "x" and parse_passage(None) == ""
