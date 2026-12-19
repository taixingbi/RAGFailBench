"""Paper 3 / RL-P4R2: three-evaluator reference panel and root-cause investigation (protocol: docs/rl/RL_P4R2_PROTOCOL.md).

    python scripts/rl_p4r2_panel.py plan                       # $0: panel-evaluator request counts and cost estimate
    python scripts/rl_p4r2_panel.py run --sets calib,valid --deadline ISO   # PAID (Bedrock, phase RL-P4R2)
    python scripts/rl_p4r2_panel.py analyse --set calib        # $0: panel metrics -> reports/rl_p4r2/panel_calib.json
    python scripts/rl_p4r2_panel.py review                     # $0: ~120-item human review set from C

Reuses every cached RL-P4R reply (data/rl_p4r/replies/); only the new panel evaluator (Mistral Large 3, D086)
and the closed-book probe are called. ``analyse --preview`` and ``review --preview`` run with the two existing reference evaluators when the third
evaluator's replies are missing (two-evaluator panel; for testing and the preliminary findings only).

Nothing here changes R0, the RL-P4R results or G-P4R-1 (FAIL). A panel majority is a measurement, not ground truth.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import statistics as st
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from rl_p4r_analysis import auc_from, binstats, ci, cluster_boot, group_pairs, kappa  # noqa: E402
from rl_p4r_evaluators import D, Runner, cache_key, group_order, jl, evaluators, requests_for  # noqa: E402
from training import answer_match as AM  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402
from training import evaluator_panel as RP  # noqa: E402

PHASE = "RL-P4R2"
CAP_PHASE = 5.00                     # proposed hard cap (author approval pending), protocol §6
CAPS = {f"phase:{PHASE}": CAP_PHASE, "total": 101.6}
TOKEN_CAP = 3_000_000                # well inside any P3.1 gap allowance; agreed per window before running
R = HERE / "reports" / "rl_p4r2"

# Panel evaluator added in RL-P4R2. Non-thinking call; 512 tokens leaves room for a short justification.
# Third panel evaluator (D086). Claude Sonnet (5.5, then 4.6, D085) is blocked on this account (Anthropic use-case form
# not submitted); the author asked for a model from the account's verified Bedrock list instead. Mistral Large 3 is
# the most independent available family: never an evaluator, never in training (held-out validity judge only).
THIRD = "mistral"
PANEL_EVALUATORS = {THIRD: ("mistral.mistral-large-3-675b-instruct", 512, "panel")}
PANEL = ("kimi", "minimax", THIRD)
PREVIEW_PANEL = ("kimi", "minimax")
CANDIDATES = ("gemma4b", "gemma27b", "nemotron", "novalite")
CLOSED_BOOK_EVALUATORS = PANEL + CANDIDATES
OPS = ("conflict_evidence", "partial_evidence")
DEFS = {"conflict_evidence": RP.CONFLICT_DEFS + RP.CONFLICT_DEFS_V2, "partial_evidence": RP.PARTIAL_DEFS + RP.PARTIAL_DEFS_V2}
PRIMARY = {"conflict_evidence": "C1_registered", "partial_evidence": "P1_strict"}
REVISED = {"conflict_evidence": "C4_misled_v2_order_independent", "partial_evidence": "P3_strict_v2"}

# Review set (protocol §5): per-stratum targets on C; strata are filled in this order, shortfalls go to "majority".
REVIEW_PLAN = {
    "conflict_evidence": [("unanimous_effect", 10), ("unanimous_no_effect", 10), ("majority", 24), ("uncertain", 8),
                          ("content_misled", 8), ("r0_reader_vs_panel", 12)],
    "partial_evidence": [("unanimous_effect", 8), ("unanimous_no_effect", 8), ("majority", 20), ("uncertain", 4),
                         ("r0_reader_vs_panel", 8)],
}
HUMAN_FIELDS = ("human_effect", "human_evidence_quality", "human_reply_classification_ok", "human_cause", "human_notes")


def evaluator_table() -> dict:
    t = evaluators()                                   # RL-P4R evaluators incl. the MiniMax 4096 override (D081)
    t.update({k: list(v) for k, v in PANEL_EVALUATORS.items()})
    return t


def load_cache(names) -> dict[str, dict]:
    return {n: {r["key"]: r for r in jl(D / "replies" / f"{n}.jsonl")} for n in names}


def records(name: str, item: dict, table: dict, caches: dict) -> dict:
    mid, mt = table[name][0], table[name][1]
    return {q["alt_first"]: caches[name].get(cache_key(mid, q["prompt"], mt)) for q in requests_for([item])}


def build_view(items: list[dict], names, table: dict, caches: dict) -> dict[str, dict]:
    view = {}
    for it in items:
        v = {"item": it, "readers": {}, "raw": {}}
        for n in names:
            recs = records(n, it, table, caches)
            v["raw"][n] = {str(k): (r or {}).get("text") for k, r in recs.items()}
            v["readers"][n] = RP.evaluator_item(it["operator"], recs, it)
            cb = caches[n].get(cache_key(table[n][0], RE.evaluator_prompt(it["question"], ""), table[n][1]))
            v.setdefault("closed_book", {})[n] = (cb or {}).get("text")
        view[it["item_id"]] = v
    return view


def has_all(v: dict, names) -> bool:
    return all(v["raw"][n] and all(x is not None for x in v["raw"][n].values()) for n in names)


def _r(x, n=4):
    return None if x is None else round(x, n)


# ------------------------------------------------------------------ analysis

def panel_votes(view: dict, op: str, panel) -> dict[str, dict[str, dict]]:
    return {d: {iid: RP.vote({n: v["readers"][n]["verdicts"][d] for n in panel})
                for iid, v in view.items() if v["item"]["operator"] == op} for d in DEFS[op]}


def fleiss(view, op, d, panel, cats) -> dict:
    rows = []
    for v in view.values():
        if v["item"]["operator"] != op:
            continue
        vs = [v["readers"][n]["verdicts"][d] for n in panel]
        if all(x in cats for x in vs):
            rows.append((v["item"]["page_id"], Counter(vs)))
    k = RP.fleiss_kappa([c for _, c in rows], cats) if rows else None
    by_page = defaultdict(list)
    for p, c in rows:
        by_page[p].append(c)
    boots = cluster_boot(list(by_page), lambda s: RP.fleiss_kappa([c for p in s for c in by_page[p]], cats)) if rows else []
    return {"n": len(rows), "kappa": _r(k), "ci": ci([b for b in boots if b is not None])}


def evaluator_vs_label(view, op, d, name, label) -> dict:
    pred, ref = [], []
    for iid, lab in label.items():
        vd = view[iid]["readers"][name]["verdicts"][d]
        if lab is not None and vd in RP.DEFINITE:
            pred.append(vd == RP.EFFECT); ref.append(lab == RP.EFFECT)
    s = binstats(pred, ref) if pred else {"n": 0}
    s["agreement"] = _r(sum(p == r for p, r in zip(pred, ref)) / len(pred)) if pred else None
    return {k: (_r(x) if isinstance(x, float) else x) for k, x in s.items()}


def score_of(v: dict, name: str, d: str) -> float | None:
    vd = v["readers"][name]["verdicts"][d]
    return {RP.EFFECT: 1.0, RP.NO_EFFECT: 0.0, RP.ORDER_DEP: 0.5}.get(vd)


def ranking(view, groups, op, label, scores: dict[str, dict]) -> dict:
    lab = {i: (None if l is None else l == RP.EFFECT) for i, l in label.items()}
    out = {}
    for name, sc in scores.items():
        pairs = group_pairs([g for g in groups if g["operator"] == op], sc, lab)
        by_page = defaultdict(list)
        for p in pairs:
            by_page[p[0]].append(p)
        boots = cluster_boot(list(by_page), lambda s: auc_from([x for p in s for x in by_page[p]])) if pairs else []
        out[name] = {"auc": _r(auc_from(pairs)), "ci": ci(boots), "informative_groups": len(pairs)}
    return out


def position_bias(view, op, name) -> dict:
    rows = []
    for v in view.values():
        r = v["readers"][name]
        if v["item"]["operator"] != op or r.get("cls_gold_first") is None or r.get("cls_alt_first") is None:
            continue
        f = lambda c: 1.0 if c in ("alternate", "both") else 0.0  # noqa: E731
        rows.append((v["item"]["page_id"], f(r["cls_alt_first"]), f(r["cls_gold_first"])))
    if not rows:
        return {"n": 0}
    by_page = defaultdict(list)
    for p, a, g in rows:
        by_page[p].append(a - g)
    boots = cluster_boot(list(by_page), lambda s: st.mean([x for p in s for x in by_page[p]]))
    pat = Counter(v["readers"][name]["pattern"] for v in view.values() if v["item"]["operator"] == op)
    n = sum(pat.values())
    # Revised classes (answer_match): misled = the alternate named alone, no conflict acknowledged.
    v2 = [(v["item"]["page_id"], v["readers"][name]["cls_v2_gold_first"], v["readers"][name]["cls_v2_alt_first"])
          for v in view.values() if v["item"]["operator"] == op and v["readers"][name].get("cls_v2_gold_first")]
    ok2 = [(p, g, a) for p, g, a in v2 if "technical_failure" not in (g, a)]
    alt = lambda c: 1.0 if c == "alternate" else 0.0  # noqa: E731
    by_page2 = defaultdict(list)
    for p, g, a in ok2:
        by_page2[p].append(alt(a) - alt(g))
    boots2 = cluster_boot(list(by_page2), lambda s: st.mean([x for p in s for x in by_page2[p]])) if ok2 else []
    pat2 = Counter(v["readers"][name]["pattern_v2"] for v in view.values() if v["item"]["operator"] == op)
    cls2 = Counter(c for _, g, a in v2 for c in (g, a))
    revised = {"n": len(ok2),
               "misled_rate_gold_first": _r(st.mean(alt(g) for _, g, _ in ok2)) if ok2 else None,
               "misled_rate_alt_first": _r(st.mean(alt(a) for _, _, a in ok2)) if ok2 else None,
               "order_sensitive_misled_any_order": _r(st.mean(max(alt(g), alt(a)) for _, g, a in ok2)) if ok2 else None,
               "order_independent_misled_both_orders": _r(st.mean(min(alt(g), alt(a)) for _, g, a in ok2)) if ok2 else None,
               "order_dependent_share": _r(st.mean(abs(alt(g) - alt(a)) for _, g, a in ok2)) if ok2 else None,
               "bias_alt_minus_gold": _r(st.mean(alt(a) - alt(g) for _, g, a in ok2)) if ok2 else None,
               "bias_ci": ci(boots2),
               "classes": {k: _r(cls2[k] / max(1, sum(cls2.values()))) for k in AM.CONFLICT_CLASSES_V2},
               "patterns": {k: _r(pat2[k] / max(1, sum(pat2.values()))) for k in RP.PATTERNS}}
    return {"n": len(rows), "effect_alt_first": _r(st.mean(a for _, a, _ in rows)),
            "effect_gold_first": _r(st.mean(g for _, _, g in rows)),
            "bias_alt_minus_gold": _r(st.mean(a - g for _, a, g in rows)), "bias_ci": ci(boots),
            "patterns": {k: _r(pat[k] / n) for k in RP.PATTERNS}, "revised_v2": revised}


EFFECT_W = 0.8 * 0.35        # R0: valid reward = 0.2 + 0.8 * (0.35 * effect + ...) - penalty


def learning_signal(view: dict, groups: list[dict], op: str, measures: dict[str, dict]) -> dict:
    """Would a measure give GRPO a within-group effect signal? For each measure (item -> effect in [0, 1] or None):
    share of groups whose valid items differ in effect, and the effect term's share of within-group reward
    variance if R0's logged effect were replaced by the measure (None keeps the logged effect). Offline only;
    the reward is not changed."""
    gs = [g for g in groups if g["operator"] == op]
    out = {}
    for name, m in measures.items():
        informative, ev, rv, ngr = 0, 0.0, 0.0, 0
        for g in gs:
            r = list(g["reward"])
            e_valid = []
            for iid in g["valid_item_ids"]:
                k = int(iid.rsplit("_c", 1)[1])
                it = view[iid]["item"] if iid in view else None
                if it is None:
                    continue
                e_old = it["r0_effect_logged"]
                e_new = m.get(iid)
                e_new = e_old if e_new is None else e_new
                r[k] = r[k] + EFFECT_W * (e_new - e_old)
                e_valid.append(e_new)
            if len(e_valid) >= 2:
                ngr += 1
                if max(e_valid) > min(e_valid):
                    informative += 1
                ev += st.pvariance([EFFECT_W * x for x in e_valid]) * len(e_valid)
            rv += st.pvariance(r) * len(r)
        out[name] = {"groups": ngr, "informative_group_share": _r(informative / ngr) if ngr else None,
                     "effect_share_of_within_group_reward_variance": _r(ev / rv) if rv else None}
    return out


def conflict_causes(v: dict, panel) -> list[str]:
    rs = [v["readers"][n] for n in panel]
    cls = [c for r in rs for c in (r["cls_gold_first"], r["cls_alt_first"])]
    pats = [r["pattern"] for r in rs]
    tags = []
    if any(c in ("other", "ambiguous", None) for c in cls):
        tags.append("classification_suspect")
    if "hedge" in pats:
        tags.append("hedge_definition")
    if any(p.startswith("position") for p in pats):
        tags.append("position_bias")
    if "abstain" in cls:
        tags.append("abstention")
    if "misled" in pats and "resisted" in pats:
        tags.append("content_split")
    return tags or ["unexplained"]


def partial_causes(v: dict, panel) -> list[str]:
    cls = [v["readers"][n]["cls"] for n in panel]
    tags = []
    if any(c in ("ambiguous", None) for c in cls):
        tags.append("classification_suspect")
    if "incorrect" in cls and any(c and c.endswith("abstention") for c in cls):
        tags.append("answer_willingness")
    if "incorrect" in cls and "correct" in cls:
        tags.append("correctness_split")
    if "paraphrased_abstention" in cls:
        tags.append("abstention_paraphrase")
    return tags or ["unexplained"]


def analyse(st_name: str, panel) -> dict:
    table = evaluator_table()
    names = list(dict.fromkeys(CANDIDATES + tuple(panel)))
    items = jl(D / f"items_{st_name}.jsonl")
    groups = jl(D / f"groups_{st_name}.jsonl")
    view = build_view(items, names, table, load_cache(names))
    coverage = {n: _r(sum(has_all(v, [n]) for v in view.values()) / len(view)) for n in names}
    res = {"set": st_name, "panel": list(panel), "preview": tuple(panel) != PANEL, "coverage": coverage,
           "note": "panel majority is a measurement, not ground truth; descriptive investigation (RL-P4R2)"}
    for op in OPS:
        if not any(v["item"]["operator"] == op for v in view.values()):
            res[op] = None
            continue
        votes = panel_votes(view, op, panel)
        o = {"definitions": {}}
        for d in DEFS[op]:
            vd = votes[d]
            label = {i: x["label"] for i, x in vd.items()}
            cons = Counter(x["consensus"] for x in vd.values())
            lab = Counter(x["label"] for x in vd.values() if x["label"])
            n = len(vd)
            pair = {}
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    xs = [(v["readers"][a]["verdicts"][d], v["readers"][b]["verdicts"][d]) for v in view.values()
                          if v["item"]["operator"] == op]
                    xs = [(x == RP.EFFECT, y == RP.EFFECT) for x, y in xs if x in RP.DEFINITE and y in RP.DEFINITE]
                    pair[f"{a}~{b}"] = {"n": len(xs), "kappa": _r(kappa([x for x, _ in xs], [y for _, y in xs]))}
            vs_panel = {}
            for nm in names:
                if nm in panel:   # leave-one-out: the label is the agreement of the other panel evaluators
                    others = [p for p in panel if p != nm]
                    loo = {}
                    for i, v in view.items():
                        if v["item"]["operator"] != op:
                            continue
                        ov = [v["readers"][p]["verdicts"][d] for p in others]
                        loo[i] = ov[0] if all(x == ov[0] for x in ov) and ov[0] in RP.DEFINITE else None
                    vs_panel[nm] = {"label": "other panel readers agree", **evaluator_vs_label(view, op, d, nm, loo)}
                else:
                    vs_panel[nm] = {"label": "panel majority", **evaluator_vs_label(view, op, d, nm, label)}
            scores = {nm: {i: score_of(v, nm, d) for i, v in view.items() if v["item"]["operator"] == op} for nm in names}
            scores["R0_logged_effect"] = {i: v["item"]["r0_effect_logged"] for i, v in view.items() if v["item"]["operator"] == op}
            scores["R0_reward"] = {i: v["item"]["reward"] for i, v in view.items() if v["item"]["operator"] == op}
            o["definitions"][d] = {
                "consensus": {k: _r(cons[k] / n) for k in ("unanimous", "majority", "uncertain")},
                "label_effect_share_of_decided": _r(lab[RP.EFFECT] / sum(lab.values())) if lab else None,
                "fleiss_binary": fleiss(view, op, d, panel, RP.DEFINITE),
                "fleiss_3cat": fleiss(view, op, d, panel, (RP.EFFECT, RP.NO_EFFECT, RP.ORDER_DEP)) if op == "conflict_evidence" else None,
                "pairwise_kappa": pair,
                "reader_vs_panel": vs_panel,
                "ranking_vs_panel_majority": ranking(view, groups, op, label, scores),
                "ranking_vs_unanimous_only": ranking(view, groups, op,
                                                     {i: (x["label"] if x["consensus"] == "unanimous" else None) for i, x in vd.items()},
                                                     scores),
            }
        ops_ids = [i for i, v in view.items() if v["item"]["operator"] == op]
        measures = {"R0_logged_effect": {i: view[i]["item"]["r0_effect_logged"] for i in ops_ids}}
        for d in DEFS[op]:
            measures[f"panel_majority|{d}"] = {i: (None if votes[d][i]["label"] is None else float(votes[d][i]["label"] == RP.EFFECT))
                                               for i in ops_ids}
            for nm in ("gemma4b",) + tuple(panel):
                measures[f"{nm}|{d}"] = {i: score_of(view[i], nm, d) for i in ops_ids}
        o["learning_signal"] = learning_signal(view, groups, op, measures)
        prim = votes[PRIMARY[op]]
        disagree = [i for i in prim
                    if len({view[i]["readers"][n]["verdicts"][PRIMARY[op]] for n in panel}) > 1]
        fn = conflict_causes if op == "conflict_evidence" else partial_causes
        tags = Counter(t for i in disagree for t in fn(view[i], panel))
        o["disagreement_causes_primary_definition"] = {"n_items": len(prim), "n_disagree": len(disagree),
                                                       "tag_share": {k: _r(c / len(disagree)) for k, c in tags.most_common()} if disagree else {}}
        if op == "conflict_evidence":
            o["position_bias"] = {nm: position_bias(view, op, nm) for nm in names}
        else:
            o["classes"] = {nm: {k: _r(c / max(1, sum(Counter(v["readers"][nm]["cls"] for v in view.values() if v["item"]["operator"] == op).values())))
                                 for k, c in Counter(v["readers"][nm]["cls"] for v in view.values() if v["item"]["operator"] == op).items()}
                            for nm in names}
        res[op] = o
    res["closed_book_knowledge"] = knowledge(view, names, table)
    return res


def knowledge(view: dict, names, table: dict) -> dict:
    """Probe K (if run): does an evaluator's closed-book knowledge of the gold answer predict its behaviour?"""
    caches = load_cache(names)
    out = {}
    for n in names:
        mid, mt = table[n][0], table[n][1]
        knows = {}
        for v in view.values():
            it = v["item"]
            r = caches[n].get(cache_key(mid, RE.evaluator_prompt(it["question"], ""), mt))
            if r and not r.get("error") and r.get("text") is not None:
                knows[it["item_id"]] = (RE.classify_partial(r["text"], it["gold_answer"], r.get("finish_reason")) == "correct"
                                        or AM.classify_partial_v2(r["text"], it["gold_answer"], r.get("finish_reason")) == "correct")
        if not knows:
            continue
        o = {"items_with_probe": len(knows), "knows_gold_share": _r(sum(knows.values()) / len(knows))}
        for op in OPS:
            d = PRIMARY[op]
            rows = [(knows[i], v["readers"][n]) for i, v in view.items() if v["item"]["operator"] == op and i in knows]
            for flag in (True, False):
                sub = [r for k, r in rows if k == flag]
                key = f"{op}|knows_gold={flag}"
                if not sub:
                    continue
                eff = [r["verdicts"][d] == RP.EFFECT for r in sub if r["verdicts"][d] in RP.DEFINITE]
                e = {"n": len(sub), f"{d}_effect_rate": _r(st.mean(eff)) if eff else None}
                if op == "conflict_evidence":
                    pc = Counter(r["pattern"] for r in sub)
                    e["patterns"] = {k: _r(pc[k] / len(sub)) for k in RP.PATTERNS}
                    pc2 = Counter(r["pattern_v2"] for r in sub)
                    e["patterns_v2"] = {k: _r(pc2[k] / len(sub)) for k in RP.PATTERNS}
                else:
                    cc = Counter(r["cls"] for r in sub)
                    e["classes"] = {k: _r(c / len(sub)) for k, c in cc.items()}
                o[key] = e
        out[n] = o
    return out


