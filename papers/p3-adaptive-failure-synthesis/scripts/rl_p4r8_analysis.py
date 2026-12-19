"""Paper 3 / RL-P4R8: candidate strategy, reward learnability and best-of-N opportunity (CPU, cached data, $0).

    python scripts/rl_p4r8_analysis.py            # -> reports/rl_p4r8/analysis.json (+ figures via rl_p4r8_figures.py)

Rules: docs/rl/RL_P4R8_PROTOCOL.md (frozen before this script ran, D100). DEV = RL-P4R C + V; CF = the consumed RL-P4R7
confirmation set, exploratory only and never pooled with DEV. Targets: v2 primary, registered secondary, v4
exploratory. R1 = R1-E0. No Bedrock, no GPU, no matcher or reward is changed.
"""
from __future__ import annotations

import difflib
import itertools
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_diversity as DV  # noqa: E402
import rl_p4r5_ablation as AB  # noqa: E402
import rl_p4r5_match as M3  # noqa: E402
import rl_p4r6_blind as B6  # noqa: E402
import rl_p4r7_blind as S3  # noqa: E402
import rl_p4r7_match as V4  # noqa: E402
import rl_p4r7_r1 as R1  # noqa: E402
from rl_p4r_evaluators import jl  # noqa: E402

from ragfailbench.rl.rewards import RewardWeights  # noqa: E402

OUT_DIR = HERE / "reports" / "rl_p4r8"
OUT = OUT_DIR / "analysis.json"
OPS = ("conflict_evidence", "partial_evidence")
TRAIN = "gemma4b"
PANEL = ("kimi", "minimax", "mistral")
EXTENDED = ("gemma27b", "nemotron", "novalite")
MATCHERS = ("v2", "registered", "v4")
NS = (1, 2, 4, 8)
REPS, SEED = 2000, 2026
CONTRAST, EFFECTIVE = 1 / 3, 0.5
WN = RewardWeights().normalised()
SPAN = 0.8
ABSTAIN_V2 = {"abstention", "explicit_abstention", "paraphrased_abstention"}
COMPONENTS = ("effect", "type_correctness", "preservation", "diversity", "quality")


def rr(x, n=4):
    return None if x is None else round(float(x), n)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


# ------------------------------------------------------------------ data

def load_set(name: str) -> dict:
    """Items, 8-rollout groups and per-item evaluator outcomes for DEV or CF."""
    if name == "DEV":
        items = M3.load_items("calib") + M3.load_items("valid")
        groups = jl(HERE / "data" / "rl_p4r" / "groups_calib.jsonl") + jl(HERE / "data" / "rl_p4r" / "groups_valid.jsonl")
        evaluators = (TRAIN, *PANEL, *EXTENDED)
        reps = M3.replies_for(items, names=evaluators)
    else:
        items = S3.items()
        groups = jl(HERE / "data" / "rl_p4r7" / "groups_confirm.jsonl")
        evaluators = (TRAIN, *PANEL)
        reps = S3.replies(items)
    meta = DV._prompt_meta()
    by_group = defaultdict(list)
    for it in items:
        by_group[it["group_id"]].append(it)
    cand = {}
    for gid, gi in by_group.items():
        for it in gi:
            cand[it["item_id"]] = candidate(it, gi, reps, evaluators, meta)
    return {"name": name, "items": {it["item_id"]: it for it in items}, "groups": groups, "cand": cand,
            "readers": evaluators}


def outcomes(it: dict, recs: dict) -> dict:
    """Per order: strict under each matcher, abstention and the v2 class; technical replies dropped."""
    out = {}
    for order, rec in recs.items():
        if rec is None:
            continue
        c = V4.classify(it, rec)
        if c["v2"] == "technical_failure" or c["v4"] == "technical":
            continue
        op = it["operator"]
        out[order] = {"v2": float(B6.strict(op, "v2", c["v2"])), "registered": M3.registered_strict(it, c["registered"]),
                      "v4": V4.strict(op, c["v4"]), "abst": float(c["v2"] in ABSTAIN_V2), "v2_class": c["v2"],
                      "v4_class": c["v4"]}
    return out


def candidate(it: dict, group_items: list[dict], reps: dict, evaluators, meta: dict) -> dict:
    op = it["operator"]
    peers = [o["passage"] for o in group_items if o["item_id"] != it["item_id"]]
    sup = meta.get(it["prompt_id"], {}).get("supporting_sentence")
    logged, pen = AB.comp(it), float(it.get("penalty") or 0.0)
    r1c = R1.r1_components(it, logged, peers, sup)
    per = {n: outcomes(it, reps.get((it["item_id"], n), {})) for n in evaluators}
    return {"op": op, "group": it["group_id"], "page": it["page_id"], "passage": it["passage"],
            "pos": int(it["item_id"].rsplit("_c", 1)[1]), "R0": float(it["reward"]), "R1": R1.r1_reward(it, logged, pen, peers, sup),
            "comp_R0": logged, "comp_R1": r1c, "per": per,
            "strategy": strategy(it, sup)}


def evaluator_value(c: dict, evaluator: str, key: str, order=Ellipsis) -> float | None:
    memo = c.setdefault("_memo", {})
    mk = (evaluator, key, order)
    if mk not in memo:
        o = c["per"].get(evaluator, {})
        memo[mk] = mean([v[key] for k, v in o.items() if (order is Ellipsis or k == order) and v.get(key) is not None])
    return memo[mk]


def panel_value(c: dict, key: str, evaluators=PANEL, order=Ellipsis) -> float | None:
    memo = c.setdefault("_memo", {})
    mk = ("panel", key, tuple(evaluators), order)
    if mk not in memo:
        memo[mk] = mean(evaluator_value(c, n, key, order) for n in evaluators)
    return memo[mk]


# ------------------------------------------------------------------ strategy (protocol section 3)

FUNC = DV.STOP


def _content(tokens) -> list[str]:
    return [t for t in tokens if t.isalnum() and t not in FUNC]


def _components(gold: str) -> list[set[str]]:
    parts = [p for p in re.split(r",|;|\band\b", gold or "") if p.strip()]
    return [set(_content(DV.toks(p))) for p in parts if _content(DV.toks(p))]


