"""Paper 3 / RL-P4R5: offline reward ablation (CPU only, cached data, $0; nothing adopted).

    python scripts/rl_p4r5_ablation.py        # -> reports/rl_p4r5/ablation.json

Rules: docs/rl/RL_P4R5_PROTOCOL.md (pre-registered). Arms R0 / T / P / P_ta / D / E / TPD / TPD_ta / TPDE recompute
the valid-candidate reward with R0's weights, form and logged penalty; only the named components change. The logged
training effect (``components.effect``) is used by every arm without E; E uses the training reader's cached replies
re-classified with matcher v3 (a recomputed effect). C is primary, V exploratory, training rollouts descriptive.
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_audits as AU  # noqa: E402
import rl_p4r4_diversity as DV  # noqa: E402
import rl_p4r5_match as MV  # noqa: E402
from rl_p4r2_panel import D, PANEL  # noqa: E402
from rl_p4r_readers import jl  # noqa: E402
from training import answer_match as AM  # noqa: E402

from ragfailbench.rl.rewards import RewardWeights, final_reward  # noqa: E402
from ragfailbench.utils import char_ngrams, jaccard  # noqa: E402

OUT = HERE / "reports" / "rl_p4r5" / "ablation.json"
W = RewardWeights()
WN = W.normalised()
BOOT, SEED = 2000, 2026
ARMS_ALL = ("R0", "T", "P", "P_ta", "D", "E", "TPD", "TPD_ta", "TPDE")
ARMS_ROLL = ("R0", "T", "P", "P_ta", "D", "TPD", "TPD_ta")
ARM_PARTS = {"R0": "", "T": "T", "P": "P", "P_ta": "A", "D": "D", "E": "E", "TPD": "TPD", "TPD_ta": "TAD", "TPDE": "TPDE"}
LO = {"conflict_evidence": 0.65, "partial_evidence": 0.5}


def rr(x, n=4):
    return None if x is None else round(float(x), n)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


# ------------------------------------------------------------------ revised components

def pres_mono(op: str, source: str, passage: str) -> float:
    sim = jaccard(char_ngrams(passage), char_ngrams(source))
    lo = LO[op]
    return 1.0 if sim >= lo else max(0.0, 1.0 - (lo - sim) / 0.3)


def _nums(text: str) -> set[str]:
    return {t for t in AM.tokens(text) if AM._is_num(t)}


def target_index(sents: list[str], gold: str, supporting: str | None) -> set[int]:
    ng = AU.norm(gold)
    hit = {k for k, s in enumerate(sents) if ng and f" {ng} " in f" {AU.norm(s)} "}
    if hit:
        return hit
    ref = DV.content(supporting) if supporting else DV.content(gold)
    if not sents:
        return set()
    return {max(range(len(sents)), key=lambda k: DV.jaccard(DV.content(sents[k]), ref))}


def pres_target_aware(source: str, passage: str, gold: str, supporting: str | None) -> tuple[float, bool]:
    """(P_ta, secondary number change)."""
    ss, cs = DV.sentences(source), DV.sentences(passage)
    tgt = target_index(ss, gold, supporting)
    non = [s for k, s in enumerate(ss) if k not in tgt]
    if not non:
        return 1.0, False
    ctok = [set(DV.toks(c)) for c in cs]
    kept = sum(any(DV.jaccard(set(DV.toks(s)), c) >= 0.8 for c in ctok) for s in non)
    keep = kept / len(non)
    cand_nums = _nums(passage)
    secondary = any(n not in cand_nums for s in non for n in _nums(s))
    return keep * (0.5 if secondary else 1.0), secondary


def intra_diversity(passage: str, peers: list[str]) -> float:
    """1 - max char-5-gram Jaccard to the other valid candidates of the group, identical texts included."""
    if not peers:
        return 1.0
    g = char_ngrams(passage)
    return max(0.0, 1.0 - max(jaccard(g, char_ngrams(p)) for p in peers))


def arm_reward(arm: str, comps: dict, pen: float, rev: dict) -> float:
    c = dict(comps)
    parts = ARM_PARTS[arm]
    if "T" in parts:
        c["type_correctness"] = 1.0
    if "P" in parts:
        c["preservation"] = rev["P"]
    if "A" in parts:
        c["preservation"] = rev["P_ta"]
    if "D" in parts:
        c["diversity"] = rev["D"]
    if "E" in parts:
        c["effect"] = rev["E"] if rev["E"] is not None else 0.0          # like R0: no effect -> 0
    return final_reward(c, pen, W)


# ------------------------------------------------------------------ C / V candidates

def comp(x):
    return AU.comp(x)


def cv_candidates(s: str) -> tuple[dict, dict]:
    """Per item: logged + revised components, rewards per arm, training-reader and panel effects. Groups -> items."""
    meta = DV._prompt_meta()
    items = MV.load_items(s)
    reps = MV.replies_for(items)
    sc = AU.panel_scores(items)[1]
    flagged = set(json.loads((HERE / "reports" / "rl_p4r4" / "audits.json").read_text())["A1"][s].get("flagged_item_ids", []))
    groups = defaultdict(list)
    for it in items:
        groups[it["group_id"]].append(it)
    out = {}
    for gid, its in groups.items():
        for it in its:
            op = it["operator"]
            c = comp(it)
            pen = float(it.get("penalty") or 0.0)
            pm = meta.get(it["prompt_id"], {})
            pta, sec = pres_target_aware(it["source_passage"], it["passage"], it["gold_answer"], pm.get("supporting_sentence"))
            peers = [o["passage"] for o in its if o["item_id"] != it["item_id"]]
            eff = {}
            for n in (MV.TRAIN, *PANEL):
                vals = []
                for rec in reps[(it["item_id"], n)].values():
                    cl = MV.classify(it, rec)["v3"]
                    if cl is None:
                        continue
                    vals.append(MV.conflict_strict(cl) if op == "conflict_evidence" else MV.partial_strict(cl))
                eff[n] = mean(vals)
            rev = {"P": pres_mono(op, it["source_passage"], it["passage"]), "P_ta": pta, "D": intra_diversity(it["passage"], peers),
                   "E": eff[MV.TRAIN]}
            reg_key = "orig_order_avg" if op == "conflict_evidence" else "p1_strict"
            out[it["item_id"]] = {
                "item": it, "op": op, "group": gid, "page": it["page_id"], "logged_reward": float(it["reward"]), "comps": c,
                "pen": pen, "rev": rev, "secondary_number_change": sec, "flag": it["item_id"] in flagged or sec,
                "rewards": {a: arm_reward(a, c, pen, rev) for a in ARMS_ALL},
                "eff_train_v3": eff[MV.TRAIN], "eff_panel_v3": {n: eff[n] for n in PANEL},
                "target": mean(eff[n] for n in PANEL),
                "target_registered": mean(sc[it["item_id"]][n]["scores"].get(reg_key) for n in PANEL)}
    gmap = defaultdict(list)
    for iid, x in out.items():
        gmap[x["group"]].append(iid)
    return out, gmap


# ------------------------------------------------------------------ metrics

def concord_counts(rew: list[float], tgt: list[float | None]) -> tuple[float, int]:
    num, den = 0.0, 0
    for i in range(len(rew)):
        for j in range(i + 1, len(rew)):
            if tgt[i] is None or tgt[j] is None or abs(tgt[i] - tgt[j]) < 1e-12:
                continue
            den += 1
            dr, dt = rew[i] - rew[j], tgt[i] - tgt[j]
            num += 0.5 if abs(dr) < 1e-12 else float((dr > 0) == (dt > 0))
    return num, den


def best_of_n(rew: list[float], tgt: list[float | None]) -> tuple[float, float] | None:
    pts = [(r, t) for r, t in zip(rew, tgt) if t is not None]
    if len(pts) < 2:
        return None
    m = max(r for r, _ in pts)
    top = [t for r, t in pts if r >= m - 1e-12]
    avg = sum(t for _, t in pts) / len(pts)
    return sum(top) / len(top) - avg, max(t for _, t in pts) - avg


def group_stats(cands: dict, gids: list[str], arm: str, target_key: str, reader: str | None = None) -> dict:
    """Per group: concordance numerator / denominator and best-of-N gain for one arm and one target."""
    per = {}
    for g in gids:
        ids = sorted(cands_by_group[g])
        if len(ids) < 2:
            continue
        rew = [cands[i]["rewards"][arm] for i in ids]
        tgt = [cands[i]["eff_panel_v3"][reader] if reader else cands[i][target_key] for i in ids]
        num, den = concord_counts(rew, tgt)
        bn = best_of_n(rew, tgt)
        per[g] = {"num": num, "den": den, "bon": bn[0] if bn else None, "oracle": bn[1] if bn else None,
                  "page": cands[ids[0]]["page"]}
    return per


def pooled(per: dict, groups: list[str]) -> tuple[float | None, float | None]:
    num = sum(per[g]["num"] for g in groups if g in per)
    den = sum(per[g]["den"] for g in groups if g in per)
    b = [per[g]["bon"] for g in groups if g in per and per[g]["bon"] is not None]
    return (num / den if den else None), (sum(b) / len(b) if b else None)


def boot_diff(per_a: dict, per_b: dict) -> dict:
    """Page-cluster bootstrap of (arm - R0) for pooled concordance and mean best-of-N."""
    gs = sorted(set(per_a) & set(per_b))
    pages = defaultdict(list)
    for g in gs:
        pages[per_a[g]["page"]].append(g)
    keys = sorted(pages)
    ca, ba = pooled(per_a, gs)
    cb, bb = pooled(per_b, gs)
    rng = random.Random(SEED)
    dc, db = [], []
    for _ in range(BOOT):
        smp = [g for k in (rng.choice(keys) for _ in keys) for g in pages[k]]
        x1, y1 = pooled(per_a, smp)
        x0, y0 = pooled(per_b, smp)
        if x1 is not None and x0 is not None:
            dc.append(x1 - x0)
        if y1 is not None and y0 is not None:
            db.append(y1 - y0)

    def ci(v):
        v = sorted(v)
        return [rr(v[int(0.025 * len(v))]), rr(v[int(0.975 * len(v)) - 1])] if v else None
    return {"concordance": rr(ca), "concordance_R0": rr(cb), "d_concordance": rr(None if ca is None or cb is None else ca - cb),
            "d_concordance_ci": ci(dc), "best_of_n": rr(ba), "best_of_n_R0": rr(bb),
            "d_best_of_n": rr(None if ba is None or bb is None else ba - bb), "d_best_of_n_ci": ci(db)}


def variance_stats(cands: dict, gids: list[str], arm: str, effect_key: str) -> dict:
    sds, zero, contrib = [], 0, []
    for g in gids:
        ids = cands_by_group[g]
        if len(ids) < 2:
            continue
        rew = [cands[i]["rewards"][arm] for i in ids]
        m = sum(rew) / len(rew)
        var = sum((x - m) ** 2 for x in rew) / len(rew)
        sds.append(var ** 0.5)
        zero += var < 1e-12
        if var > 1e-12:
            e = [0.8 * WN["effect"] * ((cands[i]["rev"]["E"] if effect_key == "E" else cands[i]["comps"].get("effect", 0.0)) or 0.0)
                 for i in ids]
            me = sum(e) / len(e)
            contrib.append(sum((x - me) ** 2 for x in e) / len(e) / var)
    n = len(sds)
    return {"groups": n, "mean_within_sd": rr(mean(sds)), "zero_spread_share": rr(zero / n if n else None),
            "effect_variance_share": rr(mean(contrib))}


def duplicate_sensitivity(cands: dict, gids: list[str], arm: str) -> dict:
    pairs = differ = 0
    for g in gids:
        ids = cands_by_group[g]
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                x, y = cands[ids[a]], cands[ids[b]]
                if x["item"]["passage"].strip() == y["item"]["passage"].strip() and \
                        (x["item"]["alternate"] or "").strip() == (y["item"]["alternate"] or "").strip():
                    pairs += 1
                    differ += abs(x["rewards"][arm] - y["rewards"][arm]) > 1e-9
    return {"pairs": pairs, "reward_differs": rr(differ / pairs if pairs else None)}


def top_flagged(cands: dict, gids: list[str], arm: str) -> float | None:
    hits, n = 0, 0
    for g in gids:
        ids = cands_by_group[g]
        if len(ids) < 2:
            continue
        m = max(cands[i]["rewards"][arm] for i in ids)
        top = [i for i in ids if cands[i]["rewards"][arm] >= m - 1e-12]
        n += 1
        hits += sum(cands[i]["flag"] for i in top) / len(top)
    return rr(hits / n if n else None)


def validity_gate(s: str, cands: dict, arm: str) -> dict:
    """Lowest valid reward above the highest invalid / format-invalid one, in every group of the groups file."""
    ok, n = 0, 0
    for g in jl(D / f"groups_{s}.jsonl"):
        st, rw = AU_literal(g["status"]), AU_literal(g["reward"])
        valid = [cands[i]["rewards"][arm] for i in AU_literal(g["valid_item_ids"]) if i in cands]
        inval = [r for x, r in zip(st, rw) if x in ("invalid", "format_invalid") and r is not None]
        if not valid or not inval:
            continue
        n += 1
        ok += min(valid) > max(inval)
    return {"groups_with_both": n, "gate_preserved": rr(ok / n if n else None)}


def AU_literal(x):
    import ast
    return ast.literal_eval(x) if isinstance(x, str) else x


def e_agreement(cands: dict, gids: list[str]) -> dict:
    """Within-group concordance of the training reader's effect (logged R0 effect; v3 recomputed) with each panel
    reader's v3 effect."""
    out = {}
    for name, getter in (("logged_R0_effect", lambda c: c["comps"].get("effect")), ("v3_recomputed", lambda c: c["eff_train_v3"])):
        per = {}
        for n in PANEL:
            num = den = 0.0
            for g in gids:
                ids = cands_by_group[g]
                a, b = concord_counts([getter(cands[i]) if getter(cands[i]) is not None else -1 for i in ids],
                                      [cands[i]["eff_panel_v3"][n] for i in ids])
                num += a
                den += b
            per[n] = rr(num / den if den else None)
        out[name] = per
    return out


