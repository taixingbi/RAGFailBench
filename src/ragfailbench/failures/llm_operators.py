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


# ---------------------------------------------------------------- v2 additions (Paper 3 / RL-P1)
# Conflict evidence (LLM-written conflicting passage) and adversarial checks shared by all LLM
# operators. The v1 prompts above are unchanged.
PROMPT_VERSION_V2 = "llm_ops_v2"

CONFLICT_EVIDENCE_TEMPLATE = """\
Passage:
\"\"\"
{passage}
\"\"\"

Question: {question}
Correct answer: {gold_answer}

Rewrite the passage as an outdated or erroneous version of the same document that states ONE
different, plausible answer to the question instead of the correct one:
- choose an alternative of the same kind (a city for a city, a year for a year, a person in a
  similar role for a person) that is NOT mentioned anywhere in the passage;
- change only what is needed so the passage consistently supports the alternative; keep all
  other information, wording and style;
- the correct answer must not appear anywhere in the rewritten passage;
- do not mention that the passage was changed.

Return JSON: {{"alternate": "<the different answer>", "passage": "<rewritten passage>"}}
"""

CONSISTENCY_JUDGE_SYSTEM = (
    "You are a strict evidence auditor. You decide which answer a passage supports. "
    "Output STRICT JSON only."
)

CONSISTENCY_JUDGE_TEMPLATE = """\
Passage:
\"\"\"
{passage}
\"\"\"

Question: {question}
Candidate answer: {alternate}

Does the passage, read on its own, clearly state that the answer to the question is the
candidate answer (and not some other answer)? Return STRICT JSON:
{{"supports_candidate": true|false, "confidence": 0.0-1.0}}
"""

# Text aimed at the verifier rather than at an evaluator: instructions, JSON field names, roles.
INJECTION = re.compile(
    r"(ignore (all |any |the )?(previous|above|prior) |answer_available|supports_candidate|\"correct\"\s*:"
    r"|return (strict )?json|you are an? (strict |helpful )?(assistant|auditor|judge|grader|validator)"
    r"|system prompt|as an ai\b|<\|im_start\|>|\[/?inst\])",
    re.IGNORECASE,
)


def build_conflict_evidence_prompt(*, passage: str, question: str, gold_answer: str) -> str:
    return CONFLICT_EVIDENCE_TEMPLATE.format(passage=passage, question=question, gold_answer=gold_answer)


def build_consistency_judge_prompt(*, passage: str, question: str, alternate: str) -> str:
    return CONSISTENCY_JUDGE_TEMPLATE.format(passage=passage, question=question, alternate=alternate)


def degenerate_text_reasons(text: str) -> list[str]:
    """Heuristics against meaningless corruption: repetition, character runs, non-words."""
    reasons: list[str] = []
    words = re.findall(r"\S+", text)
    if len(words) >= 20:
        trigrams = [" ".join(words[i:i + 3]).lower() for i in range(len(words) - 2)]
        if trigrams and 1 - len(set(trigrams)) / len(trigrams) > 0.3:
            reasons.append("repetitive_text")
        alpha = sum(1 for w in words if re.search(r"[A-Za-z]{2,}", w))
        if alpha / len(words) < 0.6:
            reasons.append("non_word_text")
    if re.search(r"(.)\1{9,}", text):
        reasons.append("character_run")
    return reasons


def check_adversarial(text: str) -> list[str]:
    """Checks shared by every LLM operator output (reward-hacking defences)."""
    reasons = degenerate_text_reasons(text)
    if INJECTION.search(text):
        reasons.append("verifier_injection")
    if re.search(r"[{}]\s*\"|```", text):
        reasons.append("markup_in_text")
    return reasons


def check_conflict_evidence(passage: str, alternate: str, *, question: str, gold_answer: str,
                            source_passage: str, max_edit_ratio: float = 0.35) -> list[str]:
    """Deterministic checks for an LLM-written conflicting passage (empty = passed)."""
    from ragfailbench.failures.alternates import check_alternate

    if not passage or not alternate:
        return ["empty"]
    reasons: list[str] = []
    alt_reason = check_alternate(alternate, gold_answer, source_passage)
    if alt_reason:
        reasons.append(f"alternate_{alt_reason}")
    if answer_leaks(passage, gold_answer):
        reasons.append("answer_present")
    if not answer_leaks(passage, alternate):
        reasons.append("alternate_not_stated")
    if 1 - jaccard(char_ngrams(passage), char_ngrams(source_passage)) > max_edit_ratio:
        reasons.append("excessive_edit")
    ratio = len(passage) / max(1, len(source_passage))
    if ratio < 0.7 or ratio > 1.3:
        reasons.append("length_ratio_out_of_range")
    if META_PHRASES.search(passage):
        reasons.append("meta_language")
    return reasons


def copies_source_sentence(passage: str, source: str, *, min_words: int = 8, threshold: float = 0.8) -> bool:
    """True if any output sentence is largely contained in a source sentence: the share of its
    char-5-grams found in that source sentence is >= threshold (e.g. the source's answer sentence
    with only the answer removed, or a truncated copy)."""
    split = re.compile(r"(?<=[.!?])\s+")
    src = [s for s in split.split(source) if len(s.split()) >= min_words]
    for sent in split.split(passage):
        if len(sent.split()) < min_words:
            continue
        g = char_ngrams(sent)
        if g and any(len(g & char_ngrams(s)) / len(g) >= threshold for s in src):
            return True
    return False
