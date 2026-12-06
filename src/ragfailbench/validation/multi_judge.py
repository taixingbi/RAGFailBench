"""Fail-closed verification by several independent LLM judges.

A sample passes only if **every** judge returns a parseable verdict that explicitly passes.
A failed call, an unparseable reply or a verdict missing a required field counts as a failure
(``verifier_error``), never as a pass. Judges should come from model families other than the
generator's (checked by ``check_role_separation``).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable

from ragfailbench.generation.llm_client import LLMClient, extract_json

Decide = Callable[[dict[str, Any]], "bool | None"]   # None = required fields missing


@dataclass
class JudgeVerdict:
    judge: str
    ok: bool                       # a usable verdict was obtained
    passed: bool                   # explicit pass (False whenever ok is False)
    data: dict[str, Any] | None = None
    error: str | None = None


@dataclass
class MultiJudgeResult:
    passed: bool
    verdicts: list[JudgeVerdict] = field(default_factory=list)

    @property
    def n_errors(self) -> int:
        return sum(1 for v in self.verdicts if not v.ok)

    @property
    def unanimous(self) -> bool:
        return all(v.ok for v in self.verdicts) and len({v.passed for v in self.verdicts}) == 1

    def to_dict(self) -> dict[str, Any]:
        return {"passed": self.passed, "unanimous": self.unanimous, "n_errors": self.n_errors,
                "verdicts": [asdict(v) for v in self.verdicts]}


def judge_once(client: LLMClient, judge: str, *, prompt: str, system: str, decide: Decide,
               max_tokens: int = 600, temperature: float = 0.0) -> JudgeVerdict:
    try:
        text = client.complete(prompt, system_content=system, max_tokens=max_tokens,
                               temperature=temperature, model=judge)
    except Exception as exc:  # noqa: BLE001 - any failure is a non-pass
        return JudgeVerdict(judge, ok=False, passed=False, error=f"call_failed: {type(exc).__name__}")
    data = extract_json(text)
    if data is None:
        return JudgeVerdict(judge, ok=False, passed=False, error="unparseable")
    try:
        decision = decide(data)
    except (TypeError, ValueError):
        decision = None
    if decision is None:
        return JudgeVerdict(judge, ok=False, passed=False, data=data, error="missing_fields")
    return JudgeVerdict(judge, ok=True, passed=bool(decision), data=data)


def run_multi_judge(client: LLMClient, judges: list[str], *, prompt: str, system: str,
                    decide: Decide, max_tokens: int = 600, temperature: float = 0.0) -> MultiJudgeResult:
    if not judges:
        raise ValueError("at least one judge is required")
    verdicts = [judge_once(client, j, prompt=prompt, system=system, decide=decide,
                           max_tokens=max_tokens, temperature=temperature) for j in judges]
    return MultiJudgeResult(passed=all(v.ok and v.passed for v in verdicts), verdicts=verdicts)


# ------------------------------------------------------------------ decision rules

def _bool(data: dict[str, Any], key: str) -> bool | None:
    v = data.get(key)
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("true", "false"):
        return v.strip().lower() == "true"
    return None


def decide_answerability(min_confidence: float = 0.6) -> Decide:
    """Paper 1's answerability criteria (all four true and confidence >= threshold)."""
    def decide(data: dict[str, Any]) -> bool | None:
        flags = [_bool(data, k) for k in ("answerable", "answer_supported", "answer_unique", "question_clear")]
        if any(f is None for f in flags) or "confidence" not in data:
            return None
        return all(flags) and float(data["confidence"]) >= min_confidence
    return decide


def decide_answer_absent(data: dict[str, Any]) -> bool | None:
    """Absence judge: passes when the context does NOT give the answer."""
    v = _bool(data, "answer_available")
    return None if v is None else not v


def decide_alternate_wrong(data: dict[str, Any]) -> bool | None:
    """Correctness judge applied to a conflict alternate: passes when the alternate is wrong."""
    v = _bool(data, "correct")
    return None if v is None else not v


# ------------------------------------------------------------------ role separation

FAMILY_PREFIXES = {
    "qwen": "qwen", "amazon": "amazon", "nova": "amazon", "meta": "meta", "llama": "meta",
    "openai": "openai", "gpt-oss": "openai", "deepseek": "deepseek", "google": "google",
    "gemma": "google", "mistral": "mistral", "ministral": "mistral", "zai": "zai", "glm": "zai",
    "moonshot": "moonshot", "kimi": "moonshot", "minimax": "minimax", "nvidia": "nvidia",
    "nemotron": "nvidia",
}


def model_family(name: str) -> str:
    n = name.lower().removeprefix("us.")
    for prefix, fam in FAMILY_PREFIXES.items():
        if n.startswith(prefix):
            return fam
    return n.split(".")[0].split("-")[0]


def check_role_separation(generators: list[str], judges: list[str], others: list[str] | None = None) -> None:
    """Refuse configurations where a judge (or a model in ``others``) shares a family with a generator."""
    gen_fams = {model_family(g) for g in generators}
    for role, names in (("judge", judges), ("other", others or [])):
        clash = sorted({n for n in names if model_family(n) in gen_fams})
        if clash:
            raise ValueError(f"{role} model(s) {clash} share a family with a generator {sorted(gen_fams)}")
    judge_fams = [model_family(j) for j in judges]
    if len(set(judge_fams)) != len(judge_fams):
        raise ValueError(f"judges must come from different families: {judges}")