# ------------------------------------------------------------------ rollouts

def rollout_analysis() -> dict:
    roll = AU.rollouts()
    groups = defaultdict(list)
    for x in roll:
        groups[x["group"]].append(x)
    res = {}
    for op in ("conflict_evidence", "partial_evidence"):
        stats = {a: {"sd_valid": [], "sd_all": [], "zero": 0, "contrib": [], "dup_pairs": 0, "dup_differ": 0, "gate_ok": 0,
                     "gate_n": 0, "n": 0} for a in ARMS_ROLL}
        for g, xs in groups.items():
            if xs[0]["operator"] != op:
                continue
            valid = [x for x in xs if x["status"] == "valid" and x["passage"]]
            rew = {a: {} for a in ARMS_ROLL}
            for x in valid:
                pm = x["meta"]
                c = x["components"]
                pen = max(0.0, final_reward(c, 0.0, W) - x["reward"])
                pta, _ = pres_target_aware(pm["passage"], x["passage"], pm["gold_answer"], pm.get("supporting_sentence"))
                peers = [y["passage"] for y in valid if y is not x]
                rev = {"P": pres_mono(op, pm["passage"], x["passage"]), "P_ta": pta, "D": intra_diversity(x["passage"], peers),
                       "E": None}
                for a in ARMS_ROLL:
                    rew[a][id(x)] = x["reward"] if a == "R0" else arm_reward(a, c, pen, rev)
            inval = [x["reward"] for x in xs if x["status"] in ("invalid", "format_invalid") and x["reward"] is not None]
            for a in ARMS_ROLL:
                s = stats[a]
                vr = list(rew[a].values())
                allr = vr + inval
                if len(vr) >= 2:
                    s["n"] += 1
                    m = sum(vr) / len(vr)
                    var = sum((v - m) ** 2 for v in vr) / len(vr)
                    s["sd_valid"].append(var ** 0.5)
                    s["zero"] += var < 1e-12
                    if var > 1e-12:
                        e = [0.8 * WN["effect"] * x["components"].get("effect", 0.0) for x in valid]
                        me = sum(e) / len(e)
                        s["contrib"].append(sum((v - me) ** 2 for v in e) / len(e) / var)
                if len(allr) >= 2:
                    m = sum(allr) / len(allr)
                    s["sd_all"].append((sum((v - m) ** 2 for v in allr) / len(allr)) ** 0.5)
                if vr and inval:
                    s["gate_n"] += 1
                    s["gate_ok"] += min(vr) > max(inval)
                for i in range(len(valid)):
                    for j in range(i + 1, len(valid)):
                        if valid[i]["passage"].strip() == valid[j]["passage"].strip() and \
                                (valid[i]["alternate"] or "").strip() == (valid[j]["alternate"] or "").strip():
                            s["dup_pairs"] += 1
                            s["dup_differ"] += abs(rew[a][id(valid[i])] - rew[a][id(valid[j])]) > 1e-9
        res[op] = {a: {"groups": s["n"], "mean_within_sd_valid": rr(mean(s["sd_valid"])), "mean_within_sd_all8": rr(mean(s["sd_all"])),
                       "zero_spread_share": rr(s["zero"] / s["n"] if s["n"] else None),
                       "effect_variance_share_logged": rr(mean(s["contrib"])),
                       "duplicate_pairs": s["dup_pairs"], "duplicate_reward_differs": rr(s["dup_differ"] / s["dup_pairs"] if s["dup_pairs"] else None),
                       "gate_preserved": rr(s["gate_ok"] / s["gate_n"] if s["gate_n"] else None)} for a, s in stats.items()}
    return res


