"""Paper 3 / RL-P3b: fresh, independent evaluation set (verified QA on never-used Paper 1 pages).

    ../../.venv/bin/python scripts/rl_p3b_data.py select            # offline: pick pages / chunks, isolation
    ../../.venv/bin/python scripts/rl_p3b_data.py run [--dry-run]   # PAID (cap $1): generate + verify QA
    ../../.venv/bin/python scripts/rl_p3b_data.py freeze            # offline: prompts + manifest (hashes)

Pages: eligible Paper 1 corpus pages (good QA chunks) that were never used by train, dev (dev_select
and dev_eval, i.e. the RL-P3a exploratory evaluation), verifier calibration, P2 screening, or the
RL-P3a training-data expansion (all 200 pages *picked* there, accepted or not). So no page was
involved in GRPO training, prompt optimisation, checkpoint selection, reward calibration or RL-P3a
evaluation.

QA pipeline identical to the RL-P3a expansion (scripts/rl_data_expand.py): gemma-3-27b, Paper 1 QA
prompt v3, temperature 0.2; Paper 1 rules + uniqueness; both training judges (answerability); evaluator
nova-lite answers correctly. QA verification is input construction only; failure outputs are
evaluated later by held-out judges, a held-out evaluator and held-out retrievers.

Isolation (all must hold, reported in the manifest):
- page level: no overlap with any earlier split or the expansion pages;
- context level: chunk char-5-gram containment < 0.8 against every train / dev passage, dev
  supporting sentence and P2 input passage;
- question level: normalised question not equal to any train / dev question, and token Jaccard
  < 0.8 against them.
"""

from __future__ import annotations

import argparse
import hashlib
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
from rl_data_expand import CONFIG, GENERATOR, JUDGES, PRICES, EVALUATOR, Fake, containment  # noqa: E402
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

OUT = HERE / "data" / "rl_p3b"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("RL-P3b")
CHUNKS_PER_PAGE, SEED = 2, 2028
CAPS = {"phase:RL-P3b": 10.0, "run:rl_p3b_eval_data": 1.0}


def _tokens(q: str) -> set[str]:
    return set(normalize_answer(q).split())


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def used_pages(sp: dict) -> set[str]:
    used = {r["page_id"] for r in sp["train"]} | {r["page_id"] for r in sp["dev"]} | set(sp["calibration_pages"])
    p2 = [json.loads(l) for l in (HERE / "data" / "p2" / "screen_chunks.jsonl").read_text().splitlines()]
    used |= {str(x["chunk"]["page_id"]) for x in p2}
    exp = [json.loads(l) for l in (HERE / "data" / "rl" / "expansion_selection.jsonl").read_text().splitlines()]
    used |= {str(x["chunk"]["page_id"]) for x in exp}           # every page picked by the expansion
    return used


