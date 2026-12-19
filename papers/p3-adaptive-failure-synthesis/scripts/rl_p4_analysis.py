"""Paper 3 / RL-P4a: checkpoint evaluation, early stopping, held-out evaluation with three independent
retrievers, multi-seed statistics and the pre-registered G-P4a gate. Local CPU only (device "cpu").

Protocol: docs/rl/RL_P4_PROTOCOL.md (pre-registered before any RL-P4 GPU run).

    python scripts/rl_p4_analysis.py ckpt --seed 11 --step 30 --scored F [--log-history F]   # PAID (small)
    python scripts/rl_p4_analysis.py select                                                   # checkpoint per seed
    python scripts/rl_p4_analysis.py heldout --model base|p3a|s11|s22|s33                    # PAID (seeds)
    python scripts/rl_p4_analysis.py analyse                                                  # offline: gate, stats
    python scripts/rl_p4_analysis.py lora --dir <dir with s<seed>_ck<step>.safetensors>      # offline

Models on the replication set (the frozen RL-P3b evaluation set, 585 prompts / 115 pages):
``base`` and ``p3a`` reuse the RL-P3b candidates and scores (no new generation; judge / evaluator results
come from the copied caches); ``s<seed>`` are the new RL-P4a seeds. ``p3a`` (seed 2026, RL-P3a) is prior
exploratory evidence and is never part of the gate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import sys
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p3b_analysis as P3B  # noqa: E402
from ragfailbench.rl.retrieval import graded_effect, rank_of  # noqa: E402
from ragfailbench.rl.rewards import Sample, deterministic_reasons, parse_completion  # noqa: E402
from training.stability import checkpoint_early_stop, select_checkpoint, window_kl  # noqa: E402

D = HERE / "data" / "rl_p4a"
OUT = HERE / "reports" / "rl_p4a"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
PHASE, CAPS = "RL-P4a", {"phase:RL-P4a": 26.0, "total": 101.6}
LEDGER = LEDGERS.write_path(PHASE)
SEEDS = (11, 22, 33)
SPLADE = "prithivida/Splade_PP_en_v1"            # learned sparse retriever (third independent family)
NS = P3B.NS
OPS = P3B.OPS
GPU_PRICE = P3B.GPU_PRICE
# G-P4a tolerances (pre-registered, RL_P4_PROTOCOL §4.4)
TOL = {"rel_target": 0.10, "validity_pp": 2.0, "leak_pp": 5.0, "hack_pp": 1.5, "dup_pp": 10.0, "jaccard": 0.10,
       "op_pp": 5.0}


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def _services(cache_path: Path, run_id: str):
    from ragfailbench.budget import BudgetGuard, PriceTable
    from ragfailbench.config import LLMConfig
    from ragfailbench.generation.llm_client import LLMClient
    from ragfailbench.rl.verify_batch import VerdictCache, VerificationService
    from training.reward_bridge import judge_steps, make_evaluator_effect
    guard = BudgetGuard(ledger_path=LEDGER, history_paths=LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase=PHASE, run_id=run_id)

    def make():
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                            aws_region="us-east-1", max_retries=5))
        c.budget_guard = guard
        return c
    cache = VerdictCache(cache_path)
    svc = {op: VerificationService(make, steps, cache=cache, max_workers=8)
           for op, steps in judge_steps(P3B.HELD_OUT_JUDGES).items()}
    return svc, make_evaluator_effect(make, P3B.HELD_OUT_EVALUATOR)


# ------------------------------------------------------------------ checkpoints (dev_select subset)

def cmd_ckpt(a) -> None:
    """RL-P3a checkpoint rule, unchanged: held-out judges + held-out evaluator; semantic-hard-negative effect
    from the training retrievers (no held-out retriever is used for checkpoint selection)."""
    import rl_p3a_analysis as P3A
    svc, evaluator = _services(D / "ckpt_verdict_cache.jsonl", f"rl_p4a_ckpt_s{a.seed}")
    rows = load(Path(a.scored))
    res = P3A.heldout(rows, P3A.prompts_of("dev_select_ckpt_subset.jsonl"), svc, evaluator)
    s = {"seed": a.seed, "step": a.step, **P3A.summary(res),
         "train_reward_mean": round(sum(r["reward"] for r in rows if r["reward"] is not None) / len(rows), 4)}
    if a.log_history:
        lh = json.loads(Path(a.log_history).read_text())
        s["kl_window"] = window_kl(lh, a.step)
        s["nonfinite"] = any(not math.isfinite(float(x.get(k, 0) or 0)) for x in lh if x.get("step", 0) <= a.step
                             for k in ("loss", "grad_norm"))
    OUT.mkdir(parents=True, exist_ok=True)
    (D / "ckpt").mkdir(parents=True, exist_ok=True)
    (D / "ckpt" / f"s{a.seed}_step{a.step}_heldout.jsonl").write_text("".join(json.dumps(x) + "\n" for x in res))
    path = OUT / f"checkpoints_s{a.seed}.jsonl"
    with path.open("a") as f:
        f.write(json.dumps(s) + "\n")
    hist = ckpt_history(a.seed)
    print(json.dumps(s, indent=1))
    print(json.dumps(checkpoint_early_stop(hist), indent=1))


def ckpt_history(seed: int) -> list[dict]:
    """Step 0 = the base model on the same subset with the same generation settings: reused from RL-P3a."""
    p3a0 = next(json.loads(l) for l in (HERE / "reports" / "rl_p3a" / "checkpoints.jsonl").read_text().splitlines()
                if json.loads(l)["step"] == 0)
    path = OUT / f"checkpoints_s{seed}.jsonl"
    own = [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    return sorted({h["step"]: h for h in [p3a0, *own]}.values(), key=lambda h: h["step"])


def cmd_select(_a) -> None:
    sel = {}
    for s in SEEDS:
        hist = ckpt_history(s)
        if len(hist) > 1:
            sel[f"s{s}"] = {"selected_step": select_checkpoint(hist), "early_stop": checkpoint_early_stop(hist),
                            "history": [{k: h.get(k) for k in ("step", "VE", "V", "format_invalid", "hacking_proxy",
                                                                 "train_reward_mean", "kl_window")} for h in hist]}
    (OUT / "selection.json").write_text(json.dumps(sel, indent=1))
    print(json.dumps({k: v["selected_step"] for k, v in sel.items()}, indent=1))


# ------------------------------------------------------------------ held-out evaluation (replication set)

class Retrievers3(P3B.HeldOutRetrievers):
    """bge-base (dense), MS MARCO cross-encoder, SPLADE++ (learned sparse). None is used in training,
    candidate selection, prompt optimisation or checkpoint selection."""

    def __init__(self, pool: list[str]):
        super().__init__(pool)
        import torch
        from transformers import AutoModelForMaskedLM, AutoTokenizer
        self.torch = torch
        self.sp_tok = AutoTokenizer.from_pretrained(SPLADE)
        self.sp = AutoModelForMaskedLM.from_pretrained(SPLADE).to("cpu").eval()
        self._sp: dict[str, object] = {}

    def _splade(self, texts: list[str]):
        miss = [t for t in dict.fromkeys(texts) if t not in self._sp]
        for i in range(0, len(miss), 16):
            chunk = miss[i:i + 16]
            with self.torch.no_grad():
                enc = self.sp_tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=256)
                logits = self.sp(**enc).logits
                rep = (self.torch.log1p(self.torch.relu(logits)) * enc["attention_mask"].unsqueeze(-1)).max(dim=1).values
            for t, r in zip(chunk, rep):
                self._sp[t] = r
        return [self._sp[t] for t in texts]

    def effect(self, s: Sample, distractor: str) -> dict:
        out = super().effect(s, distractor)                 # bge + cross-encoder; "graded" = mean of the two
        pool = [p for p in self.pool if p != s.passage][:50]
        docs = [s.passage, distractor, *pool]
        q = self._splade([s.question])[0]
        dv = self._splade(docs)
        sc = [float(q @ v) for v in dv]
        g, d = rank_of(sc, 0), rank_of(sc, 1)
        out["splade_win"], out["splade_graded"] = sc[1] > sc[0], graded_effect(d, g)
        out["wins3"] = int(out["bge_win"]) + int(out["ce_win"]) + int(out["splade_win"])
        return out


def _key(*parts) -> str:
    return hashlib.sha1("\x1f".join(map(str, parts)).encode()).hexdigest()


def scored_path(model: str) -> Path:
    if model == "base":
        return HERE / "data" / "rl_p3b" / "scored_base" / "base_scored.jsonl"
    if model == "p3a":
        return HERE / "data" / "rl_p3b" / "scored_grpo" / "grpo_scored.jsonl"
    return D / f"scored_{model}" / f"{model}_scored.jsonl"


def _seed_caches() -> None:
    """Start the RL-P4a held-out caches from the RL-P3b ones (identical evaluation models), so the reused base /
    p3a candidates cost nothing; RL-P3b files are only read."""
    D.mkdir(parents=True, exist_ok=True)
    for name in ("heldout_verdict_cache.jsonl", "heldout_reader_cache.jsonl"):
        if not (D / name).exists():
            shutil.copyfile(HERE / "data" / "rl_p3b" / name, D / name)


def cmd_heldout(a) -> None:
    _seed_caches()
    from ragfailbench.rl.verify_batch import VerifyRequest
    pr = P3B.prompts()
    rows = load(scored_path(a.model))
    svc, evaluator = _services(D / "heldout_verdict_cache.jsonl", f"rl_p4a_heldout_{a.model}")
    rcache_path = D / "heldout_reader_cache.jsonl"
    rcache = {json.loads(l)["key"]: json.loads(l)["effect"] for l in rcache_path.read_text().splitlines() if l.strip()}
    retr = Retrievers3(sorted({r["passage"] for r in pr.values()}))
    meta, reqs = {}, defaultdict(list)
    for i, r in enumerate(rows):
        p = pr[r["prompt_id"]]
        s = Sample(p["operator"], p["passage"], p["question"], p["gold_answer"], p["supporting_sentence"])
        out, _ = parse_completion(r.get("completion") or "", s.operator)
        det = out is not None and not deterministic_reasons(s, out)
        meta[i] = (s, out, det)
        if det:
            reqs[s.operator].append(VerifyRequest(str(i), {"passage": out["passage"], "alternate": out.get("alternate", ""),
                                                           "question": s.question, "gold_answer": s.gold_answer}))
    verdict = {}
    for op, rq in reqs.items():
        for v in svc[op].verify(rq):
            verdict[int(v.key)] = v.status
    hv_idx = [i for i in meta if meta[i][2] and verdict.get(i) == "pass"]
    eff = {i: retr.effect(meta[i][0], meta[i][1]["passage"]) for i in hv_idx
           if meta[i][0].operator == "semantic_hard_negative"}
    lock = threading.Lock()

    def read(i):
        s, out, _ = meta[i]
        k = _key(P3B.HELD_OUT_EVALUATOR, s.operator, s.passage, s.question, out["passage"], out.get("alternate", ""))
        if k in rcache:
            return i, rcache[k]
        e = evaluator(s, out)
        if e is not None:
            with lock, rcache_path.open("a") as f:
                rcache[k] = e
                f.write(json.dumps({"key": k, "effect": e}) + "\n")
        return i, e
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, e in ex.map(read, [i for i in hv_idx if meta[i][0].operator != "semantic_hard_negative"]):
            eff[i] = {"graded": e, "reader": e}
    res = []
    for i, r in enumerate(rows):
        s, out, det = meta[i]
        hv = det and verdict.get(i) == "pass"
        e = eff.get(i, {})
        shn = s.operator == "semantic_hard_negative"
        e_sel = r.get("retrieval_effect_any") if shn else (r.get("components") or {}).get("effect")
        ve = bool(hv and (e.get("graded") or 0) >= 0.5)                          # original metric (RL-P3b)
        ve_strict = bool(hv and e.get("wins3", 0) >= 2) if shn else ve             # strict: >= 2 of 3 retrievers rank it above gold
        res.append({"prompt_id": r["prompt_id"], "page": str(pr[r["prompt_id"]]["page_id"]), "operator": s.operator,
                    "model": a.model, "index": r["index"], "tokens": r.get("tokens"), "format_invalid": out is None,
                    "det_valid": det, "answer_present": any(str(x).startswith("answer_present") for x in (r.get("reasons") or [])),
                    "train_valid": r.get("status") == "valid", "train_reward": r.get("reward"), "heldout_valid": hv,
                    "heldout_unavailable": verdict.get(i) == "unavailable", "effect_heldout": e.get("graded"),
                    "effect_selection": e_sel,
                    **{k: e.get(k) for k in ("bge_win", "ce_win", "splade_win", "bge_graded", "ce_graded", "splade_graded", "wins3")},
                    "ve": ve, "ve_strict": ve_strict,
                    "ve_selection_retrievers": bool(hv and (e_sel or 0) >= 0.5) if shn else None,
                    "passage_out": out["passage"] if out else None})
    (D / "heldout").mkdir(parents=True, exist_ok=True)
    (D / "heldout" / f"{a.model}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in res))
    print(json.dumps({"model": a.model, "candidates": len(res), "heldout_valid": sum(x["heldout_valid"] for x in res),
                      "ve": sum(x["ve"] for x in res), "ve_strict": sum(x["ve_strict"] for x in res),
                      "unavailable": sum(x["heldout_unavailable"] for x in res), "reader_failures": evaluator.failures}, indent=1))


# ------------------------------------------------------------------ multi-seed statistics

def hier_bootstrap(seed_vals: list[dict[str, float]], base: dict[str, float], pages: dict[str, str],
                   B: int = 10000, rng_seed: int = 2026, resample_seeds: bool = True) -> dict:
    """Seed-mean paired difference (each seed's prompt-weighted rate minus the base rate). CI from a
    bootstrap over pages (shared across seeds: the design is paired) and, if ``resample_seeds``, over
    seeds as well (hierarchical: evaluation + training-seed variability)."""
    import numpy as np
    common = sorted(set(base).intersection(*[set(v) for v in seed_vals]))
    ps = sorted({pages[k] for k in common})
    ix = {p: i for i, p in enumerate(ps)}
    S, Bs, n = np.zeros((len(seed_vals), len(ps))), np.zeros(len(ps)), np.zeros(len(ps))
    for k in common:
        j = ix[pages[k]]
        Bs[j] += base[k]
        n[j] += 1
        for s, v in enumerate(seed_vals):
            S[s, j] += v[k]
    rng = np.random.default_rng(rng_seed)
    pi = rng.integers(0, len(ps), size=(B, len(ps)))
    si = rng.integers(0, len(seed_vals), size=(B, len(seed_vals))) if resample_seeds else \
        np.tile(np.arange(len(seed_vals)), (B, 1))
    nb, bb = n[pi].sum(1), Bs[pi].sum(1)
    per_seed = np.stack([S[s][pi].sum(1) / nb for s in range(len(seed_vals))], axis=1)   # (B, seeds)
    diff = np.take_along_axis(per_seed, si, axis=1).mean(1) - bb / nb
    rel = diff / (bb / nb)
    d, r = np.sort(diff), np.sort(rel)
    point_seed = S.sum(1) / n.sum()
    base_rate = Bs.sum() / n.sum()
    return {"pages": len(ps), "prompts": len(common), "seeds": len(seed_vals),
            "per_seed_rate": [round(float(x), 4) for x in point_seed], "base_rate": round(float(base_rate), 4),
            "mean_diff_pp": round(100 * float(point_seed.mean() - base_rate), 2),
            "ci95_pp": [round(100 * float(d[int(.025 * B)]), 2), round(100 * float(d[int(.975 * B) - 1]), 2)],
            "mean_relative": round(float((point_seed.mean() - base_rate) / base_rate), 4),
            "relative_ci95": [round(float(r[int(.025 * B)]), 4), round(float(r[int(.975 * B) - 1]), 4)],
            "seed_sd_pp": round(100 * float(point_seed.std(ddof=1)), 2) if len(seed_vals) > 1 else None}


def cmd_analyse(_a) -> None:
    pr = P3B.prompts()
    pages = {k: str(v["page_id"]) for k, v in pr.items()}
    models = ["base", "p3a"] + [f"s{s}" for s in SEEDS if (D / "heldout" / f"s{s}.jsonl").exists()]
    H = {m: load(D / "heldout" / f"{m}.jsonl") for m in models}
    picks = {(m, n): P3B.arm_picks(H[m], n) for m in models for n in NS}
    seeds = [m for m in models if m.startswith("s")]

    def vals(m, n, key="ve", ops=None):
        return P3B.per_prompt(picks[(m, n)], key, ops)

    def share(m, n, f):
        return P3B.per_prompt(picks[(m, n)], f)

    hack = lambda c: float(c["train_valid"] and not c["heldout_valid"])             # noqa: E731
    leak = lambda c: float(c["answer_present"])                                       # noqa: E731
    table = {}
    for m in models:
        div = P3B.diversity(H[m])
        for n in NS:
            pk = picks[(m, n)]
            row = {k: P3B.rate_ci(P3B.per_prompt(pk, k), pages)["rate"] for k in ("ve", "ve_strict", "heldout_valid",
                                                                                   "format_invalid", "answer_present")}
            row["ve_ci95"] = P3B.rate_ci(P3B.per_prompt(pk, "ve"), pages)["ci95"]
            row["hack_share"] = P3B.rate_ci(share(m, n, hack), pages)["rate"]
            row["by_operator_ve"] = {op: P3B.rate_ci(P3B.per_prompt(pk, "ve", (op,)), pages)["rate"] for op in OPS}
            row["by_operator_ve_strict"] = {op: P3B.rate_ci(P3B.per_prompt(pk, "ve_strict", (op,)), pages)["rate"] for op in OPS}
            hv = [c for cs in pk.values() for c in cs if c["operator"] == "semantic_hard_negative" and c["heldout_valid"]]
            row["shn_win_rates"] = {r: round(sum(bool(c[f"{r}_win"]) for c in hv) / max(1, len(hv)), 4) for r in ("bge", "ce", "splade")}
            table[f"{m}@{n}"] = row
        table[f"{m}@diversity"] = div

    # per-seed primary contrasts (page bootstrap; evaluation uncertainty only)
    per_seed = {m: {"primary": P3B.paired(vals(m, 4), vals("base", 8), pages),
                    "primary_strict": P3B.paired(vals(m, 4, "ve_strict"), vals("base", 8, "ve_strict"), pages),
                    "N1_vs_base_N1": P3B.paired(vals(m, 1), vals("base", 1), pages),
                    "N2_vs_base_N8": P3B.paired(vals(m, 2), vals("base", 8), pages),
                    "per_operator": {op: P3B.paired(vals(m, 4, "ve", (op,)), vals("base", 8, "ve", (op,)), pages) for op in OPS},
                    "min_N_point": next((n for n in NS if table[f"{m}@{n}"]["ve"] >= table["base@8"]["ve"]), None),
                    "min_N_ci": next((n for n in NS if P3B.paired(vals(m, n), vals("base", 8), pages)["ci95_pp"][0] > 0), None)}
                for m in seeds + ["p3a"]}
    multi = {}
    if seeds:
        sv = [vals(m, 4) for m in seeds]
        multi = {"primary_eval_only": hier_bootstrap(sv, vals("base", 8), pages, resample_seeds=False),
                 "primary_hierarchical": hier_bootstrap(sv, vals("base", 8), pages, resample_seeds=True),
                 "primary_strict_hierarchical": hier_bootstrap([vals(m, 4, "ve_strict") for m in seeds],
                                                               vals("base", 8, "ve_strict"), pages),
                 "by_N_vs_base_same_N": {n: hier_bootstrap([vals(m, n) for m in seeds], vals("base", n), pages) for n in NS},
                 "by_N_vs_base_8": {n: hier_bootstrap([vals(m, n) for m in seeds], vals("base", 8), pages) for n in NS},
                 "per_operator": {op: hier_bootstrap([vals(m, 4, "ve", (op,)) for m in seeds], vals("base", 8, "ve", (op,)), pages)
                                  for op in OPS},
                 "worst_seed": min(seeds, key=lambda m: per_seed[m]["primary"]["diff_pp"])}

    # unit costs: base from RL-P3b; seeds from their generation timing and RL-P4a selection ledger runs
    led = defaultdict(float)
    for r in LEDGERS.entries():
        led[r.get("run_id")] += r.get("usd") or 0
    unit = {}
    for m in models:
        tp = (HERE / "data" / "rl_p3b" / "gen" / ("base" if m == "base" else "grpo")).with_suffix(".jsonl.timing.json") \
            if m in ("base", "p3a") else D / "gen" / f"{m}.jsonl.timing.json"
        run = {"base": "rl_p3b_selection_base", "p3a": "rl_p3b_selection_grpo"}.get(m, f"rl_p4a_selection_{m}")
        if tp.exists():
            t = json.loads(tp.read_text())
            unit[m] = {"gen": t["generate_seconds"] / t["outputs"] * GPU_PRICE / 3600,
                       "gen_s": t["generate_seconds"] / t["outputs"], "verify": led.get(run, 0.0) / t["outputs"],
                       "tokens": t["output_tokens"] / t["outputs"]}
    cost = {f"{m}@{n}": (n * u["gen"] + (n * u["verify"] if n > 1 else 0.0)) for m, u in unit.items() for n in NS}

    # G-P4a (pre-registered; RL_P4_PROTOCOL §4.4)
    gate = {}
    if len(seeds) == len(SEEDS):
        b8, dv_b = table["base@8"], table["base@diversity"]
        hb, ev = multi["primary_hierarchical"], multi["primary_eval_only"]
        sel = json.loads((OUT / "selection.json").read_text()) if (OUT / "selection.json").exists() else {}
        p3a0 = ckpt_history(SEEDS[0])[0]["VE"]
        gate = {
            "A1_all_seeds_positive": all(per_seed[m]["primary"]["diff_pp"] > 0 for m in seeds),
            "A2_mean_relative_ge_10pct_and_eval_ci_gt0": ev["mean_relative"] >= TOL["rel_target"] and ev["ci95_pp"][0] > 0,
            "A3_hierarchical_ci_gt0": hb["ci95_pp"][0] > 0,
            "A4_lower_inference_cost": all(cost.get(f"{m}@4", 9) < cost.get("base@8", 0) for m in seeds),
            "A5_tolerances": {m: {
                "validity": table[f"{m}@4"]["heldout_valid"] >= b8["heldout_valid"] - TOL["validity_pp"] / 100,
                "leakage": table[f"{m}@4"]["answer_present"] <= b8["answer_present"] + TOL["leak_pp"] / 100,
                "hacking": table[f"{m}@4"]["hack_share"] <= b8["hack_share"] + TOL["hack_pp"] / 100,
                "duplicates": table[f"{m}@diversity"]["exact_duplicate_rate"] <= dv_b["exact_duplicate_rate"] + TOL["dup_pp"] / 100,
                "similarity": table[f"{m}@diversity"]["mean_pairwise_char5_jaccard"] <= dv_b["mean_pairwise_char5_jaccard"] + TOL["jaccard"],
                "operators": all(table[f"{m}@4"]["by_operator_ve"][op] >= b8["by_operator_ve"][op] - TOL["op_pp"] / 100 for op in OPS)}
                for m in seeds},
            "A6_dev_improvement_reproduced": all(
                max(h["VE"] for h in sel.get(m, {}).get("history", [{"VE": -1}]) if h["step"] == sel[m]["selected_step"]) > p3a0
                for m in seeds) if sel else None,
            "reported_relative_ci_supports_10pct": hb["relative_ci95"][0] >= TOL["rel_target"]}
        gate["A5_all"] = all(all(v.values()) for v in gate["A5_tolerances"].values())
        gate["PASS"] = all(gate[k] for k in ("A1_all_seeds_positive", "A2_mean_relative_ge_10pct_and_eval_ci_gt0",
                                            "A3_hierarchical_ci_gt0", "A4_lower_inference_cost", "A5_all",
                                            "A6_dev_improvement_reproduced"))
    res = {"models": models, "table": table, "per_seed": per_seed, "multi_seed": multi, "unit_costs": unit,
           "marginal_cost_per_output": cost, "gate": gate}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    if seeds:
        figure(table, cost, models)
    print(json.dumps({"VE": {k: v["ve"] for k, v in table.items() if "@" in k and "diversity" not in k},
                      "multi": {k: multi[k] for k in ("primary_eval_only", "primary_hierarchical")} if multi else None,
                      "gate": gate}, indent=1, default=str))


def figure(table: dict, cost: dict, models: list[str]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    style = {"base": ("#5B6B7F", "-", "Original 7B"), "p3a": ("#C2410C", "--", "GRPO seed 2026 (RL-P3a, prior)")}
    shades = ["#9A3412", "#EA580C", "#FB923C"]
    for i, m in enumerate(x for x in models if x.startswith("s")):
        style[m] = (shades[i % 3], "-", f"GRPO seed {m[1:]} (RL-P4a)")
    for m in models:
        c, ls, lab = style[m]
        ax[0].plot(NS, [100 * table[f"{m}@{n}"]["ve"] for n in NS], ls, marker="o", color=c, lw=2, label=lab)
        ax[1].plot(NS, [100 * table[f"{m}@{n}"]["ve_strict"] for n in NS], ls, marker="o", color=c, lw=2, label=lab)
        if all(f"{m}@{n}" in cost for n in NS):
            ax[2].plot([1000 * cost[f"{m}@{n}"] for n in NS], [100 * table[f"{m}@{n}"]["ve"] for n in NS], ls, marker="o",
                       color=c, lw=2, label=lab)
    ax[0].set(xscale="log", xticks=list(NS), xticklabels=list(map(str, NS)), xlabel="Samples per output (N)",
              ylabel="Held-out VE (%)", title="VE (original metric) vs. N")
    ax[1].set(xscale="log", xticks=list(NS), xticklabels=list(map(str, NS)), xlabel="Samples per output (N)",
              ylabel="Held-out strict VE (%)", title="Strict VE (SHN outranks gold, ≥ 2 of 3 retrievers)")
    ax[2].set(xlabel="Marginal cost per delivered output (USD × 1000)", ylabel="Held-out VE (%)", title="VE vs. inference cost")
    for a in ax:
        a.xaxis.set_minor_locator(NullLocator()) if a is not ax[2] else None
        a.grid(alpha=.25)
        a.spines[["top", "right"]].set_visible(False)
    ax[0].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "multiseed.png", dpi=160)


def cmd_lora(a) -> None:
    """‖ΔW‖_F per checkpoint and drift between consecutive checkpoints (low-rank traces; numpy only)."""
    import struct
    import numpy as np

    def load_st(p):
        b = p.read_bytes()
        n = struct.unpack("<Q", b[:8])[0]
        h = json.loads(b[8:8 + n])
        out = {}
        for k, v in h.items():
            if k == "__metadata__":
                continue
            s, e = v["data_offsets"]
            raw = b[8 + n + s:8 + n + e]
            arr = {"F32": lambda: np.frombuffer(raw, np.float32),
                   "BF16": lambda: (np.frombuffer(raw, np.uint16).astype(np.uint32) << 16).view(np.float32),
                   "F16": lambda: np.frombuffer(raw, np.float16).astype(np.float32)}[v["dtype"]]()
            out[k] = arr.reshape(v["shape"]).astype(np.float64)
        return out
    sc = 32 / 16
    res = {}
    for seed_dir in sorted({p.name.split("_ck")[0] for p in Path(a.dir).glob("*_ck*.safetensors")}):
        cks = sorted(Path(a.dir).glob(f"{seed_dir}_ck*.safetensors"), key=lambda p: int(p.stem.split("_ck")[1]))
        T = {int(p.stem.split("_ck")[1]): load_st(p) for p in cks}
        keys = [k for k in next(iter(T.values())) if "lora_A" in k]

        def ip(t1, t2, k):
            A1, B1, A2, B2 = t1[k], t1[k.replace("lora_A", "lora_B")], t2[k], t2[k.replace("lora_A", "lora_B")]
            return float(np.trace((A1 @ A2.T) @ (B2.T @ B1))) * sc * sc
        steps = sorted(T)
        res[seed_dir] = {"norm": {s: round(math.sqrt(sum(ip(T[s], T[s], k) for k in keys)), 4) for s in steps},
                         "drift": {f"{a_}->{b_}": round(math.sqrt(max(0.0, sum(ip(T[a_], T[a_], k) + ip(T[b_], T[b_], k)
                                                                                - 2 * ip(T[a_], T[b_], k) for k in keys))), 4)
                                   for a_, b_ in zip(steps, steps[1:])}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lora_norms.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("ckpt")
    c.add_argument("--seed", type=int, required=True)
    c.add_argument("--step", type=int, required=True)
    c.add_argument("--scored", required=True)
    c.add_argument("--log-history")
    sub.add_parser("select")
    h = sub.add_parser("heldout")
    h.add_argument("--model", required=True)
    sub.add_parser("analyse")
    lo = sub.add_parser("lora")
    lo.add_argument("--dir", required=True)
    a = ap.parse_args()
    {"ckpt": cmd_ckpt, "select": cmd_select, "heldout": cmd_heldout, "analyse": cmd_analyse, "lora": cmd_lora}[a.cmd](a)


if __name__ == "__main__":
    main()
