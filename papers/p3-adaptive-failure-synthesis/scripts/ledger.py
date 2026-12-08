"""Paper 3 cost ledgers (D079): frozen `data/cost_ledger.jsonl` + one file per phase in `data/ledger/`.

    python scripts/ledger.py totals                       # USD, calls and GPU minutes per phase, all ledgers
    python scripts/ledger.py merge RUN_LEDGER --phase P   # append a run's entries to data/ledger/P.jsonl
    python scripts/ledger.py close --phase P              # gzip data/ledger/P.jsonl once the phase is over

`merge` skips in-run `gpu_time` ticks (billed GPU time is recorded once, as `gpu_billed`, from the
instance's launch / termination times) and every entry already present in any ledger, so merging
the same run twice, or a file reached through a symlink, never double-counts.
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent.parent / "src"))

from ragfailbench.budget import PhaseLedgers, iter_ledger_entries  # noqa: E402

LEDGERS = PhaseLedgers(HERE / "data")


def _key(e: dict) -> str:
    return json.dumps(e, sort_keys=True, ensure_ascii=False)


def totals(ledgers: PhaseLedgers = LEDGERS) -> dict:
    out: dict = defaultdict(lambda: {"usd": 0.0, "entries": 0, "bedrock_calls": 0, "gpu_billed_min": 0.0})
    for e in ledgers.entries():
        d = out[e.get("phase", "?")]
        d["usd"] += float(e.get("usd") or 0.0)
        d["entries"] += 1
        if e.get("model_id"):
            d["bedrock_calls"] += 1
        if e.get("kind") == "gpu_billed":
            d["gpu_billed_min"] += float(e.get("minutes") or 0.0)
    res = {k: {kk: round(vv, 6) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in sorted(out.items())}
    res["_total_usd"] = round(sum(v["usd"] for v in out.values()), 6)
    res["_files"] = [str(p.relative_to(ledgers.data_dir)) for p in ledgers.read_paths()]
    return res


def merge(src: Path, phase: str, ledgers: PhaseLedgers = LEDGERS, skip_kinds=("gpu_time",)) -> dict:
    seen = {_key(e) for e in ledgers.entries()}
    dst = ledgers.write_path(phase)
    if dst.with_suffix(".jsonl.gz").exists():
        raise SystemExit(f"phase {phase} is closed ({dst.name}.gz)")
    if dst.exists() and src.resolve() == dst.resolve():
        raise SystemExit("source is the phase ledger itself")
    added = skipped_dup = skipped_kind = wrong_phase = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("a", encoding="utf-8") as f:
        for e in iter_ledger_entries([src]):
            if e.get("kind") in skip_kinds:
                skipped_kind += 1
                continue
            if e.get("phase") != phase:
                wrong_phase += 1
                continue
            k = _key(e)
            if k in seen:
                skipped_dup += 1
                continue
            seen.add(k)
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
            added += 1
    return {"added": added, "skipped_duplicate": skipped_dup, "skipped_kind": skipped_kind, "other_phase": wrong_phase}


def close(phase: str, ledgers: PhaseLedgers = LEDGERS) -> Path:
    src = ledgers.write_path(phase)
    dst = src.with_suffix(".jsonl.gz")
    with src.open("rb") as fi, gzip.open(dst, "wb") as fo:
        shutil.copyfileobj(fi, fo)
    assert [*iter_ledger_entries([dst])] == [*iter_ledger_entries([src])]
    src.unlink()
    return dst


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("totals")
    m = sub.add_parser("merge")
    m.add_argument("src", type=Path)
    m.add_argument("--phase", required=True)
    c = sub.add_parser("close")
    c.add_argument("--phase", required=True)
    a = ap.parse_args()
    if a.cmd == "totals":
        print(json.dumps(totals(), indent=1))
    elif a.cmd == "merge":
        print(json.dumps(merge(a.src, a.phase)))
    else:
        print(close(a.phase))


if __name__ == "__main__":
    main()
