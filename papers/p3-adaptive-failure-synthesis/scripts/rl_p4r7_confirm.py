"""Paper 3 / RL-P4R7: confirmation set (S1, CPU) and its reads (S2, PAID: Bedrock; author-approved D098).

    python scripts/rl_p4r7_confirm.py build            # S1: data/rl_p4r7/{items,groups}_confirm.jsonl, manifest.json
    python scripts/rl_p4r7_confirm.py plan             # $0: calls and token estimate
    python scripts/rl_p4r7_confirm.py run --deadline ISO --p31-notified [--groups K]   # S2 (Bedrock)

Protocol: docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md (pre-registered, D097).

S1. RL-P4a training-rollout prompts (conflict / partial evidence) with >= 2 training-valid candidates in a group, on
pages used in neither C nor V (definition: RL_P4R3_PROTOCOL.md section 5). One group per prompt, chosen exactly as C
and V were (``rl_p4r_data``: one seeded draw per eligible prompt from the same random stream). No reply is read.

S2. Every valid candidate is read by R0's training evaluator and the panel, with R0's system message, prompt and
temperature 0; conflict items in both passage orders. Guards: one shared BudgetGuard (phase RL-P4R7, hard cap $3),
a token cap of 4.5M (P3.1 allows < 5M before its campaign), a deadline, and P3.1's window (from 19:00 ET Sun Dec 13
to 05:30 ET Mon Dec 14, three hours before its 08:30 start). Replies are cached in data/rl_p4r/replies (keyed by
model, system, prompt, max tokens), as in every earlier phase.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r_data as RD  # noqa: E402
from rl_p4r2_panel import evaluator_table  # noqa: E402
from rl_p4r_evaluators import Runner, requests_for  # noqa: E402

from ragfailbench.rl.rewards import parse_completion  # noqa: E402

OUT = HERE / "data" / "rl_p4r7"
PHASE = "RL-P4R7"
CAPS = {f"phase:{PHASE}": 3.00, "total": 101.6}
TOKEN_CAP = 4_500_000
WINDOW = (datetime.fromisoformat("2026-12-13T19:00-05:00"), datetime.fromisoformat("2026-12-14T05:30-05:00"))
EVALUATORS = ("gemma4b", "kimi", "minimax", "mistral")          # R0's training evaluator + the panel
EXPECTED = {"conflict_evidence": {"prompts": 106, "pages": 94}, "partial_evidence": {"prompts": 44, "pages": 42}}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ------------------------------------------------------------------ S1

def eligible_groups() -> tuple[dict, dict]:
    """prompt_id -> the group drawn exactly as rl_p4r_data draws it; and prompt metadata."""
    meta = {r["prompt_id"]: r for r in RD.jl(HERE / "data" / "rl" / "train_prompts_B00.jsonl")}
    groups = defaultdict(list)
    for s in RD.SEEDS:
        rows = RD.jl(RD.D / "train_rollouts" / f"s{s}.jsonl")
        for i in range(0, len(rows), 8):
            g = rows[i:i + 8]
            assert len(g) == 8 and len({r["prompt_id"] for r in g}) == 1, (s, i)
            if g[0]["operator"] in RD.OPS and sum(r["status"] == "valid" for r in g) >= 2:
                groups[g[0]["prompt_id"]].append({"seed": s, "index": i // 8, "rows": g})
    rng = random.Random(RD.RNG_SEED)
    chosen = {pid: rng.choice(groups[pid]) for pid in sorted(groups)}       # same stream as rl_p4r_data
    return chosen, meta


def build() -> dict:
    chosen, meta = eligible_groups()
    used_pages, used_prompts = set(), set()
    for st in ("calib", "valid"):
        for g in RD.jl(RD.D / f"groups_{st}.jsonl"):
            used_pages.add(str(g["page_id"]))
            used_prompts.add(g["prompt_id"])
    # the C / V groups must be the same draws (checks the stream is reproduced)
    for st in ("calib", "valid"):
        for g in RD.jl(RD.D / f"groups_{st}.jsonl"):
            c = chosen[g["prompt_id"]]
            assert (c["seed"], c["index"]) == (g["seed"], g["group_index"]), g["group_id"]
    other_pages = set()
    for f in [*(HERE / "data" / "rl").glob("dev*.jsonl"), HERE / "data" / "rl_p3b" / "eval_inputs.jsonl"]:
        for r in RD.jl(f):
            if r.get("page_id"):
                other_pages.add(str(r["page_id"]))
    items, groups, summary = [], [], {}
    for op in RD.OPS:
        pids = sorted(p for p in chosen if meta[p]["operator"] == op and str(meta[p]["page_id"]) not in used_pages)
        pages = set()
        n_items = 0
        for pid in pids:
            m, g = meta[pid], chosen[pid]
            page = str(m["page_id"])
            assert page not in other_pages and pid not in used_prompts
            pages.add(page)
            gid = f"cf_s{g['seed']}_g{g['index']:03d}"
            ids = []
            for j, r in enumerate(g["rows"]):
                if r["status"] != "valid":
                    continue
                out, _ = parse_completion(r["completion"], op)
                iid = f"{gid}_c{j}"
                ids.append(iid)
                items.append({
                    "item_id": iid, "set": "confirm", "group_id": gid, "prompt_id": pid, "page_id": page,
                    "operator": op, "question": m["question"], "gold_answer": m["gold_answer"],
                    "source_passage": m["passage"], "passage": out["passage"], "alternate": out.get("alternate", ""),
                    "r0_effect_logged": r["components"].get("effect"), "reward": r["reward"],
                    "components": r["components"], "penalty": RD.penalty_of(r),
                    "judge_confidences": [v.get("confidence") for v in (r.get("verification") or {}).get("verdicts", [])]})
                n_items += 1
            groups.append({"group_id": gid, "prompt_id": pid, "page_id": page, "operator": op, "seed": g["seed"],
                           "group_index": g["index"], "status": [r["status"] for r in g["rows"]],
                           "reward": [r["reward"] for r in g["rows"]], "valid_item_ids": ids})
        summary[op] = {"prompts": len(pids), "pages": len(pages), "valid_candidates": n_items}
        assert summary[op]["prompts"] == EXPECTED[op]["prompts"] and summary[op]["pages"] == EXPECTED[op]["pages"], summary
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "items_confirm.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in items))
    (OUT / "groups_confirm.jsonl").write_text("".join(json.dumps(r) + "\n" for r in groups))
    cpages = {g["page_id"] for g in groups}
    manifest = {
        "definition": "RL_P4R3_PROTOCOL.md section 5; group draw as rl_p4r_data (seed 2026, same stream)",
        "summary": summary,
        "published_counts_RL_P4R3": {"conflict_evidence": {"prompts": 106, "pages": 94, "valid": 618},
                                     "partial_evidence": {"prompts": 44, "pages": 42, "valid": 240},
                                     "note": "the published valid counts equal the mean over each prompt's eligible "
                                             "groups (617.5 / 240.5), not a fixed draw"},
        "page_overlap": {"calib_valid": len(cpages & used_pages), "dev_rl_p3b": len(cpages & other_pages)},
        "source_rollouts": {f"s{s}": sha(RD.D / "train_rollouts" / f"s{s}.jsonl") for s in RD.SEEDS},
        "files": {f: sha(OUT / f) for f in ("items_confirm.jsonl", "groups_confirm.jsonl")},
        "replies_read": False}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


# ------------------------------------------------------------------ S2

def load() -> tuple[list[dict], dict]:
    items = RD.jl(OUT / "items_confirm.jsonl")
    m = json.loads((OUT / "manifest.json").read_text())
    for f, h in m["files"].items():
        assert sha(OUT / f) == h, f"{f} changed since the manifest"
    return items, m


def plan() -> dict:
    items, _ = load()
    reqs = requests_for(items)
    chars = sum(len(r["prompt"]) for r in reqs)
    table = evaluator_table()
    return {"items": len(items), "requests_per_reader": len(reqs), "readers": {n: table[n] for n in EVALUATORS},
            "calls": len(reqs) * len(EVALUATORS), "approx_input_tokens_per_reader": round(chars / 4),
            "phase_cap_usd": CAPS[f"phase:{PHASE}"], "token_cap": TOKEN_CAP,
            "window_et": [w.isoformat() for w in WINDOW]}


def window_ok(now: datetime, deadline: datetime) -> bool:
    return WINDOW[0] <= now < WINDOW[1] and now < deadline <= WINDOW[1]


def run(deadline: str, groups: int | None, workers: int) -> dict:
    now, dl = datetime.now().astimezone(), datetime.fromisoformat(deadline)
    if not window_ok(now, dl):
        raise SystemExit(f"outside the P3.1 window {WINDOW[0]} - {WINDOW[1]} (now {now}, deadline {dl})")
    items, _ = load()
    by_group = defaultdict(list)
    for it in items:
        by_group[it["group_id"]].append(it)
    order = {op: sorted({it["group_id"] for it in items if it["operator"] == op}) for op in RD.OPS}
    for op in order:
        random.Random(f"rl_p4r7|{op}").shuffle(order[op])
    k = max(len(v) for v in order.values()) if groups is None else groups
    blocks = []
    for b in range(0, k, 4):                                  # interleave operators, 4 groups each per block
        blk = [it for op in RD.OPS for gid in order[op][b:b + 4] for it in by_group[gid]]
        if blk:
            blocks.append(blk)
    table = evaluator_table()
    runner = Runner(dl, evaluator_table=table, phase=PHASE, caps=CAPS)
    tls = threading.local()
    t0 = time.time()
    for bi, blk in enumerate(blocks):
        if runner.phase_tokens() >= TOKEN_CAP:
            runner.stop_reason = f"token cap {TOKEN_CAP}"
        if runner.stop_reason:
            break
        jobs = [(n, q) for n in EVALUATORS for q in requests_for(blk)]
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(lambda j: runner.call(j[0], table[j[0]][0], table[j[0]][1], j[1], tls), jobs))
        spent = runner.guards["shared"].spent(f"phase:{PHASE}") if "shared" in runner.guards else 0.0
        print(f"block {bi + 1}/{len(blocks)}; phase ${spent:.4f}; tokens {runner.phase_tokens()}; {time.time() - t0:.0f}s",
              flush=True)
    return {"stop_reason": runner.stop_reason or "complete", "phase_tokens": runner.phase_tokens(),
            "phase_usd": round(runner.guards["shared"].spent(f"phase:{PHASE}"), 4) if "shared" in runner.guards else 0.0}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "plan", "run"])
    ap.add_argument("--deadline")
    ap.add_argument("--groups", type=int, default=None, help="groups per operator (preflight)")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--p31-notified", action="store_true")
    a = ap.parse_args()
    if a.cmd == "build":
        print(json.dumps(build(), indent=1))
    elif a.cmd == "plan":
        print(json.dumps(plan(), indent=1))
    else:
        if not (a.deadline and a.p31_notified):
            raise SystemExit("run needs --deadline and --p31-notified (P3.1 told before the first call)")
        print(json.dumps(run(a.deadline, a.groups, a.workers), indent=1))


if __name__ == "__main__":
    main()
