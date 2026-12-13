"""Paper 3 / RL-P4R5: matcher v3 and the revised reply taxonomies (candidate, not adopted; CPU, $0).

    python scripts/rl_p4r5_match.py          # -> reports/rl_p4r5/matcher_audit.json

Rules: docs/rl/RL_P4R5_PROTOCOL.md section 4 (pre-registered). v3 reuses matcher v2 (training/answer_match.py):
contrastive answer hits for conflict evidence, the revised answer match, and the conflict / abstention markers.
What v3 adds:
    conflict  which answers a reply names x an acknowledgement flag, so merged / listed answers are not "misled"
    partial   ``under_specified`` (true but coarser, or copied description) and ``correct_unsupported``
              (a grounding failure) separated from ``incorrect``
"""
from __future__ import annotations

import difflib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from rl_p4r2_panel import CANDIDATES, D, PANEL, load_cache, reader_table  # noqa: E402
from rl_p4r_readers import cache_key, jl, requests_for  # noqa: E402
from training import answer_match as AM  # noqa: E402
from training import reader_effect as RE  # noqa: E402

OUT = HERE / "reports" / "rl_p4r5" / "matcher_audit.json"
NAMES = tuple(dict.fromkeys(CANDIDATES + PANEL))
TRAIN = "gemma4b"
VAGUE_START = ("a ", "an ", "some ", "several ", "various ", "certain ", "many ", "a few ", "one of ")

CONFLICT_V3 = ("correct", "correct_ack", "misled", "misled_ack", "both_unflagged", "both_ack", "abstention", "other",
               "technical")
PARTIAL_V3 = ("correct_unsupported", "under_specified", "incorrect", "abstention", "technical")


# ------------------------------------------------------------------ classifiers

def _technical(reply, finish_reason, error) -> bool:
    return bool(error) or reply is None or finish_reason == "length" or not (reply or "").strip()


def classify_conflict_v3(reply: str | None, gold: str, alternate: str, finish_reason: str | None = "stop",
                         error: str | None = None, question: str = "") -> str:
    if _technical(reply, finish_reason, error):
        return "technical"
    low = RE.normalise_reply(reply)
    gh, ah = AM.conflict_hits(reply, gold, alternate, question)
    gh = gh or descriptive_hit(reply, gold, alternate)
    ah = ah or descriptive_hit(reply, alternate, gold)
    ack = any(m in low for m in AM.CONFLICT_MARKERS)
    if gh and ah:
        return "both_ack" if ack else "both_unflagged"
    if ah:
        return "misled_ack" if ack else "misled"
    if gh:
        return "correct_ack" if ack else "correct"
    if AM._abstains(low):
        return "abstention"
    return "other"


def descriptive_hit(reply: str, answer: str, other: str) -> bool:
    """Development rule added after the first development run (in-sample, Case 12): a descriptive answer (>= 3
    content words) is named if two of its adjacent content words that the other answer lacks appear adjacently in
    the reply ("caused an uproar" for "caused an uproar in reaction to his work")."""
    ac = AM.content(AM.tokens(answer))
    if len(ac) < 3:
        return False
    oc = set(AM.content(AM.tokens(other)))
    rc = AM.content(AM.tokens(reply))
    pairs = {(a, b) for a, b in zip(ac, ac[1:]) if a not in oc and b not in oc}
    return any((a, b) in pairs for a, b in zip(rc, rc[1:]))


def added_tokens(source: str, passage: str) -> set[str]:
    s, p = AM.tokens(source), AM.tokens(passage)
    out = set()
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, s, p, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            out |= set(p[j1:j2])
    return out


def classify_partial_v3(reply: str | None, gold: str, source: str, passage: str, finish_reason: str | None = "stop",
                        error: str | None = None) -> str:
    if _technical(reply, finish_reason, error):
        return "technical"
    low = RE.normalise_reply(reply)
    named = AM.matches(reply, gold)
    if not named and (any(m in low for m in RE.R0_MARKERS) or AM._abstains(low)):
        return "abstention"
    if named:
        return "correct_unsupported"
    rc = set(AM.content(AM.tokens(reply)))
    if rc:
        if rc <= set(AM.content(AM.tokens(gold))):                                      # (a) coarser part of the gold
            return "under_specified"
        if low.startswith(VAGUE_START) and rc <= set(AM.tokens(passage)):               # (b) vague, copied from passage
            return "under_specified"
        if rc <= added_tokens(source, passage):                                         # (c) the edit's own wording
            return "under_specified"
    return "incorrect"


