"""Policy prompts for the failure-injection operators.

B00 = the original prompts (``llm_ops_v1`` for semantic hard negative and partial evidence,
``llm_ops_v2`` for conflict evidence). B01 = optimised prompts loaded from a JSON file produced by
``prompt_opt.py`` ({operator: {"system": ..., "template": ...}} with the same placeholders).
"""

from __future__ import annotations

import json
from pathlib import Path

from ragfailbench.failures.llm_operators import (
    CONFLICT_EVIDENCE_TEMPLATE,
    OPERATOR_SYSTEM,
    PARTIAL_EVIDENCE_TEMPLATE,
    SEMANTIC_HARD_NEGATIVE_TEMPLATE,
)

OPERATORS = ("semantic_hard_negative", "partial_evidence", "conflict_evidence")
PLACEHOLDERS = ("{passage}", "{question}", "{gold_answer}")

B00 = {
    "semantic_hard_negative": {"system": OPERATOR_SYSTEM, "template": SEMANTIC_HARD_NEGATIVE_TEMPLATE},
    "partial_evidence": {"system": OPERATOR_SYSTEM, "template": PARTIAL_EVIDENCE_TEMPLATE},
    "conflict_evidence": {"system": OPERATOR_SYSTEM, "template": CONFLICT_EVIDENCE_TEMPLATE},
}


def load_prompt_set(path: str | Path | None) -> dict:
    if path is None:
        return B00
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_prompt_set(data)
    return data


def validate_prompt_set(ps: dict) -> None:
    for op in OPERATORS:
        if op not in ps or not {"system", "template"} <= set(ps[op]):
            raise ValueError(f"prompt set lacks {op}")
        missing = [p for p in PLACEHOLDERS if p not in ps[op]["template"]]
        if missing:
            raise ValueError(f"{op} template lacks {missing}")


def build_messages(operator: str, *, passage: str, question: str, gold_answer: str,
                   supporting_sentence: str = "", prompt_set: dict | None = None) -> list[dict]:
    ps = (prompt_set or B00)[operator]
    user = ps["template"].format(passage=passage, question=question, gold_answer=gold_answer,
                                 supporting_sentence=supporting_sentence)
    return [{"role": "system", "content": ps["system"]}, {"role": "user", "content": user}]
