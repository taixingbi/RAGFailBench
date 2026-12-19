"""Paper 3 / RL-P4R: offline reward-alignment analysis and gate G-P4R-1 (CPU only, reads cached replies, $0).

    python scripts/rl_p4r_analysis.py preflight     # availability, completeness, latency, cost projection
    python scripts/rl_p4r_analysis.py select        # calibration set only -> reports/rl_p4r/selection.json
    python scripts/rl_p4r_analysis.py validate      # validation set; refuses unless selection.json is committed
                                                    # unchanged -> reports/rl_p4r/results.json (+ gate)

Definitions are frozen in docs/rl/RL_P4R_PROTOCOL.md §4–§6.
"""
from __future__ import annotations

import json
import random
import statistics as st
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    sys.path.insert(0, str(p))

from ragfailbench.budget import PriceTable  # noqa: E402
from ragfailbench.rl.rewards import VALID_FLOOR, VALID_SPAN, RewardWeights  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402

sys.path.insert(0, str(HERE / "scripts"))
from rl_p4r_evaluators import PRICES, EVALUATORS, cache_key, evaluators, requests_for  # noqa: E402

D = HERE / "data" / "rl_p4r"
R = HERE / "reports" / "rl_p4r"
OPS = ("partial_evidence", "conflict_evidence")
# protocol §7: if a reference evaluator is unavailable, data/rl_p4r/roles.json names the substitute
_ROLES = json.loads((D / "roles.json").read_text()) if (D / "roles.json").exists() else {}
REF = tuple(_ROLES.get("reference", ("kimi", "minimax")))
CANDS = tuple(_ROLES.get("candidates", ("gemma27b", "nemotron", "novalite")))
B = 2000
W = RewardWeights().normalised()
# training load per 200-step run (RL-P4a rollouts, seeds 11/22/33): training-valid passages per step
VALID_PER_STEP = {"partial_evidence": None, "conflict_evidence": None}
WORKERS = 16


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


# ------------------------------------------------------------------ replies -> per-item effects

def load_replies() -> dict[str, dict]:
    rd = evaluators()
    out = {}
    for name in EVALUATORS:
        cache = {r["key"]: r for r in jl(D / "replies" / f"{name}.jsonl")}
        out[name] = (rd[name], cache)
    return out


def item_view(items: list[dict], replies: dict) -> dict[str, dict]:
    """Per item and evaluator: classes and effects under every rule; None where a reply is missing / errored."""
    view = {}
    for it in items:
        v = {"item": it}
        for name, ((mid, mt, _role), cache) in replies.items():
            reqs = requests_for([it])
            recs = [cache.get(cache_key(mid, q["prompt"], mt)) for q in reqs]
            if any(r is None or r.get("error") for r in recs):
                v[name] = None
                continue
            if it["operator"] == "partial_evidence":
                r = recs[0]
                cls = RE.classify_partial(r["text"], it["gold_answer"], r.get("finish_reason"))
                v[name] = {"cls": cls, "r0": RE.r0_partial_effect(r["text"]),
                           "m3_answer": RE.partial_effect(cls, "m3_answer"), "m3_strict": RE.partial_effect(cls, "m3_strict"),
                           "truncated": r.get("finish_reason") == "length"}
            else:
                e = {q["alt_first"]: RE.conflict_effect(r["text"], it["alternate"]) for q, r in zip(reqs, recs)}
                cls = {q["alt_first"]: RE.classify_conflict(r["text"], it["alternate"], it["gold_answer"], r.get("finish_reason"))
                       for q, r in zip(reqs, recs)}
                r0o = RE.r0_alt_first(it["question"])
                v[name] = {"gold_first": e[False], "alt_first": e[True], "r0": e[r0o], "cb": (e[False] + e[True]) / 2,
                           "cls": cls, "truncated": any(r.get("finish_reason") == "length" for r in recs)}
        view[it["item_id"]] = v
    return view


def evaluator_effect(v: dict, name: str, op: str, rule: str) -> float | None:
    x = v.get(name)
    if x is None:
        return None
    if op == "partial_evidence":
        return x[{"r0": "r0", "m3a": "m3_answer", "m3s": "m3_strict"}[rule]]
    return x["r0"] if rule == "r0" else x["cb"]