def cmd_select(_a) -> None:
    rng = random.Random(SEED)
    cfg = load_config(CONFIG)
    sp = rl_data.build_splits()
    chunks, _ = rl_data.load_inputs()
    used = used_pages(sp)
    by_page: dict[str, list[dict]] = {}
    for c in sorted(chunks.values(), key=lambda c: c["chunk_id"]):
        if str(c["page_id"]) not in used and is_good_qa_chunk(Chunk.model_validate(c), cfg):
            by_page.setdefault(str(c["page_id"]), []).append(c)
    p2 = [json.loads(l) for l in (HERE / "data" / "p2" / "screen_chunks.jsonl").read_text().splitlines()]
    ctx = [r["passage"] for r in sp["train"] + sp["dev"]] + [r["supporting_sentence"] for r in sp["dev"]]
    ctx += [x["chunk"]["text"] for x in p2]
    ctx_grams = [char_ngrams(t) for t in ctx]
    items, rejected_overlap = [], 0
    for pid in sorted(by_page):
        cs = by_page[pid][:]
        rng.shuffle(cs)
        for c in cs[:CHUNKS_PER_PAGE]:
            g = char_ngrams(c["text"])
            if g and max(len(g & e) / len(g) for e in ctx_grams) >= 0.8:
                rejected_overlap += 1
                continue
            items.append(c)
    diffs = ["easy", "easy", "medium", "medium", "hard"]
    sel = [{"item_id": f"p3b_{i:03d}", "chunk": c, "target_difficulty": diffs[i % 5]} for i, c in enumerate(items)]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "eval_selection.jsonl").write_text("".join(json.dumps(x) + "\n" for x in sel))
    info = {"eligible_unused_pages": len(by_page), "candidates": len(sel),
            "pages": len({x["chunk"]["page_id"] for x in sel}),
            "rejected_chunk_overlap_with_train_dev_p2_contexts": rejected_overlap,
            "excluded_pages_total": len(used),
            "by_category": dict(Counter(x["chunk"]["category_group"] for x in sel))}
    (OUT / "eval_selection_manifest.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info, indent=1))


def cmd_run(a) -> None:
    check_role_separation([GENERATOR], JUDGES, [EVALUATOR])
    cfg = load_config(CONFIG)
    cfg.qa_generation.max_tokens, cfg.qa_generation.temperature = 1024, 0.2
    sel = [json.loads(l) for l in (OUT / "eval_selection.jsonl").read_text().splitlines()]
    run_id = ("dry_" if a.dry_run else "") + "rl_p3b_eval_data"
    ledger = Path(tempfile.mkdtemp()) / "l.jsonl" if a.dry_run else LEDGER
    guard = BudgetGuard(ledger_path=ledger, history_paths=[] if a.dry_run else LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase="RL-P3b",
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
    sp = rl_data.build_splits()
    prior = [r["question"] for r in sp["train"] + sp["dev"]]
    seen = {normalize_answer(q) for q in prior}
    prior_tok = [_tokens(q) for q in prior]
    accepted = []
    for r in results:
        if r["accepted"]:
            qn, qt = normalize_answer(r["question"]), _tokens(r["question"])
            near = max((_jaccard(qt, t) for t in prior_tok), default=0.0)
            if qn in seen or near >= 0.8 or not contains_answer(r["passage"], r["gold_answer"]):
                r["accepted"], r["stage"] = False, "dedup_or_answer_missing"
                continue
            seen.add(qn)
            prior_tok.append(qt)
            accepted.append(r)
    entries = [json.loads(l) for l in ledger.read_text().splitlines() if l.strip()] if ledger.exists() else []
    spent = sum(e["usd"] for e in entries if e.get("run_id") == run_id)
    summary = {"run_id": run_id, "candidates": len(results), "accepted": len(accepted),
               "acceptance_rate": round(len(accepted) / max(1, len(results)), 3),
               "rejected_at": dict(Counter(r["stage"] for r in results if not r["accepted"])),
               "accepted_by_category": dict(Counter(r["category"] for r in accepted)),
               "accepted_by_difficulty": dict(Counter(r["target_difficulty"] for r in accepted)),
               "accepted_pages": len({r["page_id"] for r in accepted}),
               "spent_usd": round(spent, 4), "minutes": round((time.time() - t0) / 60, 1)}
    if not a.dry_run:
        (OUT / "eval_qa_results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in results))
        rows = [rl_data.row(r["item_id"], "p3b_eval", r["page_id"], r["passage"], r["question"],
                            r["gold_answer"], r["supporting_sentence"],
                            {"category": r["category"], "answer_type": r["answer_type"], "source": "rl_p3b_eval"})
                for r in accepted]
        (OUT / "eval_inputs.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        (OUT / "eval_qa_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cmd_freeze(_a) -> None:
    rows = [json.loads(l) for l in (OUT / "eval_inputs.jsonl").read_text().splitlines() if l.strip()]
    sp = rl_data.build_splits()
    used = used_pages(sp)
    pages = {r["page_id"] for r in rows}
    prior_q = {normalize_answer(r["question"]) for r in sp["train"] + sp["dev"]}
    prior_tok = [_tokens(r["question"]) for r in sp["train"] + sp["dev"]]
    ctx_grams = [char_ngrams(r["passage"]) for r in sp["train"] + sp["dev"]]
    iso = {"eval_pages": len(pages), "eval_inputs": len(rows),
           "page_overlap_with_prior_splits_or_expansion": len(pages & used),
           "question_exact_overlap": sum(normalize_answer(r["question"]) in prior_q for r in rows),
           "question_max_token_jaccard": round(max(max(_jaccard(_tokens(r["question"]), t) for t in prior_tok)
                                                   for r in rows), 3),
           "context_max_char5_containment": round(max(max(len(char_ngrams(r["passage"]) & g) / max(1, len(char_ngrams(r["passage"])))
                                                          for g in ctx_grams) for r in rows), 3),
           "answer_in_passage": all(contains_answer(r["passage"], r["gold_answer"]) for r in rows)}
    iso["ok"] = (iso["page_overlap_with_prior_splits_or_expansion"] == 0 and iso["question_exact_overlap"] == 0
                 and iso["question_max_token_jaccard"] < 0.8 and iso["context_max_char5_containment"] < 0.8
                 and iso["answer_in_passage"])
    prompts = rl_data.to_prompts(rows, "B00")
    (OUT / "eval_prompts_B00.jsonl").write_text("".join(json.dumps(p) + "\n" for p in prompts))
    man = {"isolation": iso, "prompts": len(prompts),
           "sha256": {f: _sha(OUT / f) for f in ("eval_selection.jsonl", "eval_inputs.jsonl", "eval_prompts_B00.jsonl")}}
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))
    if not iso["ok"]:
        raise SystemExit("isolation check failed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("select")
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true")
    sub.add_parser("freeze")
    a = ap.parse_args()
    {"select": cmd_select, "run": cmd_run, "freeze": cmd_freeze}[a.cmd](a)


if __name__ == "__main__":
    main()
