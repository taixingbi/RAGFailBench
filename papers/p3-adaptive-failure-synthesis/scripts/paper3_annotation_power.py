"""Paper 3: sample-size and power analysis for the proposed human annotation study (D108; design only).

CPU only, offline, $0. Nothing is sampled, shown to anyone or labelled. Reads the committed RL-P4a held-out records
(stratum sizes) and the committed panel replies (frame sizes); writes ``reports/paper3/annotation_power.json``.

    python scripts/paper3_annotation_power.py
    python scripts/paper3_annotation_power.py --check

Validity task (V). Every generated candidate falls in exactly one automatic stratum:
  FI  format-invalid (does not parse; unusable by the pipeline, invalid by construction),
  DR  parses but fails a deterministic check,
  JF  passes the deterministic checks but the held-out LLM judges reject it,
  JP  passes both (automatic "valid").
The human-validity rate of a model is estimated by stratification, q_hat = sum_s w_s * p_hat_s over s in {DR, JF, JP}
(FI counts as invalid), with w_s the stratum share (operators weighted equally, N = 1, all candidates) and p_hat_s
the human-valid share among the sampled items of that stratum. Var(q_hat) = sum_s w_s^2 p_s (1 - p_s) / n_s
(independent strata; the finite-population correction is ignored, which is conservative). The human Delta validity
(GRPO - original) has variance equal to the sum of the two models' variances (independent samples).

Scenarios fix the true human-valid share of each stratum. Power is the normal-approximation probability that the
95% CI of the human Delta excludes 0, and that it excludes the automatic Delta (i.e. detects that humans disagree
with the automatic gain).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "reports" / "paper3" / "annotation_power.json"
P4A = HERE / "data" / "rl_p4a" / "heldout"
OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
Z = 1.959963984540054

# proposed sample per operator x model (model = original, or a GRPO seed drawn uniformly)
DESIGNS = {
    "full": {"DR": 30, "JF": 10, "JP": 30},
    "reduced": {"DR": 15, "JF": 5, "JP": 15},
}
# true human-valid share per stratum and model (orig, grpo)
SCENARIOS = {
    "S0_automatic_labels_correct": {"DR": (0.0, 0.0), "JF": (0.0, 0.0), "JP": (1.0, 1.0)},
    "S1_moderate_noise": {"DR": (0.15, 0.15), "JF": (0.30, 0.30), "JP": (0.90, 0.90)},
    "S2_rules_over_strict": {"DR": (0.50, 0.50), "JF": (0.30, 0.30), "JP": (0.90, 0.90)},
    "S3_judges_lenient_for_grpo": {"DR": (0.15, 0.15), "JF": (0.30, 0.30), "JP": (0.92, 0.80)},
}


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def strata() -> dict:
    """Stratum shares per model (equal operator weights), from the committed held-out records."""
    out = {}
    for name, files in (("original", ["base"]), ("grpo", ["s11", "s22", "s33"])):
        w = {s: 0.0 for s in ("FI", "DR", "JF", "JP")}
        counts = {s: 0 for s in w}
        for op in OPS:
            rows = [json.loads(line) for f in files for line in (P4A / f"{f}.jsonl").read_text().splitlines()
                    if line.strip() and json.loads(line)["operator"] == op]
            n = len(rows)
            for r in rows:
                s = ("FI" if r["format_invalid"] else "DR" if not r["det_valid"]
                     else "JP" if r["heldout_valid"] else "JF")
                w[s] += 1 / (n * len(OPS))
                counts[s] += 1
        out[name] = {"share": {k: round(v, 4) for k, v in w.items()}, "candidates": counts}
    return out


def analyse(st: dict) -> dict:
    res = {}
    for dname, d in DESIGNS.items():
        n_s = {s: d[s] * len(OPS) for s in d}                 # per model, pooled over operators
        res[dname] = {"per_operator_model": d, "items_validity_task": 2 * sum(n_s.values()), "scenarios": {}}
        for sname, sc in SCENARIOS.items():
            q, var = {}, {}
            for i, m in enumerate(("original", "grpo")):
                w = st[m]["share"]
                q[m] = sum(w[s] * sc[s][i] for s in n_s)
                var[m] = sum(w[s] ** 2 * sc[s][i] * (1 - sc[s][i]) / n_s[s] for s in n_s)
            delta = q["grpo"] - q["original"]
            auto = st["grpo"]["share"]["JP"] - st["original"]["share"]["JP"]
            se = math.sqrt(var["grpo"] + var["original"])
            pw0 = phi(delta / se - Z) + phi(-delta / se - Z) if se > 0 else 1.0
            pwa = (phi((auto - delta) / se - Z) + phi((delta - auto) / se - Z)) if se > 0 else float(delta != auto)
            res[dname]["scenarios"][sname] = {
                "human_validity": {k: round(v, 4) for k, v in q.items()},
                "human_delta_pp": round(100 * delta, 2), "automatic_delta_pp": round(100 * auto, 2),
                "se_pp": round(100 * se, 2), "ci95_halfwidth_pp": round(100 * Z * se, 2),
                "power_excludes_0": round(pw0, 3), "power_detects_departure_from_automatic": round(pwa, 3)}
    return res


def precision_halfwidths() -> dict:
    """Wilson 95% half-widths for the per-stratum agreement estimates at the planned n."""
    def wilson(p, n):
        den = 1 + Z * Z / n
        return round(Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den, 3)
    return {f"n={n}": {f"p={p}": wilson(p, n) for p in (0.5, 0.7, 0.85, 0.9, 0.95)}
            for n in (30, 60, 90, 120, 160, 180, 240)}


def kappa_halfwidth(n: int, po: float, pe: float) -> float:
    """Large-sample 95% half-width of Cohen's kappa (Fleiss, Cohen & Everitt 1969 simplified form)."""
    k = (po - pe) / (1 - pe)
    se = math.sqrt(po * (1 - po) / (n * (1 - pe) ** 2))
    return round(Z * se, 3), round(k, 3)


