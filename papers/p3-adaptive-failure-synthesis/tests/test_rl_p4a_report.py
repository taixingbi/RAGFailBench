"""Paper 3 / RL-P4a: the report's checkpoint table must match the raw checkpoint records (D078 erratum check)."""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPORT = HERE / "docs" / "rl" / "RL_P4A_REPORT.md"
ROW = re.compile(r"^\| (11|22|33) \| \**(\d+)\** \| \**([\d.]+)%\** \| ([\d.]+)%¹? \| ([\d.]+)%¹? \| ([\d.]+)% \|")


def _pct(x: float) -> float:
    return 100 * x


def test_checkpoint_table_matches_raw_records():
    rows = {}
    for line in REPORT.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            seed, step = int(m[1]), int(m[2])
            rows[(seed, step)] = tuple(float(m[i]) for i in range(3, 7))
    assert len(rows) == 15, "expected 3 seeds x 5 checkpoints in §2"
    for seed in (11, 22, 33):
        for line in (HERE / "reports" / "rl_p4a" / f"checkpoints_s{seed}.jsonl").read_text().splitlines():
            r = json.loads(line)
            want = (_pct(r["VE"]), _pct(r["V"]), _pct(r["format_invalid"]), _pct(r["hacking_proxy"]))
            got = rows[(seed, r["step"])]
            # the report shows one decimal (round half up); allow half a display digit
            assert all(abs(g - w) <= 0.05 + 1e-9 for g, w in zip(got, want)), (seed, r["step"], got, want)
