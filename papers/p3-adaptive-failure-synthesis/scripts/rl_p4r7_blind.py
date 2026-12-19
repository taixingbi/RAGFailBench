"""Paper 3 / RL-P4R7 S3: blind annotation sheet from the confirmation reads (CPU, $0).

    python scripts/rl_p4r7_blind.py     # -> reports/rl_p4r7/annotation_sheet.csv, annotation_view.md,
                                        #    reports/rl_p4r7/sealed/sampling_key.json

Rules: docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md section 3 (pre-registered, D097). The sheet shows no evaluator, matcher
prediction, reward, stratum or answer type; those are in the sealed key, together with the frozen predictions of
v2, v3 and v4 and the hashes of the frozen files. Regenerating keeps completed labels (RL-P4R6's write_sheet).
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r5_match as M3  # noqa: E402
import rl_p4r6_blind as B6  # noqa: E402
import rl_p4r7_match as V4  # noqa: E402
from rl_p4r2_panel import load_cache, evaluator_table  # noqa: E402
from rl_p4r_evaluators import cache_key, jl, requests_for  # noqa: E402

D7 = HERE / "data" / "rl_p4r7"
OUT = HERE / "reports" / "rl_p4r7"
SHEET = OUT / "annotation_sheet.csv"
VIEW = OUT / "annotation_view.md"
KEY = OUT / "sealed" / "sampling_key.json"
FREEZE = OUT / "freeze.json"
SEED = 20261214
EVALUATORS = ("gemma4b", "kimi", "minimax", "mistral")
N_RANDOM, N_ENRICHED, MIN_PER_TYPE = 60, 15, 3
MAX_PER_GROUP = {"conflict_evidence": 1, "partial_evidence": 2}
OPS = ("conflict_evidence", "partial_evidence")


def items() -> list[dict]:
    return jl(D7 / "items_confirm.jsonl")


def replies(its: list[dict]) -> dict:
    """(item_id, evaluator) -> {order: record}."""
    table, caches = evaluator_table(), load_cache(list(EVALUATORS))
    out = {}
    for it in its:
        for q in requests_for([it]):
            for n in EVALUATORS:
                out.setdefault((it["item_id"], n), {})[q["alt_first"]] = caches[n].get(
                    cache_key(table[n][0], q["prompt"], table[n][1]))
    return out


def labels(it: dict, rec: dict) -> dict:
    """Registered, v2, v3 and v4 class of one reply, plus v4's coarse label and the strict indicators."""
    c = V4.classify(it, rec)
    op = it["operator"]
    return {**c, "v2_coarse": B6.coarse(op, "v2", c["v2"]), "v3_coarse": B6.coarse(op, "v3", c["v3"]),
            "v4_coarse": B6.coarse(op, "v3", c["v4"]), "v2_strict": B6.strict(op, "v2", c["v2"]),
            "v3_strict": B6.strict(op, "v3", c["v3"]), "v4_strict": B6.strict(op, "v3", c["v4"])}


def frame(its: list[dict] | None = None, reps: dict | None = None) -> list[dict]:
    its = its if its is not None else items()
    reps = reps if reps is not None else replies(its)
    out = []
    for it in its:
        for n in EVALUATORS:
            for order, rec in sorted(reps[(it["item_id"], n)].items(), key=lambda kv: str(kv[0])):
                if rec is None:
                    continue
                c = labels(it, rec)
                if "technical" in (c["v3"], c["v4"]) or c["v2"] == "technical_failure":
                    continue
                out.append({"item": it, "reader": n, "alt_first": order, "rec": rec, **c,
                            "answer_type": B6.answer_type(it["gold_answer"])})
    return out


def allocate(counts: Counter, n: int, floor: int = MIN_PER_TYPE) -> dict:
    """Proportional allocation by largest remainder with a per-type minimum (capped by availability)."""
    total = sum(counts.values())
    alloc = {t: min(floor, c) for t, c in counts.items()}
    share = {t: n * c / total for t, c in counts.items()}
    rest = n - sum(alloc.values())
    while rest > 0:
        cand = [t for t in counts if alloc[t] < counts[t]]
        if not cand:
            break
        t = max(cand, key=lambda t: (share[t] - alloc[t], -B6.TYPES.index(t)))
        alloc[t] += 1
        rest -= 1
    return alloc