# ------------------------------------------------------------------ D109: validity-first designs

D109_DESIGNS = {   # per operator x model: DR / JF / JP items; E = Evaluator-reply items (secondary task)
    "A_reduced_both_D108": {"DR": 15, "JF": 5, "JP": 15, "E": 200},
    "B_reduced_validity_primary": {"DR": 25, "JF": 8, "JP": 25, "E": 120},
    "C_validity_only": {"DR": 40, "JF": 10, "JP": 40, "E": 0},
    "D_validity_only_large": {"DR": 60, "JF": 12, "JP": 60, "E": 0},
    "E_neyman_reduced_validity_primary": {"neyman_per_model": 200, "E": 120},
    "F_neyman_validity_only": {"neyman_per_model": 300, "E": 0},
    "G_neyman_validity_only_large": {"neyman_per_model": 420, "E": 0},
}
NEYMAN_PLANNING_Q = {"DR": 0.5, "JF": 0.3, "JP": 0.9}   # planning values, not estimates
NEYMAN_MIN_CELL = 5
# true human semantic-validity share per stratum (original, GRPO); identical across operators
D109_SCENARIOS = {
    "H1_semantic_gain_close_to_automated": {"DR": (0.05, 0.05), "JF": (0.20, 0.20), "JP": (0.95, 0.95)},
    "H2_rules_partly_over_strict": {"DR": (0.40, 0.40), "JF": (0.30, 0.30), "JP": (0.90, 0.90)},
    "H3_no_semantic_gain_rules_reject_valid": {"DR": (0.83, 0.83), "JF": (0.30, 0.30), "JP": (0.90, 0.90)},
    "H4_judges_more_lenient_for_grpo": {"DR": (0.15, 0.15), "JF": (0.30, 0.30), "JP": (0.92, 0.80)},
}
DEFFS = (1.0, 1.25)          # design effect for question-level clustering (1.0 = one item per question)
MIN_PER_V, MIN_PER_E, ADJ_SHARE, ADJ_MIN = 1.5, 0.6, 0.20, 1.5   # minutes per item; adjudicated share
RATES = (25, 45)             # USD per hour, assumed


