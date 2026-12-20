"""Paper 3 / D112: CPU-only scientific re-analysis after the D111 review (post hoc; $0; no inference).

Reads committed artifacts only, plus the S3-copied RL-P4a training rollouts (sha256 checked against the committed
manifest). Writes ``reports/paper3/reanalysis_d112.json``. ``decomposition.json`` (D107/D108) is not modified.

    python scripts/paper3_reanalysis.py            # full run (B = 10,000)
    python scripts/paper3_reanalysis.py --check    # recompute and compare with the committed JSON

Nothing here changes a pre-registered result. The registered primary endpoint (G-P4a) is the valid-and-effective
(VE) yield difference GRPO@4 - original@8; it is recomputed below only to check that the new code reproduces it.

Part 1. Within-operator decomposition of the VE difference (D112 primary *explanatory* analysis; post hoc).
----------------------------------------------------------------------------------------------------------------
Notation, for generator m (original b, GRPO seed a_s, s = 1..3), operator o and selection budget N:
  V_o^m = held-out validity rate, E_o^m = VE_o^m / V_o^m (effect rate among valid picks), VE_o^m = V_o^m E_o^m.
  All rates are prompt-weighted means of per-prompt pick means (registered estimator ``rl_p3b_analysis.arm_picks``).
Operator weights w_o: fixed, w_o = 1/3. Justification: by design every operator has the same 195 questions
(585 = 195 x 3 prompts), so the registered pooled (prompt-weighted) VE difference equals sum_o w_o dVE_o exactly
at the point estimate; equal weights make the aggregate a statement about "an operator drawn uniformly from the
three", not about whichever operator happens to produce more valid outputs.
Within-operator symmetric (Shapley) split, per seed s, exact:
  dVE_o = dV_o (E_o^a + E_o^b)/2  +  dE_o (V_o^a + V_o^b)/2          [validity part + effectiveness part]
Aggregate:  VAL = mean_s sum_o w_o dV_o Ebar_o ;  EFF = mean_s sum_o w_o dE_o Vbar_o ;  VAL + EFF = sum_o w_o dVE_o.
Pooled split (D107, kept as the secondary estimand): dVE = dV Ebar + dE_pool Vbar with E_pool = sum_o pi_o E_o and
pi_o = n_o V_o / sum_o' n_o' V_o' (share of valid picks that belong to operator o). The pooled effect change splits
exactly (symmetric Kitagawa decomposition) into
  dE_pool = sum_o pibar_o dE_o  [within-operator change]  +  sum_o dpi_o Ebar_o  [composition change],
so a negative pooled dE with positive dE_o in every operator (a Simpson-type reversal) is the composition term.
Uncertainty: the registered paired cluster bootstrap (B = 10,000, numpy seed 2026; pages resampled, all prompts of a
page move together for both models; for the hierarchical interval the three GRPO seeds are resampled as well). The
draws are generated exactly as in ``paper3_decomposition.decompose`` so the pooled VE interval reproduces the
registered one (checked). Sensitivities: question clusters (195 distinct questions, each nested in one page;
checked); pages only (no seed resampling); a three-seed t interval (df = 2).
Weight sensitivity: equal (primary); validity-share weights (original or GRPO); leave-one-operator-out.

Part 2. Validity-stage decomposition by sampling budget (D108 definition; post hoc).
----------------------------------------------------------------------------------------------------------------
V = F x D|F x J|D (parses; deterministic rules given parse; both held-out judges given rules) with the exact
3-factor Shapley split (``paper3_decomposition.validity_stages``), recomputed separately for the matched
single-sample comparison (GRPO@1 vs original@1), the registered comparison (GRPO@4 vs original@8) and the
same-budget comparisons, each overall, per operator, per seed and per seed x operator, plus the equal-weight
within-operator aggregate. Stage rates by budget explain why the split depends on N: best-of-N picks the highest
training reward among training-valid candidates, and training validity includes the same parser and rules.

Part 3. GRPO normalized-advantage analysis (training rollouts; post hoc).
----------------------------------------------------------------------------------------------------------------
Implementation inspected (TRL 1.19.0 wheel, sha256 2c6c8d8c...; ``GRPOTrainer._generate_and_score_completions``,
multi_objective_aggregation = "sum_then_normalize", one reward function): for a group of G = 8 completions,
  A_i = (r_i - mean_g r) / (std_g r + 1e-4),  std with Bessel's correction (``trl.trainer.utils.nanstd``);
non-finite advantages are set to 0; a zero-std group therefore contributes A = 0 for every completion. With
num_iterations = 1 and steps_per_generation = gradient_accumulation_steps = 4 the update is on-policy (ratio 1 at
the first and only pass, so PPO clipping does not bind), loss_type = "dapo" averages the per-token loss over all
unmasked completion tokens of the batch, and mask_truncated_completions removes completions without an EOS token
from the loss (their reward still enters the group mean and std). The KL term (beta = 0.02) does not depend on A.
Reward decomposition (``ragfailbench.rl.rewards``): r = tier + sum_k 0.8 w_k c_k - pen, with tier = 0.2 (valid),
-0.5 (invalid), -1.0 (format-invalid); c_k (effect, type_correctness, preservation, diversity, quality) and pen
only for valid completions; pen is reconstructed as tier + sum_k 0.8 w_k c_k - r (checked to lie on its grid).
Because the group mean and std are shared within a group, the advantage splits exactly into term advantages
  A_i = sum_j A_ij,  A_ij = (z_ij - mean_g z_j) / (std_g r + 1e-4),  j in {tier, effect, type, preservation,
  diversity, quality, penalty}.
Attribution of advantage "energy" sum_i A_i^2 (the quantity that scales the policy-gradient magnitude for a given
score-function norm) to term j: C_j = sum_i A_i A_ij (sums to sum_i A_i^2 exactly; covariances between terms are
split symmetrically; C_j can be negative). Under group normalization each non-degenerate group has
sum_i A_i^2 = 7 s^2/(s + 1e-4)^2 ~= 7 whatever its raw variance, so the pooled normalized share is close to the
mean of per-group shares; the raw pooled share of D107 instead weights groups by their raw reward variance.
Component removal: r^(-j) = r - z_j, renormalized; Kendall tau-b between A and A^(-j), top-1 change, sign flips,
relative change ||A - A^(-j)||^2 / ||A||^2. Steps: the rollout file is ordered by time and holds 4 groups per
optimizer step (checked from the time gaps), so step = group index // 4 + 1.
NOT reconstructable from saved artifacts: token counts, per-token log-probabilities and score-function vectors,
truncation flags, the vLLM/trainer log-prob mismatch, and therefore actual gradient contributions. A character-
length-weighted sensitivity (length as a token-count proxy; parse failures without a closing brace as a truncation
proxy, masked) is reported, labeled as a proxy.

Part 4. Construct-validity quantities computable from stored labels (SHN lenient vs strict effect).
Part 5. Figure A3 provenance: the A0 median target count, computed from the committed RL-P4R9 per-question file.
Part 6. Training-proxy effect among training-valid replication candidates (did the reward's own effect term rise?)
        and the truncation share of format failures (finish_reason in the committed scored files).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import paper3_decomposition as D  # noqa: E402
import rl_p3b_analysis as P3B  # noqa: E402

OUT = HERE / "reports" / "paper3" / "reanalysis_d112.json"
OPS, SEEDS, NS = D.OPS, D.SEEDS, D.NS
B_DEFAULT, RNG_SEED = 10000, 2026
W = {"effect": 0.35, "type_correctness": 0.25, "preservation": 0.15, "diversity": 0.15, "quality": 0.10}
TIER = {"valid": 0.2, "invalid": -0.5, "format_invalid": -1.0}
TERMS = ("tier", "effect", "type_correctness", "preservation", "diversity", "quality", "penalty")
EPS = 1e-4
TRL_WHEEL_SHA256 = "2c6c8d8c5a046a0026a8db7448f2542130bbaf5fe3d08977d082ba0c7eb318ae"
STEP_BINS = ((1, 50), (51, 100), (101, 150), (151, 200))
NEAR_ZERO = (0.001, 0.01, 0.05)
r4, pp = D.r4, D.pp


def ci(x: np.ndarray, scale: float = 100.0) -> list[float]:
    d = np.sort(x[np.isfinite(x)])
    return [round(scale * float(d[int(.025 * len(d))]), 2 if scale == 100 else 4),
            round(scale * float(d[int(.975 * len(d)) - 1]), 2 if scale == 100 else 4)]


def est(point: float, boot: np.ndarray) -> dict:
    b = boot[np.isfinite(boot)]
    return {"est": pp(point), "ci95": ci(boot), "p_boot_le0": r4((b <= 0).mean())}


# ================================================================== Part 1: within-operator decomposition

def op_arrays(picks: dict, clusters: dict, keys: list[str]):
    """Per operator and cluster: prompt count n and sums of per-prompt means of V and VE."""
    ix = {k: i for i, k in enumerate(keys)}
    n = {o: np.zeros(len(keys)) for o in OPS}
    v = {o: np.zeros(len(keys)) for o in OPS}
    ve = {o: np.zeros(len(keys)) for o in OPS}
    for pid, cs in picks.items():
        if pid not in clusters:
            continue
        o, j = cs[0]["operator"], ix[clusters[pid]]
        n[o][j] += 1
        v[o][j] += math.fsum(float(bool(c["heldout_valid"])) for c in cs) / len(cs)
        ve[o][j] += math.fsum(float(bool(c["ve"])) for c in cs) / len(cs)
    return n, v, ve


def draws(n_keys: int, S: int, B: int, resample_seeds: bool):
    """Exactly the draw order of paper3_decomposition.decompose (pages first, then seeds; numpy seed 2026)."""
    rng = np.random.default_rng(RNG_SEED)
    pi = rng.integers(0, n_keys, size=(B, n_keys))
    si = rng.integers(0, S, size=(B, S)) if (resample_seeds and S > 1) else np.tile(np.arange(S), (B, 1))
    return pi, si


def _rates(n, v, ve, idx=None):
    """Per-operator (and pooled) V, E, VE; idx = bootstrap page indices (B, K) or None."""
    g = (lambda a: a.sum()) if idx is None else (lambda a: a[idx].sum(1))
    out = {}
    for o in OPS:
        N_, V_, VE_ = g(n[o]), g(v[o]), g(ve[o])
        with np.errstate(divide="ignore", invalid="ignore"):
            out[o] = {"n": N_, "V": V_ / N_, "E": VE_ / V_, "VE": VE_ / N_, "nV": V_}
    N_, V_, VE_ = (sum(g(x[o]) for o in OPS) for x in (n, v, ve))
    with np.errstate(divide="ignore", invalid="ignore"):
        out["pooled"] = {"n": N_, "V": V_ / N_, "E": VE_ / V_, "VE": VE_ / N_, "nV": V_}
    return out


def _split(a: dict, b: dict, w: dict) -> dict:
    """Within-operator, pooled and composition splits of one arm vs the original model (one seed / replicate)."""
    r = {}
    for o in OPS:
        dV, dE = a[o]["V"] - b[o]["V"], a[o]["E"] - b[o]["E"]
        r[f"{o}|dVE"] = a[o]["VE"] - b[o]["VE"]
        r[f"{o}|dV"], r[f"{o}|dE"] = dV, dE
        r[f"{o}|val"] = dV * (a[o]["E"] + b[o]["E"]) / 2
        r[f"{o}|eff"] = dE * (a[o]["V"] + b[o]["V"]) / 2
    r["strat|val"] = sum(w[o] * r[f"{o}|val"] for o in OPS)
    r["strat|eff"] = sum(w[o] * r[f"{o}|eff"] for o in OPS)
    r["strat|dVE"] = sum(w[o] * r[f"{o}|dVE"] for o in OPS)
    r["strat|dE"] = sum(w[o] * r[f"{o}|dE"] for o in OPS)
    pa, pb = a["pooled"], b["pooled"]
    r["pool|dVE"], r["pool|dV"], r["pool|dE"] = pa["VE"] - pb["VE"], pa["V"] - pb["V"], pa["E"] - pb["E"]
    r["pool|val"] = (pa["V"] - pb["V"]) * (pa["E"] + pb["E"]) / 2
    r["pool|eff"] = (pa["E"] - pb["E"]) * (pa["V"] + pb["V"]) / 2
    within = comp = 0.0
    for o in OPS:
        pia, pib = a[o]["nV"] / pa["nV"], b[o]["nV"] / pb["nV"]
        r[f"{o}|pi_arm"], r[f"{o}|pi_base"] = pia, pib
        within = within + (pia + pib) / 2 * (a[o]["E"] - b[o]["E"])
        comp = comp + (pia - pib) * (a[o]["E"] + b[o]["E"]) / 2
    r["pool|dE_within"], r["pool|dE_composition"] = within, comp
    # the pooled effect part attributable to composition (scaled as the pooled effect part)
    r["pool|eff_composition"] = comp * (pa["V"] + pb["V"]) / 2
    r["pool|eff_within"] = within * (pa["V"] + pb["V"]) / 2
    return r


def within_decomposition(arms: list[dict], base: dict, clusters: dict, w: dict, B: int,
                         resample_seeds: bool = True, keep_boot: bool = False) -> dict:
    common = set(base).intersection(*[set(a) for a in arms])
    keys = sorted({clusters[k] for k in common})
    nb, vb, veb = op_arrays({k: base[k] for k in common}, clusters, keys)
    A = [op_arrays({k: a[k] for k in common}, clusters, keys) for a in arms]
    S = len(arms)
    pi, si = draws(len(keys), S, B, resample_seeds)
    b0, a0 = _rates(nb, vb, veb), [_rates(*x) for x in A]
    bb, ab = _rates(nb, vb, veb, pi), [_rates(*x, idx=pi) for x in A]
    pt_seed = [_split(a, b0, w) for a in a0]
    bt_seed = [_split(a, bb, w) for a in ab]
    names = list(pt_seed[0])
    point = {k: float(np.mean([p[k] for p in pt_seed])) for k in names}
    boot = {k: np.take_along_axis(np.stack([b[k] for b in bt_seed], axis=1), si, axis=1).mean(1) for k in names}
    rates = {"base": {o: {m: r4(b0[o][m]) for m in ("V", "E", "VE")} for o in (*OPS, "pooled")},
             "grpo_seed_mean": {o: {m: r4(np.mean([a[o][m] for a in a0])) for m in ("V", "E", "VE")}
                                for o in (*OPS, "pooled")},
             "grpo_per_seed": [{o: {m: r4(a[o][m]) for m in ("V", "E", "VE")} for o in (*OPS, "pooled")}
                               for a in a0]}
    out = {"clusters": len(keys), "prompts": int(sum(nb[o].sum() for o in OPS)),
           "prompts_per_operator": {o: int(nb[o].sum()) for o in OPS}, "seeds": S, "weights": w, "rates": rates}
    out["per_operator"] = {o: {"delta_ve_pp": est(point[f"{o}|dVE"], boot[f"{o}|dVE"]),
                               "delta_validity_pp": est(point[f"{o}|dV"], boot[f"{o}|dV"]),
                               "delta_effect_given_valid_pp": est(point[f"{o}|dE"], boot[f"{o}|dE"]),
                               "validity_part_pp": est(point[f"{o}|val"], boot[f"{o}|val"]),
                               "effectiveness_part_pp": est(point[f"{o}|eff"], boot[f"{o}|eff"]),
                               "valid_share_pi": {"base": r4(point[f"{o}|pi_base"]),
                                                  "grpo": r4(point[f"{o}|pi_arm"])}} for o in OPS}
    out["within_operator"] = {"delta_ve_pp": est(point["strat|dVE"], boot["strat|dVE"]),
                              "validity_part_pp": est(point["strat|val"], boot["strat|val"]),
                              "effectiveness_part_pp": est(point["strat|eff"], boot["strat|eff"]),
                              "mean_delta_effect_given_valid_pp": est(point["strat|dE"], boot["strat|dE"])}
    with np.errstate(divide="ignore", invalid="ignore"):
        sh = boot["strat|val"] / boot["strat|dVE"]
    ok = np.isfinite(sh) & (boot["strat|dVE"] > 0)
    out["within_operator"]["validity_share"] = {
        "est": r4(point["strat|val"] / point["strat|dVE"]) if point["strat|dVE"] > 0 else None,
        "ci95": ci(sh[ok], 1.0) if ok.any() else None,
        "note": "descriptive; CI over resamples with a positive VE difference; reported for completeness only"}
    out["pooled"] = {"delta_ve_pp": est(point["pool|dVE"], boot["pool|dVE"]),
                     "delta_validity_pp": est(point["pool|dV"], boot["pool|dV"]),
                     "delta_effect_given_valid_pp": est(point["pool|dE"], boot["pool|dE"]),
                     "validity_part_pp": est(point["pool|val"], boot["pool|val"]),
                     "effectiveness_part_pp": est(point["pool|eff"], boot["pool|eff"])}
    out["composition"] = {
        "pooled_delta_effect_within_pp": est(point["pool|dE_within"], boot["pool|dE_within"]),
        "pooled_delta_effect_composition_pp": est(point["pool|dE_composition"], boot["pool|dE_composition"]),
        "pooled_effect_part_within_pp": est(point["pool|eff_within"], boot["pool|eff_within"]),
        "pooled_effect_part_composition_pp": est(point["pool|eff_composition"], boot["pool|eff_composition"]),
        "note": "dE_pool = within + composition exactly; composition = sum_o dpi_o Ebar_o, pi_o = operator share of "
                "valid picks"}
    errs = [abs(p["strat|val"] + p["strat|eff"] - p["strat|dVE"]) for p in pt_seed]
    errs += [abs(p[f"{o}|val"] + p[f"{o}|eff"] - p[f"{o}|dVE"]) for p in pt_seed for o in OPS]
    errs += [abs(p["pool|val"] + p["pool|eff"] - p["pool|dVE"]) for p in pt_seed]
    errs += [abs(p["pool|dE_within"] + p["pool|dE_composition"] - p["pool|dE"]) for p in pt_seed]
    errs.append(abs(point["strat|dVE"] - point["pool|dVE"]) if all(
        int(nb[o].sum()) == int(nb[OPS[0]].sum()) for o in OPS) else 0.0)
    out["identity_check_max_abs_error"] = float(max(errs))
    bt_err = np.nanmax(np.abs(boot["strat|val"] + boot["strat|eff"] - boot["strat|dVE"]))
    out["identity_check_bootstrap_max_abs_error"] = float(bt_err)
    if S > 1:                                            # three-seed t interval (df = 2), pages fixed
        from statistics import stdev
        tq = 4.302652729911275                           # t_{0.975, 2}
        out["seed_t_interval_df2"] = {
            k: {"est": pp(point[k]), "ci95": [pp(point[k] - tq * stdev([p[k] for p in pt_seed]) / math.sqrt(S)),
                                              pp(point[k] + tq * stdev([p[k] for p in pt_seed]) / math.sqrt(S))]}
            for k in ("strat|val", "strat|eff", "strat|dVE", "pool|dVE")}
    if keep_boot:
        out["_boot"] = boot
    return out


def weight_sensitivity(arms, base, clusters, B: int) -> dict:
    """Aggregates under alternative fixed weights (computed once from the full sample, then held fixed)."""
    common = set(base).intersection(*[set(a) for a in arms])
    keys = sorted({clusters[k] for k in common})
    b0 = _rates(*op_arrays({k: base[k] for k in common}, clusters, keys))
    a0 = [_rates(*op_arrays({k: a[k] for k in common}, clusters, keys)) for a in arms]
    def norm(d):
        t = sum(d.values())
        return {o: r4(x / t) for o, x in d.items()}
    schemes = {"equal_primary": {o: 1 / 3 for o in OPS},
               "original_valid_share": norm({o: float(b0[o]["nV"]) for o in OPS}),
               "grpo_valid_share": norm({o: float(np.mean([a[o]["nV"] for a in a0])) for o in OPS}),
               **{f"leave_out_{o}": {x: (0.5 if x != o else 0.0) for x in OPS} for o in OPS}}
    out = {}
    for name, w in schemes.items():
        r = within_decomposition(arms, base, clusters, w, B)
        out[name] = {"weights": {o: r4(x) for o, x in w.items()}, **r["within_operator"]}
    return out


def part1(B: int, pk: dict, pages: dict, questions: dict) -> dict:
    seeds = lambda n: [pk[(s, n)] for s in SEEDS]           # noqa: E731
    w = {o: 1 / 3 for o in OPS}
    res = {"definition": "see module docstring, Part 1", "status": "post hoc, explanatory; the registered "
           "endpoint is the pooled VE difference GRPO@4 - original@8 (unchanged)"}
    contrasts = {"grpo4_vs_base8": (4, 8), "grpo1_vs_base1": (1, 1)}
    for name, (ng, nb_) in contrasts.items():
        c = {"hierarchical_pages_seeds": within_decomposition(seeds(ng), pk[("base", nb_)], pages, w, B),
             "pages_only": within_decomposition(seeds(ng), pk[("base", nb_)], pages, w, B, resample_seeds=False),
             "questions_seeds": within_decomposition(seeds(ng), pk[("base", nb_)], questions, w, B),
             "per_seed": {s: within_decomposition([pk[(s, ng)]], pk[("base", nb_)], pages, w, B)
                          for s in SEEDS},
             "weight_sensitivity": weight_sensitivity(seeds(ng), pk[("base", nb_)], pages, B)}
        for k in ("pages_only", "questions_seeds"):
            c[k] = {x: c[k][x] for x in ("clusters", "within_operator", "pooled", "per_operator", "composition")}
        for s in SEEDS:
            c["per_seed"][s] = {x: c["per_seed"][s][x] for x in ("within_operator", "pooled", "per_operator",
                                                                  "composition")}
        res[name] = c
    res["same_budget"] = {str(n): {k: v for k, v in within_decomposition(seeds(n), pk[("base", n)], pages, w, B)
                                   .items() if k in ("within_operator", "pooled", "composition", "per_operator")}
                          for n in (2, 4, 8)}
    return res


# ================================================================== Part 2: validity stages by budget

def part2(B: int, pk: dict, pages: dict) -> dict:
    seeds = lambda n: [pk[(s, n)] for s in SEEDS]           # noqa: E731
    res = {"definition": "D108 validity_stages (paper3_decomposition.validity_stages); post hoc, descriptive"}
    contrasts = {"grpo1_vs_base1": (1, 1), "grpo4_vs_base8": (4, 8), "grpo2_vs_base2": (2, 2),
                 "grpo4_vs_base4": (4, 4), "grpo8_vs_base8": (8, 8)}
    keep = ("base", "arm_seed_mean", "delta_validity_pp", "validity_part_format_valid_pp",
            "validity_part_deterministic_given_format_pp", "validity_part_judge_given_deterministic_pp",
            "identity_check_max_abs_error")
    for name, (ng, nb_) in contrasts.items():
        full = name in ("grpo1_vs_base1", "grpo4_vs_base8")
        c = {"overall": D.validity_stages(seeds(ng), pk[("base", nb_)], pages, B=B)}
        if full:
            c["per_operator"] = {o: D.validity_stages(seeds(ng), pk[("base", nb_)], pages, (o,), B=B) for o in OPS}
            c["per_seed"] = {s: {k: v for k, v in D.validity_stages([pk[(s, ng)]], pk[("base", nb_)], pages, B=B)
                                 .items() if k in keep} for s in SEEDS}
            c["per_seed_operator"] = {
                s: {o: {k: v for k, v in D.validity_stages([pk[(s, ng)]], pk[("base", nb_)], pages, (o,), B=B)
                        .items() if k in keep} for o in OPS} for s in SEEDS}
            agg = {}
            for part in ("format_valid", "deterministic_given_format", "judge_given_deterministic"):
                agg[part] = round(sum(c["per_operator"][o][f"validity_part_{part}_pp"]["est"] for o in OPS) / 3, 2)
            agg["note"] = ("equal-weight mean of the per-operator stage parts (point estimates); sums to the "
                           "equal-weight mean of per-operator validity differences")
            c["within_operator_equal_weight"] = agg
        res[name] = c
    # stage levels by budget: why the split depends on N and on the selection rule
    lv = {}
    for n in NS:
        for m in ("base", *SEEDS):
            r = D.validity_stages([pk[(m, n)]], pk[("base", n)], pages, B=10)["arm_seed_mean"]
            lv[f"{m}@{n}"] = r
    res["stage_levels_by_budget"] = lv
    sel = {}
    for n in NS:
        for m in ("base", *SEEDS):
            picks = [c for cs in pk[(m, n)].values() for c in cs]
            sel[f"{m}@{n}"] = {"share_picks_training_valid": r4(np.mean([bool(c["train_valid"]) for c in picks])),
                               "share_picks_format_invalid": r4(np.mean([bool(c["format_invalid"]) for c in picks]))}
    res["selection_by_budget"] = sel
    res["budget_note"] = ("best-of-N picks the highest training reward among training-valid candidates (training "
                          "validity = parser + the same deterministic rules + the two training judges), so larger N "
                          "removes format and rule failures for whichever model has a training-valid candidate in the "
                          "block; the GRPO@4 vs original@8 split therefore reflects both the generators and the "
                          "selection budget and is not the generator difference measured at N = 1")
    return res


# ================================================================== Part 3: normalized advantages

def kendall_tau_b(x, y) -> float | None:
    n, c, d, tx, ty = len(x), 0, 0, 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            a, b = np.sign(x[i] - x[j]), np.sign(y[i] - y[j])
            if a == 0 and b == 0:
                continue
            if a == 0:
                tx += 1
            elif b == 0:
                ty += 1
            elif a == b:
                c += 1
            else:
                d += 1
    den = math.sqrt((c + d + tx) * (c + d + ty))
    return (c - d) / den if den else None


def _truncation_proxy(text: str, status: str) -> bool:
    return status == "format_invalid" and not text.rstrip().endswith("}")


def group_terms(g: list[dict]) -> tuple[np.ndarray, np.ndarray, list[str], float]:
    """Rewards (G,), additive term matrix (G, 7) and statuses; max reconstruction error of the penalty grid."""
    r = np.array([x["reward"] for x in g], dtype=float)
    Z = np.zeros((len(g), len(TERMS)))
    err = 0.0
    for i, x in enumerate(g):
        Z[i, 0] = TIER[x["status"]]
        if x["status"] == "valid":
            for j, k in enumerate(TERMS[1:6], start=1):
                Z[i, j] = 0.8 * W[k] * min(1.0, max(0.0, x["components"][k]))
            pen = Z[i, :6].sum() - r[i]
            pen_r = round(pen * 10) / 10
            err = max(err, abs(pen - pen_r))
            Z[i, 6] = -pen_r
        err = max(err, abs(Z[i].sum() - r[i]))
    return r, Z, [x["status"] for x in g], err


def advantages(r: np.ndarray) -> np.ndarray:
    s = r.std(ddof=1)
    a = (r - r.mean()) / (s + EPS)
    return np.nan_to_num(a, nan=0.0)


def group_record(g: list[dict], seed: str, gi: int) -> dict:
    r, Z, st, err = group_terms(g)
    s = float(r.std(ddof=1))
    A = advantages(r)
    At = (Z - Z.mean(0)) / (s + EPS)                      # term advantages; rows sum to A
    nv = sum(x == "valid" for x in st)
    kind = ("all_valid" if nv == len(g) else "mixed_validity" if nv > 0 else
            "all_format_invalid" if all(x == "format_invalid" for x in st) else
            "all_rule_or_judge_invalid" if all(x == "invalid" for x in st) else "invalid_mixed_tiers")
    eff_vals = sorted({round(x["components"]["effect"], 6) for x in g if x["status"] == "valid"})
    rec = {"seed": seed, "op": g[0]["operator"], "prompt": g[0]["prompt_id"], "step": gi // 4 + 1, "kind": kind,
           "std": s, "nvalid": nv, "err": err,
           "effect_varies_among_valid": nv >= 2 and len(eff_vals) > 1,
           "energy": float((A ** 2).sum()), "C": (A[:, None] * At).sum(0), "Vterm": (At ** 2).sum(0)}
    # character-length-weighted sensitivity (token-count proxy; truncation proxy masked)
    L = np.array([0.0 if _truncation_proxy(x["completion"] or "", x["status"]) else len(x["completion"] or "")
                  for x in g])
    rec["Lw_energy"] = float((L * A ** 2).sum())
    rec["Lw_C"] = (L[:, None] * A[:, None] * At).sum(0)
    rec["trunc_proxy"] = int(sum(_truncation_proxy(x["completion"] or "", x["status"]) for x in g))
    # advantage distribution pieces
    rec["A_valid"] = A[[x == "valid" for x in st]].tolist()
    rec["A_nonvalid"] = A[[x != "valid" for x in st]].tolist()
    rec["A_eff_valid"] = At[[x == "valid" for x in st], 1].tolist()
    # removal sensitivity
    rem = {}
    if s > 0:
        top = set(np.flatnonzero(np.isclose(A, A.max())))
        for j, t in enumerate(TERMS):
            r2 = r - Z[:, j]
            s2 = r2.std(ddof=1)
            A2 = advantages(r2)
            if s2 == 0:
                rem[t] = {"degenerate": True, "rel_change": 1.0}
                continue
            top2 = set(np.flatnonzero(np.isclose(A2, A2.max())))
            rem[t] = {"degenerate": False, "tau": kendall_tau_b(A, A2), "top1_changed": top != top2,
                      "sign_flips": int(((np.sign(A) * np.sign(A2)) < 0).sum()),
                      "rel_change": float(((A - A2) ** 2).sum() / (A ** 2).sum())}
    rec["removal"] = rem
    # within-group correlation pieces among valid completions (interactions between components)
    if nv >= 2:
        V = Z[[x == "valid" for x in st]][:, 1:]
        rec["valid_dev"] = (V - V.mean(0)).tolist()
    return rec


def load_rollouts() -> tuple[dict, dict] | None:
    manifest = json.loads(D.ROLLOUT_MANIFEST.read_text())["source_rollouts"]
    files = {s: D.ROLLOUTS / f"{s}.jsonl" for s in SEEDS}
    if not all(f.exists() for f in files.values()):
        return None
    hashes = {s: D.sha256(f) for s, f in files.items()}
    if hashes != manifest:
        raise SystemExit(f"rollout sha256 mismatch: {hashes} vs {manifest}")
    return {s: D.load(f) for s, f in files.items()}, hashes


def check_step_structure(rows: list[dict]) -> dict:
    """4 groups per optimizer step: the largest time gaps between consecutive groups fall at multiples of 4."""
    ts = [rows[i]["ts"] for i in range(0, len(rows), 8)]
    gaps = np.diff(ts)
    order = np.argsort(-gaps)[:150]                       # the 150 largest of 799 gaps
    on_boundary = np.mean([(k + 1) % 4 == 0 for k in order])
    return {"groups": len(ts), "share_of_150_largest_gaps_on_step_boundaries": r4(on_boundary)}


def summarize(recs: list[dict]) -> dict:
    if not recs:
        return {"groups": 0}
    n = len(recs)
    kinds = defaultdict(int)
    for x in recs:
        kinds[x["kind"]] += 1
    std = np.array([x["std"] for x in recs])
    nz = [x for x in recs if x["std"] > 0]
    E = sum(x["energy"] for x in nz)
    C = sum(x["C"] for x in nz) if nz else np.zeros(len(TERMS))
    LE = sum(x["Lw_energy"] for x in nz)
    LC = sum(x["Lw_C"] for x in nz) if nz else np.zeros(len(TERMS))
    out = {"groups": n,
           "group_frequency": {k: r4(kinds[k] / n) for k in ("all_valid", "mixed_validity", "all_format_invalid",
                                                              "all_rule_or_judge_invalid", "invalid_mixed_tiers")},
           "zero_std": r4(np.mean(std == 0)),
           "near_zero_std": {str(t): r4(np.mean((std > 0) & (std < t))) for t in NEAR_ZERO},
           "effect_varies_among_valid": r4(np.mean([x["effect_varies_among_valid"] for x in recs])),
           "raw_reward_std_median": r4(np.median(std)),
           "normalized_energy_share": {t: r4(C[j] / E) if E else None for j, t in enumerate(TERMS)},
           "length_weighted_energy_share_proxy": {t: r4(LC[j] / LE) if LE else None for j, t in enumerate(TERMS)},
           "mean_per_group_effect_share": r4(np.mean([x["C"][1] / x["energy"] for x in nz])) if nz else None}
    av = np.concatenate([x["A_valid"] for x in recs]) if any(x["A_valid"] for x in recs) else np.array([])
    an = np.concatenate([x["A_nonvalid"] for x in recs]) if any(x["A_nonvalid"] for x in recs) else np.array([])
    ae = np.concatenate([x["A_eff_valid"] for x in recs]) if any(x["A_eff_valid"] for x in recs) else np.array([])
    q = lambda a: ({"n": int(len(a)), "mean": r4(a.mean()), "q05": r4(np.quantile(a, .05)),     # noqa: E731
                    "q50": r4(np.quantile(a, .5)), "q95": r4(np.quantile(a, .95)),
                    "mean_abs": r4(np.abs(a).mean())} if len(a) else {"n": 0})
    out["advantage_valid"], out["advantage_nonvalid"], out["effect_term_advantage_valid"] = q(av), q(an), q(ae)
    rem = {}
    for t in TERMS:
        xs = [x["removal"][t] for x in nz if t in x["removal"]]
        nd = [x for x in xs if not x["degenerate"]]
        taus = [x["tau"] for x in nd if x["tau"] is not None]
        rem[t] = {"groups": len(xs), "degenerate_after_removal": r4(np.mean([x["degenerate"] for x in xs])) if xs
                  else None,
                  "mean_kendall_tau": r4(np.mean(taus)) if taus else None,
                  "top1_changed": r4(np.mean([x["top1_changed"] for x in nd])) if nd else None,
                  "mean_sign_flips_per_group": r4(np.mean([x["sign_flips"] for x in nd])) if nd else None,
                  "mean_rel_change": r4(np.mean([x["rel_change"] for x in xs])) if xs else None}
    out["component_removal"] = rem
    devs = [np.array(x["valid_dev"]) for x in recs if "valid_dev" in x]
    if devs:
        M = np.concatenate(devs)
        cov = M.T @ M
        sd = np.sqrt(np.diag(cov))
        with np.errstate(divide="ignore", invalid="ignore"):
            cor = cov / np.outer(sd, sd)
        names = TERMS[1:]
        out["within_group_correlation_valid"] = {
            f"{names[i]}~{names[j]}": (r4(cor[i, j]) if np.isfinite(cor[i, j]) else None)
            for i in range(len(names)) for j in range(i + 1, len(names)) if "effect" in (names[i], names[j])}
    return out


def by_kind(recs):
    return {k: {"groups": len(v), **{m: summarize(v)[m] for m in ("normalized_energy_share",
                                                                    "mean_per_group_effect_share")}}
            for k, v in _group(recs, lambda x: x["kind"]).items()}


def _group(recs, key):
    d = defaultdict(list)
    for x in recs:
        d[key(x)].append(x)
    return dict(sorted(d.items()))


def boot_share(recs: list[dict], B: int) -> dict:
    """Prompt-clustered bootstrap (seeds pooled; a prompt's groups move together) of the normalized effect and tier
    energy shares."""
    by = defaultdict(lambda: np.zeros(3))
    for x in recs:
        if x["std"] > 0:
            by[x["prompt"]] += np.array([x["energy"], x["C"][0], x["C"][1]])
    keys = sorted(by)
    M = np.stack([by[k] for k in keys])
    rng = np.random.default_rng(RNG_SEED)
    ix = rng.integers(0, len(keys), size=(B, len(keys)))
    Mb = M[ix].sum(1)
    return {"prompts": len(keys), "tier_share_ci95": ci(Mb[:, 1] / Mb[:, 0], 1.0),
            "effect_share_ci95": ci(Mb[:, 2] / Mb[:, 0], 1.0)}


def part3(B: int) -> dict:
    lr = load_rollouts()
    if lr is None:
        return {"available": False}
    data, hashes = lr
    recs, errs, steps = [], 0.0, {}
    for s, rows in data.items():
        steps[s] = check_step_structure(rows)
        for i in range(0, len(rows), 8):
            g = rows[i:i + 8]
            assert len({x["prompt_id"] for x in g}) == 1 and all(x["reward"] is not None for x in g)
            rec = group_record(g, s, i // 8)
            errs = max(errs, rec["err"])
            recs.append(rec)
    out = {"available": True, "inputs": {f"data/rl_p4r/train_rollouts/{s}.jsonl": h for s, h in hashes.items()},
           "implementation": {
               "trl_version": "1.19.0", "trl_wheel_sha256": TRL_WHEEL_SHA256,
               "advantage": "(r - group mean) / (group std, Bessel-corrected, + 1e-4); NaN -> 0",
               "scale_rewards": "group", "loss_type": "dapo (token mean over the batch's unmasked tokens)",
               "num_iterations": 1, "steps_per_generation": 4, "mask_truncated_completions": True,
               "beta": 0.02, "group_size": 8, "groups_per_step": 4},
           "reward_reconstruction_max_abs_error": errs, "step_structure_check": steps,
           "truncation_proxy_completions": int(sum(x["trunc_proxy"] for x in recs)),
           "not_reconstructable": ["token counts", "per-token log-probabilities", "score-function (gradient) "
                                   "vectors", "EOS / truncation flags", "trainer vs vLLM log-prob mismatch",
                                   "therefore actual per-component gradient contributions"]}
    out["overall"] = summarize(recs)
    out["per_operator"] = {o: {**summarize(v), "by_group_kind": by_kind(v), "bootstrap": boot_share(v, B)}
                           for o, v in _group(recs, lambda x: x["op"]).items()}
    out["per_operator_seed"] = {o: {s: summarize(v2) for s, v2 in _group(v, lambda x: x["seed"]).items()}
                                for o, v in _group(recs, lambda x: x["op"]).items()}
    def sbin(x):
        for lo, hi in STEP_BINS:
            if lo <= x["step"] <= hi:
                return f"{lo}-{hi}"
    out["per_operator_step_bin"] = {
        o: {b: {k: summarize(v2)[k] for k in ("groups", "group_frequency", "zero_std", "effect_varies_among_valid",
                                              "normalized_energy_share", "raw_reward_std_median")}
            for b, v2 in _group(v, sbin).items()} for o, v in _group(recs, lambda x: x["op"]).items()}
    out["per_operator_seed_step_bin_effect_share"] = {
        o: {s: {b: summarize(v3)["normalized_energy_share"]["effect"] for b, v3 in _group(v2, sbin).items()}
            for s, v2 in _group(v, lambda x: x["seed"]).items()} for o, v in _group(recs, lambda x: x["op"]).items()}
    return out


# ================================================================== Parts 4-5

def part4(H: dict) -> dict:
    """SHN: lenient VE vs the strict retrieval criterion on the replication candidates (all candidates, N = 1)."""
    out = {}
    for m, rows in H.items():
        v = [r for r in rows if r["operator"] == "semantic_hard_negative" and r["heldout_valid"]]
        len_ve = [r for r in v if r["ve"]]
        out[m] = {"valid": len(v), "lenient_effective": len(len_ve),
                  "lenient_effective_share_with_no_heldout_retriever_win": r4(
                      np.mean([r["wins3"] == 0 for r in len_ve])) if len_ve else None,
                  "strict_effective_share_of_valid": r4(np.mean([bool(r["ve_strict"]) for r in v])) if v else None,
                  "lenient_effective_share_of_valid": r4(len(len_ve) / len(v)) if v else None}
    return out


def part5() -> dict:
    import statistics
    f = HERE / "reports" / "rl_p4r9" / "stage1_per_question.json"
    d = json.loads(f.read_text())
    res = {"input": {str(f.relative_to(HERE)): D.sha256(f)}}
    for arm in ("A0", "A4"):
        x = [q["a4_target_count"] for q in d[arm].values() if q.get("a4_target_count") is not None]
        res[arm] = {"questions": len(x), "median_a4_target_count": statistics.median(x),
                    "mean_a4_target_count": r4(statistics.mean(x))}
    res["note"] = ("Figure A3's 'A0 itself had 6' equals the median of A0's per-question target counts in the "
                   "committed stage-1 file (computed here). D111 noted that no artifact key held it; the figure "
                   "script now reads it from this key.")
    return res


def _decode_error(text: str) -> str:
    t = text.strip()
    m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", t, re.DOTALL)
    t = m.group(1).strip() if m else t
    try:
        json.loads(t)
        return "parses (required key missing or empty)"
    except json.JSONDecodeError as e:
        if e.msg.startswith("Expecting ','") and t[:e.pos].count('"') % 2 == 0:
            return "unescaped double quote inside a string (quote parity before the error)"
        if e.msg.startswith("Invalid control character"):
            return "raw control character (e.g. newline) inside a string"
        return e.msg


def _lenient_ok(text: str, op: str) -> bool:
    """Diagnostic only (never used for a metric): the strict parser's input accepted by json with strict=False
    (raw control characters such as newlines allowed inside strings) and the required keys present."""
    from ragfailbench.rl.rewards import REQUIRED_KEYS
    t = text.strip()
    m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", t, re.DOTALL)
    t = m.group(1).strip() if m else t
    try:
        d = json.loads(t, strict=False)
    except json.JSONDecodeError:
        return False
    return isinstance(d, dict) and all(isinstance(d.get(k), str) and d[k].strip() for k in REQUIRED_KEYS[op])


def _count(it) -> dict:
    c = defaultdict(int)
    for x in it:
        c[x] += 1
    return c


def part6(pages: dict, B: int) -> dict:
    """Training-proxy effect (the reward's own effect term: training Evaluator gemma-3-4b for conflicting / partial
    evidence, training retrievers for SHN) among training-valid candidates on the replication set, all 8 candidates
    (N = 1 view), original vs GRPO seed mean, page bootstrap (seeds resampled); and the truncation share among format
    failures (finish_reason == "length"), from the committed scored files."""
    paths = {"base": HERE / "data" / "rl_p3b" / "scored_base" / "base_scored.jsonl",
             **{s: HERE / "data" / "rl_p4a" / f"scored_{s}" / f"{s}_scored.jsonl" for s in SEEDS}}
    rows = {m: D.load(f) for m, f in paths.items()}
    out = {"inputs": {D.rel(f): D.sha256(f) for f in paths.values()}, "training_proxy_effect_given_train_valid": {},
           "format_failures": {}}
    keys = sorted(set(pages.values()))
    ix = {k: i for i, k in enumerate(keys)}
    rng = np.random.default_rng(RNG_SEED)
    pi = rng.integers(0, len(keys), size=(B, len(keys)))
    si = rng.integers(0, len(SEEDS), size=(B, len(SEEDS)))
    for o in OPS:
        sums = {}
        for m, rs in rows.items():
            v, e = np.zeros(len(keys)), np.zeros(len(keys))
            for r in rs:
                if r["operator"] != o or r["status"] != "valid" or r["prompt_id"] not in pages:
                    continue
                j = ix[pages[r["prompt_id"]]]
                v[j] += 1
                e[j] += float((r.get("components") or {}).get("effect") or 0) >= 0.5
            sums[m] = (v, e)
        rate = {m: sums[m][1].sum() / sums[m][0].sum() for m in rows}
        bt = {m: sums[m][1][pi].sum(1) / sums[m][0][pi].sum(1) for m in rows}
        arm = np.take_along_axis(np.stack([bt[s] for s in SEEDS], 1), si, 1).mean(1)
        pt = float(np.mean([rate[s] for s in SEEDS]) - rate["base"])
        out["training_proxy_effect_given_train_valid"][o] = {
            "base": r4(rate["base"]), "grpo_per_seed": {s: r4(rate[s]) for s in SEEDS},
            "delta_pp": est(pt, arm - bt["base"]),
            "definition": "share of training-valid candidates whose reward effect component is >= 0.5"}
    for m, rs in rows.items():
        out["format_failures"][m] = {}
        for o in OPS:
            fi = [r for r in rs if r["operator"] == o and r["status"] == "format_invalid"]
            out["format_failures"][m][o] = {
                "format_invalid": len(fi), "of_candidates": sum(r["operator"] == o for r in rs),
                "finish_reason_length": sum(r.get("finish_reason") == "length" for r in fi),
                "share_truncated": r4(np.mean([r.get("finish_reason") == "length" for r in fi])) if fi else None,
                "lenient_reparse_ok": sum(_lenient_ok(r.get("completion") or "", o) for r in fi),
                "decode_error": dict(sorted(_count(_decode_error(r.get("completion") or "") for r in fi).items()))}
    return out


# ================================================================== main

def build(B: int = B_DEFAULT) -> dict:
    pr = P3B.prompts()
    pages = {k: str(v["page_id"]) for k, v in pr.items()}
    questions = {k: k.split("|")[0] for k in pr}
    qpages = defaultdict(set)
    for k in pr:
        qpages[questions[k]].add(pages[k])
    qcheck = {"prompts": len(pr), "distinct_question_ids": len(set(questions.values())),
              "distinct_question_texts": len({v["question"] for v in pr.values()}),
              "questions_in_more_than_one_page": sum(len(v) > 1 for v in qpages.values()),
              "pages": len(set(pages.values()))}
    assert qcheck["distinct_question_ids"] == qcheck["distinct_question_texts"] == 195
    models = ("base",) + SEEDS
    H = {m: D.load(D.P4A / f"{m}.jsonl") for m in models}
    inputs = {D.rel(D.P4A / f"{m}.jsonl"): D.sha256(D.P4A / f"{m}.jsonl") for m in models}
    pk = {(m, n): P3B.arm_picks(H[m], n) for m in models for n in NS}
    p1 = part1(B, pk, pages, questions)
    # reproduction check against the committed D107 decomposition (pooled rows)
    old = json.loads(D.OUT.read_text())["validity_effectiveness"]["rl_p4a"]
    chk = {}
    for c in ("grpo4_vs_base8", "grpo1_vs_base1"):
        o, n = old[c]["hierarchical"], p1[c]["hierarchical_pages_seeds"]["pooled"]
        same = (lambda x, y: x == y) if B == B_DEFAULT else (lambda x, y: x["est"] == y["est"])
        chk[c] = all(same(o[a], n[b]) for a, b in (("delta_ve_pp", "delta_ve_pp"),
                                                ("ve_validity_part_pp", "validity_part_pp"),
                                                ("ve_effect_given_valid_part_pp", "effectiveness_part_pp")))
    assert all(chk.values()), chk
    res = {"phase": "Paper 3 / D112 scientific re-analysis (post hoc, CPU only, $0)",
           "status": "post hoc and explanatory; the pre-registered endpoint (G-P4a, pooled VE GRPO@4 - original@8) "
                     "is unchanged and reproduced",
           "provenance": {"script": "scripts/paper3_reanalysis.py", "inputs": inputs, "bootstrap_resamples": B,
                          "rng_seed": RNG_SEED, "numpy": np.__version__, "python_used": platform.python_version()},
           "question_structure_check": qcheck,
           "reproduces_committed_pooled_decomposition": chk,
           "within_operator_decomposition": p1,
           "validity_stages_by_budget": part2(B, pk, pages),
           "normalized_advantages": part3(B),
           "shn_lenient_vs_strict": part4(H),
           "figure_a3_provenance": part5(),
           "training_proxy_and_truncation": part6(pages, B)}
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--B", type=int, default=B_DEFAULT)
    a = ap.parse_args()
    res = build(a.B)
    text = json.dumps(res, indent=1, sort_keys=True, default=lambda x: x.tolist() if hasattr(x, "tolist") else x) + "\n"
    if a.check:
        old, new = json.loads(OUT.read_text()), json.loads(text)
        for o in (old, new):
            o["provenance"].pop("python_used", None)
        if old != new:
            raise SystemExit("reanalysis_d112.json differs from a fresh recomputation")
        print("reanalysis_d112.json reproduces")
        return
    OUT.write_text(text)
    w = res["within_operator_decomposition"]["grpo4_vs_base8"]["hierarchical_pages_seeds"]
    print(json.dumps({"within": w["within_operator"], "pooled": w["pooled"], "composition": w["composition"]},
                     indent=1))


if __name__ == "__main__":
    main()