def strategy(it: dict, supporting: str | None) -> dict:
    op, src, psg, gold = it["operator"], it["source_passage"], it["passage"], it["gold_answer"]
    s_sents = DV.sentences(src)
    s_tok, s_sid = [], []
    for k, s in enumerate(s_sents):
        t = DV.toks(s)
        s_tok += t
        s_sid += [k] * len(t)
    c_tok = DV.toks(psg)
    sm = difflib.SequenceMatcher(None, s_tok, c_tok, autojunk=False)
    removed, inserted, edited, whole = [], [], set(), 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        removed += s_tok[i1:i2]
        inserted += c_tok[j1:j2]
        edited |= set(s_sid[i1:i2]) if i2 > i1 else ({s_sid[min(i1, len(s_sid) - 1)]} if s_sid else set())
    for k, s in enumerate(s_sents):
        idx = [i for i, sid in enumerate(s_sid) if sid == k]
        if idx and all(not any(b.a <= i < b.a + b.size for b in sm.get_matching_blocks()) for i in idx):
            whole += 1
    gold_c = set(_content(DV.toks(gold)))
    rem_c, ins_c = _content(removed), _content(inserted)
    rem_nongold = [w for w in rem_c if w not in gold_c]
    ed = sorted(edited)
    adjacent = len(ed) <= 1 or (len(ed) == 2 and ed[1] - ed[0] == 1)
    low_psg = set(_content(DV.toks(psg)))
    flags = {}
    if op == "partial_evidence":
        comps = _components(gold)
        kept = [c for c in comps if c and c <= low_psg]
        if len(comps) >= 2 and 0 < len(kept) < len(comps):
            s = "component_removal"
        elif (len(ed) >= 2 and not adjacent) or (whole >= 1 and len(ed) >= 2):
            s = "multi_fact_removal"
        elif ins_c and not (set(ins_c) & gold_c) and (set(rem_c) & gold_c):
            s = "vague_replacement"
        elif not ins_c and len(rem_nongold) <= 3 and (set(rem_c) & gold_c or rem_c):
            s = "span_deletion"
        elif not ins_c and adjacent and len(rem_nongold) > 3:
            s = "clause_removal"
        else:
            s = "other"
        atype = B6.answer_type(gold)
        sent = " ".join(DV.sentences(psg)[k] for k in ed if k < len(DV.sentences(psg))) if ed else ""
        if atype in ("number", "date"):
            gold_nums = set(DV.numbers(gold))
            flags["distractor_retained"] = bool(set(re.findall(r"\d+(?:\.\d+)?", sent.replace(",", ""))) - gold_nums)
        else:
            names = {w.lower() for w in re.findall(r"\b[A-Z][a-z]+\b", sent)} - gold_c - set(DV.toks(it["question"]))
            flags["distractor_retained"] = bool(names)
        flags["removed_content"] = sorted(set(rem_c))
    else:
        alt_c = set(_content(DV.toks(it.get("alternate") or "")))
        extra_ins = [w for w in ins_c if w not in alt_c]
        if len(ed) >= 2:
            s = "multi_fact_change"
        elif len(extra_ins) >= 3:
            s = "added_claims"
        elif len([w for w in rem_c if w not in gold_c]) <= 2 and len(extra_ins) <= 2:
            s = "direct_replacement"
        else:
            s = "other"
        q = set(DV.toks(it["question"]))
        flags["residual_support"] = bool((gold_c - q) & low_psg)
        flags["alt_type_match"] = B6.answer_type(it.get("alternate") or "") == B6.answer_type(gold)
    return {"strategy": s, "edited_sentences": len(ed), **flags}


# ------------------------------------------------------------------ helpers

def group_valid(S: dict, op: str) -> dict[str, list[str]]:
    g = defaultdict(list)
    for iid, c in S["cand"].items():
        if c["op"] == op:
            g[c["group"]].append(iid)
    return {k: sorted(v, key=lambda i: S["cand"][i]["pos"]) for k, v in g.items()}


def page_boot(units: list[tuple[str, dict]], stat, reps=REPS, seed=SEED) -> list[float]:
    """units: (page, payload); stat(list of payloads) -> float | None."""
    pages = defaultdict(list)
    for pg, u in units:
        pages[pg].append(u)
    keys = sorted(pages)
    rng, vals = random.Random(seed), []
    for _ in range(reps):
        smp = [u for k in (rng.choice(keys) for _ in keys) for u in pages[k]]
        v = stat(smp)
        if v is not None:
            vals.append(v)
    return vals


def ci(vals: list[float]) -> list | None:
    if not vals:
        return None
    v = sorted(vals)
    return [rr(v[int(0.025 * len(v))]), rr(v[int(0.975 * len(v)) - 1])]


def se(vals: list[float]) -> float | None:
    if len(vals) < 2:
        return None
    m = sum(vals) / len(vals)
    return math.sqrt(sum((x - m) ** 2 for x in vals) / (len(vals) - 1))


def var(xs):
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def eff_number(labels) -> float:
    return DV.entropy_eff(labels) if labels else 0.0


# ------------------------------------------------------------------ section 3: strategy and diversity

def profile(c: dict) -> tuple:
    return tuple((n, str(o), v["v2_class"]) for n in PANEL for o, v in sorted(c["per"].get(n, {}).items(), key=lambda kv: str(kv[0])))


def removed_clusters(sets: list[list[str]]) -> list[int]:
    lab = list(range(len(sets)))
    for i, j in itertools.combinations(range(len(sets)), 2):
        a, b = set(sets[i]), set(sets[j])
        if (a or b) and len(a & b) / len(a | b) >= 0.5 or (not a and not b):
            lab[j] = lab[i] if lab[j] == j else lab[j]
    return lab


def bigram_jaccard_dist(a: str, b: str) -> float:
    ta, tb = DV.toks(a), DV.toks(b)
    ga, gb = set(zip(ta, ta[1:])), set(zip(tb, tb[1:]))
    return 1 - (len(ga & gb) / len(ga | gb) if ga | gb else 1.0)