def parseable_weights() -> dict:
    """Per model and operator: shares of DR / JF / JP among parseable outputs (N = 1, all candidates)."""
    out = {}
    for name, files in (("original", ["base"]), ("grpo", ["s11", "s22", "s33"])):
        rows = [json.loads(line) for f in files for line in (P4A / f"{f}.jsonl").read_text().splitlines()
                if line.strip()]
        out[name] = {}
        for op in OPS:
            r = [x for x in rows if x["operator"] == op and not x["format_invalid"]]
            c = {"DR": sum(not x["det_valid"] for x in r),
                 "JF": sum(x["det_valid"] and not x["heldout_valid"] for x in r),
                 "JP": sum(bool(x["heldout_valid"]) for x in r)}
            fv = len(r) / sum(x["operator"] == op for x in rows)
            out[name][op] = {"parseable_share": round(fv, 4), **{k: round(v / len(r), 4) for k, v in c.items()}}
    return out


def cell_counts(d: dict, W: dict, m: str) -> dict:
    """Items per (operator, stratum) for model m: fixed counts, or Neyman allocation of a per-model total with
    n proportional to w_{s|F,m,op} * sqrt(q(1-q)) at the planning values, minimum NEYMAN_MIN_CELL per cell."""
    if "neyman_per_model" not in d:
        return {(op, s): d[s] for op in OPS for s in ("DR", "JF", "JP")}
    a = {(op, s): W[m][op][s] * math.sqrt(NEYMAN_PLANNING_Q[s] * (1 - NEYMAN_PLANNING_Q[s]))
         for op in OPS for s in ("DR", "JF", "JP")}
    tot = d["neyman_per_model"]
    n = {k: max(NEYMAN_MIN_CELL, round(tot * v / sum(a.values()))) for k, v in a.items()}
    return n


