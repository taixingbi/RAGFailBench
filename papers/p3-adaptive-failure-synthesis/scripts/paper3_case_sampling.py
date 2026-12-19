"""Paper 3, Appendix G: outcome-independent sampling of representative cases (D111 plan; not yet run for real).

The rule is fixed before any candidate text is read (docs/PAPER3_REPRESENTATIVE_CASE_SAMPLING_PLAN.md):

* Frame: every held-out candidate of the RL-P4a replication set (585 prompts x 8 candidates) for the original model
  (data/rl_p4a/heldout/base.jsonl) and for GRPO (s11, s22, s33). Candidates whose held-out verdict was unavailable
  are excluded.
* Strata: operator (3) x model (original, GRPO) x automated stage (DR rule-rejected, JF judge-rejected,
  JP judge-accepted) = 18 cells. Format-invalid outputs are reported as counts only. Strata never use effectiveness.
* Within a cell: one candidate, drawn uniformly at random. For GRPO, the three seeds are pooled, so each seed is drawn
  in proportion to its share of the cell.
* Order: cells are visited in a fixed order and each cell gets its own sub-stream, so a cell's draw does not depend
  on the other cells.
* Replacement: a draw is replaced only if it contains personal data about a private individual or offensive content.
  The next draw in the same permutation is taken, and the replacement and its reason are logged.

Modes:
    python scripts/paper3_case_sampling.py --counts            # cell sizes only; prints no text (safe before approval)
    python scripts/paper3_case_sampling.py --seed N --approved # draws and writes reports/paper3/appendix_g_cases.jsonl
CPU only, offline, $0. Does not read RL-P4R9 data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FILES = {"original": ["data/rl_p4a/heldout/base.jsonl"],
         "grpo": ["data/rl_p4a/heldout/s11.jsonl", "data/rl_p4a/heldout/s22.jsonl", "data/rl_p4a/heldout/s33.jsonl"]}
OPERATORS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
STAGES = ("DR", "JF", "JP")
OUT = HERE / "reports" / "paper3" / "appendix_g_cases.jsonl"
# Fields copied to the output. The automated verdicts are shown with the case, as the plan says.
SHOW = ("prompt_id", "page", "operator", "model", "index", "format_invalid", "det_valid", "heldout_valid",
        "effect_heldout", "ve", "ve_strict", "passage_out")


def stage(r: dict) -> str | None:
    if r.get("heldout_unavailable"):
        return None
    if r["format_invalid"]:
        return "FI"
    if not r["det_valid"]:
        return "DR"
    return "JP" if r["heldout_valid"] else "JF"


def frame() -> dict[tuple[str, str, str], list[dict]]:
    cells: dict[tuple[str, str, str], list[dict]] = {}
    for model, paths in FILES.items():
        for p in paths:
            for line in (HERE / p).read_text().splitlines():
                r = json.loads(line)
                s = stage(r)
                if s is None:
                    continue
                r["_source"] = p
                cells.setdefault((r["operator"], model, s), []).append(r)
    for v in cells.values():                       # deterministic order independent of file reading
        v.sort(key=lambda r: (r["_source"], r["prompt_id"], r["index"]))
    return cells


def substream(seed: int, cell: tuple[str, str, str]) -> random.Random:
    h = hashlib.sha256(f"{seed}|{'|'.join(cell)}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--approved", action="store_true", help="the author approved the seed and the plan")
    a = ap.parse_args()
    cells = frame()
    if a.counts or a.seed is None:
        c = {"|".join(k): len(v) for k, v in sorted(cells.items())}
        print(json.dumps({"cells": c, "format_invalid_counts": {k: n for k, n in c.items() if k.endswith("|FI")},
                          "empty_drawn_cells": [f"{o}|{m}|{s}" for o in OPERATORS for m in FILES for s in STAGES
                                                if not cells.get((o, m, s))]}, indent=1))
        return
    if not a.approved:
        sys.exit("refusing to draw: pass --approved only after the author has approved the seed and the plan")
    rows = []
    for o in OPERATORS:
        for m in FILES:
            for s in STAGES:
                pool = cells.get((o, m, s), [])
                if not pool:
                    rows.append({"cell": f"{o}|{m}|{s}", "empty": True})
                    continue
                order = list(range(len(pool)))
                substream(a.seed, (o, m, s)).shuffle(order)
                r = pool[order[0]]
                rows.append({"cell": f"{o}|{m}|{s}", "rank_in_permutation": 0, "source": r["_source"],
                             **{k: r.get(k) for k in SHOW}})
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    print(f"wrote {OUT.relative_to(HERE)}: {sum(not r.get('empty') for r in rows)} cases; "
          f"{Counter(r.get('empty', False) for r in rows)[True]} empty cells")


if __name__ == "__main__":
    main()
