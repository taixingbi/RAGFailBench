"""Paper 3 manuscript: validity / effectiveness decomposition and reward-signal decomposition (D107).

CPU only, offline, $0. Reads committed artifacts only (plus the S3-copied RL-P4a training rollouts, whose sha256
must match the committed manifest ``data/rl_p4r7/manifest.json``). Writes ``reports/paper3/decomposition.json``.

    python scripts/paper3_decomposition.py            # full run (B = 10,000)
    python scripts/paper3_decomposition.py --check    # recompute and compare with the committed JSON

Part A (Finding 1 / 3): post-hoc decomposition of the valid-and-effective (VE) rate on the RL-P4a replication set
(3 GRPO seeds vs the original model; registered estimator of `rl_p4_analysis.py`) and the RL-P3b set (one adapter).

* Picks: the registered best-of-N estimator (`rl_p3b_analysis.arm_picks`): the 8 candidates of a prompt are split
  into disjoint blocks of N; each block yields one pick (highest training reward among training-valid candidates,
  else the first candidate). At N = 1 every candidate is a pick, so N = 1 compares the generators themselves.
* Per prompt, each quantity is the mean over that prompt's picks; prompts are weighted equally.
* VE implies held-out validity in every record (checked), so VE = V x E|V exactly, where V is the held-out validity
  rate and E|V = (sum of VE) / (sum of V) is the effect rate conditional on validity ("effectiveness given validity").
* Additive (Shapley) split of a VE difference between arm a and the original model b, exact by construction:
  dVE = dV * (E_a + E_b) / 2  [validity part]  +  dE * (V_a + V_b) / 2  [effectiveness-given-validity part].
  For the three seeds, the split is computed per seed and averaged (the seed mean of dVE is the registered primary).
* Uncertainty: the registered paired cluster bootstrap (B = 10,000, numpy seed 2026). Pages are resampled (all
  prompts and candidates of a page move together, so question-level dependence is inside the cluster) and, for the
  hierarchical interval, the three seeds are resampled as well. The random draws are identical to
  `rl_p4_analysis.hier_bootstrap` / `rl_p3b_analysis.paired`, so the VE rows reproduce the committed headline CIs
  exactly (checked below). A question-level cluster bootstrap is reported as a sensitivity for the main rows.
* E|V is conditional on a post-treatment variable (validity): when validity rises, the valid set changes
  composition. Read E|V as a descriptive split, not as a causal effect of training on effectiveness.

D108 additions to Part A (post hoc, descriptive; same estimator and bootstrap draws; existing keys unchanged):
* ``validity_stages``: held-out validity V = F x D|F x J|D (parses; deterministic checks; held-out judges), with an
  exact 3-factor Shapley split of dV, and the per-rule failure rates of the deterministic checks recomputed with the
  platform's ``deterministic_reasons`` (checked against every record's det_valid flag).
* ``shn_strict_effect_sensitivity``: the SHN rows with the strict retrieval criterion (ve_strict) instead of the
  lenient graded effect.

Part B (Finding 2): within-group reward variance in the actual GRPO groups (RL-P4a training rollouts, 3 seeds,
800 prompts x 8 completions each). Definitions are those of `rl_p4r_phase1_audit.py` (RL-P4R Phase 1), recomputed
here with prompt-clustered bootstrap CIs:

* Group = the 8 completions of one prompt in one seed's rollout (consecutive rows). Groups with < 2 non-null
  rewards are excluded (none in these files).
* Denominator: total within-group sum of squares SS_W = sum_g sum_i (r_gi - mean_g)^2, pooled over groups and seeds.
* Validity-tier share = SS_tier / SS_W, where SS_tier = sum_g sum_t n_gt (mean_gt - mean_g)^2 over the status tiers
  t in {valid, invalid, format_invalid} (between-tier sum of squares inside each group).
* Component share (effect, type_correctness) = sum_g sum_{i valid} (x_gi - mean x)(r_gi - mean r) / SS_W, where
  x = 0.8 * w_k * component_k is the component's contribution to the reward of a valid completion and the means run
  over the group's valid completions (groups with >= 2 valid). Because a valid completion's reward is a sum of its
  components, these covariance terms add up to the within-valid-tier sum of squares.
* Aggregation: pooled sums (groups with more reward variance weigh more), not a mean of per-group ratios.
* CI: bootstrap over prompts (B = 10,000, seed 2026); a prompt's groups in all three seeds move together.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import rl_p3b_analysis as P3B  # noqa: E402

OUT = HERE / "reports" / "paper3" / "decomposition.json"
OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
NS = (1, 2, 4, 8)
SEEDS = ("s11", "s22", "s33")
B_DEFAULT, RNG_SEED = 10000, 2026
P4A = HERE / "data" / "rl_p4a" / "heldout"
P3BD = HERE / "data" / "rl_p3b" / "heldout"
ROLLOUTS = HERE / "data" / "rl_p4r" / "train_rollouts"
ROLLOUT_MANIFEST = HERE / "data" / "rl_p4r7" / "manifest.json"
REWARD_W = {"effect": 0.35, "type_correctness": 0.25}     # R0 weights (rl_p4r_phase1_audit.W)
TIERS = ("valid", "invalid", "format_invalid")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return str(p.relative_to(HERE))


def load(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def r4(x: float) -> float:
    return round(float(x), 4)


def pp(x: float) -> float:
    return round(100 * float(x), 2)


# ------------------------------------------------------------------ Part A: page arrays

def page_arrays(picks: dict[str, list[dict]], clusters: dict[str, str], keys: list[str], ops=None):
    """Per cluster: prompt count and the sums of the per-prompt means of valid, VE and format_invalid."""
    f = {"V": lambda c: float(bool(c["heldout_valid"])), "VE": lambda c: float(bool(c["ve"])),
         "FI": lambda c: float(bool(c["format_invalid"])), "DV": lambda c: float(bool(c["det_valid"]))}
    ix = {k: i for i, k in enumerate(keys)}
    n = np.zeros(len(keys))
    s = {m: np.zeros(len(keys)) for m in f}
    for pid, cs in picks.items():
        if pid not in clusters or (ops and cs[0]["operator"] not in ops):
            continue
        j = ix[clusters[pid]]
        n[j] += 1
        for m, fn in f.items():
            s[m][j] += math.fsum(fn(c) for c in cs) / len(cs)
    return n, s


def decompose(arms: list[dict], base: dict, clusters: dict[str, str], ops=None, B: int = B_DEFAULT,
              resample_seeds: bool = True) -> dict:
    """arms: picks per GRPO model (1 or 3); base: picks of the original model. Seed-mean differences."""
    common = set(base).intersection(*[set(a) for a in arms])
    if ops:
        common = {k for k in common if base[k][0]["operator"] in ops}
    keys = sorted({clusters[k] for k in common})
    base_c = {k: base[k] for k in common}
    nb, sb = page_arrays(base_c, clusters, keys)
    SA = [page_arrays({k: a[k] for k in common}, clusters, keys)[1] for a in arms]
    S = len(arms)
    rng = np.random.default_rng(RNG_SEED)
    pi = rng.integers(0, len(keys), size=(B, len(keys)))
    si = rng.integers(0, S, size=(B, S)) if (resample_seeds and S > 1) else np.tile(np.arange(S), (B, 1))

    def rates(s, idx=None):
        if idx is None:
            n_, v, ve, fi = nb.sum(), s["V"].sum(), s["VE"].sum(), s["FI"].sum()
        else:
            n_, v, ve, fi = nb[idx].sum(1), s["V"][idx].sum(1), s["VE"][idx].sum(1), s["FI"][idx].sum(1)
        return {"VE": ve / n_, "V": v / n_, "FI": fi / n_, "EV": ve / v}

    b0, a0 = rates(sb), [rates(s) for s in SA]
    bb, ab = rates(sb, pi), [rates(s, pi) for s in SA]

    def contrib(a, b):
        return {"validity_part": (a["V"] - b["V"]) * (a["EV"] + b["EV"]) / 2,
                "effect_given_valid_part": (a["EV"] - b["EV"]) * (a["V"] + b["V"]) / 2}

    out = {"clusters": len(keys), "prompts": int(nb.sum()), "seeds": S,
           "base": {k: r4(v) for k, v in b0.items()},
           "arm_per_seed": [{k: r4(v) for k, v in a.items()} for a in a0]}
    point, boot = {}, {}
    for m in ("VE", "V", "FI", "EV"):
        point[m] = np.mean([a[m] for a in a0]) - b0[m]
        per = np.stack([a[m] for a in ab], axis=1)
        boot[m] = np.take_along_axis(per, si, axis=1).mean(1) - bb[m]
    for part in ("validity_part", "effect_given_valid_part"):
        point[part] = np.mean([contrib(a, b0)[part] for a in a0])
        per = np.stack([contrib(a, bb)[part] for a in ab], axis=1)
        boot[part] = np.take_along_axis(per, si, axis=1).mean(1)
    names = {"VE": "delta_ve_pp", "V": "delta_validity_pp", "FI": "delta_format_invalid_pp",
             "EV": "delta_effect_given_valid_pp", "validity_part": "ve_validity_part_pp",
             "effect_given_valid_part": "ve_effect_given_valid_part_pp"}
    for m, name in names.items():
        d = np.sort(boot[m][~np.isnan(boot[m])])
        out[name] = {"est": pp(point[m]), "ci95": [pp(d[int(.025 * len(d))]), pp(d[int(.975 * len(d)) - 1])],
                     "p_boot_le0": r4((d <= 0).mean())}
    with np.errstate(divide="ignore", invalid="ignore"):
        share = boot["validity_part"] / boot["VE"]
    ok = np.isfinite(share) & (boot["VE"] > 0)
    s_ = np.sort(share[ok])
    defined = out["delta_ve_pp"]["ci95"][0] > 0
    out["validity_share_of_delta_ve"] = {
        "est": r4(point["validity_part"] / point["VE"]) if defined else None,
        "ci95": [r4(s_[int(.025 * len(s_))]), r4(s_[int(.975 * len(s_)) - 1])] if defined else None,
        "note": "share of the VE difference attributed to validity by the symmetric (Shapley) split; reported only "
                "when the VE difference CI excludes 0; can exceed 1 when effectiveness given validity falls; CI over "
                "resamples with a positive VE difference"}
    out["identity_check_max_abs_error"] = float(abs(point["validity_part"] + point["effect_given_valid_part"]
                                                    - point["VE"]))
    return out


def validity_stages(arms: list[dict], base: dict, clusters: dict[str, str], ops=None, B: int = B_DEFAULT) -> dict:
    """Split held-out validity into its three sequential stages (D108, post hoc, descriptive).

    V = F x D|F x J|D, where F = 1 - format-invalid rate (the completion parses), D|F = deterministic checks passed
    given it parses (length, leakage, copy, topicality, alternate rules), and J|D = held-out LLM judges pass given
    the deterministic checks pass (held-out validity implies det_valid in every record; checked). Rates are ratios
    of prompt-weighted sums, as for E|V. The 3-factor Shapley split of dV is exact:
    phi_x = dx * (y0 z0 / 3 + y1 z1 / 3 + y0 z1 / 6 + y1 z0 / 6) for the other two factors y, z.
    Same bootstrap draws as `decompose` (pages and seeds; seed 2026)."""
    common = set(base).intersection(*[set(a) for a in arms])
    if ops:
        common = {k for k in common if base[k][0]["operator"] in ops}
    keys = sorted({clusters[k] for k in common})
    nb, sb = page_arrays({k: base[k] for k in common}, clusters, keys)
    SA = [page_arrays({k: a[k] for k in common}, clusters, keys)[1] for a in arms]
    S = len(arms)
    rng = np.random.default_rng(RNG_SEED)
    pi = rng.integers(0, len(keys), size=(B, len(keys)))
    si = rng.integers(0, S, size=(B, S)) if S > 1 else np.tile(np.arange(S), (B, 1))

    def rates(s, idx=None):
        g = (lambda a: a.sum()) if idx is None else (lambda a: a[idx].sum(1))
        n_, fi, dv, v = g(nb), g(s["FI"]), g(s["DV"]), g(s["V"])
        f = (n_ - fi) / n_
        return {"F": f, "D": dv / (n_ - fi), "J": v / dv, "V": v / n_}

    def shap(a, b):
        out = {}
        for x, (y, z) in {"F": ("D", "J"), "D": ("F", "J"), "J": ("F", "D")}.items():
            out[x] = (a[x] - b[x]) * (b[y] * b[z] / 3 + a[y] * a[z] / 3 + b[y] * a[z] / 6 + a[y] * b[z] / 6)
        return out
    b0, a0 = rates(sb), [rates(s) for s in SA]
    bb, ab = rates(sb, pi), [rates(s, pi) for s in SA]
    names = {"F": "format_valid", "D": "deterministic_given_format", "J": "judge_given_deterministic", "V": "validity"}
    out = {"clusters": len(keys), "prompts": int(nb.sum()), "seeds": S,
           "base": {names[k]: r4(v) for k, v in b0.items()},
           "arm_seed_mean": {names[k]: r4(np.mean([a[k] for a in a0])) for k in names}}
    for k in names:
        pt = np.mean([a[k] for a in a0]) - b0[k]
        per = np.stack([a[k] for a in ab], axis=1)
        d = np.sort(np.take_along_axis(per, si, axis=1).mean(1) - bb[k])
        out[f"delta_{names[k]}_pp"] = {"est": pp(pt), "ci95": [pp(d[int(.025 * B)]), pp(d[int(.975 * B) - 1])]}
    for k in ("F", "D", "J"):
        pt = np.mean([shap(a, b0)[k] for a in a0])
        per = np.stack([shap(a, bb)[k] for a in ab], axis=1)
        d = np.sort(np.take_along_axis(per, si, axis=1).mean(1))
        out[f"validity_part_{names[k]}_pp"] = {"est": pp(pt), "ci95": [pp(d[int(.025 * B)]),
                                                                        pp(d[int(.975 * B) - 1])]}
    tot = np.mean([sum(shap(a, b0).values()) for a in a0])
    out["identity_check_max_abs_error"] = float(abs(tot - (np.mean([a["V"] for a in a0]) - b0["V"])))
    return out


def deterministic_reason_rates(pr: dict, H: dict) -> dict:
    """D108: share of format-valid candidates failing each deterministic check (a candidate can fail several),
    recomputed with the platform's `deterministic_reasons` from the committed scored files; checked against the
    held-out records' det_valid flag. All candidates (8 per prompt), N = 1 view; descriptive."""
    from ragfailbench.rl.rewards import Sample, deterministic_reasons, parse_completion
    paths = {"base": HERE / "data" / "rl_p3b" / "scored_base" / "base_scored.jsonl",
             **{s: HERE / "data" / "rl_p4a" / f"scored_{s}" / f"{s}_scored.jsonl" for s in SEEDS}}
    out = {"inputs": {rel(f): sha256(f) for f in paths.values()}}
    for m, f in paths.items():
        det = {(r["prompt_id"], r["index"]): r["det_valid"] for r in H[m]}
        cnt, n, mism = {op: defaultdict(int) for op in OPS}, defaultdict(int), 0
        for r in load(f):
            p = pr.get(r["prompt_id"])
            if p is None or (r["prompt_id"], r["index"]) not in det:
                continue
            s = Sample(p["operator"], p["passage"], p["question"], p["gold_answer"], p["supporting_sentence"])
            o, _ = parse_completion(r.get("completion") or "", s.operator)
            if o is None:
                continue
            reasons = {str(x).split(":")[0] for x in deterministic_reasons(s, o)}
            mism += (not reasons) != det[(r["prompt_id"], r["index"])]
            n[s.operator] += 1
            cnt[s.operator]["any"] += bool(reasons)
            for x in reasons:
                cnt[s.operator][x] += 1
        out[m] = {"det_valid_flag_mismatches": mism,
                  **{op: {"format_valid_candidates": n[op],
                          "fail_rate": {k: r4(v / n[op]) for k, v in sorted(cnt[op].items())}} for op in OPS}}
    return out


