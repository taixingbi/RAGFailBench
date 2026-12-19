"""Paper 3 / RL-P4R: run candidate and reference evaluators on the C / V items (PAID: Bedrock, phase RL-P4R).

    python scripts/rl_p4r_evaluators.py plan                        # $0: order, call counts, token estimate
    python scripts/rl_p4r_evaluators.py run --groups 8  --deadline 2026-12-08T19:00-05:00   # preflight
    python scripts/rl_p4r_evaluators.py run --groups 80 --deadline ...                     # main run

Every evaluator gets R0's system message and prompt (training/evaluator_effect.py); only the model differs.
Partial evidence: one call per item. Conflict evidence: two calls per item (gold first / conflicting passage
first). Replies are cached with raw text, finish reason, tokens and latency (M1) in
data/rl_p4r/replies/<evaluator>.jsonl; repeated requests are served from the cache.

Groups are processed in a fixed seeded order that interleaves the four strata (calib / valid x partial /
conflict), so any stop leaves balanced, complete groups. `--groups K` processes the first K groups per
stratum. Guards: BudgetGuard phase cap (hard $8.00, author-approved), total cap $101.60; a token cap
(14.0M tokens in the phase, < 15M agreed with P3.1); and a deadline (no new call after it).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE):
    sys.path.insert(0, str(p))

from ragfailbench.budget import BudgetExceeded, BudgetGuard, PhaseLedgers, PriceTable  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402
from training.reward_bridge import EVALUATOR_SYSTEM  # noqa: E402

D = HERE / "data" / "rl_p4r"
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
PHASE = "RL-P4R"
CAPS = {f"phase:{PHASE}": 8.00, "total": 101.6}
TOKEN_CAP = 14_000_000
LEDGERS = PhaseLedgers(HERE / "data")

# name -> (Bedrock model id, max_tokens, role). Candidate evaluators use R0's 64-token limit (raised to 512
# only by the pre-registered completeness rule); reference evaluators may reason and get 2048.
EVALUATORS = {
    "gemma4b": ("google.gemma-3-4b-it", 64, "candidate"),
    "gemma27b": ("google.gemma-3-27b-it", 64, "candidate"),
    "nemotron": ("nvidia.nemotron-super-3-120b", 64, "candidate"),
    "novalite": ("amazon.nova-lite-v1:0", 64, "candidate"),
    "kimi": ("moonshotai.kimi-k2.5", 2048, "reference"),
    "minimax": ("minimax.minimax-m2.5", 2048, "reference"),
    "novapro": ("amazon.nova-pro-v1:0", 2048, "reference_backup"),   # protocol §7: only if a reference fails
}
DEFAULT_RUN = ("gemma4b", "gemma27b", "nemotron", "novalite", "kimi", "minimax")
OVERRIDES = D / "reader_overrides.json"     # written only by the preflight rule (model id prefix / max_tokens)


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def evaluators() -> dict:
    r = {k: list(v) for k, v in EVALUATORS.items()}
    for k, ov in (json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}).items():
        r[k][0] = ov.get("model_id", r[k][0])
        r[k][1] = ov.get("max_tokens", r[k][1])
    return r


def group_order() -> dict[tuple[str, str], list[str]]:
    """Seeded order of group ids per stratum (set, operator)."""
    out = {}
    for st in ("calib", "valid"):
        for g in jl(D / f"groups_{st}.jsonl"):
            out.setdefault((st, g["operator"]), []).append(g["group_id"])
    for k in out:
        out[k] = sorted(out[k])
        random.Random(f"rl_p4r|{k[0]}|{k[1]}").shuffle(out[k])
    return out


def requests_for(items: list[dict]) -> list[dict]:
    reqs = []
    for it in items:
        orders = [None] if it["operator"] == "partial_evidence" else [False, True]
        for alt_first in orders:
            ctx = RE.evaluator_context(it["operator"], it["source_passage"], it["passage"], alt_first=bool(alt_first))
            reqs.append({"item_id": it["item_id"], "alt_first": alt_first, "prompt": RE.evaluator_prompt(it["question"], ctx)})
    return reqs


def cache_key(model_id: str, prompt: str, max_tokens: int, system: str = EVALUATOR_SYSTEM) -> str:
    """Reply cache key. ``system`` defaults to R0's evaluator system message (every key before RL-P4R4 used it)."""
    return hashlib.sha256(json.dumps([model_id, system, prompt, max_tokens, 0.0]).encode()).hexdigest()


