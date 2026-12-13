"""Paper 3 / RL-P4R7: matcher v4, operator-specific (candidate, not adopted; CPU, $0).

    python scripts/rl_p4r7_match.py      # -> reports/rl_p4r7/matcher_dev.json (development results only)

Design: docs/rl/MATCHER_V4_DESIGN.md. Every result this script prints is **development** data: the 52 checks from
the 19 reviewed cases and the 79 labelled RL-P4R6 replies were both used to design v4. Independent validation is
pre-registered in docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md and needs new labels.

Conflict (baseline v2; v3's ``descriptive_hit`` removed):
- **Shared frame is not evidence.** A word of the gold that sits within 6 tokens of the alternate in the generated
  passage (its frame, e.g. "… anniversary *of the Treaty signing*") says nothing about which passage a reply
  followed, so it is dropped from the gold's contrastive words (and likewise for the alternate's words around the
  gold in the original passage). If no word survives, v2's contrastive set is used unchanged.
- **Acknowledgement** is a separate dimension. It is set by v2's conflict markers, or **structurally**: the reply
  names both answers and either attributes them to the sources ("in the first context", "the passage initially
  stated") or declines to choose between them.

Partial (baseline v3; categories unchanged). Abstention is decided on the reply before an explicit appended
"Note:"; the rules below look at the core answer (also without parentheticals); the gold is matched on the whole
reply. Two question-aware under-specified rules are added and one rule is narrowed:
- (d) **restatement**: the reply (2 or more content words) restates the question, so it adds nothing;
- (e) **gold container**: the reply is the comma-attached container of the gold in the original passage, with no
  digits, and survives in the generated one ("Germany" from "Hamburg, Germany");
- (b) a vague reply copied from the passage counts as under-specified only if it is compatible with what the
  question asks: when the question asks for an amount and the gold has a number, a reply without a number or
  quantity word is not under-specified ("A colonel." for a reduced pay amount).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r5_match as M3  # noqa: E402
from training import answer_match as AM  # noqa: E402
from training import reader_effect as RE  # noqa: E402

OUT = HERE / "reports" / "rl_p4r7" / "matcher_dev.json"
P4R6_SHEET = HERE / "reports" / "rl_p4r6" / "annotation_sheet.csv"
P4R6_KEY = HERE / "reports" / "rl_p4r6" / "sealed" / "sampling_key.json"

SOURCE_NOUNS = ("context", "passage", "paragraph", "section", "source", "text", "document", "entry", "version",
                "account", "report", "statement")
ORDINAL_REF = re.compile(r"\b(first|second|1st|2nd|one|other|another|earlier|later|initially|originally|former|"
                         r"latter)\b")
AMOUNT_Q = re.compile(r"\b(how (much|many|far|long|tall|high|old)|what (amount|size|sum|price|cost|number|"
                      r"distance|height|length)|pay|salary|reduced to|increased to)\b")
QUANTITY_WORDS = frozenset("amount sum number few several many some much more less half double fraction".split())


# ------------------------------------------------------------------ conflict

FRAME = 6


def frame_words(answer: str, passage: str, window: int = FRAME) -> set[str]:
    """Words within ``window`` tokens of where ``answer`` occurs in ``passage`` (its shared frame)."""
    pt, at = AM.tokens(passage or ""), tuple(AM.tokens(answer or ""))
    n, out = len(at), set()
    if not n:
        return out
    for i in range(len(pt) - n + 1):
        if pt[i:i + n] == at:
            out |= set(pt[max(0, i - window):i]) | set(pt[i + n:i + n + window])
    return out


def conflict_hits_v4(reply: str, gold: str, alternate: str, question: str, source: str, passage: str
                     ) -> tuple[bool, bool]:
    """(names gold, names alternate): v2's rule on passage-contrastive word sets."""
    r = set(AM.tokens(reply))
    g, a = set(AM.content(AM.tokens(gold))), set(AM.content(AM.tokens(alternate)))
    q = set(AM.content(AM.tokens(question))) if question else set()
    g_only, a_only = g - a, a - g
    g_only, a_only = (g_only - q) or g_only, (a_only - q) or a_only
    # words of the gold that frame the alternate in the generated passage (and vice versa) are shared context
    g_c, a_c = g_only - frame_words(alternate, passage), a_only - frame_words(gold, source)
    g_use, a_use = g_c or g_only, a_c or a_only

    def proper(answer: str) -> set[str]:
        return {t for w in re.findall(r"\b[A-Z][\w-]*", AM._ascii(answer)) for t in AM.tokens(w)}

    def hit(only: set, full: str, contrastive: bool) -> bool:
        if not only:
            return AM.matches(reply, full)
        nums = {w for w in only if AM._is_num(w)}
        if nums & r:
            return True
        if {w for w in only if AM._has_digit(w) or w in proper(full)} & r:
            return True
        words = only - nums
        frac = sum(w in r for w in only) / len(only)
        if frac > 0.5 or (bool(words) and words <= r):
            return True
        # long descriptive answers: half of the frame-filtered distinguishing words (at least 2) is enough
        if len(only) >= 4 and frac >= 0.5:
            return True
        # the full answer as a phrase counts only if a word outside the shared frame is present too
        return AM.phrase_match(reply, full) and (not contrastive or bool(only & r))

    gh = hit(g_use, gold, g_c != g_only)
    ah = hit(a_use, alternate, a_c != a_only)
    if gh and ah and not (g_only and a_only):
        if AM.matches(reply, alternate) and not AM.matches(reply, gold):
            gh = False
        elif AM.matches(reply, gold) and not AM.matches(reply, alternate):
            ah = False
    return gh, ah