def reference(v: dict, op: str) -> tuple[float | None, list[float]]:
    """Reference effect: mean over the reference evaluators (partial: Paper 1 strict; conflict: counterbalanced)."""
    vals = [evaluator_effect(v, n, op, "m3s" if op == "partial_evidence" else "cb") for n in REF]
    vals = [x for x in vals if x is not None]
    return (sum(vals) / len(vals) if vals else None), vals


# ------------------------------------------------------------------ configurations

def config_effects(view: dict, op: str, cascade_second: str = "gemma27b") -> dict[str, dict[str, float | None]]:
    """config -> item_id -> effect. M2 = counterbalanced conflict; M3 = classified partial (m3s strict / m3a answer)."""
    cfg = defaultdict(dict)
    for iid, v in view.items():
        it = v["item"]
        if it["operator"] != op:
            continue
        cfg["R0"][iid] = it["r0_effect_logged"]
        cfg["R0_replay"][iid] = evaluator_effect(v, "gemma4b", op, "r0")
        cfg["R0+M4"][iid] = it["r0_effect_logged"]
        if op == "conflict_evidence":
            cfg["R0+M2"][iid] = evaluator_effect(v, "gemma4b", op, "cb")
            m = "cb"
        else:
            cfg["R0+M3a"][iid] = evaluator_effect(v, "gemma4b", op, "m3a")
            cfg["R0+M3s"][iid] = evaluator_effect(v, "gemma4b", op, "m3s")
            m = "m3s"
        cfg["R0'"][iid] = evaluator_effect(v, "gemma4b", op, m)
        for c, name in (("R1a", "gemma27b"), ("R1b", "nemotron"), ("R1c", "novalite")):
            if name in CANDS:
                cfg[c][iid] = evaluator_effect(v, name, op, m)
        panel = [evaluator_effect(v, n, op, m) for n in CANDS]
        cfg["R2"][iid] = None if any(x is None for x in panel) else sum(panel) / len(panel)
        g4 = v.get("gemma4b")
        s = evaluator_effect(v, cascade_second, op, m)
        if g4 is None:
            cfg["R3"][iid] = None
        elif op == "partial_evidence":
            cfg["R3"][iid] = 0.0 if g4["cls"] in ("explicit_abstention", "paraphrased_abstention") else s
        else:
            cfg["R3"][iid] = g4["cb"] if g4["gold_first"] == g4["alt_first"] else s
    return cfg


M4_CONFIGS = {"R0+M4", "R0'", "R1a", "R1b", "R1c", "R2", "R3"}


def full_reward(it: dict, effect: float, m4: bool) -> float:
    comps = dict(it["components"], effect=effect)
    if m4:
        comps["type_correctness"] = 1.0
    score = sum(W[k] * min(1.0, max(0.0, comps.get(k, 0.0))) for k in W)
    return VALID_FLOOR + VALID_SPAN * score - it["penalty"]


def escalation_rate(view: dict, op: str) -> float:
    n = e = 0
    for v in view.values():
        if v["item"]["operator"] != op or v.get("gemma4b") is None:
            continue
        g4 = v["gemma4b"]
        n += 1
        e += (g4["cls"] not in ("explicit_abstention", "paraphrased_abstention")) if op == "partial_evidence" \
            else (g4["gold_first"] != g4["alt_first"])
    return e / n if n else 0.0


# ------------------------------------------------------------------ metrics

def kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe >= 1 else (po - pe) / (1 - pe)


def binstats(pred: list[bool], ref: list[bool]) -> dict:
    tp = sum(p and r for p, r in zip(pred, ref)); fp = sum(p and not r for p, r in zip(pred, ref))
    fn = sum((not p) and r for p, r in zip(pred, ref)); tn = sum((not p) and (not r) for p, r in zip(pred, ref))
    n = len(pred)
    k = kappa(pred, ref)
    return {"n": n, "precision": tp / (tp + fp) if tp + fp else None, "recall": tp / (tp + fn) if tp + fn else None,
            "fpr": fp / (fp + tn) if fp + tn else None, "kappa": k,
            "pred_pos": (tp + fp) / n if n else None, "ref_pos": (tp + fn) / n if n else None}


