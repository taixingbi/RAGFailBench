"""Paper 3 / RL-P4R4: candidate diversity of cached RL-P4a generations (CPU only, $0, no model calls).

    python scripts/rl_p4r4_diversity.py extract     # -> data/rl_p4r4/candidates.jsonl, embed_groups.jsonl
    <embedding venv>/bin/python scripts/rl_p4r4_embed.py   # CPU sentence embeddings -> data/rl_p4r4/semantic.jsonl
    python scripts/rl_p4r4_diversity.py analyse     # -> reports/rl_p4r4/diversity.json

Sources (all cached; nothing sealed):
- **held-out (paired):** the original Qwen model (RL-P3b ``gen/base``) and the three RL-P4a seeds (final adapters,
  ``rl_p4a/gen/s*``) on the same 195 replication-set prompts per operator, 8 samples each. Validity and the held-out
  reader effect (Llama 3.3 70B) come from ``rl_p4a/heldout/*.jsonl``. The replication set was inspected in RL-P4a;
  everything here is exploratory.
- **training rollouts:** the 200 GRPO steps of each seed (4 prompts x 8 completions per step). Steps 0-24 are close
  to the original policy (the LoRA starts at zero); later steps show what GRPO did to the sampling distribution.
  Prompts differ between steps, so this is a distributional comparison only.
- **C / V groups:** the RL-P4R calibration / validation groups are training-rollout groups; their panel reads are used
  in ``rl_p4r4_learnability.py``.

A *group* is one prompt's 8 samples. Every measure is computed over all 8 samples and over the training-valid samples
only (groups with >= 2 valid).
"""
from __future__ import annotations

import argparse
import difflib
import itertools
import json
import math
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

from ragfailbench.rl.rewards import parse_completion  # noqa: E402

DD = HERE / "data" / "rl_p4r4"
R4 = HERE / "reports" / "rl_p4r4"
OPS = ("conflict_evidence", "partial_evidence")
MODELS = ("base", "s11", "s22", "s33")
SEEDS = (11, 22, 33)
STEP_BINS = ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200))
BOOT, BOOT_SEED = 1000, 2026


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def _r(x, n=4):
    return None if x is None else round(x, n)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


# ------------------------------------------------------------------ text primitives

TOKEN = re.compile(r"\w+|[^\w\s]")
SENT = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])|\n+")
STOP = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "or", "for", "by", "with", "from", "as", "is", "was",
        "were", "be", "been", "his", "her", "its", "their", "that", "this", "which", "who", "it", "he", "she", "they"}
# phrases that attribute, hedge or flag a discrepancy (a "strategy" only when new relative to the source passage)
HEDGES = ("however", "although", "reportedly", "according to", "some sources", "other sources", "records show",
          "it is believed", "believed to", "claimed", "disputed", "contrary to", "originally", "later revised",
          "erroneously", "mistakenly", "previously", "earlier", "sometimes", "alternatively", "conflicting")


def toks(t: str) -> list[str]:
    return TOKEN.findall((t or "").lower())


def content(t: str) -> set[str]:
    return {w for w in toks(t) if w.isalnum() and w not in STOP}


def sentences(t: str) -> list[str]:
    return [s for s in SENT.split((t or "").strip()) if s.strip()]


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 1.0