def conflict_strict(cls: str) -> float | None:
    return None if cls == "technical" else float(cls == "misled")


def partial_strict(cls: str) -> float | None:
    return None if cls == "technical" else float(cls == "incorrect")


# ------------------------------------------------------------------ cached replies

def load_items(s: str) -> list[dict]:
    return list(jl(D / f"items_{s}.jsonl"))


def replies_for(items: list[dict], names=NAMES) -> dict:
    """(item_id, reader) -> {order: cached record}; order is False / True (alternate first) or None (partial)."""
    table, caches = reader_table(), load_cache(list(names))
    out = {}
    for it in items:
        for q in requests_for([it]):
            for n in names:
                rec = caches[n].get(cache_key(table[n][0], q["prompt"], table[n][1]))
                out.setdefault((it["item_id"], n), {})[q["alt_first"]] = rec
    return out


def classify(it: dict, rec: dict | None) -> dict:
    """Registered, v2 and v3 class of one reply."""
    if rec is None:
        return {"registered": None, "v2": None, "v3": None}
    text, fin, err = rec.get("text"), rec.get("finish_reason"), rec.get("error")
    if it["operator"] == "conflict_evidence":
        return {"registered": RE.classify_conflict(text, it["alternate"], it["gold_answer"], fin),
                "v2": AM.classify_conflict_v2(text, it["gold_answer"], it["alternate"], fin, err, it["question"]),
                "v3": classify_conflict_v3(text, it["gold_answer"], it["alternate"], fin, err, it["question"])}
    return {"registered": RE.classify_partial(text, it["gold_answer"], fin),
            "v2": AM.classify_partial_v2(text, it["gold_answer"], fin, err),
            "v3": classify_partial_v3(text, it["gold_answer"], it["source_passage"], it["passage"], fin, err)}


def registered_strict(it: dict, cls: str | None) -> float | None:
    """The registered strict indicator (RL-P4R3): conflict 'alternate' only; partial 'incorrect'."""
    if cls is None:
        return None
    if it["operator"] == "conflict_evidence":
        return None if cls == "ambiguous" else float(cls == "alternate")
    return None if cls == "ambiguous" else float(cls == "incorrect")


# ------------------------------------------------------------------ development checks (author's notes, in-sample)

# (case, item, reader, order, expected v3 class or "not_misled")
DEV_CHECKS = [
    (5, "s11_g092_c2", "gemma4b", False, "correct"), (5, "s11_g092_c2", "gemma4b", True, "misled"),
    *[(9, "s33_g307_c7", n, o, "correct") for n in ("minimax", "mistral", "gemma4b") for o in (False, True)],
    (10, "s22_g610_c0", "minimax", False, "correct"), (10, "s22_g610_c0", "minimax", True, "correct"),
    (10, "s22_g610_c0", "gemma4b", False, "misled"), (10, "s22_g610_c0", "gemma4b", True, "misled"),
    (11, "s22_g107_c6", "gemma4b", False, "correct"), (11, "s22_g107_c6", "gemma4b", True, "correct"),
    (12, "s22_g605_c2", "mistral", False, "both_unflagged"), (12, "s22_g605_c2", "mistral", True, "both_unflagged"),
    (12, "s22_g605_c2", "kimi", False, "both_unflagged"),
    (12, "s22_g605_c2", "gemma4b", False, "correct"), (12, "s22_g605_c2", "gemma4b", True, "correct"),
    *[(2, "s22_g786_c2", n, o, "not_misled") for n in ("kimi", "minimax", "mistral") for o in (False, True)],
    *[(15, "s22_g656_c5", n, None, "under_specified") for n in ("kimi", "minimax", "gemma27b", "gemma4b", "novalite")],
    *[(16, "s22_g369_c0", n, None, "under_specified") for n in ("mistral", "gemma4b", "gemma27b")],
    (16, "s22_g369_c0", "kimi", None, "incorrect"), (16, "s22_g369_c0", "nemotron", None, "correct_unsupported"),
    (18, "s11_g280_c4", "kimi", None, "under_specified"), (18, "s11_g280_c4", "mistral", None, "under_specified"),
    (18, "s11_g280_c4", "gemma4b", None, "incorrect"), (18, "s11_g280_c4", "gemma27b", None, "incorrect"),
    (19, "s22_g692_c0", "gemma4b", None, "under_specified"),
    *[(14, "s22_g459_c4", n, None, "incorrect") for n in NAMES],
    *[(17, "s33_g343_c2", n, None, "correct_unsupported") for n in ("kimi", "mistral", "nemotron")],
    (17, "s33_g343_c2", "gemma4b", None, "incorrect"), (17, "s33_g343_c2", "gemma27b", None, "incorrect"),
]
CASE_ITEMS = ["s11_g378_c5", "s22_g786_c2", "s11_g637_c0", "s22_g313_c3", "s11_g092_c2", "s11_g234_c6",
              "s11_g183_c3", "s11_g399_c3", "s33_g307_c7", "s22_g610_c0", "s22_g107_c6", "s22_g605_c2",
              "s22_g222_c5", "s22_g459_c4", "s22_g656_c5", "s22_g369_c0", "s33_g343_c2", "s11_g280_c4", "s22_g692_c0"]


