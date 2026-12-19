"""Paper 3 / RL-P3b: held-out evaluation, best-of-N arms, statistics, cost / latency / Pareto analysis.

Runs locally on CPU (venv with torch + sentence-transformers, device fixed to "cpu"; local GPUs are
never used). Protocol: docs/rl/RL_P3B_PROTOCOL.md (pre-registered).

    python scripts/rl_p3b_analysis.py heldout --model base      # PAID (held-out judges / evaluator)
    python scripts/rl_p3b_analysis.py heldout --model grpo
    python scripts/rl_p3b_analysis.py analyse                   # offline: arms, stats, costs, figures

Inputs (data/rl_p3b/): eval_prompts_B00.jsonl; gen/{base,grpo}.jsonl (+ .timing.json);
scored_{base,grpo}/{base,grpo}_scored.jsonl (+ .summary.json): candidates scored with the RL-P3a training
reward (the *selection* signal). Held-out results never enter selection: ``pick`` reads only the
training reward and training validity of the scored candidates.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
for p in (REPO / "src", HERE):
    sys.path.insert(0, str(p))

from ragfailbench.rl.retrieval import graded_effect, rank_of  # noqa: E402
from ragfailbench.rl.rewards import Sample, deterministic_reasons, parse_completion  # noqa: E402
from ragfailbench.utils import char_ngrams  # noqa: E402

D = HERE / "data" / "rl_p3b"
OUT = HERE / "reports" / "rl_p3b"
from ragfailbench.budget import PhaseLedgers  # noqa: E402
LEDGERS = PhaseLedgers(HERE / "data")    # frozen cost_ledger.jsonl + data/ledger/<phase>.jsonl (D079)
LEDGER = LEDGERS.write_path("RL-P3b")
PRICES = HERE / "configs" / "bedrock_prices_us-east-1_2026-12-06.json"
HELD_OUT_JUDGES, HELD_OUT_EVALUATOR = ["mistral-large-3", "glm-4.7"], "llama"
HELD_OUT_DENSE = ("BAAI/bge-base-en-v1.5", "Represent this sentence for searching relevant passages: ")
HELD_OUT_CROSS = "cross-encoder/ms-marco-MiniLM-L-6-v2"
CAPS = {"phase:RL-P3b": 10.0}
GPU_PRICE = 1.861                    # g6e.xlarge on demand, us-east-1
TRAINING_COST = 4.94                 # RL-P3a GRPO training: GPU $3.486 + training verification $1.454 (RL_P3A_REPORT §2)
NS = (1, 2, 4, 8)
ARMS = {"B00": ("base", 1), "B01": ("base", 2), "B02": ("base", 4), "B03": ("base", 8),
        "B04": ("grpo", 1), "B05": ("grpo", 2), "B06": ("grpo", 4), "B07": ("grpo", 8)}
OPS = ("semantic_hard_negative", "partial_evidence", "conflict_evidence")


def load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def prompts() -> dict[str, dict]:
    return {r["prompt_id"]: r for r in load(D / "eval_prompts_B00.jsonl")}


# ------------------------------------------------------------------ held-out retrievers (CPU)

class HeldOutRetrievers:
    """bge-base-en-v1.5 (dense bi-encoder) and an MS MARCO cross-encoder: neither is used in GRPO
    training or candidate selection (BM25 + e5-small-v2). Same pool construction as the reward."""

    def __init__(self, pool: list[str]):
        from sentence_transformers import CrossEncoder, SentenceTransformer
        self.pool = pool
        self.bi = SentenceTransformer(HELD_OUT_DENSE[0], device="cpu")
        self.ce = CrossEncoder(HELD_OUT_CROSS, device="cpu")
        self._vec: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def _embed(self, texts: list[str]) -> list[list[float]]:
        miss = [t for t in dict.fromkeys(texts) if t not in self._vec]
        if miss:
            vs = self.bi.encode(miss, normalize_embeddings=True, batch_size=32).tolist()
            with self._lock:
                self._vec.update(zip(miss, vs))
        return [self._vec[t] for t in texts]

    def effect(self, s: Sample, distractor: str) -> dict:
        pool = [p for p in self.pool if p != s.passage][:50]
        docs = [s.passage, distractor, *pool]
        q = self.bi.encode([HELD_OUT_DENSE[1] + s.question], normalize_embeddings=True).tolist()[0]
        dv = self._embed(docs)
        dense = [sum(a * b for a, b in zip(q, v)) for v in dv]
        cross = [float(x) for x in self.ce.predict([(s.question, d) for d in docs], batch_size=64)]
        out = {}
        for name, sc in (("bge", dense), ("ce", cross)):
            g, d = rank_of(sc, 0), rank_of(sc, 1)
            out[f"{name}_win"] = sc[1] > sc[0]
            out[f"{name}_graded"] = graded_effect(d, g)
        out["graded"] = (out["bge_graded"] + out["ce_graded"]) / 2
        return out


# ------------------------------------------------------------------ held-out evaluation (paid)

def _key(*parts) -> str:
    return hashlib.sha1("\x1f".join(map(str, parts)).encode()).hexdigest()


def cmd_heldout(a) -> None:
    from ragfailbench.budget import BudgetGuard, PriceTable
    from ragfailbench.config import LLMConfig
    from ragfailbench.generation.llm_client import LLMClient
    from ragfailbench.rl.verify_batch import VerdictCache, VerificationService, VerifyRequest
    from training.reward_bridge import judge_steps, make_evaluator_effect

    pr = prompts()
    rows = load(D / f"scored_{a.model}" / f"{a.model}_scored.jsonl")
    guard = BudgetGuard(ledger_path=LEDGER, history_paths=LEDGERS.read_paths(), prices=PriceTable.from_json(PRICES), caps=CAPS, phase="RL-P3b",
                        run_id=f"rl_p3b_heldout_{a.model}")

    def make():
        c = LLMClient.from_config(LLMConfig(backend="bedrock_runtime", aws_profile="research-admin",
                                            aws_region="us-east-1", max_retries=5))
        c.budget_guard = guard
        return c
    cache = VerdictCache(D / "heldout_verdict_cache.jsonl")
    svc = {op: VerificationService(make, steps, cache=cache, max_workers=8) for op, steps in judge_steps(HELD_OUT_JUDGES).items()}
    evaluator = make_evaluator_effect(make, HELD_OUT_EVALUATOR)
    rcache_path = D / "heldout_reader_cache.jsonl"
    rcache = {json.loads(l)["key"]: json.loads(l)["effect"] for l in rcache_path.read_text().splitlines()} \
        if rcache_path.exists() else {}
    pool = sorted({r["passage"] for r in pr.values()})
    retr = HeldOutRetrievers(pool)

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
    # behavioural effects: retrievers (CPU, sequential) and evaluator (Bedrock, cached, parallel)
    eff = {}
    for i in hv_idx:
        s, out, _ = meta[i]
        if s.operator == "semantic_hard_negative":
            eff[i] = retr.effect(s, out["passage"])
    lock = threading.Lock()

    def read(i):
        s, out, _ = meta[i]
        k = _key(HELD_OUT_EVALUATOR, s.operator, s.passage, s.question, out["passage"], out.get("alternate", ""))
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
        p = pr[r["prompt_id"]]
        hv = det and verdict.get(i) == "pass"
        e = eff.get(i, {})
        e_ho = e.get("graded")
        e_sel = r.get("retrieval_effect_any") if s.operator == "semantic_hard_negative" else \
            (r.get("components") or {}).get("effect")
        res.append({"prompt_id": r["prompt_id"], "page": str(p["page_id"]), "operator": s.operator, "model": a.model,
                    "index": r["index"], "tokens": r.get("tokens"), "format_invalid": out is None, "det_valid": det,
                    "answer_present": any(str(x).startswith("answer_present") for x in (r.get("reasons") or [])),
                    "train_valid": r.get("status") == "valid", "train_reward": r.get("reward"),
                    "heldout_valid": hv, "heldout_unavailable": verdict.get(i) == "unavailable",
                    "effect_heldout": e_ho, "effect_selection": e_sel,
                    **{k: e.get(k) for k in ("bge_win", "ce_win", "bge_graded", "ce_graded")},
                    "ve": bool(hv and (e_ho or 0) >= 0.5),
                    "ve_selection_retrievers": bool(hv and (e_sel or 0) >= 0.5) if s.operator == "semantic_hard_negative" else None,
                    "passage_out": out["passage"] if out else None})
    (D / "heldout").mkdir(parents=True, exist_ok=True)
    (D / "heldout" / f"{a.model}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in res))
    print(json.dumps({"model": a.model, "candidates": len(res), "heldout_valid": sum(x["heldout_valid"] for x in res),
                      "ve": sum(x["ve"] for x in res), "unavailable": sum(x["heldout_unavailable"] for x in res),
                      "reader_calls": evaluator.calls, "reader_failures": evaluator.failures}, indent=1))


# ------------------------------------------------------------------ best-of-N (selection: training reward only)

def pick(cands: list[dict]) -> dict:
    """Highest training reward among training-valid candidates, ties by index; none valid -> the
    lowest-index candidate (its output is delivered and evaluated as is). Uses no held-out field."""
    valid = [c for c in cands if c["train_valid"] and c["train_reward"] is not None]
    return sorted(valid, key=lambda c: (-c["train_reward"], c["index"]))[0] if valid else min(cands, key=lambda c: c["index"])


def arm_picks(rows: list[dict], n: int, nested: bool = False) -> dict[str, list[dict]]:
    """Per prompt: the picks of the disjoint blocks {0..n-1}, {n..2n-1}, ... of the 8 candidates
    (primary estimator; blocks are nested across N), or of block 0 only (nested-prefix sensitivity)."""
    by = defaultdict(list)
    for r in rows:
        by[r["prompt_id"]].append(r)
    out = {}
    for pid, cs in by.items():
        cs = sorted(cs, key=lambda c: c["index"])
        blocks = [cs[b:b + n] for b in range(0, len(cs), n)]
        out[pid] = [pick(blocks[0])] if nested else [pick(b) for b in blocks]
    return out


def per_prompt(picks: dict[str, list[dict]], key, ops=None) -> dict[str, float]:
    f = key if callable(key) else (lambda c: float(bool(c[key])))
    return {pid: sum(f(c) for c in cs) / len(cs) for pid, cs in picks.items()
            if ops is None or cs[0]["operator"] in ops}


# ------------------------------------------------------------------ statistics (page-clustered)

def _page_arrays(vals: dict[str, float], pages: dict[str, str]):
    import numpy as np
    ps = sorted({pages[k] for k in vals})
    idx = {p: i for i, p in enumerate(ps)}
    s, n = np.zeros(len(ps)), np.zeros(len(ps))
    for k, v in vals.items():
        s[idx[pages[k]]] += v
        n[idx[pages[k]]] += 1
    return ps, s, n


def rate_ci(vals: dict[str, float], pages: dict[str, str], B: int = 10000, seed: int = 2026) -> dict:
    import numpy as np
    _, s, n = _page_arrays(vals, pages)
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(s), size=(B, len(s)))
    bs = np.sort(s[ix].sum(1) / n[ix].sum(1))
    return {"rate": round(float(s.sum() / n.sum()), 4), "ci95": [round(float(bs[int(.025 * B)]), 4), round(float(bs[int(.975 * B) - 1]), 4)],
            "prompts": int(n.sum()), "pages": len(s)}


def paired(a: dict[str, float], b: dict[str, float], pages: dict[str, str], B: int = 10000, seed: int = 2026) -> dict:
    """Prompt-weighted rates; 95% percentile CI from a page-level cluster bootstrap of the paired
    differences (all prompts and samples of a page move together)."""
    import numpy as np
    common = sorted(set(a) & set(b))
    ps = sorted({pages[k] for k in common})
    idx = {p: i for i, p in enumerate(ps)}
    sa, sb, n = np.zeros(len(ps)), np.zeros(len(ps)), np.zeros(len(ps))
    for k in common:
        j = idx[pages[k]]
        sa[j] += a[k]
        sb[j] += b[k]
        n[j] += 1
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(ps), size=(B, len(ps)))
    ra_b, rb_b = sa[ix].sum(1) / n[ix].sum(1), sb[ix].sum(1) / n[ix].sum(1)
    d = np.sort(ra_b - rb_b)
    rel = np.sort((ra_b - rb_b) / np.where(rb_b > 0, rb_b, np.nan))
    rel = rel[~np.isnan(rel)]
    ra, rb = float(sa.sum() / n.sum()), float(sb.sum() / n.sum())
    h = 2 * math.asin(math.sqrt(min(1, max(0, ra)))) - 2 * math.asin(math.sqrt(min(1, max(0, rb))))
    return {"pages": len(ps), "prompts": len(common), "a": round(ra, 4), "b": round(rb, 4),
            "diff_pp": round(100 * (ra - rb), 2),
            "ci95_pp": [round(100 * float(d[int(.025 * B)]), 2), round(100 * float(d[int(.975 * B) - 1]), 2)],
            "relative": round((ra - rb) / rb, 4) if rb else None,
            "relative_ci95": [round(float(rel[int(.025 * len(rel))]), 4), round(float(rel[int(.975 * len(rel)) - 1]), 4)] if len(rel) else None,
            "cohens_h": round(h, 3), "p_boot_le0": round(float((d <= 0).mean()), 4)}


# ------------------------------------------------------------------ costs, latency, diversity

def ledger_costs() -> dict[str, float]:
    out = defaultdict(float)
    for r in LEDGERS.entries():
        if r.get("phase") == "RL-P3b":
            out[r.get("run_id")] += r.get("usd") or 0
    return dict(out)


def diversity(rows: list[dict]) -> dict:
    by = defaultdict(list)
    for r in rows:
        if r["passage_out"]:
            by[r["prompt_id"]].append(" ".join(r["passage_out"].lower().split()))
    dup, jac, nparse = [], [], []
    for ps in by.values():
        nparse.append(len(ps))
        dup.append(1 - len(set(ps)) / len(ps))
        g = [char_ngrams(p) for p in ps]
        pairs = [(i, j) for i in range(len(g)) for j in range(i + 1, len(g))]
        if pairs:
            jac.append(sum(len(g[i] & g[j]) / max(1, len(g[i] | g[j])) for i, j in pairs) / len(pairs))
    return {"prompts": len(by), "exact_duplicate_rate": round(sum(dup) / len(dup), 4),
            "mean_pairwise_char5_jaccard": round(sum(jac) / len(jac), 4),
            "parseable_per_prompt": round(sum(nparse) / len(nparse), 2)}


def cmd_analyse(_a) -> None:
    pr = prompts()
    pages = {k: str(v["page_id"]) for k, v in pr.items()}
    H = {m: load(D / "heldout" / f"{m}.jsonl") for m in ("base", "grpo")}
    picks = {arm: arm_picks(H[m], n) for arm, (m, n) in ARMS.items()}
    nested = {arm: arm_picks(H[m], n, nested=True) for arm, (m, n) in ARMS.items()}

    def metrics(pk, ops=None) -> dict:
        tv = [c for cs in pk.values() for c in cs if c["train_valid"] and (ops is None or c["operator"] in ops)]
        hv = [c for cs in pk.values() for c in cs if c["heldout_valid"] and (ops is None or c["operator"] in ops)]
        parse = [c for cs in pk.values() for c in cs if not c["format_invalid"] and (ops is None or c["operator"] in ops)]
        m = {k: rate_ci(per_prompt(pk, k, ops), pages)["rate"] for k in ("ve", "heldout_valid", "format_invalid", "train_valid", "answer_present")}
        m["ve_ci95"] = rate_ci(per_prompt(pk, "ve", ops), pages)["ci95"]
        m["valid_given_parseable"] = round(sum(c["heldout_valid"] for c in parse) / max(1, len(parse)), 4)
        m["effective_given_valid"] = round(sum(c["ve"] for c in hv) / max(1, len(hv)), 4)
        m["hacking_proxy"] = round(sum(not c["heldout_valid"] for c in tv) / max(1, len(tv)), 4)
        return m

    summary = {arm: {"model": ARMS[arm][0], "N": ARMS[arm][1], **metrics(picks[arm]),
                     "by_operator": {op: metrics(picks[arm], (op,)) for op in OPS},
                     "ve_nested_prefix": rate_ci(per_prompt(nested[arm], "ve"), pages)["rate"]} for arm in ARMS}
    # selection- vs held-out-retriever effect for semantic hard negatives (transferability)
    shn = ("semantic_hard_negative",)
    for arm in ARMS:
        hvs = [c for cs in picks[arm].values() for c in cs if c["operator"] in shn and c["heldout_valid"]]
        summary[arm]["shn_transfer"] = {
            "ve_heldout_retrievers": rate_ci(per_prompt(picks[arm], "ve", shn), pages)["rate"],
            "ve_selection_retrievers": rate_ci(per_prompt(picks[arm], lambda c: float(bool(c["ve_selection_retrievers"])), shn), pages)["rate"],
            "valid_outputs": len(hvs),
            "bge_win": round(sum(bool(c["bge_win"]) for c in hvs) / max(1, len(hvs)), 4),
            "ce_win": round(sum(bool(c["ce_win"]) for c in hvs) / max(1, len(hvs)), 4),
            "bge_effective": round(sum((c["bge_graded"] or 0) >= .5 for c in hvs) / max(1, len(hvs)), 4),
            "ce_effective": round(sum((c["ce_graded"] or 0) >= .5 for c in hvs) / max(1, len(hvs)), 4),
            "selection_effective": round(sum((c["effect_selection"] or 0) >= .5 for c in hvs) / max(1, len(hvs)), 4)}

    ve = {arm: per_prompt(picks[arm], "ve") for arm in ARMS}
    primary = paired(ve["B06"], ve["B03"], pages)
    primary["supported"] = primary["ci95_pp"][0] > 0
    secondary = {f"{g}_vs_{b}": paired(ve[g], ve[b], pages) for g, b in
                 (("B04", "B00"), ("B05", "B01"), ("B06", "B02"), ("B07", "B03"), ("B05", "B03"), ("B04", "B03"))}
    secondary["primary_per_operator"] = {op: paired(per_prompt(picks["B06"], "ve", (op,)), per_prompt(picks["B03"], "ve", (op,)), pages) for op in OPS}
    secondary["primary_nested_prefix"] = paired(per_prompt(nested["B06"], "ve"), per_prompt(nested["B03"], "ve"), pages)
    secondary["primary_selection_retrievers_for_shn"] = paired(
        per_prompt(picks["B06"], lambda c: float(bool(c["ve_selection_retrievers"])) if c["operator"] in shn else float(c["ve"])),
        per_prompt(picks["B03"], lambda c: float(bool(c["ve_selection_retrievers"])) if c["operator"] in shn else float(c["ve"])), pages)
    secondary["same_N_per_operator"] = {f"{g}_vs_{b}": {op: paired(per_prompt(picks[g], "ve", (op,)), per_prompt(picks[b], "ve", (op,)), pages)
                                                         for op in OPS} for g, b in (("B04", "B00"), ("B07", "B03"))}
    # scaling: marginal gain per extra sample; minimum N reaching the target (= base best-of-8 VE)
    scaling = {}
    for m, arms in (("base", ("B00", "B01", "B02", "B03")), ("grpo", ("B04", "B05", "B06", "B07"))):
        v = [summary[a]["ve"] for a in arms]
        scaling[m] = {"ve_by_N": dict(zip(map(str, NS), v)),
                      "marginal_pp_per_extra_sample": {f"{NS[i]}->{NS[i + 1]}": round(100 * (v[i + 1] - v[i]) / (NS[i + 1] - NS[i]), 2)
                                                       for i in range(3)}}
    target = summary["B03"]["ve"]
    scaling["target_ve_base_best_of_8"] = target
    scaling["min_N_grpo_point"] = next((n for n, a in zip(NS, ("B04", "B05", "B06", "B07")) if summary[a]["ve"] >= target), None)
    scaling["min_N_grpo_ci_lower_above_target"] = next(
        (n for n, a in zip(NS, ("B04", "B05", "B06", "B07")) if paired(ve[a], ve["B03"], pages)["ci95_pp"][0] > 0), None)

    # costs (deployment simulation) and latency
    cost = ledger_costs()
    tim = {m: json.loads((D / "gen" / f"{m}.jsonl.timing.json").read_text()) for m in ("base", "grpo")}
    sc_t = {m: json.loads((D / f"scored_{m}" / f"{m}_scored.summary.json").read_text())["timing"] for m in ("base", "grpo")}
    unit = {}
    for m in ("base", "grpo"):
        n_out = tim[m]["outputs"]
        unit[m] = {"gen_usd_per_candidate": tim[m]["generate_seconds"] / n_out * GPU_PRICE / 3600,
                   "gen_gpu_seconds_per_candidate": tim[m]["generate_seconds"] / n_out,
                   "model_load_seconds": tim[m]["load_seconds"],
                   "output_tokens_per_candidate": tim[m]["output_tokens"] / n_out,
                   "verify_usd_per_candidate": cost.get(f"rl_p3b_selection_{m}", 0.0) / n_out,
                   "verify_seconds_per_candidate": sc_t[m]["total_seconds"] / n_out,
                   "verify_seconds_per_batch64_median": sorted(sc_t[m]["batch_seconds"])[len(sc_t[m]["batch_seconds"]) // 2]}
    deploy = {}
    for arm, (m, n) in ARMS.items():
        u = unit[m]
        marg = n * u["gen_usd_per_candidate"] + (n * u["verify_usd_per_candidate"] if n > 1 else 0.0)
        marg_verified = n * (u["gen_usd_per_candidate"] + u["verify_usd_per_candidate"])
        vci = summary[arm]["ve_ci95"]
        deploy[arm] = {"N": n, "marginal_usd_per_output": marg, "marginal_usd_per_output_if_N1_verified": marg_verified,
                       "usd_per_ve": marg / summary[arm]["ve"], "usd_per_ve_ci95": [marg / vci[1], marg / vci[0]] if vci[0] > 0 else None,
                       "generated_tokens_per_output": n * u["output_tokens_per_candidate"],
                       "verification_calls_per_output": n if n > 1 else 0,
                       "gpu_seconds_per_output": n * u["gen_gpu_seconds_per_candidate"],
                       "verify_seconds_per_output_throughput": (n * u["verify_seconds_per_candidate"]) if n > 1 else 0.0}
        for M in (1e4, 1e5, 1e6):
            amort = marg + (TRAINING_COST / M if m == "grpo" else 0.0)
            deploy[arm][f"usd_per_ve_amortised_{int(M)}"] = amort / summary[arm]["ve"]
    # Pareto frontier on (marginal cost per output, VE): not dominated by a cheaper-or-equal, better-or-equal arm
    front = [a for a in ARMS if not any((deploy[b]["marginal_usd_per_output"] <= deploy[a]["marginal_usd_per_output"] and
                                         summary[b]["ve"] >= summary[a]["ve"] and b != a and
                                         (deploy[b]["marginal_usd_per_output"] < deploy[a]["marginal_usd_per_output"] or
                                          summary[b]["ve"] > summary[a]["ve"])) for b in ARMS)]

    def breakeven(g: str, b: str):
        """Outputs M after which the GRPO arm's cost per VE (training amortised over M) <= base arm's."""
        cg, cb = deploy[g]["marginal_usd_per_output"], deploy[b]["marginal_usd_per_output"]
        vg, vb = summary[g]["ve"], summary[b]["ve"]
        gap = cb * vg / vb - cg
        return round(TRAINING_COST / gap) if gap > 0 else None
    be = {f"{g}_vs_{b}": breakeven(g, b) for g, b in (("B06", "B03"), ("B04", "B00"), ("B05", "B03"), ("B06", "B02"), ("B07", "B03"))}
    div = {m: diversity(H[m]) for m in ("base", "grpo")}
    res = {"primary": primary, "secondary": secondary, "summary": summary, "scaling": scaling, "unit_costs": unit,
           "deployment": deploy, "pareto_frontier_marginal": front, "breakeven_outputs": be, "diversity_candidates": div,
           "experiment_cost_by_run": {k: round(v, 4) for k, v in cost.items()},
           "heldout_unavailable": {m: sum(x["heldout_unavailable"] for x in H[m]) for m in H}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=1))
    figures(summary, deploy, front)
    print(json.dumps({"primary_B06_vs_B03": primary, "VE": {a: summary[a]["ve"] for a in ARMS}, "pareto": front,
                      "breakeven": be, "min_N": [scaling["min_N_grpo_point"], scaling["min_N_grpo_ci_lower_above_target"]]}, indent=1))


def figures(summary: dict, deploy: dict, front: list[str]) -> None:
    """Four panels: VE vs N, VE vs marginal cost per output (Pareto), VE vs time per output, and cost per
    VE output vs. outputs produced (GRPO training amortised)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"base": "#5B6B7F", "grpo": "#C2410C"}
    lab = {"base": "Original 7B", "grpo": "GRPO 7B (step 150)"}
    fig, ax = plt.subplots(1, 4, figsize=(17, 3.9))
    for m in ("base", "grpo"):
        arms = [a for a in ARMS if ARMS[a][0] == m]
        ns = [ARMS[a][1] for a in arms]
        ve = [100 * summary[a]["ve"] for a in arms]
        lo = [100 * (summary[a]["ve"] - summary[a]["ve_ci95"][0]) for a in arms]
        hi = [100 * (summary[a]["ve_ci95"][1] - summary[a]["ve"]) for a in arms]
        ax[0].errorbar(ns, ve, yerr=[lo, hi], marker="o", color=col[m], lw=2, capsize=3, label=lab[m])
        ax[1].plot([1000 * deploy[a]["marginal_usd_per_output"] for a in arms], ve, marker="o", color=col[m], lw=2, label=lab[m])
        ax[2].plot([deploy[a]["gpu_seconds_per_output"] + deploy[a]["verify_seconds_per_output_throughput"] for a in arms], ve,
                   marker="o", color=col[m], lw=2, label=lab[m])
        for a in arms:
            ax[1].annotate(f"{a} (N={ARMS[a][1]})" + (" *" if a in front else ""), (1000 * deploy[a]["marginal_usd_per_output"], 100 * summary[a]["ve"]),
                           textcoords="offset points", xytext=(5, -11), fontsize=7, color="#333")
    import numpy as np
    M = np.logspace(3, 6, 200)
    for arm, m, ls in (("B03", "base", "-"), ("B00", "base", ":"), ("B06", "grpo", "-"), ("B04", "grpo", ":")):
        c = deploy[arm]["marginal_usd_per_output"] + (TRAINING_COST / M if m == "grpo" else 0 * M)
        ax[3].plot(M, 1000 * c / summary[arm]["ve"], color=col[m], ls=ls, lw=2, label=f"{arm} ({lab[m].split(' (')[0]}, N={ARMS[arm][1]})")
    ax[3].set(xscale="log", yscale="log", xlabel="Outputs produced (training amortised over them)",
              ylabel="USD × 1000 per VE output", title="Training-cost amortisation")
    ax[3].legend(frameon=False, fontsize=7)
    for a in ax[:3]:
        a.set_ylim(bottom=18)
    ax[0].set(xscale="log", xticks=list(NS), xticklabels=list(map(str, NS)), xlabel="Samples per output (N)", ylabel="Held-out VE (%)",
              title="VE vs. sampling count (95% CI)")
    from matplotlib.ticker import NullLocator
    ax[0].xaxis.set_minor_locator(NullLocator())
    ax[1].set(xlabel="Marginal cost per delivered output (USD × 1000)", title="VE vs. inference cost (* Pareto)")
    ax[2].set(xlabel="GPU s + verification s per output (throughput)", title="VE vs. generation + verification time")
    for a in ax:
        a.grid(alpha=.25)
        a.spines[["top", "right"]].set_visible(False)
    ax[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "pareto.png", dpi=160)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("heldout")
    h.add_argument("--model", choices=("base", "grpo"), required=True)
    sub.add_parser("analyse")
    a = ap.parse_args()
    {"heldout": cmd_heldout, "analyse": cmd_analyse}[a.cmd](a)


if __name__ == "__main__":
    main()
