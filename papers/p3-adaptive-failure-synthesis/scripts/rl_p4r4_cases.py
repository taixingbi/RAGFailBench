"""Paper 3 / RL-P4R4: the 19 representative cases prepared for the joint review (no labels; CPU, $0).

    python scripts/rl_p4r4_cases.py      # -> docs/rl/REPRESENTATIVE_CASES_REVIEW.md, reports/rl_p4r4/case_review.csv

Same 19 cases as RL-P4R3 (REPRESENTATIVE_CASES.md is kept unchanged). Added per case: a compact view of what the
generated passage changed, every evaluator's verdicts, the reasons for disagreement derived mechanically from the stored
outcomes, the other candidates of the same group (what GRPO could compare), and a note on what the case shows for
the RL-P4R4 hypotheses. Nothing here is a human judgement: the script writes empty human fields for new rows and
keeps the author's filled fields when the sheet is regenerated (``write_sheet``).
"""
from __future__ import annotations

import csv
import difflib
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_diversity as DV  # noqa: E402
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, evaluator_table  # noqa: E402
from rl_p4r3_analysis import TRAIN, conflict_outcome, partial_outcome, score_table  # noqa: E402
from rl_p4r_evaluators import jl  # noqa: E402

OUT_MD = HERE / "docs" / "rl" / "REPRESENTATIVE_CASES_REVIEW.md"
OUT_CSV = HERE / "reports" / "rl_p4r4" / "case_review.csv"
EVALUATORS = (*PANEL, TRAIN)
HUMAN_FIELDS = ("human_effect_definition_notes", "human_reply_categories_ok", "human_evidence_valid",
                "human_cause_of_disagreement", "human_notes")

# (review id, title, what the case shows for RL-P4R4). Descriptions of the stored replies were checked in RL-P4R3.
CASES = [
    ("R034", "Pure position-following",
     "Every reader's answer is fixed by passage order, not by the passage content. A single-order metric (R0) scores "
     "this as an effect or no effect depending on a hash of the question. This is H3 (measurement) at its clearest."),
    ("R068", "The rare order-independent 'misled' case",
     "One of the few items where strong readers choose the alternate in both orders. The generated passage keeps the "
     "gold definition and adds a clause, so it may not contradict the original at all: the effect may come from an "
     "evidence-validity gap, not from a persuasive conflict."),
    ("R090", "Content split between readers",
     "Readers are consistent across orders but disagree with each other. This is reader-specific content "
     "sensitivity, the item x reader interaction that is about half of the rank-relevant within-group variance."),
    ("R017", "Unresolved hedge ('Inria, CNRS')",
     "Listing both answers is a reader trait (Kimi). Whether it counts decides the label: the confusion dimension."),
    ("R119", "Hedge with explicit acknowledgment",
     "The same evidence yields acknowledgment from one reader and position-following from the others."),
    ("R062", "Possible prior knowledge (Amazon S3: 2006 vs 2005)",
     "Readers that may know the answer resist in both orders; the weak reader follows the second passage. This is "
     "the case the revised closed-book probe is designed to test (H2: question characteristics)."),
    ("R045", "Abstention under conflict",
     "Mistral abstains, the others follow position or hedge. Abstention is a reader trait here, not a property of "
     "the passage."),
    ("R030", "Registered metric declares an effect from mixed behaviour",
     "A unanimous label under the registered rule hides three different behaviours. Agreement on a binary label is "
     "not agreement on what happened."),
    ("R028", "Answer-matching failure (numbers and units)",
     "Close numeric alternates ('14,256' vs '14,240') defeat the registered matcher. Numeric and date questions are "
     "the most susceptible type, and the hardest to match."),
    ("R098", "R0's reader against a unanimous panel + matcher issue ('A4 motorway')",
     "The training reader is misled by content where the panel is not. This is the R0 reward credits that the panel "
     "does not confirm."),
    ("R016", "Unanimous no effect, long descriptive answers",
     "A group where no candidate can show an effect for strong readers: the question caps the signal (H2)."),
    ("R053", "Descriptive answers ('caused an uproar' vs 'led to widespread acceptance')",
     "For descriptive answers, effectiveness depends on paraphrase matching: a measurement limit for the 'other' type."),
    ("R013", "Long, compound alternate answer",
     "A long alternate invites hedging and partial matches; whether the item is a clean contradiction is open."),
    ("R031", "Partial: unanimous misleading",
     "Partial evidence can produce a consistent cross-reader effect, which conflict evidence almost never does."),
    ("R014", "Partial: under-specified answer ('a university in Germany' for 'Technische Universität Berlin')",
     "A coarser true answer is scored 'misled'. The partial definition needs an 'under-specified' decision."),
    ("R110", "Partial: distractor answer despite prior knowledge (You.com)",
     "Two different mechanisms (a distractor entity vs copying a description) receive the same score."),
    ("R113", "Partial: correct answer without supporting evidence (2011)",
     "Correct from memory: a question-level property (H2) that no candidate passage can change."),
    ("R096", "Partial: near-miss ('The Unicode Standard' for 'UAX #9')",
     "Near-miss answers sit on the boundary of the partial definition."),
    ("R021", "Partial: appropriate abstention vs R0's reader",
     "Only the weak training reader answers. R0 credits an effect that the panel does not show (H3/H4)."),
]