def random_stratum(rng: random.Random, rows: list[dict], op: str) -> list[dict]:
    """Group slots (1 per group for conflict, 2 for partial) drawn within answer types, then one reply per slot,
    distinct within a group. Conflict passage order 30 / 30."""
    by_g = defaultdict(list)
    for r in rows:
        by_g[r["item"]["group_id"]].append(r)
    gtype = {g: v[0]["answer_type"] for g, v in by_g.items()}
    slots = [(g, k) for g in sorted(by_g) for k in range(MAX_PER_GROUP[op])]
    alloc = allocate(Counter(gtype[g] for g, _ in slots), N_RANDOM)
    picked = []
    for t in B6.TYPES:
        picked += rng.sample([s for s in slots if gtype[s[0]] == t], alloc.get(t, 0))
    rng.shuffle(picked)
    orders = ([False] * (N_RANDOM // 2) + [True] * (N_RANDOM // 2)) if op == "conflict_evidence" else [None] * N_RANDOM
    rng.shuffle(orders)
    out, used = [], set()
    for (g, _), order in zip(picked, orders):
        cand = [r for r in by_g[g] if r["alt_first"] == order and id(r) not in used] or \
               [r for r in by_g[g] if id(r) not in used]
        r = rng.choice(cand)
        used.add(id(r))
        out.append({**r, "stratum": "random"})
    return out


def enriched(rng: random.Random, pool: list[dict], n: int, avoid_groups: set, avoid_items: set, name: str) -> list[dict]:
    """Up to n replies, one per group, cycling over answer types; groups in ``avoid_groups`` only if needed."""
    pool = [r for r in pool if r["item"]["item_id"] not in avoid_items]
    rng.shuffle(pool)
    picked, used = [], set()
    for allow_avoided in (False, True):
        while len(picked) < n:
            progress = False
            for t in B6.TYPES:
                if len(picked) >= n:
                    break
                for r in pool:
                    g = r["item"]["group_id"]
                    if r["answer_type"] == t and g not in used and (allow_avoided or g not in avoid_groups):
                        picked.append({**r, "stratum": name})
                        used.add(g)
                        progress = True
                        break
            if not progress:
                break
    return picked


def sample(rows: list[dict], seed: int = SEED) -> list[dict]:
    rng = random.Random(seed)
    chosen = []
    for op in OPS:
        ops = [r for r in rows if r["item"]["operator"] == op]
        rand = random_stratum(rng, ops, op)
        groups = {r["item"]["group_id"] for r in rand}
        its = {r["item"]["item_id"] for r in rand}
        d42 = [r for r in ops if (r["v4_coarse"], r["v4_strict"]) != (r["v2_coarse"], r["v2_strict"])]
        e42 = enriched(rng, d42, N_ENRICHED, groups, its, "v4_vs_v2")
        groups |= {r["item"]["group_id"] for r in e42}
        its |= {r["item"]["item_id"] for r in e42}
        d43 = [r for r in ops if r["v4"] != r["v3"]]
        e43 = enriched(rng, d43, N_ENRICHED, groups, its, "v4_vs_v3")
        chosen += rand + e42 + e43
    rng.shuffle(chosen)
    for k, r in enumerate(chosen, 1):
        r["annotation_id"] = f"CF{k:03d}"
    return chosen


def key_entry(r: dict) -> dict:
    it = r["item"]
    return {"annotation_id": r["annotation_id"], "row_check": B6.row_check(r), "item_id": it["item_id"],
            "group_id": it["group_id"], "page_id": it["page_id"], "operator": it["operator"], "reader": r["reader"],
            "alt_first": r["alt_first"], "stratum": r["stratum"], "answer_type": r["answer_type"],
            **{k: r[k] for k in ("registered", "v2", "v3", "v4", "v2_coarse", "v3_coarse", "v4_coarse", "v2_strict",
                                 "v3_strict", "v4_strict")}}


def main() -> None:
    rows = frame()
    chosen = sample(rows)
    sheet = [B6.sheet_row(r) for r in sorted(chosen, key=lambda r: r["annotation_id"])]
    kept = B6.write_sheet(SHEET, sheet)
    VIEW.write_text(B6.view(sheet).replace("RL-P4R6 blind annotation examples", "RL-P4R7 blind annotation examples"),
                    encoding="utf-8")
    freeze = json.loads(FREEZE.read_text())
    key = {"seed": SEED, "freeze_sha256": freeze["sha256"],
           "frame": {op: {"replies": sum(r["item"]["operator"] == op for r in rows),
                          "groups": len({r["item"]["group_id"] for r in rows if r["item"]["operator"] == op})}
                     for op in OPS},
           "examples": [key_entry(r) for r in sorted(chosen, key=lambda r: r["annotation_id"])]}
    KEY.parent.mkdir(parents=True, exist_ok=True)
    KEY.write_text(json.dumps(key, indent=1, ensure_ascii=False))
    ex = key["examples"]
    # printed: sizes only (no matcher predictions, so the author stays blind)
    print(f"{len(sheet)} rows ({kept} with labels kept) -> {SHEET.relative_to(HERE)}")
    print("strata", dict(Counter((e["operator"][:8], e["stratum"]) for e in ex)))
    print("frame", key["frame"])


if __name__ == "__main__":
    main()
