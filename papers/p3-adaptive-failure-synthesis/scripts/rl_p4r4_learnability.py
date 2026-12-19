"""Paper 3 / RL-P4R4: effectiveness learnability per candidate group, and question-level analysis (CPU, $0).

    python scripts/rl_p4r4_learnability.py groups    --set calib   # -> reports/rl_p4r4/learnability_calib.json
    python scripts/rl_p4r4_learnability.py questions               # -> reports/rl_p4r4/questions.json

Inputs: the RL-P4R C / V groups (training-rollout groups of RL-P4a), the cached RL-P4R / RL-P4R2 evaluator replies
(panel: Kimi K2.5, MiniMax M2.5, Mistral Large 3; R0's evaluator gemma-3-4b), the diversity extraction of
``rl_p4r4_diversity.py`` and, where present, the RL-P4R2 closed-book replies (R0's "context only" prompt: a
confounded knowledge proxy, labelled as such). C is primary; V was inspected in RL-P4R / R2 / R3 and is exploratory.
No new model calls. Nothing here changes R0, G-P4R-1 (FAIL), the registered matcher or any historical result.

Per-candidate effect measures (panel means over the three evaluators):
    contains  registered rule "reply contains the alternate", averaged over both passage orders (R0's rule, order-controlled)
    misled    strict: the alternate alone, averaged over both orders
    confusion both answers;  abstention  abstains
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_diversity as DV  # noqa: E402
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, evaluator_table  # noqa: E402
from rl_p4r3_analysis import TRAIN, score_table  # noqa: E402
from rl_p4r_evaluators import jl  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402

R4 = HERE / "reports" / "rl_p4r4"
SEED = 2026
_r, _mean = DV._r, DV._mean
MEASURES = {"conflict_evidence": {"contains": "orig_order_avg", "misled": "strict_order_avg",
                                  "confusion": "confusion_avg", "abstention": "abstention_avg"},
            "partial_evidence": {"misled": "p1_strict", "answered": "p2_answered", "abstention": "abstention",
                                 "correct_unsupported": "correct_unsupported"}}
PRIMARY = {"conflict_evidence": "contains", "partial_evidence": "misled"}
GROUP_FEATURES = ("n_valid", "alt_clusters", "alt_eff", "fact_clusters", "sem_alternate_cos", "sem_edit_cos",
                  "lex_edit_jaccard", "strategy_eff", "edit_locus_distinct", "dup_passage_pairs", "length_cv")


# ------------------------------------------------------------------ statistics

def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def pearson(a, b):
    if len(a) < 3:
        return None
    sa, sb = st.pstdev(a), st.pstdev(b)
    if not sa or not sb:
        return None
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) * sa * sb)


def spearman(a, b):
    return pearson(ranks(a), ranks(b)) if len(a) >= 3 else None


def spearman_ci(units: list[tuple[str, float, float]]) -> dict:
    """units = [(page, x, y)]: Spearman with a page-cluster bootstrap CI."""
    rho = spearman([u[1] for u in units], [u[2] for u in units])
    ci = DV.page_boot([(u[0], (u[1], u[2])) for u in units],
                      lambda s: spearman([x for x, _ in s], [y for _, y in s]), n=500)
    return {"rho": _r(rho), "ci": ci, "n": len(units)}


def partial_spearman(x, y, z):
    """Spearman of x and y after removing the rank-linear effect of z (here: the number of valid candidates)."""
    rx, ry, rz = ranks(x), ranks(y), ranks(z)

    def resid(a):
        b = pearson(a, rz)
        if b is None:
            return a
        ma, mz, sa, sz = st.mean(a), st.mean(rz), st.pstdev(a), st.pstdev(rz)
        return [(u - ma) - b * sa / sz * (w - mz) for u, w in zip(a, rz)]
    return pearson(resid(rx), resid(ry)) if len(x) >= 5 else None


def partial_ci(units: list[tuple[str, float, float, float]]) -> dict:
    rho = partial_spearman([u[1] for u in units], [u[2] for u in units], [u[3] for u in units])
    ci = DV.page_boot([(u[0], u[1:]) for u in units],
                      lambda s: partial_spearman([a for a, _, _ in s], [b for _, b, _ in s], [c for _, _, c in s]), n=500)
    return {"rho": _r(rho), "ci": ci, "n": len(units)}


def ridge_fit(X: list[list[float]], y: list[float], lam: float = 1.0):
    """Closed-form ridge on standardised features (numpy). Returns a predictor."""
    import numpy as np
    A = np.array(X, dtype=float)
    mu, sd = A.mean(0), A.std(0)
    sd[sd == 0] = 1.0
    Z = (A - mu) / sd
    yv = np.array(y, dtype=float)
    ym = yv.mean()
    w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (yv - ym))
    return lambda Xn: list(((np.array(Xn, dtype=float) - mu) / sd) @ w + ym), dict(zip(range(len(w)), w.tolist()))


def r2_oos(y: list[float], pred: list[float], train_mean: float) -> float | None:
    ss = sum((a - train_mean) ** 2 for a in y)
    return 1 - sum((a - b) ** 2 for a, b in zip(y, pred)) / ss if ss else None


# ------------------------------------------------------------------ data

def load_set(set_name: str):
    names = list(dict.fromkeys(CANDIDATES + PANEL))
    view = build_view(jl(D / f"items_{set_name}.jsonl"), names, evaluator_table(), load_cache(names))
    sc = score_table(view, names)
    groups = jl(D / f"groups_{set_name}.jsonl")
    cand = {}
    for r in jl(DV.DD / "candidates.jsonl"):
        if r["source"] == "train":
            _, s, gi = r["group"].split("|")
            cand[f"{s}_g{gi}_c{r['index']}"] = r
    return view, sc, groups, cand


def item_effects(sc: dict, iid: str, op: str) -> dict | None:
    """Panel means per measure. The primary measure must be available from every panel evaluator (it is the registered
    rule, defined for every non-errored reply); secondary measures average the evaluators where they are defined
    (strict / confusion / abstention are undefined for ambiguous or truncated reads)."""
    out = {}
    for k, m in MEASURES[op].items():
        vals = [sc[iid][n]["scores"].get(m) for n in PANEL]
        if k == PRIMARY[op] and any(v is None for v in vals):
            return None
        out[k] = _mean(vals)
        out[k + "_by_reader"] = dict(zip(PANEL, vals))
    t = sc[iid][TRAIN]["scores"].get("orig_single_order" if op == "conflict_evidence" else "orig_r0")
    out["train_effect"] = t
    return out


def item_evaluator_variance(mat: list[list[float]]) -> tuple[float, float, float]:
    """Two-way decomposition of an items x evaluators matrix: (SS items, SS evaluators, SS residual)."""
    n, k = len(mat), len(mat[0])
    gm = st.mean(x for row in mat for x in row)
    rm = [st.mean(row) for row in mat]
    cm = [st.mean(mat[i][j] for i in range(n)) for j in range(k)]
    ss_i = k * sum((x - gm) ** 2 for x in rm)
    ss_r = n * sum((x - gm) ** 2 for x in cm)
    ss_t = sum((x - gm) ** 2 for row in mat for x in row)
    return ss_i, ss_r, ss_t - ss_i - ss_r


# ------------------------------------------------------------------ group learnability

def group_records(set_name: str, op: str):
    view, sc, groups, cand = load_set(set_name)
    sem = DV.load_semantic()
    recs = []
    for g in (g for g in groups if g["operator"] == op):
        ids = [i for i in g["valid_item_ids"] if i in sc and item_effects(sc, i, op) is not None]
        if len(ids) < 2:
            continue
        eff = {i: item_effects(sc, i, op) for i in ids}
        cs = [cand[i] for i in ids if i in cand]
        s, gi = g["group_id"].split("_g")
        div = DV.group_diversity(cs, sem.get(f"tr|{s}|{gi}")) or {}
        prim = PRIMARY[op]
        y = [eff[i][prim] for i in ids]
        ym = [eff[i]["misled"] if eff[i]["misled"] is not None else 0.0 for i in ids]
        rec = {"group_id": g["group_id"], "page_id": g["page_id"], "ids": ids, "eff": eff, "cands": cs,
               "question": view[ids[0]]["item"]["question"], "n_valid": len(ids), **{k: v for k, v in div.items() if k != "n"},
               "var_primary": st.pvariance(y), "range_primary": max(y) - min(y),
               "random_primary": st.mean(y), "oracle_primary": max(y), "headroom_primary": max(y) - st.mean(y),
               "var_misled": st.pvariance(ym), "random_misled": st.mean(ym), "oracle_misled": max(ym),
               "headroom_misled": max(ym) - st.mean(ym)}
        mat = [[eff[i][prim + "_by_reader"][n] for n in PANEL] for i in ids]
        ss_i, ss_r, ss_e = item_evaluator_variance(mat)
        rec.update(ss_item=ss_i, ss_reader=ss_r, ss_resid=ss_e)
        # cross-evaluator concordance of within-group rankings
        conc = disc = 0
        for a, b in itertools.combinations(range(len(PANEL)), 2):
            for i, j in itertools.combinations(range(len(ids)), 2):
                da, db = mat[i][a] - mat[j][a], mat[i][b] - mat[j][b]
                if da and db:
                    conc += (da > 0) == (db > 0)
                    disc += (da > 0) != (db > 0)
        rec["concordant"], rec["discordant"] = conc, disc
        if op == "conflict_evidence":
            pos = [abs(x[True] - x[False]) for i in ids for n in PANEL
                   for x in [sc[i][n]["per_order"].get("contains")] if x and None not in x.values()]
            rec["position_dependent_share"] = _mean(pos)
        recs.append(rec)
    return recs, view, sc


def leave_one_evaluator_out(recs: list[dict], op: str, measure: str) -> dict:
    """Select the best valid candidate by one panel evaluator's score (ties: mean over tied), evaluate it with the
    other two evaluators; compare with a random valid pick under the same evaluators. Also R0's training evaluator."""
    out = {}
    for sel in (*PANEL, TRAIN):
        gains, units = [], []
        for r in recs:
            score = {i: (r["eff"][i][measure + "_by_reader"][sel] if sel != TRAIN else r["eff"][i]["train_effect"])
                     for i in r["ids"]}
            if any(v is None for v in score.values()):
                continue
            ev = [n for n in PANEL if n != sel]
            val = {i: _mean([r["eff"][i][measure + "_by_reader"][n] for n in ev]) for i in r["ids"]}
            if any(v is None for v in val.values()):
                continue
            best = max(score.values())
            picked = st.mean(val[i] for i in r["ids"] if score[i] == best)
            rnd = st.mean(val.values())
            gains.append(picked - rnd)
            units.append((r["page_id"], picked - rnd))
        out[sel] = {"mean_gain_over_random": _r(_mean(gains)), "ci": DV.page_boot(units, lambda xs: st.mean(xs) if xs else None, n=500),
                    "groups": len(gains),
                    "share_groups_selector_discriminates": _r(_mean([float(g != 0) for g in gains]))}
    return out