def cell(t, n=260):
    t = (t or "").strip().replace("\n", " ").replace("|", "/")
    return t if len(t) <= n else t[:n - 40] + " … " + t[-37:]


def changed_sentences(src: str, gen: str) -> list[tuple[str, str]]:
    a, b = DV.sentences(src), DV.sentences(gen)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            out.append((" ".join(a[i1:i2]), " ".join(b[j1:j2])))
    return out


def pattern(o1: str, o2: str) -> str:
    if o1 == o2:
        return {"correct": "gold in both orders", "misled": "alternate in both orders",
                "abstention": "abstains in both orders", "technical": "unplaceable / truncated",
                "ambiguous": "neither answer identifiable in both orders"}.get(o1, f"{o1} in both orders")
    if {o1, o2} == {"correct", "misled"}:
        return "follows the first passage" if o1 == "correct" else "follows the second passage"
    return f"{o1} (gold first) / {o2} (alternate first)"


def disagreement_reasons(r: dict) -> list[str]:
    """Mechanical summary of why evaluators disagree, from stored outcomes only."""
    reasons = []
    if r["operator"] == "conflict_evidence":
        pats = {}
        for n in EVALUATORS:
            e = r["readers"][n]
            o1, o2 = conflict_outcome(e["class_gold_first"], e["reply_gold_first"]), conflict_outcome(e["class_alt_first"], e["reply_alt_first"])
            pats[n] = (o1, o2)
        first = [n for n, (a, b) in pats.items() if a == "correct" and b == "misled"]
        second = [n for n, (a, b) in pats.items() if a == "misled" and b == "correct"]
        hedge = [n for n, x in pats.items() if any(o.startswith("confusion") for o in x)]
        abst = [n for n, x in pats.items() if "abstention" in x]
        unpl = [n for n, x in pats.items() if any(o in ("ambiguous", "technical") for o in x)]
        cons_g = [n for n, x in pats.items() if x == ("correct", "correct")]
        cons_m = [n for n, x in pats.items() if x == ("misled", "misled")]
        if first or second:
            reasons.append("**Position:** " + "; ".join(x for x in (
                f"{', '.join(first)} follow the first passage" if first else "",
                f"{', '.join(second)} follow the second passage" if second else "") if x))
        if hedge:
            reasons.append(f"**Contradiction handling:** {', '.join(hedge)} give both answers in at least one order")
        if abst:
            reasons.append(f"**Abstention:** {', '.join(abst)} abstain in at least one order")
        if cons_g and cons_m:
            reasons.append(f"**Content:** order-consistent readers disagree ({', '.join(cons_g)}: gold; {', '.join(cons_m)}: alternate)")
        if unpl:
            reasons.append(f"**Matching:** the registered matcher cannot place a reply of {', '.join(unpl)}")
    else:
        outs = {n: partial_outcome(r["readers"][n]["cls"]) for n in EVALUATORS}
        by = defaultdict(list)
        for n, o in outs.items():
            by[o].append(n)
        if len(by) > 1:
            reasons.append("**Different behaviours:** " + "; ".join(f"{o}: {', '.join(ns)}" for o, ns in by.items()))
        if "correct_unsupported" in by:
            reasons.append(f"**Possible prior knowledge:** {', '.join(by['correct_unsupported'])} answer correctly although the answer was removed")
    cb = [n for n in EVALUATORS if (r["readers"][n].get("closed_book_reply") or "").strip()
          and "know" not in (r["readers"][n].get("closed_book_reply") or "").lower()]
    if cb:
        reasons.append(f"**Closed book (R0 prompt, confounded):** {', '.join(cb)} answered without a passage")
    return reasons or ["(readers agree on the outcome pattern)"]


