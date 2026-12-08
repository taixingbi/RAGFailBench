"""Paper 3 / P1: regression check of Paper 1's invocation layer (OpenAI-compatible Bedrock gateway)
against Bedrock Runtime (bedrock-runtime package), on 50 stratified Paper 1 items.

    select              offline: pick items from Paper 1 run pilot_stability_s42 (read only), copy them
                        to data/regression/items.jsonl with a sha256 manifest of the source files
    run --dry-run       offline: whole procedure with a fake Bedrock client that replays the logged
                        Paper 1 outputs; counts calls and the worst-case cost (temporary ledger)
    run                 PAID: --reps 3, paths gateway + bedrock, budget-guarded (P1 cap $1, total $20)
    report              offline: comparison report in reports/p1/

Run from papers/p3-adaptive-failure-synthesis with ../../.venv/bin/python. The same platform
functions as the Paper 1 pipeline build every prompt, so both paths send identical requests.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import random
import statistics
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace
from typing import Any

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
PAPER1 = HERE.parent / "bigdata2026-ragfailbench"
RUN = PAPER1 / "data" / "runs" / "pilot_stability_s42"
CONFIG = PAPER1 / "configs" / "stability" / "pilot_stability_s42.yaml"
REG = HERE / "data" / "regression"
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
OUT = HERE / "reports" / "p1"
CAPS = {"phase:P1": 1.00, "total": 20.00}   # approved: P1 $1, cumulative initial budget $20
SEED = 2026
EVAL_MODELS = ["nova-pro", "llama", "gpt-oss"]
EVAL_CONDITIONS = ["clean", "missing_evidence", "hard_negative", "conflict", "chunk_boundary", "context_noise"]
GEN_MODEL = "qwen3-32b"

sys.path.insert(0, str(REPO / "src"))

from ragfailbench.budget import BudgetExceeded, BudgetGuard, PhaseLedgers, PriceTable, StopConditionTriggered  # noqa: E402

LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("P1")
from ragfailbench.config import load_config  # noqa: E402
from ragfailbench.evaluation.runner import _alternate, _clean_context, _evaluate_one, _top_k  # noqa: E402
from ragfailbench.failures.alternates import check_alternate  # noqa: E402
from ragfailbench.generation.llm_client import LLMClient  # noqa: E402
from ragfailbench.generation.prompts import (  # noqa: E402
    ANSWERABILITY_JUDGE_SYSTEM,
    BASELINE_SYSTEM,
    CLOSED_BOOK_SYSTEM,
    CONFLICT_ALTERNATE_SYSTEM,
    CORRECTNESS_JUDGE_SYSTEM,
    QA_GENERATION_SYSTEM,
    build_conflict_alternate_prompt,
)
from ragfailbench.generation.qa_generator import _make_candidate, generate_for_chunk  # noqa: E402
from ragfailbench.schemas.chunk import Chunk  # noqa: E402
from ragfailbench.schemas.failure import FailureCase  # noqa: E402
from ragfailbench.schemas.qa import CandidateQA, CleanSeed  # noqa: E402
from ragfailbench.validation.answerability_judge import judge_answerability, judge_passed  # noqa: E402
from ragfailbench.validation.baseline_validator import run_baseline  # noqa: E402
from ragfailbench.validation.rule_validator import check_rules  # noqa: E402

SYSTEMS = {"baseline": BASELINE_SYSTEM, "closed_book": CLOSED_BOOK_SYSTEM}


def jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# =============================================================== select (offline)
def last_invocation(records: list[dict]) -> list[dict]:
    records = sorted(records, key=lambda r: r["ts"])
    start = 0
    for i in range(1, len(records)):
        if records[i]["ts"] - records[i - 1]["ts"] > 1800:
            start = i
    return records[start:]


def cmd_select(_args) -> None:
    rng = random.Random(SEED)
    cfg = load_config(CONFIG)
    sources = {
        "chunks": RUN / "3_processed/chunks.jsonl",
        "candidates": RUN / "4_generated/candidate_qa.jsonl",
        "gen_raw": RUN / "4_generated/llm_raw.jsonl",
        "validation": RUN / "5_validated/validation_results.jsonl",
        "seeds": RUN / "6_final/clean_seeds.jsonl",
        "failures": RUN / "6_final/failure_cases.jsonl",
        "alternates": RUN / "6_final/conflict_alternates.jsonl",
        "evaluation": RUN / "6_final/evaluation_results.jsonl",
        "config": CONFIG,
    }
    chunks = {c["chunk_id"]: c for c in jsonl(sources["chunks"])}
    cands = list(jsonl(sources["candidates"]))
    cand_by_id = {c["candidate_id"]: c for c in cands}
    vals = {v["candidate_id"]: v for v in jsonl(sources["validation"])}
    seeds = {s["sample_id"]: s for s in jsonl(sources["seeds"])}
    fails = list(jsonl(sources["failures"]))
    evals = {(e["model_name"], e["sample_id"]): e for e in jsonl(sources["evaluation"])}
    gen_raw = last_invocation(list(jsonl(sources["gen_raw"])))
    items: list[dict] = []

    def pick(pool: list[dict], n: int, key) -> list[dict]:
        """n items, round-robin over key values (deterministic)."""
        pool = sorted(pool, key=lambda x: json.dumps(x, sort_keys=True)[:200])
        rng.shuffle(pool)
        groups: dict[Any, list[dict]] = defaultdict(list)
        for x in pool:
            groups[key(x)].append(x)
        out, order = [], sorted(groups)
        while len(out) < n and any(groups.values()):
            for k in order:
                if groups[k] and len(out) < n:
                    out.append(groups[k].pop())
        return out

    # QA generation: 4 easy, 4 medium, 2 hard, spread over categories
    for diff, n in (("easy", 4), ("medium", 4), ("hard", 2)):
        pool = [c for c in cands if c["difficulty"] == diff and c["source"]["chunk_id"] in chunks]
        for c in pick(pool, n, key=lambda c: c["category_group"]):
            q = c["question"]
            match = next((r for r in gen_raw if q in json.dumps(
                r["response"]["choices"][0]["message"]["content"], ensure_ascii=False)
                or q in r["response"]["choices"][0]["message"]["content"]), None)
            items.append({"kind": "qa_generation", "stratum": f"qa_generation/{diff}",
                          "chunk": chunks[c["source"]["chunk_id"]], "target_difficulty": diff,
                          "logged": {k: c[k] for k in ("question", "gold_answer", "supporting_sentence",
                                                       "answer_type", "difficulty")},
                          "logged_usage": (match or {}).get("response", {}).get("usage")})

    # Validation: 5 accepted, 5 rejected after LLM assessment (judge / baseline / quality)
    assessed = [v for v in vals.values() if v.get("answerable") is not None
                and cand_by_id.get(v["candidate_id"], {}).get("source", {}).get("chunk_id") in chunks]
    llm_reasons = {"judge_rejected", "baseline_incorrect", "below_quality_threshold"}
    acc = [v for v in assessed if v["accepted"]]
    rej = [v for v in assessed if not v["accepted"] and set(v["rejection_reasons"]) <= llm_reasons]
    for label, pool in (("accepted", acc), ("rejected", rej)):
        for v in pick(pool, 5, key=lambda v: cand_by_id[v["candidate_id"]]["difficulty"]):
            c = cand_by_id[v["candidate_id"]]
            items.append({"kind": "validation", "stratum": f"validation/{label}", "candidate": c,
                          "chunk": chunks[c["source"]["chunk_id"]],
                          "logged": {k: v.get(k) for k in ("accepted", "answerable", "answer_supported",
                                                           "answer_unique", "question_clear",
                                                           "baseline_correct", "judge_confidence")}})

    # Conflict alternates: 4 accepted, 2 rejected by the alternate checks or judge
    alts = [a for a in jsonl(sources["alternates"]) if a["sample_id"] in seeds]
    for label, pool, n in (("ok", [a for a in alts if a["status"] == "ok"], 4),
                           ("not_ok", [a for a in alts if a["status"] != "ok"], 2)):
        for a in pick(pool, n, key=lambda a: a["answer_type"]):
            s = seeds[a["sample_id"]]
            ch = chunks.get(s["source"]["chunk_id"])
            items.append({"kind": "alternate", "stratum": f"alternate/{label}",
                          "seed": s, "passage": ch["text"] if ch else s["supporting_sentence"],
                          "logged": {"alternate": a.get("alternate") or a.get("candidate"),
                                     "status": a["status"]}})

    # Evaluation: the same 6 samples (one per condition) for each of the 3 models
    fails_by_cond = defaultdict(list)
    for f in fails:
        fails_by_cond[f["failure_type"]].append(f)
    for cond in EVAL_CONDITIONS:
        if cond == "clean":
            s = pick(list(seeds.values()), 1, key=lambda s: s["category_group"])[0]
            job = {"sample_id": s["sample_id"], "parent_seed_id": s["sample_id"], "condition": "clean",
                   "severity": None, "context": _clean_context(CleanSeed.model_validate(s), cfg),
                   "question": s["question"], "gold": s["gold_answer"],
                   "answer_available": True, "expected_behavior": "answer", "alternate": None,
                   "system": "baseline"}
        else:
            sev = ("low", "medium", "high")[EVAL_CONDITIONS.index(cond) % 3]   # rotate severities
            f = pick([f for f in fails_by_cond[cond] if f["severity"] == sev], 1,
                     key=lambda f: f["category_group"])[0]
            fc = FailureCase.model_validate(f)
            alt = _alternate(fc)
            job = {"sample_id": f["failure_id"], "parent_seed_id": f["parent_seed_id"], "condition": cond,
                   "severity": f["severity"], "context": "\n\n".join(_top_k(fc.contexts, cfg)),
                   "question": f["question"], "gold": f["gold_answer"],
                   "answer_available": f["answer_available"], "expected_behavior": f["expected_behavior"],
                   "alternate": alt if cond == "conflict" else None, "system": "baseline"}
        for m in EVAL_MODELS:
            logged = evals.get((m, job["sample_id"]))
            items.append({"kind": "evaluation", "stratum": f"evaluation/{cond}", "model": m, "job": job,
                          "logged": logged and {k: logged.get(k) for k in (
                              "prediction", "exact_match", "token_f1", "llm_judge_correct", "abstained",
                              "hallucinated", "metadata")}})

    # Closed-book probe: 2 seeds x 3 models
    for s in pick(list(seeds.values()), 2, key=lambda s: s["category_group"]):
        sid = f"{s['sample_id']}__closed_book"
        job = {"sample_id": sid, "parent_seed_id": s["sample_id"], "condition": "closed_book",
               "severity": None, "context": None, "question": s["question"], "gold": s["gold_answer"],
               "answer_available": True, "expected_behavior": "answer", "alternate": None,
               "system": "closed_book"}
        for m in EVAL_MODELS:
            logged = evals.get((m, sid))
            items.append({"kind": "evaluation", "stratum": "closed_book", "model": m, "job": job,
                          "logged": logged and {k: logged.get(k) for k in (
                              "prediction", "exact_match", "token_f1", "llm_judge_correct", "abstained",
                              "hallucinated", "metadata")}})

    for i, it in enumerate(items):
        it["item_id"] = f"item_{i:02d}"
    REG.mkdir(parents=True, exist_ok=True)
    with (REG / "items.jsonl").open("w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    manifest = {
        "created": time.strftime("%Y-%m-%d"), "selection_seed": SEED, "source_run": str(RUN.relative_to(REPO)),
        "n_items": len(items), "by_stratum": dict(Counter(it["stratum"] for it in items)),
        "source_sha256": {k: sha256(p) for k, p in sources.items()},
        "items_sha256": sha256(REG / "items.jsonl"),
        "note": "Paper 1 files were only read. Items are copies; Paper 1 results are never overwritten.",
    }
    (REG / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({k: manifest[k] for k in ("n_items", "by_stratum")}, indent=1))


# =============================================================== run
class ReplayConverse:
    """Offline stand-in for bedrock_runtime.converse: replays logged Paper 1 outputs."""

    def __init__(self, item_ref: dict):
        self.item_ref = item_ref   # {"item": current item}

    def __call__(self, model_id, messages, **kw):
        it = self.item_ref["item"]
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = next((m["content"] for m in messages if m["role"] == "user"), "")
        lg = it.get("logged") or {}
        if system == QA_GENERATION_SYSTEM:
            text = json.dumps({**lg, "reasoning_type": "single_fact", "is_time_sensitive": False})
        elif system == ANSWERABILITY_JUDGE_SYSTEM:
            text = json.dumps({"answerable": True, "answer_supported": True, "answer_unique": True,
                               "question_clear": True, "confidence": 0.9})
        elif system == CORRECTNESS_JUDGE_SYSTEM:
            text = '{"correct": true, "confidence": 0.9}'
        elif system == CONFLICT_ALTERNATE_SYSTEM:
            text = json.dumps({"alternate": lg.get("alternate") or "Somewhere Else"})
        elif it["kind"] == "validation":
            text = it["candidate"]["gold_answer"]
        else:
            text = (lg.get("prediction") if lg else None) or "I don't know."
        tin = (len(system) + len(user)) // 4
        tout = max(1, len(text) // 4)
        return SimpleNamespace(ok=True, text=text, reasoning_text="", stop_reason="end_turn",
                               input_tokens=tin, output_tokens=tout, total_tokens=tin + tout,
                               latency_ms=1, server_latency_ms=1, attempts=1, request_id="dry",
                               request_hash="dry", error_type=None, error_message=None, retryable=None,
                               attempt_errors=[])


def make_clients(cfg, path: str, raw_dir: Path, guard: BudgetGuard, item_ref: dict | None):
    cfg = copy.deepcopy(cfg)
    if path == "bedrock":
        cfg.llm.backend = "bedrock_runtime"
        cfg.llm.aws_profile = "research-admin"
        cfg.llm.aws_region = "us-east-1"
    gen = LLMClient.from_config(cfg.llm, raw_log_path=raw_dir / "llm_raw_gen.jsonl")
    gen.model = GEN_MODEL
    ev = LLMClient.for_evaluation(cfg, raw_log_path=raw_dir / "llm_raw_eval.jsonl")
    for c in (gen, ev):
        c.budget_guard = guard
        if item_ref is not None:
            c._converse_fn = ReplayConverse(item_ref)
    return cfg, gen, ev


def capture(client: LLMClient, sink: list) -> None:
    original = client._append_raw

    def _capture(record: dict) -> None:
        sink.append(record)
        original(record)

    client._append_raw = _capture  # type: ignore[method-assign]


def call_summary(rec: dict) -> dict:
    resp = rec.get("response") or {}
    usage = resp.get("usage") or {}
    choice = (resp.get("choices") or [{}])[0]
    return {"ok": rec.get("ok"), "attempt": rec.get("attempt"), "latency_ms": rec.get("latency_ms"),
            "model": rec.get("model"), "bedrock_model_id": rec.get("bedrock_model_id"),
            "response_model": resp.get("model"), "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"), "finish_reason": choice.get("finish_reason"),
            "content_chars": len(((choice.get("message") or {}).get("content")) or ""),
            "error": rec.get("error"), "attempt_errors": rec.get("attempt_errors")}


def execute(item: dict, cfg, gen: LLMClient, ev: LLMClient) -> dict:
    kind = item["kind"]
    if kind == "qa_generation":
        chunk = Chunk.model_validate(item["chunk"])
        fields, err = generate_for_chunk(chunk, gen, cfg, target_difficulty=item["target_difficulty"])
        out = {"parse_ok": fields is not None, "error": err, "fields": fields}
        if fields:
            cand = _make_candidate(chunk, fields, gen, target_difficulty=item["target_difficulty"])
            out["rule_reasons"] = check_rules(cand, chunk, cfg.validation)
        return out
    if kind == "validation":
        cand = CandidateQA.model_validate(item["candidate"])
        chunk = Chunk.model_validate(item["chunk"])
        verdict = judge_answerability(cand, chunk, gen, cfg.validation)
        base = run_baseline(cand, chunk, gen, cfg.validation)
        return {"verdict": verdict, "judge_passed": judge_passed(verdict, cfg.validation),
                "baseline_correct": base["baseline_correct"], "baseline_prediction": base["prediction"]}
    if kind == "alternate":
        s = item["seed"]
        prompt = build_conflict_alternate_prompt(passage=item["passage"], question=s["question"],
                                                 gold_answer=s["gold_answer"])
        try:
            data = gen.complete_json(prompt, system_content=CONFLICT_ALTERNATE_SYSTEM, max_tokens=128,
                                     temperature=0.0)
            err = None
        except Exception as exc:  # noqa: BLE001
            data, err = None, f"{type(exc).__name__}: {exc}"
        alt = str((data or {}).get("alternate") or "").strip()
        return {"alternate": alt, "check": check_alternate(alt, s["gold_answer"], item["passage"]) or "ok",
                "error": err}
    job = dict(item["job"])
    job["system"] = SYSTEMS[job["system"]]
    r = _evaluate_one(eval_id=f"reg_{item['item_id']}", model=item["model"], client=ev, cfg=cfg, **job)
    d = r.model_dump(mode="json")
    return {k: d.get(k) for k in ("prediction", "exact_match", "token_f1", "llm_judge_correct", "abstained",
                                  "hallucinated", "metadata")}


def cmd_run(args) -> None:
    cfg = load_config(CONFIG)
    items = list(jsonl(REG / "items.jsonl"))
    paths = [p for p in args.paths.split(",") if p]
    run_id = ("dryrun_" if args.dry_run else "p1_regression_") + time.strftime("%Y%m%d_%H%M%S")
    run_dir = (Path(tempfile.mkdtemp()) if args.dry_run else REG / "runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    ledger = run_dir / "dry_ledger.jsonl" if args.dry_run else LEDGER
    guard = BudgetGuard(ledger_path=ledger, history_paths=[] if args.dry_run else LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase="P1",
                        run_id=run_id)
    item_ref: dict = {"item": None}
    clients = {}
    sinks: dict[str, list] = {}
    for p in paths:
        if args.dry_run:
            # Offline: both "paths" use the bedrock backend with the replay client.
            pcfg, gen, ev = make_clients(cfg, "bedrock", run_dir / p, guard, item_ref)
        else:
            pcfg, gen, ev = make_clients(cfg, p, run_dir / p, guard, None)
        sinks[p] = []
        capture(gen, sinks[p])
        capture(ev, sinks[p])
        clients[p] = (pcfg, gen, ev)
    print(f"run {run_id}: {len(items)} items x {args.reps} reps x paths {paths}; "
          f"P1 spent so far ${guard.spent('phase:P1'):.4f}, total ${guard.spent('total'):.4f}", flush=True)

    # Connectivity probe: one tiny call per path; a path that cannot answer is dropped.
    for p in list(paths):
        _, gen, _ = clients[p]
        item_ref["item"] = {"kind": "probe", "logged": {"prediction": "OK"}}
        try:
            gen.complete("Reply with the single word OK.", max_tokens=5, temperature=0.0)
            print(f"probe {p}: ok", flush=True)
        except (BudgetExceeded, StopConditionTriggered):
            raise
        except Exception as exc:  # noqa: BLE001
            print(f"probe {p}: FAILED ({type(exc).__name__}: {str(exc)[:160]}); path dropped", flush=True)
            paths.remove(p)
    sinks_start = {p: len(sinks[p]) for p in paths}

    stopped = None
    with (run_dir / "results.jsonl").open("w", encoding="utf-8") as out:
        try:
            for rep in range(1, args.reps + 1):
                order = paths if rep % 2 else list(reversed(paths))
                for it in items:
                    for p in order:
                        pcfg, gen, ev = clients[p]
                        item_ref["item"] = it
                        n0 = len(sinks[p])
                        t0 = time.time()
                        output = execute(it, pcfg, gen, ev)
                        calls = [call_summary(r) for r in sinks[p][n0:]]
                        out.write(json.dumps({"run_id": run_id, "rep": rep, "path": p, "item_id": it["item_id"],
                                              "kind": it["kind"], "stratum": it["stratum"],
                                              "model": it.get("model", GEN_MODEL), "output": output,
                                              "calls": calls, "wall_s": round(time.time() - t0, 3)},
                                             ensure_ascii=False, default=str) + "\n")
                        out.flush()
                print(f"rep {rep} done; P1 spent ${guard.spent('phase:P1'):.4f}", flush=True)
        except (BudgetExceeded, StopConditionTriggered) as exc:
            stopped = f"{type(exc).__name__}: {exc}"
            print("STOPPED:", stopped, flush=True)

    summary = {"run_id": run_id, "dry_run": args.dry_run, "paths": paths, "reps": args.reps,
               "items": len(items), "calls": guard.calls, "stopped": stopped,
               "spent_this_run_usd": round(sum(json.loads(l)["usd"] for l in (ledger.read_text().splitlines() if ledger.exists() else [])
                                               if json.loads(l).get("run_id") == run_id), 6),
               "reserved_worst_case_usd": round(sum(json.loads(l)["reserved_usd"] for l in
                                                    (ledger.read_text().splitlines() if ledger.exists() else [])
                                                    if json.loads(l).get("run_id") == run_id), 6),
               "p1_spent_usd": round(guard.spent("phase:P1"), 6), "total_spent_usd": round(guard.spent("total"), 6),
               "probe_calls": {p: sinks_start[p] for p in paths}, "run_dir": str(run_dir)}
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


# =============================================================== report (offline)
def labels(kind: str, out: dict) -> dict[str, Any]:
    """Comparable labels per item kind (None = unavailable)."""
    if kind == "qa_generation":
        f = out.get("fields") or {}
        return {"parse_ok": out.get("parse_ok"), "rules_pass": (out.get("rule_reasons") == []) if f else None,
                "question": (f.get("question") or "").strip().lower() or None,
                "gold_answer": (f.get("gold_answer") or "").strip().lower() or None}
    if kind == "validation":
        v = out.get("verdict") or {}
        return {"judge_passed": out.get("judge_passed"), "answerable": v.get("answerable"),
                "answer_supported": v.get("answer_supported"), "answer_unique": v.get("answer_unique"),
                "question_clear": v.get("question_clear"), "baseline_correct": out.get("baseline_correct")}
    if kind == "alternate":
        return {"alternate": (out.get("alternate") or "").strip().lower() or None, "check": out.get("check")}
    md = out.get("metadata") or {}
    return {"correct": md.get("correct"), "abstained": out.get("abstained"),
            "judge_correct": out.get("llm_judge_correct"), "conflict_outcome": md.get("conflict_outcome"),
            "prediction": (out.get("prediction") or "").strip().lower() or None,
            "call_error": md.get("error")}


def logged_labels(item: dict) -> dict[str, Any]:
    lg = item.get("logged") or {}
    k = item["kind"]
    if k == "qa_generation":
        return {"parse_ok": True, "rules_pass": None, "question": lg["question"].strip().lower(),
                "gold_answer": lg["gold_answer"].strip().lower()}
    if k == "validation":
        return {"judge_passed": None, **{x: lg.get(x) for x in ("answerable", "answer_supported",
                                                               "answer_unique", "question_clear",
                                                               "baseline_correct")}}
    if k == "alternate":
        return {"alternate": (lg.get("alternate") or "").strip().lower() or None,
                "check": "ok" if lg.get("status") == "ok" else None}
    if not lg:
        return {}
    md = lg.get("metadata") or {}
    return {"correct": md.get("correct"), "abstained": lg.get("abstained"),
            "judge_correct": lg.get("llm_judge_correct"), "conflict_outcome": md.get("conflict_outcome"),
            "prediction": (lg.get("prediction") or "").strip().lower() or None, "call_error": md.get("error")}


def disagreement(a: list, b: list | None = None) -> float | None:
    """Share of differing pairs: within a list (b None) or across two lists. None values skipped."""
    a = [x for x in a if x is not None]
    if b is None:
        pairs = list(itertools.combinations(a, 2))
    else:
        b = [x for x in b if x is not None]
        pairs = [(x, y) for x in a for y in b]
    return sum(x != y for x, y in pairs) / len(pairs) if pairs else None


def pct(xs, q):
    xs = sorted(x for x in xs if x is not None)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs), 4) if xs else None


def cmd_report(args) -> None:
    runs = sorted((REG / "runs").glob("p1_regression_*"))
    if args.run_id:
        runs = [REG / "runs" / args.run_id]
    run_dir = runs[-1]
    rows = list(jsonl(run_dir / "results.jsonl"))
    summary = json.loads((run_dir / "summary.json").read_text())
    items = {it["item_id"]: it for it in jsonl(REG / "items.jsonl")}
    paths = sorted({r["path"] for r in rows})
    OUT.mkdir(parents=True, exist_ok=True)

    by = defaultdict(lambda: defaultdict(list))         # item -> path -> [labels per rep]
    for r in rows:
        by[r["item_id"]][r["path"]].append(labels(r["kind"], r["output"]))

    # ---- label agreement: within path, across paths, vs logged
    label_rows = []
    agg = defaultdict(lambda: defaultdict(list))
    for item_id, per_path in sorted(by.items()):
        it = items[item_id]
        logged = logged_labels(it)
        keys = sorted({k for reps in per_path.values() for lab in reps for k in lab})
        for key in keys:
            vals = {p: [lab.get(key) for lab in per_path.get(p, [])] for p in paths}
            row = {"item_id": item_id, "kind": it["kind"], "stratum": it["stratum"],
                   "model": it.get("model", GEN_MODEL), "label": key}
            for p in paths:
                row[f"within_{p}"] = disagreement(vals[p])
                lv = logged.get(key)
                row[f"vs_logged_{p}"] = (disagreement(vals[p], [lv]) if lv is not None else None)
            if len(paths) == 2:
                row["cross_path"] = disagreement(vals[paths[0]], vals[paths[1]])
            label_rows.append(row)
            group = (it["kind"], key)
            for p in paths:
                agg[group][f"within_{p}"].append(row[f"within_{p}"])
                agg[group][f"vs_logged_{p}"].append(row[f"vs_logged_{p}"])
            if "cross_path" in row:
                agg[group]["cross_path"].append(row["cross_path"])

    # ---- calls: tokens, latency, errors, model IDs
    calls = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for i, c in enumerate(r["calls"]):
            calls[(r["path"], c.get("model") or "?")]["calls"].append(c)
    tok_pairs = []
    by_item_rep = defaultdict(dict)
    for r in rows:
        by_item_rep[(r["item_id"], r["rep"])][r["path"]] = r
    for (item_id, rep), pp in by_item_rep.items():
        if len(pp) == 2:
            a, b = (pp[p]["calls"] for p in paths)
            for ca, cb in zip(a, b):
                if ca.get("prompt_tokens") and cb.get("prompt_tokens"):
                    tok_pairs.append({"item_id": item_id, "rep": rep, "model": ca.get("model"),
                                      paths[0]: ca["prompt_tokens"], paths[1]: cb["prompt_tokens"],
                                      "rel_diff": (cb["prompt_tokens"] - ca["prompt_tokens"]) / ca["prompt_tokens"]})
    logged_tok = []
    for r in rows:
        it = items[r["item_id"]]
        if it["kind"] == "qa_generation" and it.get("logged_usage") and r["calls"]:
            lp = it["logged_usage"]["prompt_tokens"]
            cp = r["calls"][0].get("prompt_tokens")
            if cp:
                logged_tok.append({"path": r["path"], "item_id": r["item_id"], "logged": lp, "now": cp,
                                   "rel_diff": (cp - lp) / lp})

    call_rows = []
    for (p, m), d in sorted(calls.items()):
        cs = d["calls"]
        ok = [c for c in cs if c["ok"]]
        call_rows.append({
            "path": p, "model": m, "calls": len(cs), "failed": len(cs) - len(ok),
            "retried_calls": sum(1 for c in cs if (c.get("attempt") or 1) > 1),
            "error_types": dict(Counter((c.get("error") or "").split(":")[0] for c in cs if not c["ok"])),
            "empty_outputs": sum(1 for c in ok if c["content_chars"] == 0),
            "finish_reasons": dict(Counter(c.get("finish_reason") for c in ok)),
            "model_ids_seen": sorted({str(c.get("bedrock_model_id") or c.get("response_model")) for c in ok}),
            "mean_prompt_tokens": mean([c["prompt_tokens"] for c in ok]),
            "mean_completion_tokens": mean([c["completion_tokens"] for c in ok]),
            "latency_p50_ms": pct([c["latency_ms"] for c in ok], 0.5),
            "latency_p95_ms": pct([c["latency_ms"] for c in ok], 0.95),
        })

    agg_rows = []
    for (kind, key), d in sorted(agg.items()):
        agg_rows.append({"kind": kind, "label": key, **{k: mean(v) for k, v in d.items()},
                         "n_items": len(d.get("cross_path") or d.get(f"within_{paths[0]}") or [])})

    (OUT / "labels_by_item.jsonl").write_text("".join(json.dumps(r) + "\n" for r in label_rows))
    (OUT / "prompt_token_pairs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in tok_pairs))
    (OUT / "prompt_tokens_vs_logged.jsonl").write_text("".join(json.dumps(r) + "\n" for r in logged_tok))
    result = {"run": summary, "agreement": agg_rows, "calls": call_rows,
              "prompt_tokens_cross_path": {
                  "pairs": len(tok_pairs),
                  "identical": sum(1 for t in tok_pairs if t["rel_diff"] == 0),
                  "within_2pct": sum(1 for t in tok_pairs if abs(t["rel_diff"]) <= 0.02),
                  "max_abs_rel_diff": max((abs(t["rel_diff"]) for t in tok_pairs), default=None),
                  "by_model": {m: {"pairs": len(v), "within_2pct": sum(abs(t["rel_diff"]) <= 0.02 for t in v),
                                   "mean_rel_diff": mean([t["rel_diff"] for t in v])}
                               for m, v in itertools.groupby(sorted(tok_pairs, key=lambda t: str(t["model"])),
                                                             key=lambda t: str(t["model"]))
                               for v in [list(v)]}},
              "prompt_tokens_vs_logged": {
                  p: {"pairs": len([t for t in logged_tok if t["path"] == p]),
                      "within_2pct": sum(1 for t in logged_tok if t["path"] == p and abs(t["rel_diff"]) <= 0.02),
                      "mean_rel_diff": mean([t["rel_diff"] for t in logged_tok if t["path"] == p])}
                  for p in paths}}
    (OUT / "regression_summary.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    print(json.dumps(result, indent=1, default=str))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("select")
    r = sub.add_parser("run")
    r.add_argument("--reps", type=int, default=3)
    r.add_argument("--paths", default="gateway,bedrock")
    r.add_argument("--dry-run", action="store_true")
    rp = sub.add_parser("report")
    rp.add_argument("--run-id")
    args = ap.parse_args()
    {"select": cmd_select, "run": cmd_run, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