# ------------------------------------------------------------------ Part A: runs

def part_a(B: int) -> dict:
    pr = P3B.prompts()
    pages = {k: str(v["page_id"]) for k, v in pr.items()}
    questions = {k: k for k in pr}
    res = {"inputs": {}}

    # RL-P4a: three seeds vs the original model (single-cache re-analysis, D073), plus p3a (exploratory)
    models = ("base", "p3a") + SEEDS
    H = {m: load(P4A / f"{m}.jsonl") for m in models}
    for m in models:
        res["inputs"][rel(P4A / f"{m}.jsonl")] = sha256(P4A / f"{m}.jsonl")
    for m, rows in H.items():
        assert not any(r["ve"] and not r["heldout_valid"] for r in rows), m
    pk = {(m, n): P3B.arm_picks(H[m], n) for m in models for n in NS}
    seeds = lambda n: [pk[(s, n)] for s in SEEDS]                                         # noqa: E731
    p4a = {"description": "RL-P4a replication set: 585 prompts / 115 pages; seed mean of s11, s22, s33 minus the "
                          "original model; hierarchical = pages + seeds resampled; eval_only = pages only"}
    contrasts = {"grpo4_vs_base8": (4, 8), "grpo1_vs_base1": (1, 1)}
    for name, (ng, nb_) in contrasts.items():
        p4a[name] = {"hierarchical": decompose(seeds(ng), pk[("base", nb_)], pages, B=B),
                     "eval_only": decompose(seeds(ng), pk[("base", nb_)], pages, B=B, resample_seeds=False),
                     "question_cluster_sensitivity": decompose(seeds(ng), pk[("base", nb_)], questions, B=B),
                     "per_operator": {op: decompose(seeds(ng), pk[("base", nb_)], pages, (op,), B=B) for op in OPS},
                     "per_seed": {s: decompose([pk[(s, ng)]], pk[("base", nb_)], pages, B=B) for s in SEEDS}}
    for r_ in H.values():
        assert not any(r["heldout_valid"] and not r["det_valid"] for r in r_)
    p4a["validity_stages"] = {
        "description": "D108, post hoc: held-out validity split into format, deterministic-check and LLM-judge "
                       "stages (see validity_stages); hierarchical bootstrap",
        "grpo1_vs_base1": {"overall": validity_stages(seeds(1), pk[("base", 1)], pages, B=B),
                           "per_operator": {op: validity_stages(seeds(1), pk[("base", 1)], pages, (op,), B=B)
                                            for op in OPS}},
        "grpo4_vs_base8": {"overall": validity_stages(seeds(4), pk[("base", 8)], pages, B=B)},
        "deterministic_reasons": deterministic_reason_rates(pr, H)}
    for f, h in p4a["validity_stages"]["deterministic_reasons"].pop("inputs").items():
        res["inputs"][f] = h
    def strict(picks):                                 # SHN only: VE under the strict retriever criterion
        return {k: [{**c, "ve": c["ve_strict"]} for c in v] for k, v in picks.items()}
    shn = ("semantic_hard_negative",)
    p4a["shn_strict_effect_sensitivity"] = {
        "description": "D108, post hoc: SHN with VE = valid and ranked above the gold passage by >= 2 of 3 held-out "
                       "retrievers (ve_strict), instead of the lenient graded effect >= 0.5",
        "grpo1_vs_base1": decompose([strict(pk[(s, 1)]) for s in SEEDS], strict(pk[("base", 1)]), pages, shn, B=B),
        "grpo4_vs_base8": decompose([strict(pk[(s, 4)]) for s in SEEDS], strict(pk[("base", 8)]), pages, shn, B=B)}
    p4a["by_N_same_budget"] = {str(n): decompose(seeds(n), pk[("base", n)], pages, B=B) for n in NS}
    p4a["by_N_vs_base8"] = {str(n): decompose(seeds(n), pk[("base", 8)], pages, B=B) for n in NS}
    p4a["by_N_same_budget_per_operator"] = {
        str(n): {op: decompose(seeds(n), pk[("base", n)], pages, (op,), B=B) for op in OPS} for n in NS}
    p4a["p3a_adapter_reanalysis_grpo4_vs_base8"] = decompose([pk[("p3a", 4)]], pk[("base", 8)], pages, B=B)
    p4a["all_candidates_effect_given_valid"] = {
        m: {op: _all_cand(H[m], op) for op in OPS} for m in models}
    res["rl_p4a"] = p4a

    # RL-P3b: the registered single-adapter test (B06 - B03 and B04 - B00)
    Hb = {m: load(P3BD / f"{m}.jsonl") for m in ("base", "grpo")}
    for m in Hb:
        res["inputs"][rel(P3BD / f"{m}.jsonl")] = sha256(P3BD / f"{m}.jsonl")
        assert not any(r["ve"] and not r["heldout_valid"] for r in Hb[m]), m
    pb = {(m, n): P3B.arm_picks(Hb[m], n) for m in Hb for n in NS}
    res["rl_p3b"] = {"description": "RL-P3b registered set (one adapter, RL-P3a step 150); B06 = GRPO@4, "
                                    "B03 = original@8, B04 = GRPO@1, B00 = original@1; page bootstrap",
                     "B06_minus_B03": {"overall": decompose([pb[("grpo", 4)]], pb[("base", 8)], pages, B=B),
                                       "per_operator": {op: decompose([pb[("grpo", 4)]], pb[("base", 8)], pages,
                                                                      (op,), B=B) for op in OPS}},
                     "B04_minus_B00": {"overall": decompose([pb[("grpo", 1)]], pb[("base", 1)], pages, B=B),
                                       "per_operator": {op: decompose([pb[("grpo", 1)]], pb[("base", 1)], pages,
                                                                      (op,), B=B) for op in OPS}}}
    res["inputs"][rel(P3BD.parent / "eval_prompts_B00.jsonl")] = sha256(P3BD.parent / "eval_prompts_B00.jsonl")
    return res


