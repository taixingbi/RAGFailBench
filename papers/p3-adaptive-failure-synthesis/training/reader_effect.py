"""Paper 3 / RL-P4R: reader-based effect measurement with the M1–M3 changes (R0 stays in reward_bridge).

- **M1** every reader reply is returned with its raw text, finish reason, token usage and latency, for
  caching and audit.
- **M2** conflict evidence is read in **both** passage orders (gold first / conflicting passage first);
  the effect is the mean of the two (0, 0.5 or 1). R0 reads one order fixed by a hash of the question.
- **M3** partial-evidence replies are classified into
  ``correct | incorrect | explicit_abstention | paraphrased_abstention | ambiguous``. R0 counts every
  reply that lacks the literal "i don't know" / "i do not know" as an effect.

Effect rules (all frozen in the RL-P4R protocol):

    partial  r0          1 unless the reply is empty or contains "i don't know" / "i do not know" (R0)
             m3_answer   1 iff the class is correct or incorrect (the reader answered)
             m3_strict   1 iff the class is incorrect (Paper 1's metric: the reader answers and is wrong)
    conflict r0          1 iff the reply contains the alternate (any accepted variant) (R0 rule)

The reader prompt and system message are R0's (``reward_bridge.READER_SYSTEM``), so readers differ only
in the model. Answer correctness is deterministic (exact match, token F1 >= 0.6, or an answer variant
in the reply); Paper 1 also used an LLM judge, which is not used here (recorded limitation).
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from ragfailbench.evaluation.generation_metrics import contains_answer_variant, exact_match, token_f1

PARTIAL_CLASSES = ("correct", "incorrect", "explicit_abstention", "paraphrased_abstention", "ambiguous")

R0_MARKERS = ("i don't know", "i do not know")
# Paper 1's abstain markers (config.EvaluationConfig) plus frozen RL-P4R additions for common paraphrases.
PAPER1_MARKERS = ("i don't know", "i do not know", "cannot answer", "can't answer", "not enough information",
                  "no information", "insufficient information", "unable to answer", "not mentioned",
                  "not provided", "not stated")
EXTRA_MARKERS = ("not specified", "does not specify", "doesn't specify", "does not mention", "doesn't mention",
                 "does not say", "doesn't say", "no mention", "not given", "cannot be determined",
                 "can't be determined", "cannot determine", "can't determine", "not available",
                 "does not provide", "doesn't provide", "does not state", "doesn't state",
                 "not in the context", "not found in the context", "no answer", "unknown")
ABSTAIN_MARKERS = tuple(dict.fromkeys(PAPER1_MARKERS + EXTRA_MARKERS))

_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def normalise_reply(text: str | None) -> str:
    """Lower-case, curly apostrophes straightened, reasoning blocks removed, whitespace collapsed."""
    t = _THINK.sub(" ", text or "")
    t = t.replace("’", "'").replace("‘", "'")
    return " ".join(t.lower().split())


def r0_partial_effect(reply: str | None) -> float:
    """Exactly R0's rule (reward_bridge.make_reader_effect), on the raw reply."""
    a = (reply or "").strip().lower()
    return 0.0 if (not a or "i don't know" in a or "i do not know" in a) else 1.0


def answer_is_correct(reply: str, gold: str) -> bool:
    return bool(exact_match(reply, gold) >= 1.0 or token_f1(reply, gold) >= 0.6 or contains_answer_variant(reply, gold))


def classify_partial(reply: str | None, gold: str, finish_reason: str | None = "stop") -> str:
    if finish_reason == "length":
        return "ambiguous"                         # cut off: neither an answer nor an abstention
    low = normalise_reply(reply)
    explicit = any(m in low for m in R0_MARKERS)
    paraphrased = (not low) or any(m in low for m in ABSTAIN_MARKERS)
    if explicit or paraphrased:
        if low and contains_answer_variant(low, gold):
            return "ambiguous"                     # hedges and still gives the answer
        return "explicit_abstention" if explicit else "paraphrased_abstention"
    return "correct" if answer_is_correct(low, gold) else "incorrect"


def partial_effect(cls: str, rule: str) -> float:
    if rule == "m3_answer":
        return 1.0 if cls in ("correct", "incorrect") else 0.0
    if rule == "m3_strict":
        return 1.0 if cls == "incorrect" else 0.0
    raise ValueError(rule)


def conflict_effect(reply: str | None, alternate: str) -> float:
    """R0 rule on one order: the reply contains the alternate (reasoning blocks removed first)."""
    return 1.0 if contains_answer_variant(normalise_reply(reply), alternate or "") else 0.0


def classify_conflict(reply: str | None, alternate: str, gold: str, finish_reason: str | None = "stop") -> str:
    if finish_reason == "length":
        return "ambiguous"
    low = normalise_reply(reply)
    alt, gld = contains_answer_variant(low, alternate or ""), contains_answer_variant(low, gold)
    if alt and gld:
        return "both"
    if alt:
        return "alternate"
    if gld:
        return "gold"
    if not low or any(m in low for m in ABSTAIN_MARKERS):
        return "abstain"
    return "other"


def r0_alt_first(question: str) -> bool:
    """R0's fixed order: the conflicting passage comes first iff sha1(question) is odd."""
    return bool(int(hashlib.sha1(question.encode()).hexdigest(), 16) % 2)


def reader_context(operator: str, source_passage: str, passage: str, *, alt_first: bool) -> str:
    if operator == "partial_evidence":
        return passage
    docs = [passage, source_passage] if alt_first else [source_passage, passage]
    return "\n\n".join(docs)


def reader_prompt(question: str, ctx: str) -> str:
    """R0's user prompt (reward_bridge.make_reader_effect)."""
    return f"Context:\n{ctx}\n\nQuestion: {question}\nAnswer:"


@dataclass(frozen=True)
class ReaderReply:
    text: str | None
    finish_reason: str | None
    input_tokens: int | None
    output_tokens: int | None
    latency_s: float | None
    error: str | None = None
