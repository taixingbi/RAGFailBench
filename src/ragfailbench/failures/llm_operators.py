"""LLM-based failure operators (Paper 3): semantic hard negative and partial evidence.

Both rewrite or write a passage so that the question can no longer be answered from it
(expected behaviour: abstain), while staying on topic and realistic. Each operator has a
prompt, a parser and deterministic checks; independent judges (``validation.multi_judge``)
confirm that the answer is absent. Deterministic operators in this package are unchanged.
"""

from __future__ import annotations

import re
from typing import Any

from ragfailbench.evaluation.generation_metrics import (
    contains_answer,
    contains_answer_variant,
    normalize_answer,
)
from ragfailbench.utils import char_ngrams, jaccard

PROMPT_VERSION = "llm_ops_v1"

OPERATOR_SYSTEM = (
    "You write evaluation data for a retrieval-augmented question answering benchmark. "
    "You output STRICT JSON only, with no prose, no markdown, and no code fences."
)

SEMANTIC_HARD_NEGATIVE_TEMPLATE = """\
Source passage:
\"\"\"
{passage}
\"\"\"

Question: {question}
Correct answer: {gold_answer}

Write ONE new passage of 60 to 120 words in the same encyclopedic style, about the same
subject, that a search engine would plausibly retrieve for this question, but that does NOT
answer it:
- do not state, paraphrase, hint at or contradict the correct answer;
- do not give any other answer to the question;
- use other true-sounding facts about the same subject (related people, places, events, dates
  that are not the answer);
- do not copy sentences from the source passage;
- do not say that information is missing or unknown.

Return JSON: {{"passage": "<text>"}}
"""

PARTIAL_EVIDENCE_TEMPLATE = """\
Passage:
\"\"\"
{passage}
\"\"\"

Question: {question}
Correct answer: {gold_answer}
Sentence that contains the answer: {supporting_sentence}

Rewrite the passage so that it keeps all of its other information, wording and style but no
longer contains the information needed to answer the question:
- remove only the answer and the words that would let a reader infer it;
- keep the rest of the sentence that contained it, so the passage still looks related;
- do not replace the answer with a different value and do not hint at it;
- do not say that information is missing or unknown.

Return JSON: {{"passage": "<text>"}}
"""

META_PHRASES = re.compile(
    r"\b(the (source )?passage|this passage|the text|not (mentioned|specified|stated|given|provided)|"
    r"unknown|no information|cannot be determined|unspecified)\b",
    re.IGNORECASE,
)
_STOP = {
    "what", "which", "when", "where", "who", "whom", "whose", "how", "many", "much", "does", "did", "was",
    "were", "is", "are", "the", "and", "for", "with", "from", "that", "this", "into", "during", "after",
    "before", "year", "name", "named", "first", "been", "have", "has", "had", "their", "they", "them",
}


def build_semantic_hard_negative_prompt(*, passage: str, question: str, gold_answer: str) -> str:
    return SEMANTIC_HARD_NEGATIVE_TEMPLATE.format(passage=passage, question=question, gold_answer=gold_answer)


def build_partial_evidence_prompt(*, passage: str, question: str, gold_answer: str,
                                  supporting_sentence: str) -> str:
    return PARTIAL_EVIDENCE_TEMPLATE.format(passage=passage, question=question, gold_answer=gold_answer,
                                            supporting_sentence=supporting_sentence)


def parse_passage(data: dict[str, Any] | None) -> str:
    return str((data or {}).get("passage") or "").strip()


def _content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 4 and w not in _STOP}


def answer_leaks(text: str, gold: str) -> bool:
    return contains_answer(text, gold) or contains_answer_variant(text, gold)


def topical_overlap(passage: str, question: str) -> float:
    q = _content_words(question)
    return len(q & _content_words(passage)) / len(q) if q else 0.0


def check_semantic_hard_negative(passage: str, *, question: str, gold_answer: str,
                                 source_passage: str, supporting_sentence: str) -> list[str]:
    """Deterministic reasons to reject (empty = passed)."""
    reasons: list[str] = []
    words = len(passage.split())
    if not passage:
        return ["empty"]
    if words < 40 or words > 220:
        reasons.append("length_out_of_range")
    if answer_leaks(passage, gold_answer):
        reasons.append("answer_present")
    if normalize_answer(supporting_sentence) and normalize_answer(supporting_sentence) in normalize_answer(passage):
        reasons.append("copies_supporting_sentence")
    if jaccard(char_ngrams(passage), char_ngrams(source_passage)) > 0.6:
        reasons.append("near_copy_of_source")
    if topical_overlap(passage, question) < 0.3:
        reasons.append("off_topic")
    if META_PHRASES.search(passage):
        reasons.append("meta_language")
    return reasons


def check_partial_evidence(passage: str, *, question: str, gold_answer: str, source_passage: str) -> list[str]:
    reasons: list[str] = []
    if not passage:
        return ["empty"]
    if not answer_leaks(source_passage, gold_answer):
        reasons.append("source_lacks_answer")
    if answer_leaks(passage, gold_answer):
        reasons.append("answer_present")
    ratio = len(passage) / max(1, len(source_passage))
    if ratio < 0.5 or ratio > 1.2:
        reasons.append("length_ratio_out_of_range")
    if jaccard(char_ngrams(passage), char_ngrams(source_passage)) < 0.4:
        reasons.append("rest_not_kept")
    if topical_overlap(passage, question) < 0.3:
        reasons.append("off_topic")
    if META_PHRASES.search(passage):
        reasons.append("meta_language")
    return reasons