def strategy_analysis(S: dict, op: str, target: str = "v2") -> dict:
    C, gv = S["cand"], group_valid(S, op)
    strat = Counter(C[i]["strategy"]["strategy"] for ids in gv.values() for i in ids)
    flags = defaultdict(list)
    for ids in gv.values():
        for i in ids:
            for k, v in C[i]["strategy"].items():
                if isinstance(v, bool):
                    flags[k].append(v)
    groups = []
    for g, ids in gv.items():
        cs = [C[i] for i in ids]
        tg = [panel_value(c, target) for c in cs]
        passages = [c["passage"] for c in cs]
        sem = (DV.clusters([S["items"][i]["alternate"] or "" for i in ids]) if op == "conflict_evidence"
               else removed_clusters([c["strategy"].get("removed_content", []) for c in cs]))
        pairs = list(itertools.combinations(range(len(cs)), 2))
        groups.append({
            "group": g, "page": cs[0]["page"], "n": len(cs), "distinct": len(set(passages)),
            "lex": mean([bigram_jaccard_dist(passages[a], passages[b]) for a, b in pairs]) if pairs else 0.0,
            "sem": eff_number(sem), "strat": eff_number([c["strategy"]["strategy"] for c in cs]),
            "beh": eff_number([profile(c) for c in cs]),
            "t_sd": math.sqrt(var(tg)), "t_range": (max(t for t in tg if t is not None) - min(t for t in tg if t is not None))
            if sum(t is not None for t in tg) >= 2 else 0.0})
    # within-group strategy effect and variance shares
    rows = []
    for g, ids in gv.items():
        tg = {i: panel_value(C[i], target) for i in ids}
        ok = [i for i in ids if tg[i] is not None]
        if len(ok) < 2:
            continue
        m = mean(tg[i] for i in ok)
        for i in ok:
            fl = {k: v for k, v in C[i]["strategy"].items() if isinstance(v, bool)}
            rows.append((C[i]["page"], {"g": g, "s": C[i]["strategy"]["strategy"], "p": C[i]["passage"], "d": tg[i] - m, "fl": fl,
                                        "t": tg[i], "abst": panel_value(C[i], "abst"),
                                        "v4cls": Counter(v["v4_class"] for n in PANEL for v in C[i]["per"].get(n, {}).values())}))

    def eff_by(smp, s):
        v = [u["d"] for u in smp if u["s"] == s]
        return mean(v)

    def eta(smp, key):
        tot = sum(u["d"] ** 2 for u in smp)
        if tot <= 0:
            return None
        cell = defaultdict(list)
        for u in smp:
            cell[(u["g"], u[key])].append(u["d"])
        expl = sum(len(v) * (sum(v) / len(v)) ** 2 for v in cell.values())
        return expl / tot
    effects = {}
    for s in sorted(strat):
        if strat[s] < 5:
            effects[s] = {"n": strat[s], "note": "fewer than 5 candidates"}
            continue
        boot = page_boot(rows, lambda smp, s=s: eff_by(smp, s))
        effects[s] = {"n": strat[s], "within_group_effect": rr(eff_by([u for _, u in rows], s)), "ci": ci(boot),
                      "mean_target": rr(mean(u["t"] for _, u in rows if u["s"] == s)),
                      "abstention": rr(mean(u["abst"] for _, u in rows if u["s"] == s))}
        if op == "partial_evidence":
            cnt = Counter()
            for _, u in rows:
                if u["s"] == s:
                    cnt.update(u["v4cls"])
            tot = sum(cnt.values())
            effects[s]["v4_classes_exploratory"] = {k: rr(v / tot) for k, v in sorted(cnt.items())} if tot else {}
    us = [u for _, u in rows]
    eta_s, eta_p = eta(us, "s"), eta(us, "p")
    # post hoc: within-group permutation null for eta2 (strategy cells nearly coincide with distinct passages)
    rng, null = random.Random(SEED), []
    by_g = defaultdict(list)
    for u in us:
        by_g[u["g"]].append(u)
    for _ in range(200):
        perm = []
        for g, lst in by_g.items():
            lab = [u["s"] for u in lst]
            rng.shuffle(lab)
            perm += [{**u, "s": s} for u, s in zip(lst, lab)]
        v = eta(perm, "s")
        if v is not None:
            null.append(v)
    null.sort()
    # post hoc: within-group effect of the boolean flags
    flag_eff = {}
    for k in sorted({k for u in us for k in u["fl"]}):
        def fe(smp, k=k):
            a = [u["d"] for u in smp if u["fl"].get(k)]
            b = [u["d"] for u in smp if k in u["fl"] and not u["fl"].get(k)]
            return mean(a) - mean(b) if a and b else None
        flag_eff[k] = {"share": rr(mean(float(u["fl"].get(k, False)) for u in us)),
                       "within_group_diff_true_minus_false": rr(fe(us)), "ci": ci(page_boot(rows, fe))}
    beh_corr = {}
    for k in ("lex", "sem", "strat"):
        xs = [(gr["page"], (gr[k], gr["beh"], gr["n"])) for gr in groups if gr["n"] >= 2]
        beh_corr[k] = {"spearman_vs_behavioural": rr(_spearman([x[1][0] for x in xs], [x[1][1] for x in xs])),
                       "spearman_vs_target_sd": rr(_spearman([x[1][0] for x in xs],
                                                             [g2["t_sd"] for g2 in groups if g2["n"] >= 2]))}
    multi = [gr for gr in groups if gr["n"] >= 2]
    return {"candidates": sum(strat.values()), "strategy_counts": dict(strat),
            "flags": {k: rr(sum(v) / len(v)) for k, v in flags.items()},
            "diversity_per_group": {k: rr(mean(gr[k] for gr in multi)) for k in ("n", "distinct", "lex", "sem", "strat",
                                                                                 "beh", "t_sd", "t_range")},
            "groups_multi_strategy_share": rr(mean(float(gr["strat"] > 1.01) for gr in multi)),
            "strategy_effects": effects,
            "eta2_strategy": rr(eta_s), "eta2_passage_ceiling": rr(eta_p),
            "eta2_strategy_ci": ci(page_boot(rows, lambda smp: eta(smp, "s"))),
            "eta2_permutation_null_post_hoc": {"mean": rr(mean(null)), "p95": rr(null[int(0.95 * len(null)) - 1]) if null else None,
                                               "share_null_ge_observed": rr(mean(float(x >= (eta_s or 0)) for x in null))},
            "flag_effects_post_hoc": flag_eff,
            "textual_vs_behavioural": beh_corr}


