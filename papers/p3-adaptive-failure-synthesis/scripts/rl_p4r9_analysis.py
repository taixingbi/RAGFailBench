"""Paper 3 / RL-P4R9: controlled generation analysis (CPU, cached reads, $0).

    python scripts/rl_p4r9_analysis.py stage1          # -> reports/rl_p4r9/stage1_analysis.json (gates 1-4)
    python scripts/rl_p4r9_analysis.py decide-stage1   # gate 5 from the human sheet -> stage1_decision.json
    python scripts/rl_p4r9_analysis.py stage2          # -> reports/rl_p4r9/stage2_analysis.json, final outcome

Rules: docs/rl/RL_P4R9_PROTOCOL.md (frozen before generation, D102). Selectors, best-of-N enumeration, the strategy
classifier, the evaluator-agreed-pair rule, the page bootstrap and the targets are RL-P4R8's (``rl_p4r8_analysis``),
unchanged. No matcher, reward or threshold is changed here.

Primary endpoint: ΔXR2 = arm − A0 (paired by question) of the held-out selection gain at N = all 8 candidates. XR2:
two panel evaluators select a valid candidate, the third panel evaluator's reply scores it (averaged over the 3 splits),
minus a random valid pick scored the same way. Selection and evaluation therefore never share an evaluator observation.
Target v2 (partial: strict = 'incorrect'; abstention is never a failure); registered and v4 are sensitivity columns.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r8_analysis as A  # noqa: E402

OUT = HERE / "reports" / "rl_p4r9"
OP = "partial_evidence"
ARMS = ("A0", "A1", "A3", "A4")
TREATED = ("A1", "A3", "A4")
TARGETS = ("v2", "registered", "v4")
THRESHOLD = 0.05
VALIDITY_MARGIN = 0.10
HUMAN_MARGIN = 0.05
ALPHA = 0.05
STRAT_TARGET_A4 = {"vague_replacement", "component_removal"}

# ------------------------------------------------------------------ data


def load_arm(stage: str, arm: str) -> dict:
    """RL-P4R8-style set for one arm: candidates (valid, read), groups (all 8 statuses) and the strategy of every
    parseable candidate (manipulation checks)."""
    import rl_p4r4_diversity as DV
    import rl_p4r5_match as M3
    import rl_p4r9_data as D
    import rl_p4r9_run as RUN

    from ragfailbench.rl.rewards import parse_completion

    items = D.jl(D.D / f"items_{stage}_{arm}.jsonl")
    groups = D.jl(D.D / f"groups_{stage}_{arm}.jsonl")
    evaluators = (A.TRAIN, *A.PANEL)
    reps = M3.replies_for(items, names=RUN.EVALUATORS)
    meta = DV._prompt_meta()
    by_group = defaultdict(list)
    for it in items:
        by_group[it["group_id"]].append(it)
    cand = {it["item_id"]: A.candidate(it, by_group[it["group_id"]], reps, evaluators, meta) for it in items}
    prompts = {r["prompt_id"]: r for r in D.stage_prompts(stage)}
    parsed = defaultdict(list)
    for r in D.jl(RUN.SCORED / f"{stage}_{arm}" / "scored.jsonl"):
        out, _ = parse_completion(r["completion"], OP)
        m = prompts[r["prompt_id"]]
        st = None
        if out and out.get("passage"):
            st = A.strategy({"operator": OP, "source_passage": m["passage"], "passage": out["passage"],
                             "gold_answer": m["gold_answer"], "question": m["question"]}, m.get("supporting_sentence"))
        parsed[f"{stage}_{arm}_{r['prompt_id']}"].append(st)
    return {"name": f"{stage}_{arm}", "items": {it["item_id"]: it for it in items}, "groups": groups, "cand": cand,
            "readers": evaluators, "parsed": dict(parsed)}


# ------------------------------------------------------------------ per question


def _gain(ro, C, sels, name, base):
    if not ro:
        return 0.0
    a = A.bon_group(ro, C, sels[name], len(ro))
    b = A.bon_group(ro, C, sels[base], len(ro))
    return a[1] - b[1]


def per_question(S: dict) -> dict:
    """prompt_id -> every per-question quantity the endpoints need."""
    C = S["cand"]
    sels = {t: A.selectors(OP, t, C) for t in TARGETS}
    ro_by = {g["group"]: g for g in A.rollouts(S, OP)}
    out = {}
    for g in S["groups"]:
        if g["operator"] != OP:
            continue
        gid, ro = g["group_id"], ro_by[g["group_id"]]["ro"]
        k = len(g["status"])
        vids = [x["iid"] for x in ro if x["valid"]]
        cs = [C[i] for i in vids]
        q = {"page": str(g["page_id"]), "n": k, "n_valid": sum(s == "valid" for s in g["status"]),
             "n_valid_read": len(vids)}
        q["valid_rate"] = q["n_valid"] / k
        q["valid_and_effective"] = sum(A.panel_value(c, "v2") >= A.EFFECTIVE for c in cs) / k
        for t in TARGETS:
            for base, sfx in (("random_valid", "vb"), ("random", "u")):
                q[f"xr2_{t}_{sfx}"] = _gain(ro, C, sels[t], "XR2_heldout", base)
            if t == "v2":
                for name in ("R0", "R1", "TR_to_panel", "PO_oracle", "XR"):
                    for base, sfx in (("random_valid", "vb"), ("random", "u")):
                        q[f"{name}_{sfx}"] = _gain(ro, C, sels[t], name, base)
        q["strict_level_v2"] = A.mean([A.panel_value(c, "v2") for c in cs])
        q["abstention"] = A.mean([A.panel_value(c, "abst") for c in cs])
        q["non_abstention"] = None if q["abstention"] is None else 1 - q["abstention"]
        q["agreed_pair"] = any(A.agreed_pair(cs[i], cs[j], "v2") for i in range(len(cs)) for j in range(i + 1, len(cs)))
        q["distinct_valid"] = len({c["passage"] for c in cs})
        v2c, v4c = Counter(), Counter()
        for c in cs:
            for n in A.PANEL:
                for v in c["per"].get(n, {}).values():
                    v2c[v["v2_class"]] += 1
                    v4c[v["v4_class"]] += 1
        q["v2_classes"], q["v4_classes"] = dict(v2c), dict(v4c)
        # manipulation measures
        labels = [c["strategy"]["strategy"] for c in cs]
        q["lexical"] = (A.mean([A.bigram_jaccard_dist(cs[i]["passage"], cs[j]["passage"])
                                for i in range(len(cs)) for j in range(i + 1, len(cs))]) if len(cs) >= 2 else None)
        q["strat_eff"] = A.eff_number(labels)
        q["strat_distinct"] = len(set(labels))
        par = S.get("parsed", {}).get(gid, [])
        q["a4_target_count"] = sum(1 for s in par if s and (s["strategy"] in STRAT_TARGET_A4 or s.get("distractor_retained")))
        q["clause_removal_count"] = sum(1 for s in par if s and s["strategy"] == "clause_removal")
        out[g["prompt_id"]] = q
    return out


# ------------------------------------------------------------------ paired comparison


def paired(qa: dict, q0: dict, key: str, reps: int = A.REPS, seed: int = A.SEED) -> dict:
    """Arm − A0 mean over common questions with a page-cluster bootstrap. Questions where either value is None are
    dropped from that key only."""
    import numpy as np

    ids = sorted(i for i in qa if i in q0 and qa[i].get(key) is not None and q0[i].get(key) is not None)
    if not ids:
        return {"n": 0, "mean": None}
    d = np.array([qa[i][key] - q0[i][key] for i in ids], dtype=float)
    W = A.boot_weights([qa[i]["page"] for i in ids], reps, seed)
    boot = (W @ d) / W.sum(axis=1)
    est = float(d.mean())
    lo_share, hi_share = float((boot <= 0).mean()), float((boot >= 0).mean())
    srt = np.sort(boot)

    def q(p):
        return float(srt[min(len(srt) - 1, max(0, int(p * len(srt))))])

    return {"n": len(ids), "mean": round(est, 4), "sd": round(float(d.std(ddof=1)), 4) if len(ids) > 1 else None,
            "ci95": [round(q(0.025), 4), round(q(0.975), 4)],
            "ci_bonf3": [round(q(ALPHA / 6), 4), round(q(1 - ALPHA / 6), 4)],
            "lower_one_sided_95": round(q(0.05), 4),
            "p_two_sided": round(min(1.0, 2 * min(lo_share, hi_share)), 5)}


def holm(ps: dict) -> dict:
    """Holm-adjusted p-values for {name: p}."""
    order = sorted(ps, key=lambda k: ps[k])
    m, adj, run = len(order), {}, 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k]))
        adj[k] = round(run, 5)
    return adj


def level(qs: dict, key: str):
    v = [x[key] for x in qs.values() if x.get(key) is not None]
    return round(sum(v) / len(v), 4) if v else None


def median(qs: dict, key: str):
    v = [x[key] for x in qs.values() if x.get(key) is not None]
    return statistics.median(v) if v else None


# ------------------------------------------------------------------ gates (protocol section 6)


def manipulation(arm: str, qa: dict, q0: dict) -> dict:
    if arm == "A1":
        lex = paired(qa, q0, "lexical")
        dstrat = (level(qa, "strat_eff") or 0) - (level(q0, "strat_eff") or 0)
        ok = lex["n"] > 0 and lex["ci95"][0] > 0 and abs(dstrat) <= 0.10
        return {"pass": ok, "lexical_diff": lex, "strat_eff_diff": round(dstrat, 4),
                "rule": "lexical diff 95% CI lower > 0 and |strategy effective number diff| <= 0.10"}
    if arm == "A3":
        d = paired(qa, q0, "strat_eff")
        ok = (level(qa, "strat_eff") or 0) >= 3.0 and (median(qa, "strat_distinct") or 0) >= 3 and d["n"] > 0 \
            and d["ci95"][0] > 0
        return {"pass": ok, "strat_eff": level(qa, "strat_eff"), "strat_eff_A0": level(q0, "strat_eff"),
                "median_distinct_strategies": median(qa, "strat_distinct"), "strat_eff_diff": d,
                "rule": "mean strategy effective number >= 3.0, median distinct strategies >= 3, diff 95% CI lower > 0"}
    if arm == "A4":
        d = paired(qa, q0, "a4_target_count")
        ok = (median(qa, "a4_target_count") or 0) >= 6 and (median(qa, "clause_removal_count") or 0) <= 1 \
            and d["n"] > 0 and d["ci95"][0] > 0
        return {"pass": ok, "median_target_of_8": median(qa, "a4_target_count"),
                "median_clause_removals": median(qa, "clause_removal_count"), "target_count_diff": d,
                "rule": "median >= 6 of 8 replacement / component / distractor-retained, median clause removals <= 1, "
                        "diff 95% CI lower > 0"}
    raise ValueError(arm)


def arm_summary(qs: dict) -> dict:
    keys = ("valid_rate", "valid_and_effective", "strict_level_v2", "abstention", "non_abstention", "distinct_valid",
            "lexical", "strat_eff", "a4_target_count", "clause_removal_count",
            *[f"xr2_{t}_{s}" for t in TARGETS for s in ("vb", "u")],
            *[f"{n}_{s}" for n in ("R0", "R1", "TR_to_panel", "PO_oracle", "XR") for s in ("vb", "u")])
    out = {k: level(qs, k) for k in keys}
    out["questions"] = len(qs)
    out["agreed_pair_share"] = round(sum(q["agreed_pair"] for q in qs.values()) / len(qs), 4) if qs else None
    multi = [q for q in qs.values() if q["distinct_valid"] >= 2]          # RL-P4R8 denominator (secondary)
    out["agreed_pair_share_among_ge2_distinct"] = round(sum(q["agreed_pair"] for q in multi) / len(multi), 4) if multi else None
    for cls in ("v2_classes", "v4_classes"):
        c = Counter()
        for q in qs.values():
            c.update(q[cls])
        tot = sum(c.values())
        out[cls] = {k: round(v / tot, 4) for k, v in sorted(c.items())} if tot else {}
    xr2 = out["xr2_v2_vb"]
    for n in ("R0", "R1"):
        out[f"{n}_capture_of_xr2_vb"] = round(out[f"{n}_vb"] / xr2, 4) if xr2 else None
    return out


def stage1(per_arm: dict) -> dict:
    """per_arm: arm -> per_question dict. Gates 1-4 (gate 5 needs the human sheet)."""
    q0 = per_arm["A0"]
    res = {"arms": {a: arm_summary(q) for a, q in per_arm.items()}, "comparisons": {}}
    prim = {a: paired(per_arm[a], q0, "xr2_v2_vb") for a in TREATED if a in per_arm}
    adj = holm({a: r["p_two_sided"] for a, r in prim.items() if r["n"]})
    for a in prim:
        qa = per_arm[a]
        c = {"primary_dxr2_v2_vb": {**prim[a], "p_holm": adj.get(a)},
             "dxr2_v2_uniform": paired(qa, q0, "xr2_v2_u"),
             "dxr2_registered_vb": paired(qa, q0, "xr2_registered_vb"), "dxr2_v4_vb": paired(qa, q0, "xr2_v4_vb"),
             "d_valid_rate": paired(qa, q0, "valid_rate"), "d_valid_and_effective": paired(qa, q0, "valid_and_effective"),
             "d_strict_level_v2": paired(qa, q0, "strict_level_v2"), "d_abstention": paired(qa, q0, "abstention"),
             "d_R0_vb": paired(qa, q0, "R0_vb"), "d_R1_vb": paired(qa, q0, "R1_vb"),
             "d_TR_to_panel_vb": paired(qa, q0, "TR_to_panel_vb")}
        g = {}
        g["g1_manipulation"] = manipulation(a, qa, q0)
        p = c["primary_dxr2_v2_vb"]
        g["g2_dxr2"] = {"pass": bool(p["n"] and p["mean"] >= THRESHOLD and p["mean"] > 0 and adj.get(a, 1.0) < ALPHA),
                        "mean": p["mean"], "p_holm": adj.get(a), "ci_bonf3": p.get("ci_bonf3")}
        va, v0 = res["arms"][a]["valid_rate"], res["arms"]["A0"]["valid_rate"]
        g["g3_validity"] = {"pass": va is not None and v0 is not None and va >= v0 - VALIDITY_MARGIN, "arm": va, "A0": v0}
        sa, s0 = res["arms"][a]["agreed_pair_share"], res["arms"]["A0"]["agreed_pair_share"]
        g["g4_agreed_pairs"] = {"pass": sa is not None and s0 is not None and sa >= s0, "arm": sa, "A0": s0}
        g["g5_human"] = {"pass": None, "status": "pending: blind human sheet"}
        g["passes_g1_g4"] = all(g[k]["pass"] for k in ("g1_manipulation", "g2_dxr2", "g3_validity", "g4_agreed_pairs"))
        c["gates"] = g
        res["comparisons"][a] = c
    res["sheet_arms"] = ["A0", *[a for a in TREATED if a in res["comparisons"] and res["comparisons"][a]["gates"]["passes_g1_g4"]]]
    # Author's rule (2026-12-14): no arm passes G1-G4 -> stage 1 has failed without G5; the human sheet is not requested.
    res["human_annotation_needed"] = len(res["sheet_arms"]) > 1
    res["interpretation_if_no_arm_passes"] = interpretation(res, stage2=None)
    return res


def interpretation(s1: dict, stage2: dict | None) -> str:
    """Protocol section 6, fixed in advance."""
    if stage2 is not None and stage2.get("replicated"):
        return "generation_strategy_helps"
    manip = [a for a in ("A3", "A4") if a in s1["comparisons"] and s1["comparisons"][a]["gates"]["g1_manipulation"]["pass"]]
    if manip:
        tested = [a for a in s1["comparisons"] if s1["comparisons"][a]["gates"]["g1_manipulation"]["pass"]]
        ups = [s1["comparisons"][a]["primary_dxr2_v2_vb"]["ci_bonf3"][1] for a in tested]
        if all(u is not None and u < THRESHOLD for u in ups):
            return "generation_strategy_does_not_help"
    return "inconclusive"


def conditional_power(sd: float | None, n: int, delta: float = THRESHOLD) -> float | None:
    if not sd:
        return None
    s = sd / math.sqrt(n)
    return round(0.5 * (1 + math.erf((delta / s - 1.645) / math.sqrt(2))), 3)


def decide_stage1(s1: dict, human: dict) -> dict:
    """Gate 5 per arm and the stage-2 arm: the passing arm with the largest ΔXR2 (ties: A3, A4, A1)."""
    out = {"gate5": {}, "passing": []}
    h0 = human.get("A0", {}).get("incorrect_share_random")
    for a in s1["sheet_arms"][1:]:
        ha = human.get(a, {}).get("incorrect_share_random")
        ok = ha is not None and h0 is not None and ha >= h0 - HUMAN_MARGIN
        out["gate5"][a] = {"pass": ok, "arm": ha, "A0": h0}
        if ok:
            out["passing"].append(a)
    pref = {"A3": 0, "A4": 1, "A1": 2}
    best = sorted(out["passing"], key=lambda a: (-s1["comparisons"][a]["primary_dxr2_v2_vb"]["mean"], pref[a]))
    out["stage2_arm"] = best[0] if best else None
    if out["stage2_arm"]:
        p = s1["comparisons"][out["stage2_arm"]]["primary_dxr2_v2_vb"]
        out["conditional_power_stage2_at_0.05"] = conditional_power(p["sd"], 72)
        out["conditional_power_note"] = "reported only; the stage-2 size (72) is not changed without approval"
        out["outcome_so_far"] = "stage 2 to run"
    elif len(s1["sheet_arms"]) > 1:
        # Author's rule (2026-12-14): G1-G4 passed but G5 failed -> stop and report whether a larger, separately
        # approved independent annotation study is justified. The G5 threshold and sample are not changed.
        out["outcome_so_far"] = "stops at G5 (G1-G4 passed)"
        out["g5_only_failure"] = True
        out["note"] = ("stop and report; no automatic sample expansion; a larger independent annotation study needs "
                       "separate approval and its own protocol")
        out["interpretation"] = interpretation(s1, None)
    else:
        out["outcome_so_far"] = "fails at stage 1"
        out["interpretation"] = interpretation(s1, None)
    return out


def stage2(qa: dict, q0: dict, s1qa: dict | None = None, s1q0: dict | None = None) -> dict:
    p = paired(qa, q0, "xr2_v2_vb")
    res = {"primary_dxr2_v2_vb": p, "replicated": bool(p["n"] and p["mean"] > 0 and p["lower_one_sided_95"] > 0),
           "dxr2_v2_uniform": paired(qa, q0, "xr2_v2_u"), "dxr2_registered_vb": paired(qa, q0, "xr2_registered_vb"),
           "dxr2_v4_vb": paired(qa, q0, "xr2_v4_vb"), "d_valid_rate": paired(qa, q0, "valid_rate"),
           "d_valid_and_effective": paired(qa, q0, "valid_and_effective"),
           "arms": {"A0": arm_summary(q0), "arm": arm_summary(qa)}}
    if s1qa is not None:
        pa = {f"s1_{k}": v for k, v in s1qa.items()} | {f"s2_{k}": v for k, v in qa.items()}
        p0 = {f"s1_{k}": v for k, v in s1q0.items()} | {f"s2_{k}": v for k, v in q0.items()}
        res["pooled_232"] = paired(pa, p0, "xr2_v2_vb")
    return res


# ------------------------------------------------------------------ main


def _dump(path: Path, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def main() -> None:
    import rl_p4r9_run as RUN

    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["stage1", "decide-stage1", "stage2"])
    a = ap.parse_args()
    if a.cmd == "stage1":
        per = {arm: per_question(load_arm("stage1", arm)) for arm in ARMS}
        res = stage1(per)
        _dump(OUT / "stage1_per_question.json", per)
        _dump(OUT / "stage1_analysis.json", res)
        print(json.dumps({k: v["gates"] for k, v in res["comparisons"].items()}, indent=1, default=str))
    elif a.cmd == "decide-stage1":
        s1 = json.loads((OUT / "stage1_analysis.json").read_text())
        human = json.loads((OUT / "human_stage1.json").read_text())
        if human.get("provenance") != "independent_human_no_ai":
            raise SystemExit("gate 5 needs independent human labels (no AI assistance)")
        dec = decide_stage1(s1, human["by_arm"])
        _dump(RUN.DECISION, dec)
        print(json.dumps(dec, indent=1))
    else:
        dec = json.loads(RUN.DECISION.read_text())
        arm = dec["stage2_arm"]
        if not arm:
            raise SystemExit("no stage-2 arm")
        q0, qa = per_question(load_arm("stage2", "A0")), per_question(load_arm("stage2", arm))
        s1 = json.loads((OUT / "stage1_per_question.json").read_text())
        res = stage2(qa, q0, s1[arm], s1["A0"])
        res["arm"] = arm
        res["interpretation"] = interpretation(json.loads((OUT / "stage1_analysis.json").read_text()), res)
        _dump(OUT / "stage2_per_question.json", {"A0": q0, arm: qa})
        _dump(OUT / "stage2_analysis.json", res)
        print(json.dumps({k: res[k] for k in ("primary_dxr2_v2_vb", "replicated", "interpretation")}, indent=1))


if __name__ == "__main__":
    main()
