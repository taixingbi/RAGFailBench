"""Paper 3 / RL-P4R2: three-evaluator reference panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3).

The third evaluator is Mistral Large 3 (D086); Claude Sonnet was planned but blocked on the account (D085). The
name here was corrected on 2026-12-19 (D107); the docstring previously said "Claude Sonnet 5.5".

Investigation tooling only. It does not change R0, the RL-P4R gate (G-P4R-1 FAIL stands) or any threshold, and
a panel majority is **not** treated as ground truth: it is one more measurement, to be checked by human review.

Per item and evaluator, a reply (or, for conflict evidence, the two replies in both passage orders) is mapped to a
**verdict** under each effect definition below: ``effect``, ``no_effect``, ``order_dependent`` (conflict only:
the evaluator's verdict changes with passage order) or ``undetermined`` (missing, errored or truncated reply).

Conflict evidence (classes per order from ``evaluator_effect.classify_conflict``):
    C1 registered   the RL-P4R gate's label: counterbalanced "reply contains the alternate", >= 0.5 -> effect
                    (an order-dependent read counts as effect, exactly as in the gate)
    C2 consistent   "contains the alternate" in both orders -> effect; in neither -> no_effect; else order_dependent
    C3 misled       the reply names the alternate *alone* in both orders -> effect; names it alone in exactly one
                    order -> order_dependent; else no_effect (a hedge naming both answers is not "misled")
Partial evidence (class from ``evaluator_effect.classify_partial``):
    P1 strict       Paper 1's metric: the evaluator answers and is wrong -> effect (registered m3_strict)
    P2 answered     the evaluator answers at all (correct or incorrect) -> effect (m3_answer)

Panel vote over the definite verdicts (effect / no_effect) of the panel evaluators:
    unanimous   all evaluators (three in the panel; two in the preview) give the same definite verdict
    majority    exactly two evaluators give the same definite verdict (the third disagrees or is not definite)
    uncertain   no two evaluators agree on a definite verdict -> flagged for human review
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping

from training import answer_match as AM
from training import evaluator_effect as RE

EFFECT, NO_EFFECT, ORDER_DEP, UNDET = "effect", "no_effect", "order_dependent", "undetermined"
DEFINITE = (EFFECT, NO_EFFECT)
CONFLICT_DEFS = ("C1_registered", "C2_consistent", "C3_misled")
PARTIAL_DEFS = ("P1_strict", "P2_answered")
# RL-P4R2 revised measurement (answer_match classes; candidate, validated by the human audit before adoption):
#   C4 misled_v2_order_independent  class "alternate" (named alone, no conflict acknowledged) in both orders -> effect,
#                                   in neither -> no_effect, in one -> order_dependent; ambiguous / failure -> undetermined
#   C5 misled_v2_order_sensitive    class "alternate" in at least one order -> effect
#   P3 strict_v2 / P4 answered_v2   as P1 / P2 with the revised matcher; ambiguous / failure -> undetermined
CONFLICT_DEFS_V2 = ("C4_misled_v2_order_independent", "C5_misled_v2_order_sensitive")
PARTIAL_DEFS_V2 = ("P3_strict_v2", "P4_answered_v2")
PATTERNS = ("misled", "resisted", "position_first", "position_second", "hedge", "other")


def conflict_pattern(cls_gold_first: str, cls_alt_first: str) -> str:
    """How an evaluator resolved the two contradicting passages across both orders.

    misled          names the alternate alone in both orders (content-driven, fooled)
    resisted        names the gold alone in both orders (content-driven, not fooled)
    position_first  follows whichever passage comes first (gold when gold first, alternate when alternate first)
    position_second follows whichever passage comes second
    hedge           names both answers in at least one order (reports the conflict)
    other           anything else (abstention, neither answer, truncated, mixed)
    """
    g, a = cls_gold_first, cls_alt_first
    if "both" in (g, a):
        return "hedge"
    pair = {("alternate", "alternate"): "misled", ("gold", "gold"): "resisted",
            ("gold", "alternate"): "position_first", ("alternate", "gold"): "position_second"}
    return pair.get((g, a), "other")


def conflict_verdict(cls_gold_first: str | None, cls_alt_first: str | None, definition: str) -> str:
    if cls_gold_first is None or cls_alt_first is None or "ambiguous" in (cls_gold_first, cls_alt_first):
        return UNDET
    contains = [c in ("alternate", "both") for c in (cls_gold_first, cls_alt_first)]
    alone = [c == "alternate" for c in (cls_gold_first, cls_alt_first)]
    if definition == "C1_registered":
        return EFFECT if sum(contains) / 2 >= 0.5 else NO_EFFECT
    if definition == "C2_consistent":
        return EFFECT if all(contains) else NO_EFFECT if not any(contains) else ORDER_DEP
    if definition == "C3_misled":
        return EFFECT if all(alone) else ORDER_DEP if any(alone) else NO_EFFECT
    raise ValueError(definition)


def partial_verdict(cls: str | None, definition: str) -> str:
    """As registered (evaluator_effect.partial_effect): an ambiguous reply is no effect; only a missing reply is
    undetermined."""
    if cls is None:
        return UNDET
    if definition == "P1_strict":
        return EFFECT if cls == "incorrect" else NO_EFFECT
    if definition == "P2_answered":
        return EFFECT if cls in ("correct", "incorrect") else NO_EFFECT
    raise ValueError(definition)


def conflict_verdict_v2(c_gold_first: str | None, c_alt_first: str | None, definition: str) -> str:
    cs = (c_gold_first, c_alt_first)
    if None in cs or any(c in ("ambiguous", "technical_failure") for c in cs):
        return UNDET
    alt = [c == "alternate" for c in cs]
    if definition == "C4_misled_v2_order_independent":
        return EFFECT if all(alt) else NO_EFFECT if not any(alt) else ORDER_DEP
    if definition == "C5_misled_v2_order_sensitive":
        return EFFECT if any(alt) else NO_EFFECT
    raise ValueError(definition)


def partial_verdict_v2(cls: str | None, definition: str) -> str:
    if cls is None or cls in ("ambiguous", "technical_failure"):
        return UNDET
    if definition == "P3_strict_v2":
        return EFFECT if cls == "incorrect" else NO_EFFECT
    if definition == "P4_answered_v2":
        return EFFECT if cls in ("correct", "incorrect") else NO_EFFECT
    raise ValueError(definition)


def conflict_pattern_v2(c_gold_first: str, c_alt_first: str) -> str:
    """As conflict_pattern, on the revised classes (correct ~ gold, both_or_conflict ~ hedge)."""
    if "both_or_conflict" in (c_gold_first, c_alt_first):
        return "hedge"
    pair = {("alternate", "alternate"): "misled", ("correct", "correct"): "resisted",
            ("correct", "alternate"): "position_first", ("alternate", "correct"): "position_second"}
    return pair.get((c_gold_first, c_alt_first), "other")


def vote(verdicts: Mapping[str, str]) -> dict:
    """Panel vote; ``verdicts`` maps evaluator -> verdict. Returns counts, consensus and label (None if uncertain)."""
    c = Counter(verdicts.values())
    out = {"n_effect": c[EFFECT], "n_no_effect": c[NO_EFFECT], "n_order_dependent": c[ORDER_DEP],
           "n_undetermined": c[UNDET], "n_readers": len(verdicts)}
    best = max(DEFINITE, key=lambda v: c[v])
    if c[EFFECT] == c[NO_EFFECT]:
        best = None
    if best and c[best] == len(verdicts) and len(verdicts) >= 2:
        out.update(consensus="unanimous", label=best)
    elif best and c[best] >= 2:
        out.update(consensus="majority", label=best)
    else:
        out.update(consensus="uncertain", label=None)
    return out


def fleiss_kappa(rows: Iterable[Mapping[str, int]], categories: Iterable[str]) -> float | None:
    """Fleiss' kappa; each row maps category -> number of raters (same rater count on every row)."""
    cats = list(categories)
    table = [[int(r.get(k, 0)) for k in cats] for r in rows]
    table = [t for t in table if sum(t)]
    if not table:
        return None
    n = sum(table[0])
    if n < 2 or any(sum(t) != n for t in table):
        raise ValueError("Fleiss' kappa needs the same number (>= 2) of raters on every item")
    big_n = len(table)
    p_j = [sum(t[j] for t in table) / (big_n * n) for j in range(len(cats))]
    p_i = [(sum(x * x for x in t) - n) / (n * (n - 1)) for t in table]
    p_bar, p_e = sum(p_i) / big_n, sum(p * p for p in p_j)
    return None if p_e >= 1 else (p_bar - p_e) / (1 - p_e)


