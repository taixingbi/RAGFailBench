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


def build() -> dict:
    st = strata()
    return {"phase": "Paper 3 / D108: annotation design, power analysis only (no sampling, no labels)",
            "strata": st, "designs": analyse(st), "wilson_halfwidths": precision_halfwidths(),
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
