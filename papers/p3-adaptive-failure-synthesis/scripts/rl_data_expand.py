"""Paper 3 / RL-P3a: training-data expansion (verified QA on unused Paper 1 corpus pages).

    ../../.venv/bin/python scripts/rl_data_expand.py select            # offline: pick pages / chunks
    ../../.venv/bin/python scripts/rl_data_expand.py run [--dry-run]   # PAID (cap $2): generate + verify

Pages: Paper 1 corpus pages not used by train, dev, calibration or P2 (325 eligible). 200 pages,
stratified by category (all pages of small categories), 2 good chunks per page, difficulty targets
40 / 40 / 20 (Paper 1 quotas).

Generation: gemma-3-27b (best P2 QA generator), Paper 1 QA prompt v3, temperature 0.2.

Verification (fail-closed):
- Paper 1 rules + answer-uniqueness heuristic;
- two training judges (deepseek, gpt-oss) must both pass answerability;
- evaluator nova-lite must answer correctly from the chunk (EM / F1 >= 0.6 / answer variant).

Isolation against every evaluation context: the page is not in dev / calibration / P2 / train;
the chunk is not a near-duplicate (char-5-gram containment >= 0.8) of any dev passage, dev
supporting sentence or P2 input passage (the dev distractor pool); the question is not a
near-duplicate of any train / dev question. Writes ``data/rl/train_expansion_inputs.jsonl`` and a
manifest; ``rl_data.py build`` merges accepted rows into the train split.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_data  # noqa: E402
from ragfailbench.budget import BudgetGuard, PriceTable  # noqa: E402
from ragfailbench.config import LLMConfig, load_config  # noqa: E402
from ragfailbench.evaluation.generation_metrics import contains_answer, contains_answer_variant, exact_match, \
    normalize_answer, token_f1  # noqa: E402
from ragfailbench.generation.llm_client import LLMClient  # noqa: E402
from ragfailbench.generation.prompts import ANSWERABILITY_JUDGE_SYSTEM, BASELINE_SYSTEM, build_answerability_prompt, \
    build_baseline_prompt  # noqa: E402
from ragfailbench.generation.qa_generator import _make_candidate, generate_for_chunk, is_good_qa_chunk  # noqa: E402
from ragfailbench.schemas.chunk import Chunk  # noqa: E402
from ragfailbench.utils import char_ngrams  # noqa: E402
from ragfailbench.validation.multi_judge import check_role_separation, decide_answerability, run_multi_judge  # noqa: E402
from ragfailbench.validation.rule_validator import check_answer_uniqueness, check_rules  # noqa: E402

CONFIG = HERE.parent / "bigdata2026-ragfailbench" / "configs" / "stability" / "pilot_stability_s42.yaml"
OUT = HERE / "data" / "rl"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("RL-P3a")
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
GENERATOR, JUDGES, EVALUATOR = "gemma-3-27b", ["gpt-oss", "deepseek"], "nova-lite"
N_PAGES, CHUNKS_PER_PAGE, SEED = 200, 2, 2027
CAPS = {"phase:RL-P3a": 55.0, "run:rl_p3a_data_expansion": 2.0}


def containment(a: str, b: str) -> float:
    ga = char_ngrams(a)
    return len(ga & char_ngrams(b)) / len(ga) if ga else 0.0


def cmd_select(_a) -> None:
    rng = random.Random(SEED)
    cfg = load_config(CONFIG)
    sp = rl_data.build_splits()
    chunks, _ = rl_data.load_inputs()
    used = {r["page_id"] for r in sp["train"]} | {r["page_id"] for r in sp["dev"]} | set(sp["calibration_pages"])
    p2 = [json.loads(l) for l in (HERE / "data" / "p2" / "screen_chunks.jsonl").read_text().splitlines()]
    used |= {str(x["chunk"]["page_id"]) for x in p2}
    by_page: dict[str, list[dict]] = {}
    for c in sorted(chunks.values(), key=lambda c: c["chunk_id"]):
        if str(c["page_id"]) not in used and is_good_qa_chunk(Chunk.model_validate(c), cfg):
            by_page.setdefault(str(c["page_id"]), []).append(c)
    by_cat: dict[str, list[str]] = {}
    for pid, cs in by_page.items():
        by_cat.setdefault(cs[0]["category_group"], []).append(pid)
    for v in by_cat.values():
        v.sort()
        rng.shuffle(v)
    picked: list[str] = []
    while len(picked) < N_PAGES and any(by_cat.values()):          # round robin over categories
        for cat in sorted(by_cat):
            if by_cat[cat] and len(picked) < N_PAGES:
                picked.append(by_cat[cat].pop())
    # isolation against evaluation contexts: dev passages + supporting sentences + P2 inputs
    eval_texts = [r["passage"] for r in sp["dev"]] + [r["supporting_sentence"] for r in sp["dev"]]
    eval_texts += [x["chunk"]["text"] for x in p2]
    eval_grams = [char_ngrams(t) for t in eval_texts]
    items, rejected_overlap = [], 0
    for pid in picked:
        cs = by_page[pid][:]
        rng.shuffle(cs)
        for c in cs[:CHUNKS_PER_PAGE]:
            g = char_ngrams(c["text"])
            if g and max(len(g & e) / len(g) for e in eval_grams) >= 0.8:
                rejected_overlap += 1
                continue
            items.append(c)
    diffs = ["easy", "easy", "medium", "medium", "hard"]
    sel = [{"item_id": f"exp_{i:03d}", "chunk": c, "target_difficulty": diffs[i % 5]} for i, c in enumerate(items)]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "expansion_selection.jsonl").write_text("".join(json.dumps(x) + "\n" for x in sel))
    info = {"eligible_pages": len(by_page), "picked_pages": len(picked), "candidates": len(sel),
            "rejected_chunk_overlap_with_eval_contexts": rejected_overlap,
            "by_category": dict(Counter(x["chunk"]["category_group"] for x in sel)),
            "by_difficulty": dict(Counter(x["target_difficulty"] for x in sel))}
    (OUT / "expansion_selection_manifest.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info, indent=1))


class Fake:
    def __call__(self, model_id, messages, **kw):
        from types import SimpleNamespace
        sysm = messages[0]["content"] if messages[0]["role"] == "system" else ""
        if "dataset annotator" in sysm:
            text = json.dumps({"question": "q?", "gold_answer": "x", "supporting_sentence": "x", "answer_type": "other",
                               "difficulty": "easy", "reasoning_type": "single_fact", "is_time_sensitive": False})
        elif sysm == ANSWERABILITY_JUDGE_SYSTEM:
            text = '{"answerable": true, "answer_supported": true, "answer_unique": true, "question_clear": true, "confidence": 0.9}'
        else:
            text = "x"
        tin = sum(len(m["content"]) for m in messages) // 3
        return SimpleNamespace(ok=True, text=text, reasoning_text="", stop_reason="end_turn", input_tokens=tin,
                               output_tokens=200, total_tokens=tin + 200, latency_ms=1, server_latency_ms=1, attempts=1,
                               request_id="d", request_hash="d", error_type=None, error_message=None, retryable=None,
                               attempt_errors=[])


def cmd_run(a) -> None:
    check_role_separation([GENERATOR], JUDGES, [EVALUATOR])
    cfg = load_config(CONFIG)
    cfg.qa_generation.max_tokens, cfg.qa_generation.temperature = 1024, 0.2
    sel = [json.loads(l) for l in (OUT / "expansion_selection.jsonl").read_text().splitlines()]
    run_id = ("dry_" if a.dry_run else "") + "rl_p3a_data_expansion"
    ledger = Path(tempfile.mkdtemp()) / "l.jsonl" if a.dry_run else LEDGER
    guard = BudgetGuard(ledger_path=ledger, history_paths=[] if a.dry_run else LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase="RL-P3a",
                        run_id=run_id)
    tls = threading.local()

    def client():
        if getattr(tls, "c", None) is None:
            c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                                aws_region="us-east-1", max_retries=5))
            c.budget_guard = guard
            if a.dry_run:
                c._converse_fn = Fake()
            tls.c = c
        return tls.c

    def one(x):
        c = client()
        ch = Chunk.model_validate(x["chunk"])
        c.model = GENERATOR
        fields, err = generate_for_chunk(ch, c, cfg, target_difficulty=x["target_difficulty"])
        rec = {"item_id": x["item_id"], "page_id": str(ch.page_id), "chunk_id": ch.chunk_id,
               "category": ch.category_group, "target_difficulty": x["target_difficulty"], "gen_error": err}
        if not fields:
            return {**rec, "stage": "generation", "accepted": False}
        cand = _make_candidate(ch, fields, c, target_difficulty=x["target_difficulty"])
        reasons = check_rules(cand, ch, cfg.validation) + check_answer_uniqueness(cand, ch)
        rec.update(question=cand.question, gold_answer=cand.gold_answer, supporting_sentence=cand.supporting_sentence,
                   answer_type=cand.answer_type, rule_reasons=reasons, passage=ch.text)
        if reasons and not a.dry_run:
            return {**rec, "stage": "rules", "accepted": False}
        j = run_multi_judge(c, JUDGES, prompt=build_answerability_prompt(
            chunk_text=ch.text, question=cand.question, gold_answer=cand.gold_answer,
            supporting_sentence=cand.supporting_sentence), system=ANSWERABILITY_JUDGE_SYSTEM,
            decide=decide_answerability(0.6), max_tokens=800)
        rec["judges"] = j.to_dict()
        if not j.passed:
            return {**rec, "stage": "judges", "accepted": False}
        try:
            pred = c.complete(build_baseline_prompt(context=ch.text, question=cand.question),
                              system_content=BASELINE_SYSTEM, max_tokens=128, temperature=0.0, model=EVALUATOR).strip()
        except Exception as exc:  # noqa: BLE001 - fail closed
            return {**rec, "stage": "reader_error", "accepted": False, "reader_error": type(exc).__name__}
        ok = exact_match(pred, cand.gold_answer) >= 1 or token_f1(pred, cand.gold_answer) >= 0.6 or \
            contains_answer_variant(pred, cand.gold_answer)
        rec["reader_prediction"] = pred
        return {**rec, "stage": "reader", "accepted": bool(ok) or a.dry_run}

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(one, sel))
    # question-level dedup against train / dev and within the new set
    sp = rl_data.build_splits()
    seen = {normalize_answer(r["question"]) for r in sp["train"] + sp["dev"]}
    accepted = []
    for r in results:
        if r["accepted"]:
            qn = normalize_answer(r["question"])
            if qn in seen or not contains_answer(r["passage"], r["gold_answer"]):
                r["accepted"], r["stage"] = False, "dedup_or_answer_missing"
                continue
            seen.add(qn)
            accepted.append(r)
    entries = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()] if ledger.exists() else []
    spent = sum(e["usd"] for e in entries if e.get("run_id") == run_id)
    summary = {"run_id": run_id, "candidates": len(results), "accepted": len(accepted),
               "acceptance_rate": round(len(accepted) / max(1, len(results)), 3),
               "rejected_at": dict(Counter(r["stage"] for r in results if not r["accepted"])),
               "top_rule_reasons": dict(Counter(x for r in results for x in (r.get("rule_reasons") or [])).most_common(6)),
               "accepted_by_category": dict(Counter(r["category"] for r in accepted)),
               "accepted_by_difficulty": dict(Counter(r["target_difficulty"] for r in accepted)),
               "accepted_pages": len({r["page_id"] for r in accepted}),
               "spent_usd": round(spent, 4), "minutes": round((time.time() - t0) / 60, 1)}
    if not a.dry_run:
        (OUT / "expansion_results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in results))
        rows = [rl_data.row(f"train_exp_{r['item_id']}", "train", r["page_id"], r["passage"], r["question"],
                            r["gold_answer"], r["supporting_sentence"],
                            {"category": r["category"], "answer_type": r["answer_type"], "source": "rl_p3a_expansion"})
                for r in accepted]
        (OUT / "train_expansion_inputs.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        (OUT / "expansion_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("select")
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"select": cmd_select, "run": cmd_run}[a.cmd](a)


if __name__ == "__main__":
    main()
