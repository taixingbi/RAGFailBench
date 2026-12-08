"""Paper 3 per-phase ledgers (D079): the original ledger is frozen; merges never double-count."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

from ragfailbench.budget import PhaseLedgers  # noqa: E402

import ledger as L  # noqa: E402

FROZEN_SHA256 = "ddff47a71ee09a42f7b17a1c6af87aad0b907cadcdcf211f97e5766e8d36baaa"
FROZEN_LINES = 145421


def test_original_ledger_is_frozen():
    p = HERE / "data" / "cost_ledger.jsonl"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == FROZEN_SHA256, "append new spend to data/ledger/<phase>.jsonl"
    assert sum(1 for _ in p.open()) == FROZEN_LINES


def test_phase_ledgers_stay_below_github_limit():
    for p in (HERE / "data" / "ledger").glob("*"):
        assert p.stat().st_size < 80 * 1024 * 1024, p


def _ledgers(tmp_path):
    (tmp_path / "cost_ledger.jsonl").write_text(json.dumps({"phase": "A", "usd": 1.0, "ts": 1}) + "\n")
    return PhaseLedgers(tmp_path)


def test_merge_skips_duplicates_gpu_ticks_and_other_phases(tmp_path):
    lg = _ledgers(tmp_path)
    run = tmp_path / "run.jsonl"
    rows = [{"phase": "B", "usd": 0.5, "ts": 2}, {"phase": "B", "kind": "gpu_time", "usd": 9.0, "ts": 3},
            {"phase": "A", "usd": 1.0, "ts": 1}, {"phase": "C", "usd": 7.0, "ts": 4}]
    run.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert L.merge(run, "B", lg) == {"added": 1, "skipped_duplicate": 0, "skipped_kind": 1, "other_phase": 2}
    assert L.merge(run, "B", lg)["added"] == 0                     # second merge adds nothing
    t = L.totals(lg)
    assert t["B"]["usd"] == 0.5 and t["_total_usd"] == 1.5


def test_close_compresses_without_changing_totals(tmp_path):
    lg = _ledgers(tmp_path)
    run = tmp_path / "run.jsonl"
    run.write_text(json.dumps({"phase": "B", "usd": 0.25, "ts": 5}) + "\n")
    L.merge(run, "B", lg)
    before = L.totals(lg)
    gz = L.close("B", lg)
    assert gz.name == "B.jsonl.gz" and not lg.write_path("B").exists()
    after = L.totals(lg)
    assert {k: v for k, v in after.items() if k != "_files"} == {k: v for k, v in before.items() if k != "_files"}