def _all_cand(rows: list[dict], op: str) -> dict:
    v = [r for r in rows if r["operator"] == op and r["heldout_valid"]]
    tot = [r for r in rows if r["operator"] == op]
    return {"candidates": len(tot), "valid": len(v), "validity": r4(len(v) / len(tot)),
            "effect_given_valid": r4(sum(bool(r["ve"]) for r in v) / len(v))}


# ------------------------------------------------------------------ Part B: reward-signal decomposition

def part_b(B: int) -> dict:
    manifest = json.loads(ROLLOUT_MANIFEST.read_text())["source_rollouts"]
    files = {s: ROLLOUTS / f"{s}.jsonl" for s in SEEDS}
    if not all(f.exists() for f in files.values()):
        return {"available": False, "note": "training rollouts not present locally (copied from S3, git-ignored); "
                                            "the committed values in this file are kept"}
    hashes = {s: sha256(f) for s, f in files.items()}
    if hashes != manifest:
        raise SystemExit(f"rollout sha256 mismatch with {rel(ROLLOUT_MANIFEST)}: {hashes} vs {manifest}")
    per = {op: defaultdict(lambda: np.zeros(4)) for op in OPS}        # prompt -> [tot, tier, effect, type]
    per_seed = {op: {s: np.zeros(4) for s in SEEDS} for op in OPS}
    counts = {op: defaultdict(int) for op in OPS}
    for s, f in files.items():
        rows = load(f)
        for i in range(0, len(rows), 8):
            g = rows[i:i + 8]
            op = g[0]["operator"]
            assert len({r["prompt_id"] for r in g}) == 1
            counts[op]["groups"] += 1
            rw = [r for r in g if r["reward"] is not None]
            if len(rw) < 2:
                counts[op]["groups_excluded_lt2"] += 1
                continue
            mu = math.fsum(r["reward"] for r in rw) / len(rw)
            tot = math.fsum((r["reward"] - mu) ** 2 for r in rw)
            tiers = defaultdict(list)
            for r in rw:
                tiers[r["status"]].append(r["reward"])
            assert set(tiers) <= set(TIERS), set(tiers)
            tier = math.fsum(len(v) * (math.fsum(v) / len(v) - mu) ** 2 for v in tiers.values())
            nv = len(tiers.get("valid", []))
            counts[op]["all_valid"] += nv == len(rw)
            counts[op]["none_valid"] += nv == 0
            counts[op]["zero_variance"] += tot == 0
            comp = [0.0, 0.0]
            v = [r for r in rw if r["status"] == "valid"]
            if len(v) >= 2:
                mr = math.fsum(r["reward"] for r in v) / len(v)
                for j, k in enumerate(("effect", "type_correctness")):
                    x = [0.8 * REWARD_W[k] * r["components"].get(k, 0) for r in v]
                    mx = math.fsum(x) / len(x)
                    comp[j] = math.fsum((a - mx) * (r["reward"] - mr) for a, r in zip(x, v))
            vec = np.array([tot, tier, comp[0], comp[1]])
            per[op][g[0]["prompt_id"]] += vec
            per_seed[op][s] += vec
    out = {"available": True, "inputs": {rel(f): hashes[s] for s, f in files.items()},
           "manifest": rel(ROLLOUT_MANIFEST), "definition": "see module docstring, Part B"}
    for op in OPS:
        keys = sorted(per[op])
        M = np.stack([per[op][k] for k in keys])
        rng = np.random.default_rng(RNG_SEED)
        ix = rng.integers(0, len(keys), size=(B, len(keys)))
        Mb = M[ix].sum(1)                                      # (B, 4)
        tot = M[:, 0].sum()

        def stat(j, Mb=Mb, M=M, tot=tot):
            d = np.sort(Mb[:, j] / Mb[:, 0])
            return {"est": r4(M[:, j].sum() / tot), "ci95": [r4(d[int(.025 * B)]), r4(d[int(.975 * B) - 1])]}
        c = counts[op]
        out[op] = {"groups": c["groups"], "prompts": len(keys), "groups_excluded_lt2_rewards": c["groups_excluded_lt2"],
                   "share_groups_all_valid": r4(c["all_valid"] / c["groups"]),
                   "share_groups_none_valid": r4(c["none_valid"] / c["groups"]),
                   "share_groups_zero_reward_variance": r4(c["zero_variance"] / c["groups"]),
                   "validity_tier_share": stat(1), "effect_share": stat(2), "type_correctness_share": stat(3),
                   "within_valid_tier_share": {"est": r4(1 - M[:, 1].sum() / tot)},
                   "per_seed": {s: {"validity_tier_share": r4(v[1] / v[0]), "effect_share": r4(v[2] / v[0])}
                                for s, v in per_seed[op].items()}}
    return out