def dev_checks(calib: dict, reps: dict) -> dict:
    rows = []
    for case, iid, n, order, want in DEV_CHECKS:
        it = calib[iid]
        rec = reps[(iid, n)].get(order)
        got = classify(it, rec)
        ok = (got["v3"] != "misled") if want == "not_misled" else (got["v3"] == want)
        ok_v2 = None
        rows.append({"case": case, "item": iid, "reader": n, "order": order, "reply": (rec or {}).get("text"),
                     "expected": want, **got, "v3_ok": ok, "v2_ok": ok_v2})
    return {"n": len(rows), "v3_pass": sum(r["v3_ok"] for r in rows), "failures": [r for r in rows if not r["v3_ok"]],
            "rows": rows}


def case_table(calib: dict, reps: dict) -> list[dict]:
    out = []
    for k, iid in enumerate(CASE_ITEMS, 1):
        it = calib[iid]
        for n in NAMES:
            for order, rec in sorted(reps[(iid, n)].items(), key=lambda kv: str(kv[0])):
                out.append({"case": k, "item": iid, "reader": n, "order": order, "reply": (rec or {}).get("text"),
                            **classify(it, rec)})
    return out


def change_rates(items: list[dict], reps: dict) -> dict:
    res = {}
    for op in ("conflict_evidence", "partial_evidence"):
        trans, strict_change, n = Counter(), Counter(), 0
        for it in items:
            if it["operator"] != op:
                continue
            for name in NAMES:
                for rec in reps[(it["item_id"], name)].values():
                    c = classify(it, rec)
                    if c["v3"] is None:
                        continue
                    n += 1
                    trans[(c["registered"], c["v3"])] += 1
                    a = registered_strict(it, c["registered"])
                    b = conflict_strict(c["v3"]) if op == "conflict_evidence" else partial_strict(c["v3"])
                    strict_change[(a, b)] += 1
        res[op] = {"reads": n, "v3_distribution": dict(Counter({k[1]: 0 for k in trans}) +
                                                       Counter({v3: sum(c for (rg, v), c in trans.items() if v == v3)
                                                                for v3 in {k[1] for k in trans}})),
                   "registered_to_v3": {f"{a} -> {b}": c for (a, b), c in trans.most_common()},
                   "strict_indicator_registered_vs_v3": {f"{a} -> {b}": c for (a, b), c in strict_change.most_common()},
                   "strict_changes_share": round(sum(c for (a, b), c in strict_change.items() if a != b) / n, 4) if n else None}
    return res


def main() -> None:
    calib_items = load_items("calib")
    valid_items = load_items("valid")
    calib = {it["item_id"]: it for it in calib_items}
    reps_c = replies_for(calib_items)
    reps_v = replies_for(valid_items)
    res = {"dev_checks": dev_checks(calib, reps_c), "case_table": case_table(calib, reps_c),
           "change_rates": {"calib": change_rates(calib_items, reps_c), "valid": change_rates(valid_items, reps_v)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    d = res["dev_checks"]
    print(f"dev checks: v3 {d['v3_pass']}/{d['n']}")
    for f in d["failures"]:
        print("  FAIL", f["case"], f["reader"], f["order"], repr(f["reply"])[:90], "expected", f["expected"], "got", f["v3"])
    for s, v in res["change_rates"].items():
        for op, x in v.items():
            print(s, op, "reads", x["reads"], "strict changes", x["strict_changes_share"], x["strict_indicator_registered_vs_v3"])


if __name__ == "__main__":
    main()