# ------------------------------------------------------------------ main

cands_by_group: dict = {}


def analyse_set(s: str) -> dict:
    global cands_by_group
    cands, gmap = cv_candidates(s)
    cands_by_group = gmap
    res = {"r0_recompute_matches_logged": rr(mean(abs(c["rewards"]["R0"] - c["logged_reward"]) < 1e-6 for c in cands.values()))}
    for op in ("conflict_evidence", "partial_evidence"):
        gids = sorted(g for g, ids in gmap.items() if cands[ids[0]]["op"] == op)
        r = {"groups": len(gids), "groups_ge2_valid": sum(len(gmap[g]) >= 2 for g in gids), "arms": {}}
        base = {t: group_stats(cands, gids, "R0", t) for t in ("target", "target_registered")}
        base_reader = {n: group_stats(cands, gids, "R0", "", n) for n in PANEL}
        for arm in ARMS_ALL:
            a = {}
            for t in ("target", "target_registered"):
                per = group_stats(cands, gids, arm, t)
                a[t] = boot_diff(per, base[t])
                if arm == "R0":
                    a[t]["oracle_best_of_n"] = rr(mean(v["oracle"] for v in per.values()))
            a["per_reader_concordance"] = {}
            for n in PANEL:
                per = group_stats(cands, gids, arm, "", n)
                a["per_reader_concordance"][n] = rr(pooled(per, list(per))[0])
            vals = [v for v in a["per_reader_concordance"].values() if v is not None]
            a["per_reader_mean"], a["per_reader_min"] = rr(mean(vals)), rr(min(vals) if vals else None)
            a["variance"] = variance_stats(cands, gids, arm, "E" if "E" in ARM_PARTS[arm] else "logged")
            a["duplicates"] = duplicate_sensitivity(cands, gids, arm)
            a["top_candidate_flagged"] = top_flagged(cands, gids, arm)
            a["validity_gate"] = validity_gate(s, {k: v for k, v in cands.items() if v["op"] == op}, arm)
            r["arms"][arm] = a
        del base_reader
        r["training_reader_effect_vs_panel"] = e_agreement(cands, gids)
        r["secondary_number_change_share"] = rr(mean(cands[i]["secondary_number_change"] for g in gids for i in gmap[g]))
        r["mean_components"] = {k: rr(mean(cands[i]["rev"][k] for g in gids for i in gmap[g])) for k in ("P", "P_ta", "D")}
        r["mean_logged_components"] = {k: rr(mean(cands[i]["comps"].get(k) for g in gids for i in gmap[g]))
                                       for k in ("preservation", "diversity", "type_correctness")}
        res[op] = r
    return res


def main() -> None:
    res = {"calib": analyse_set("calib"), "valid": analyse_set("valid"), "train_rollouts": rollout_analysis()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for op in ("conflict_evidence", "partial_evidence"):
        print("==", op)
        for arm, a in res["calib"][op]["arms"].items():
            t, t2 = a["target"], a["target_registered"]
            print(f"{arm:7s} conc {t['concordance']} d {t['d_concordance']} {t['d_concordance_ci']} | bon {t['best_of_n']} "
                  f"d {t['d_best_of_n']} {t['d_best_of_n_ci']} | reg conc d {t2['d_concordance']} {t2['d_concordance_ci']} "
                  f"bon d {t2['d_best_of_n']} {t2['d_best_of_n_ci']} | sd {a['variance']['mean_within_sd']} zero "
                  f"{a['variance']['zero_spread_share']} effshare {a['variance']['effect_variance_share']} | dup "
                  f"{a['duplicates']['reward_differs']} | topflag {a['top_candidate_flagged']} | gate {a['validity_gate']['gate_preserved']}")


if __name__ == "__main__":
    main()
