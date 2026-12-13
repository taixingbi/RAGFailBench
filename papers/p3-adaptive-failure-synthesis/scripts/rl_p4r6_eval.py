"""Paper 3 / RL-P4R6: compare matcher v2 and v3 against the blind human labels (CPU, $0).

    python scripts/rl_p4r6_eval.py              # -> reports/rl_p4r6/validation.json (refuses until all rows are labelled)
    python scripts/rl_p4r6_eval.py --progress   # counts labelled rows only; computes nothing else

Frozen with docs/rl/RL_P4R6_PROTOCOL.md before any annotation. Before it computes anything, it checks:
- every row's content check is unchanged;
- the matcher files still match the hashes in the sealed key, so v3 cannot be tuned on this set and then scored on it;
- the predictions recomputed from the cache match the predictions frozen in the key.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r6_blind as B  # noqa: E402

OUT = B.OUT / "validation.json"
REPS, BOOT_SEED = 2000, 2026
CATEGORIES = {"conflict_evidence": set(B.C3), "partial_evidence": set(B.P3)}
EXCLUDED = "unclear"


# ------------------------------------------------------------------ metrics

def per_class(y: list[str], p: list[str]) -> dict:
    classes = sorted(set(y) | set(p))
    out = {}
    for c in classes:
        tp = sum(a == c and b == c for a, b in zip(y, p))
        npred, nsup = sum(b == c for b in p), sum(a == c for a in y)
        prec = tp / npred if npred else 0.0
        rec = tp / nsup if nsup else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[c] = {"precision": prec if npred else None, "recall": rec if nsup else None, "f1": f1,
                  "support": nsup, "predicted": npred}
    return out


def accuracy(y, p) -> float | None:
    return sum(a == b for a, b in zip(y, p)) / len(y) if y else None


def macro_f1(y, p) -> float | None:
    """Unweighted mean F1 over every class present in the human labels or the predictions (F1 = 0 if undefined)."""
    return sum(v["f1"] for v in per_class(y, p).values()) / len(set(y) | set(p)) if y else None


def confusion(y, p) -> dict:
    return {f"{a} -> {b}": c for (a, b), c in sorted(Counter(zip(y, p)).items())}


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if not n:
        return None
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def mcnemar_exact(y, a, b) -> dict:
    """Two-sided exact McNemar test on the discordant pairs (b right / a wrong vs a right / b wrong)."""
    nb = sum(yy == bb and yy != aa for yy, aa, bb in zip(y, a, b))
    na = sum(yy == aa and yy != bb for yy, aa, bb in zip(y, a, b))
    n = na + nb
    if not n:
        return {"v3_only_right": nb, "v2_only_right": na, "p": 1.0}
    tail = sum(math.comb(n, k) for k in range(min(na, nb) + 1)) / 2 ** n
    return {"v3_only_right": nb, "v2_only_right": na, "p": min(1.0, 2 * tail)}


def paired_boot(rows: list[dict], level: str, seed: int = BOOT_SEED, reps: int = REPS) -> dict:
    """v3 - v2 accuracy and macro-F1, percentile 95% CI, resampling GRPO groups with replacement."""
    by_g = defaultdict(list)
    for r in rows:
        by_g[r["group_id"]].append(r)
    groups = sorted(by_g)
    rng = random.Random(seed)
    acc, mf = [], []
    for _ in range(reps):
        s = [r for g in (rng.choice(groups) for _ in groups) for r in by_g[g]]
        y = [r[f"human_{level}"] for r in s]
        a, b = [r[f"v2_{level}"] for r in s], [r[f"v3_{level}"] for r in s]
        acc.append(accuracy(y, b) - accuracy(y, a))
        mf.append(macro_f1(y, b) - macro_f1(y, a))

    def ci(xs):
        xs = sorted(xs)
        return [round(xs[int(0.025 * len(xs))], 4), round(xs[int(0.975 * len(xs)) - 1], 4)]
    y = [r[f"human_{level}"] for r in rows]
    a, b = [r[f"v2_{level}"] for r in rows], [r[f"v3_{level}"] for r in rows]
    return {"accuracy_diff": round(accuracy(y, b) - accuracy(y, a), 4), "accuracy_diff_ci": ci(acc),
            "macro_f1_diff": round(macro_f1(y, b) - macro_f1(y, a), 4), "macro_f1_diff_ci": ci(mf)}


def verdict(ci: list[float]) -> str:
    """Pre-registered reading of a paired CI (protocol section 5)."""
    if ci[0] > 0:
        return "v3 better"
    if ci[1] < 0:
        return "v2 better"
    return "no detectable difference"


def matcher_block(y: list[str], p: list[str]) -> dict:
    k = sum(a == b for a, b in zip(y, p))
    return {"n": len(y), "accuracy": round(k / len(y), 4) if y else None, "accuracy_wilson": wilson(k, len(y)),
            "macro_f1": round(macro_f1(y, p), 4) if y else None, "per_class": per_class(y, p),
            "confusion_human_to_pred": confusion(y, p)}


def evaluate(rows: list[dict], levels=("strict", "coarse")) -> dict:
    out = {"n": len(rows)}
    for level in levels:
        y = [r[f"human_{level}"] for r in rows]
        blk = {"v2": matcher_block(y, [r[f"v2_{level}"] for r in rows]),
               "v3": matcher_block(y, [r[f"v3_{level}"] for r in rows])}
        if rows:
            blk["paired"] = paired_boot(rows, level)
            blk["paired"]["accuracy_verdict"] = verdict(blk["paired"]["accuracy_diff_ci"])
            blk["mcnemar"] = mcnemar_exact(y, [r[f"v2_{level}"] for r in rows], [r[f"v3_{level}"] for r in rows])
        out[level] = blk
    out["fine_v3_only"] = matcher_block([r["human_fine"] for r in rows], [r["v3_fine"] for r in rows])
    return out


def weighted_accuracy(rows: list[dict], frame_share: dict, level: str, matcher: str) -> float | None:
    """Sensitivity for the random stratum: answer-type cells weighted by their share of frame groups."""
    cells = defaultdict(list)
    for r in rows:
        cells[r["answer_type"]].append(r[f"human_{level}"] == r[f"{matcher}_{level}"])
    tot = sum(frame_share[t] for t in cells)
    return round(sum(frame_share[t] / tot * sum(v) / len(v) for t, v in cells.items()), 4) if cells else None


# ------------------------------------------------------------------ inputs and checks

def load(sheet: Path = B.SHEET, key_path: Path = B.KEY) -> tuple[list[dict], dict]:
    with sheet.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows, json.loads(key_path.read_text())


def check_frozen(rows: list[dict], key: dict, recompute: bool = True) -> None:
    ex = {e["annotation_id"]: e for e in key["examples"]}
    if {r["annotation_id"] for r in rows} != set(ex):
        raise SystemExit("sheet and sealed key list different annotation ids")
    bad = [r["annotation_id"] for r in rows if r["row_check"] != ex[r["annotation_id"]]["row_check"]]
    if bad:
        raise SystemExit(f"row content changed since sampling: {bad}")
    changed = [p for p, h in key["hashes"].items() if B.sha(p) != h]
    if changed:
        raise SystemExit(f"matcher files changed since the sheet was frozen: {changed}. A changed matcher is a new "
                         "version and must be validated on new labels (protocol section 6).")
    if recompute:
        fr = {(r["item"]["item_id"], r["reader"], r["alt_first"]): r for r in B.frame()}
        for e in ex.values():
            r = fr[(e["item_id"], e["reader"], e["alt_first"])]
            if (r["v2"], r["v3"]) != (e["v2"], e["v3"]):
                raise SystemExit(f"{e['annotation_id']}: recomputed predictions differ from the frozen key")


def labelled(rows: list[dict], key: dict) -> tuple[list[dict], list[dict], list[str]]:
    """Join labels with the key. Returns (rows used, rows excluded as unclear, consistency notes)."""
    ex = {e["annotation_id"]: e for e in key["examples"]}
    used, excluded, notes = [], [], []
    for r in rows:
        e, cat = ex[r["annotation_id"]], r["h_category"].strip().lower()
        op = e["operator"]
        if cat == EXCLUDED:
            excluded.append({"annotation_id": r["annotation_id"], "stratum": e["stratum"], "operator": op})
            continue
        if cat not in CATEGORIES[op]:
            raise SystemExit(f"{r['annotation_id']}: h_category {cat!r} is not a {op} category")
        notes += consistency(r, op, cat)
        used.append({**e, "human_fine": cat, "human_coarse": B.coarse(op, "human", cat),
                     "human_strict": B.strict(op, "v3", cat), "v3_fine": e["v3"],
                     "h_acknowledges_conflict": r["h_acknowledges_conflict"].strip().lower(),
                     "h_abstains": r["h_abstains"].strip().lower()})
    return used, excluded, notes


def consistency(r: dict, op: str, cat: str) -> list[str]:
    """Flags (not corrections) where the category and the dimension fields disagree."""
    f = {h: r[h].strip().lower() for h in B.HUMAN_FIELDS}
    out = []
    if op == "conflict_evidence":
        gold = f["h_names_gold"] in ("yes", "partly")
        alt = f["h_names_alternate"] == "yes"
        ack = f["h_acknowledges_conflict"] == "yes"
        want = {"correct": (True, False, False), "correct_ack": (True, False, True), "misled": (False, True, False),
                "misled_ack": (False, True, True), "both_unflagged": (True, True, False), "both_ack": (True, True, True)}
        if cat in want and (gold, alt, ack) != want[cat]:
            out.append(f"{r['annotation_id']}: {cat} but names_gold={f['h_names_gold']}, "
                       f"names_alternate={f['h_names_alternate']}, acknowledges={f['h_acknowledges_conflict']}")
    else:
        if cat == "correct_unsupported" and f["h_names_gold"] == "no":
            out.append(f"{r['annotation_id']}: correct_unsupported but names_gold=no")
        if cat == "incorrect" and f["h_factually_correct"] in ("yes", "partly"):
            out.append(f"{r['annotation_id']}: incorrect but factually_correct={f['h_factually_correct']}")
        if cat == "under_specified" and f["h_factually_correct"] == "no":
            out.append(f"{r['annotation_id']}: under_specified but factually_correct=no")
    if cat == "abstention" and f["h_abstains"] == "no":
        out.append(f"{r['annotation_id']}: abstention but abstains=no")
    return out


def dimension_agreement(rows: list[dict]) -> dict:
    """v3's acknowledgement flag (conflict) and abstention class vs the human dimension fields."""
    out = {}
    conf = [r for r in rows if r["operator"] == "conflict_evidence" and r["h_acknowledges_conflict"] in ("yes", "no")]
    if conf:
        y = ["yes" if r["h_acknowledges_conflict"] == "yes" else "no" for r in conf]
        p = ["yes" if r["v3"].endswith("_ack") else "no" for r in conf]
        out["conflict_acknowledgement"] = matcher_block(y, p)
    ab = [r for r in rows if r["h_abstains"] in ("yes", "no")]
    if ab:
        y = [r["h_abstains"] for r in ab]
        p = ["yes" if r["v3"] == "abstention" else "no" for r in ab]
        out["abstention"] = matcher_block(y, p)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--progress", action="store_true")
    args = ap.parse_args()
    rows, key = load()
    done = [r for r in rows if r["h_category"].strip()]
    if args.progress:
        print(f"{len(done)} of {len(rows)} rows have h_category")
        return
    if len(done) != len(rows):
        raise SystemExit(f"{len(rows) - len(done)} rows have no h_category; evaluation runs only on a complete sheet")
    check_frozen(rows, key)
    used, excluded, notes = labelled(rows, key)
    frame_share = {}
    for op in ("conflict_evidence", "partial_evidence"):
        g = {r["item"]["group_id"]: r["answer_type"] for r in B.frame() if r["item"]["operator"] == op}
        c = Counter(g.values())
        frame_share[op] = {t: v / sum(c.values()) for t, v in c.items()}
    res = {"excluded_unclear": excluded, "consistency_flags": notes, "units": {}}
    for op in ("conflict_evidence", "partial_evidence"):
        for stratum in ("random", "disagreement", "v3_split"):
            sub = [r for r in used if r["operator"] == op and r["stratum"] == stratum]
            if not sub:
                continue
            blk = evaluate(sub)
            if stratum == "random":
                blk["weighted_accuracy_sensitivity"] = {f"{m}_{lv}": weighted_accuracy(sub, frame_share[op], lv, m)
                                                        for m in ("v2", "v3") for lv in ("strict", "coarse")}
            res["units"][f"{op}/{stratum}"] = blk
    rand = [r for r in used if r["stratum"] == "random"]
    res["units"]["both/random (strict only)"] = evaluate(rand, levels=("strict",))
    res["dimensions_random"] = dimension_agreement(rand)
    res["dimensions_all"] = dimension_agreement(used)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for unit, blk in res["units"].items():
        for lv in ("strict", "coarse"):
            if lv in blk:
                b = blk[lv]
                print(f"{unit:40s} {lv:6s} n={blk['n']:2d} v2 acc {b['v2']['accuracy']} F1 {b['v2']['macro_f1']} | "
                      f"v3 acc {b['v3']['accuracy']} F1 {b['v3']['macro_f1']} | diff {b['paired']['accuracy_diff']} "
                      f"{b['paired']['accuracy_diff_ci']} {b['paired']['accuracy_verdict']}")
    print(f"excluded unclear: {len(excluded)}; consistency flags: {len(notes)}")


if __name__ == "__main__":
    main()