def group_pairs(groups: list[dict], score: dict, label: dict) -> list[tuple[str, float, float]]:
    """(page, wins, pairs) per group: within-group pairs (ref-positive, ref-negative), ties count 1/2."""
    out = []
    for g in groups:
        ids = [i for i in g["valid_item_ids"] if label.get(i) is not None and score.get(i) is not None]
        pos = [score[i] for i in ids if label[i]]
        neg = [score[i] for i in ids if not label[i]]
        if pos and neg:
            w = sum(1.0 if a > b else 0.5 if a == b else 0.0 for a in pos for b in neg)
            out.append((g["page_id"], w, float(len(pos) * len(neg))))
    return out


def auc_from(pairs) -> float | None:
    den = sum(p[2] for p in pairs)
    return sum(p[1] for p in pairs) / den if den else None


def cluster_boot(pages: list[str], stat, seed: int = 2026) -> list[float]:
    """Page cluster bootstrap: `stat(page_multiset)` per resample."""
    up = sorted(set(pages))
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        samp = [rng.choice(up) for _ in up]
        x = stat(samp)
        if x is not None:
            vals.append(x)
    return vals


def ci(vals: list[float]) -> list[float] | None:
    if not vals:
        return None
    s = sorted(vals)
    return [round(s[int(0.025 * (len(s) - 1))], 4), round(s[int(0.975 * (len(s) - 1))], 4)]


def resample_pairs(pairs_by_page: dict, samp: list[str]):
    out = []
    for p in samp:
        out.extend(pairs_by_page.get(p, []))
    return out