class Runner:
    """Defaults are RL-P4R's. RL-P4R2 (scripts/rl_p4r2_panel.py) passes its own evaluator table, phase and caps;
    replies share the cache directory, ledgers are per phase."""

    def __init__(self, deadline: datetime | None, *, evaluator_table: dict | None = None, phase: str = PHASE,
                 caps: dict | None = None):
        self.deadline = deadline
        self.lock = threading.Lock()
        self.stop_reason = ""
        self.guards: dict[str, BudgetGuard] = {}
        self.phase = phase
        self.caps = dict(caps or CAPS)
        names = list(evaluator_table or EVALUATORS)
        self.caches = {name: {r["key"]: r for r in jl(D / "replies" / f"{name}.jsonl")} for name in names}

    def phase_tokens(self) -> int:
        return sum(int(e.get("input_tokens") or 0) + int(e.get("output_tokens") or 0)
                   for e in LEDGERS.entries() if e.get("phase") == self.phase)

    def client(self, name: str):
        from ragfailbench.config import LLMConfig
        from ragfailbench.generation.llm_client import LLMClient

        # One guard shared by every evaluator, so the phase and total caps apply jointly (D081: the first full
        # run used one guard per evaluator, which enforced the caps per evaluator only).
        with self.lock:
            if "shared" not in self.guards:
                self.guards["shared"] = BudgetGuard(ledger_path=LEDGERS.write_path(self.phase),
                                                    history_paths=LEDGERS.read_paths(),
                                                    prices=PriceTable.from_json(PRICES), caps=self.caps,
                                                    phase=self.phase, run_id=self.phase.lower().replace("-", "_"))
            self.guards[name] = self.guards["shared"]
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                            aws_region="us-east-1", max_retries=4))
        c.budget_guard = self.guards[name]
        return c

    def call(self, name: str, model_id: str, max_tokens: int, req: dict, tls) -> dict:
        system = req.get("system", EVALUATOR_SYSTEM)       # RL-P4R4 closed-book probe: neutral system message
        key = cache_key(model_id, req["prompt"], max_tokens, system)
        cached = self.caches[name].get(key)
        if cached is not None and not cached.get("error"):
            return cached                      # errored replies are retried (none existed in RL-P4R)
        if self.stop_reason:
            return {}
        if self.deadline and datetime.now().astimezone() >= self.deadline:
            self.stop_reason = "deadline"
            return {}
        if getattr(tls, name, None) is None:
            setattr(tls, name, self.client(name))
        t0 = time.time()
        rec = {"key": key, "reader": name, "model_id": model_id, "max_tokens": max_tokens, "item_id": req["item_id"],
               "alt_first": req["alt_first"], "ts": t0}
        if system != EVALUATOR_SYSTEM:
            rec["system"] = system
        try:
            data = getattr(tls, name).chat([{"role": "system", "content": system},
                                            {"role": "user", "content": req["prompt"]}],
                                           max_tokens=max_tokens, temperature=0.0, model=model_id)
            ch = data["choices"][0]
            u = data.get("usage") or {}
            rec.update(text=ch["message"]["content"], finish_reason=ch.get("finish_reason"),
                       input_tokens=u.get("prompt_tokens"), output_tokens=u.get("completion_tokens"), error=None)
        except BudgetExceeded as exc:
            self.stop_reason = f"budget: {exc}"
            return {}
        except Exception as exc:  # noqa: BLE001 - recorded; availability is part of the evaluation
            rec.update(text=None, finish_reason=None, input_tokens=None, output_tokens=None,
                       error=f"{type(exc).__name__}: {str(exc)[:200]}")
        rec["latency_s"] = round(time.time() - t0, 3)
        with self.lock:
            self.caches[name][key] = rec
            (D / "replies").mkdir(parents=True, exist_ok=True)
            with (D / "replies" / f"{name}.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run"])
    ap.add_argument("--groups", type=int, default=80, help="groups per stratum, in the fixed order")
    ap.add_argument("--deadline", type=str, default=None, help="ISO time; no new call after it")
    ap.add_argument("--evaluators", "--readers", dest="evaluators", type=str,
                    default=",".join(DEFAULT_RUN))  # --readers: legacy alias (D105)
    ap.add_argument("--block", type=int, default=2, help="groups per stratum per block")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    items = {r["item_id"]: r for st in ("calib", "valid") for r in jl(D / f"items_{st}.jsonl")}
    by_group: dict[str, list[dict]] = {}
    for r in items.values():
        by_group.setdefault(r["group_id"], []).append(r)
    order = group_order()
    names = [n for n in a.evaluators.split(",") if n]
    rd = evaluators()
    K = min(a.groups, min(len(v) for v in order.values()))
    blocks = []
    for b in range(0, K, a.block):
        blk = []
        for k in sorted(order):
            for gid in order[k][b:min(b + a.block, K)]:
                blk.extend(by_group[gid])
        blocks.append(blk)
    n_reqs = sum(len(requests_for(blk)) for blk in blocks)
    print(json.dumps({"groups_per_stratum": K, "blocks": len(blocks), "requests_per_reader": n_reqs,
                      "readers": {n: rd[n] for n in names}}, indent=1), flush=True)
    if a.cmd == "plan":
        return
    deadline = datetime.fromisoformat(a.deadline) if a.deadline else None
    run = Runner(deadline)
    tls = threading.local()
    t_start = time.time()
    for bi, blk in enumerate(blocks):
        if run.phase_tokens() >= TOKEN_CAP:
            run.stop_reason = f"token cap {TOKEN_CAP}"
        if run.stop_reason:
            break
        reqs = requests_for(blk)
        jobs = [(n, req) for n in names for req in reqs]
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(lambda j: run.call(j[0], rd[j[0]][0], rd[j[0]][1], j[1], tls), jobs))
        spent = {n: round(g.spent(f"phase:{PHASE}"), 4) for n, g in run.guards.items()}
        print(f"block {bi + 1}/{len(blocks)} done; phase spent ${max(spent.values()) if spent else 0:.4f}; "
              f"{time.time() - t_start:.0f}s", flush=True)
    print(json.dumps({"stop_reason": run.stop_reason or "complete", "phase_tokens": run.phase_tokens()}), flush=True)


if __name__ == "__main__":
    main()
