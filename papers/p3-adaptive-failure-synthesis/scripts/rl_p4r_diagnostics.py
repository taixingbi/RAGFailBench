"""RL-P4R descriptive diagnostics (post hoc, CPU only, cached replies; not used for selection or the gate).

Written after G-P4R-1 failed on O1 (D082). Reports why the two reference evaluators disagree:
  - primary κ(Kimi, MiniMax) with a page-cluster bootstrap CI (same definition as the gate);
  - S1: items where either reference reply was truncated treated as missing (D081);
  - S2: conflict effect counted only when the reply names the alternate *alone* (class "alternate"), not "both";
  - S3: conflict κ per passage order (gold first / alternate first) instead of counterbalanced.
Writes reports/rl_p4r/diagnostics.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

from rl_p4r_analysis import D, R, REF, _r, ci, cluster_boot, item_view, jl, kappa, load_replies  # noqa: E402

OPS = ("partial_evidence", "conflict_evidence")


def ref_pairs(view: dict, op: str, variant: str) -> list[tuple[str, bool, bool]]:
    """(page_id, Kimi positive, MiniMax positive) per item under one label variant."""
    out = []
    for v in view.values():
        it = v["item"]
        if it["operator"] != op:
            continue
        xs = [v.get(n) for n in REF]
        if any(x is None for x in xs):
            continue
        if variant == "s1_truncated_missing" and any(x["truncated"] for x in xs):
            continue
        if op == "partial_evidence":
            if variant in ("s2_alternate_only", "s3_gold_first", "s3_alt_first"):
                continue
            vals = [x["m3_strict"] >= 0.5 for x in xs]
        elif variant == "s2_alternate_only":
            vals = [sum(x["cls"][o] == "alternate" for o in (False, True)) / 2 >= 0.5 for x in xs]
        elif variant == "s3_gold_first":
            vals = [x["gold_first"] >= 0.5 for x in xs]
        elif variant == "s3_alt_first":
            vals = [x["alt_first"] >= 0.5 for x in xs]
        else:
            vals = [x["cb"] >= 0.5 for x in xs]
        out.append((it["page_id"], vals[0], vals[1]))
    return out


def kappa_ci(pairs: list[tuple[str, bool, bool]]) -> dict:
    if not pairs:
        return {"n": 0, "kappa": None, "ci": None}
    by_page: dict[str, list[tuple[bool, bool]]] = {}
    for p, a, b in pairs:
        by_page.setdefault(p, []).append((a, b))

    def stat(sample):
        xs = [ab for p in sample for ab in by_page[p]]
        return kappa([a for a, _ in xs], [b for _, b in xs])

    boots = [k for k in cluster_boot(sorted(by_page), stat) if k is not None]
    return {"n": len(pairs), "pages": len(by_page), "kappa": _r(kappa([a for _, a, _ in pairs], [b for _, _, b in pairs])),
            "ci": ci(boots), "pos_kimi": _r(sum(a for _, a, _ in pairs) / len(pairs)),
            "pos_minimax": _r(sum(b for _, _, b in pairs) / len(pairs))}


def main() -> None:
    replies = load_replies()
    out = {"note": "post hoc, descriptive only (D083); not used for selection or G-P4R-1"}
    for st_name in ("calib", "valid"):
        view = item_view(jl(D / f"items_{st_name}.jsonl"), replies)
        out[st_name] = {op: {var: kappa_ci(ref_pairs(view, op, var))
                             for var in ("primary", "s1_truncated_missing", "s2_alternate_only", "s3_gold_first", "s3_alt_first")
                             if ref_pairs(view, op, var)}
                        for op in OPS}
    (R / "diagnostics.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
