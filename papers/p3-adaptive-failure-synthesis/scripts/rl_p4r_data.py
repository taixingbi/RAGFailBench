"""Paper 3 / RL-P4R: reward-calibration (C) and reward-validation (V) sets from RL-P4a training rollouts ($0).

Source: the GRPO rollouts of RL-P4a seeds 11 / 22 / 33 (`data/rl_p4r/train_rollouts/s*.jsonl`, copied from S3):
200 steps x 4 prompts x 8 completions per seed, training split only. A *group* is one prompt's 8 completions at
one step (what GRPO compares). Partial and conflict evidence only (the operators with an evaluator effect).

- eligible groups: >= 2 training-valid candidates (otherwise a group carries no within-group effect signal);
- one group per prompt (seeded choice among its occurrences);
- pages split C / V by sha256(page_id); C and V are page-disjoint, and both are disjoint from dev, the RL-P3b
  replication set and every other non-training split (checked);
- 80 groups per operator per set (seeded), at most 2 groups per page.

Outputs (data/rl_p4r/): items_{calib,valid}.jsonl (one row per training-valid candidate), groups_{calib,valid}.jsonl
(all 8 candidates' status / reward, for the within-group variance analysis), manifest.json.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    sys.path.insert(0, str(p))

from ragfailbench.rl.rewards import MAX_PENALTY, VALID_FLOOR, VALID_SPAN, RewardWeights, parse_completion  # noqa: E402

D = HERE / "data" / "rl_p4r"
OPS = ("partial_evidence", "conflict_evidence")
SEEDS = (11, 22, 33)
GROUPS_PER_SET = 80
MAX_PER_PAGE = 2
RNG_SEED = 2026


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def page_set(page_id: str) -> str:
    return "calib" if int(hashlib.sha256(f"rl_p4r|{page_id}".encode()).hexdigest(), 16) % 2 == 0 else "valid"


def penalty_of(row: dict) -> float:
    """The logged reward is 0.2 + 0.8 * score - pen; recover pen from the logged components."""
    w = RewardWeights().normalised()
    score = sum(w[k] * min(1.0, max(0.0, row["components"].get(k, 0.0))) for k in w)
    pen = VALID_FLOOR + VALID_SPAN * score - row["reward"]
    return round(min(MAX_PENALTY, max(0.0, pen)), 6)


def main() -> None:
    meta = {r["prompt_id"]: r for r in jl(HERE / "data" / "rl" / "train_prompts_B00.jsonl")}
    other_pages = set()
    for f in [*(HERE / "data" / "rl").glob("dev*.jsonl"), HERE / "data" / "rl_p3b" / "eval_inputs.jsonl"]:
        for r in jl(f):
            if r.get("page_id"):
                other_pages.add(str(r["page_id"]))
    groups = defaultdict(list)                      # prompt_id -> [group]
    for s in SEEDS:
        rows = jl(D / "train_rollouts" / f"s{s}.jsonl")
        for i in range(0, len(rows), 8):
            g = rows[i:i + 8]
            assert len(g) == 8 and len({r["prompt_id"] for r in g}) == 1, (s, i)
            if g[0]["operator"] in OPS and sum(r["status"] == "valid" for r in g) >= 2:
                groups[g[0]["prompt_id"]].append({"seed": s, "index": i // 8, "rows": g})
    rng = random.Random(RNG_SEED)
    pools = {(op, st): [] for op in OPS for st in ("calib", "valid")}
    for pid in sorted(groups):
        m = meta[pid]
        page = str(m["page_id"])
        assert page not in other_pages, f"training page {page} also in a non-training split"
        chosen = rng.choice(groups[pid])
        pools[(m["operator"], page_set(page))].append((pid, page, chosen))
    out_items = {"calib": [], "valid": []}
    out_groups = {"calib": [], "valid": []}
    summary = {}
    for (op, st), pool in sorted(pools.items()):
        rng.shuffle(pool)
        per_page, picked = defaultdict(int), []
        for pid, page, g in pool:
            if per_page[page] >= MAX_PER_PAGE:
                continue
            per_page[page] += 1
            picked.append((pid, page, g))
            if len(picked) == GROUPS_PER_SET:
                break
        assert len(picked) == GROUPS_PER_SET, (op, st, len(picked), len(pool))
        n_items = 0
        for pid, page, g in picked:
            m = meta[pid]
            gid = f"s{g['seed']}_g{g['index']:03d}"
            ids = []
            for j, r in enumerate(g["rows"]):
                if r["status"] != "valid":
                    continue
                out, _ = parse_completion(r["completion"], op)
                iid = f"{gid}_c{j}"
                ids.append(iid)
                out_items[st].append({
                    "item_id": iid, "set": st, "group_id": gid, "prompt_id": pid, "page_id": page, "operator": op,
                    "question": m["question"], "gold_answer": m["gold_answer"], "source_passage": m["passage"],
                    "passage": out["passage"], "alternate": out.get("alternate", ""),
                    "r0_effect_logged": r["components"].get("effect"), "reward": r["reward"],
                    "components": r["components"], "penalty": penalty_of(r),
                    "judge_confidences": [v.get("confidence") for v in (r.get("verification") or {}).get("verdicts", [])]})
                n_items += 1
            out_groups[st].append({"group_id": gid, "prompt_id": pid, "page_id": page, "operator": op,
                                   "seed": g["seed"], "group_index": g["index"],
                                   "status": [r["status"] for r in g["rows"]], "reward": [r["reward"] for r in g["rows"]],
                                   "valid_item_ids": ids})
        summary[f"{st}/{op}"] = {"groups": len(picked), "items": n_items, "pages": len(per_page),
                                 "eligible_groups": len(pool)}
    calib_pages = {g["page_id"] for g in out_groups["calib"]}
    valid_pages = {g["page_id"] for g in out_groups["valid"]}
    assert not calib_pages & valid_pages
    for st in ("calib", "valid"):
        (D / f"items_{st}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_items[st]))
        (D / f"groups_{st}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out_groups[st]))
    est_in = sum(len(r["question"]) + len(r["passage"]) + (len(r["source_passage"]) if r["operator"] == "conflict_evidence" else 0)
                 for st in out_items for r in out_items[st]) / 4
    manifest = {
        "source_rollouts": {f"s{s}": sha(D / "train_rollouts" / f"s{s}.jsonl") for s in SEEDS},
        "train_prompts_sha256": sha(HERE / "data" / "rl" / "train_prompts_B00.jsonl"),
        "rng_seed": RNG_SEED, "groups_per_set": GROUPS_PER_SET, "max_groups_per_page": MAX_PER_PAGE,
        "summary": summary, "page_overlap_calib_valid": 0, "page_overlap_non_training_splits": 0,
        "files": {f.name: sha(f) for f in sorted(D.glob("*_*.jsonl")) if f.name.startswith(("items_", "groups_"))},
        "approx_reader_input_tokens_per_order": round(est_in)}
    (D / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
