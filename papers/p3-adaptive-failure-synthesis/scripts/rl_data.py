"""Paper 3 / RL-P1: dataset preparation and isolation checks for failure-injection training.

    ../../.venv/bin/python scripts/rl_data.py build      # offline, $0

Splits are by page; no page appears in two splits:
- **calibration:** pages of the human-audited Paper 1 items used to calibrate the verifiers in P2
  (kept out of training so verifier calibration stays independent of the policy);
- **dev:** P2 screening inputs (60 verified seeds + chunk-level QA accepted by both P2 judges);
- **train:** all other verified Paper 1 clean seeds (3 seed runs), deduplicated by question;
- **test_in / test_x:** not built in RL-P1. They need a new Wikipedia snapshot / public technical
  documentation plus QA generation verified by held-out judges (paid; needs approval).

Each row becomes one policy prompt per operator. Paper 1 files are only read.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))

from ragfailbench.evaluation.generation_metrics import contains_answer, normalize_answer  # noqa: E402
from training.policy_prompts import OPERATORS, build_messages  # noqa: E402

RUNS = REPO / "papers" / "bigdata2026-ragfailbench" / "data" / "runs"
AUDIT = REPO / "papers" / "bigdata2026-ragfailbench" / "reviews" / "audit_v2"
P2 = HERE / "data" / "p2"
OUT = HERE / "data" / "rl"
RUN_IDS = ("pilot_stability_s42", "pilot_stability_s123", "pilot_stability_s2026")


def jsonl(p: Path):
    with p.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_inputs():
    chunks: dict[str, dict] = {}
    for r in RUN_IDS:
        for c in jsonl(RUNS / r / "3_processed/chunks.jsonl"):
            chunks.setdefault(c["chunk_id"], c)
    seeds = [(r, s) for r in RUN_IDS for s in jsonl(RUNS / r / "6_final/clean_seeds.jsonl")]
    return chunks, seeds


def row(input_id: str, split: str, page_id, passage: str, question: str, gold: str, support: str,
        meta: dict) -> dict:
    return {"input_id": input_id, "split": split, "page_id": str(page_id), "passage": passage,
            "question": question, "gold_answer": gold, "supporting_sentence": support, **meta}


def build_splits() -> dict[str, list[dict]]:
    chunks, seeds = load_inputs()
    # calibration pages: Paper 1 audit items (by run / sample id)
    calib_pages = set()
    for f in ("clean_audit_annotator1.csv",):
        for r in csv.DictReader((AUDIT / f).open()):
            s = next((s for run, s in seeds if run == r["run_id"] and s["sample_id"] == r["sample_id"]), None)
            if s:
                calib_pages.add(str(s["source"]["page_id"]))
    for f in ("failure_audit_annotator1.csv",):
        for r in csv.DictReader((AUDIT / f).open()):
            sid = r["failure_id"].split("__")[0]
            s = next((s for run, s in seeds if run == r["run_id"] and s["sample_id"] == sid), None)
            if s:
                calib_pages.add(str(s["source"]["page_id"]))

    # dev: P2 inputs
    dev: list[dict] = []
    for x in jsonl(P2 / "screen_seeds.jsonl"):
        s = x["seed"]
        dev.append(row(f"dev_{x['input_id']}", "dev", x["page_id"], x["passage"], s["question"], s["gold_answer"],
                       s["supporting_sentence"], {"category": s["category_group"], "answer_type": s["answer_type"],
                                                  "source": "p2_seed"}))
    p2_runs = sorted(p for p in (P2 / "runs").glob("p2_screen_2026*") if (p / "summary.json").exists())
    chunk_inputs = {x["input_id"]: x for x in jsonl(P2 / "screen_chunks.jsonl")}
    if p2_runs:
        best: dict[str, dict] = {}
        for u in jsonl(p2_runs[-1] / "units.jsonl"):
            if u["task"] == "qa_generation" and u["valid"] and u["input_id"] not in best:
                best[u["input_id"]] = u
        for iid, u in sorted(best.items()):
            ch = chunk_inputs[iid]["chunk"]
            o = u["output"]
            if contains_answer(ch["text"], o["gold_answer"]):
                dev.append(row(f"dev_{iid}", "dev", ch["page_id"], ch["text"], o["question"], o["gold_answer"],
                               o["supporting_sentence"], {"category": ch["category_group"],
                                                          "answer_type": o.get("answer_type"),
                                                          "source": f"p2_qa_{u['generator']}"}))
    dev_pages = {r["page_id"] for r in dev} | {str(x["chunk"]["page_id"]) for x in chunk_inputs.values()}

    # train: remaining verified Paper 1 seeds, one per question
    train, seen_q = [], set()
    for run, s in sorted(seeds, key=lambda t: (t[0], t[1]["sample_id"])):
        page = str(s["source"]["page_id"])
        ch = chunks.get(s["source"]["chunk_id"])
        qn = normalize_answer(s["question"])
        if page in dev_pages or page in calib_pages or ch is None or qn in seen_q:
            continue
        if not contains_answer(ch["text"], s["gold_answer"]):
            continue
        seen_q.add(qn)
        train.append(row(f"train_{run[-4:]}_{s['sample_id']}", "train", page, ch["text"], s["question"],
                         s["gold_answer"], s["supporting_sentence"],
                         {"category": s["category_group"], "answer_type": s["answer_type"], "source": run}))
    # RL-P3a expansion: verified QA on unused pages (scripts/rl_data_expand.py)
    exp = OUT / "train_expansion_inputs.jsonl"
    if exp.exists():
        for r in jsonl(exp):
            qn = normalize_answer(r["question"])
            if r["page_id"] in dev_pages or r["page_id"] in calib_pages or qn in seen_q:
                continue
            seen_q.add(qn)
            train.append(r)
    # dev split by page (sha1 parity): dev_select for prompt / checkpoint selection and early
    # stopping; dev_eval only for the final method comparison
    for r in dev:
        r["dev_part"] = "dev_select" if int(hashlib.sha1(r["page_id"].encode()).hexdigest(), 16) % 2 == 0 else "dev_eval"
    return {"train": train, "dev": dev, "calibration_pages": sorted(calib_pages)}


def isolation_report(splits: dict) -> dict:
    tr, dv = splits["train"], splits["dev"]
    pages = {k: {r["page_id"] for r in splits[k]} for k in ("train", "dev")}
    cal = set(splits["calibration_pages"])
    qs = {k: {normalize_answer(r["question"]) for r in splits[k]} for k in ("train", "dev")}
    ps = {k: {hashlib.sha1(r["passage"].encode()).hexdigest() for r in splits[k]} for k in ("train", "dev")}
    checks = {
        "page_overlap_train_dev": len(pages["train"] & pages["dev"]),
        "page_overlap_train_calibration": len(pages["train"] & cal),
        "question_overlap_train_dev": len(qs["train"] & qs["dev"]),
        "passage_overlap_train_dev": len(ps["train"] & ps["dev"]),
        "train_answer_in_passage": all(contains_answer(r["passage"], r["gold_answer"]) for r in tr),
        "dev_answer_in_passage": all(contains_answer(r["passage"], r["gold_answer"]) for r in dv),
    }
    ds = {r["page_id"] for r in dv if r.get("dev_part") == "dev_select"}
    de = {r["page_id"] for r in dv if r.get("dev_part") == "dev_eval"}
    checks["page_overlap_dev_select_dev_eval"] = len(ds & de)
    checks["ok"] = (checks["page_overlap_dev_select_dev_eval"] == 0 and checks["page_overlap_train_dev"] == 0 and checks["page_overlap_train_calibration"] == 0
                    and checks["question_overlap_train_dev"] == 0 and checks["passage_overlap_train_dev"] == 0
                    and checks["train_answer_in_passage"] and checks["dev_answer_in_passage"])
    return checks


def to_prompts(rows: list[dict], prompt_set: str = "B00") -> list[dict]:
    out = []
    for r in rows:
        for op in OPERATORS:
            out.append({**r, "prompt_id": f"{r['input_id']}|{op}", "operator": op, "prompt_set": prompt_set,
                        "prompt": build_messages(op, passage=r["passage"], question=r["question"],
                                                 gold_answer=r["gold_answer"],
                                                 supporting_sentence=r["supporting_sentence"])})
    return out


def cmd_build(_args) -> None:
    splits = build_splits()
    iso = isolation_report(splits)
    if not iso["ok"]:
        raise SystemExit(f"isolation check failed: {iso}")
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}
    for part in ("dev_select", "dev_eval"):
        rows = [r for r in splits["dev"] if r["dev_part"] == part]
        q = OUT / f"{part}_prompts_B00.jsonl"
        q.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in to_prompts(rows)))
        files[q.name] = sha256(q)
    # fixed checkpoint-evaluation subset: 30 dev_select inputs per operator (seeded, category-balanced)
    import random as _r
    rng = _r.Random(2026)
    sel = [r for r in to_prompts([r for r in splits["dev"] if r["dev_part"] == "dev_select"])]
    ck = []
    for op in OPERATORS:
        pool = sorted([r for r in sel if r["operator"] == op], key=lambda r: r["prompt_id"])
        rng.shuffle(pool)
        ck += pool[:30]
    q = OUT / "dev_select_ckpt_subset.jsonl"
    q.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ck))
    files[q.name] = sha256(q)
    for k in ("train", "dev"):
        p = OUT / f"{k}_inputs.jsonl"
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in splits[k]))
        q = OUT / f"{k}_prompts_B00.jsonl"
        q.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in to_prompts(splits[k])))
        files[p.name], files[q.name] = sha256(p), sha256(q)
    sources = {f"{r}/{f}": sha256(RUNS / r / f) for r in RUN_IDS
               for f in ("3_processed/chunks.jsonl", "6_final/clean_seeds.jsonl")}
    manifest = {
        "splits": {k: {"inputs": len(splits[k]), "pages": len({r["page_id"] for r in splits[k]}),
                       "prompts": len(splits[k]) * len(OPERATORS),
                       "by_category": dict(Counter(r["category"] for r in splits[k])),
                       "by_source": dict(Counter(r["source"] for r in splits[k]))} for k in ("train", "dev")},
        "calibration_pages_excluded": len(splits["calibration_pages"]),
        "dev_parts": dict(Counter(r["dev_part"] for r in splits["dev"])),
        "isolation": iso, "operators": list(OPERATORS), "outputs_sha256": files, "sources_sha256": sources,
        "pending": {"test_in": "new Wikipedia snapshot + QA verified by held-out judges (paid, approval)",
                    "test_x": "public technical documentation (licence / version / URL per document) + QA (paid)"},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({k: manifest[k] for k in ("splits", "calibration_pages_excluded", "isolation")}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    args = ap.parse_args()
    {"build": cmd_build}[args.cmd](args)


if __name__ == "__main__":
    main()