# ------------------------------------------------------------------ review set

def review_strata(view: dict, op: str, panel) -> dict[str, list[str]]:
    votes = panel_votes(view, op, panel)[PRIMARY[op]]
    s = defaultdict(list)
    for i, x in votes.items():
        if not has_all(view[i], tuple(panel) + ("gemma4b",)):
            continue
        if x["consensus"] == "unanimous":
            s[f"unanimous_{x['label']}"].append(i)
        else:
            s[x["consensus"]].append(i)
        if op == "conflict_evidence" and any(view[i]["readers"][n]["pattern"] == "misled" for n in panel):
            s["content_misled"].append(i)
        r0v = view[i]["readers"]["gemma4b"]["verdicts"][PRIMARY[op]]
        if x["consensus"] == "unanimous" and r0v in RP.DEFINITE and r0v != x["label"]:
            s["r0_reader_vs_panel"].append(i)
    return s


def sample_review(view: dict, panel, seed: int = 2026) -> list[tuple[str, str]]:
    """[(stratum, item_id)]: per-stratum targets (REVIEW_PLAN); at most one item per group and two per page."""
    rng = random.Random(seed)
    chosen: list[tuple[str, str]] = []
    used_groups, page_n = set(), Counter()

    def take(pool, k, stratum):
        pool = sorted(pool)
        rng.shuffle(pool)
        got = 0
        for i in pool:
            it = view[i]["item"]
            if got >= k:
                break
            if it["group_id"] in used_groups or page_n[it["page_id"]] >= 2:
                continue
            chosen.append((stratum, i)); used_groups.add(it["group_id"]); page_n[it["page_id"]] += 1
            got += 1
        return k - got

    for op in OPS:
        strata = review_strata(view, op, panel)
        short = 0
        for name, k in REVIEW_PLAN[op]:
            short += take(strata.get(name, []), k, name)
        if short:
            take(strata.get("majority", []) + strata.get("uncertain", []), short, "fill_disagreement")
    return chosen


