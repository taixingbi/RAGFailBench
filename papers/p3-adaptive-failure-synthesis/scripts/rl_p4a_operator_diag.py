"""Paper 3 / RL-P4a: failure-type diagnostics (reporting only; reads cached held-out rows, no API calls).

Per model and operator, over all 8 candidates: format-invalid, deterministic-valid, training-valid, held-out valid,
VE, effect given held-out validity, and agreement between the training evaluator (gemma-3-4b, `effect_selection`) and
the held-out evaluator (Llama 3.3 70B, `effect_heldout`) on held-out-valid partial / conflict passages.
Output: reports/rl_p4a/operator_diagnostics.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
D = HERE / "data" / "rl_p4a" / "heldout"
OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")


def main() -> None:
    res = {}
    for m in ("base", "p3a", "s11", "s22", "s33"):
        rows = [json.loads(x) for x in (D / f"{m}.jsonl").read_text().splitlines() if x.strip()]
        res[m] = {}
        for op in OPS:
            r = [x for x in rows if x["operator"] == op]
            n = len(r)
            hv = [x for x in r if x["heldout_valid"]]
            d = {"candidates": n,
                 "format_invalid": round(sum(x["format_invalid"] for x in r) / n, 4),
                 "det_valid": round(sum(x["det_valid"] for x in r) / n, 4),
                 "train_valid": round(sum(x["train_valid"] for x in r) / n, 4),
                 "heldout_valid": round(len(hv) / n, 4),
                 "ve": round(sum(x["ve"] for x in r) / n, 4),
                 "effect_given_valid": round(sum(x["ve"] for x in hv) / max(1, len(hv)), 4),
                 "answer_leak": round(sum(x["answer_present"] for x in r) / n, 4)}
            if op != "semantic_hard_negative":
                both = [x for x in hv if x["effect_selection"] is not None and x["effect_heldout"] is not None]
                tr = [x["effect_selection"] >= 0.5 for x in both]
                ho = [x["effect_heldout"] >= 0.5 for x in both]
                nb = len(both)
                a = sum(t == h for t, h in zip(tr, ho)) / nb
                pt, ph = sum(tr) / nb, sum(ho) / nb
                pe = pt * ph + (1 - pt) * (1 - ph)
                d["reader_agreement"] = {"n": nb, "train_reader_effect": round(pt, 4), "heldout_reader_effect": round(ph, 4),
                                         "agreement": round(a, 4), "cohens_kappa": round((a - pe) / (1 - pe), 4),
                                         "heldout_only": sum((not t) and h for t, h in zip(tr, ho)),
                                         "train_only": sum(t and not h for t, h in zip(tr, ho))}
            res[m][op] = d
    (HERE / "reports" / "rl_p4a" / "operator_diagnostics.json").write_text(json.dumps(res, indent=1))
    for m, v in res.items():
        for op, d in v.items():
            print(m, op, {k: d[k] for k in ("heldout_valid", "ve", "effect_given_valid")}, d.get("reader_agreement", ""))


if __name__ == "__main__":
    main()
