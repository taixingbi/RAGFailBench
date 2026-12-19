"""Paper 3 / RL-P4R9: local CPU steps after generation (PAID: Bedrock, phase RL-P4R9, hard cap $9; D102).

    python scripts/rl_p4r9_run.py verify-gen --stage stage1                        # $0: generation files vs manifests
    python scripts/rl_p4r9_run.py score --stage stage1 --arms A0,A1,A3,A4 --window-start ISO --window-end ISO \
        --deadline ISO --p31-confirmed                                             # validity gate + R0 (Bedrock)
    python scripts/rl_p4r9_run.py items --stage stage1                             # $0: valid candidates -> items
    python scripts/rl_p4r9_run.py plan --stage stage1                              # $0: reads and token estimate
    python scripts/rl_p4r9_run.py read --stage stage1 --window-start ISO --window-end ISO --deadline ISO \
        --token-cap N --p31-confirmed                                              # evaluator + panel reads (Bedrock)

Protocol: docs/rl/RL_P4R9_PROTOCOL.md (frozen before any generation). Rules enforced here:
- every Bedrock step needs a P3.1-confirmed window (`--p31-confirmed`, start / end given explicitly), may not start
  before 2026-12-18 00:00 ET (author: "only after December 17"), and stops at its deadline;
- one shared phase ledger (data/ledger/RL-P4R9.jsonl) for scoring and reads, so the $9 cap is joint; stage 1 stops
  at $7.20 (checked before each arm and each read block) so that stage 2 keeps >= $1.80;
- steps run one at a time (a lock file), so each guard starts from the full phase spend;
- stage 2 opens only A0 and the arm named in reports/rl_p4r9/stage1_decision.json; other stage-2 arms stay sealed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r9_data as D  # noqa: E402

PHASE = "RL-P4R9"
CAPS = {f"phase:{PHASE}": 9.00, "total": 101.6}
STAGE_CAP = {"stage1": 7.20, "stage2": 9.00}   # stage 1 leaves >= $1.80 of the $9 for stage 2 (protocol section 7)
EARLIEST = datetime.fromisoformat("2026-12-18T00:00-05:00")
EVALUATORS = ("gemma4b", "kimi", "minimax", "mistral")          # R0's training evaluator + the panel (as RL-P4R7)
GEN = D.D / "gen"
SCORED = D.D / "scored"
LEDGER = HERE / "data" / "ledger" / f"{PHASE}.jsonl"
LOCK = D.D / ".bedrock.lock"
DECISION = HERE / "reports" / "rl_p4r9" / "stage1_decision.json"
SCORE_CONFIG = "configs/rl/rl_p4r9_score.yaml"


def window_ok(now: datetime, start: datetime, end: datetime, deadline: datetime) -> str | None:
    """None if a Bedrock step may run now; else the reason it may not."""
    if start < EARLIEST:
        return f"window starts before {EARLIEST.isoformat()}"
    if not start <= now < end:
        return f"now {now.isoformat()} is outside the confirmed window {start.isoformat()} - {end.isoformat()}"
    if not now < deadline <= end:
        return "deadline must be in the future and no later than the window end"
    return None


def opened_arms(stage: str) -> list[str]:
    if stage == "stage1":
        return list(D.ARMS.ARMS)
    if not DECISION.exists():
        return []
    d = json.loads(DECISION.read_text())
    return ["A0", d["stage2_arm"]] if d.get("stage2_arm") else []


def verify_gen(stage: str, arms: list[str]) -> list[str]:
    """Problems with the downloaded generation files (hash, rows, request hashes)."""
    gm_path = GEN / f"{stage}_gen_manifest.json"
    if not gm_path.exists():
        return [f"missing {gm_path.name}"]
    gm = json.loads(gm_path.read_text())
    m = json.loads(D.MANIFEST.read_text())
    bad = [*D.verify()]
    if gm.get("smoke_test_limit"):
        bad.append("generation manifest is a smoke test")
    if gm.get("templates_sha256") != m["templates_sha256"]:
        bad.append("templates hash differs from the frozen manifest")
    for a in arms:
        f = GEN / f"{stage}_{a}.jsonl"
        e = gm["files"].get(f.name)
        if not f.exists() or e is None:
            bad.append(f"missing {f.name}")
            continue
        if hashlib.sha256(f.read_bytes()).hexdigest() != e["sha256"]:
            bad.append(f"{f.name} hash changed")
        if e["requests_sha256"] != m["stages"][stage]["requests_sha256"][a]:
            bad.append(f"{f.name} was generated from other requests")
        if e["rows"] != D.ARMS.K * m["stages"][stage]["prompts"]:
            bad.append(f"{f.name} has {e['rows']} rows")
    return bad


@contextmanager
def lock():
    D.D.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"another RL-P4R9 Bedrock step holds {LOCK}") from None
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    try:
        yield
    finally:
        LOCK.unlink(missing_ok=True)


def phase_spent() -> float:
    from ragfailbench.budget import iter_ledger_entries
    return sum(float(e.get("usd") or 0) for e in iter_ledger_entries([LEDGER]) if e.get("phase") == PHASE)


def gate(a) -> datetime:
    if not a.p31_confirmed:
        raise SystemExit("needs --p31-confirmed: P3.1 confirmed this window and was told before the first call")
    now = datetime.now().astimezone()
    start, end, dl = (datetime.fromisoformat(x) for x in (a.window_start, a.window_end, a.deadline))
    why = window_ok(now, start, end, dl)
    if why:
        raise SystemExit(why)
    return dl


# ------------------------------------------------------------------ validity gate + R0 (training reward, unchanged)

def score(a) -> None:
    dl = gate(a)
    arms = a.arms.split(",")
    allowed = opened_arms(a.stage)
    if any(x not in allowed for x in arms):
        raise SystemExit(f"{a.stage}: only {allowed} may be opened")
    bad = verify_gen(a.stage, arms)
    if bad:
        raise SystemExit("; ".join(bad))
    prompts = D.D / f"prompts_{a.stage}.jsonl"
    prompts.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in D.stage_prompts(a.stage)))
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.touch()
    with lock():
        for arm in arms:
            out = SCORED / f"{a.stage}_{arm}"
            if (out / "scored.jsonl").exists():
                print(f"{arm}: already scored", flush=True)
                continue
            if datetime.now().astimezone() >= dl:
                print("deadline", flush=True)
                break
            if phase_spent() >= STAGE_CAP[a.stage]:
                print(f"{a.stage} spending cap ${STAGE_CAP[a.stage]:.2f} reached", flush=True)
                break
            out.mkdir(parents=True, exist_ok=True)
            link = out / "cost_ledger.jsonl"
            if not link.is_symlink():
                link.symlink_to(LEDGER.resolve())
            cmd = [sys.executable, "-m", "training.score_samples", "--config", SCORE_CONFIG, "--prompts", str(prompts),
                   "--samples", str(GEN / f"{a.stage}_{arm}.jsonl"), "--out", str(out / "scored.jsonl"),
                   "--run-id", f"rl_p4r9_score_{a.stage}_{arm}"]
            env = {**os.environ, "CUDA_VISIBLE_DEVICES": ""}            # never a local GPU
            rc = subprocess.call(cmd, cwd=HERE, env=env)
            print(f"{arm}: rc={rc}; phase ${phase_spent():.4f}", flush=True)
            if rc != 0:
                break


# ------------------------------------------------------------------ items (valid candidates) and groups

def build_items(stage: str, arms: list[str] | None = None) -> dict:
    import rl_p4r_data as RD

    from ragfailbench.rl.rewards import parse_completion

    meta = {r["prompt_id"]: r for r in D.stage_prompts(stage)}
    summary = {}
    for arm in arms or opened_arms(stage):
        rows = D.jl(SCORED / f"{stage}_{arm}" / "scored.jsonl")
        by_q = defaultdict(list)
        for r in rows:
            by_q[r["prompt_id"]].append(r)
        items, groups = [], []
        for pid in sorted(by_q):
            g = sorted(by_q[pid], key=lambda r: r["index"])
            assert [r["index"] for r in g] == list(range(D.ARMS.K)), (arm, pid)
            m = meta[pid]
            gid = f"{stage}_{arm}_{pid}"
            ids = []
            for r in g:
                if r["status"] != "valid":
                    continue
                out, _ = parse_completion(r["completion"], D.OP)
                iid = f"{gid}_c{r['index']}"
                ids.append(iid)
                items.append({"item_id": iid, "set": stage, "arm": arm, "group_id": gid, "prompt_id": pid,
                              "page_id": str(m["page_id"]), "operator": D.OP, "question": m["question"],
                              "gold_answer": m["gold_answer"], "source_passage": m["passage"], "passage": out["passage"],
                              "alternate": "", "variant": r["variant"], "r0_effect_logged": r["components"].get("effect"),
                              "reward": r["reward"], "components": r["components"], "penalty": RD.penalty_of(r),
                              "judge_confidences": [v.get("confidence") for v in
                                                    (r.get("verification") or {}).get("verdicts", [])]})
            groups.append({"group_id": gid, "prompt_id": pid, "page_id": str(m["page_id"]), "operator": D.OP,
                           "arm": arm, "status": [r["status"] for r in g], "reward": [r["reward"] for r in g],
                           "variant": [r["variant"] for r in g], "valid_item_ids": ids})
        (D.D / f"items_{stage}_{arm}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items))
        (D.D / f"groups_{stage}_{arm}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in groups))
        summary[arm] = {"questions": len(groups), "valid": len(items),
                        "valid_rate": round(len(items) / (D.ARMS.K * len(groups)), 4) if groups else None}
    return summary


def load_items(stage: str, arms: list[str]) -> list[dict]:
    return [x for a in arms for x in D.jl(D.D / f"items_{stage}_{a}.jsonl")]


# ------------------------------------------------------------------ reads

def blocks(items: list[dict], per_block: int = 4) -> list[list[dict]]:
    """Seeded question order; each block holds every opened arm's valid candidates of `per_block` questions, so a
    stop leaves complete, paired questions."""
    by_q = defaultdict(list)
    for it in items:
        by_q[it["prompt_id"]].append(it)
    order = sorted(by_q)
    random.Random(f"rl_p4r9|{items[0]['set'] if items else ''}").shuffle(order)
    return [[it for q in order[b:b + per_block] for it in sorted(by_q[q], key=lambda x: x["item_id"])]
            for b in range(0, len(order), per_block)]


def plan(stage: str) -> dict:
    from rl_p4r2_panel import evaluator_table
    from rl_p4r_evaluators import requests_for

    its = load_items(stage, opened_arms(stage))
    reqs = requests_for(its)
    table = evaluator_table()
    return {"stage": stage, "arms": opened_arms(stage), "items": len(its), "requests_per_reader": len(reqs),
            "calls": len(reqs) * len(EVALUATORS), "readers": {n: table[n] for n in EVALUATORS},
            "approx_tokens_M_at_RL_P4R7_rate": round(len(reqs) * len(EVALUATORS) * 509 / 1e6, 2),
            "approx_usd_at_RL_P4R7_rate": round(len(reqs) * len(EVALUATORS) * 0.000295, 2),
            "phase_spent_usd": round(phase_spent(), 4), "phase_cap_usd": CAPS[f"phase:{PHASE}"]}


def read(a) -> dict:
    from rl_p4r2_panel import evaluator_table
    from rl_p4r_evaluators import Runner, requests_for

    dl = gate(a)
    its = load_items(a.stage, opened_arms(a.stage))
    if not its:
        raise SystemExit("no items: run `items` first")
    table = evaluator_table()
    with lock():
        runner = Runner(dl, evaluator_table=table, phase=PHASE, caps=CAPS)
        tls = threading.local()
        t0 = time.time()
        bl = blocks(its)
        for bi, blk in enumerate(bl):
            if runner.phase_tokens() >= a.token_cap:
                runner.stop_reason = f"token cap {a.token_cap}"
            if phase_spent() >= STAGE_CAP[a.stage]:
                runner.stop_reason = f"{a.stage} spending cap ${STAGE_CAP[a.stage]:.2f}"
            if runner.stop_reason:
                break
            jobs = [(n, q) for n in EVALUATORS for q in requests_for(blk)]
            with ThreadPoolExecutor(max_workers=a.workers) as ex:
                list(ex.map(lambda j: runner.call(j[0], table[j[0]][0], table[j[0]][1], j[1], tls), jobs))
            print(f"block {bi + 1}/{len(bl)}; phase ${phase_spent():.4f}; tokens {runner.phase_tokens()}; "
                  f"{time.time() - t0:.0f}s", flush=True)
    return {"stop_reason": runner.stop_reason or "complete", "phase_tokens": runner.phase_tokens(),
            "phase_usd": round(phase_spent(), 4)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify-gen", "score", "items", "plan", "read"])
    ap.add_argument("--stage", choices=["stage1", "stage2"], required=True)
    ap.add_argument("--arms", default=None)
    ap.add_argument("--window-start")
    ap.add_argument("--window-end")
    ap.add_argument("--deadline")
    ap.add_argument("--token-cap", type=int, default=None)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--p31-confirmed", action="store_true")
    a = ap.parse_args()
    if a.cmd == "verify-gen":
        bad = verify_gen(a.stage, (a.arms or ",".join(opened_arms(a.stage))).split(","))
        print("OK" if not bad else "\n".join(bad))
        sys.exit(1 if bad else 0)
    if a.cmd == "items":
        print(json.dumps(build_items(a.stage, a.arms.split(",") if a.arms else None), indent=1))
    elif a.cmd == "plan":
        print(json.dumps(plan(a.stage), indent=1))
    elif a.cmd == "score":
        a.arms = a.arms or ",".join(opened_arms(a.stage))
        score(a)
    else:
        if not a.token_cap:
            raise SystemExit("read needs --token-cap (the token allowance P3.1 confirmed for this window)")
        print(json.dumps(read(a), indent=1))


if __name__ == "__main__":
    main()