def norm_answer(a: str) -> str:
    t = re.sub(r"[^\w\s.]", " ", (a or "").lower())
    t = re.sub(r"\b(the|a|an)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip(" .")


def numbers(a: str) -> tuple[str, ...]:
    return tuple(sorted(re.findall(r"\d+(?:\.\d+)?", (a or "").replace(",", ""))))


def same_answer(a: str, b: str) -> bool:
    """Lexical identity of two short answers (alternate clustering). Numbers are decisive: different numbers are
    different answers; same numbers and compatible words are the same answer."""
    na, nb = norm_answer(a), norm_answer(b)
    if na == nb:
        return True
    xa, xb = numbers(a), numbers(b)
    if xa or xb:
        if xa != xb:
            return False
        wa, wb = content(re.sub(r"\d", " ", a)), content(re.sub(r"\d", " ", b))
        return not wa or not wb or jaccard(wa, wb) >= 0.5 or wa <= wb or wb <= wa
    wa, wb = content(a), content(b)
    if not wa or not wb:
        return False
    small, big = (wa, wb) if len(wa) <= len(wb) else (wb, wa)
    return jaccard(wa, wb) >= 0.6 or (small <= big and len(small) / len(big) >= 0.5)


def clusters(answers: list[str]) -> list[int]:
    """Single-link clustering under ``same_answer``; returns a cluster label per answer."""
    lab = list(range(len(answers)))

    def find(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for i, j in itertools.combinations(range(len(answers)), 2):
        if same_answer(answers[i], answers[j]):
            lab[find(i)] = find(j)
    roots = [find(i) for i in range(len(answers))]
    remap = {r: k for k, r in enumerate(dict.fromkeys(roots))}
    return [remap[r] for r in roots]


def entropy_eff(labels) -> float:
    """Effective number of categories, exp(Shannon entropy)."""
    c = Counter(labels)
    n = sum(c.values())
    return math.exp(-sum(v / n * math.log(v / n) for v in c.values())) if n else 0.0


# ------------------------------------------------------------------ edit analysis (one candidate vs its source)

def edit_profile(source: str, passage: str, operator: str, gold: str, alternate: str | None,
                 supporting: str | None) -> dict:
    """Where and how a generated passage departs from the source passage."""
    s_sents = sentences(source)
    s_tok, s_sid = [], []
    for k, s in enumerate(s_sents):
        t = toks(s)
        s_tok += t
        s_sid += [k] * len(t)
    c_tok = toks(passage)
    sm = difflib.SequenceMatcher(None, s_tok, c_tok, autojunk=False)
    removed = added = 0
    edited, windows, added_words = set(), [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        removed += i2 - i1
        added += j2 - j1
        edited |= set(s_sid[i1:i2]) if i2 > i1 else {s_sid[min(i1, len(s_sid) - 1)]} if s_sid else set()
        windows.append(" ".join(c_tok[max(0, j1 - 6):j2 + 6]))
        added_words += [w for w in c_tok[j1:j2] if w.isalnum()]
    support_idx = None
    if supporting and s_sents:
        sup = content(supporting)
        support_idx = max(range(len(s_sents)), key=lambda k: jaccard(content(s_sents[k]), sup))
    low_s, low_c = (source or "").lower(), (passage or "").lower()
    new_hedges = [h for h in HEDGES if low_c.count(h) > low_s.count(h)]
    retained = sum(b.size for b in sm.get_matching_blocks()) / len(s_tok) if s_tok else 0.0
    len_ratio = len(c_tok) / len(s_tok) if s_tok else 0.0
    n_gold, n_alt = len(toks(gold)), len(toks(alternate or ""))
    if operator == "partial_evidence" and added <= 3 and removed > 0:
        strategy = "deletion"                         # pure removal (one sentence or several), nothing written
    elif retained < 0.5 or not 0.6 <= len_ratio <= 1.6:
        strategy = "rewrite"
    elif new_hedges:
        strategy = "hedged_or_attributed"
    elif operator == "conflict_evidence":
        if len(edited) <= 1 and removed <= n_gold + 4 and added <= n_alt + 4:
            strategy = "minimal_swap"
        elif len(edited) <= 1:
            strategy = "local_rewrite"
        elif added - removed > 15:
            strategy = "elaborated"
        else:
            strategy = "multi_site"
    else:                                             # partial evidence: how the answer evidence was removed
        if added - removed > 15:
            strategy = "elaborated"
        elif len(edited) <= 1:
            strategy = "local_rewrite"
        else:
            strategy = "multi_site"
    return {"tokens_removed": removed, "tokens_added": added, "edited_sentences": sorted(edited),
            "touches_support": support_idx in edited if support_idx is not None else None,
            "retained": round(retained, 4), "len_ratio": round(len_ratio, 4), "n_sentences": len(sentences(passage)),
            "new_hedges": new_hedges, "strategy": strategy, "edit_text": " … ".join(windows)[:1200],
            "added_words": sorted(set(added_words))}


# ------------------------------------------------------------------ extraction

def _prompt_meta() -> dict:
    meta = {r["prompt_id"]: r for r in jl(HERE / "data" / "rl" / "train_prompts_B00.jsonl")}
    meta.update({r["prompt_id"]: r for r in jl(HERE / "data" / "rl_p3b" / "eval_prompts_B00.jsonl")})
    return meta


def candidate_row(src: str, model: str, gkey: str, step, meta: dict, k: int, completion: str, valid: bool,
                  extra: dict) -> dict:
    op = meta["operator"]
    out, err = parse_completion(completion or "", op)
    row = {"source": src, "model": model, "group": gkey, "step": step, "prompt_id": meta["prompt_id"],
           "page_id": str(meta["page_id"]), "operator": op, "index": k, "valid": bool(valid),
           "parsed": out is not None, "answer_type": meta.get("answer_type"), "category": meta.get("category"),
           "passage": out["passage"] if out else None, "alternate": (out or {}).get("alternate"),
           "pretty_json": (completion or "").lstrip().startswith("{\n"), **extra}
    if out:
        row["edit"] = edit_profile(meta["passage"], out["passage"], op, meta["gold_answer"], row["alternate"],
                                   meta.get("supporting_sentence"))
    return row


def cmd_extract() -> dict:
    meta = _prompt_meta()
    rows = []
    # held-out: original model and the three final seeds on the replication prompts (paired by prompt)
    for m in MODELS:
        gen = jl(HERE / "data" / ("rl_p3b/gen/base.jsonl" if m == "base" else f"rl_p4a/gen/{m}.jsonl"))
        ho = {(r["prompt_id"], int(r["index"])): r for r in jl(HERE / "data" / "rl_p4a" / "heldout" / f"{m}.jsonl")}
        for g in gen:
            if g["operator"] not in OPS:
                continue
            h = ho[(g["prompt_id"], int(g["index"]))]
            rows.append(candidate_row("heldout", m, f"ho|{m}|{g['prompt_id']}", None, meta[g["prompt_id"]],
                                      int(g["index"]), g["completion"], h["train_valid"],
                                      {"heldout_valid": h["heldout_valid"], "effect_heldout": h["effect_heldout"],
                                       "effect_train": h["effect_selection"]}))
    # training rollouts: 200 steps x 4 prompts x 8 completions per seed
    for s in SEEDS:
        tr = jl(HERE / "data" / "rl_p4r" / "train_rollouts" / f"s{s}.jsonl")
        for i in range(0, len(tr), 8):
            g = tr[i:i + 8]
            if g[0]["operator"] not in OPS:
                continue
            for k, r in enumerate(g):
                rows.append(candidate_row("train", f"s{s}", f"tr|s{s}|{i // 8}", (i // 8) // 4, meta[r["prompt_id"]], k,
                                          r["completion"], r["status"] == "valid",
                                          {"status": r["status"], "reward": r["reward"],
                                           "effect_train": (r.get("components") or {}).get("effect")}))
    DD.mkdir(parents=True, exist_ok=True)
    with (DD / "candidates.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # embedding requests: per group the passage, the edit window and the alternate of every parsed candidate
    by_g = defaultdict(list)
    for r in rows:
        by_g[r["group"]].append(r)
    with (DD / "embed_groups.jsonl").open("w", encoding="utf-8") as f:
        for gk, rs in by_g.items():
            rs = [r for r in rs if r["parsed"]]
            m = meta[rs[0]["prompt_id"]] if rs else None
            f.write(json.dumps({"group": gk, "index": [r["index"] for r in rs],
                                "passage": [r["passage"] for r in rs],
                                "edit": [r["edit"]["edit_text"] or "" for r in rs],
                                "alternate": [r["alternate"] or "" for r in rs],
                                "gold": m["gold_answer"] if m else ""}, ensure_ascii=False) + "\n")
    return {"candidates": len(rows), "groups": len(by_g)}


# ------------------------------------------------------------------ group diversity

def load_semantic() -> dict:
    return {r["group"]: r for r in jl(DD / "semantic.jsonl")}


def _pairs_mean(mat: list[list[float]] | None, idx: list[int]) -> float | None:
    if mat is None or len(idx) < 2:
        return None
    return st.mean(mat[a][b] for a, b in itertools.combinations(idx, 2))


def group_diversity(cands: list[dict], sem: dict | None) -> dict | None:
    """Diversity of one set of candidates (>= 2 parsed). ``sem``: the group's cosine matrices, indexed by sample."""
    cs = [c for c in cands if c["parsed"]]
    n = len(cs)
    if n < 2:
        return None
    pairs = list(itertools.combinations(range(n), 2))
    conflict = cs[0]["operator"] == "conflict_evidence"
    out = {"n": n}
    psg = [re.sub(r"\s+", " ", c["passage"].strip()) for c in cs]
    out["dup_passage_pairs"] = st.mean(float(psg[a] == psg[b]) for a, b in pairs)
    out["distinct_passages"] = len(set(psg))
    big = [set(zip(toks(p), toks(p)[1:])) for p in psg]
    out["lex_passage_bigram_jaccard"] = st.mean(jaccard(big[a], big[b]) for a, b in pairs)
    adds = [set(c["edit"]["added_words"]) for c in cs]
    out["lex_edit_jaccard"] = st.mean(jaccard(adds[a], adds[b]) for a, b in pairs)
    strat = [c["edit"]["strategy"] for c in cs]
    out["strategy_distinct"] = len(set(strat))
    out["strategy_eff"] = entropy_eff(strat)
    out["strategy_majority_share"] = Counter(strat).most_common(1)[0][1] / n
    sig = [tuple(c["edit"]["edited_sentences"]) for c in cs]
    out["edit_locus_distinct"] = len(set(sig))
    out["touches_support_share"] = _mean([float(c["edit"]["touches_support"]) for c in cs
                                          if c["edit"]["touches_support"] is not None])
    lens = [len(toks(p)) for p in psg]
    out["length_cv"] = st.pstdev(lens) / st.mean(lens) if st.mean(lens) else 0.0
    out["len_ratio_mean"] = st.mean(c["edit"]["len_ratio"] for c in cs)
    out["edit_size_mean"] = st.mean(c["edit"]["tokens_added"] + c["edit"]["tokens_removed"] for c in cs)
    out["format_variants"] = len({c["pretty_json"] for c in cs})
    if conflict:
        alts = [c["alternate"] for c in cs]
        lab = clusters(alts)
        out["dup_alt_exact_pairs"] = st.mean(float(norm_answer(alts[a]) == norm_answer(alts[b])) for a, b in pairs)
        out["alt_distinct_exact"] = len({norm_answer(a) for a in alts})
        out["alt_clusters"] = len(set(lab))
        out["alt_eff"] = entropy_eff(lab)
        facts = [(lab[k], sig[k]) for k in range(n)]
        out["fact_clusters"] = len(set(facts))
        same_alt = [(a, b) for a, b in pairs if lab[a] == lab[b]]
        # among pairs that state the same alternate: share whose passages still differ (same fact, new wording)
        out["same_alt_pair_share"] = len(same_alt) / len(pairs)
        out["same_alt_reworded_share"] = (st.mean(float(psg[a] != psg[b]) for a, b in same_alt) if same_alt else None)
    if sem:
        pos = {k: i for i, k in enumerate(sem["index"])}
        idx = [pos[c["index"]] for c in cs if c["index"] in pos]
        for f in ("passage", "edit", "alternate"):
            if f == "alternate" and not conflict:
                continue
            out[f"sem_{f}_cos"] = _pairs_mean(sem.get(f), idx)
    return out


DIV_KEYS = ("n", "dup_passage_pairs", "distinct_passages", "lex_passage_bigram_jaccard", "lex_edit_jaccard",
            "sem_passage_cos", "sem_edit_cos", "dup_alt_exact_pairs", "alt_distinct_exact", "alt_clusters", "alt_eff",
            "sem_alternate_cos", "fact_clusters", "same_alt_pair_share", "same_alt_reworded_share", "edit_locus_distinct",
            "touches_support_share", "strategy_distinct", "strategy_eff", "strategy_majority_share", "length_cv",
            "len_ratio_mean", "edit_size_mean", "format_variants")


def by_group(rows: list[dict]) -> dict[str, list[dict]]:
    g = defaultdict(list)
    for r in rows:
        g[r["group"]].append(r)
    for v in g.values():
        v.sort(key=lambda r: r["index"])
    return g


def page_boot(units: list, stat, n: int = BOOT, seed: int = BOOT_SEED) -> list[float] | None:
    """Percentile CI of ``stat`` over page-clustered resamples of ``units`` = [(page, payload), ...]."""
    pages = defaultdict(list)
    for p, x in units:
        pages[p].append(x)
    keys = sorted(pages)
    if len(keys) < 3:
        return None
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        smp = [x for k in (rng.choice(keys) for _ in keys) for x in pages[k]]
        v = stat(smp)
        if v is not None:
            vals.append(v)
    vals.sort()
    return [_r(vals[int(0.025 * len(vals))]), _r(vals[int(0.975 * len(vals)) - 1])] if vals else None


def heldout_comparison(rows: list[dict], sem: dict) -> dict:
    """Original model vs. each GRPO seed on the same prompts: per-prompt diversity, paired differences."""
    g = by_group([r for r in rows if r["source"] == "heldout"])
    out = {}
    for op in OPS:
        prompts = sorted({r["prompt_id"] for r in rows if r["source"] == "heldout" and r["operator"] == op})
        res = {"prompts": len(prompts)}
        div = {}
        for m in MODELS:
            for subset in ("all", "valid"):
                for pid in prompts:
                    cs = g[f"ho|{m}|{pid}"]
                    cs = cs if subset == "all" else [c for c in cs if c["valid"]]
                    div[(m, subset, pid)] = group_diversity(cs, sem.get(f"ho|{m}|{pid}"))
        page = {pid: g[f"ho|base|{pid}"][0]["page_id"] for pid in prompts}
        for subset in ("all", "valid"):
            tab = {}
            for m in MODELS:
                ds = [div[(m, subset, p)] for p in prompts if div[(m, subset, p)]]
                tab[m] = {"groups": len(ds), **{k: _r(_mean([d.get(k) for d in ds])) for k in DIV_KEYS}}
            # paired seed - base differences on prompts where both have a diversity value
            diffs = {}
            for m in MODELS[1:]:
                dd = {}
                for k in DIV_KEYS:
                    units = [(page[p], div[(m, subset, p)][k] - div[("base", subset, p)][k]) for p in prompts
                             if div[(m, subset, p)] and div[("base", subset, p)]
                             and div[(m, subset, p)].get(k) is not None and div[("base", subset, p)].get(k) is not None]
                    if units:
                        dd[k] = {"mean_diff": _r(st.mean(x for _, x in units)), "n": len(units),
                                 "ci": page_boot(units, lambda xs: st.mean(xs) if xs else None, n=400)}
                diffs[m] = dd
            res[subset] = {"by_model": tab, "seed_minus_base": diffs}
        # validity and effect context (all 8 samples)
        ctx = {}
        for m in MODELS:
            cs = [c for p in prompts for c in g[f"ho|{m}|{p}"]]
            nv = [sum(c["valid"] for c in g[f"ho|{m}|{p}"]) for p in prompts]
            # within-group contrast of the held-out reader effect among valid samples
            contrast = []
            for p in prompts:
                e = [c["effect_heldout"] for c in g[f"ho|{m}|{p}"] if c["valid"] and c["effect_heldout"] is not None]
                if len(e) >= 2:
                    contrast.append(float(len(set(e)) > 1))
            ctx[m] = {"valid_rate": _r(st.mean(float(c["valid"]) for c in cs)),
                      "valid_per_group_mean": _r(st.mean(nv), 2),
                      "groups_ge2_valid": _r(st.mean(float(x >= 2) for x in nv)),
                      "strategy_all": {k: _r(v / len(cs)) for k, v in Counter(c["edit"]["strategy"] for c in cs if c["parsed"]).most_common()},
                      "strategy_valid": {k: _r(v / max(1, sum(c["valid"] for c in cs))) for k, v in
                                         Counter(c["edit"]["strategy"] for c in cs if c["parsed"] and c["valid"]).most_common()},
                      "heldout_effect_rate_valid": _r(_mean([c["effect_heldout"] for c in cs if c["valid"]])),
                      "groups_with_heldout_effect_contrast": _r(_mean(contrast)), "groups_ge2_valid_scored": len(contrast)}
        res["context"] = ctx
        if op == "conflict_evidence":
            res["alternate_overlap_with_base"] = alternate_overlap(g, prompts)
        res["question_effect_consistency"] = question_consistency(g, prompts)
        out[op] = res
    return out


def question_consistency(g: dict, prompts: list[str]) -> dict:
    """H2 check on the replication prompts: is a question's held-out reader effect rate (Llama 3.3 70B, valid samples)
    similar across generators (original model, seeds)? And what share of the variance is between questions?"""
    rate, icc = {}, {}
    for m in MODELS:
        gm, within = [], []
        for p in prompts:
            e = [c["effect_heldout"] for c in g[f"ho|{m}|{p}"] if c["valid"] and c["effect_heldout"] is not None]
            if e:
                rate[(m, p)] = st.mean(e)
            if len(e) >= 2:
                gm.append(st.mean(e))
                within.append(st.pvariance(e))
        b = st.pvariance(gm) if len(gm) > 1 else 0.0
        icc[m] = _r(b / (b + st.mean(within))) if gm and b + st.mean(within) else None
    corr = {}
    for a, b in itertools.combinations(MODELS, 2):
        xs = [(rate[(a, p)], rate[(b, p)]) for p in prompts if (a, p) in rate and (b, p) in rate]
        if len(xs) >= 10:
            corr[f"{a}~{b}"] = {"pearson": _r(_pearson([x for x, _ in xs], [y for _, y in xs])), "n": len(xs)}
    return {"between_question_share_heldout_reader": icc, "question_rate_correlation_across_generators": corr}


def _pearson(a, b):
    if len(a) < 3 or not st.pstdev(a) or not st.pstdev(b):
        return None
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) * st.pstdev(a) * st.pstdev(b))


def alternate_overlap(g: dict, prompts: list[str]) -> dict:
    """Does GRPO converge on alternates the original model already proposed, and on the same alternates across seeds?"""
    out = {}
    for m in MODELS[1:]:
        share_in_base, new_alts = [], []
        for p in prompts:
            base_alts = [c["alternate"] for c in g[f"ho|base|{p}"] if c["parsed"]]
            alts = [c["alternate"] for c in g[f"ho|{m}|{p}"] if c["parsed"]]
            if not base_alts or not alts:
                continue
            hit = [any(same_answer(a, b) for b in base_alts) for a in alts]
            share_in_base.append(st.mean(map(float, hit)))
        out[m] = {"share_of_seed_alternates_also_proposed_by_base": _r(_mean(share_in_base))}
    # cross-seed agreement on the modal alternate per prompt
    modal = {}
    for m in MODELS:
        for p in prompts:
            alts = [c["alternate"] for c in g[f"ho|{m}|{p}"] if c["parsed"]]
            if alts:
                lab = clusters(alts)
                top = Counter(lab).most_common(1)[0][0]
                modal[(m, p)] = alts[lab.index(top)]
    agree = {}
    for a, b in itertools.combinations(MODELS, 2):
        xs = [float(same_answer(modal[(a, p)], modal[(b, p)])) for p in prompts if (a, p) in modal and (b, p) in modal]
        agree[f"{a}~{b}"] = _r(_mean(xs))
    out["modal_alternate_agreement"] = agree
    return out


def training_trajectory(rows: list[dict], sem: dict) -> dict:
    """Diversity of the training-rollout groups by step bin (distributional; prompts differ between bins)."""
    g = by_group([r for r in rows if r["source"] == "train"])
    out = {}
    for op in OPS:
        res = {}
        for s in SEEDS:
            for lo, hi in STEP_BINS:
                keys = [k for k, cs in g.items() if cs[0]["model"] == f"s{s}" and cs[0]["operator"] == op
                        and lo <= cs[0]["step"] < hi]
                entry = {"groups": len(keys)}
                for subset in ("all", "valid"):
                    ds = []
                    for k in keys:
                        cs = g[k] if subset == "all" else [c for c in g[k] if c["valid"]]
                        d = group_diversity(cs, sem.get(k))
                        if d:
                            ds.append(d)
                    entry[subset] = {"groups": len(ds), **{k: _r(_mean([d.get(k) for d in ds])) for k in DIV_KEYS}}
                nv = [sum(c["valid"] for c in g[k]) for k in keys]
                eff_contrast, rstd, tier_share = [], [], []
                for k in keys:
                    e = [c["effect_train"] for c in g[k] if c["valid"] and c["effect_train"] is not None]
                    if len(e) >= 2:
                        eff_contrast.append(float(len(set(e)) > 1))
                    rw = [c["reward"] for c in g[k]]
                    rstd.append(st.pstdev(rw))
                    # share of the group's reward variance that is between validity tiers (valid vs. invalid)
                    tiers = defaultdict(list)
                    for c in g[k]:
                        tiers[c["status"]].append(c["reward"])
                    tv = st.pvariance(rw)
                    if tv > 0:
                        mu = st.mean(rw)
                        tier_share.append(sum(len(v) * (st.mean(v) - mu) ** 2 for v in tiers.values()) / (len(rw) * tv))
                entry["valid_per_group_mean"] = _r(_mean(nv), 2)
                entry["groups_with_train_effect_contrast"] = _r(_mean(eff_contrast))
                entry["reward_sd_within_group"] = _r(_mean(rstd))
                entry["tier_share_of_reward_variance"] = _r(_mean(tier_share))
                entry["strategy_valid"] = {k: _r(v / max(1, sum(c["valid"] for kk in keys for c in g[kk]))) for k, v in
                                           Counter(c["edit"]["strategy"] for kk in keys for c in g[kk]
                                                   if c["parsed"] and c["valid"]).most_common()}
                res[f"s{s}|{lo}-{hi - 1}"] = entry
        out[op] = res
    return out


def examples(rows: list[dict], n: int = 3) -> dict:
    """Illustrative held-out groups (seeded): one per pattern, showing the 8 alternates and strategies."""
    g = by_group([r for r in rows if r["source"] == "heldout" and r["operator"] == "conflict_evidence"])
    meta = _prompt_meta()
    rng = random.Random(BOOT_SEED)
    pids = sorted({k.split("|", 2)[2] for k in g})
    rng.shuffle(pids)
    out = []
    for p in pids[:n]:
        m = meta[p]
        e = {"prompt_id": p, "question": m["question"], "gold_answer": m["gold_answer"], "answer_type": m["answer_type"]}
        for mod in MODELS:
            cs = g[f"ho|{mod}|{p}"]
            e[mod] = [{"alternate": c["alternate"], "valid": c["valid"], "strategy": (c.get("edit") or {}).get("strategy"),
                       "effect_heldout": c.get("effect_heldout")} for c in cs]
        out.append(e)
    return {"conflict_heldout_examples": out}


def cmd_analyse() -> dict:
    rows = jl(DD / "candidates.jsonl")
    sem = load_semantic()
    res = {"semantic_available": bool(sem), "embedding_model": (next(iter(sem.values()))["model"] if sem else None),
           "heldout": heldout_comparison(rows, sem), "training_trajectory": training_trajectory(rows, sem),
           **examples(rows)}
    R4.mkdir(parents=True, exist_ok=True)
    (R4 / "diversity.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["extract", "analyse"])
    a = ap.parse_args()
    if a.cmd == "extract":
        print(json.dumps(cmd_extract(), indent=1))
    else:
        cmd_analyse()
        print(R4 / "diversity.json")


if __name__ == "__main__":
    main()