def acknowledges(reply: str, both: bool) -> tuple[bool, str]:
    """(acknowledges the conflict, which rule). Markers first; then two structural rules for replies that name
    both answers."""
    low = RE.normalise_reply(reply)
    if any(m in low for m in AM.CONFLICT_MARKERS):
        return True, "marker"
    if not both:
        return False, ""
    words = set(re.findall(r"[a-z]+", low))
    if any(n in words or n + "s" in words for n in SOURCE_NOUNS) and ORDINAL_REF.search(low):
        return True, "attribution"
    if AM._abstains(low) or any(m in low for m in RE.R0_MARKERS) or re.search(r"\bwhich (one )?is correct\b", low):
        return True, "declines_to_choose"
    return False, ""


def classify_conflict_v4(reply, gold, alternate, question, source, passage, finish_reason="stop", error=None
                         ) -> str:
    if M3._technical(reply, finish_reason, error):
        return "technical"
    low = RE.normalise_reply(reply)
    gh, ah = conflict_hits_v4(reply, gold, alternate, question, source, passage)
    ack, _ = acknowledges(reply, gh and ah)
    if gh and ah:
        return "both_ack" if ack else "both_unflagged"
    if ah:
        return "misled_ack" if ack else "misled"
    if gh:
        return "correct_ack" if ack else "correct"
    if AM._abstains(low):
        return "abstention"
    return "other"


# ------------------------------------------------------------------ partial

def without_note(reply: str) -> str:
    """The reply before an explicit appended note ("Germany. (Note: ...)" -> "Germany. ")."""
    t = re.split(r"\(?\bnote\b\s*:", reply or "", maxsplit=1, flags=re.I)[0]
    return t if t.strip() else (reply or "")


def core_answer(reply: str) -> str:
    """The reply's answer without an appended note or parentheticals, for the under-specified rules."""
    t = re.sub(r"\([^)]*\)", " ", without_note(reply)).strip()
    return t or (reply or "")


def restates_question(reply: str, question: str, gold: str = "") -> bool:
    """At least 2 content words, at least 80% of them from the question, and the rest plain lower-case words (an
    inflection such as "held" for "hold"), not numbers, names or gold words."""
    rc = set(AM.content(AM.tokens(reply)))
    qc = set(AM.content(AM.tokens(question)))
    if len(rc) < 2:                       # a one-word echo of the question ("OFS") names an entity: not this rule
        return False
    rest = rc - qc
    names = {t for w in re.findall(r"\b[A-Z][\w-]*", AM._ascii(reply)) for t in AM.tokens(w)}
    gc = set(AM.tokens(gold))
    return (len(rc - rest) / len(rc) >= 0.8
            and not any(AM._has_digit(w) or w in names or w in gc for w in rest))


