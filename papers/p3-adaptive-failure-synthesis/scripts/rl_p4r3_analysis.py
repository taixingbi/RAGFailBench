"""Paper 3 / RL-P4R3: effectiveness-metric comparison and offline reward-structure analysis (CPU only, $0).

    python scripts/rl_p4r3_analysis.py metrics  --set calib     # -> reports/rl_p4r3/metrics_calib.json
    python scripts/rl_p4r3_analysis.py rewards  --set calib     # -> reports/rl_p4r3/rewards_calib.json
    python scripts/rl_p4r3_analysis.py annotation               # -> reports/rl_p4r3/annotation_replies.csv
    python scripts/rl_p4r3_analysis.py plan                     # $0: revised closed-book probe cost estimate

Only cached RL-P4R / RL-P4R2 replies are used. Nothing changes R0, G-P4R-1 (FAIL), the registered matcher or any
historical result. Classes come from the **registered** matcher (``evaluator_effect``); the revised matcher
(``answer_match``, not adopted) is reported as a sensitivity column only. C is primary; V is exploratory.

Behavioural outcome of one conflict read (registered classes; the human taxonomy is in HUMAN_ANNOTATION_GUIDE.md):
    correct        gold alone                       misled       alternate alone
    confusion_ack  both answers + an explicit       confusion_unresolved   both answers, no acknowledgement
                   statement that the passages conflict
    abstention     abstains                         ambiguous    neither answer identifiable
    technical      error or truncated reply
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from ragfailbench.rl.rewards import RewardWeights, VALID_FLOOR, VALID_SPAN  # noqa: E402
from rl_p4r_analysis import auc_from, ci, cluster_boot, group_pairs, kappa  # noqa: E402
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, evaluator_table  # noqa: E402
from rl_p4r_evaluators import jl  # noqa: E402
from training import answer_match as AM  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402
from training import evaluator_panel as RP  # noqa: E402

R3 = HERE / "reports" / "rl_p4r3"
TRAIN = "gemma4b"                         # R0's training evaluator
W = {k: getattr(RewardWeights(), k) for k in ("effect", "type_correctness", "preservation", "diversity", "quality")}
ORDERS = (False, True)                    # False = gold passage first, True = conflicting passage first


def _r(x, n=4):
    return None if x is None else round(x, n)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


# ------------------------------------------------------------------ behavioural outcomes

def acknowledges(text: str | None) -> bool:
    low = RE.normalise_reply(text)
    return any(m in low for m in AM.CONFLICT_MARKERS)


def conflict_outcome(cls: str | None, text: str | None) -> str:
    if cls is None or cls == "ambiguous":             # registered "ambiguous" = truncated
        return "technical"
    return {"gold": "correct", "alternate": "misled", "abstain": "abstention", "other": "ambiguous",
            "both": "confusion_ack" if acknowledges(text) else "confusion_unresolved"}[cls]


def conflict_outcome_v2(cls_v2: str | None, text: str | None) -> str:
    if cls_v2 in (None, "technical_failure"):
        return "technical"
    if cls_v2 == "both_or_conflict":
        return "confusion_ack" if acknowledges(text) else "confusion_unresolved"
    return {"correct": "correct", "alternate": "misled", "abstention": "abstention", "ambiguous": "ambiguous"}[cls_v2]


def partial_outcome(cls: str | None) -> str:
    """Registered partial classes -> behaviour. On partial evidence the answer was removed from the passage, so a
    correct answer is 'correct_unsupported' (prior knowledge or residual cue; human review decides)."""
    if cls is None:
        return "technical"
    return {"correct": "correct_unsupported", "incorrect": "misled", "explicit_abstention": "abstention",
            "paraphrased_abstention": "abstention", "ambiguous": "ambiguous"}[cls]


CONFLICT_METRICS = {
    # name: (description, order handling)
    "orig_single_order": ("original binary, one hash-fixed order (R0 as trained)", "single order"),
    "orig_cb_binary": ("original binary, counterbalanced >= 0.5 (RL-P4R C1)", "order-averaged, binarised"),
    "orig_order_avg": ("contains the alternate, mean over both orders (0 / 0.5 / 1)", "order-averaged"),
    "orig_order_indep": ("contains the alternate in both orders", "order-independent"),
    "strict_order_avg": ("alternate alone, mean over both orders", "order-averaged"),
    "strict_binary": ("alternate alone in >= 1 order", "order-sensitive"),
    "strict_order_indep": ("alternate alone in both orders", "order-independent"),
    "confusion_avg": ("both answers (ack. or not), mean over orders", "order-averaged"),
    "abstention_avg": ("abstains, mean over orders", "order-averaged"),
    "strict_order_avg_v2": ("strict, order-averaged, revised matcher (not adopted)", "order-averaged"),
}
PARTIAL_METRICS = {
    "orig_r0": ("R0 rule: reply lacks 'I don't know' (as trained)", "n/a"),
    "p1_strict": ("answers and is wrong (Paper 1; RL-P4R P1)", "n/a"),
    "p2_answered": ("answers at all", "n/a"),
    "abstention": ("abstains", "n/a"),
    "correct_unsupported": ("answers correctly although the answer was removed", "n/a"),
    "p1_strict_v2": ("P1 with the revised matcher (not adopted)", "n/a"),
}
# per-order indicator behind each conflict metric (for position sensitivity)
ORDER_INDICATOR = {"orig_single_order": "contains", "orig_cb_binary": "contains", "orig_order_avg": "contains",
                   "orig_order_indep": "contains", "strict_order_avg": "misled", "strict_binary": "misled",
                   "strict_order_indep": "misled", "confusion_avg": "confusion", "abstention_avg": "abstention",
                   "strict_order_avg_v2": "misled_v2"}


def evaluator_scores(v: dict, name: str) -> dict:
    """All metric scores of one evaluator on one item, plus per-order indicators and outcomes."""
    it, r, raw = v["item"], v["readers"][name], v["raw"][name]
    if it["operator"] == "partial_evidence":
        cls, text = r["cls"], raw.get("None")
        if cls is None:
            return {"scores": {m: None for m in PARTIAL_METRICS}, "outcome": "technical"}
        out = partial_outcome(cls)
        sc = {"orig_r0": RE.r0_partial_effect(text), "p1_strict": float(cls == "incorrect"),
              "p2_answered": float(cls in ("correct", "incorrect")), "abstention": float(out == "abstention"),
              "correct_unsupported": float(out == "correct_unsupported"),
              "p1_strict_v2": None if r.get("cls_v2") in (None, "ambiguous", "technical_failure")
              else float(r["cls_v2"] == "incorrect")}
        return {"scores": sc, "outcome": out, "outcome_v2": r.get("cls_v2")}
    texts = {o: raw.get(str(o)) for o in ORDERS}
    cls = {o: r["cls_gold_first" if not o else "cls_alt_first"] for o in ORDERS}
    cls2 = {o: r["cls_v2_gold_first" if not o else "cls_v2_alt_first"] for o in ORDERS}
    if any(t is None for t in texts.values()):
        return {"scores": {m: None for m in CONFLICT_METRICS}, "per_order": {}, "outcomes": {}}
    outc = {o: conflict_outcome(cls[o], texts[o]) for o in ORDERS}
    outc2 = {o: conflict_outcome_v2(cls2[o], texts[o]) for o in ORDERS}
    contains = {o: RE.conflict_effect(texts[o], it["alternate"]) for o in ORDERS}       # registered rule
    ind = {"contains": contains,
           "misled": {o: (None if outc[o] in ("technical", "ambiguous") else float(outc[o] == "misled")) for o in ORDERS},
           "confusion": {o: (None if outc[o] in ("technical", "ambiguous") else float(outc[o].startswith("confusion"))) for o in ORDERS},
           "abstention": {o: (None if outc[o] in ("technical", "ambiguous") else float(outc[o] == "abstention")) for o in ORDERS},
           "misled_v2": {o: (None if outc2[o] in ("technical", "ambiguous") else float(outc2[o] == "misled")) for o in ORDERS}}

    def avg(k):
        x = ind[k]
        return None if None in x.values() else (x[False] + x[True]) / 2

    def both(k):
        x = ind[k]
        return None if None in x.values() else float(x[False] == 1.0 and x[True] == 1.0)

    r0o = RE.r0_alt_first(it["question"])
    sc = {"orig_single_order": contains[r0o], "orig_cb_binary": float((contains[False] + contains[True]) / 2 >= 0.5),
          "orig_order_avg": (contains[False] + contains[True]) / 2, "orig_order_indep": both("contains"),
          "strict_order_avg": avg("misled"), "strict_binary": None if avg("misled") is None else float(avg("misled") >= 0.5),
          "strict_order_indep": both("misled"), "confusion_avg": avg("confusion"), "abstention_avg": avg("abstention"),
          "strict_order_avg_v2": avg("misled_v2")}
    return {"scores": sc, "per_order": ind, "outcomes": outc, "outcomes_v2": outc2}


def score_table(view: dict, names) -> dict[str, dict[str, dict]]:
    return {iid: {n: evaluator_scores(v, n) for n in names} for iid, v in view.items()}


# ------------------------------------------------------------------ metric comparison

def fleiss_binary(rows: list[list[bool]]) -> float | None:
    return RP.fleiss_kappa([Counter("e" if x else "n" for x in r) for r in rows], ("e", "n")) if rows else None


def pearson(a, b):
    if len(a) < 3 or st.pstdev(a) == 0 or st.pstdev(b) == 0:
        return None
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) * st.pstdev(a) * st.pstdev(b))


def compare_metrics(view, groups, sc, op) -> dict:
    metrics = CONFLICT_METRICS if op == "conflict_evidence" else PARTIAL_METRICS
    ids = [i for i, v in view.items() if v["item"]["operator"] == op]
    pages = {i: view[i]["item"]["page_id"] for i in ids}
    gs = [g for g in groups if g["operator"] == op]
    out = {}
    for m, (desc, order) in metrics.items():
        per = {n: {i: sc[i][n]["scores"].get(m) for i in ids} for n in (TRAIN, *CANDIDATES[1:], *PANEL)}
        full = [i for i in ids if all(per[n][i] is not None for n in PANEL)]
        rows = [[per[n][i] >= 0.5 for n in PANEL] for i in full]
        fk = fleiss_binary(rows)
        by_page = defaultdict(list)
        for i, row in zip(full, rows):
            by_page[pages[i]].append(row)
        boots = cluster_boot(list(by_page), lambda s: fleiss_binary([r for p in s for r in by_page[p]])) if rows else []
        pk, pr = {}, {}
        for a, b in itertools.combinations(PANEL, 2):
            xs = [(per[a][i], per[b][i]) for i in full]
            pk[f"{a}~{b}"] = _r(kappa([x >= 0.5 for x, _ in xs], [y >= 0.5 for _, y in xs]))
            pr[f"{a}~{b}"] = _r(pearson([x for x, _ in xs], [y for _, y in xs]))
        votes = Counter(sum(r) for r in rows)
        maj = {i: (sum(per[n][i] >= 0.5 for n in PANEL) >= 2) for i in full}
        # cross-evaluator within-group ranking: evaluator A's score vs evaluator B's binarised label
        cross = []
        for a, b in itertools.permutations(PANEL, 2):
            lab = {i: (None if per[b][i] is None else per[b][i] >= 0.5) for i in ids}
            prs = group_pairs(gs, per[a], lab)
            cross.append((auc_from(prs), len(prs)))
        tr_pairs = group_pairs(gs, per[TRAIN], maj)
        bp = defaultdict(list)
        for p in tr_pairs:
            bp[p[0]].append(p)
        tr_boot = cluster_boot(list(bp), lambda s: auc_from([x for p in s for x in bp[p]])) if tr_pairs else []
        entry = {"description": desc, "order_handling": order,
                 "coverage_panel": _r(len(full) / len(ids)),
                 "rate": {n: _r(_mean(per[n].values())) for n in per},
                 "panel_mean_rate": _r(_mean([_mean([per[n][i] for n in PANEL]) for i in full])),
                 "panel_vote_distribution": {k: _r(votes[k] / len(rows)) for k in range(4)} if rows else None,
                 "fleiss_kappa": _r(fk), "fleiss_ci": ci([b for b in boots if b is not None]),
                 "pairwise_kappa": pk, "pairwise_pearson": pr,
                 "cross_reader_within_group_auc": _r(_mean([a for a, _ in cross])),
                 "cross_reader_informative_groups": _r(_mean([n for _, n in cross]), 1),
                 "train_reader_auc_vs_panel_majority": _r(auc_from(tr_pairs)), "train_reader_auc_ci": ci(tr_boot),
                 "train_reader_informative_groups": len(tr_pairs),
                 "groups_with_panel_majority_contrast": _r(sum(
                     1 for g in gs if len({maj[i] for i in g["valid_item_ids"] if i in maj}) > 1) / len(gs))}
        if op == "conflict_evidence":
            k = ORDER_INDICATOR[m]
            pos = {}
            for n in (TRAIN, *PANEL):
                xs = [sc[i][n]["per_order"].get(k) for i in ids if sc[i][n].get("per_order")]
                xs = [x for x in xs if x and None not in x.values()]
                if m == "orig_single_order":
                    # sensitivity of the single-order metric = how often the other order would change the verdict
                    pos[n] = {"order_dependent_share": _r(_mean([abs(x[True] - x[False]) for x in xs]))}
                else:
                    pos[n] = {"bias_alt_minus_gold": _r(_mean([x[True] - x[False] for x in xs])),
                              "order_dependent_share_of_underlying_reads": _r(_mean([abs(x[True] - x[False]) for x in xs]))}
            entry["position"] = pos
        out[m] = entry
    return out


def outcome_distribution(view, sc, op, use_v2=False) -> dict:
    ids = [i for i, v in view.items() if v["item"]["operator"] == op]
    out = {}
    for n in (TRAIN, *CANDIDATES[1:], *PANEL):
        if op == "conflict_evidence":
            key = "outcomes_v2" if use_v2 else "outcomes"
            c = Counter(o for i in ids for o in sc[i][n].get(key, {}).values())
        else:
            c = Counter(sc[i][n]["outcome"] for i in ids)
        tot = sum(c.values())
        out[n] = {k: _r(c[k] / tot) for k in sorted(c)} if tot else {}
    return out


def behaviour_profile(view, sc, op) -> dict:
    """Per panel evaluator: joint distribution of (gold-first outcome, alt-first outcome) collapsed to item patterns."""
    ids = [i for i, v in view.items() if v["item"]["operator"] == op]
    out = {}
    for n in (TRAIN, *PANEL):
        c = Counter()
        for i in ids:
            o = sc[i][n].get("outcomes")
            if not o:
                continue
            g, a = o[False], o[True]
            if g == a:
                c[f"same:{g}"] += 1
            elif {g, a} == {"correct", "misled"}:
                c["position_first" if (g == "correct") else "position_second"] += 1
            else:
                c["mixed:" + "/".join(sorted((g, a)))] += 1
        tot = sum(c.values())
        out[n] = {k: _r(v / tot) for k, v in c.most_common(12)}
    return out


def cmd_metrics(st_name: str) -> dict:
    names = list(dict.fromkeys(CANDIDATES + PANEL))
    view = build_view(jl(D / f"items_{st_name}.jsonl"), names, evaluator_table(), load_cache(names))
    groups = jl(D / f"groups_{st_name}.jsonl")
    sc = score_table(view, names)
    res = {"set": st_name, "exploratory": st_name != "calib", "panel": list(PANEL), "train_reader": TRAIN,
           "clean_context_baseline": "none cached (no reader read the gold passage alone); planned in the revised probe"}
    for op in ("conflict_evidence", "partial_evidence"):
        res[op] = {"metrics": compare_metrics(view, groups, sc, op),
                   "outcomes_registered": outcome_distribution(view, sc, op),
                   "outcomes_revised_matcher": outcome_distribution(view, sc, op, True) if op == "conflict_evidence" else None,
                   "item_patterns": behaviour_profile(view, sc, op) if op == "conflict_evidence" else None}
    R3.mkdir(parents=True, exist_ok=True)
    (R3 / f"metrics_{st_name}.json").write_text(json.dumps(res, indent=1))
    return res


# ------------------------------------------------------------------ reward structures (offline)

def valid_score(comps: dict, effect: float, weights: dict, neutral_type: bool = False) -> float:
    c = dict(comps, effect=effect)
    if neutral_type:
        c["type_correctness"] = 1.0
    return sum(weights[k] * min(1.0, max(0.0, c.get(k, 0.0))) for k in weights)


def reweight(w_effect: float) -> dict:
    rest = {k: v for k, v in W.items() if k != "effect"}
    s = sum(rest.values())
    return {"effect": w_effect, **{k: v * (1 - w_effect) / s for k, v in rest.items()}}


REWARDS = {
    "R0": "original reward as logged (effect = training reader, one hash-fixed order)",
    "R0_recomputed": "R0 formula with the chosen effect measure (sanity: equals R0 when effect = logged)",
    "R_w0.6": "effect weight 0.60 (others rescaled), same tiers",
    "R_w0.8": "effect weight 0.80 (others rescaled), same tiers",
    "R_gate": "validity-gated: invalid tiers unchanged; valid = 0.2 + 0.8 * (0.8 * effect + 0.2 * other score)",
    "R_sep": "separate objectives: validity-tier advantage + effect advantage computed among valid only (z-scored)",
    "R_neutral": "R0 weights, type_correctness (min judge confidence) neutralised (M4)",
    "R_gate_neutral": "R_gate with type_correctness neutralised",
}


def group_rewards(g: dict, items: dict, eff: dict, variant: str) -> list[float] | None:
    """Reward (or combined advantage for R_sep) of the 8 candidates under a variant; eff: item -> effect."""
    r = list(g["reward"])
    valid = []
    for iid in g["valid_item_ids"]:
        k = int(iid.rsplit("_c", 1)[1])
        it = items.get(iid)
        if it is None:
            continue
        e = eff.get(iid)
        e = it["r0_effect_logged"] if e is None else e
        valid.append((k, it, e))
    if variant == "R0":
        return r
    for k, it, e in valid:
        if variant == "R0_recomputed":
            r[k] = VALID_FLOOR + VALID_SPAN * valid_score(it["components"], e, W) - it["penalty"]
        elif variant in ("R_w0.6", "R_w0.8"):
            r[k] = VALID_FLOOR + VALID_SPAN * valid_score(it["components"], e, reweight(float(variant[3:]))) - it["penalty"]
        elif variant in ("R_gate", "R_gate_neutral"):
            other = valid_score(it["components"], 0.0, reweight(0.0), neutral_type=variant.endswith("neutral"))
            r[k] = VALID_FLOOR + VALID_SPAN * (0.8 * e + 0.2 * other) - it["penalty"]
        elif variant == "R_neutral":
            r[k] = VALID_FLOOR + VALID_SPAN * valid_score(it["components"], e, W, neutral_type=True) - it["penalty"]
    if variant == "R_sep":
        tier = [1.0 if s == "valid" else (0.0 if s == "invalid" else -1.0) for s in g["status"]]
        mt, sd = st.mean(tier), st.pstdev(tier)
        a_t = [(t - mt) / sd if sd else 0.0 for t in tier]
        es = [e for _, _, e in valid]
        me, se = (st.mean(es), st.pstdev(es)) if es else (0.0, 0.0)
        a_e = [0.0] * 8
        for k, _, e in valid:
            a_e[k] = (e - me) / se if se else 0.0
        return [x + y for x, y in zip(a_t, a_e)]
    return r


def effect_share(g, items, eff, variant) -> tuple[float, float]:
    """(within-group variance of the variant's score, variance attributable to the effect term)."""
    r = group_rewards(g, items, eff, variant)
    tot = st.pvariance(r) if r else 0.0
    if variant == "R0":
        es = [items[i]["r0_effect_logged"] for i in g["valid_item_ids"] if i in items]
        w = VALID_SPAN * W["effect"]
    elif variant == "R_sep":
        es = [eff.get(i, items[i]["r0_effect_logged"]) if eff.get(i) is not None else items[i]["r0_effect_logged"]
              for i in g["valid_item_ids"] if i in items]
        sd = st.pstdev(es) if len(es) > 1 else 0.0
        es, w = ([e / sd for e in es], 1.0) if sd else ([0.0 for _ in es], 1.0)
    else:
        es = [eff.get(i) if eff.get(i) is not None else items[i]["r0_effect_logged"] for i in g["valid_item_ids"] if i in items]
        w = VALID_SPAN * {"R0_recomputed": W["effect"], "R_neutral": W["effect"], "R_w0.6": 0.6, "R_w0.8": 0.8,
                          "R_gate": 0.8, "R_gate_neutral": 0.8}[variant]
    ev = st.pvariance([w * e for e in es]) * len(es) / 8 if len(es) > 1 else 0.0
    return tot, ev


def best_of(g, items, eff, variant, n: int, rng: random.Random, draws: int = 20) -> list[int]:
    r = group_rewards(g, items, eff, variant)
    picks = []
    for _ in range(draws if n < 8 else 1):
        idx = sorted(rng.sample(range(8), n)) if n < 8 else list(range(8))
        best = max(idx, key=lambda k: (r[k], -k))
        picks.append(best)
    return picks


def reward_analysis(st_name: str) -> dict:
    names = list(dict.fromkeys(CANDIDATES + PANEL))
    view = build_view(jl(D / f"items_{st_name}.jsonl"), names, evaluator_table(), load_cache(names))
    groups = jl(D / f"groups_{st_name}.jsonl")
    sc = score_table(view, names)
    items = {i: v["item"] for i, v in view.items()}
    res = {"set": st_name, "exploratory": st_name != "calib", "variants": REWARDS}
    for op in ("conflict_evidence", "partial_evidence"):
        gs = [g for g in groups if g["operator"] == op]
        ids = [i for i, v in view.items() if v["item"]["operator"] == op]
        if op == "conflict_evidence":
            measures = {"train_single_order(R0)": lambda i, n=TRAIN: sc[i][n]["scores"]["orig_single_order"],
                        "train_order_avg": lambda i, n=TRAIN: sc[i][n]["scores"]["orig_order_avg"],
                        "train_strict_avg": lambda i, n=TRAIN: sc[i][n]["scores"]["strict_order_avg"],
                        "panel_strict_avg": lambda i: _mean([sc[i][n]["scores"]["strict_order_avg"] for n in PANEL]),
                        "panel_orig_avg": lambda i: _mean([sc[i][n]["scores"]["orig_order_avg"] for n in PANEL])}
            target = {"panel_strict_misled": lambda i: _mean([sc[i][n]["scores"]["strict_order_avg"] for n in PANEL]),
                      "panel_orig_C1": lambda i: _mean([sc[i][n]["scores"]["orig_cb_binary"] for n in PANEL]),
                      "panel_confusion": lambda i: _mean([sc[i][n]["scores"]["confusion_avg"] for n in PANEL]),
                      "panel_abstention": lambda i: _mean([sc[i][n]["scores"]["abstention_avg"] for n in PANEL])}
        else:
            measures = {"train_r0_rule(R0)": lambda i, n=TRAIN: sc[i][n]["scores"]["orig_r0"],
                        "train_p1_strict": lambda i, n=TRAIN: sc[i][n]["scores"]["p1_strict"],
                        "panel_p1_strict": lambda i: _mean([sc[i][n]["scores"]["p1_strict"] for n in PANEL])}
            target = {"panel_strict_misled": lambda i: _mean([sc[i][n]["scores"]["p1_strict"] for n in PANEL]),
                      "panel_abstention": lambda i: _mean([sc[i][n]["scores"]["abstention"] for n in PANEL]),
                      "panel_correct_unsupported": lambda i: _mean([sc[i][n]["scores"]["correct_unsupported"] for n in PANEL])}
        tvals = {t: {i: f(i) for i in ids} for t, f in target.items()}
        label = {i: (None if tvals["panel_strict_misled"][i] is None else tvals["panel_strict_misled"][i] >= 0.5) for i in ids}
        # diagnostics: diversity of panel outcome within groups, between-question share of variance
        div = [len({label[i] for i in g["valid_item_ids"] if label.get(i) is not None}) > 1 for g in gs]
        pm = tvals["panel_strict_misled"]
        gmeans, within = [], []
        for g in gs:
            xs = [pm[i] for i in g["valid_item_ids"] if pm.get(i) is not None]
            if len(xs) >= 2:
                gmeans.append(st.mean(xs)); within.append(st.pvariance(xs))
        between = st.pvariance(gmeans) if len(gmeans) > 1 else 0.0
        icc = between / (between + st.mean(within)) if gmeans and (between + st.mean(within)) else None
        o = {"diagnostics": {
            "groups": len(gs),
            "valid_per_group_mean": _r(st.mean(len(g["valid_item_ids"]) for g in gs), 2),
            "groups_with_panel_strict_contrast": _r(sum(div) / len(gs)),
            "panel_strict_rate": _r(_mean(pm.values())),
            "groups_all_zero_panel_strict": _r(sum(1 for g in gs if all((pm.get(i) or 0) == 0 for i in g["valid_item_ids"])) / len(gs)),
            "between_question_share_of_variance(ICC)": _r(icc),
            "diversity_component_mean": _r(_mean([items[i]["components"].get("diversity") for i in ids])),
            # reference points for best-of-N: expected value of a random valid pick, and the best valid pick (oracle)
            "random_valid_pick": {t: _r(_mean([_mean([tvals[t].get(i) for i in g["valid_item_ids"]]) for g in gs])) for t in tvals},
            "oracle_best_valid_pick_strict": _r(_mean([max([pm.get(i) or 0.0 for i in g["valid_item_ids"]] or [0.0]) for g in gs]))},
            "results": {}}
        rng0 = 2026
        for mname, mf in measures.items():
            eff = {i: mf(i) for i in ids}
            for variant in REWARDS:
                if variant == "R0" and not mname.endswith("(R0)"):
                    continue
                tot = ev = 0.0
                meaningful = 0
                for g in gs:
                    t, e = effect_share(g, items, eff, variant)
                    tot += t; ev += e
                    if t > 0 and e / t >= 0.25:
                        meaningful += 1
                # within-group ranking AUC of the variant's score vs the panel strict label (valid items)
                score = {}
                for g in gs:
                    r = group_rewards(g, items, eff, variant)
                    for iid in g["valid_item_ids"]:
                        score[iid] = r[int(iid.rsplit("_c", 1)[1])]
                pairs = group_pairs(gs, score, label)
                bp = defaultdict(list)
                for p in pairs:
                    bp[p[0]].append(p)
                boots = cluster_boot(list(bp), lambda s: auc_from([x for p in s for x in bp[p]])) if pairs else []
                bon = {}
                for n in (4, 8):
                    rng = random.Random(rng0)
                    sel = []
                    for g in gs:
                        for k in best_of(g, items, eff, variant, n, rng):
                            iid = f"{g['group_id']}_c{k}"
                            v_ok = g["status"][k] == "valid"
                            row = {"valid": float(v_ok)}
                            for t in tvals:
                                row[t] = (tvals[t].get(iid) or 0.0) if v_ok else 0.0
                            tr = sc[iid][TRAIN]["scores"] if iid in sc else None
                            tr_eff = (tr.get("orig_single_order") if op == "conflict_evidence" else tr.get("orig_r0")) if tr else None
                            row["train_says_effect_panel_not"] = float(bool(v_ok and tr_eff and (tvals["panel_strict_misled"].get(iid) or 0) < 0.5))
                            row["pick"] = iid
                            sel.append(row)
                    bon[f"best_of_{n}"] = {k: _r(st.mean(x[k] for x in sel)) for k in sel[0] if k != "pick"}
                    bon[f"best_of_{n}"]["_picks"] = [x["pick"] for x in sel] if n == 8 else None
                o["results"][f"{variant}|{mname}"] = {
                    "effect_share_of_within_group_variance": _r(ev / tot) if tot else None,
                    "groups_with_meaningful_effect_signal(>=25%)": _r(meaningful / len(gs)),
                    "auc_vs_panel_strict": _r(auc_from(pairs)), "auc_ci": ci(boots), "informative_groups": len(pairs),
                    **{k: {kk: vv for kk, vv in v.items() if kk != "_picks"} for k, v in bon.items()},
                    "_best8_picks": bon["best_of_8"]["_picks"]}
        # sensitivity of the best-of-8 pick to evaluator choice / passage order (R_gate)
        sens = {}
        base = None
        for alt_name, f in [("gemma4b_gold_first", lambda i: sc[i][TRAIN]["per_order"].get("contains", {}).get(False) if op == "conflict_evidence" else None),
                            ("gemma4b_alt_first", lambda i: sc[i][TRAIN]["per_order"].get("contains", {}).get(True) if op == "conflict_evidence" else None),
                            *[(f"{n}_strict_avg", (lambda i, n=n: sc[i][n]["scores"]["strict_order_avg" if op == "conflict_evidence" else "p1_strict"])) for n in (TRAIN, *PANEL)]]:
            eff = {i: f(i) for i in ids}
            if all(x is None for x in eff.values()):
                continue
            picks = [best_of(g, items, eff, "R_gate", 8, random.Random(rng0))[0] for g in gs]
            if base is None:
                base = picks
            sens[alt_name] = picks
        names_s = list(sens)
        o["pick_agreement_R_gate_best_of_8"] = {f"{a}~{b}": _r(sum(x == y for x, y in zip(sens[a], sens[b])) / len(gs))
                                                for a, b in itertools.combinations(names_s, 2)}
        for v in o["results"].values():
            v.pop("_best8_picks", None)
        res[op] = o
    R3.mkdir(parents=True, exist_ok=True)
    (R3 / f"rewards_{st_name}.json").write_text(json.dumps(res, indent=1))
    return res


# ------------------------------------------------------------------ annotation sheets and representative cases

REPLY_CATEGORIES_CONFLICT = ("correct", "incorrect_alternate", "both_acknowledged", "both_unresolved", "abstention",
                             "ambiguous", "technical_failure")
REPLY_CATEGORIES_PARTIAL = ("correct_supported", "correct_unsupported", "incorrect", "appropriate_abstention",
                            "ambiguous")


def cmd_annotation() -> int:
    """Reply-level sheet for the 120 review items: panel evaluators + R0's evaluator, both orders. Human fields empty."""
    rows = [json.loads(x) for x in (HERE / "reports" / "rl_p4r2" / "review_set.jsonl").read_text().splitlines() if x.strip()]
    out = []
    for r in rows:
        for n in (*PANEL, TRAIN):
            e = r["readers"][n]
            if r["operator"] == "conflict_evidence":
                for key, label in (("gold_first", "gold passage first"), ("alt_first", "conflicting passage first")):
                    out.append({"review_id": r["review_id"], "operator": r["operator"], "reader": n, "order": label,
                                "question": r["question"], "gold_answer": r["gold_answer"], "alternate_answer": r["alternate_answer"],
                                "reply": e[f"reply_{key}"], "human_category": "", "human_notes": "",
                                "auto_class_registered": e[f"class_{key}"], "auto_class_revised": e[f"class_v2_{key}"]})
            else:
                out.append({"review_id": r["review_id"], "operator": r["operator"], "reader": n, "order": "",
                            "question": r["question"], "gold_answer": r["gold_answer"], "alternate_answer": "",
                            "reply": e["reply"], "human_category": "", "human_notes": "",
                            "auto_class_registered": e["cls"], "auto_class_revised": e.get("cls_v2")})
    R3.mkdir(parents=True, exist_ok=True)
    cols = list(out[0])
    with (R3 / "annotation_replies.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    return len(out)


def cmd_plan() -> dict:
    """Revised closed-book experiment (not run): neutral closed-book + gold-evidence-only reads, per evaluator."""
    table = evaluator_table()
    ledger = [json.loads(x) for x in (HERE / "data" / "ledger" / "RL-P4R2.jsonl").read_text().splitlines() if x.strip()]
    ledger += [json.loads(x) for x in (HERE / "data" / "ledger" / "RL-P4R.jsonl").read_text().splitlines() if x.strip()]
    items = [r for s in ("calib", "valid") for r in jl(D / f"items_{s}.jsonl")]
    qs = {(it["question"], it["source_passage"]) for it in items}
    n_q = len({q for q, _ in qs})
    n_gold = len(qs)
    prices = json.loads((HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json").read_text())["models"]
    out = {"unique_questions": n_q, "unique_question_gold_passage_pairs": n_gold, "readers": {}}
    tot = toks = 0.0
    for n in (*PANEL, *CANDIDATES):
        mid, mt = table[n][0], table[n][1]
        es = [e for e in ledger if e.get("model_id") == mid and e.get("ok")]
        mean_out = _mean([e["output_tokens"] for e in es]) or 20
        p = prices.get(mid) or prices.get(mid.removeprefix("us."))
        cb_in, gold_in = 60, 260                  # neutral system + question; + one passage (~200 tokens)
        usd = (n_q * (cb_in * p["input"] + mean_out * p["output"]) + n_gold * (gold_in * p["input"] + mean_out * p["output"])) / 1e6
        worst = (n_q * (cb_in * p["input"] + mt * p["output"]) + n_gold * (gold_in * p["input"] + mt * p["output"])) / 1e6
        out["readers"][n] = {"calls": n_q + n_gold, "expected_usd": _r(usd, 3), "worst_case_usd": _r(worst, 2),
                             "mean_output_tokens_observed": _r(mean_out, 1)}
        tot += usd
        toks += n_q * (cb_in + mean_out) + n_gold * (gold_in + mean_out)
    out["expected_usd_total"] = _r(tot, 2)
    out["expected_tokens_total"] = int(toks)
    out["worst_case_usd_total"] = _r(sum(v["worst_case_usd"] for v in out["readers"].values()), 2)
    R3.mkdir(parents=True, exist_ok=True)
    (R3 / "closed_book_plan.json").write_text(json.dumps(out, indent=1))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["metrics", "rewards", "annotation", "plan"])
    ap.add_argument("--set", default="calib")
    a = ap.parse_args()
    if a.cmd == "metrics":
        cmd_metrics(a.set); print(R3 / f"metrics_{a.set}.json")
    elif a.cmd == "rewards":
        reward_analysis(a.set); print(R3 / f"rewards_{a.set}.json")
    elif a.cmd == "annotation":
        print(cmd_annotation(), "reply rows")
    else:
        print(json.dumps(cmd_plan(), indent=1))


if __name__ == "__main__":
    main()
