"""Paper 3 / RL-P4R9: independent blind human annotation (CPU, $0). The human annotation gate.

    python scripts/rl_p4r9_blind.py sheet --stage stage1   # -> reports/rl_p4r9/annotation_sheet_<stage>.csv,
                                                           #    annotation_view_<stage>.md, abstention_audit_<stage>.csv,
                                                           #    sealed/sampling_key_<stage>.json
    python scripts/rl_p4r9_blind.py score --stage stage1   # completed sheets -> reports/rl_p4r9/human_<stage>.json

Rules (RL_P4R9_PROTOCOL.md section 8, frozen):
- 120 partial replies per stage: 60 random (equal shares over A0 and the arms that pass gates 1-4; over all four arms
  if none passes) + 60 enriched (v2 / v4 disagreements, the same arms); one reply per question within a stratum
  and arm. Stage-1 abstention audit: 100 panel replies (50 the v2 lexicon calls abstention, 50 it does not).
- The sheet shows no arm, evaluator, matcher class, reward or stratum; those are in the sealed key.
- Labels follow docs/rl/MATCHER_V3_ANNOTATION_GUIDE.md section 2 (unchanged) and must be written by a person without
  AI assistance. Every row carries h_provenance; `score` refuses a sheet unless every labelled row says
  `independent_human_no_ai`. AI-assisted labels are never used as ground truth here.
- Gate 5 uses the random stratum only: per arm, the share of `incorrect` among rows not `unclear` / `technical`.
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

import rl_p4r6_blind as B6  # noqa: E402
import rl_p4r8_analysis as A  # noqa: E402

OUT = HERE / "reports" / "rl_p4r9"
SEEDS = {"stage1": 20261218, "stage2": 20261219}
N_RANDOM, N_ENRICHED, N_ABST = 60, 60, 100
PROVENANCE = "independent_human_no_ai"
FIELDS = B6.SHOWN + B6.HUMAN_FIELDS + ["h_provenance"]
HUMAN = B6.HUMAN_FIELDS + ["h_provenance"]
ABST_SHOWN = ["audit_id", "question", "reader_response", "row_check"]
ABST_HUMAN = ["h_abstains", "h_notes", "h_provenance"]
CATS = ("correct_unsupported", "under_specified", "incorrect", "abstention")


def paths(stage: str) -> dict:
    return {"sheet": OUT / f"annotation_sheet_{stage}.csv", "view": OUT / f"annotation_view_{stage}.md",
            "abst": OUT / f"abstention_audit_{stage}.csv", "key": OUT / "sealed" / f"sampling_key_{stage}.json",
            "human": OUT / f"human_{stage}.json"}


# ------------------------------------------------------------------ frame and sample


def frame(sets: dict) -> list[dict]:
    """sets: arm -> RL-P4R8-style set (items, cand with per-evaluator outcomes) plus raw replies under 'reps'.
    One row per panel reply on a valid candidate, technical replies dropped."""
    rows = []
    for arm, S in sets.items():
        for iid, it in S["items"].items():
            for n in A.PANEL:
                rec = S["reps"].get((iid, n), {}).get(None)
                o = S["cand"][iid]["per"].get(n, {}).get(None) if iid in S["cand"] else None
                if rec is None or o is None:
                    continue
                rows.append({"arm": arm, "item": it, "reader": n, "alt_first": None, "rec": rec,
                             "v2": o["v2_class"], "v4": o["v4_class"], "v2_strict": o["v2"], "v4_strict": o["v4"],
                             "abst": o["abst"]})
    return rows


def _split(n: int, k: int) -> list[int]:
    return [n // k + (i < n % k) for i in range(k)]


def _pick(rng: random.Random, rows: list[dict], n: int, avoid_q: set, refill: bool = False) -> list[dict]:
    """Up to n rows, one per question first (questions in avoid_q last); with ``refill`` further distinct rows of
    already used questions fill any shortfall (enriched stratum only)."""
    by_q = defaultdict(list)
    for r in rows:
        by_q[r["item"]["prompt_id"]].append(r)
    qs = sorted(by_q)
    rng.shuffle(qs)
    qs = [q for q in qs if q not in avoid_q] + [q for q in qs if q in avoid_q]
    out = [rng.choice(by_q[q]) for q in qs[:n]]
    if refill and len(out) < n:
        taken = {id(r) for r in out}
        rest = [r for q in qs for r in by_q[q] if id(r) not in taken]
        rng.shuffle(rest)
        out += rest[: n - len(out)]
    return out


def disagree(r: dict) -> bool:
    """v2 and v4 differ on the strict indicator or on abstention."""
    return r["v2_strict"] != r["v4_strict"] or (r["v2"] in A.ABSTAIN_V2) != (r["v4"] == "abstention")


def sample(rows: list[dict], arms: list[str], seed: int) -> list[dict]:
    rng = random.Random(seed)
    chosen = []
    for arm, n in zip(arms, _split(N_RANDOM, len(arms))):
        chosen += [{**r, "stratum": "random"} for r in _pick(rng, [r for r in rows if r["arm"] == arm], n, set())]
    used = {(r["arm"], r["item"]["prompt_id"]) for r in chosen}
    for arm, n in zip(arms, _split(N_ENRICHED, len(arms))):
        dis = [r for r in rows if r["arm"] == arm and disagree(r)]
        avoid = {q for a, q in used if a == arm}
        chosen += [{**r, "stratum": "v2_v4_disagreement"} for r in _pick(rng, dis, n, avoid, refill=True)]
    rng.shuffle(chosen)
    stage_tag = "S1" if seed == SEEDS["stage1"] else "S2"
    for k, r in enumerate(chosen, 1):
        r["annotation_id"] = f"{stage_tag}-{k:03d}"
    return chosen


def abstention_sample(rows: list[dict], seed: int) -> list[dict]:
    rng = random.Random(seed + 1)
    yes = [r for r in rows if r["v2"] in A.ABSTAIN_V2]
    no = [r for r in rows if r["v2"] not in A.ABSTAIN_V2]
    pick = rng.sample(yes, min(N_ABST // 2, len(yes))) + rng.sample(no, min(N_ABST - min(N_ABST // 2, len(yes)), len(no)))
    rng.shuffle(pick)
    for k, r in enumerate(pick, 1):
        r["audit_id"] = f"AB-{k:03d}"
    return pick


def row_check(r: dict) -> str:
    return B6.row_check(r)


def write_csv(path: Path, rows: list[dict], fields: list[str], human: list[str], key: str) -> int:
    """Write without losing labels (B6.write_sheet's rule, with h_provenance)."""
    old = {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            old = {r[key]: r for r in csv.DictReader(f)}
    new = {r[key]: r for r in rows}
    bad = [a for a, r in old.items() if any(r.get(h) for h in human) and (a not in new or new[a]["row_check"] != r.get("row_check"))]
    if bad:
        raise SystemExit(f"refusing to overwrite {path}: labelled rows would be dropped or changed: {bad}")
    kept = 0
    out = []
    for r in rows:
        prev = old.get(r[key], {})
        lab = {h: prev.get(h, "") for h in human}
        kept += any(lab.values())
        out.append({**{f: r.get(f, "") for f in fields if f not in human}, **lab})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    return kept


def build(stage: str, sets: dict, sheet_arms: list[str]) -> dict:
    rows = frame(sets)
    arms = sheet_arms if len(sheet_arms) > 1 else list(sets)
    chosen = sample([r for r in rows if r["arm"] in arms], arms, SEEDS[stage])
    P = paths(stage)
    sheet = []
    for r in sorted(chosen, key=lambda r: r["annotation_id"]):
        sr = B6.sheet_row(r)
        sr["h_provenance"] = ""
        sheet.append(sr)
    kept = write_csv(P["sheet"], sheet, FIELDS, HUMAN, "annotation_id")
    P["view"].write_text(B6.view(sheet).replace("RL-P4R6 blind annotation examples",
                                                f"RL-P4R9 {stage} blind annotation examples"), encoding="utf-8")
    key = {"stage": stage, "seed": SEEDS[stage], "sheet_arms": arms,
           "frame": {a: sum(r["arm"] == a for r in rows) for a in sets},
           "examples": [{"annotation_id": r["annotation_id"], "row_check": row_check(r), "arm": r["arm"],
                         "item_id": r["item"]["item_id"], "prompt_id": r["item"]["prompt_id"], "reader": r["reader"],
                         "stratum": r["stratum"], "v2": r["v2"], "v4": r["v4"], "v2_strict": r["v2_strict"],
                         "v4_strict": r["v4_strict"]} for r in chosen]}
    if stage == "stage1":
        ab = abstention_sample(rows, SEEDS[stage])
        arows = [{"audit_id": r["audit_id"], "question": r["item"]["question"], "reader_response": r["rec"].get("text") or "",
                  "row_check": row_check(r)} for r in sorted(ab, key=lambda r: r["audit_id"])]
        write_csv(P["abst"], arows, ABST_SHOWN + ABST_HUMAN, ABST_HUMAN, "audit_id")
        key["abstention_audit"] = [{"audit_id": r["audit_id"], "row_check": row_check(r), "arm": r["arm"],
                                    "reader": r["reader"], "v2": r["v2"], "lexicon_abstains": r["v2"] in A.ABSTAIN_V2}
                                   for r in ab]
    P["key"].parent.mkdir(parents=True, exist_ok=True)
    P["key"].write_text(json.dumps(key, indent=1, ensure_ascii=False))
    key["shortfall"] = {"random": N_RANDOM - sum(r["stratum"] == "random" for r in chosen),
                        "enriched": N_ENRICHED - sum(r["stratum"] != "random" for r in chosen)}
    P["key"].write_text(json.dumps(key, indent=1, ensure_ascii=False))
    return {"rows": len(sheet), "labels_kept": kept, "strata": dict(Counter(r["stratum"] for r in chosen)),
            "shortfall": key["shortfall"],
            "abstention_audit": len(key.get("abstention_audit", []))}


# ------------------------------------------------------------------ scoring the completed sheet


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_provenance(rows: list[dict]) -> list[str]:
    """Labelled rows whose provenance is not independent human without AI."""
    return [r.get("annotation_id") or r.get("audit_id") for r in rows
            if any(r.get(h) for h in ("h_category", "h_abstains")) and (r.get("h_provenance") or "").strip() != PROVENANCE]


def score(stage: str) -> dict:
    P = paths(stage)
    sheet, key = read_csv(P["sheet"]), json.loads(P["key"].read_text())
    bad = check_provenance(sheet)
    if bad:
        raise SystemExit(f"{len(bad)} labelled rows are not marked {PROVENANCE}; they cannot be used as independent "
                         f"human ground truth: {bad[:10]}")
    missing = [r["annotation_id"] for r in sheet if not r.get("h_category")]
    if missing:
        raise SystemExit(f"{len(missing)} rows unlabelled: {missing[:10]}")
    ex = {e["annotation_id"]: e for e in key["examples"]}
    for r in sheet:
        if ex[r["annotation_id"]]["row_check"] != r["row_check"]:
            raise SystemExit(f"row {r['annotation_id']} changed since the sheet was built")
    return summarise(sheet, ex, key, stage, P)


def summarise(sheet: list[dict], ex: dict, key: dict, stage: str, P: dict | None = None) -> dict:
    by_arm = {}
    for arm in key["sheet_arms"]:
        res = {}
        for name, keep in (("all", lambda r: True), ("excluding_unsure", lambda r: r.get("h_confidence") != "unsure")):
            rr = [r for r in sheet if ex[r["annotation_id"]]["arm"] == arm and ex[r["annotation_id"]]["stratum"] == "random"
                  and r["h_category"] not in ("unclear", "technical") and keep(r)]
            c = Counter(r["h_category"] for r in rr)
            res[name] = {"n": len(rr), "classes": {k: round(c[k] / len(rr), 4) if rr else None for k in CATS}}
        by_arm[arm] = {"incorrect_share_random": res["all"]["classes"]["incorrect"], **res}
    agree = {}
    for m in ("v2", "v4"):
        ok = [r for r in sheet if r["h_category"] not in ("unclear", "technical")]
        hit = sum(float(r["h_category"] == "incorrect") == float(ex[r["annotation_id"]][f"{m}_strict"] or 0) for r in ok)
        agree[m] = {"n": len(ok), "strict_accuracy": round(hit / len(ok), 4) if ok else None}
    out = {"stage": stage, "provenance": PROVENANCE, "by_arm": by_arm, "matcher_strict_accuracy_vs_human": agree,
           "sheet_sha256": hashlib.sha256(json.dumps(sheet, sort_keys=True).encode()).hexdigest()}
    if P is not None and stage == "stage1" and P["abst"].exists():
        ab = read_csv(P["abst"])
        bad = check_provenance(ab)
        if bad:
            raise SystemExit(f"abstention audit rows not marked {PROVENANCE}: {bad[:10]}")
        ak = {e["audit_id"]: e for e in key["abstention_audit"]}
        lab = [r for r in ab if r.get("h_abstains") in ("yes", "no")]
        tp = sum(r["h_abstains"] == "yes" and ak[r["audit_id"]]["lexicon_abstains"] for r in lab)
        fp = sum(r["h_abstains"] == "no" and ak[r["audit_id"]]["lexicon_abstains"] for r in lab)
        fn = sum(r["h_abstains"] == "yes" and not ak[r["audit_id"]]["lexicon_abstains"] for r in lab)
        out["abstention_audit"] = {"labelled": len(lab), "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                                   "recall_in_sample": round(tp / (tp + fn), 4) if tp + fn else None}
    if P is not None:
        P["human"].write_text(json.dumps(out, indent=1) + "\n")
    return out


def main() -> None:
    import rl_p4r5_match as M3
    import rl_p4r9_analysis as R
    import rl_p4r9_run as RUN

    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sheet", "score"])
    ap.add_argument("--stage", choices=["stage1", "stage2"], required=True)
    a = ap.parse_args()
    if a.cmd == "score":
        print(json.dumps(score(a.stage), indent=1))
        return
    if a.stage == "stage1":
        s1 = json.loads((OUT / "stage1_analysis.json").read_text())
        arms, sheet_arms = list(R.ARMS), s1["sheet_arms"]
    else:
        arms = RUN.opened_arms("stage2")
        sheet_arms = arms
    sets = {}
    for arm in arms:
        S = R.load_arm(a.stage, arm)
        S["reps"] = M3.replies_for(list(S["items"].values()), names=RUN.EVALUATORS)
        sets[arm] = S
    print(json.dumps(build(a.stage, sets, sheet_arms), indent=1))


if __name__ == "__main__":
    main()
