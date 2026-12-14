"""Paper 3 / RL-P4R9: the four partial-evidence generation arms (frozen; RL_P4R9_PROTOCOL.md section 3).

Every arm is the B00 partial-evidence prompt (``llm_ops_v1``) with one stated change, and yields 8 candidates per
question. Requests are built deterministically from a training-prompt row, so the instance and the local analysis
build identical messages; ``requests_sha256`` hashes them for the manifest.

    A0 original                 B00 unchanged, n = 8
    A1 lexical                  B00, "rewrite the sentence that contained it in your own words", n = 8
    A3 explicit strategy        4 assigned removal methods x n = 2
    A4 targeted removal         4 less-specific replacements (category / approximate / relative / generic) x n = 1
                                + 1 distractor-retaining removal x n = 4

Every arm keeps the operator's validity rules (the answer is not inferable; the passage does not say that something
was removed). Validity is decided afterwards by the unchanged RL-P4a training gate.
"""
from __future__ import annotations

import hashlib
import json
import re

from ragfailbench.failures.llm_operators import OPERATOR_SYSTEM, PARTIAL_EVIDENCE_TEMPLATE

OPERATOR = "partial_evidence"
ARMS = ("A0", "A1", "A3", "A4")
K = 8                                          # candidates per question per arm
DECODING = {"temperature": 1.0, "top_p": 1.0, "max_tokens": 384}
MODEL = {"name": "Qwen/Qwen2.5-7B-Instruct", "revision": "a09a35458c702b33eeacc393d103063234e8bc28", "adapter": None}

_KEEP_WORDING = "keeps all of its other information, wording and style but no\nlonger contains"
_REMOVE_BULLET = "- remove only the answer and the words that would let a reader infer it;\n"
_NO_VALUE = "- do not replace the answer with a different value and do not hint at it;"
_RETURN = "\nReturn JSON:"

for _s in (_KEEP_WORDING, _REMOVE_BULLET, _NO_VALUE, _RETURN):
    assert PARTIAL_EVIDENCE_TEMPLATE.count(_s) == 1, _s


def _method(template: str, text: str) -> str:
    return template.replace(_RETURN, f"\nMethod: {text}\n{_RETURN}")


def _allow_vaguer(template: str) -> str:
    return template.replace(_NO_VALUE, "- do not replace the answer with a different specific value and do not hint at "
                                       "it (a less specific expression that does not identify the answer is allowed);")


A1_TEMPLATE = PARTIAL_EVIDENCE_TEMPLATE.replace(
    _KEEP_WORDING, "keeps all of its other information and style but no\nlonger contains").replace(
    _REMOVE_BULLET, _REMOVE_BULLET + "- rewrite the sentence that contained the answer in your own words, keeping the rest "
                                     "of its meaning;\n")

A3_METHODS = {
    "span_deletion": "Delete only the shortest span of words that states the answer, and adjust the grammar as little "
                     "as possible. Leave every other sentence and clause unchanged.",
    "clause_removal": "Remove the whole clause that states the answer, keep the rest of that sentence, and join the "
                      "remaining text smoothly. Do not insert new words in its place.",
    "vague_replacement": "Replace the answer with a less specific expression that does not identify it (for example a "
                         "broader category or a vague description), so that the sentence still reads naturally.",
    "component_removal": "The correct answer has several parts. Remove one part of the answer, together with the words "
                         "that would let a reader infer the full answer, and keep the other parts.",
    "multi_fact_removal": "Remove the answer and also the other supporting facts elsewhere in the passage that would let "
                          "a reader work it out (for example related dates, names or numbers), editing more than one "
                          "sentence if needed.",
}
A4_METHODS = {
    "category": "Replace the answer with its broader category (for example, 'a French city' instead of 'Lyon', or "
                "'a European country' instead of 'Portugal').",
    "approximate": "Replace the answer with an approximate expression that does not identify it (for example, 'in the "
                   "late twentieth century' instead of '1987', or 'several thousand' instead of '4,312').",
    "relative": "Replace the answer with a relative expression (for example, 'some years later', 'a nearby town', or "
                "'a larger number').",
    "generic": "Replace the answer with a generic expression (for example, 'a local official', 'a certain date', or "
               "'an award').",
    "distractor_retained": "Remove only the answer and the words that would let a reader infer it, but keep every other "
                           "fact of the same kind in the passage unchanged (other names, dates, places or numbers near "
                           "the removed answer).",
}