def d109() -> dict:
    W = parseable_weights()
    auto = {m: sum(W[m][op]["JP"] for op in OPS) / len(OPS) for m in W}
    auto_pop = {m: sum(W[m][op]["JP"] * W[m][op]["parseable_share"] for op in OPS) / len(OPS) for m in W}
    res = {"estimands": {
        "primary": "Delta_F = theta_GRPO - theta_original, theta_m = human semantic-validity share among parseable "
                   "outputs = (1/3) sum_op sum_s w_{s|F,m,op} q_{s,m,op}, s in {DR, JF, JP}",
        "secondary_population": "the same over all outputs, format failures counted invalid",
        "rule_false_negative": "human-valid share among rule-rejected outputs (DR), per model",
        "rule_false_positive": "human-invalid share among rule-passing outputs (JF and JP, weighted), per model",
        "judge_false_positive": "1 - human-valid share in JP", "judge_false_negative": "human-valid share in JF",
        "confirmed_share": "Delta_F / automated Delta_F"},
        "parseable_weights": W,
        "automated_delta_parseable_pp": round(100 * (auto["grpo"] - auto["original"]), 2),
        "automated_delta_population_pp": round(100 * (auto_pop["grpo"] - auto_pop["original"]), 2),
        "designs": {}}
    for dn, d in D109_DESIGNS.items():
        C = {m: cell_counts(d, W, m) for m in ("original", "grpo")}
        nV = sum(sum(c.values()) for c in C.values())
        nE = d["E"]
        ann_h = 1.0 + 0.75 + (0.3 if nE else 0) + (nV * MIN_PER_V + nE * MIN_PER_E) / 60
        adj_h = 1.0 + ADJ_SHARE * (nV + nE) * ADJ_MIN / 60
        person_h = 2 * ann_h + adj_h
        row = {"design": d, "cells": {m: {f"{op}|{s}": n for (op, s), n in c.items()} for m, c in C.items()},
               "validity_items": nV, "evaluator_reply_items": nE,
               "hours_per_annotator": round(ann_h, 1), "adjudicator_hours": round(adj_h, 1),
               "person_hours": round(person_h, 1),
               "cost_usd_range": [round(person_h * RATES[0], -1), round(person_h * RATES[1], -1)],
               "scenarios": {}}
        for sn, sc in D109_SCENARIOS.items():
            out = {}
            th, var = {}, {}
            for i, m in enumerate(("original", "grpo")):
                th[m] = sum(W[m][op][s] * sc[s][i] for op in OPS for s in ("DR", "JF", "JP")) / len(OPS)
                var[m] = sum((W[m][op][s] / len(OPS)) ** 2 * sc[s][i] * (1 - sc[s][i]) / C[m][(op, s)]
                             for op in OPS for s in ("DR", "JF", "JP"))
            delta = th["grpo"] - th["original"]
            a = auto["grpo"] - auto["original"]
            for deff in DEFFS:
                se = math.sqrt(deff * (var["grpo"] + var["original"]))
                hw = Z * se
                out[f"deff={deff}"] = {
                    "ci95_halfwidth_pp": round(100 * hw, 2),
                    "power_excludes_0": round(phi(delta / se - Z) + phi(-delta / se - Z), 3),
                    "power_detects_departure_from_automated": round(phi((a - delta) / se - Z)
                                                                    + phi((delta - a) / se - Z), 3)}
            n_dr = sum(C["original"][(op, "DR")] for op in OPS)
            q_dr = sc["DR"][0]
            out.update({"human_delta_parseable_pp": round(100 * delta, 2),
                        "automated_delta_parseable_pp": round(100 * a, 2),
                        "confirmed_share": round(delta / a, 3),
                        "rule_fn_wilson_halfwidth_per_model": round(
                            Z * math.sqrt(q_dr * (1 - q_dr) / n_dr + Z * Z / (4 * n_dr * n_dr)) / (1 + Z * Z / n_dr), 3),
                        **{k: v for k, v in out.items()}})
            row["scenarios"][sn] = out
        res["designs"][dn] = row
    res["useful_precision_rule"] = ("fixed before data: the primary CI half-width (deff 1.25) should be <= 6 pp in "
                                    "every scenario, so that a human-confirmed gain of about half the automated "
                                    "parseable gain (+10.5 pp) is distinguishable from 0 or from the full automated gain")
    for dn, row in res["designs"].items():
        hw = max(s["deff=1.25"]["ci95_halfwidth_pp"] for s in row["scenarios"].values())
        row["max_halfwidth_deff125_pp"] = hw
        row["meets_useful_precision"] = hw <= 6.0
    return res


def build() -> dict:
    st = strata()
    return {"phase": "Paper 3 / D108: annotation design, power analysis only (no sampling, no labels)",
            "strata": st, "designs": analyse(st), "wilson_halfwidths": precision_halfwidths(),
            "d109_validity_first": d109(),
            "kappa_halfwidth_examples": {
                f"n={n},po={po},pe={pe}": dict(zip(("halfwidth", "kappa"), kappa_halfwidth(n, po, pe)))
                for n in (60, 120, 160) for po, pe in ((0.9, 0.5), (0.9, 0.7), (0.85, 0.6))},
            "assumptions": ["independent strata; page clustering ignored (one item per page where possible)",
                            "normal approximation for power", "FI counted as invalid by construction",
                            "scenario shares are hypothetical, chosen before any label exists"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if a.check:
        if OUT.read_text() != text:
            raise SystemExit("annotation_power.json differs from a fresh recomputation")
        print("annotation_power.json reproduces")
        return
    OUT.write_text(text)
    print(text[:3000])


if __name__ == "__main__":
    main()