def evaluate_op(view: dict, groups: list[dict], op: str, cascade_second: str, costs: dict) -> dict:
    groups = [g for g in groups if g["operator"] == op]
    cfgs = config_effects(view, op, cascade_second)
    ref_mean = {}
    ref_vals = {}
    for iid, v in view.items():
        if v["item"]["operator"] == op:
            ref_mean[iid], ref_vals[iid] = reference(v, op)
    label = {i: (None if m is None else m >= 0.5) for i, m in ref_mean.items()}
    items = {iid: v["item"] for iid, v in view.items() if v["item"]["operator"] == op}
    res = {"n_items": len(items), "n_groups": len(groups),
           "ref_positive_rate": _r(st.mean([x for x in label.values() if x is not None]) if label else None)}
    # reference reliability (O1)
    a, b = [], []
    for iid, v in view.items():
        if v["item"]["operator"] != op:
            continue
        x = [evaluator_effect(v, n, op, "m3s" if op == "partial_evidence" else "cb") for n in REF]
        if None not in x:
            a.append(x[0] >= 0.5); b.append(x[1] >= 0.5)
    res["reference_kappa"] = _r(kappa(a, b))
    res["reference_n"] = len(a)
    pairs0 = None
    out = {}
    for name, eff in cfgs.items():
        m4 = name in M4_CONFIGS
        ids = [i for i in items if eff.get(i) is not None and label.get(i) is not None]
        d = {"coverage": _r(len(ids) / max(1, len(items)))}
        d["vs_reference"] = {k: _r(x) for k, x in binstats([eff[i] >= 0.5 for i in ids], [label[i] for i in ids]).items()}
        rew = {i: full_reward(items[i], eff[i], m4) for i in ids}
        for key, score in (("effect", eff), ("reward", rew)):
            pairs = group_pairs(groups, score, label)
            byp = defaultdict(list)
            for p in pairs:
                byp[p[0]].append(p)
            d[f"auc_within_{key}"] = _r(auc_from(pairs))
            d[f"auc_within_{key}_ci"] = ci(cluster_boot([g["page_id"] for g in groups],
                                                         lambda s, byp=byp: auc_from(resample_pairs(byp, s))))
            if key == "effect":
                d["informative_groups"] = len(pairs)
                d["_pairs_by_page"] = byp
        # signal availability: groups whose effect varies among their valid passages
        var = [len({eff.get(i) for i in g["valid_item_ids"] if eff.get(i) is not None}) > 1 for g in groups]
        d["signal_groups_share"] = _r(sum(var) / len(var)) if var else None
        # offline best-of-group selection by the config's full reward, scored by the reference label
        picks = {}
        for g in groups:
            c = [i for i in g["valid_item_ids"] if i in rew and ref_mean.get(i) is not None]
            if c:
                best = max(c, key=lambda i: (rew[i], -c.index(i)))
                picks[g["group_id"]] = (g["page_id"], float(label[best]), st.mean(float(label[i]) for i in c))
        d["_picks"] = picks
        d["selected_ref_effect"] = _r(st.mean(p[1] for p in picks.values())) if picks else None
        d["random_pick_ref_effect"] = _r(st.mean(p[2] for p in picks.values())) if picks else None
        out[name] = d
    # paired comparisons vs R0
    base = out["R0"]
    for name, d in out.items():
        if name == "R0":
            continue
        byp0, byp1 = base["_pairs_by_page"], d["_pairs_by_page"]
        pages = [g["page_id"] for g in groups]
        d["delta_auc_within_effect"] = _r((d["auc_within_effect"] or 0) - (base["auc_within_effect"] or 0)) \
            if d["auc_within_effect"] is not None and base["auc_within_effect"] is not None else None
        d["delta_auc_within_effect_ci"] = ci(cluster_boot(pages, lambda s: _diff(auc_from(resample_pairs(byp1, s)),
                                                                                  auc_from(resample_pairs(byp0, s)))))
        common = sorted(set(d["_picks"]) & set(base["_picks"]))
        byg = defaultdict(list)
        for gid in common:
            byg[d["_picks"][gid][0]].append(d["_picks"][gid][1] - base["_picks"][gid][1])
        d["delta_selected_ref_effect"] = _r(st.mean(x for v in byg.values() for x in v)) if common else None
        d["delta_selected_ref_effect_ci"] = ci(cluster_boot(pages, lambda s: _mean([x for p in s for x in byg.get(p, [])])))
        # precision difference (paired by item, clustered by page)
        d["delta_precision_ci"] = _precision_delta_ci(cfgs["R0"], cfgs[name], label, items)
        d["delta_precision"] = _diff(d["vs_reference"]["precision"], base["vs_reference"]["precision"])
    for d in out.values():
        d.pop("_pairs_by_page", None)
        d.pop("_picks", None)
    res["configs"] = out
    res["costs"] = costs
    return res


def _precision_delta_ci(e0: dict, e1: dict, label: dict, items: dict):
    byp = defaultdict(list)
    for i, it in items.items():
        if e0.get(i) is not None and e1.get(i) is not None and label.get(i) is not None:
            byp[it["page_id"]].append((e0[i] >= 0.5, e1[i] >= 0.5, label[i]))

    def stat(s):
        rows = [r for p in s for r in byp.get(p, [])]
        p0 = [r[2] for r in rows if r[0]]
        p1 = [r[2] for r in rows if r[1]]
        return None if not p0 or not p1 else sum(p1) / len(p1) - sum(p0) / len(p0)
    return ci(cluster_boot(sorted(byp), stat))


def _diff(a, b):
    return None if a is None or b is None else a - b


def _mean(x):
    return sum(x) / len(x) if x else None


def _r(x, n=4):
    return None if x is None else round(x, n)


# ------------------------------------------------------------------ costs, latency, availability