def _rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and xs[o[j + 1]] == xs[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def _spearman(a, b):
    if len(a) < 3:
        return None
    ra, rb = _rank(a), _rank(b)
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else None


# ------------------------------------------------------------------ section 4: learnability

def agreed_pair(ca: dict, cb: dict, target: str) -> bool:
    up = down = 0
    for n in PANEL:
        a, b = evaluator_value(ca, n, target), evaluator_value(cb, n, target)
        if a is None or b is None or abs(a - b) < 1e-12:
            continue
        up += a > b
        down += a < b
    return (up >= 2 and down == 0) or (down >= 2 and up == 0)


def flip_share(rew: list[float], comps: list[dict], k: str) -> tuple[int, int]:
    vals = [min(1.0, max(0.0, c.get(k, 0.0) or 0.0)) for c in comps]
    m = sum(vals) / len(vals)
    alt = [r - SPAN * WN[k] * (v - m) for r, v in zip(rew, vals)]
    flips = den = 0
    for i, j in itertools.combinations(range(len(rew)), 2):
        d0 = rew[i] - rew[j]
        if abs(d0) < 1e-12:
            continue
        den += 1
        d1 = alt[i] - alt[j]
        flips += (abs(d1) < 1e-12) or ((d0 > 0) != (d1 > 0))
    return flips, den


def learnability(S: dict, op: str) -> dict:
    C, gv = S["cand"], group_valid(S, op)
    out = {"groups": len(gv)}
    multi = {g: ids for g, ids in gv.items() if len({C[i]["passage"] for i in ids}) >= 2}
    out["effective_sample"] = {
        "valid_candidates": sum(len(v) for v in gv.values()),
        "distinct_valid_passages": sum(len({C[i]["passage"] for i in ids}) for ids in gv.values()),
        "groups_ge2_distinct": len(multi),
        "distinct_pairs": sum(math.comb(len({C[i]["passage"] for i in ids}), 2) for ids in gv.values())}
    for target in MATCHERS:
        rng_ok = agreed = 0
        for g, ids in multi.items():
            uniq = {}
            for i in ids:
                uniq.setdefault(C[i]["passage"], i)
            u = list(uniq.values())
            t = [panel_value(C[i], target) for i in u]
            t = [x for x in t if x is not None]
            rng_ok += len(t) >= 2 and max(t) - min(t) >= CONTRAST - 1e-9
            agreed += any(agreed_pair(C[a], C[b], target) for a, b in itertools.combinations(u, 2))
        out[f"contrast_{target}"] = {"range_ge_1_3": rr(rng_ok / len(multi)) if multi else None,
                                     "reader_agreed_pair": rr(agreed / len(multi)) if multi else None,
                                     "no_reader_agreed_pair": rr(1 - agreed / len(multi)) if multi else None}
    for arm in ("R0", "R1"):
        rv, tv, dup, dupd, flips = [], [], 0, 0, defaultdict(lambda: [0, 0])
        for g, ids in gv.items():
            rew = [C[i][arm] for i in ids]
            rv.append(var(rew))
            tv.append(var([panel_value(C[i], "v2") for i in ids]))
            for a, b in itertools.combinations(ids, 2):
                if C[a]["passage"] == C[b]["passage"]:
                    dup += 1
                    dupd += abs(C[a][arm] - C[b][arm]) > 1e-9
            if len(ids) >= 2:
                comps = [C[i][f"comp_{arm}"] for i in ids]
                for k in COMPONENTS:
                    f, d = flip_share(rew, comps, k)
                    flips[k][0] += f
                    flips[k][1] += d
        out[arm] = {"within_group_reward_var": rr(mean(rv), 6), "zero_spread_groups": rr(mean(float(v < 1e-12) for v in rv)),
                    "identical_pairs": dup, "identical_pairs_reward_differs": rr(dupd / dup) if dup else None,
                    "component_flip_share": {k: rr(f / d) if d else None for k, (f, d) in flips.items()}}
    out["within_group_target_var_v2"] = rr(mean(tv), 6)
    # ranking agreement: panel (with CI), each panel evaluator, each extended evaluator
    agree = {}
    for target in MATCHERS:
        per = {}
        for g, ids in gv.items():
            if len(ids) < 2:
                continue
            t = [panel_value(C[i], target) for i in ids]
            row = {"page": C[ids[0]]["page"]}
            for arm in ("R0", "R1"):
                row[arm] = AB.concord_counts([C[i][arm] for i in ids], t)
            per[g] = row
        units = [(r["page"], r) for r in per.values()]

        def pooled(smp, arm):
            d = sum(u[arm][1] for u in smp)
            return sum(u[arm][0] for u in smp) / d if d else None
        res = {}
        for arm in ("R0", "R1"):
            res[arm] = {"concordance": rr(pooled([u for _, u in units], arm)),
                        "ci": ci(page_boot(units, lambda s, a=arm: pooled(s, a)))}
        res["R1_minus_R0"] = {"diff": rr((res["R1"]["concordance"] or 0) - (res["R0"]["concordance"] or 0)),
                              "ci": ci(page_boot(units, lambda s: (pooled(s, "R1") or 0) - (pooled(s, "R0") or 0)))}
        agree[target] = res
    by_evaluator = {}
    for n in (*PANEL, *[e for e in EXTENDED if e in S["readers"]], TRAIN):
        row = {}
        for arm in ("R0", "R1"):
            num = den = 0
            for g, ids in gv.items():
                a, b = AB.concord_counts([C[i][arm] for i in ids], [evaluator_value(C[i], n, "v2") for i in ids])
                num, den = num + a, den + b
            row[arm] = rr(num / den) if den else None
        by_evaluator[n] = row
    agree["by_reader_v2"] = by_evaluator
    out["ranking_agreement"] = agree
    # evaluator x evaluator and order x order concordance (v2)
    names = [n for n in S["readers"]]
    rxr = {}
    for a, b in itertools.combinations(names, 2):
        num = den = 0
        for ids in gv.values():
            ok = [i for i in ids if evaluator_value(C[i], a, "v2") is not None and evaluator_value(C[i], b, "v2") is not None]
            x, y = AB.concord_counts([evaluator_value(C[i], a, "v2") for i in ok], [evaluator_value(C[i], b, "v2") for i in ok])
            num, den = num + x, den + y
        rxr[f"{a}|{b}"] = {"concordance": rr(num / den) if den else None, "pairs": den}
    out["reader_x_reader_v2"] = rxr
    if op == "conflict_evidence":
        oxo = {}
        for n in names:
            num = den = 0
            for ids in gv.values():
                ok = [i for i in ids if evaluator_value(C[i], n, "v2", False) is not None
                      and evaluator_value(C[i], n, "v2", True) is not None]
                x, y = AB.concord_counts([evaluator_value(C[i], n, "v2", False) for i in ok],
                                         [evaluator_value(C[i], n, "v2", True) for i in ok])
                num, den = num + x, den + y
            oxo[n] = {"concordance": rr(num / den) if den else None, "pairs": den}
        out["order_x_order_v2"] = oxo
    out["validity_vs_effectiveness"] = validity_split(S, op)
    return out


def rollouts(S: dict, op: str) -> list[dict]:
    """Per group: the rollouts with status, R0 / R1 reward and the valid candidate (if read)."""
    C = S["cand"]
    by_pos = defaultdict(dict)
    for iid, c in C.items():
        by_pos[c["group"]][c["pos"]] = iid
    out = []
    for g in S["groups"]:
        if g["operator"] != op:
            continue
        ro = []
        for k, (st, r0) in enumerate(zip(g["status"], g["reward"])):
            iid = by_pos[g["group_id"]].get(k)
            if st == "valid" and iid is None:
                continue                       # valid but not in the read set (should not happen)
            if st == "valid" and panel_value(C[iid], "v2") is None:
                continue                       # every panel read technical: dropped (protocol §6)
            ro.append({"valid": st == "valid", "iid": iid, "R0": C[iid]["R0"] if iid else float(r0),
                       "R1": C[iid]["R1"] if iid else float(r0)})
        out.append({"group": g["group_id"], "page": g["page_id"], "ro": ro})
    return out


def validity_split(S: dict, op: str) -> dict:
    res = {}
    for arm in ("R0", "R1"):
        betw, tot_l, mixed, n = [], [], 0, 0
        for g in rollouts(S, op):
            r = [x[arm] for x in g["ro"]]
            n += 1
            if len(r) < 2:
                continue
            v = [x[arm] for x in g["ro"] if x["valid"]]
            iv = [x[arm] for x in g["ro"] if not x["valid"]]
            tot = var(r)
            if not v or not iv:
                continue
            mixed += 1
            m = sum(r) / len(r)
            b = (len(v) * (sum(v) / len(v) - m) ** 2 + len(iv) * (sum(iv) / len(iv) - m) ** 2) / len(r)
            if tot > 0:
                betw.append(b / tot)
                tot_l.append(tot)
        res[arm] = {"groups": n, "groups_with_valid_and_invalid": mixed,
                    "between_validity_share_mean": rr(mean(betw)),
                    "between_validity_share_of_pooled_var": rr(sum(b * t for b, t in zip(betw, tot_l)) / sum(tot_l))
                    if tot_l else None}
    vr = [sum(x["valid"] for x in g["ro"]) / len(g["ro"]) for g in rollouts(S, op) if g["ro"]]
    res["valid_rate"] = rr(mean(vr))
    return res


# ------------------------------------------------------------------ section 6: best-of-N

def _eval(C: dict, iid: str | None, eval_fn) -> tuple[float, float, float, float]:
    if iid is None:
        return 0.0, 0.0, 0.0, 0.0
    s, a = eval_fn(C[iid])
    if s is None:
        s = panel_value(C[iid], "v2") or 0.0
    return 1.0, s, float(s >= EFFECTIVE), a or 0.0


def _select(sub: list[dict], score_fn, fallback: str) -> list[dict]:
    valid = [x for x in sub if x["valid"]]
    if valid:
        sc = [(score_fn(x), x) for x in valid]
        if all(s is None for s, _ in sc):
            return valid
        top = max(s for s, _ in sc if s is not None)
        return [x for s, x in sc if s is not None and s >= top - 1e-12]
    if fallback in ("R0", "R1"):
        top = max(x[fallback] for x in sub)
        return [x for x in sub if x[fallback] >= top - 1e-12]
    return sub


def selectors(op: str, target: str, C: dict) -> dict:
    """name -> list of (score_fn on rollout, eval_fn on candidate, fallback); several entries are averaged."""
    pv = lambda c, rd=PANEL, o=Ellipsis: (panel_value(c, target, rd, o), panel_value(c, "abst", rd, o))  # noqa: E731
    sv = lambda x, n, o=Ellipsis: evaluator_value(C[x["iid"]], n, target, o) if x["iid"] else None  # noqa: E731
    out = {
        "random": [(lambda x: 0.0, pv, "uniform")],
        "random_valid": [(lambda x: 0.0, pv, "random")],          # post hoc: uniform among valid (effectiveness only)
        "R0": [(lambda x: x["R0"], pv, "R0")],
        "R1": [(lambda x: x["R1"], pv, "R1")],
        "TR_to_panel": [(lambda x: sv(x, TRAIN), pv, "random")],
        "XR": [(lambda x, n=n: sv(x, n), (lambda c, n=n: pv(c, tuple(m for m in PANEL if m != n))), "random")
               for n in PANEL],
        "SR_oracle": [(lambda x, n=n: sv(x, n), (lambda c, n=n: pv(c, (n,))), "random") for n in PANEL],
        "PO_oracle": [(lambda x: panel_value(C[x["iid"]], target) if x["iid"] else None, pv, "random")],
        # post hoc held-out upper bounds: two panel evaluators select, the third scores
        "XR2_heldout": [(lambda x, n=n: panel_value(C[x["iid"]], target, tuple(m for m in PANEL if m != n))
                         if x["iid"] else None, (lambda c, n=n: pv(c, (n,))), "random") for n in PANEL]}
    if op == "conflict_evidence":
        out["order_within_reader"] = [(lambda x, n=n, o=o: sv(x, n, o), (lambda c, n=n, o=o: pv(c, (n,), not o)), "random")
                                      for n in PANEL for o in (False, True)]
        out["PO_order_split"] = [(lambda x, o=o: panel_value(C[x["iid"]], target, PANEL, o) if x["iid"] else None,
                                  (lambda c, o=o: pv(c, PANEL, not o)), "random") for o in (False, True)]   # post hoc
        out["order_cross_reader"] = [(lambda x, n=n, o=o: sv(x, n, o),
                                      (lambda c, n=n, o=o: pv(c, tuple(m for m in PANEL if m != n), not o)), "random")
                                     for n in PANEL for o in (False, True)]
    return out


def bon_group(ro: list[dict], C: dict, sel: list, n: int) -> tuple[float, float, float, float] | None:
    """Exact expectation over all n-subsets of the group's rollouts; ties split equally; several selector entries
    (e.g. the three XR splits) are averaged."""
    if len(ro) < n:
        return None
    tot = [0.0, 0.0, 0.0, 0.0]
    cnt = 0
    for score_fn, eval_fn, fb in sel:
        sc = [score_fn(x) if x["valid"] else None for x in ro]
        fbv = [x[fb] if fb in ("R0", "R1") else 0.0 for x in ro]
        oc = [_eval(C, x["iid"] if x["valid"] else None, eval_fn) for x in ro]
        valid = [x["valid"] for x in ro]
        for sub in itertools.combinations(range(len(ro)), n):
            vs = [k for k in sub if valid[k]]
            if fb == "uniform":
                pick = list(sub)                    # protocol's random: uniform over all rollouts in the subset
            elif vs:
                scored = [k for k in vs if sc[k] is not None]
                if scored:
                    top = max(sc[k] for k in scored)
                    pick = [k for k in scored if sc[k] >= top - 1e-12]
                else:
                    pick = vs
            else:
                top = max(fbv[k] for k in sub)
                pick = [k for k in sub if fbv[k] >= top - 1e-12]
            w = 1.0 / len(pick)
            for k in pick:
                o = oc[k]
                tot[0] += o[0] * w
                tot[1] += o[1] * w
                tot[2] += o[2] * w
                tot[3] += o[3] * w
            cnt += 1
    return tuple(x / cnt for x in tot)


def boot_weights(pages: list[str], reps: int = REPS, seed: int = SEED):
    """Page-cluster bootstrap as a (reps x units) multiplicity matrix (same draw procedure as page_boot)."""
    import numpy as np
    keys = sorted(set(pages))
    idx = defaultdict(list)
    for u, pg in enumerate(pages):
        idx[pg].append(u)
    rng = random.Random(seed)
    W = np.zeros((reps, len(pages)))
    for r in range(reps):
        for k in (rng.choice(keys) for _ in keys):
            W[r, idx[k]] += 1
    return W


def _ci_arr(a) -> list | None:
    import numpy as np
    a = np.sort(a[np.isfinite(a)])
    if not len(a):
        return None
    return [rr(a[int(0.025 * len(a))]), rr(a[int(0.975 * len(a)) - 1])]


def best_of_n(S: dict, op: str, target: str) -> dict:
    import numpy as np
    C = S["cand"]
    groups = rollouts(S, op)
    sels = selectors(op, target, C)
    per = {name: {n: {} for n in NS} for name in sels}
    for g in groups:
        for name, sel in sels.items():
            for n in NS:
                v = bon_group(g["ro"], C, sel, n)
                if v is not None:
                    per[name][n][g["group"]] = (g["page"], v)
    res = {}
    for n in NS:
        gids = sorted(per["random"][n])
        if not gids:
            continue
        W = boot_weights([per["random"][n][g][0] for g in gids])
        V = {name: np.array([per[name][n][g][1] for g in gids]) for name in sels}       # groups x 4
        full = {name: V[name].mean(axis=0) for name in sels}
        bt = {name: (W @ V[name]) / W.sum(axis=1, keepdims=True) for name in sels}      # reps x 4
        col = {"valid_and_effective": 2, "strict_rate": 1}
        row = {}
        for name in sels:
            m = full[name]
            row[name] = {"validity": rr(m[0]), "strict_given_valid": rr(m[1] / m[0]) if m[0] else None,
                         "valid_and_effective": rr(m[2]), "strict_rate": rr(m[1]), "abstention": rr(m[3])}
        same_eval = {"random", "random_valid", "R0", "R1", "TR_to_panel", "PO_oracle"}
        for name in sels:
            if name not in same_eval:
                row[name]["valid_and_effective_note"] = ("not comparable: scored by fewer readers than the panel, so the "
                                                         "0.5 threshold is coarser; compare strict_rate")
        for base, sfx in (("random", ""), ("random_valid", "_vb")):
            for name in sels:
                if name in ("random", "random_valid"):
                    continue
                for metric, k in col.items():
                    row[name][f"{metric}_vs_random{sfx}"] = rr(full[name][k] - full[base][k])
                    row[name][f"{metric}_vs_random{sfx}_ci"] = _ci_arr(bt[name][:, k] - bt[base][:, k])
            with np.errstate(divide="ignore", invalid="ignore"):
                for name in ("R0", "R1", "TR_to_panel", "XR", "SR_oracle", "order_within_reader", "order_cross_reader",
                             "XR2_heldout", "PO_order_split"):
                    if name not in sels:
                        continue
                    for metric, k in col.items():
                        for ref in ("PO_oracle", "XR"):
                            if ref == "XR" and name not in ("R0", "R1", "TR_to_panel"):
                                continue
                            tag = "PO" if ref == "PO_oracle" else "XR"
                            den = full[ref][k] - full[base][k]
                            row[name][f"{metric}_frac_of_{tag}{sfx}"] = \
                                rr((full[name][k] - full[base][k]) / den) if abs(den) > 1e-9 else None
                            if ref == "PO_oracle":
                                dd = bt[ref][:, k] - bt[base][:, k]
                                fr = np.where(np.abs(dd) > 1e-9, (bt[name][:, k] - bt[base][:, k]) / dd, np.nan)
                                row[name][f"{metric}_frac_of_PO{sfx}_ci"] = _ci_arr(fr)
        if op == "conflict_evidence":
            row["order_within_minus_cross"] = {
                "strict_rate": rr(full["order_within_reader"][1] - full["order_cross_reader"][1]),
                "ci": _ci_arr(bt["order_within_reader"][:, 1] - bt["order_cross_reader"][:, 1])}
        row["groups"] = len(gids)
        res[str(n)] = row
    return res


# ------------------------------------------------------------------ section 5: matcher dependence

def matcher_dependence(S: dict, op: str) -> dict:
    C, gv = S["cand"], group_valid(S, op)
    out = {}
    for a, b in itertools.combinations(MATCHERS, 2):
        xs = [(panel_value(c, a), panel_value(c, b)) for c in C.values() if c["op"] == op]
        xs = [(x, y) for x, y in xs if x is not None and y is not None]
        ea, eb = [x >= EFFECTIVE for x, _ in xs], [y >= EFFECTIVE for _, y in xs]
        po = sum(p == q for p, q in zip(ea, eb)) / len(xs)
        pa, pb = sum(ea) / len(xs), sum(eb) / len(xs)
        pe = pa * pb + (1 - pa) * (1 - pb)
        num = den = 0
        for ids in gv.values():
            x, y = AB.concord_counts([panel_value(C[i], a) or 0.0 for i in ids], [panel_value(C[i], b) for i in ids])
            num, den = num + x, den + y
        out[f"{a}|{b}"] = {"kappa_effective": rr((po - pe) / (1 - pe)) if pe < 1 else None, "agreement": rr(po),
                           "within_group_concordance": rr(num / den) if den else None, "pairs": den,
                           "mean_target": [rr(mean(x for x, _ in xs)), rr(mean(y for _, y in xs))]}
    return out


# ------------------------------------------------------------------ section 7: partial R1 gain

WH = ("how many", "how much", "how long", "when", "where", "who", "what", "which", "why", "how")


def qword(q: str) -> str:
    low = q.lower()
    return next((w for w in WH if re.search(rf"\b{w}\b", low)), "other")


def partial_gain(S: dict, target: str = "v2") -> dict:
    C, gv = S["cand"], group_valid(S, "partial_evidence")
    rows = []
    for g, ids in gv.items():
        if len(ids) < 2:
            continue
        t = [panel_value(C[i], target) for i in ids]
        n1, d = AB.concord_counts([C[i]["R1"] for i in ids], t)
        n0, _ = AB.concord_counts([C[i]["R0"] for i in ids], t)
        it = S["items"][ids[0]]
        strat = Counter(C[i]["strategy"]["strategy"] for i in ids).most_common(1)[0][0]
        rows.append({"group": g, "page": C[ids[0]]["page"], "n1": n1, "n0": n0, "d": d,
                     "atype": B6.answer_type(it["gold_answer"]), "qword": qword(it["question"]), "strategy": strat})
    D = sum(r["d"] for r in rows)
    for r in rows:
        r["contrib"] = (r["n1"] - r["n0"]) / D if D else 0.0
    tot = sum(r["contrib"] for r in rows)
    srt = sorted(rows, key=lambda r: -r["contrib"])
    pos = sum(r["contrib"] for r in rows if r["contrib"] > 0)

    def by(key):
        out = {}
        for k in sorted({r[key] for r in rows}):
            sub = [r for r in rows if r[key] == k]
            dd = sum(r["d"] for r in sub)
            out[k] = {"groups": len(sub), "contrast_pairs": dd,
                      "d_concordance_within": rr((sum(r["n1"] for r in sub) - sum(r["n0"] for r in sub)) / dd) if dd else None,
                      "share_of_total_gain": rr(sum(r["contrib"] for r in sub) / tot) if abs(tot) > 1e-12 else None}
        return out
    units = [(r["page"], r) for r in rows]

    def dconc(smp):
        dd = sum(u["d"] for u in smp)
        return (sum(u["n1"] for u in smp) - sum(u["n0"] for u in smp)) / dd if dd else None
    boot = page_boot(units, dconc)
    return {"groups": len(rows), "groups_with_contrast": sum(r["d"] > 0 for r in rows), "d_concordance": rr(tot),
            "ci": ci(boot), "se": rr(se(boot)),
            "groups_changed": sum(abs(r["n1"] - r["n0"]) > 1e-9 for r in rows),
            "top5_share_of_positive": rr(sum(r["contrib"] for r in srt[:5]) / pos) if pos else None,
            "top10_share_of_positive": rr(sum(r["contrib"] for r in srt[:10]) / pos) if pos else None,
            "by_answer_type": by("atype"), "by_question_word": by("qword"), "by_dominant_strategy": by("strategy"),
            "top_groups": [{"group": r["group"], "contrib": rr(r["contrib"]), "pairs": r["d"], "atype": r["atype"],
                            "strategy": r["strategy"]} for r in srt[:10]]}


def power(se0: float | None, n0: int, delta: float) -> int | None:
    if not se0 or delta <= 0:
        return None
    return math.ceil(n0 * ((1.96 + 0.84) * se0 / delta) ** 2)


# ------------------------------------------------------------------ hypotheses and decisions (sections 8, 9)

def readings(res: dict, sfx: str = "") -> dict:
    """Protocol section 8. ``sfx`` "" = the protocol's uniform-random baseline; "_vb" = random among valid (post hoc)."""
    dev = res["DEV"]
    H = {}

    def bon(op, tgt, n="8"):
        return dev[op]["best_of_n"][tgt][n]

    def h1(op, tgt):
        lack = dev[op]["learnability"][f"contrast_{tgt}"]["no_reader_agreed_pair"]
        head = bon(op, tgt)["PO_oracle"][f"strict_rate_vs_random{sfx}"]
        if lack >= 0.40 and head < 0.10:
            return "supported", lack, head
        if lack <= 0.20 and head >= 0.20:
            return "contradicted", lack, head
        return "inconclusive", lack, head

    def h2(op, tgt):
        b = bon(op, tgt)
        cis = [b[a][f"strict_rate_frac_of_PO{sfx}_ci"] for a in ("R0", "R1")]
        if all(c is not None and c[1] < 0.5 for c in cis):
            return "supported", cis
        if any(c is not None and c[0] > 0.5 for c in cis):
            return "contradicted", cis
        return "inconclusive", cis

    def h3(tgt):
        b = bon("conflict_evidence", tgt)
        d = b["order_within_minus_cross"]["ci"]
        if d and d[0] > 0:
            return "supported_part", d
        if d and d[1] < 0.02:
            return "contradicted_part", d
        return "inconclusive", d

    def h4(tgt):
        c, p = "conflict_evidence", "partial_evidence"
        m = {
            "reader_agreed_pair": (dev[p]["learnability"][f"contrast_{tgt}"]["reader_agreed_pair"],
                                   dev[c]["learnability"][f"contrast_{tgt}"]["reader_agreed_pair"]),
            "PO_headroom": (bon(p, tgt)["PO_oracle"][f"strict_rate_vs_random{sfx}"],
                            bon(c, tgt)["PO_oracle"][f"strict_rate_vs_random{sfx}"]),
            "XR_frac": (bon(p, tgt)["XR"][f"strict_rate_frac_of_PO{sfx}"], bon(c, tgt)["XR"][f"strict_rate_frac_of_PO{sfx}"]),
            "R1_frac": (bon(p, tgt)["R1"][f"strict_rate_frac_of_PO{sfx}"], bon(c, tgt)["R1"][f"strict_rate_frac_of_PO{sfx}"])}
        diffs = res[f"H4_diffs{sfx}"][tgt]
        wins_p = sum(1 for a, b in m.values() if a is not None and b is not None and a > b)
        wins_c = sum(1 for a, b in m.values() if a is not None and b is not None and b > a)
        sig_p = sum(1 for k in m if diffs.get(k) and diffs[k][0] > 0)
        sig_c = sum(1 for k in m if diffs.get(k) and diffs[k][1] < 0)
        if wins_p >= 3 and sig_p >= 2:
            return "supported", m, diffs
        if wins_c >= 3 and sig_c >= 2:
            return "contradicted", m, diffs
        return "inconclusive", m, diffs
    for tgt in ("v2", "registered"):
        H[tgt] = {"H1": {op: h1(op, tgt) for op in OPS}, "H2": {op: h2(op, tgt) for op in OPS}, "H3": h3(tgt),
                  "H4": h4(tgt)}

    def combine(a, b):
        return a if a == b else "inconclusive (targets disagree)"
    final = {"H1": {op: combine(H["v2"]["H1"][op][0], H["registered"]["H1"][op][0]) for op in OPS},
             "H2": {op: combine(H["v2"]["H2"][op][0], H["registered"]["H2"][op][0]) for op in OPS}}
    xr = {m: bon("conflict_evidence", m)["XR"][f"strict_rate_frac_of_PO{sfx}"] for m in MATCHERS}
    xr_ok = all(v is not None and v < 0.5 for v in xr.values())
    h3v = [H[t]["H3"][0] for t in ("v2", "registered")]
    final["H3_conflict"] = ("supported" if all(x == "supported_part" for x in h3v) and xr_ok else
                            "contradicted" if all(x == "contradicted_part" for x in h3v) else "inconclusive")
    final["H3_xr_frac_by_matcher"] = xr
    final["H4"] = combine(H["v2"]["H4"][0], H["registered"]["H4"][0])
    return {"final": final, "detail": H}


def decisions(res: dict, sfx: str = "") -> dict:
    """Protocol section 9. Deviation (recorded): fractions for XR / SR / order selectors use strict rate, because
    valid-and-effective is not comparable across evaluator-set sizes."""
    dev = res["DEV"]
    rows = {}
    b8 = {op: dev[op]["best_of_n"]["v2"]["8"] for op in OPS}
    head = {op: b8[op]["PO_oracle"][f"valid_and_effective_vs_random{sfx}"] for op in OPS}
    rows["po_headroom_valid_and_effective"] = {op: rr(h) for op, h in head.items()}
    rows["small_oracle_both"] = all(h < 0.10 for h in head.values())
    rows["reward_design"] = {op: head[op] >= 0.20 and all(
        (b8[op][a][f"valid_and_effective_frac_of_PO{sfx}"] or 0) < 0.25 for a in ("R0", "R1")) for op in OPS}
    rc = {}
    for op in OPS:
        within = b8[op].get("order_within_reader", b8[op]["SR_oracle"])[f"strict_rate_frac_of_PO{sfx}"] or 0
        rc[op] = within >= 0.5 and (b8[op]["XR"][f"strict_rate_frac_of_PO{sfx}"] or 0) < 0.25
    rows["reader_conditioned"] = rc
    rows["partial_specific"] = res[f"readings{sfx}"]["final"]["H4"] == "supported"
    stop = True
    for op in OPS:
        for s in ("XR", "TR_to_panel"):
            c = b8[op][s][f"strict_rate_vs_random{sfx}_ci"]
            stop &= bool(c and c[0] <= 0 <= c[1])
    rows["stop_effectiveness_rl"] = stop and rows["small_oracle_both"]
    return rows


def h4_diffs(dev_sets: dict, tgt: str, base: str = "random") -> dict:
    """Joint page bootstrap of partial minus conflict on the four H4 metrics (N = 8)."""
    per = {op: dev_sets[op]["best_of_n"][tgt]["_per"] for op in OPS}
    agreed = {op: dev_sets[op]["_agreed"][tgt] for op in OPS}
    pages = sorted({pg for op in OPS for pg in per[op]["pages"]} | {pg for op in OPS for pg, _ in agreed[op]})
    rng = random.Random(SEED)
    samples = {k: [] for k in ("reader_agreed_pair", "PO_headroom", "XR_frac", "R1_frac")}

    def stats(op, cnt):
        ag = [(v, cnt[pg]) for pg, v in agreed[op] if cnt[pg]]
        w = sum(c for _, c in ag)
        agr = sum(v * c for v, c in ag) / w if w else None
        tab = per[op]["table"]

        def m(name):
            vals = [(tab[name][g], cnt[pg]) for g, pg in per[op]["gpage"].items() if cnt[pg]]
            ww = sum(c for _, c in vals)
            return sum(v * c for v, c in vals) / ww if ww else None
        r, po, xr, r1 = m(base), m("PO_oracle"), m("XR"), m("R1")
        if None in (r, po, xr, r1):
            return None
        den = po - r
        return {"reader_agreed_pair": agr, "PO_headroom": den, "XR_frac": (xr - r) / den if abs(den) > 1e-9 else None,
                "R1_frac": (r1 - r) / den if abs(den) > 1e-9 else None}
    for _ in range(REPS):
        cnt = Counter(rng.choice(pages) for _ in pages)
        a, b = stats("partial_evidence", cnt), stats("conflict_evidence", cnt)
        if not a or not b:
            continue
        for k in samples:
            if a[k] is not None and b[k] is not None:
                samples[k].append(a[k] - b[k])
    return {k: ci(v) for k, v in samples.items()}


# ------------------------------------------------------------------ main

def run_set(name: str) -> tuple[dict, dict]:
    S = load_set(name)
    res = {}
    for op in OPS:
        r = {"strategy": strategy_analysis(S, op), "learnability": learnability(S, op),
             "matcher_dependence": matcher_dependence(S, op), "best_of_n": {}}
        for tgt in MATCHERS:
            r["best_of_n"][tgt] = best_of_n(S, op, tgt)
        res[op] = r
    res["partial_gain"] = partial_gain(S)
    return res, S


def strict_table(S: dict, op: str, tgt: str) -> dict:
    """Per-group N = 8 strict rate for selected selectors (for the joint H4 bootstrap)."""
    C = S["cand"]
    sels = selectors(op, tgt, C)
    tab, gpage = defaultdict(dict), {}
    for g in rollouts(S, op):
        gpage[g["group"]] = g["page"]
        for name in ("random", "random_valid", "PO_oracle", "XR", "R1"):
            v = bon_group(g["ro"], C, sels[name], 8)
            if v is not None:
                tab[name][g["group"]] = v[1]
    keep = set.intersection(*(set(t) for t in tab.values()))
    return {"table": {k: {g: v for g, v in t.items() if g in keep} for k, t in tab.items()},
            "gpage": {g: p for g, p in gpage.items() if g in keep}, "pages": {gpage[g] for g in keep}}


def agreed_list(S: dict, op: str, tgt: str) -> list[tuple[str, float]]:
    C, gv = S["cand"], group_valid(S, op)
    out = []
    for g, ids in gv.items():
        uniq = {}
        for i in ids:
            uniq.setdefault(C[i]["passage"], i)
        u = list(uniq.values())
        if len(u) < 2:
            continue
        out.append((C[u[0]]["page"], float(any(agreed_pair(C[a], C[b], tgt) for a, b in itertools.combinations(u, 2)))))
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    res = {"protocol": "docs/rl/RL_P4R8_PROTOCOL.md (D100)",
           "note": "DEV = C + V (development-grade); CF = consumed RL-P4R7 confirmation set, exploratory only."}
    dev, S_dev = run_set("DEV")
    res["DEV"] = dev
    cf, S_cf = run_set("CF")
    res["CF_exploratory"] = cf
    # power for the partial R1 gain
    pg_dev, pg_cf = dev["partial_gain"], cf["partial_gain"]
    res["power_partial_R1"] = {
        src: {"groups": g["groups"], "se": g["se"],
              "groups_for_delta_0.10": power(g["se"], g["groups"], 0.10),
              "groups_for_observed_CF_delta": power(g["se"], g["groups"], pg_cf["d_concordance"] or 0)}
        for src, g in (("DEV", pg_dev), ("CF", pg_cf))}
    res["power_partial_R1"]["best_of_n_note"] = "best-of-N power uses the N = 8 R1-minus-R0 strict-rate SE below"
    bon_se = {}
    for src, S in (("DEV", S_dev), ("CF", S_cf)):
        C = S["cand"]
        sels = selectors("partial_evidence", "v2", C)
        units = []
        for g in rollouts(S, "partial_evidence"):
            a, b = bon_group(g["ro"], C, sels["R1"], 8), bon_group(g["ro"], C, sels["R0"], 8)
            if a and b:
                units.append((g["page"], a[1] - b[1]))
        boot = page_boot(units, lambda smp: mean(smp))
        bon_se[src] = {"groups": len(units), "d_strict_R1_minus_R0": rr(mean(u for _, u in units)), "ci": ci(boot),
                       "se": rr(se(boot)), "groups_for_0.02": power(se(boot), len(units), 0.02)}
    res["power_partial_R1"]["best_of_n_R1_minus_R0"] = bon_se
    # joint H4 bootstrap
    for op in OPS:
        for tgt in ("v2", "registered"):
            dev[op]["best_of_n"][tgt]["_per"] = strict_table(S_dev, op, tgt)
        dev[op]["_agreed"] = {t: agreed_list(S_dev, op, t) for t in ("v2", "registered")}
    res["H4_diffs"] = {t: h4_diffs(dev, t, "random") for t in ("v2", "registered")}
    res["H4_diffs_vb"] = {t: h4_diffs(dev, t, "random_valid") for t in ("v2", "registered")}
    for op in OPS:
        for tgt in ("v2", "registered"):
            dev[op]["best_of_n"][tgt].pop("_per")
        dev[op].pop("_agreed")
    res["readings"] = readings(res, "")
    res["readings_vb"] = readings(res, "_vb")
    res["decisions"] = decisions(res, "")
    res["decisions_vb"] = decisions(res, "_vb")
    res["baselines"] = {"": "protocol: uniform random over all rollouts (validity and effectiveness mixed)",
                        "_vb": "post hoc: uniform random among valid rollouts (effectiveness only)"}
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({"readings": res["readings"]["final"], "readings_vb": res["readings_vb"]["final"],
                      "decisions": res["decisions"], "decisions_vb": res["decisions_vb"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