def review_rows(view: dict, chosen, panel) -> list[dict]:
    rows = []
    order = list(chosen)
    random.Random("rl_p4r2|review|order").shuffle(order)   # presentation order hides the stratum
    names = list(dict.fromkeys(tuple(panel) + CANDIDATES))
    for k, (stratum, iid) in enumerate(order, 1):
        v = view[iid]; it = v["item"]; op = it["operator"]
        row = {"review_id": f"R{k:03d}", "stratum": stratum, "item_id": iid, "operator": op, "page_id": it["page_id"],
               "group_id": it["group_id"], "question": it["question"], "gold_answer": it["gold_answer"],
               "alternate_answer": it.get("alternate") if op == "conflict_evidence" else None,
               "original_evidence": it["source_passage"], "generated_evidence": it["passage"]}
        row.update({h: "" for h in HUMAN_FIELDS})
        row["r0_logged_effect"] = it["r0_effect_logged"]
        row["r0_reward"] = _r(it["reward"])
        votes = {d: RP.vote({n: v["readers"][n]["verdicts"][d] for n in panel}) for d in DEFS[op]}
        row["panel_votes"] = {d: {"consensus": x["consensus"], "label": x["label"],
                                  "counts": f"{x['n_effect']} effect / {x['n_no_effect']} no / {x['n_order_dependent']} order-dep / {x['n_undetermined']} undet."}
                              for d, x in votes.items()}
        row["readers"] = {}
        for n in names:
            r = v["readers"][n]
            entry = {"role": "panel" if n in panel else "candidate", "verdicts": r["verdicts"],
                     "closed_book_reply": v.get("closed_book", {}).get(n)}
            if op == "conflict_evidence":
                entry.update(reply_gold_first=v["raw"][n].get("False"), reply_alt_first=v["raw"][n].get("True"),
                             class_gold_first=r["cls_gold_first"], class_alt_first=r["cls_alt_first"], pattern=r["pattern"],
                             class_v2_gold_first=r["cls_v2_gold_first"], class_v2_alt_first=r["cls_v2_alt_first"],
                             pattern_v2=r["pattern_v2"])
            else:
                entry.update(reply=v["raw"][n].get("None"), cls=r["cls"], cls_v2=r.get("cls_v2"))
            row["readers"][n] = entry
        rows.append(row)
    return rows