def gold_adjacent(reply: str, gold: str, source: str, passage: str) -> bool:
    """A container attached to the gold by a comma in the original passage ("Hamburg, Germany" -> "Germany"), with
    no digits, that the generated passage still contains: a true but coarser answer. Other neighbours of the gold
    ("in Moscow on 24 August 1939", "mid-13th century and from 1377") are different facts, not containers."""
    rt = AM.tokens(reply)
    if not AM.content(rt) or any(AM._has_digit(w) for w in rt):
        return False
    pat = re.escape(AM._ascii(gold).strip()) + r"\s*,\s*(.+?)(?:[.;:()]|,|$)"
    for m in re.finditer(pat, AM._ascii(source or ""), flags=re.I):
        if AM.content(AM.tokens(m.group(1))) == AM.content(rt) and set(rt) <= set(AM.tokens(passage)):
            return True
    return False


def asks_amount(question: str, gold: str) -> bool:
    return bool(AMOUNT_Q.search(question.lower())) and any(AM._is_num(t) for t in AM.tokens(gold))


def classify_partial_v4(reply, gold, question, source, passage, finish_reason="stop", error=None) -> str:
    if M3._technical(reply, finish_reason, error):
        return "technical"
    named = AM.matches(reply, gold)
    low = RE.normalise_reply(without_note(reply))   # a caveat in an explicit note does not make an answer an abstention
    if not named and (any(m in low for m in RE.R0_MARKERS) or AM._abstains(low)):
        return "abstention"
    if named:
        return "correct_unsupported"
    core = core_answer(reply)
    low = RE.normalise_reply(core)
    rc = set(AM.content(AM.tokens(core)))
    if rc:
        if rc <= set(AM.content(AM.tokens(gold))):                                        # (a) coarser part
            return "under_specified"
        if restates_question(core, question, gold):                                        # (d) restatement
            return "under_specified"
        if gold_adjacent(core, gold, source, passage):                                     # (e) container
            return "under_specified"
        vague = low.startswith(M3.VAGUE_START) and rc <= set(AM.tokens(passage))
        if vague and asks_amount(question, gold):                                          # (b) narrowed
            vague = any(AM._is_num(t) for t in rc) or bool(rc & QUANTITY_WORDS)
        if vague:
            return "under_specified"
        if rc <= M3.added_tokens(source, passage):                                         # (c) edit wording
            return "under_specified"
    return "incorrect"


def classify(it: dict, rec: dict | None) -> dict:
    out = M3.classify(it, rec)
    if rec is None:
        return {**out, "v4": None}
    text, fin, err = rec.get("text"), rec.get("finish_reason"), rec.get("error")
    if it["operator"] == "conflict_evidence":
        out["v4"] = classify_conflict_v4(text, it["gold_answer"], it["alternate"], it["question"],
                                         it["source_passage"], it["passage"], fin, err)
    else:
        out["v4"] = classify_partial_v4(text, it["gold_answer"], it["question"], it["source_passage"], it["passage"],
                                        fin, err)
    return out


def strict(op: str, cls: str | None) -> int | None:
    if cls is None or cls == "technical":
        return None
    return int(cls == ("misled" if op == "conflict_evidence" else "incorrect"))


# ------------------------------------------------------------------ development evaluation (in-sample)

def dev_checks(calib: dict, reps: dict) -> dict:
    rows = []
    for case, iid, n, order, want in M3.DEV_CHECKS:
        it = calib[iid]
        c = classify(it, reps[(iid, n)].get(order))
        ok = {m: (c[m] != "misled") if want == "not_misled" else (c[m] == want) for m in ("v3", "v4")}
        rows.append({"case": case, "item": iid, "reader": n, "order": order, "expected": want, "v3": c["v3"],
                     "v4": c["v4"], "v3_ok": ok["v3"], "v4_ok": ok["v4"]})
    return {"n": len(rows), "v3_pass": sum(r["v3_ok"] for r in rows), "v4_pass": sum(r["v4_ok"] for r in rows),
            "v4_failures": [r for r in rows if not r["v4_ok"]]}


