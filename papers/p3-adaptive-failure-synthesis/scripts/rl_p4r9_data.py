"""Paper 3 / RL-P4R9: question sets and the generation manifest (CPU, $0; nothing is generated or read).

    python scripts/rl_p4r9_data.py build      # -> data/rl_p4r9/manifest.json (prompt ids, page ids, request hashes)
    python scripts/rl_p4r9_data.py verify     # recompute every hash; exits non-zero on any change
    python scripts/rl_p4r9_data.py prompts --stage stage1 --out runs/rl_p4r9/prompts_stage1.jsonl   # scoring input

Stage 1: the 160 DEV partial-evidence questions (RL-P4R C and V; their prompt ids, not their candidates).
Stage 2: the partial-evidence training prompts on pages used by none of C, V, the RL-P4R7 confirmation set, dev or
RL-P3b (the RL-P4R8 plan pool: 72 prompts, 60 pages). Only ids, page ids and hashes are written; passages,
questions and answers of stage 2 are not printed or inspected.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from training import rl_p4r9_arms as ARMS  # noqa: E402

D = HERE / "data" / "rl_p4r9"
MANIFEST = D / "manifest.json"
TRAIN = HERE / "data" / "rl" / "train_prompts_B00.jsonl"
OP = "partial_evidence"
EXPECTED = {"stage1": {"prompts": 160, "pages": 149}, "stage2": {"prompts": 72, "pages": 60}}
STAGE_ARMS = {"stage1": ARMS.ARMS, "stage2": ARMS.ARMS}   # stage 2: all arms generated, only A0 + the chosen arm opened


def jl(p) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _pages(files) -> set[str]:
    out = set()
    for f in files:
        out |= {str(r["page_id"]) for r in jl(f) if r.get("page_id")}
    return out


def stage_prompts(stage: str) -> list[dict]:
    """Training-prompt rows of a stage, sorted by prompt id."""
    meta = {r["prompt_id"]: r for r in jl(TRAIN)}
    if stage == "stage1":
        ids = {g["prompt_id"] for st in ("calib", "valid") for g in jl(HERE / "data" / "rl_p4r" / f"groups_{st}.jsonl")
               if g["operator"] == OP}
        rows = [meta[i] for i in ids]
    elif stage == "stage2":
        used = _pages([HERE / "data" / "rl_p4r" / "groups_calib.jsonl", HERE / "data" / "rl_p4r" / "groups_valid.jsonl",
                       HERE / "data" / "rl_p4r7" / "groups_confirm.jsonl"])
        other = _pages([*glob.glob(str(HERE / "data" / "rl" / "dev*.jsonl")), HERE / "data" / "rl_p3b" / "eval_inputs.jsonl"])
        rows = [m for m in meta.values() if m["operator"] == OP and str(m["page_id"]) not in used | other]
    else:
        raise ValueError(stage)
    return sorted(rows, key=lambda r: r["prompt_id"])


def all_requests(stage: str, arm: str, rows: list[dict] | None = None) -> list[dict]:
    rows = rows if rows is not None else stage_prompts(stage)
    return [q for r in rows for q in ARMS.requests(stage, arm, r)]


def build() -> dict:
    s1, s2 = stage_prompts("stage1"), stage_prompts("stage2")
    p1, p2 = {str(r["page_id"]) for r in s1}, {str(r["page_id"]) for r in s2}
    counts = {"stage1": {"prompts": len(s1), "pages": len(p1)}, "stage2": {"prompts": len(s2), "pages": len(p2)}}
    assert counts == EXPECTED, counts
    assert not p1 & p2
    cf = _pages([HERE / "data" / "rl_p4r7" / "groups_confirm.jsonl"])
    other = _pages([*glob.glob(str(HERE / "data" / "rl" / "dev*.jsonl")), HERE / "data" / "rl_p3b" / "eval_inputs.jsonl"])
    assert not p2 & (cf | other | p1)
    m = {
        "protocol": "docs/rl/RL_P4R9_PROTOCOL.md (frozen, D102)",
        "operator": OP, "model": ARMS.MODEL, "decoding": ARMS.DECODING, "candidates_per_question": ARMS.K,
        "templates_sha256": ARMS.templates_sha256(),
        "train_prompts_sha256": sha(TRAIN),
        "stages": {},
        "page_overlap": {"stage1_stage2": 0, "stage2_vs_CF_dev_RLP3b": 0},
        "stage2_compound_golds": sum(ARMS.compound(r["gold_answer"]) for r in s2),
        "stage1_compound_golds": sum(ARMS.compound(r["gold_answer"]) for r in s1),
        "generated": False, "replies_read": False}
    for stage, rows in (("stage1", s1), ("stage2", s2)):
        m["stages"][stage] = {**counts[stage], "prompt_ids": [r["prompt_id"] for r in rows],
                              "page_ids": [str(r["page_id"]) for r in rows],
                              "requests_sha256": {a: ARMS.requests_sha256(all_requests(stage, a, rows))
                                                  for a in STAGE_ARMS[stage]},
                              "requests": {a: len(all_requests(stage, a, rows)) for a in STAGE_ARMS[stage]}}
    D.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=1) + "\n")
    return m


def verify() -> list[str]:
    """Problems (empty = the manifest still describes the data and the frozen arms)."""
    m = json.loads(MANIFEST.read_text())
    bad = []
    if m["train_prompts_sha256"] != sha(TRAIN):
        bad.append("train_prompts changed")
    if m["templates_sha256"] != ARMS.templates_sha256():
        bad.append("arm templates / decoding / model changed")
    for stage, s in m["stages"].items():
        rows = stage_prompts(stage)
        if [r["prompt_id"] for r in rows] != s["prompt_ids"]:
            bad.append(f"{stage} prompt ids changed")
            continue
        for a, h in s["requests_sha256"].items():
            if ARMS.requests_sha256(all_requests(stage, a, rows)) != h:
                bad.append(f"{stage} {a} requests changed")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "verify", "prompts"])
    ap.add_argument("--stage", choices=["stage1", "stage2"])
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "build":
        m = build()
        print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("prompt_ids", "page_ids")}
                          for k, v in m["stages"].items()}, indent=1))
    elif a.cmd == "verify":
        bad = verify()
        print("OK" if not bad else "\n".join(bad))
        sys.exit(1 if bad else 0)
    else:
        if verify():
            raise SystemExit("manifest check failed")
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in stage_prompts(a.stage)))


if __name__ == "__main__":
    main()
