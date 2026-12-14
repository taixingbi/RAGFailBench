"""Paper 3 / RL-P4R7: exploratory analyses after the formal evaluation (CPU, $0). Not part of the protocol.

    python scripts/rl_p4r7_explore.py        # -> reports/rl_p4r7/exploratory.json

Written after the formal evaluation (scripts/rl_p4r7_eval.py, D097 protocol) had run, at the author's request
(D099). Nothing here validates matcher v4, adopts R1, or bears on the protocol's readings:

1. ``v4_targets``: the section-5 reward evaluation run as if v4 were validated on both operators, so the panel
   target is v4 (T_alt v2) and the R1-E4 arm is included. The protocol forbids this as evidence because the labels
   are AI-assisted (section 3) and, for partial, M1 failed.
2. ``sensitivity_excl_unsure``: the section-4 matcher statistics recomputed without the rows the annotation marked
   ``h_confidence = unsure``.
3. ``partial_confusions``: human fine category against v4 on the partial random stratum, to show where v4 erred.

It reuses the frozen evaluation code unchanged and runs the same integrity checks first.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import rl_p4r7_blind as S3  # noqa: E402
import rl_p4r7_eval as EV  # noqa: E402

OUT = S3.OUT / "exploratory.json"
NOTE = ("Exploratory, not pre-registered. Labels are AI-assisted (author-accepted), not independent human labels. "
        "Not validation or adoption evidence.")


def sensitivity(used: list[dict], rows: list[dict]) -> dict:
    unsure = {r["annotation_id"] for r in rows if r["h_confidence"].strip().lower() == "unsure"}
    out = {"unsure_ids": sorted(unsure)}
    for op in S3.OPS:
        sub = [r for r in used if r["operator"] == op and r["annotation_id"] not in unsure]
        unit = {s: EV.matcher_unit([r for r in sub if r["stratum"] == s]) for s in ("random", "v4_vs_v2", "v4_vs_v3")}
        rnd = unit["random"]
        unit["criteria_numbers_only"] = {
            "M1": rnd["v4"]["strict_accuracy"] is not None and rnd["v4"]["strict_accuracy"] >= EV.M1_ACC
            and rnd["v4"]["wilson"][0] >= EV.M1_LOWER,
            "M2": bool(rnd["n"]) and all(rnd[f"v4_minus_{b}"]["ci"][0] > EV.M2_MARGIN for b in ("v2", "v3")),
            "note": "M-criteria on the numbers alone; labels are not human, so not validated either way"}
        unit["excluded"] = sum(1 for r in used if r["operator"] == op and r["annotation_id"] in unsure)
        out[op] = unit
    return out


def confusions(used: list[dict]) -> dict:
    rnd = [r for r in used if r["operator"] == "partial_evidence" and r["stratum"] == "random"]
    c = Counter((r["human_fine"], r["v4"]) for r in rnd if r["human_strict"] != r["v4_strict"])
    return {"strict_errors": sum(c.values()), "human_vs_v4": {f"{h} -> {p}": n for (h, p), n in sorted(c.items())},
            "ids": sorted(r["annotation_id"] for r in rnd if r["human_strict"] != r["v4_strict"])}


def main() -> None:
    rows, key = EV.load()
    if any(not r["h_category"].strip() for r in rows):
        raise SystemExit("sheet incomplete")
    EV.check_frozen(rows, key)
    used, _ = EV.joined(rows, key)
    res = {"note": NOTE,
           "v4_targets": EV.reward_eval({op: True for op in S3.OPS}),
           "sensitivity_excl_unsure": sensitivity(used, rows),
           "partial_confusions": confusions(used)}
    res["v4_targets"]["grpo_pilot_proposable_note"] = "computed by the frozen code; exploratory, not a protocol reading"
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    for op in S3.OPS:
        for arm, x in res["v4_targets"][op]["arms"].items():
            print(op, arm, "rank", x["ranking"]["T_main"]["d_concordance"], x["ranking"]["T_main"]["d_concordance_ci"],
                  "alt", x["ranking"]["T_alt"]["d_concordance"],
                  "bon", x["best_of_n"]["T_main"]["d_best_of_n"], x["best_of_n"]["T_main"]["d_best_of_n_ci"],
                  x["readings"])
        s = res["sensitivity_excl_unsure"][op]
        print(op, "excl unsure: dropped", s["excluded"], "random n", s["random"]["n"],
              {m: s["random"][m]["strict_accuracy"] for m in ("v2", "v3", "v4")},
              "v4-v2", s["random"].get("v4_minus_v2", {}).get("ci"), s["criteria_numbers_only"])
    print("partial errors", res["partial_confusions"])


if __name__ == "__main__":
    main()