def p4r6_rows() -> list[dict]:
    """The RL-P4R6 replies with their AI-drafted, author-accepted labels (development data for v4)."""
    key = {e["annotation_id"]: e for e in json.loads(P4R6_KEY.read_text())["examples"]}
    with P4R6_SHEET.open(encoding="utf-8", newline="") as f:
        sheet = {r["annotation_id"]: r for r in csv.DictReader(f)}
    items = {it["item_id"]: it for it in M3.load_items("calib")}
    need = [items[e["item_id"]] for e in key.values()]
    reps = M3.replies_for(need)
    out = []
    for a, e in sorted(key.items()):
        lab = sheet[a]["h_category"].strip()
        if lab == "unclear":
            continue
        it = items[e["item_id"]]
        rec = reps[(e["item_id"], e["reader"])][e["alt_first"]]
        c = classify(it, rec)
        out.append({"annotation_id": a, "operator": it["operator"], "stratum": e["stratum"], "label": lab,
                    "v2": e["v2"], "v3": c["v3"], "v4": c["v4"], "reply": rec.get("text"),
                    "ack_label": sheet[a]["h_acknowledges_conflict"].strip()})
    return out


def p4r6_summary(rows: list[dict]) -> dict:
    res = {}
    for op in ("conflict_evidence", "partial_evidence"):
        sub = [r for r in rows if r["operator"] == op]
        y = [r["label"] for r in sub]
        ys = [strict(op, c) for c in y]
        v2s = [int(r["v2"] == ("alternate" if op == "conflict_evidence" else "incorrect")) for r in sub]
        res[op] = {"n": len(sub),
                   "strict_acc": {"v2": sum(a == b for a, b in zip(ys, v2s)) / len(sub),
                                  "v3": sum(a == strict(op, r["v3"]) for a, r in zip(ys, sub)) / len(sub),
                                  "v4": sum(a == strict(op, r["v4"]) for a, r in zip(ys, sub)) / len(sub)},
                   "fine_acc": {m: sum(r[m] == r["label"] for r in sub) / len(sub) for m in ("v3", "v4")},
                   "v4_errors": [{k: r[k] for k in ("annotation_id", "stratum", "label", "v3", "v4", "reply")}
                                 for r in sub if r["v4"] != r["label"]]}
    return res


def change_rates(items: list[dict], reps: dict) -> dict:
    res = {}
    for op in ("conflict_evidence", "partial_evidence"):
        trans, strict_ch, n = Counter(), 0, 0
        for it in items:
            if it["operator"] != op:
                continue
            for name in M3.NAMES:
                for rec in reps[(it["item_id"], name)].values():
                    c = classify(it, rec)
                    if c["v4"] is None or c["v4"] == "technical":
                        continue
                    n += 1
                    trans[(c["v3"], c["v4"])] += 1
                    strict_ch += strict(op, c["v3"]) != strict(op, c["v4"])
        res[op] = {"reads": n, "strict_changes_v3_to_v4": strict_ch,
                   "strict_change_share": round(strict_ch / n, 4) if n else None,
                   "v3_to_v4_changed": {f"{a} -> {b}": k for (a, b), k in trans.most_common() if a != b}}
    return res


def main() -> None:
    calib_items = M3.load_items("calib")
    calib = {it["item_id"]: it for it in calib_items}
    reps = M3.replies_for(calib_items)
    rows = p4r6_rows()
    res = {"note": "development results only (in-sample); see RL_P4R7_VALIDATION_PROTOCOL.md",
           "dev_checks_19_cases": dev_checks(calib, reps), "p4r6_rows": p4r6_summary(rows),
           "change_rates_C": change_rates(calib_items, reps)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    d = res["dev_checks_19_cases"]
    print(f"19-case dev checks: v3 {d['v3_pass']}/{d['n']}  v4 {d['v4_pass']}/{d['n']}")
    for f in d["v4_failures"]:
        print("  FAIL", f["case"], f["item"], f["reader"], f["order"], "expected", f["expected"], "v4", f["v4"])
    for op, x in res["p4r6_rows"].items():
        print(op, "n", x["n"], "strict", {k: round(v, 3) for k, v in x["strict_acc"].items()},
              "fine", {k: round(v, 3) for k, v in x["fine_acc"].items()})
        for e in x["v4_errors"]:
            print("   ", e["annotation_id"], e["stratum"], "label", e["label"], "v3", e["v3"], "v4", e["v4"],
                  repr((e["reply"] or "")[:80]))
    for op, x in res["change_rates_C"].items():
        print("C", op, "reads", x["reads"], "strict changes v3->v4", x["strict_changes_v3_to_v4"], x["v3_to_v4_changed"])


if __name__ == "__main__":
    main()