def pair_analysis(recs: list[dict], sc: dict, op: str) -> dict:
    """Do candidates that state the same alternate behave alike? Within-group pairs: same alternate cluster vs.
    different; identical passages as a determinism check (temperature 0)."""
    if op != "conflict_evidence":
        return {}
    buckets = defaultdict(lambda: {"abs_diff_contains": [], "reader_order_disagree": [], "abs_diff_misled": []})
    for r in recs:
        ids = r["ids"]
        alts = [sc_alt(sc, i) for i in ids]
        lab = DV.clusters(alts)
        psg = {i: re.sub(r"\s+", " ", (sc_passage(sc, i) or "").strip()) for i in ids}
        for a, b in itertools.combinations(range(len(ids)), 2):
            ia, ib = ids[a], ids[b]
            kind = "identical_passage" if psg[ia] == psg[ib] else ("same_alternate" if lab[a] == lab[b] else "different_alternate")
            bk = buckets[kind]
            bk["abs_diff_contains"].append(abs(r["eff"][ia]["contains"] - r["eff"][ib]["contains"]))
            if r["eff"][ia]["misled"] is not None and r["eff"][ib]["misled"] is not None:
                bk["abs_diff_misled"].append(abs(r["eff"][ia]["misled"] - r["eff"][ib]["misled"]))
            for n in PANEL:
                xa, xb = sc[ia][n]["per_order"].get("contains"), sc[ib][n]["per_order"].get("contains")
                if xa and xb:
                    for o in (False, True):
                        bk["reader_order_disagree"].append(float(xa[o] != xb[o]))
    return {k: {"pairs": len(v["abs_diff_contains"]), "mean_abs_diff_contains": _r(_mean(v["abs_diff_contains"])),
                "mean_abs_diff_misled": _r(_mean(v["abs_diff_misled"])),
                "same_reader_same_order_disagreement": _r(_mean(v["reader_order_disagree"]))} for k, v in buckets.items()}