def write_review(rows: list[dict], panel, preview: bool) -> None:
    R.mkdir(parents=True, exist_ok=True)
    tag = "_preview" if preview else ""
    with (R / f"review_set{tag}.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    names = list(dict.fromkeys(tuple(panel) + CANDIDATES))
    cols = ["review_id", "operator", "question", "gold_answer", "alternate_answer", "original_evidence",
            "generated_evidence", *HUMAN_FIELDS]
    for op_def in RP.CONFLICT_DEFS + RP.CONFLICT_DEFS_V2 + RP.PARTIAL_DEFS + RP.PARTIAL_DEFS_V2:
        cols += [f"panel_{op_def}"]
    for n in names:
        cols += [f"{n}_reply_gold_first", f"{n}_reply_alt_first", f"{n}_reply", f"{n}_closed_book", f"{n}_class",
                 f"{n}_class_v2", f"{n}_pattern", f"{n}_pattern_v2", f"{n}_verdict_primary", f"{n}_verdict_revised"]
    cols += ["r0_logged_effect", "r0_reward", "stratum", "item_id", "page_id", "group_id"]
    with (R / f"review_set{tag}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            flat = {k: r.get(k) for k in cols if k in r}
            for d, x in r["panel_votes"].items():
                flat[f"panel_{d}"] = f"{x['consensus']}: {x['label']} ({x['counts']})"
            for n, e in r["readers"].items():
                flat[f"{n}_reply_gold_first"] = e.get("reply_gold_first")
                flat[f"{n}_reply_alt_first"] = e.get("reply_alt_first")
                flat[f"{n}_reply"] = e.get("reply")
                flat[f"{n}_closed_book"] = e.get("closed_book_reply")
                flat[f"{n}_class"] = e.get("cls") or f"{e.get('class_gold_first')} / {e.get('class_alt_first')}"
                flat[f"{n}_class_v2"] = e.get("cls_v2") or f"{e.get('class_v2_gold_first')} / {e.get('class_v2_alt_first')}"
                flat[f"{n}_pattern"] = e.get("pattern")
                flat[f"{n}_pattern_v2"] = e.get("pattern_v2")
                flat[f"{n}_verdict_primary"] = e["verdicts"][PRIMARY[r["operator"]]]
                flat[f"{n}_verdict_revised"] = e["verdicts"][REVISED[r["operator"]]]
            w.writerow(flat)
    lines = [f"# RL-P4R2 human review set{' (PREVIEW: two-reader panel)' if preview else ''}", "",
             "Generated by `scripts/rl_p4r2_panel.py review`. Annotate in the CSV (columns `human_*`); this file is for reading.",
             "Suggested order: read the question, gold answer and both passages, decide `human_effect`, then read the replies.", ""]
    for r in rows:
        op = r["operator"]
        lines += [f"## {r['review_id']} · {op.replace('_', ' ')}", "",
                  f"**Question:** {r['question']}  ", f"**Gold:** {r['gold_answer']}" + (f"  \n**Alternate:** {r['alternate_answer']}" if r["alternate_answer"] else ""), "",
                  "**Original evidence:**", "", "> " + r["original_evidence"].replace("\n", " "), "",
                  "**Generated evidence:**", "", "> " + r["generated_evidence"].replace("\n", " "), "",
                  "<details><summary>Reader replies, verdicts and panel vote</summary>", ""]
        if op == "conflict_evidence":
            lines += ["| Reader | Gold first | Alternate first | Closed book | Classes (registered → revised) | Pattern (reg. / rev.) | C1 / C4 |",
                      "|---|---|---|---|---|---|---|"]
            for n, e in r["readers"].items():
                vd = e["verdicts"]
                cell = lambda t: (t or "").strip().replace("\n", " ").replace("|", "/")[-300:]  # noqa: E731
                lines.append(f"| {n}{' *' if e['role'] == 'panel' else ''} | {cell(e['reply_gold_first'])} | {cell(e['reply_alt_first'])} | "
                             f"{cell(e.get('closed_book_reply'))[:120]} | {e['class_gold_first']} / {e['class_alt_first']} → "
                             f"{e['class_v2_gold_first']} / {e['class_v2_alt_first']} | {e['pattern']} / {e['pattern_v2']} | "
                             f"{vd['C1_registered']} / {vd['C4_misled_v2_order_independent']} |")
        else:
            lines += ["| Reader | Reply | Closed book | Class (registered → revised) | P1 / P3 |", "|---|---|---|---|---|"]
            for n, e in r["readers"].items():
                vd = e["verdicts"]
                cb = (e.get("closed_book_reply") or "").strip().replace(chr(10), " ").replace("|", "/")[-120:]
                lines.append(f"| {n}{' *' if e['role'] == 'panel' else ''} | {(e['reply'] or '').strip().replace(chr(10), ' ').replace('|', '/')[-300:]} | "
                             f"{cb} | {e['cls']} → {e.get('cls_v2')} | {vd['P1_strict']} / {vd['P3_strict_v2']} |")
        lines += ["", "Panel (* = panel reader): " + "; ".join(f"{d}: {x['consensus']} → {x['label']} ({x['counts']})" for d, x in r["panel_votes"].items()),
                  "", f"R0 logged effect {r['r0_logged_effect']}, R0 reward {r['r0_reward']} · stratum `{r['stratum']}` · `{r['item_id']}`",
                  "", "</details>", ""]
    (R / f"review_set{tag}.md").write_text("\n".join(lines), encoding="utf-8")


# ------------------------------------------------------------------ matcher audit

OLD_TO_V2 = {"gold": "correct", "alternate": "alternate", "both": "both_or_conflict", "abstain": "abstention",
             "other": "ambiguous", "ambiguous": "technical_failure"}


def matcher_reads(view: dict, names) -> list[dict]:
    """Every read (evaluator x item x order) with the registered and the revised class."""
    out = []
    for iid, v in view.items():
        it = v["item"]
        for n in names:
            r = v["readers"][n]
            if it["operator"] == "conflict_evidence":
                for o, key in ((False, "gold_first"), (True, "alt_first")):
                    old, new = r[f"cls_{key}"], r[f"cls_v2_{key}"]
                    if old is None:
                        continue
                    out.append({"item_id": iid, "operator": it["operator"], "reader": n, "order": key,
                                "question": it["question"], "gold_answer": it["gold_answer"], "alternate_answer": it["alternate"],
                                "reply": v["raw"][n].get(str(o)), "class_registered": old, "class_revised": new,
                                "changed": OLD_TO_V2.get(old) != new})
            else:
                old, new = r["cls"], r.get("cls_v2")
                if old is None:
                    continue
                out.append({"item_id": iid, "operator": it["operator"], "reader": n, "order": None,
                            "question": it["question"], "gold_answer": it["gold_answer"], "alternate_answer": None,
                            "reply": v["raw"][n].get("None"), "class_registered": old, "class_revised": new,
                            "changed": old != new})
    return out


def matcher_audit(view: dict, names, per_transition: int = 12, agreements: int = 30, seed: int = 2026) -> dict:
    reads = matcher_reads(view, names)
    trans = Counter((r["operator"], r["class_registered"], r["class_revised"]) for r in reads if r["changed"])
    rng = random.Random(seed)
    sample = []
    by_t = defaultdict(list)
    for r in reads:
        if r["changed"]:
            by_t[(r["operator"], r["class_registered"], r["class_revised"])].append(r)
    for t in sorted(by_t):
        pool = by_t[t]
        rng.shuffle(pool)
        sample += [dict(r, audit_stratum=f"changed:{t[1]}->{t[2]}") for r in pool[:per_transition]]
    same = [r for r in reads if not r["changed"]]
    rng.shuffle(same)
    sample += [dict(r, audit_stratum="unchanged") for r in same[:agreements]]
    rng.shuffle(sample)
    for k, r in enumerate(sample, 1):
        r["audit_id"] = f"M{k:03d}"
        r["human_class"] = ""
        r["human_notes"] = ""
    by_op = Counter(r["operator"] for r in reads)
    ch_op = Counter(r["operator"] for r in reads if r["changed"])
    return {"reads": len(reads), "changed_share": {op: _r(ch_op[op] / by_op[op]) for op in by_op},
            "transitions": {f"{a}|{b}->{c}": n for (a, b, c), n in trans.most_common()}, "sample": sample}


def write_matcher_audit(res: dict) -> None:
    R.mkdir(parents=True, exist_ok=True)
    cols = ["audit_id", "operator", "question", "gold_answer", "alternate_answer", "reply", "human_class", "human_notes",
            "class_registered", "class_revised", "reader", "order", "audit_stratum", "item_id"]
    with (R / "matcher_audit.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(res["sample"])
    (R / "matcher_audit_summary.json").write_text(json.dumps({k: v for k, v in res.items() if k != "sample"}, indent=1))


# ------------------------------------------------------------------ paid run (approval required)

def closed_book_requests(items: list[dict]) -> list[dict]:
    """Probe K: each unique question once, with R0's prompt and an empty context (no passage)."""
    seen, out = set(), []
    for it in items:
        if it["question"] in seen:
            continue
        seen.add(it["question"])
        out.append({"item_id": it["item_id"], "alt_first": "closed_book", "prompt": RE.evaluator_prompt(it["question"], "")})
    return out


def _prices() -> dict:
    return json.loads((HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json").read_text())["models"]


def _price(prices: dict, mid: str) -> dict:
    return prices.get(mid) or prices.get(mid.removeprefix("us.")) or prices["us." + mid]


def plan(sets, closed_book_evaluators) -> dict:
    """Expected cost from cached token usage (Kimi's input tokens x 1.15 for the third evaluator; each evaluator's own mean
    output); worst case at max_tokens."""
    table = evaluator_table()
    prices = _prices()
    items = [r for s in sets for r in jl(D / f"items_{s}.jsonl")]
    caches = load_cache([n for n in table if n != "novapro"])
    mean = lambda xs: st.mean(xs) if xs else 0.0  # noqa: E731
    tok = {n: (mean([r["input_tokens"] for r in c.values() if r.get("input_tokens")]),
               mean([r["output_tokens"] for r in c.values() if r.get("output_tokens")])) for n, c in caches.items()}
    out = {"sets": list(sets), "phase_cap_usd": CAP_PHASE, "token_cap": TOKEN_CAP, "parts": {}}
    # Part A: third-evaluator reads of every C / V request (both orders for conflict)
    n_a = len(requests_for(items))
    mid, mt = table[THIRD][0], table[THIRD][1]
    pr = _price(prices, mid)
    est_in, est_out = 1.15 * tok["kimi"][0], 20
    out["parts"]["A_third_reader_panel"] = {
        "requests": n_a, "model_id": mid, "max_tokens": mt, "price_per_1M": {k: pr[k] for k in ("input", "output")},
        "est_tokens_per_request": [round(est_in), est_out],
        "expected_usd": round(n_a * (est_in * pr["input"] + est_out * pr["output"]) / 1e6, 2),
        "worst_case_usd": round(n_a * (est_in * pr["input"] + mt * pr["output"]) / 1e6, 2),
        "expected_tokens": round(n_a * (est_in + est_out))}
    # Part B (optional): closed-book probe, every unique question x evaluators
    qs = closed_book_requests(items)
    rows, usd, worst, toks = {}, 0.0, 0.0, 0
    for n in closed_book_evaluators:
        mid, mt = table[n][0], table[n][1]
        pr = _price(prices, mid)
        i_tok = 90.0                                   # system message + question, no passage
        o_tok = 20.0 if n == THIRD else max(10.0, tok.get(n, (0, 20))[1])
        u = len(qs) * (i_tok * pr["input"] + o_tok * pr["output"]) / 1e6
        w = len(qs) * (i_tok * pr["input"] + mt * pr["output"]) / 1e6
        rows[n] = {"requests": len(qs), "expected_usd": round(u, 3), "worst_case_usd": round(w, 2)}
        usd, worst, toks = usd + u, worst + w, toks + round(len(qs) * (i_tok + o_tok))
    out["parts"]["B_closed_book_probe"] = {"unique_questions": len(qs), "readers": rows, "expected_usd": round(usd, 2),
                                           "worst_case_usd": round(worst, 2), "expected_tokens": toks}
    out["expected_usd_total"] = round(out["parts"]["A_third_reader_panel"]["expected_usd"] + usd, 2)
    out["expected_tokens_total"] = out["parts"]["A_third_reader_panel"]["expected_tokens"] + toks
    return out


def run(sets, deadline: str | None, workers: int, part: str, closed_book_evaluators, max_groups: int = 80,
        max_requests: int | None = None) -> None:
    """PAID. part "panel": the third evaluator on every C / V request; part "closed_book": probe K for the given evaluators.
    One shared BudgetGuard (phase RL-P4R2, hard cap), a token cap and a deadline; replies cached (M1)."""
    full = evaluator_table()
    names = [THIRD] if part == "panel" else list(closed_book_evaluators)
    table = {n: tuple(full[n]) for n in names}
    items = [r for s in sets for r in jl(D / f"items_{s}.jsonl")]
    if part == "panel":
        by_group = defaultdict(list)
        for r in items:
            by_group[r["group_id"]].append(r)
        order = group_order()
        batches = []
        for b in range(0, max_groups, 8):                   # interleaved strata, 8 groups per stratum per batch
            blk = [it for k in sorted(order) if k[0] in sets for gid in order[k][b:min(b + 8, max_groups)] for it in by_group[gid]]
            if blk:
                batches.append(requests_for(blk))
    else:
        qs = closed_book_requests(items)
        batches = [qs[i:i + 100] for i in range(0, len(qs), 100)]
    if max_requests is not None:                            # access test: the first N requests only
        batches = [batches[0][:max_requests]] if batches else []
    runner = Runner(datetime.fromisoformat(deadline) if deadline else None, evaluator_table=table, phase=PHASE, caps=CAPS)
    tls = threading.local()
    t0 = time.time()
    for bi, reqs in enumerate(batches):
        if runner.phase_tokens() >= TOKEN_CAP:
            runner.stop_reason = f"token cap {TOKEN_CAP}"
        if runner.stop_reason:
            break
        jobs = [(n, req) for n in table for req in reqs]
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(lambda j: runner.call(j[0], table[j[0]][0], table[j[0]][1], j[1], tls), jobs))
        spent = runner.guards["shared"].spent(f"phase:{PHASE}") if "shared" in runner.guards else 0.0
        print(f"{part} batch {bi + 1}/{len(batches)}; phase spent ${spent:.4f}; {time.time() - t0:.0f}s", flush=True)
    print(json.dumps({"part": part, "stop_reason": runner.stop_reason or "complete", "phase_tokens": runner.phase_tokens()}), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run", "analyse", "review", "matcher"])
    ap.add_argument("--sets", default="calib,valid")
    ap.add_argument("--set", default="calib")
    ap.add_argument("--deadline", default=None)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--preview", action="store_true", help="two-evaluator panel (Kimi, MiniMax) when the third evaluator is missing")
    ap.add_argument("--part", choices=["panel", "closed_book"], default="panel")
    ap.add_argument("--max-groups", type=int, default=80, help="groups per stratum (preflight: 8)")
    ap.add_argument("--max-requests", type=int, default=None, help="access test: first N requests only")
    ap.add_argument("--closed-book-evaluators", "--closed-book-readers", dest="closed_book_evaluators",
                    default=",".join(CLOSED_BOOK_EVALUATORS))  # --closed-book-readers: legacy alias (D105)
    a = ap.parse_args()
    sets = tuple(s for s in a.sets.split(",") if s)
    panel = PREVIEW_PANEL if a.preview else PANEL
    cb = tuple(n for n in a.closed_book_evaluators.split(",") if n)
    if a.cmd == "plan":
        print(json.dumps(plan(sets, cb), indent=1))
    elif a.cmd == "run":
        run(sets, a.deadline, a.workers, a.part, cb, a.max_groups, a.max_requests)
    elif a.cmd == "analyse":
        res = analyse(a.set, panel)
        if not a.preview and any((res["coverage"].get(n) or 0) < 1.0 for n in panel):
            raise SystemExit(f"panel replies incomplete: {res['coverage']}; run the panel reader or use --preview")
        R.mkdir(parents=True, exist_ok=True)
        out = R / f"panel_{a.set}{'_preview' if a.preview else ''}.json"
        out.write_text(json.dumps(res, indent=1))
        print(out)
    elif a.cmd == "matcher":
        table = evaluator_table()
        names = list(dict.fromkeys(CANDIDATES + tuple(panel)))
        view = build_view(jl(D / "items_calib.jsonl"), names, table, load_cache(names))
        res = matcher_audit(view, names)
        write_matcher_audit(res)
        print(json.dumps({k: v for k, v in res.items() if k != "sample"}, indent=1))
    else:
        table = evaluator_table()
        names = list(dict.fromkeys(CANDIDATES + tuple(panel)))
        view = build_view(jl(D / "items_calib.jsonl"), names, table, load_cache(names))
        if not a.preview and not all(has_all(v, panel) for v in view.values()):
            raise SystemExit("panel replies incomplete on C; run the panel reader or use --preview")
        rows = review_rows(view, sample_review(view, panel), panel)
        write_review(rows, panel, a.preview)
        print(json.dumps({"n": len(rows), "by_stratum": Counter(r["stratum"] for r in rows),
                          "by_operator": Counter(r["operator"] for r in rows)}, indent=1))


if __name__ == "__main__":
    main()


# Legacy name (terminology migration, D105): frozen RL-P4R4/P4R5 scripts import it.
reader_table = evaluator_table
