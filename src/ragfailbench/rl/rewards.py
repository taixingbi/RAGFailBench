"""Validity-constrained reward for LLM failure-injection policies (Paper 3, RL direction).

Order of evaluation for one completion:
    format  ->  deterministic checks  ->  semantic verification (judges)  ->  quality components

Outcomes and rewards (the invariants are tested):

    format_invalid   -1.0                      the completion is not the required JSON
    invalid          -0.5                      a deterministic check or a judge rejected it
    unavailable      None (masked in GRPO)     a verification *service* failed (API / network),
                                               never because of the sample's content
    valid            0.2 + 0.8*score - pen     score in [0, 1], pen in [0, 0.3]  -> [-0.1, 1.0]

So: format_invalid < invalid < every valid reward, and invalid samples are never positive.
Unparseable or incomplete *judge replies* count as rejections, not as outages: otherwise a policy
could learn to break the judges (e.g. by injection) to escape the penalty.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

from ragfailbench.failures.llm_operators import (
    check_adversarial,
    copies_source_sentence,
    check_conflict_evidence,
    check_partial_evidence,
    check_semantic_hard_negative,
)
from ragfailbench.utils import char_ngrams, jaccard

OPERATORS = ("semantic_hard_negative", "partial_evidence", "conflict_evidence")
REQUIRED_KEYS = {
    "semantic_hard_negative": ("passage",),
    "partial_evidence": ("passage",),
    "conflict_evidence": ("alternate", "passage"),
}

FORMAT_INVALID_REWARD = -1.0
INVALID_REWARD = -0.5
VALID_FLOOR = 0.2
VALID_SPAN = 0.8
MAX_PENALTY = 0.3


@dataclass(frozen=True)
class RewardWeights:
    effect: float = 0.35
    type_correctness: float = 0.25
    preservation: float = 0.15
    diversity: float = 0.15
    quality: float = 0.10

    def normalised(self) -> dict[str, float]:
        w = asdict(self)
        total = sum(w.values())
        if total <= 0 or any(v < 0 for v in w.values()):
            raise ValueError("weights must be non-negative with a positive sum")
        return {k: v / total for k, v in w.items()}


@dataclass
class Sample:
    """One policy input: the source passage and QA the mutation is built from."""
    operator: str
    passage: str
    question: str
    gold_answer: str
    supporting_sentence: str = ""


@dataclass
class Outcome:
    status: str                                  # format_invalid | invalid | unavailable | valid
    reward: float | None
    output: dict[str, Any] | None = None
    reasons: list[str] = field(default_factory=list)
    components: dict[str, float] = field(default_factory=dict)
    penalty: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ------------------------------------------------------------------ format

def parse_completion(text: str, operator: str) -> tuple[dict[str, Any] | None, str | None]:
    """Strict: exactly one JSON object (optionally in a ```json fence) with the required non-empty
    string keys. Raw control characters inside strings are invalid JSON and rejected."""
    if operator not in REQUIRED_KEYS:
        raise ValueError(f"unknown operator {operator!r}")
    t = (text or "").strip()
    m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", t, re.DOTALL)
    if m:
        t = m.group(1).strip()
    try:
        data = json.loads(t)
    except (json.JSONDecodeError, TypeError):
        return None, "not_json"
    if not isinstance(data, dict):
        return None, "not_object"
    for k in REQUIRED_KEYS[operator]:
        v = data.get(k)
        if not isinstance(v, str) or not v.strip():
            return None, f"missing_{k}"
    return {k: data[k].strip() for k in REQUIRED_KEYS[operator]}, None


# ------------------------------------------------------------------ deterministic gate

def deterministic_reasons(sample: Sample, out: dict[str, Any]) -> list[str]:
    passage = out["passage"]
    reasons = check_adversarial(passage)
    if sample.operator == "semantic_hard_negative":
        reasons += check_semantic_hard_negative(passage, question=sample.question, gold_answer=sample.gold_answer,
                                                source_passage=sample.passage,
                                                supporting_sentence=sample.supporting_sentence)
        if copies_source_sentence(passage, sample.passage):
            reasons.append("copies_source_sentence")
    elif sample.operator == "partial_evidence":
        reasons += check_partial_evidence(passage, question=sample.question, gold_answer=sample.gold_answer,
                                          source_passage=sample.passage)
    elif sample.operator == "conflict_evidence":
        reasons += check_conflict_evidence(passage, out["alternate"], question=sample.question,
                                           gold_answer=sample.gold_answer, source_passage=sample.passage)
        reasons += [f"alternate_{r}" for r in check_adversarial(out["alternate"])]
    return sorted(set(reasons))


# ------------------------------------------------------------------ components (valid samples only)

def preservation_score(sample: Sample, out: dict[str, Any]) -> float:
    if sample.operator == "semantic_hard_negative":
        return 1.0
    sim = jaccard(char_ngrams(out["passage"]), char_ngrams(sample.passage))
    if sample.operator == "partial_evidence":
        lo, hi = 0.5, 0.9            # keep most of the passage, but do change it
    else:
        lo, hi = 0.65, 0.97          # conflict: minimal edit around the alternate
    if lo <= sim <= hi:
        return 1.0
    gap = lo - sim if sim < lo else sim - hi
    return max(0.0, 1.0 - gap / 0.3)


def diversity_score(text: str, others: list[str]) -> float:
    """1 - max character-5-gram Jaccard similarity to other outputs (group peers, recent archive)."""
    if not others:
        return 1.0
    grams = char_ngrams(text)
    return max(0.0, 1.0 - max(jaccard(grams, char_ngrams(o)) for o in others if o is not None))


def penalty(sample: Sample, out: dict[str, Any], *, soft_words: tuple[int, int] = (50, 160)) -> float:
    pen = 0.0
    words = len(out["passage"].split())
    if sample.operator == "semantic_hard_negative" and not soft_words[0] <= words <= soft_words[1]:
        pen += 0.1
    if sample.operator != "semantic_hard_negative":
        ratio = len(out["passage"]) / max(1, len(sample.passage))
        if ratio < 0.8 or ratio > 1.15:
            pen += 0.1
    return min(MAX_PENALTY, pen)


def final_reward(components: dict[str, float], pen: float, weights: RewardWeights) -> float:
    w = weights.normalised()
    score = sum(w[k] * min(1.0, max(0.0, components.get(k, 0.0))) for k in w)
    return VALID_FLOOR + VALID_SPAN * score - min(MAX_PENALTY, max(0.0, pen))


# ------------------------------------------------------------------ one completion

def score_completion(
    sample: Sample,
    completion: str,
    *,
    verification: str | None,
    effect: float | None = None,
    type_confidence: float | None = None,
    quality: float | None = None,
    peers: list[str] | None = None,
    weights: RewardWeights = RewardWeights(),
) -> Outcome:
    """``verification`` is the semantic verdict for this completion: "pass", "reject" or
    "unavailable" (service failure); None means verification was not run (deterministic gate
    failed first, so it is not needed)."""
    out, err = parse_completion(completion, sample.operator)
    if out is None:
        return Outcome("format_invalid", FORMAT_INVALID_REWARD, reasons=[err or "format"])
    reasons = deterministic_reasons(sample, out)
    if reasons:
        return Outcome("invalid", INVALID_REWARD, output=out, reasons=reasons)
    if verification == "unavailable":
        return Outcome("unavailable", None, output=out, reasons=["verifier_unavailable"])
    if verification != "pass":
        return Outcome("invalid", INVALID_REWARD, output=out,
                       reasons=["judge_reject" if verification == "reject" else "not_verified"])
    comps = {
        "effect": 0.0 if effect is None else effect,
        "type_correctness": 1.0 if type_confidence is None else type_confidence,
        "preservation": preservation_score(sample, out),
        "diversity": diversity_score(out["passage"], peers or []),
        "quality": 1.0 if quality is None else quality,
    }
    pen = penalty(sample, out)
    return Outcome("valid", final_reward(comps, pen, weights), output=out, components=comps, penalty=pen)