# ------------------------------------------------------------------ main

def build(B: int = B_DEFAULT) -> dict:
    a = part_a(B)
    b = part_b(B)
    if not b.get("available") and OUT.exists():
        b = json.loads(OUT.read_text())["reward_signal"]
    inputs = a.pop("inputs")
    return {"phase": "Paper 3 manuscript preparation (D107); post-hoc, CPU only, $0",
            "status": "post hoc: the pre-registered endpoint of RL-P3b / RL-P4a is VE (G-P4a); every decomposition "
                      "here is descriptive",
            "provenance": {"script": "scripts/paper3_decomposition.py", "inputs": inputs,
                           "estimator": "rl_p3b_analysis.arm_picks / registered bootstrap draws (seed 2026)",
                           "bootstrap_resamples": B, "numpy": np.__version__,
                           "python_used": platform.python_version(),
                           "float_note": "sums use math.fsum and numpy; results do not depend on the Python "
                                         "3.11 / 3.12 change in builtin sum()"},
            "validity_effectiveness": a, "reward_signal": b}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="recompute and compare with the committed JSON")
    ap.add_argument("--B", type=int, default=B_DEFAULT)
    a = ap.parse_args()
    res = build(a.B)
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    if a.check:
        old = json.loads(OUT.read_text())
        new = json.loads(text)
        for o in (old, new):
            o["provenance"].pop("python_used", None)
        if old != new:
            raise SystemExit("decomposition.json differs from a fresh recomputation")
        print("decomposition.json reproduces")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text)
    va = res["validity_effectiveness"]["rl_p4a"]["grpo4_vs_base8"]["hierarchical"]
    print(json.dumps({k: va[k] for k in ("delta_ve_pp", "delta_validity_pp", "delta_effect_given_valid_pp",
                                         "validity_share_of_delta_ve")}, indent=1))


if __name__ == "__main__":
    main()