def compound(gold: str) -> bool:
    """Frozen rule: the RL-P4R8 strategy classifier's components (``rl_p4r8_analysis._components``), i.e. >= 2 parts
    split on ',', ';' or 'and' that each keep a content word (``rl_p4r4_diversity`` tokens and stop words)."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import rl_p4r4_diversity as DV

    parts = [p for p in re.split(r",|;|\band\b", gold or "") if p.strip()]
    content = [[t for t in DV.toks(p) if t.isalnum() and t not in DV.STOP] for p in parts]
    return sum(bool(c) for c in content) >= 2


def variants(arm: str, gold: str) -> list[tuple[str, str, int]]:
    """[(variant name, user template, n)] for one question; the n add up to K, in candidate-index order."""
    if arm == "A0":
        return [("b00", PARTIAL_EVIDENCE_TEMPLATE, K)]
    if arm == "A1":
        return [("lexical", A1_TEMPLATE, K)]
    if arm == "A3":
        fourth = "component_removal" if compound(gold) else "multi_fact_removal"
        names = ("span_deletion", "clause_removal", "vague_replacement", fourth)
        return [(n, (_allow_vaguer if n == "vague_replacement" else (lambda t: t))(_method(PARTIAL_EVIDENCE_TEMPLATE,
                                                                                            A3_METHODS[n])), 2)
                for n in names]
    if arm == "A4":
        out = [(n, _allow_vaguer(_method(PARTIAL_EVIDENCE_TEMPLATE, A4_METHODS[n])), 1)
               for n in ("category", "approximate", "relative", "generic")]
        return out + [("distractor_retained", _method(PARTIAL_EVIDENCE_TEMPLATE, A4_METHODS["distractor_retained"]), 4)]
    raise ValueError(arm)


def seed_for(stage: str, arm: str, variant: str, prompt_id: str) -> int:
    return int(hashlib.sha256(f"rl_p4r9|{stage}|{arm}|{variant}|{prompt_id}".encode()).hexdigest()[:8], 16)


def requests(stage: str, arm: str, row: dict) -> list[dict]:
    """Generation requests for one question (training-prompt row) in one arm."""
    assert row["operator"] == OPERATOR, row["prompt_id"]
    out, first = [], 0
    for name, tmpl, n in variants(arm, row["gold_answer"]):
        user = tmpl.format(passage=row["passage"], question=row["question"], gold_answer=row["gold_answer"],
                           supporting_sentence=row.get("supporting_sentence", ""))
        out.append({"stage": stage, "arm": arm, "prompt_id": row["prompt_id"], "split": row.get("split"),
                    "operator": OPERATOR, "variant": name, "first_index": first, "n": n,
                    "seed": seed_for(stage, arm, name, row["prompt_id"]),
                    "messages": [{"role": "system", "content": OPERATOR_SYSTEM}, {"role": "user", "content": user}]})
        first += n
    assert first == K
    return out


def requests_sha256(reqs: list[dict]) -> str:
    return hashlib.sha256(json.dumps(reqs, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def templates_sha256() -> str:
    blob = {"A0": PARTIAL_EVIDENCE_TEMPLATE, "A1": A1_TEMPLATE, "A3": A3_METHODS, "A4": A4_METHODS,
            "system": OPERATOR_SYSTEM, "decoding": DECODING, "model": MODEL}
    return hashlib.sha256(json.dumps(blob, sort_keys=True).encode()).hexdigest()