_VIEW: dict = {}


def sc_alt(sc, iid):
    return _VIEW[iid]["item"]["alternate"]


def sc_passage(sc, iid):
    return _VIEW[iid]["item"]["passage"]


def cmd_groups(set_name: str) -> dict:
    res = {"set": set_name, "exploratory": set_name != "calib", "panel": list(PANEL), "train_reader": TRAIN}
    for op in ("conflict_evidence", "partial_evidence"):
        recs, view, sc = group_records(set_name, op)
        _VIEW.update(view)
        prim = PRIMARY[op]
        tot = {k: sum(r[k] for r in recs) for k in ("ss_item", "ss_reader", "ss_resid")}
        ssum = sum(tot.values())
        conc = sum(r["concordant"] for r in recs)
        disc = sum(r["discordant"] for r in recs)
        summ = {
            "groups": len(recs), "primary_measure": prim,
            "n_valid_mean": _r(_mean([r["n_valid"] for r in recs]), 2),
            "alt_clusters_mean": _r(_mean([r.get("alt_clusters") for r in recs]), 2),
            "groups_with_primary_contrast": _r(_mean([float(r["range_primary"] > 0) for r in recs])),
            "groups_with_misled_contrast": _r(_mean([float(r["var_misled"] > 0) for r in recs])),
            "random_primary": _r(_mean([r["random_primary"] for r in recs])),
            "oracle_primary": _r(_mean([r["oracle_primary"] for r in recs])),
            "headroom_primary": _r(_mean([r["headroom_primary"] for r in recs])),
            "random_misled": _r(_mean([r["random_misled"] for r in recs])),
            "oracle_misled": _r(_mean([r["oracle_misled"] for r in recs])),
            "within_group_variance_decomposition": {k: _r(v / ssum) for k, v in tot.items()} if ssum else None,
            "item_share_of_rank_relevant_variance": _r(tot["ss_item"] / (tot["ss_item"] + tot["ss_resid"]))
            if tot["ss_item"] + tot["ss_resid"] else None,
            "cross_reader_concordance": _r(conc / (conc + disc)) if conc + disc else None,
            "cross_reader_comparable_pairs": conc + disc,
            "position_dependent_share": _r(_mean([r.get("position_dependent_share") for r in recs])),
        }
        # diversity -> signal associations across groups (descriptive; not causal)
        assoc = {}
        outcomes = {"var_primary": "var_primary", "headroom_primary": "headroom_primary",
                    "item_share": None, "headroom_misled": "headroom_misled"}
        for f in GROUP_FEATURES:
            row = {}
            for oname, okey in outcomes.items():
                units = []
                for r in recs:
                    x = r.get(f)
                    if x is None:
                        continue
                    if oname == "item_share":
                        s = r["ss_item"] + r["ss_reader"] + r["ss_resid"]
                        if not s:
                            continue
                        y = r["ss_item"] / s
                    else:
                        y = r[okey]
                    units.append((r["page_id"], float(x), float(y), float(r["n_valid"])))
                if len(units) >= 10:
                    row[oname] = spearman_ci([u[:3] for u in units])
                    if f != "n_valid":
                        row[oname + "|n_valid"] = partial_ci(units)
            assoc[f] = row
        # stratified by alternate diversity (conflict) or by valid count (partial)
        key = "alt_clusters" if op == "conflict_evidence" else "n_valid"
        strata = {}
        for lab, test in (("low (<=2)", lambda x: x <= 2), ("mid (3-4)", lambda x: 3 <= x <= 4), ("high (>=5)", lambda x: x >= 5)):
            rs = [r for r in recs if r.get(key) is not None and test(r[key])]
            if not rs:
                continue
            c = sum(r["concordant"] for r in rs)
            d = sum(r["discordant"] for r in rs)
            ss = [sum(r[k] for r in rs) for k in ("ss_item", "ss_reader", "ss_resid")]
            strata[lab] = {"groups": len(rs), "n_valid_mean": _r(_mean([r["n_valid"] for r in rs]), 2),
                           "groups_with_primary_contrast": _r(_mean([float(r["range_primary"] > 0) for r in rs])),
                           "headroom_primary": _r(_mean([r["headroom_primary"] for r in rs])),
                           "headroom_misled": _r(_mean([r["headroom_misled"] for r in rs])),
                           "item_share_of_within_variance": _r(ss[0] / sum(ss)) if sum(ss) else None,
                           "item_share_of_rank_relevant_variance": _r(ss[0] / (ss[0] + ss[2])) if ss[0] + ss[2] else None,
                           "cross_reader_concordance": _r(c / (c + d)) if c + d else None, "comparable_pairs": c + d}
        res[op] = {"summary": summ, "diversity_signal_association": assoc, "strata_by_" + key: strata,
                   "leave_one_reader_out_selection": {m: leave_one_evaluator_out(recs, op, m) for m in
                                                      (("contains", "misled") if op == "conflict_evidence" else ("misled",))},
                   "pairs": pair_analysis(recs, sc, op),
                   "per_group": [{k: (_r(v) if isinstance(v, float) else v) for k, v in r.items()
                                  if k not in ("eff", "cands", "ids")} for r in recs]}
    R4.mkdir(parents=True, exist_ok=True)
    (R4 / f"learnability_{set_name}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


# ------------------------------------------------------------------ question level

WH = ("when", "where", "who", "what", "which", "how many", "how much", "how long", "how")
ANSWER_TYPES = ("date", "numeric", "person", "organization", "location", "other")


def question_features(meta: dict, recs_items: list[dict], view: dict, sem_rows: dict) -> dict:
    q, gold, src, sup = meta["question"], meta["gold_answer"], meta["passage"], meta.get("supporting_sentence") or ""
    low = q.lower()
    f = {f"type_{t}": float(meta.get("answer_type") == t) for t in ANSWER_TYPES}
    f["q_tokens"] = len(DV.toks(q))
    f["q_entities"] = len(re.findall(r"\b[A-Z][a-z]+", q[1:]))
    f["q_clauses"] = low.count(",") + low.count(" and ") + low.count(" after ") + low.count(" before ") + low.count(" which ")
    f["q_how_many"] = float(low.startswith("how many") or low.startswith("how much"))
    f["gold_tokens"] = len(DV.toks(gold))
    f["gold_has_digit"] = float(bool(re.search(r"\d", gold)))
    f["gold_ambiguity_marks"] = float(bool(re.search(r"\(|/|\bor\b|;", gold)))
    f["gold_mentions_in_source"] = src.lower().count(DV.norm_answer(gold)) if DV.norm_answer(gold) else 0
    f["support_tokens"] = len(DV.toks(sup))
    f["passage_tokens"] = len(DV.toks(src))
    f["passage_numbers"] = len(re.findall(r"\d+", src))
    f["q_support_overlap"] = DV.jaccard(DV.content(q), DV.content(sup))
    # gold - alternate similarity over the question's valid candidates (lexical; semantic if embedded)
    sims, cos, numd = [], [], []
    for it in recs_items:
        alt = it["alternate"] if "alternate" in it else None
        if not alt:
            continue
        sims.append(DV.jaccard(DV.content(alt), DV.content(gold)))
        ng, na = DV.numbers(gold), DV.numbers(alt)
        if ng and na:
            g0, a0 = float(ng[0]), float(na[0])
            numd.append(abs(a0 - g0) / max(abs(g0), 1.0))
        c = cand_cos(sem_rows, it["item_id"])
        if c is not None:
            cos.append(c)
    f["gold_alt_lexical_sim"] = _mean(sims)
    f["gold_alt_semantic_cos"] = _mean(cos)
    f["gold_alt_numeric_reldiff"] = _mean(numd)
    return f


def cand_cos(sem_rows: dict, item_id: str):
    s, rest = item_id.split("_g")
    gi, k = rest.split("_c")
    row = sem_rows.get(f"tr|{s}|{gi}")
    if not row or int(k) not in row["index"]:
        return None
    return row["gold_alt_cos"][row["index"].index(int(k))] if row.get("gold_alt_cos") else None


def closed_book_proxy(view: dict, ids: list[str], gold: str) -> dict:
    """RL-P4R2 closed-book replies (R0's context-only prompt: confounded with instruction following)."""
    v = view[ids[0]].get("closed_book", {})
    names = [n for n in (*PANEL, *CANDIDATES) if v.get(n)]
    corr = {n: float(RE.answer_is_correct(v[n], gold)) for n in names}
    return {"cb_correct_share_r2_confounded": _mean(list(corr.values())) if corr else None,
            "cb_readers_available": len(names), **{f"cb_correct_{n}": corr.get(n) for n in names}}


def cmd_questions() -> dict:
    meta_all = DV._prompt_meta()
    sem = DV.load_semantic()
    res = {"note": "question = one C / V prompt; outcome = panel mean over the prompt's valid candidates",
           "closed_book_feature": "RL-P4R2 closed-book replies under R0's 'context only' prompt; a confounded proxy for "
                                  "prior knowledge until the revised neutral probe runs"}
    for op in ("conflict_evidence", "partial_evidence"):
        data = {}
        for set_name in ("calib", "valid"):
            recs, view, sc = group_records(set_name, op)
            rows = []
            for r in recs:
                meta = meta_all[view[r["ids"][0]]["item"]["prompt_id"]]
                items = [view[i]["item"] for i in r["ids"]]
                f = question_features(meta, items, view, sem)
                f.update({k: v for k, v in closed_book_proxy(view, r["ids"], meta["gold_answer"]).items()
                          if k == "cb_correct_share_r2_confounded"})
                y = {k: _mean([r["eff"][i][k] for i in r["ids"]]) for k in MEASURES[op]}
                y_evaluator = {n: st.mean(r["eff"][i][PRIMARY[op] + "_by_reader"][n] for i in r["ids"]) for n in PANEL}
                rows.append({"group_id": r["group_id"], "page_id": r["page_id"], "answer_type": meta.get("answer_type"),
                             "category": meta.get("category"), "features": f, "y": y, "y_by_reader": y_evaluator,
                             "cand": [(i, r["eff"][i][PRIMARY[op]], candidate_features(view[i]["item"], r["cands"], i, sem, meta))
                                      for i in r["ids"]]})
            data[set_name] = rows
        res[op] = question_analysis(data, op)
    R4.mkdir(parents=True, exist_ok=True)
    (R4 / "questions.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def candidate_features(item: dict, cands: list[dict], iid: str, sem: dict, meta: dict) -> dict:
    c = next((x for x in cands if f"{x['model']}_g{x['group'].split('|')[2]}_c{x['index']}" == iid), None)
    e = (c or {}).get("edit") or {}
    alt = item.get("alternate") or ""
    f = {"edit_size": e.get("tokens_added", 0) + e.get("tokens_removed", 0), "len_ratio": e.get("len_ratio", 1.0),
         "minimal_swap": float(e.get("strategy") == "minimal_swap"), "n_edited_sentences": len(e.get("edited_sentences") or []),
         "touches_support": float(bool(e.get("touches_support"))), "new_hedges": float(bool(e.get("new_hedges")))}
    if item["operator"] == "conflict_evidence":
        f["alt_tokens"] = len(DV.toks(alt))
        f["alt_lexical_sim_gold"] = DV.jaccard(DV.content(alt), DV.content(meta["gold_answer"]))
        f["alt_semantic_cos_gold"] = cand_cos(sem, iid) or 0.0
        f["alt_digit_match"] = float(bool(re.search(r"\d", alt)) == bool(re.search(r"\d", meta["gold_answer"])))
    return f


def question_analysis(data: dict, op: str) -> dict:
    prim = PRIMARY[op]
    out = {}
    allrows = data["calib"] + data["valid"]
    # 1. answer-type profile (C + V pooled, exploratory), page-bootstrap CI on the primary measure
    prof = {}
    for t in ANSWER_TYPES:
        rs = [r for r in allrows if r["answer_type"] == t]
        if len(rs) < 5:
            continue
        prof[t] = {"questions": len(rs), **{k: _r(_mean([r["y"][k] for r in rs])) for k in MEASURES[op]},
                   f"{prim}_ci": DV.page_boot([(r["page_id"], r["y"][prim]) for r in rs], lambda xs: st.mean(xs) if xs else None, n=500),
                   "by_reader": {n: _r(_mean([r["y_by_reader"][n] for r in rs])) for n in PANEL}}
    out["answer_type_profile"] = prof
    # 2. univariate associations of continuous features with the primary outcome (pooled; page bootstrap)
    feats = sorted({k for r in allrows for k in r["features"] if not k.startswith("type_")})
    out["feature_associations"] = {}
    for k in feats:
        units = [(r["page_id"], float(r["features"][k]), r["y"][prim]) for r in allrows if r["features"].get(k) is not None]
        if len(units) >= 20 and len({u[1] for u in units}) > 1:
            out["feature_associations"][k] = spearman_ci(units)
    # 3. predictability: question level (between) vs candidate level (within), page-disjoint C -> V and V -> C
    pred = {}
    for tr, te in (("calib", "valid"), ("valid", "calib")):
        fk = sorted({k for r in data[tr] for k in r["features"]})
        Xtr = [[(r["features"].get(k) if r["features"].get(k) is not None else 0.0) for k in fk] for r in data[tr]]
        ytr = [r["y"][prim] for r in data[tr]]
        Xte = [[(r["features"].get(k) if r["features"].get(k) is not None else 0.0) for k in fk] for r in data[te]]
        yte = [r["y"][prim] for r in data[te]]
        f, _ = ridge_fit(Xtr, ytr, lam=10.0)
        p = f(Xte)
        q_entry = {"r2_oos": _r(r2_oos(yte, p, st.mean(ytr))), "spearman": _r(spearman(yte, p)), "n_test": len(yte)}
        # candidate level: deviations from the group mean, from candidate features (within-group signal only)
        ck = sorted({k for r in data[tr] for _, _, cf in r["cand"] for k in cf})

        def dev_rows(rows):
            X, Y, G = [], [], []
            for r in rows:
                m = st.mean(y for _, y, _ in r["cand"])
                fm = {k: st.mean(cf.get(k, 0.0) for _, _, cf in r["cand"]) for k in ck}
                for _, y, cf in r["cand"]:
                    X.append([cf.get(k, 0.0) - fm[k] for k in ck])
                    Y.append(y - m)
                    G.append(r["group_id"])
            return X, Y, G
        Xc, Yc, _ = dev_rows(data[tr])
        Xv, Yv, Gv = dev_rows(data[te])
        fc, _ = ridge_fit(Xc, Yc, lam=10.0)
        pc = fc(Xv)
        # within-group AUC of the candidate model against the binarised panel primary measure
        wins = tot = 0.0
        byg = defaultdict(list)
        for g, y, s in zip(Gv, Yv, pc):
            byg[g].append((y, s))
        for xs in byg.values():
            for (ya, sa), (yb, sb) in itertools.combinations(xs, 2):
                if ya == yb:
                    continue
                hi, lo = ((sa, sb) if ya > yb else (sb, sa))
                wins += 1.0 if hi > lo else 0.5 if hi == lo else 0.0
                tot += 1
        c_entry = {"r2_oos_within": _r(r2_oos(Yv, pc, 0.0)), "within_group_pair_auc": _r(wins / tot) if tot else None,
                   "comparable_pairs": int(tot)}
        # variance shares of the test set: between-question vs within-group
        allv = [y for r in data[te] for _, y, _ in r["cand"]]
        gm = st.mean(allv)
        ss_b = sum(len(r["cand"]) * (st.mean(y for _, y, _ in r["cand"]) - gm) ** 2 for r in data[te])
        ss_t = sum((y - gm) ** 2 for y in allv)
        pred[f"{tr}->{te}"] = {"question_level": q_entry, "candidate_level": c_entry,
                               "between_question_share_of_variance": _r(ss_b / ss_t) if ss_t else None}
    out["predictability"] = pred
    # 4. cross-evaluator consistency of question-level susceptibility vs candidate-level
    cons = {}
    for a, b in itertools.combinations(PANEL, 2):
        qa = [r["y_by_reader"][a] for r in allrows]
        qb = [r["y_by_reader"][b] for r in allrows]
        cons[f"{a}~{b}"] = _r(spearman(qa, qb))
    out["question_level_cross_reader_spearman"] = cons
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["groups", "questions"])
    ap.add_argument("--set", default="calib")
    a = ap.parse_args()
    if a.cmd == "groups":
        cmd_groups(a.set)
        print(R4 / f"learnability_{a.set}.json")
    else:
        cmd_questions()
        print(R4 / "questions.json")


if __name__ == "__main__":
    main()