def evaluator_stats(set_items: list[dict]) -> dict:
    prices = PriceTable.from_json(PRICES)
    out = {}
    replies = load_replies()
    for name, ((mid, mt, role), cache) in replies.items():
        recs = []
        for q in requests_for(set_items):
            r = cache.get(cache_key(mid, q["prompt"], mt))
            if r is not None:
                recs.append(r)
        ok = [r for r in recs if not r.get("error")]
        lat = sorted(r["latency_s"] for r in ok)
        usd = sum(prices.cost(mid, r["input_tokens"] or 0, r["output_tokens"] or 0) for r in ok)
        out[name] = {"role": role, "model_id": mid, "max_tokens": mt, "requests": len(recs),
                     "errors": len(recs) - len(ok), "error_examples": sorted({r["error"][:80] for r in recs if r.get("error")})[:3],
                     "truncated_share": _r(sum(r.get("finish_reason") == "length" for r in ok) / len(ok)) if ok else None,
                     "usd": round(usd, 4), "usd_per_request": _r(usd / len(ok), 7) if ok else None,
                     "mean_in": _r(st.mean(r["input_tokens"] or 0 for r in ok), 1) if ok else None,
                     "mean_out": _r(st.mean(r["output_tokens"] or 0 for r in ok), 1) if ok else None,
                     "latency_p50": lat[len(lat) // 2] if lat else None,
                     "latency_p95": lat[int(0.95 * (len(lat) - 1))] if lat else None,
                     "latency_mean": _r(st.mean(lat), 3) if lat else None}
    return out


def training_load() -> dict:
    """Training-valid partial / conflict passages per GRPO step, from the RL-P4a rollouts."""
    n = defaultdict(int)
    steps = 0
    for s in (11, 22, 33):
        rows = jl(D / "train_rollouts" / f"s{s}.jsonl")
        steps += len(rows) // 32
        for r in rows:
            if r["status"] == "valid" and r["operator"] in OPS:
                n[r["operator"]] += 1
    return {op: n[op] / steps for op in OPS}


def config_cost(stats: dict, load: dict, esc: dict) -> dict:
    """Projected evaluator USD per 200-step run and added evaluator wall time per step (WORKERS-way parallel)."""
    def per_item(name, op):
        s = stats[name]
        calls = 1 if op == "partial_evidence" else 2
        return (s["usd_per_request"] or 0) * calls, (s["latency_mean"] or 0), (s["latency_p95"] or 0), calls
    out = {}
    plans = {"R0": [("gemma4b", 1.0)], "R0'": [("gemma4b", 1.0)], "R2": [(n, 1.0) for n in CANDS]}
    for cfg, n in (("R1a", "gemma27b"), ("R1b", "nemotron"), ("R1c", "novalite")):
        if n in CANDS:
            plans[cfg] = [(n, 1.0)]
    for cfg, plan in plans.items():
        usd = secs = 0.0
        for op in OPS:
            conflict_r0 = cfg == "R0" and op == "conflict_evidence"
            for name, frac in plan:
                c, lm, lp, calls = per_item(name, op)
                if conflict_r0:
                    c, calls = c / 2, 1
                usd += load[op] * frac * c * 200
                secs += max(lp, load[op] * frac * calls / WORKERS * lm)
        out[cfg] = {"usd_per_run": round(usd, 3), "reader_seconds_per_step": round(secs, 2)}
    for second in CANDS:
        usd = secs = 0.0
        for op in OPS:
            c4, l4, p4, k4 = per_item("gemma4b", op)
            c2, l2, p2, k2 = per_item(second, op)
            usd += load[op] * (c4 + esc[op] * c2) * 200
            secs += max(p4, load[op] * k4 / WORKERS * l4) + max(p2, load[op] * esc[op] * k2 / WORKERS * l2)
        out[f"R3[{second}]"] = {"usd_per_run": round(usd, 3), "reader_seconds_per_step": round(secs, 2)}
    return out


# ------------------------------------------------------------------ validity dominance (within-group variance)

def validity_share(groups: list[dict], view: dict, op: str, cfg_eff: dict, m4: bool) -> float | None:
    tot = btw = 0.0
    for g in groups:
        if g["operator"] != op:
            continue
        rew = list(g["reward"])
        valid_pos = [k for k, s in enumerate(g["status"]) if s == "valid"]
        for k, iid in zip(valid_pos, g["valid_item_ids"]):
            e = cfg_eff.get(iid)
            if e is not None:
                rew[k] = full_reward(view[iid]["item"], e, m4)
        mu = st.mean(rew)
        tiers = defaultdict(list)
        for s, r in zip(g["status"], rew):
            tiers[s].append(r)
        tot += sum((r - mu) ** 2 for r in rew)
        btw += sum(len(v) * (st.mean(v) - mu) ** 2 for v in tiers.values())
    return _r(btw / tot) if tot else None


# ------------------------------------------------------------------ commands

def analyse(st_name: str, cascade_second: str | None = None) -> dict:
    items = jl(D / f"items_{st_name}.jsonl")
    groups = jl(D / f"groups_{st_name}.jsonl")
    view = item_view(items, load_replies())
    stats = evaluator_stats(items)
    load = training_load()
    out = {"set": st_name, "reader_stats": stats, "training_valid_per_step": {k: round(v, 3) for k, v in load.items()}}
    esc = {op: escalation_rate(view, op) for op in OPS}
    out["escalation_rate_gemma4b"] = {k: _r(v) for k, v in esc.items()}
    costs = config_cost(stats, load, esc)
    out["projected_costs"] = costs
    # partial reply classes and position bias per evaluator
    cls_dist, pos_bias = {}, {}
    for name in EVALUATORS:
        c = defaultdict(int)
        gf = af = n = flip = 0
        cc = defaultdict(int)
        for v in view.values():
            x = v.get(name)
            if x is None:
                continue
            if v["item"]["operator"] == "partial_evidence":
                c[x["cls"]] += 1
            else:
                n += 1; gf += x["gold_first"]; af += x["alt_first"]; flip += x["gold_first"] == x["alt_first"]
                for k in x["cls"].values():
                    cc[k] += 1
        tot = sum(c.values())
        cls_dist[name] = {k: _r(c[k] / tot) for k in RE.PARTIAL_CLASSES} if tot else None
        tc = sum(cc.values())
        pos_bias[name] = {"n": n, "effect_conflict_second": _r(gf / n) if n else None,
                          "effect_conflict_first": _r(af / n) if n else None,
                          "order_consistency": _r(flip / n) if n else None,
                          "classes": {k: _r(cc[k] / tc) for k in ("alternate", "gold", "both", "abstain", "other", "ambiguous")} if tc else None}
    out["partial_classes"] = cls_dist
    out["conflict_position"] = pos_bias
    # R3 second stage: chosen on calibration only (best within-group effect AUC, ties -> cheaper)
    if cascade_second is None:
        best = None
        for second in CANDS:
            r = [evaluate_op(view, groups, op, second, {}) for op in OPS]
            a = st.mean([(x["configs"]["R3"]["auc_within_effect"] or 0) for x in r])
            c = costs[f"R3[{second}]"]["usd_per_run"]
            if best is None or (a, -c) > (best[1], -best[2]):
                best = (second, a, c)
        cascade_second = best[0]
    out["cascade_second"] = cascade_second
    costs["R3"] = costs[f"R3[{cascade_second}]"]
    for op in OPS:
        out[op] = evaluate_op(view, groups, op, cascade_second, costs)
        cfgs = config_effects(view, op, cascade_second)
        out[op]["validity_tier_share"] = {name: validity_share(groups, view, op, eff, name in M4_CONFIGS)
                                          for name, eff in cfgs.items()}
    return out


CANDIDATE_CONFIGS = tuple(c for c, n in (("R0'", None), ("R1a", "gemma27b"), ("R1b", "nemotron"), ("R1c", "novalite"),
                                         ("R2", None), ("R3", None)) if n is None or n in CANDS)


def _nz(x, default):
    return default if x is None else x


def criteria(res: dict, name: str, *, use_ci: bool) -> dict:
    """G-P4R-1 criteria O1–O8 for one configuration (point estimates on C; registered CIs on V).
    Missing values (None) always fail a criterion."""
    pe, ce = res["partial_evidence"], res["conflict_evidence"]
    p, c = pe["configs"][name], ce["configs"][name]
    lo = (lambda x: None if x is None else x[0])
    NEG = float("-inf")
    o = {}
    o["O1_reference_reliability"] = all(_nz(x["reference_kappa"], NEG) >= 0.40 for x in (pe, ce))
    o["O2_conflict_discrimination"] = _nz(c["auc_within_effect"], NEG) >= 0.65 and (
        _nz(lo(c["delta_auc_within_effect_ci"]), NEG) > 0 if use_ci else _nz(c["delta_auc_within_effect"], NEG) > 0)
    rec = p["vs_reference"]["recall"]
    if use_ci:
        prec_ok = _nz(lo(p["delta_precision_ci"]), NEG) > 0
        auc_ok = _nz(lo(p["delta_auc_within_effect_ci"]), NEG) > -0.03
    else:
        prec_ok = _nz(p["delta_precision"], NEG) > 0
        auc_ok = _nz(p["delta_auc_within_effect"], NEG) >= -0.03
    o["O3_partial_precision"] = _nz(rec, NEG) >= 0.85 and prec_ok and auc_ok
    o["O4_order_robust"] = name in CANDIDATE_CONFIGS          # every candidate uses M2 (both orders)
    o["O5_signal"] = all(_nz(x["configs"][name]["signal_groups_share"], NEG) >=
                         max(0.20, _nz(x["configs"]["R0"]["signal_groups_share"], 0.0)) for x in (pe, ce))
    d = [x["configs"][name] for x in (pe, ce)]
    up = [(_nz(lo(z["delta_selected_ref_effect_ci"]), NEG) > 0) if use_ci else (_nz(z["delta_selected_ref_effect"], NEG) > 0)
          for z in d]
    o["O6_selection"] = any(up) and all(_nz(z["delta_selected_ref_effect"], NEG) >= -0.03 for z in d)
    cost = res["projected_costs"][name]
    r0 = res["projected_costs"]["R0"]
    o["O7_cost_latency"] = cost["usd_per_run"] <= 2.50 and cost["reader_seconds_per_step"] - r0["reader_seconds_per_step"] <= 5.0
    o["O8_invariants"] = True        # verdicts untouched by construction; tests/test_rl_p4r_reward.py
    o["PASS"] = all(o.values())
    return o


def cmd_select() -> None:
    res = analyse("calib")
    elig = {n: criteria(res, n, use_ci=False) for n in CANDIDATE_CONFIGS}
    ok = [n for n in CANDIDATE_CONFIGS if elig[n]["PASS"]]
    chosen = min(ok, key=lambda n: (res["projected_costs"][n]["usd_per_run"], CANDIDATE_CONFIGS.index(n))) if ok else None
    sel = {"selected_config": chosen, "cascade_second": res["cascade_second"], "eligible_on_calib": ok,
           "criteria_on_calib": elig, "rule": "cheapest configuration meeting O1–O8 point estimates on the calibration set"}
    R.mkdir(parents=True, exist_ok=True)
    (R / "calib_results.json").write_text(json.dumps(res, indent=1))
    (R / "selection.json").write_text(json.dumps(sel, indent=1))
    print(json.dumps(sel, indent=1))


def cmd_validate() -> None:
    sel_path = R / "selection.json"
    rel = sel_path.relative_to(HERE.parent.parent)
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(rel)], cwd=HERE.parent.parent,
                             capture_output=True).returncode == 0
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(rel)], cwd=HERE.parent.parent).returncode == 0
    if not (tracked and clean):
        raise SystemExit("selection.json must be committed unchanged before the validation set is opened")
    sel = json.loads(sel_path.read_text())
    res = analyse("valid", cascade_second=sel["cascade_second"])
    gate = {"selected_config": sel["selected_config"]}
    if sel["selected_config"]:
        gate["criteria"] = criteria(res, sel["selected_config"], use_ci=True)
        gate["G-P4R-1"] = "PASS" if gate["criteria"]["PASS"] else "FAIL"
    else:
        gate["G-P4R-1"] = "FAIL (no configuration met the criteria on the calibration set)"
    res["gate"] = gate
    res["descriptive_criteria_all_configs"] = {n: criteria(res, n, use_ci=True) for n in CANDIDATE_CONFIGS}
    (R / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(gate, indent=1))


def cmd_preflight() -> None:
    items = [r for st_name in ("calib", "valid") for r in jl(D / f"items_{st_name}.jsonl")]
    stats = evaluator_stats(items)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    {"select": cmd_select, "validate": cmd_validate, "preflight": cmd_preflight}[sys.argv[1]]()
