"""Paper 3 / P2: verifier calibration and full-feedback multi-model synthesis screening.

    select                 offline: dev inputs from Paper 1 (read only) -> data/p2/ (+ sha256 manifest)
    calibrate [--dry-run]  PAID: two independent judges x 3 replicates on human-labelled Paper 1 items
                           plus negative controls (invalid by construction)
    screen    [--dry-run]  PAID: every generator on every input for 4 synthesis tasks, fail-closed
                           verification (deterministic checks -> 2 judges [-> evaluator]), judge replicates
                           on a 25% subset for stability
    analyze                offline: calibration metrics, stability, yield and cost per generator/task,
                           complementarity tests -> reports/p2/
    audit-sheet            offline: blinded, randomised human-audit sheet + guidelines (no labels)

Run from papers/p3-adaptive-failure-synthesis with ../../.venv/bin/python. Budget-guarded:
phase P2 cap $10, cumulative $20 (ledger data/cost_ledger.jsonl). --dry-run uses a fake Bedrock
client and a temporary ledger (offline, $0).
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import random
import sys
import tempfile
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
PAPER1 = HERE.parent / "bigdata2026-ragfailbench"
RUNS = PAPER1 / "data" / "runs"
CONFIG = PAPER1 / "configs" / "stability" / "pilot_stability_s42.yaml"
AUDIT = PAPER1 / "reviews" / "audit_v2"
P2 = HERE / "data" / "p2"
PRICES_PATH = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
OUT = HERE / "reports" / "p2"
CAPS = {"phase:P2": 10.00, "total": 20.00}
SEED = 2026

GENERATORS = ["qwen3-32b", "ministral-14b", "gemma-3-27b", "mistral-large-3", "glm-4.7"]
JUDGES = ["deepseek", "gpt-oss"]
EVALUATOR = "nova-lite"
TASKS = ["qa_generation", "conflict_alternate", "semantic_hard_negative", "partial_evidence"]
N_CHUNKS_PER_CELL = 8          # 5 categories x 3 difficulty targets x 8 = 120 chunks
N_SEEDS_PER_CATEGORY = 12      # 60 seeds for the failure operators
CALIB_REPS = 3
STABILITY_REPS = 2             # extra judge runs on the stability subset
GEN_MAX_TOKENS = 1024          # same for every generator (reasoning models need room)
JUDGE_MAX_TOKENS = 800
GEN_TEMPERATURE = 0.2          # Paper 1 QA-generation setting; operators use 0.0 as in Paper 1 alternates

sys.path.insert(0, str(REPO / "src"))

from ragfailbench.budget import BudgetExceeded, BudgetGuard, PhaseLedgers, PriceTable, StopConditionTriggered  # noqa: E402

LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("P2")
from ragfailbench.config import LLMConfig, load_config  # noqa: E402
from ragfailbench.evaluation.generation_metrics import (  # noqa: E402
    contains_answer, contains_answer_variant, exact_match, token_f1,
)
from ragfailbench.failures.alternates import check_alternate  # noqa: E402
from ragfailbench.failures.llm_operators import (  # noqa: E402
    OPERATOR_SYSTEM, build_partial_evidence_prompt, build_semantic_hard_negative_prompt,
    check_partial_evidence, check_semantic_hard_negative, parse_passage,
)
from ragfailbench.generation.bedrock_backend import resolve_bedrock_model_id  # noqa: E402
from ragfailbench.generation.llm_client import LLMClient, extract_json  # noqa: E402
from ragfailbench.generation.prompts import (  # noqa: E402
    ABSENCE_JUDGE_SYSTEM, ANSWERABILITY_JUDGE_SYSTEM, BASELINE_SYSTEM, CONFLICT_ALTERNATE_SYSTEM,
    CORRECTNESS_JUDGE_SYSTEM, QA_GENERATION_SYSTEM, build_absence_judge_prompt, build_answerability_prompt,
    build_baseline_prompt, build_conflict_alternate_prompt, build_correctness_prompt,
)
from ragfailbench.generation.qa_generator import _make_candidate, generate_for_chunk, is_good_qa_chunk  # noqa: E402
from ragfailbench.schemas.chunk import Chunk  # noqa: E402
from ragfailbench.validation.multi_judge import (  # noqa: E402
    check_role_separation, decide_alternate_wrong, decide_answer_absent, decide_answerability, run_multi_judge,
)
from ragfailbench.validation.rule_validator import check_answer_uniqueness, check_rules  # noqa: E402

PRICES = PriceTable.from_json(PRICES_PATH)


def jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def stable_frac(key: str) -> float:
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


# =============================================================== select (offline)
def cmd_select(_args) -> None:
    rng = random.Random(SEED)
    cfg = load_config(CONFIG)
    chunks: dict[str, dict] = {}
    for run in ("pilot_stability_s42", "pilot_stability_s123", "pilot_stability_s2026"):
        for c in jsonl(RUNS / run / "3_processed/chunks.jsonl"):
            chunks.setdefault(c["chunk_id"], c)
    seeds = {(run, s["sample_id"]): s for run in ("pilot_stability_s42", "pilot_stability_s123",
                                                   "pilot_stability_s2026")
             for s in jsonl(RUNS / run / "6_final/clean_seeds.jsonl")}

    # ---- calibration set (human labels from Paper 1 audit_v2 + negative controls)
    a1 = {r["audit_id"]: r for r in csv.DictReader((AUDIT / "clean_audit_annotator1.csv").open())}
    a2 = {r["audit_id"]: r for r in csv.DictReader((AUDIT / "clean_audit_annotator2.csv").open())}
    calib = []
    clean_rows = []
    for aid, r in sorted(a1.items()):
        s = seeds[(r["run_id"], r["sample_id"])]
        ch = chunks.get(s["source"]["chunk_id"])
        if not ch:
            continue
        d1, d2 = r["decision"], a2[aid]["decision"]
        human = "valid" if d1 == d2 == "keep" else "invalid" if d1 != "keep" and d2 != "keep" else "disputed"
        row = {"calib_id": f"clean_{aid}", "kind": "clean_qa", "source": "paper1_audit_v2", "label": human,
               "annotators": [d1, d2], "question": s["question"], "gold_answer": s["gold_answer"],
               "supporting_sentence": s["supporting_sentence"], "answer_type": s["answer_type"],
               "context": ch["text"], "page_id": ch["page_id"]}
        calib.append(row)
        clean_rows.append(row)
    keep_rows = [r for r in clean_rows if r["label"] == "valid"]
    rng.shuffle(keep_rows)
    others = [s for s in seeds.values()]
    for r in keep_rows[:25]:   # wrong answer, same type, absent from the passage
        alts = [o["gold_answer"] for o in others if o["answer_type"] == r["answer_type"]
                and not contains_answer(r["context"], o["gold_answer"]) and o["gold_answer"] != r["gold_answer"]]
        calib.append({**r, "calib_id": r["calib_id"] + "_swap", "source": "control_answer_swap", "label": "invalid",
                      "annotators": [], "gold_answer": rng.choice(alts)})
    for r in keep_rows[25:] + keep_rows[:max(0, 25 - len(keep_rows[25:]))]:   # passage from another page
        cand = [chunks[o["source"]["chunk_id"]] for o in others if o["source"]["chunk_id"] in chunks
                and chunks[o["source"]["chunk_id"]]["page_id"] != r["page_id"]]
        ch = next(c for c in rng.sample(cand, 50) if not contains_answer(c["text"], r["gold_answer"]))
        calib.append({**r, "calib_id": r["calib_id"] + "_mismatch", "source": "control_passage_mismatch",
                      "label": "invalid", "annotators": [], "context": ch["text"], "page_id": ch["page_id"]})
    f1 = {r["audit_id"]: r for r in csv.DictReader((AUDIT / "failure_audit_annotator1.csv").open())}
    f2 = {r["audit_id"]: r for r in csv.DictReader((AUDIT / "failure_audit_annotator2.csv").open())}
    for aid, r in sorted(f1.items()):
        if r["operator"] not in ("missing_evidence", "hard_negative"):
            continue
        v1, v2 = r["human_injection_valid"], f2[aid]["human_injection_valid"]
        lab = "valid" if v1 == v2 == "yes" else "invalid" if v1 == v2 == "no" else "disputed"
        base = {"kind": "answer_absent", "question": r["question"], "gold_answer": r["gold_answer"],
                "operator": r["operator"], "severity": r["severity"]}
        calib.append({**base, "calib_id": f"absent_{aid}", "source": "paper1_audit_v2", "label": lab,
                      "annotators": [v1, v2], "context": r["contexts"]})
        # control: the gold supporting passage, which contains the answer -> "absent" claim invalid
        calib.append({**base, "calib_id": f"absent_{aid}_gold", "source": "control_gold_passage",
                      "label": "invalid", "annotators": [], "context": r["supporting_sentence"]})

    # ---- screening inputs: 120 chunks (one per page) and 60 verified seeds
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for c in chunks.values():
        if is_good_qa_chunk(Chunk.model_validate(c), cfg):
            by_cat[c["category_group"]].append(c)
    screen_chunks = []
    used_pages: set = set()
    for cat in sorted(by_cat):
        pool = sorted(by_cat[cat], key=lambda c: c["chunk_id"])
        rng.shuffle(pool)
        picked = []
        for c in pool:
            if c["page_id"] in used_pages:
                continue
            used_pages.add(c["page_id"])
            picked.append(c)
            if len(picked) == 3 * N_CHUNKS_PER_CELL:
                break
        for i, c in enumerate(picked):
            screen_chunks.append({"input_id": f"chunk_{len(screen_chunks):03d}", "chunk": c,
                                  "target_difficulty": ("easy", "medium", "hard")[i % 3]})
    toks = sorted(x["chunk"]["token_count"] for x in screen_chunks)
    t1, t2 = toks[len(toks) // 3], toks[2 * len(toks) // 3]
    for x in screen_chunks:
        n = x["chunk"]["token_count"]
        x["length_bucket"] = "short" if n <= t1 else "medium" if n <= t2 else "long"

    s42 = [s for (run, _), s in seeds.items() if run == "pilot_stability_s42"]
    seed_inputs = []
    for cat in sorted({s["category_group"] for s in s42}):
        pool = sorted([s for s in s42 if s["category_group"] == cat and s["source"]["chunk_id"] in chunks
                       and contains_answer(chunks[s["source"]["chunk_id"]]["text"], s["gold_answer"])
                       and chunks[s["source"]["chunk_id"]]["page_id"] not in used_pages],
                      key=lambda s: s["sample_id"])
        rng.shuffle(pool)
        by_type = defaultdict(list)
        for s in pool:
            by_type[s["answer_type"]].append(s)
        picked = []
        while len(picked) < N_SEEDS_PER_CATEGORY and any(by_type.values()):
            for t in sorted(by_type):
                if by_type[t] and len(picked) < N_SEEDS_PER_CATEGORY:
                    picked.append(by_type[t].pop())
        for s in picked:
            ch = chunks[s["source"]["chunk_id"]]
            seed_inputs.append({"input_id": f"seed_{len(seed_inputs):03d}", "seed": s, "passage": ch["text"],
                                "page_id": ch["page_id"]})

    P2.mkdir(parents=True, exist_ok=True)
    write_jsonl(P2 / "calibration.jsonl", calib)
    write_jsonl(P2 / "screen_chunks.jsonl", screen_chunks)
    write_jsonl(P2 / "screen_seeds.jsonl", seed_inputs)
    sources = {f"{run}/{f}": RUNS / run / f for run in ("pilot_stability_s42", "pilot_stability_s123",
                                                        "pilot_stability_s2026")
               for f in ("3_processed/chunks.jsonl", "6_final/clean_seeds.jsonl")}
    sources.update({f"audit_v2/{p.name}": p for p in sorted(AUDIT.glob("*.csv"))})
    manifest = {
        "created": time.strftime("%Y-%m-%d"), "seed": SEED, "generators": GENERATORS, "judges": JUDGES,
        "reader": EVALUATOR, "tasks": TASKS,
        "calibration": dict(Counter(f"{r['kind']}/{r['source']}/{r['label']}" for r in calib)),
        "screen_chunks": len(screen_chunks), "screen_seeds": len(seed_inputs),
        "chunk_cells": dict(Counter(f"{x['chunk']['category_group']}/{x['target_difficulty']}" for x in screen_chunks)),
        "seed_answer_types": dict(Counter(x["seed"]["answer_type"] for x in seed_inputs)),
        "source_sha256": {k: sha256(p) for k, p in sources.items()},
        "outputs_sha256": {p.name: sha256(p) for p in (P2 / "calibration.jsonl", P2 / "screen_chunks.jsonl",
                                                     P2 / "screen_seeds.jsonl")},
        "note": "Paper 1 files were only read; inputs are copies.",
    }
    (P2 / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({k: manifest[k] for k in ("calibration", "screen_chunks", "screen_seeds", "chunk_cells",
                                               "seed_answer_types")}, indent=1))


# =============================================================== clients, capture, fake
_tls = threading.local()


class FakeConverse:
    """Offline stand-in: plausible JSON per prompt type, so every downstream call is exercised."""

    def __call__(self, model_id, messages, **kw):
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = next((m["content"] for m in messages if m["role"] == "user"), "")
        if system == QA_GENERATION_SYSTEM:
            text = json.dumps({"question": "When was the thing founded?", "gold_answer": "1900",
                               "supporting_sentence": "x", "answer_type": "date", "difficulty": "easy",
                               "reasoning_type": "single_fact", "is_time_sensitive": False})
            tout = 300
        elif system == CONFLICT_ALTERNATE_SYSTEM:
            text, tout = '{"alternate": "Somewhere"}', 60
        elif system == OPERATOR_SYSTEM:
            text, tout = json.dumps({"passage": "word " * 90}), 250
        elif system == ANSWERABILITY_JUDGE_SYSTEM:
            text = ('{"answerable": true, "answer_supported": true, "answer_unique": true, '
                    '"question_clear": true, "confidence": 0.9}')
            tout = 180
        elif system == ABSENCE_JUDGE_SYSTEM:
            text, tout = '{"answer_available": false, "confidence": 0.9}', 160
        elif system == CORRECTNESS_JUDGE_SYSTEM:
            text, tout = '{"correct": false, "confidence": 0.9}', 160
        else:
            text, tout = "1900", 10
        tin = (len(system) + len(user)) // 3
        return SimpleNamespace(ok=True, text=text, reasoning_text="", stop_reason="end_turn", input_tokens=tin,
                               output_tokens=tout, total_tokens=tin + tout, latency_ms=1, server_latency_ms=1,
                               attempts=1, request_id="dry", request_hash="dry", error_type=None,
                               error_message=None, retryable=None, attempt_errors=[])


def thread_client(guard: BudgetGuard, raw_dir: Path, dry: bool) -> LLMClient:
    c = getattr(_tls, "client", None)
    if c is None:
        cfg = LLMConfig(backend="bedrock_runtime", aws_profile="research-admin", aws_region="us-east-1",
                        default_model=GENERATORS[0], max_retries=5, retry_backoff_seconds=2.0)
        c = LLMClient.from_config(cfg, raw_log_path=raw_dir / f"llm_raw_{threading.get_ident()}.jsonl")
        c.budget_guard = guard
        if dry:
            c._converse_fn = FakeConverse()
        original = c._append_raw

        def capture(rec: dict) -> None:
            sink = getattr(_tls, "sink", None)
            if sink is not None:
                sink.append({"role": getattr(_tls, "role", "?"), **call_summary(rec)})
            original(rec)

        c._append_raw = capture  # type: ignore[method-assign]
        _tls.client = c
    return c


def call_summary(rec: dict) -> dict:
    resp = rec.get("response") or {}
    usage = resp.get("usage") or {}
    content = (((resp.get("choices") or [{}])[0].get("message") or {}).get("content")) or ""
    mid = rec.get("bedrock_model_id") or resolve_bedrock_model_id(rec.get("model") or "")
    tin, tout = usage.get("prompt_tokens"), usage.get("completion_tokens")
    usd = PRICES.cost(mid, tin, tout) if tin is not None and tout is not None else None
    return {"model": rec.get("model"), "ok": rec.get("ok"), "attempt": rec.get("attempt"),
            "latency_ms": rec.get("latency_ms"), "prompt_tokens": tin, "completion_tokens": tout,
            "usd": usd, "empty": rec.get("ok") and not content.strip(), "error": rec.get("error"),
            "stop_reason": rec.get("stop_reason")}


class role:
    def __init__(self, name: str):
        self.name = name

    def __enter__(self):
        self.prev = getattr(_tls, "role", None)
        _tls.role = self.name

    def __exit__(self, *a):
        _tls.role = self.prev


# =============================================================== verification pieces
def judges_answerability(c, q, gold, support, context):
    return run_multi_judge(c, JUDGES, prompt=build_answerability_prompt(
        chunk_text=context, question=q, gold_answer=gold, supporting_sentence=support),
        system=ANSWERABILITY_JUDGE_SYSTEM, decide=decide_answerability(0.6), max_tokens=JUDGE_MAX_TOKENS)


def judges_absent(c, q, gold, context):
    return run_multi_judge(c, JUDGES, prompt=build_absence_judge_prompt(context=context, question=q,
                                                                        gold_answer=gold),
                           system=ABSENCE_JUDGE_SYSTEM, decide=decide_answer_absent, max_tokens=JUDGE_MAX_TOKENS)


def judges_alternate(c, q, gold, alt):
    return run_multi_judge(c, JUDGES, prompt=build_correctness_prompt(question=q, gold_answer=gold, prediction=alt),
                           system=CORRECTNESS_JUDGE_SYSTEM, decide=decide_alternate_wrong,
                           max_tokens=JUDGE_MAX_TOKENS)


def evaluator_correct(c, q, gold, context) -> tuple[bool, str]:
    try:
        pred = c.complete(build_baseline_prompt(context=context, question=q), system_content=BASELINE_SYSTEM,
                          max_tokens=128, temperature=0.0, model=EVALUATOR).strip()
    except Exception as exc:  # noqa: BLE001 - fail closed
        return False, f"error: {type(exc).__name__}"
    ok = exact_match(pred, gold) >= 1.0 or token_f1(pred, gold) >= 0.6 or contains_answer_variant(pred, gold)
    return bool(ok), pred


# =============================================================== calibrate (paid)
def calib_unit(item: dict, rep: int, guard, raw_dir, dry) -> dict:
    c = thread_client(guard, raw_dir, dry)
    _tls.sink = []
    with role("verify"):
        if item["kind"] == "clean_qa":
            r = judges_answerability(c, item["question"], item["gold_answer"], item["supporting_sentence"],
                                     item["context"])
        else:
            r = judges_absent(c, item["question"], item["gold_answer"], item["context"])
    return {"calib_id": item["calib_id"], "kind": item["kind"], "source": item["source"], "label": item["label"],
            "rep": rep, "result": r.to_dict(), "calls": _tls.sink}


def run_pool(fn, jobs, workers, out_path: Path) -> str | None:
    stopped = None
    with ThreadPoolExecutor(max_workers=workers) as ex, out_path.open("w", encoding="utf-8") as out:
        futs = [ex.submit(fn, *j) for j in jobs]
        done = 0
        for f in as_completed(futs):
            try:
                row = f.result()
            except (BudgetExceeded, StopConditionTriggered) as exc:
                stopped = stopped or f"{type(exc).__name__}: {exc}"
                for g in futs:
                    g.cancel()
                continue
            out.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
            done += 1
            if done % 200 == 0:
                print(f"  {done}/{len(futs)} units", flush=True)
    return stopped


def new_guard(run_id: str, dry: bool, run_dir: Path) -> tuple[BudgetGuard, Path]:
    ledger = run_dir / "dry_ledger.jsonl" if dry else LEDGER
    return BudgetGuard(ledger_path=ledger, history_paths=[] if dry else LEDGERS.read_paths(), prices=PRICES, caps=CAPS, phase="P2", run_id=run_id), ledger


def finish(run_id: str, run_dir: Path, ledger: Path, guard: BudgetGuard, stopped, extra: dict) -> None:
    entries = [json.loads(l) for l in ledger.read_text().splitlines()] if ledger.exists() else []
    mine = [e for e in entries if e.get("run_id") == run_id]
    summary = {"run_id": run_id, "calls": len(mine), "stopped": stopped,
               "spent_usd": round(sum(e["usd"] for e in mine), 6),
               "reserved_worst_case_usd": round(sum(e.get("reserved_usd", 0) for e in mine), 6),
               "p2_spent_usd": round(guard.spent("phase:P2"), 6), "total_spent_usd": round(guard.spent("total"), 6),
               "failed_calls": sum(1 for e in mine if not e.get("ok")), **extra, "run_dir": str(run_dir)}
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


def cmd_calibrate(args) -> None:
    check_role_separation(GENERATORS, JUDGES, [EVALUATOR])
    items = list(jsonl(P2 / "calibration.jsonl"))
    run_id = ("dry_" if args.dry_run else "") + "p2_calibration_" + time.strftime("%Y%m%d_%H%M%S")
    run_dir = (Path(tempfile.mkdtemp()) if args.dry_run else P2 / "runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    guard, ledger = new_guard(run_id, args.dry_run, run_dir)
    jobs = [(it, rep, guard, run_dir / "raw", args.dry_run) for rep in range(1, CALIB_REPS + 1) for it in items]
    print(f"{run_id}: {len(jobs)} judge-pair units; P2 spent so far ${guard.spent('phase:P2'):.4f}", flush=True)
    stopped = run_pool(calib_unit, jobs, args.workers, run_dir / "calibration_results.jsonl")
    finish(run_id, run_dir, ledger, guard, stopped, {"items": len(items), "reps": CALIB_REPS})


# =============================================================== screen (paid)
def screen_unit(task: str, inp: dict, gen: str, guard, raw_dir, dry, cfg) -> dict:
    c = thread_client(guard, raw_dir, dry)
    _tls.sink = []
    unit_id = f"{task}|{inp['input_id']}|{gen}"
    rec: dict[str, Any] = {"unit_id": unit_id, "task": task, "input_id": inp["input_id"], "generator": gen}
    stab = stable_frac(unit_id) < 0.25
    reps: list[dict] = []

    if task == "qa_generation":
        ch = Chunk.model_validate(inp["chunk"])
        rec.update(page_id=ch.page_id, category=ch.category_group, difficulty=inp["target_difficulty"],
                   length_bucket=inp["length_bucket"])
        c.model = gen
        with role("gen"):
            fields, err = generate_for_chunk(ch, c, cfg, target_difficulty=inp["target_difficulty"])
        rec["gen_error"] = err
        rec["output"] = fields
        if fields:
            cand = _make_candidate(ch, fields, c, target_difficulty=inp["target_difficulty"])
            reasons = check_rules(cand, ch, cfg.validation) + check_answer_uniqueness(cand, ch)
            rec["answer_type"] = cand.answer_type
            rec["det_reasons"] = reasons
            if not reasons or dry:
                with role("verify"):
                    j = judges_answerability(c, cand.question, cand.gold_answer, cand.supporting_sentence, ch.text)
                    ok, pred = evaluator_correct(c, cand.question, cand.gold_answer, ch.text)
                    rec["judges"], rec["reader_correct"], rec["reader_prediction"] = j.to_dict(), ok, pred
                    rec["valid"] = j.passed and ok
                    if stab:
                        for _ in range(STABILITY_REPS):
                            reps.append(judges_answerability(c, cand.question, cand.gold_answer,
                                                             cand.supporting_sentence, ch.text).to_dict())
    else:
        s = inp["seed"]
        rec.update(page_id=inp["page_id"], category=s["category_group"], difficulty=s["difficulty"],
                   answer_type=s["answer_type"])
        q, gold, passage = s["question"], s["gold_answer"], inp["passage"]
        with role("gen"):
            if task == "conflict_alternate":
                prompt, system = build_conflict_alternate_prompt(passage=passage, question=q, gold_answer=gold), \
                    CONFLICT_ALTERNATE_SYSTEM
            elif task == "semantic_hard_negative":
                prompt, system = build_semantic_hard_negative_prompt(passage=passage, question=q,
                                                                     gold_answer=gold), OPERATOR_SYSTEM
            else:
                prompt, system = build_partial_evidence_prompt(passage=passage, question=q, gold_answer=gold,
                                                               supporting_sentence=s["supporting_sentence"]), \
                    OPERATOR_SYSTEM
            try:
                text = c.complete(prompt, system_content=system, max_tokens=GEN_MAX_TOKENS, temperature=0.0,
                                  model=gen)
                data, err = extract_json(text), None
            except Exception as exc:  # noqa: BLE001 - generation failure is an outcome
                data, err = None, f"{type(exc).__name__}"
        rec["gen_error"] = err or (None if data else "json_parse_error")
        if task == "conflict_alternate":
            out = str((data or {}).get("alternate") or "").strip()
            reasons = [] if out and not check_alternate(out, gold, passage) else [check_alternate(out, gold, passage)
                                                                                  or "empty"]
        else:
            out = parse_passage(data)
            reasons = (check_semantic_hard_negative(out, question=q, gold_answer=gold, source_passage=passage,
                                                    supporting_sentence=s["supporting_sentence"])
                       if task == "semantic_hard_negative"
                       else check_partial_evidence(out, question=q, gold_answer=gold, source_passage=passage))
        rec["output"] = out
        rec["det_reasons"] = reasons if data else ["no_output"]
        if data and (not reasons or dry):
            with role("verify"):
                fn = (lambda: judges_alternate(c, q, gold, out)) if task == "conflict_alternate" \
                    else (lambda: judges_absent(c, q, gold, out))
                j = fn()
                rec["judges"], rec["valid"] = j.to_dict(), j.passed
                if stab:
                    for _ in range(STABILITY_REPS):
                        reps.append(fn().to_dict())
    rec.setdefault("valid", False)
    rec["det_pass"] = not rec.get("det_reasons") and rec.get("output") not in (None, "", {})
    rec["stability_reps"] = reps
    rec["calls"] = _tls.sink
    return rec


def cmd_screen(args) -> None:
    check_role_separation(GENERATORS, JUDGES, [EVALUATOR])
    cfg = copy.deepcopy(load_config(CONFIG))
    cfg.qa_generation.max_tokens = GEN_MAX_TOKENS
    cfg.qa_generation.temperature = GEN_TEMPERATURE
    chunks = list(jsonl(P2 / "screen_chunks.jsonl"))
    seeds = list(jsonl(P2 / "screen_seeds.jsonl"))
    if args.limit:
        chunks, seeds = chunks[: args.limit], seeds[: args.limit]
    run_id = ("dry_" if args.dry_run else "") + "p2_screen_" + time.strftime("%Y%m%d_%H%M%S")
    run_dir = (Path(tempfile.mkdtemp()) if args.dry_run else P2 / "runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    guard, ledger = new_guard(run_id, args.dry_run, run_dir)
    jobs = [("qa_generation", ch, g, guard, run_dir / "raw", args.dry_run, cfg) for ch in chunks for g in GENERATORS]
    jobs += [(t, sd, g, guard, run_dir / "raw", args.dry_run, cfg) for t in TASKS[1:] for sd in seeds
             for g in GENERATORS]
    random.Random(SEED).shuffle(jobs)          # interleave generators and tasks over time
    print(f"{run_id}: {len(jobs)} units; P2 spent so far ${guard.spent('phase:P2'):.4f}", flush=True)
    stopped = run_pool(screen_unit, jobs, args.workers, run_dir / "units.jsonl")
    finish(run_id, run_dir, ledger, guard, stopped, {"units": len(jobs)})


# =============================================================== rescue (paid, sensitivity only)
def lenient_parse(text: str) -> dict | None:
    """Accept raw control characters inside JSON strings (strict=False); no other repairs."""
    import re
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0), strict=False)
        return d if isinstance(d, dict) else None
    except json.JSONDecodeError:
        return None


def cmd_rescue(args) -> None:
    """Sensitivity analysis: re-score generator outputs that failed only on format (strict JSON or a
    synonym key) with the same deterministic checks and judges. The main run stays as is."""
    run = latest("p2_screen_")
    units = list(jsonl(run / "units.jsonl"))
    seeds = {x["input_id"]: x for x in jsonl(P2 / "screen_seeds.jsonl")}
    raws: dict[tuple, list[str]] = defaultdict(list)
    for f in (run / "raw").glob("*.jsonl"):
        for r in jsonl(f):
            if r.get("ok"):
                u = r["response"]["usage"]
                raws[(r["model"], u["prompt_tokens"], u["completion_tokens"], r["latency_ms"])].append(
                    r["response"]["choices"][0]["message"]["content"])
    todo = []
    for u in units:
        if u["task"] == "qa_generation" or not ("no_output" in (u.get("det_reasons") or [])
                                                or "empty" in (u.get("det_reasons") or [])):
            continue
        c = next(c for c in u["calls"] if c["role"] == "gen")
        texts = raws.get((u["generator"], c["prompt_tokens"], c["completion_tokens"], c["latency_ms"]), [])
        if len(texts) != 1:
            continue                                     # not uniquely matched: skip, counted below
        d = lenient_parse(texts[0])
        if d is None:
            continue
        out = str(d.get("alternate") or d.get("alternative") or "").strip() if u["task"] == "conflict_alternate" \
            else str(d.get("passage") or "").strip()
        if out:
            todo.append((u, out))
    run_id = ("dry_" if args.dry_run else "") + "p2_rescue_" + time.strftime("%Y%m%d_%H%M%S")
    run_dir = (Path(tempfile.mkdtemp()) if args.dry_run else P2 / "runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    guard, ledger = new_guard(run_id, args.dry_run, run_dir)

    def one(u, out):
        c = thread_client(guard, run_dir / "raw", args.dry_run)
        _tls.sink = []
        s = seeds[u["input_id"]]["seed"]
        q, gold, passage = s["question"], s["gold_answer"], seeds[u["input_id"]]["passage"]
        if u["task"] == "conflict_alternate":
            reasons = [] if not check_alternate(out, gold, passage) else [check_alternate(out, gold, passage)]
        elif u["task"] == "semantic_hard_negative":
            reasons = check_semantic_hard_negative(out, question=q, gold_answer=gold, source_passage=passage,
                                                   supporting_sentence=s["supporting_sentence"])
        else:
            reasons = check_partial_evidence(out, question=q, gold_answer=gold, source_passage=passage)
        valid, j = False, None
        if not reasons:
            with role("verify"):
                j = (judges_alternate(c, q, gold, out) if u["task"] == "conflict_alternate"
                     else judges_absent(c, q, gold, out))
            valid = j.passed
        return {"unit_id": u["unit_id"], "task": u["task"], "generator": u["generator"], "output": out,
                "det_reasons": reasons, "judges": j.to_dict() if j else None, "valid": valid, "calls": _tls.sink}

    stopped = run_pool(one, todo, args.workers, run_dir / "rescued_units.jsonl")
    finish(run_id, run_dir, ledger, guard, stopped, {"format_failures_rescued": len(todo), "source_run": run.name})


# =============================================================== analyze (offline)
def latest(prefix: str) -> Path:
    runs = sorted(p for p in (P2 / "runs").glob(prefix + "*") if (p / "summary.json").exists())
    if not runs:
        raise SystemExit(f"no {prefix} run found")
    return runs[-1]


def kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


# Controls found on inspection to be mislabelled by construction: the gold sentence does not name
# the question's subject ("the town", "the entire metropolitan area"), so "not answerable from this
# context alone" is a defensible verdict. Reported with and without them (post-hoc, disclosed).
CONTROL_LABEL_ERRORS = {"absent_F029_gold", "absent_F054_gold"}


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return [round(c - h, 3), round(c + h, 3)]


def binary_metrics(pred: list[bool], truth: list[bool]) -> dict:
    tp = sum(p and t for p, t in zip(pred, truth))
    fp = sum(p and not t for p, t in zip(pred, truth))
    fn = sum((not p) and t for p, t in zip(pred, truth))
    tn = sum((not p) and (not t) for p, t in zip(pred, truth))
    def r(x, y):
        return round(x / y, 3) if y else None
    return {"n": len(pred), "tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": r(tp, tp + fp),
            "precision_ci95": wilson(tp, tp + fp),
            "recall": r(tp, tp + fn), "specificity": r(tn, tn + fp), "accuracy": r(tp + tn, len(pred)),
            "kappa": kappa(pred, truth)}


def analyze_calibration(run: Path) -> dict:
    rows = list(jsonl(run / "calibration_results.jsonl"))
    by_item = defaultdict(list)
    for r in rows:
        by_item[r["calib_id"]].append(r)
    out: dict[str, Any] = {"run": run.name}
    out["control_label_errors_excluded"] = sorted(CONTROL_LABEL_ERRORS)
    for kind in ("clean_qa", "answer_absent"):
        all_items = {k: v for k, v in by_item.items() if v[0]["kind"] == kind and v[0]["label"] in ("valid", "invalid")}
        items = {k: v for k, v in all_items.items() if k not in CONTROL_LABEL_ERRORS}
        truth = [v[0]["label"] == "valid" for v in items.values()]
        res: dict[str, Any] = {"n_items": len(items), "n_valid": sum(truth),
                               "by_source": dict(Counter(f"{v[0]['source']}/{v[0]['label']}" for v in items.values()))}
        def majority(v, judge=None):
            votes = []
            for r in v:
                if judge is None:
                    votes.append(r["result"]["passed"])
                else:
                    jv = next(x for x in r["result"]["verdicts"] if x["judge"] == judge)
                    votes.append(jv["ok"] and jv["passed"])
            return sum(votes) * 2 > len(votes)
        for name in JUDGES + ["both (fail-closed)"]:
            judge = None if name.startswith("both") else name
            pred = [majority(v, judge) for v in items.values()]
            res[name] = binary_metrics(pred, truth)
            first = [(r := sorted(v, key=lambda x: x["rep"])[0]) and
                     (r["result"]["passed"] if judge is None else
                      next(x for x in r["result"]["verdicts"] if x["judge"] == judge)["passed"]) for v in items.values()]
            res[name]["single_run"] = binary_metrics(first, truth)
        # stability: share of items whose verdict changes across replicates
        for name in JUDGES + ["both (fail-closed)"]:
            judge = None if name.startswith("both") else name
            flips = 0
            for v in by_item.values():
                if v[0]["kind"] != kind:
                    continue
                vals = {(r["result"]["passed"] if judge is None else
                         next(x for x in r["result"]["verdicts"] if x["judge"] == judge)["passed"]) for r in v}
                flips += len(vals) > 1
            res.setdefault("unstable_item_share", {})[name] = round(
                flips / max(1, sum(1 for v in by_item.values() if v[0]["kind"] == kind)), 3)
        a = [next(x for x in r["result"]["verdicts"] if x["judge"] == JUDGES[0])["passed"]
             for v in items.values() for r in v]
        b = [next(x for x in r["result"]["verdicts"] if x["judge"] == JUDGES[1])["passed"]
             for v in items.values() for r in v]
        res["judge_judge_kappa"] = kappa(a, b)
        # same rule, real data only (human-labelled Paper 1 items; no constructed controls)
        human = {k: v for k, v in items.items() if v[0]["source"] == "paper1_audit_v2"}
        res["both_on_human_labelled_only"] = binary_metrics([majority(v) for v in human.values()],
                                                            [v[0]["label"] == "valid" for v in human.values()])
        if len(all_items) != len(items):
            res["both_including_control_label_errors"] = binary_metrics(
                [majority(v) for v in all_items.values()], [v[0]["label"] == "valid" for v in all_items.values()])
        res["verifier_errors"] = sum(r["result"]["n_errors"] for v in by_item.values() for r in v
                                     if v[0]["kind"] == kind)
        disputed = [k for k, v in by_item.items() if v[0]["kind"] == kind and v[0]["label"] == "disputed"]
        res["disputed_items_excluded"] = len(disputed)
        out[kind] = res
    return out


def unit_cost(u: dict) -> tuple[float, float]:
    g = sum(c["usd"] or 0 for c in u["calls"] if c["role"] == "gen")
    v = sum(c["usd"] or 0 for c in u["calls"] if c["role"] == "verify")
    return g, v


def fit_logit(X: np.ndarray, y: np.ndarray, ridge: float = 1e-2, iters: int = 50) -> tuple[np.ndarray, float]:
    """Ridge-penalised logistic regression by IRLS; returns (beta, log-likelihood)."""
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ beta, -30, 30)))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None]) + ridge * np.eye(X.shape[1])
        g = X.T @ (y - p) - ridge * beta
        step = np.linalg.solve(H, g)
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    p = np.clip(1 / (1 + np.exp(-np.clip(X @ beta, -30, 30))), 1e-12, 1 - 1e-12)
    return beta, float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))


def design(units: list[dict], stratum_key, interaction: bool) -> np.ndarray:
    gens = sorted({u["generator"] for u in units})
    strata = sorted({stratum_key(u) for u in units})
    cols = [np.ones(len(units))]
    for g in gens[1:]:
        cols.append(np.array([u["generator"] == g for u in units], float))
    for s in strata[1:]:
        cols.append(np.array([stratum_key(u) == s for u in units], float))
    if interaction:
        for g in gens[1:]:
            for s in strata[1:]:
                cols.append(np.array([u["generator"] == g and stratum_key(u) == s for u in units], float))
    return np.column_stack(cols)


def interaction_test(units: list[dict], stratum_key, B: int = 200, seed: int = SEED) -> dict:
    """Likelihood-ratio statistic for generator x stratum, p-value by parametric bootstrap under the
    additive (no-interaction) model."""
    y = np.array([bool(u["valid"]) for u in units], float)
    X0, X1 = design(units, stratum_key, False), design(units, stratum_key, True)
    b0, ll0 = fit_logit(X0, y)
    _, ll1 = fit_logit(X1, y)
    lr = 2 * (ll1 - ll0)
    rng = np.random.default_rng(seed)
    p0 = 1 / (1 + np.exp(-np.clip(X0 @ b0, -30, 30)))
    exceed = 0
    for _ in range(B):
        yb = (rng.random(len(y)) < p0).astype(float)
        _, l0 = fit_logit(X0, yb)
        _, l1 = fit_logit(X1, yb)
        exceed += 2 * (l1 - l0) >= lr
    return {"lr_stat": round(lr, 3), "df": X1.shape[1] - X0.shape[1], "p_bootstrap": round((exceed + 1) / (B + 1), 4),
            "B": B, "n": len(units)}


def crossfit_gain(units: list[dict], stratum_key, metric: str, splits: int = 200, seed: int = SEED) -> dict:
    """Gain of per-stratum static routing over the best single generator, both chosen on half of the
    pages and evaluated on the other half (full-feedback data, so every choice is observed)."""
    rng = random.Random(seed)
    pages = sorted({u["page_id"] for u in units})
    by_page_input = defaultdict(lambda: defaultdict(dict))   # input -> generator -> unit
    for u in units:
        by_page_input[u["input_key"]][u["generator"]] = u
    gens = sorted({u["generator"] for u in units})

    def score(us: list[dict]) -> float:
        valid = sum(u["valid"] for u in us)
        if metric == "valid_rate":
            return valid / max(1, len(us))
        cost = sum(sum(unit_cost(u)) for u in us)
        return valid / cost if cost > 0 else 0.0

    gains, oracle_gains = [], []
    for _ in range(splits):
        a = set(rng.sample(pages, len(pages) // 2))
        train = [u for u in units if u["page_id"] in a]
        test_inputs = [k for k, d in by_page_input.items() if next(iter(d.values()))["page_id"] not in a]
        best_single = max(gens, key=lambda g: score([u for u in train if u["generator"] == g]))
        route = {}
        for s in {stratum_key(u) for u in units}:
            cand = [u for u in train if stratum_key(u) == s]
            route[s] = max(gens, key=lambda g: (score([u for u in cand if u["generator"] == g]), g == best_single)) \
                if cand else best_single
        single = [by_page_input[k][best_single] for k in test_inputs if best_single in by_page_input[k]]
        routed = []
        for k in test_inputs:
            any_u = next(iter(by_page_input[k].values()))
            g = route.get(stratum_key(any_u), best_single)
            if g in by_page_input[k]:
                routed.append(by_page_input[k][g])
        s_single, s_routed = score(single), score(routed)
        if s_single > 0:
            gains.append(s_routed / s_single - 1)
        # per-request oracle on the test half (diagnostic upper reference, B06)
        oracle = []
        for k in test_inputs:
            us = list(by_page_input[k].values())
            valid_us = [u for u in us if u["valid"]]
            pick = (min(valid_us, key=lambda u: sum(unit_cost(u))) if valid_us
                    else min(us, key=lambda u: sum(unit_cost(u))))
            oracle.append(pick)
        if s_single > 0:
            oracle_gains.append(score(oracle) / s_single - 1)
    q = lambda xs, p: round(float(np.percentile(xs, p)), 4) if xs else None  # noqa: E731
    return {"metric": metric, "splits": len(gains), "mean_gain": round(float(np.mean(gains)), 4) if gains else None,
            "interval_2.5_97.5": [q(gains, 2.5), q(gains, 97.5)], "share_splits_positive": round(
                sum(g > 0 for g in gains) / len(gains), 3) if gains else None,
            "oracle_mean_gain": round(float(np.mean(oracle_gains)), 4) if oracle_gains else None}


def crossfit_best_single_vs(units: list[dict], baseline: str, metric: str, splits: int = 200,
                            seed: int = SEED) -> dict:
    """Best single generator (chosen on half of the pages) vs a fixed baseline generator, both scored
    on the other half; avoids the winner's-curse of choosing and scoring on the same data."""
    rng = random.Random(seed)
    pages = sorted({u["page_id"] for u in units})
    gens = sorted({u["generator"] for u in units})

    def score(us):
        valid = sum(u["valid"] for u in us)
        if metric == "valid_rate":
            return valid / max(1, len(us))
        cost = sum(sum(unit_cost(u)) for u in us)
        return valid / cost if cost > 0 else 0.0

    gains, picks = [], Counter()
    for _ in range(splits):
        a = set(rng.sample(pages, len(pages) // 2))
        train = [u for u in units if u["page_id"] in a]
        test = [u for u in units if u["page_id"] not in a]
        best = max(gens, key=lambda g: score([u for u in train if u["generator"] == g]))
        picks[best] += 1
        b = score([u for u in test if u["generator"] == baseline])
        if b > 0:
            gains.append(score([u for u in test if u["generator"] == best]) / b - 1)
    q = lambda xs, p: round(float(np.percentile(xs, p)), 4) if xs else None  # noqa: E731
    return {"metric": metric, "baseline": baseline, "mean_gain": round(float(np.mean(gains)), 4) if gains else None,
            "interval_2.5_97.5": [q(gains, 2.5), q(gains, 97.5)], "selected_generator_counts": dict(picks)}


def cmd_analyze(_args) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {}
    try:
        result["calibration"] = analyze_calibration(latest("p2_calibration_"))
    except SystemExit as e:
        result["calibration"] = str(e)
    run = latest("p2_screen_")
    units = list(jsonl(run / "units.jsonl"))
    for u in units:
        u["input_key"] = f"{u['task']}|{u['input_id']}"
    result["screen_run"] = json.loads((run / "summary.json").read_text())
    strict = summarize(units)
    result.update(strict)
    _write_csv(OUT / "yield_cost_by_generator_task.csv", strict["yield_cost"])
    result["stability"] = stability(units)
    # lenient-parsing sensitivity: units that failed only on output format, re-scored (p2_rescue run)
    rescue_runs = sorted(p for p in (P2 / "runs").glob("p2_rescue_*") if (p / "summary.json").exists())
    if rescue_runs:
        rescued = {r["unit_id"]: r for r in jsonl(rescue_runs[-1] / "rescued_units.jsonl")}
        lenient = []
        for u in units:
            r = rescued.get(u["unit_id"])
            if r:
                u = {**u, "valid": r["valid"], "calls": u["calls"] + r["calls"], "rescued": True}
            lenient.append(u)
        len_sum = summarize(lenient)
        result["lenient_parsing_sensitivity"] = {"rescue_run": rescue_runs[-1].name, "units_rescued": len(rescued),
                                                 "now_valid": sum(r["valid"] for r in rescued.values()), **len_sum}
        _write_csv(OUT / "yield_cost_by_generator_task_lenient.csv", len_sum["yield_cost"])
    (OUT / "p2_summary.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    print(json.dumps({k: result[k] for k in ("totals", "stability")}, indent=1, default=str))


def summarize(units: list[dict]) -> dict:
    result: dict[str, Any] = {}
    # ---- yield and cost per generator x task (generation and verification separately)
    rows = []
    for (task, gen), us in sorted(_group(units, lambda u: (u["task"], u["generator"])).items()):
        g = sum(unit_cost(u)[0] for u in us)
        v = sum(unit_cost(u)[1] for u in us)
        n_valid = sum(u["valid"] for u in us)
        calls = [c for u in us for c in u["calls"]]
        gen_calls = [c for c in calls if c["role"] == "gen"]
        rows.append({
            "task": task, "generator": gen, "units": len(us),
            "gen_failed": sum(1 for u in us if u.get("gen_error")),
            "det_pass": sum(1 for u in us if u.get("det_pass")),
            "judge_pass": sum(1 for u in us if (u.get("judges") or {}).get("passed")),
            "valid": n_valid, "valid_rate": round(n_valid / len(us), 3),
            "gen_cost_usd": round(g, 5), "verify_cost_usd": round(v, 5), "total_cost_usd": round(g + v, 5),
            "gen_cost_per_valid": round(g / n_valid, 6) if n_valid else None,
            "total_cost_per_valid": round((g + v) / n_valid, 6) if n_valid else None,
            "mean_gen_output_tokens": round(float(np.mean([c["completion_tokens"] for c in gen_calls
                                                           if c["completion_tokens"] is not None])), 1)
            if gen_calls else None,
            "empty_gen_outputs": sum(1 for c in gen_calls if c.get("empty")),
            "gen_latency_p50_ms": _pct([c["latency_ms"] for c in gen_calls], 0.5),
            "top_det_reasons": dict(Counter(r for u in us for r in (u.get("det_reasons") or [])).most_common(3)),
        })
    result["yield_cost"] = rows
    tot = {"gen_usd": round(sum(unit_cost(u)[0] for u in units), 4),
           "verify_usd": round(sum(unit_cost(u)[1] for u in units), 4),
           "valid": sum(u["valid"] for u in units), "units": len(units)}
    tot["cost_per_valid"] = round((tot["gen_usd"] + tot["verify_usd"]) / tot["valid"], 5) if tot["valid"] else None
    result["totals"] = tot
    result["complementarity"] = complementarity(units)
    return result


def stability(units: list[dict]) -> list[dict]:
    """Verifier nondeterminism: judge replicates on the 25% stability subset. Generation-side
    variance is not measured (one generation per unit)."""
    stab = []
    for task, us in sorted(_group(units, lambda u: u["task"]).items()):
        reps = [u for u in us if u.get("stability_reps") and u.get("judges")]
        if not reps:
            continue
        unstable, var_g, var_r = 0, [], []
        for u in reps:
            g_vals = [u["judges"]["passed"]] + [r["passed"] for r in u["stability_reps"]]
            if task == "qa_generation":
                g_vals = [g and u.get("reader_correct", False) for g in g_vals]
            unstable += len(set(g_vals)) > 1
            arr = np.array(g_vals, float)
            var_g.append(arr.var(ddof=1))
            # R1 = G - lambda*C with C the unit's own cost per replicate (generation + that replicate's
            # verification); verification calls differ little, so var(R1) ~ var(G)
            gen_c, ver_c = unit_cost(u)
            per_rep_ver = ver_c / max(1, 1 + len(u["stability_reps"]))
            var_r.append((arr - 0.1 * (gen_c + per_rep_ver) / 0.001).var(ddof=1))
        per_judge = {}
        for j in JUDGES:
            flips = 0
            for u in reps:
                vals = {next(v for v in u["judges"]["verdicts"] if v["judge"] == j)["passed"]} | {
                    next(v for v in r["verdicts"] if v["judge"] == j)["passed"] for r in u["stability_reps"]}
                flips += len(vals) > 1
            per_judge[j] = round(flips / len(reps), 3)
        stab.append({"task": task, "units_replicated": len(reps), "gate_unstable_share": round(unstable / len(reps), 3),
                     "mean_var_gate": round(float(np.mean(var_g)), 4), "mean_var_reward_R1": round(float(np.mean(var_r)), 4),
                     "unstable_share_per_judge": per_judge})
    return stab


def complementarity(units: list[dict]) -> dict:
    comp: dict[str, Any] = {}
    strata = {
        "qa_generation": {"category": lambda u: u["category"], "difficulty": lambda u: u["difficulty"],
                          "length": lambda u: u["length_bucket"]},
        "conflict_alternate": {"category": lambda u: u["category"], "answer_type": lambda u: u["answer_type"]},
        "semantic_hard_negative": {"category": lambda u: u["category"], "answer_type": lambda u: u["answer_type"]},
        "partial_evidence": {"category": lambda u: u["category"], "answer_type": lambda u: u["answer_type"]},
    }
    for task, keys in strata.items():
        us = [u for u in units if u["task"] == task]
        if not us:
            continue
        comp[task] = {}
        for name, key in keys.items():
            table = defaultdict(dict)
            for (s, g), grp in _group(us, lambda u: (key(u), u["generator"])).items():
                table[str(s)][g] = round(sum(x["valid"] for x in grp) / len(grp), 3)
            comp[task][name] = {"valid_rate_table": table, "interaction": interaction_test(us, key),
                                "crossfit_valid_per_usd": crossfit_gain(us, key, "valid_per_usd"),
                                "crossfit_valid_rate": crossfit_gain(us, key, "valid_rate")}
    # pooled across tasks: stratum = task x category (does the best generator change across failure types?)
    pooled_key = lambda u: (u["task"], u["category"])  # noqa: E731
    comp["all_tasks"] = {"task": {"interaction": interaction_test(units, lambda u: u["task"]),
                                  "crossfit_valid_per_usd": crossfit_gain(units, lambda u: u["task"], "valid_per_usd"),
                                  "crossfit_valid_rate": crossfit_gain(units, lambda u: u["task"], "valid_rate")},
                         "task_x_category": {"crossfit_valid_per_usd": crossfit_gain(units, pooled_key, "valid_per_usd"),
                                             "crossfit_valid_rate": crossfit_gain(units, pooled_key, "valid_rate")}}
    for task in TASKS:
        us = [u for u in units if u["task"] == task]
        if us:
            comp[task]["best_single_vs_B00_qwen3-32b"] = {
                m: crossfit_best_single_vs(us, "qwen3-32b", m) for m in ("valid_per_usd", "valid_rate")}
    return comp


def _group(xs, key):
    g = defaultdict(list)
    for x in xs:
        g[key(x)].append(x)
    return g


def _pct(xs, q):
    xs = sorted(x for x in xs if x is not None)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in r.items()})


# =============================================================== audit sheet (offline)
def cmd_audit_sheet(args) -> None:
    rng = random.Random(SEED + 1)
    run = latest("p2_screen_")
    units = [u for u in jsonl(run / "units.jsonl") if u.get("det_pass")]
    chunks = {x["input_id"]: x for x in jsonl(P2 / "screen_chunks.jsonl")}
    seeds = {x["input_id"]: x for x in jsonl(P2 / "screen_seeds.jsonl")}
    picked = []
    for (task, gen), us in sorted(_group(units, lambda u: (u["task"], u["generator"])).items()):
        us = sorted(us, key=lambda u: u["unit_id"])
        rng.shuffle(us)
        val = [u for u in us if u["valid"]][:2]
        inv = [u for u in us if not u["valid"]][: max(0, args.per_cell - len(val))]
        picked += (val + inv)[: args.per_cell]
    rng.shuffle(picked)
    rows, key = [], {}
    for i, u in enumerate(picked):
        aid = f"A{i + 1:03d}"
        if u["task"] == "qa_generation":
            o = u["output"] or {}
            ctx = chunks[u["input_id"]]["chunk"]["text"]
            item = {"question": o.get("question"), "answer": o.get("gold_answer"), "evidence": o.get("supporting_sentence"),
                    "passage": ctx, "candidate_text": ""}
        else:
            s = seeds[u["input_id"]]["seed"]
            item = {"question": s["question"], "answer": s["gold_answer"], "evidence": s["supporting_sentence"],
                    "passage": seeds[u["input_id"]]["passage"], "candidate_text": u["output"]}
        rows.append({"audit_id": aid, "task": u["task"], **item, "valid (yes/no)": "", "realistic (1-5)": "",
                     "issue": "", "notes": ""})
        key[aid] = {"unit_id": u["unit_id"], "generator": u["generator"], "auto_valid": u["valid"]}
    out = P2 / "audit"
    out.mkdir(parents=True, exist_ok=True)
    _write_csv(out / "p2_audit_sheet_BLIND.csv", rows)
    (out / "p2_audit_key_DO_NOT_OPEN_BEFORE_LABELLING.json").write_text(json.dumps(key, indent=1) + "\n")
    print(f"{len(rows)} items -> {out}/p2_audit_sheet_BLIND.csv (generator and automatic verdict hidden)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("select")
    for name in ("calibrate", "screen"):
        p = sub.add_parser(name)
        p.add_argument("--dry-run", action="store_true")
        p.add_argument("--workers", type=int, default=8)
        if name == "screen":
            p.add_argument("--limit", type=int, default=0, help="first N chunks and N seeds (smoke test)")
    sub.add_parser("analyze")
    rs = sub.add_parser("rescue")
    rs.add_argument("--dry-run", action="store_true")
    rs.add_argument("--workers", type=int, default=8)
    a = sub.add_parser("audit-sheet")
    a.add_argument("--per-cell", type=int, default=3)
    args = ap.parse_args()
    {"select": cmd_select, "calibrate": cmd_calibrate, "screen": cmd_screen, "analyze": cmd_analyze,
     "audit-sheet": cmd_audit_sheet, "rescue": cmd_rescue}[args.cmd](args)


if __name__ == "__main__":
    main()