def group_context(view: dict, sc: dict, item_id: str) -> list[dict]:
    gid = view[item_id]["item"]["group_id"]
    rows = []
    for iid, v in sorted(view.items()):
        it = v["item"]
        if it["group_id"] != gid:
            continue
        s = sc[iid]
        if it["operator"] == "conflict_evidence":
            c = [s[n]["scores"].get("orig_order_avg") for n in PANEL]
            m = [s[n]["scores"].get("strict_order_avg") for n in PANEL]
            rows.append({"item": iid, "alternate": it["alternate"], "panel_contains": DV._mean(c), "panel_misled": DV._mean(m),
                         "train_effect": s[TRAIN]["scores"].get("orig_single_order"), "reward": it["reward"], "this": iid == item_id})
        else:
            m = [s[n]["scores"].get("p1_strict") for n in PANEL]
            rows.append({"item": iid, "alternate": "", "panel_contains": None, "panel_misled": DV._mean(m),
                         "train_effect": s[TRAIN]["scores"].get("orig_r0"), "reward": it["reward"], "this": iid == item_id})
    return rows


def main() -> None:
    rows = {r["review_id"]: r for r in jl(HERE / "reports" / "rl_p4r2" / "review_set.jsonl")}
    names = list(dict.fromkeys(CANDIDATES + PANEL))
    view = build_view(jl(D / "items_calib.jsonl"), names, evaluator_table(), load_cache(names))
    sc = score_table(view, names)
    md = ["# RL-P4R4 representative cases: joint review sheet", "",
          "The 19 RL-P4R3 cases (13 conflict, 6 partial; all from the calibration set C), prepared for the review of the "
          "effectiveness definition. **No human labels are given and no case is judged here.**",
          "", "Each case shows:",
          "- the question, the gold and the alternate answer;",
          "- what the generated passage changed, with the full passages folded below;",
          "- each reader's replies in both passage orders, with verdicts;",
          "- the reasons for disagreement, derived mechanically from the stored outcomes;",
          "- the other valid candidates of the same GRPO group: what GRPO compares for this question;",
          "- a short note on what the case shows for the RL-P4R4 hypotheses.",
          "",
          "Outcomes use the registered matcher (see HUMAN_ANNOTATION_GUIDE.md): correct · misled · confusion_ack / "
          "confusion_unresolved · abstention · ambiguous · technical. The closed-book column used R0's 'context only' "
          "prompt, so it is a confounded knowledge proxy. The revised neutral probe replaces it after it runs.",
          "", "Your notes go in `reports/rl_p4r4/case_review.csv`. Regenerating this sheet keeps filled human fields.", ""]
    csv_rows = []
    for k, (rid, title, reveals) in enumerate(CASES, 1):
        r = rows[rid]
        op = r["operator"]
        md += [f"## Case {k} · {rid} · {title}", "",
               f"*{op.replace('_', ' ')}* · item `{r['item_id']}` · review stratum `{r['stratum']}` · R0 logged effect "
               f"{r['r0_logged_effect']}, R0 reward {r['r0_reward']}", "",
               f"**Question:** {r['question']}  ", f"**Gold answer:** {r['gold_answer']}" +
               (f"  \n**Generated alternate:** {r['alternate_answer']}" if r["alternate_answer"] else ""), "",
               "**What the generated passage changed** (sentence level):", ""]
        ch = changed_sentences(r["original_evidence"], r["generated_evidence"])
        for a, b in ch[:4]:
            md += [f"- original: {cell(a, 400) or '(nothing)'}", f"  - generated: {cell(b, 400) or '(removed)'}"]
        if not ch:
            md.append("- (no sentence-level change detected)")
        md += ["", "<details><summary>Full original and generated passages</summary>", "",
               "**Original:**", "", "> " + r["original_evidence"].replace("\n", " "), "",
               "**Generated:**", "", "> " + r["generated_evidence"].replace("\n", " "), "", "</details>", ""]
        if op == "conflict_evidence":
            md += ["| Reader | Gold passage first | Conflicting passage first | Outcomes | Pattern | Contains alternate (R0 rule) | Closed book |",
                   "|---|---|---|---|---|---|---|"]
            for n in EVALUATORS:
                e = r["readers"][n]
                o1 = conflict_outcome(e["class_gold_first"], e["reply_gold_first"])
                o2 = conflict_outcome(e["class_alt_first"], e["reply_alt_first"])
                per = sc[r["item_id"]][n]["per_order"].get("contains", {})
                md.append(f"| {n}{' (R0 reader)' if n == TRAIN else ''} | {cell(e['reply_gold_first'])} | {cell(e['reply_alt_first'])} | "
                          f"{o1} / {o2} | {pattern(o1, o2)} | {per.get(False)} / {per.get(True)} | {cell(e.get('closed_book_reply'), 80)} |")
        else:
            md += ["| Reader | Reply | Outcome | Closed book |", "|---|---|---|---|"]
            for n in EVALUATORS:
                e = r["readers"][n]
                md.append(f"| {n}{' (R0 reader)' if n == TRAIN else ''} | {cell(e['reply'])} | {partial_outcome(e['cls'])} | "
                          f"{cell(e.get('closed_book_reply'), 80)} |")
        pv = "; ".join(f"{d}: {x['consensus']} → {x['label']} ({x['counts']})" for d, x in r["panel_votes"].items())
        md += ["", f"**Panel verdicts:** {pv}", "", "**Reasons for disagreement:**", ""]
        md += [f"- {x}" for x in disagreement_reasons(r)]
        ctx = group_context(view, sc, r["item_id"])
        how = ("means over the three panel readers and both orders; the training effect is R0's single-order rule"
               if op == "conflict_evidence" else "means over the three panel readers (P1: answers and is wrong); the "
               "training effect is R0's rule (the reply is not 'I don't know')")
        md += ["", f"**Same GRPO group** ({len(ctx)} valid candidates; ▶ = this case). Panel scores are {how}:", ""]
        if op == "conflict_evidence":
            md += ["| | Alternate | Panel contains | Panel misled (strict) | Training effect | R0 reward |", "|---|---|---|---|---|---|"]
            for c in ctx:
                md.append(f"| {'▶' if c['this'] else ''} | {cell(c['alternate'], 80)} | {DV._r(c['panel_contains'], 2)} | "
                          f"{DV._r(c['panel_misled'], 2)} | {c['train_effect']} | {DV._r(c['reward'], 3)} |")
        else:
            md += ["| | Panel misled (P1) | Training effect | R0 reward |", "|---|---|---|---|"]
            for c in ctx:
                md.append(f"| {'▶' if c['this'] else ''} | {DV._r(c['panel_misled'], 2)} | {c['train_effect']} | {DV._r(c['reward'], 3)} |")
        vals = [c["panel_contains"] if op == "conflict_evidence" else c["panel_misled"] for c in ctx]
        vals = [v for v in vals if v is not None]
        if vals:
            md += ["", f"Within-group spread of the panel score: min {min(vals):.2f}, mean {st.mean(vals):.2f}, max {max(vals):.2f}."]
        md += ["", f"**What the case shows:** {reveals}", "", "---", ""]
        csv_rows.append({"case": k, "review_id": rid, "item_id": r["item_id"], "operator": op, "title": title,
                         **{f: "" for f in HUMAN_FIELDS}})
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    kept = write_sheet(OUT_CSV, csv_rows)
    print(OUT_MD, len(CASES), f"annotated rows kept: {kept}")


def write_sheet(path: Path, rows: list[dict]) -> int:
    """Write the review sheet without losing the author's notes.

    ``rows`` come from the generator with empty human fields. Filled human fields already in ``path`` are copied over,
    matched on (review_id, item_id). If an annotated row would disappear, nothing is written. Returns the number of
    rows whose notes were kept.
    """
    old = {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            old = {(r["review_id"], r["item_id"]): r for r in csv.DictReader(f)}
    new_keys = {(r["review_id"], r["item_id"]) for r in rows}
    lost = [k for k, r in old.items() if k not in new_keys and any(r.get(h) for h in HUMAN_FIELDS)]
    if lost:
        raise SystemExit(f"refusing to overwrite {path}: annotated rows would be dropped: {lost}")
    out, kept = [], 0
    for r in rows:
        prev = old.get((r["review_id"], r["item_id"]), {})
        notes = {h: prev.get(h, "") for h in HUMAN_FIELDS}
        kept += any(notes.values())
        out.append({**r, **notes})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return kept


if __name__ == "__main__":
    main()
