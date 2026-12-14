"""Paper 3 / RL-P4R7 S5: matcher validation and R1 reward evaluation on the confirmation set (CPU, $0).

    python scripts/rl_p4r7_eval.py --progress                        # labelled rows only
    python scripts/rl_p4r7_eval.py --provenance human                # -> reports/rl_p4r7/validation.json

Rules: docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md sections 4-6 (pre-registered, D097). This script was written and
committed before any label existed. It refuses to run on an incomplete sheet, if a frozen file changed, if a row
changed, or if recomputed predictions differ from the sealed key. ``--provenance`` states who wrote the labels: if
it is not ``human``, the M-criteria count as not met (section 3).

The three kinds of result are kept apart in the output: ``matcher`` (accuracy against the labels), ``ranking``
(concordance of each reward with the panel target) and ``best_of_n`` (the top choice's target minus the group mean).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_audits as AU  # noqa: E402
import rl_p4r4_diversity as DV  # noqa: E402
import rl_p4r5_ablation as AB  # noqa: E402
import rl_p4r5_match as M3  # noqa: E402
import rl_p4r6_blind as B6  # noqa: E402
import rl_p4r6_eval as E6  # noqa: E402
import rl_p4r7_blind as S3  # noqa: E402
import rl_p4r7_match as V4  # noqa: E402
import rl_p4r7_r1 as R1  # noqa: E402

OUT = S3.OUT / "validation.json"
PANEL = ("kimi", "minimax", "mistral")
TRAIN = "gemma4b"
REPS, BOOT_SEED = 2000, 2026
M1_ACC, M1_LOWER, M2_MARGIN = 0.90, 0.80, -0.05


# ------------------------------------------------------------------ checks

def check_frozen(rows: list[dict], key: dict, recompute: bool = True) -> None:
    freeze = json.loads(S3.FREEZE.read_text())["sha256"]
    if key["freeze_sha256"] != freeze:
        raise SystemExit("sealed key and freeze.json disagree")
    changed = [f for f, h in freeze.items() if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != h]
    if changed:
        raise SystemExit(f"frozen files changed: {changed}")
    ex = {e["annotation_id"]: e for e in key["examples"]}
    if {r["annotation_id"] for r in rows} != set(ex):
        raise SystemExit("sheet and sealed key list different rows")
    bad = [r["annotation_id"] for r in rows if r["row_check"] != ex[r["annotation_id"]]["row_check"]]
    if bad:
        raise SystemExit(f"rows changed: {bad}")
    if recompute:
        fr = {(r["item"]["item_id"], r["reader"], r["alt_first"]): r for r in S3.frame()}
        for e in ex.values():
            r = fr[(e["item_id"], e["reader"], e["alt_first"])]
            if (r["v2"], r["v3"], r["v4"]) != (e["v2"], e["v3"], e["v4"]):
                raise SystemExit(f"{e['annotation_id']}: recomputed predictions differ from the sealed key")


# ------------------------------------------------------------------ matcher (section 4)

def joined(rows: list[dict], key: dict) -> tuple[list[dict], list[str]]:
    ex = {e["annotation_id"]: e for e in key["examples"]}
    used, unclear = [], []
    for r in rows:
        e, cat = ex[r["annotation_id"]], r["h_category"].strip().lower()
        op = e["operator"]
        if cat == "unclear":
            unclear.append(r["annotation_id"])
            continue
        if cat not in E6.CATEGORIES[op]:
            raise SystemExit(f"{r['annotation_id']}: {cat!r} is not a {op} category")
        used.append({**e, "human_fine": cat, "human_strict": B6.strict(op, "v3", cat),
                     "human_coarse": B6.coarse(op, "human", cat),
                     "h_ack": r["h_acknowledges_conflict"].strip().lower(), "h_abstains": r["h_abstains"].strip().lower()})
    return used, unclear


def paired(rows: list[dict], a: str, b: str, seed: int = BOOT_SEED, reps: int = REPS) -> dict:
    """Strict-indicator accuracy of matcher a minus matcher b; group-cluster percentile bootstrap."""
    by_g = defaultdict(list)
    for r in rows:
        by_g[r["group_id"]].append(r)
    gs = sorted(by_g)

    def acc(rs, m):
        return sum(r["human_strict"] == r[f"{m}_strict"] for r in rs) / len(rs)
    rng, diffs = random.Random(seed), []
    for _ in range(reps):
        s = [r for g in (rng.choice(gs) for _ in gs) for r in by_g[g]]
        diffs.append(acc(s, a) - acc(s, b))
    diffs.sort()
    return {"diff": round(acc(rows, a) - acc(rows, b), 4),
            "ci": [round(diffs[int(0.025 * reps)], 4), round(diffs[int(0.975 * reps) - 1], 4)]}


def matcher_unit(rows: list[dict]) -> dict:
    y = [r["human_strict"] for r in rows]
    out = {"n": len(rows)}
    for m in ("v2", "v3", "v4"):
        p = [r[f"{m}_strict"] for r in rows]
        k = sum(a == b for a, b in zip(y, p))
        out[m] = {"strict_accuracy": round(k / len(rows), 4) if rows else None, "wilson": E6.wilson(k, len(rows)),
                  "strict_macro_f1": round(E6.macro_f1(y, p), 4) if rows else None,
                  "strict_per_class": E6.per_class(y, p),
                  "coarse_accuracy": round(sum(r["human_coarse"] == r[f"{m}_coarse"] for r in rows) / len(rows), 4)
                  if rows else None}
    for m in ("v3", "v4"):
        yf, pf = [r["human_fine"] for r in rows], [r[m] for r in rows]
        out[m]["fine"] = E6.matcher_block(yf, pf)
    if rows:
        for b in ("v2", "v3"):
            out[f"v4_minus_{b}"] = {**paired(rows, "v4", b),
                                    "mcnemar": E6.mcnemar_exact(y, [r[f"{b}_strict"] for r in rows],
                                                                [r["v4_strict"] for r in rows])}
    return out


def m_criteria(unit: dict, provenance: str) -> dict:
    v4 = unit["v4"]
    m1 = v4["strict_accuracy"] is not None and v4["strict_accuracy"] >= M1_ACC and v4["wilson"][0] >= M1_LOWER
    m2 = all(unit[f"v4_minus_{b}"]["ci"][0] > M2_MARGIN for b in ("v2", "v3"))
    return {"M1": m1, "M2": m2, "labels_human": provenance == "human",
            "validated": bool(m1 and m2 and provenance == "human")}


def dimensions(rows: list[dict]) -> dict:
    out = {}
    conf = [r for r in rows if r["operator"] == "conflict_evidence" and r["h_ack"] in ("yes", "no")]
    if conf:
        out["acknowledgement_v4"] = E6.matcher_block([r["h_ack"] for r in conf],
                                                     ["yes" if r["v4"].endswith("_ack") else "no" for r in conf])
    ab = [r for r in rows if r["h_abstains"] in ("yes", "no")]
    if ab:
        out["abstention_v4"] = E6.matcher_block([r["h_abstains"] for r in ab],
                                                ["yes" if r["v4"] == "abstention" else "no" for r in ab])
    return out


# ------------------------------------------------------------------ reward (section 5)

def strict_of(matcher: str, it: dict, rec: dict | None) -> float | None:
    if rec is None:
        return None
    c = V4.classify(it, rec)
    op = it["operator"]
    if matcher == "v4":
        return V4.strict(op, c["v4"])
    if matcher == "v2":
        return None if c["v2"] == "technical_failure" else float(B6.strict(op, "v2", c["v2"]))
    return M3.registered_strict(it, c["registered"])


def panel_target(it: dict, reps: dict, matcher: str) -> float | None:
    vals = []
    for n in PANEL:
        xs = [strict_of(matcher, it, rec) for rec in reps[(it["item_id"], n)].values()]
        xs = [x for x in xs if x is not None]
        if xs:
            vals.append(sum(xs) / len(xs))
    return sum(vals) / len(vals) if vals else None


def candidates(validated: dict) -> tuple[dict, dict]:
    its = S3.items()
    reps = S3.replies(its)
    meta = DV._prompt_meta()
    groups = defaultdict(list)
    for it in its:
        groups[it["group_id"]].append(it)
    cands = {}
    for gid, gi in groups.items():
        for it in gi:
            op = it["operator"]
            peers = [o["passage"] for o in gi if o["item_id"] != it["item_id"]]
            sup = meta.get(it["prompt_id"], {}).get("supporting_sentence")
            logged, pen = AB.comp(it), float(it.get("penalty") or 0.0)
            rew = {"R0": float(it["reward"]), "R1-E0": R1.r1_reward(it, logged, pen, peers, sup)}
            if validated.get(op):
                rew["R1-E4"] = R1.r1_reward(it, logged, pen, peers, sup, "E4",
                                            {o: r for o, r in reps[(it["item_id"], TRAIN)].items()})
            main = "v4" if validated.get(op) else "v2"
            alt = "v2" if main == "v4" else "registered"
            _, secondary = AB.pres_target_aware(it["source_passage"], it["passage"], it["gold_answer"], sup)
            cands[it["item_id"]] = {
                "op": op, "group": gid, "page": it["page_id"], "passage": it["passage"], "rewards": rew,
                "T_main": panel_target(it, reps, main), "T_alt": panel_target(it, reps, alt),
                "targets_used": [main, alt],
                "flag": secondary or AU.gold_kept(it["source_passage"], it["passage"], it["gold_answer"])["kept"]}
    return cands, groups


def per_group(cands: dict, groups: dict, op: str, arm: str, target: str) -> dict:
    per = {}
    for g, gi in groups.items():
        ids = [it["item_id"] for it in gi]
        if cands[ids[0]]["op"] != op or len(ids) < 2 or arm not in cands[ids[0]]["rewards"]:
            continue
        rew = [cands[i]["rewards"][arm] for i in ids]
        tgt = [cands[i][target] for i in ids]
        num, den = AB.concord_counts(rew, tgt)
        bn = AB.best_of_n(rew, tgt)
        per[g] = {"num": num, "den": den, "bon": bn[0] if bn else None, "oracle": bn[1] if bn else None,
                  "page": cands[ids[0]]["page"]}
    return per


def guards(cands: dict, groups: dict, op: str, arm: str) -> dict:
    tops, flagged, dup_pairs, dup_diff = 0, 0, 0, 0
    for g, gi in groups.items():
        ids = [it["item_id"] for it in gi]
        if cands[ids[0]]["op"] != op or arm not in cands[ids[0]]["rewards"]:
            continue
        rew = {i: cands[i]["rewards"][arm] for i in ids}
        top = max(rew.values())
        tops += 1
        tied = [i for i in ids if rew[i] >= top - 1e-12]
        flagged += sum(cands[i]["flag"] for i in tied) / len(tied)
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                if cands[ids[a]]["passage"] == cands[ids[b]]["passage"]:
                    dup_pairs += 1
                    dup_diff += abs(rew[ids[a]] - rew[ids[b]]) > 1e-9
    # every candidate here is valid; invalid group members keep R0's -0.5 / -1.0, below any valid reward (>= 0.2 - 0.3 = -0.1)
    return {"groups": tops, "top_valid_share": 1.0, "top_flagged_share": round(flagged / tops, 4) if tops else None,
            "identical_pairs": dup_pairs, "identical_pairs_reward_differs": dup_diff}


def reward_eval(validated: dict) -> dict:
    cands, groups = candidates(validated)
    res = {}
    for op in S3.OPS:
        arms = ["R1-E0"] + (["R1-E4"] if validated.get(op) else [])
        unit = {"targets": next(c["targets_used"] for c in cands.values() if c["op"] == op),
                "guards": {a: guards(cands, groups, op, a) for a in ["R0", *arms]}, "arms": {}}
        base = {t: per_group(cands, groups, op, "R0", t) for t in ("T_main", "T_alt")}
        for a in arms:
            main = AB.boot_diff(per_group(cands, groups, op, a, "T_main"), base["T_main"])
            alt = AB.boot_diff(per_group(cands, groups, op, a, "T_alt"), base["T_alt"])
            rank_impr = main["d_concordance_ci"][0] > 0 and (alt["d_concordance"] or 0) >= 0
            sel_impr = main["d_best_of_n_ci"][0] > 0
            g = unit["guards"]
            guard_fail = (g[a]["top_flagged_share"] or 0) > (g["R0"]["top_flagged_share"] or 0)
            harm = main["d_concordance_ci"][1] < 0 or main["d_best_of_n_ci"][1] < 0 or guard_fail
            unit["arms"][a] = {
                "ranking": {"T_main": {k: main[k] for k in ("concordance", "concordance_R0", "d_concordance",
                                                            "d_concordance_ci")},
                            "T_alt": {k: alt[k] for k in ("concordance", "concordance_R0", "d_concordance",
                                                          "d_concordance_ci")}},
                "best_of_n": {"T_main": {k: main[k] for k in ("best_of_n", "best_of_n_R0", "d_best_of_n",
                                                              "d_best_of_n_ci")},
                              "T_alt": {k: alt[k] for k in ("best_of_n", "best_of_n_R0", "d_best_of_n",
                                                            "d_best_of_n_ci")}},
                "readings": {"ranking_improvement": rank_impr, "selection_improvement": sel_impr, "harm": harm,
                             "guard_flagged_above_R0": guard_fail}}
        res[op] = unit
    sel = {a: [op for op in res if res[op]["arms"].get(a, {}).get("readings", {}).get("selection_improvement")]
           for a in ("R1-E0", "R1-E4")}
    harm = {a: [op for op in res if res[op]["arms"].get(a, {}).get("readings", {}).get("harm")]
            for a in ("R1-E0", "R1-E4")}
    res["grpo_pilot_proposable"] = {a: bool(sel[a]) and not harm[a] and any(a in res[op]["arms"] for op in S3.OPS)
                                    for a in ("R1-E0", "R1-E4")}
    return res


# ------------------------------------------------------------------ main

def load() -> tuple[list[dict], dict]:
    with S3.SHEET.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows, json.loads(S3.KEY.read_text())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--progress", action="store_true")
    ap.add_argument("--provenance", choices=["human", "ai_assisted", "ai_drafted"])
    a = ap.parse_args()
    rows, key = load()
    done = sum(bool(r["h_category"].strip()) for r in rows)
    if a.progress:
        print(f"{done} of {len(rows)} rows have h_category")
        return
    if not a.provenance:
        raise SystemExit("--provenance is required (who wrote the labels)")
    if done != len(rows):
        raise SystemExit(f"{len(rows) - done} rows unlabelled; evaluation runs only on a complete sheet")
    check_frozen(rows, key)
    used, unclear = joined(rows, key)
    matcher = {"provenance": a.provenance, "unclear_excluded": unclear}
    validated = {}
    for op in S3.OPS:
        sub = [r for r in used if r["operator"] == op]
        unit = {s: matcher_unit([r for r in sub if r["stratum"] == s]) for s in ("random", "v4_vs_v2", "v4_vs_v3")}
        unit["criteria"] = m_criteria(unit["random"], a.provenance)
        unit["dimensions_random"] = dimensions([r for r in sub if r["stratum"] == "random"])
        validated[op] = unit["criteria"]["validated"]
        matcher[op] = unit
    res = {"matcher": matcher, "reward": reward_eval(validated)}
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    for op in S3.OPS:
        u = matcher[op]["random"]
        print(op, "random n", u["n"], {m: u[m]["strict_accuracy"] for m in ("v2", "v3", "v4")},
              "v4-v2", u["v4_minus_v2"]["ci"], "v4-v3", u["v4_minus_v3"]["ci"], matcher[op]["criteria"])
        for arm, x in res["reward"][op]["arms"].items():
            print("  ", arm, "rank", x["ranking"]["T_main"]["d_concordance"], x["ranking"]["T_main"]["d_concordance_ci"],
                  "bon", x["best_of_n"]["T_main"]["d_best_of_n"], x["best_of_n"]["T_main"]["d_best_of_n_ci"],
                  x["readings"])
    print("GRPO pilot proposable:", res["reward"]["grpo_pilot_proposable"])


if __name__ == "__main__":
    main()