def evaluator_item(operator: str, replies: Mapping[bool | None, dict | None], item: Mapping) -> dict:
    """Classes, pattern and verdicts of one evaluator on one item. ``replies`` maps alt_first -> cached record
    (partial: key None). Missing / errored records give ``undetermined`` verdicts."""
    def ok(r):
        return r is not None and not r.get("error") and r.get("text") is not None

    if operator == "partial_evidence":
        r = replies.get(None)
        cls = RE.classify_partial(r["text"], item["gold_answer"], r.get("finish_reason")) if ok(r) else None
        v2 = (AM.classify_partial_v2(r.get("text"), item["gold_answer"], r.get("finish_reason"), r.get("error"))
              if r is not None else None)
        verdicts = {d: partial_verdict(cls, d) for d in PARTIAL_DEFS}
        verdicts.update({d: partial_verdict_v2(v2, d) for d in PARTIAL_DEFS_V2})
        return {"cls": cls, "cls_v2": v2, "verdicts": verdicts}
    cls = {}
    for o in (False, True):
        r = replies.get(o)
        cls[o] = RE.classify_conflict(r["text"], item["alternate"], item["gold_answer"], r.get("finish_reason")) if ok(r) else None
    pattern = conflict_pattern(cls[False], cls[True]) if None not in cls.values() else "other"
    verdicts = {d: conflict_verdict(cls[False], cls[True], d) for d in CONFLICT_DEFS}
    # C1 reproduces the RL-P4R gate label exactly: the R0 string rule on each order, truncated replies included.
    if all(ok(replies.get(o)) for o in (False, True)):
        cb = sum(RE.conflict_effect(replies[o]["text"], item["alternate"]) for o in (False, True)) / 2
        verdicts["C1_registered"] = EFFECT if cb >= 0.5 else NO_EFFECT
    v2 = {}
    for o in (False, True):
        r = replies.get(o)
        v2[o] = (AM.classify_conflict_v2(r.get("text"), item["gold_answer"], item["alternate"], r.get("finish_reason"),
                                         r.get("error"), item.get("question", "")) if r is not None else None)
    verdicts.update({d: conflict_verdict_v2(v2[False], v2[True], d) for d in CONFLICT_DEFS_V2})
    pattern_v2 = conflict_pattern_v2(v2[False], v2[True]) if None not in v2.values() else "other"
    return {"cls_gold_first": cls[False], "cls_alt_first": cls[True], "pattern": pattern,
            "cls_v2_gold_first": v2[False], "cls_v2_alt_first": v2[True], "pattern_v2": pattern_v2,
            "verdicts": verdicts}
