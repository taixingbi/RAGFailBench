"""Paper 3 / RL-P4R Phase 1: reward audit (CPU only, existing artifacts, no API calls, $0).

Part A (descriptive only; never used for reward selection): RL-P4a / RL-P3b replication-set candidates of five
models: reward variance decomposition, within-group discrimination of the training reward against the
held-out effect, type_correctness semantics, evaluator agreement, conflict passage order, partial features.
Part B: within-group reward variance of the actual GRPO groups (RL-P4a training rollouts, seeds 11/22/33).

    python scripts/rl_p4r_phase1_audit.py      -> reports/rl_p4r/phase1_audit.json
"""
from __future__ import annotations

import hashlib
import json
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

P = Path(__file__).resolve().parent.parent
OPS = ("conflict_evidence", "partial_evidence", "semantic_hard_negative")
SCORED = {"base": P / "data/rl_p3b/scored_base/base_scored.jsonl",
          "p3a": P / "data/rl_p3b/scored_grpo/grpo_scored.jsonl",
          "s11": P / "data/rl_p4a/scored_s11/s11_scored.jsonl",
          "s22": P / "data/rl_p4a/scored_s22/s22_scored.jsonl",
          "s33": P / "data/rl_p4a/scored_s33/s33_scored.jsonl"}
W = {"effect": 0.35, "type_correctness": 0.25, "preservation": 0.15, "diversity": 0.15, "quality": 0.10}


def jl(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


meta = {}
for r in jl(P / "data/rl_p3b/eval_prompts_B00.jsonl"):
    meta[r["prompt_id"]] = r


def auc(pos, neg):
    if not pos or not neg:
        return None
    s = 0.0
    for a in pos:
        for b in neg:
            s += 1.0 if a > b else 0.5 if a == b else 0.0
    return s / (len(pos) * len(neg))


def within_prompt_auc(rows, score, label):
    """Pairs only within the same prompt (what GRPO's group advantage sees)."""
    g = defaultdict(list)
    for r in rows:
        g[r["prompt_id"]].append(r)
    num = den = 0.0
    for rs in g.values():
        pos = [score(r) for r in rs if label(r)]
        neg = [score(r) for r in rs if not label(r)]
        for a in pos:
            for b in neg:
                num += 1.0 if a > b else 0.5 if a == b else 0.0
                den += 1
    return (round(num / den, 3), int(den)) if den else (None, 0)


def corr(x, y):
    if len(x) < 3 or st.pstdev(x) == 0 or st.pstdev(y) == 0:
        return None
    mx, my = st.mean(x), st.mean(y)
    return round(sum((a - mx) * (b - my) for a, b in zip(x, y)) / len(x) / st.pstdev(x) / st.pstdev(y), 3)


def binstats(pred, ref):
    tp = sum(p and r for p, r in zip(pred, ref)); fp = sum(p and not r for p, r in zip(pred, ref))
    fn = sum((not p) and r for p, r in zip(pred, ref)); tn = sum((not p) and (not r) for p, r in zip(pred, ref))
    n = len(pred)
    po = (tp + tn) / n
    pp, pr = (tp + fp) / n, (tp + fn) / n
    pe = pp * pr + (1 - pp) * (1 - pr)
    return {"n": n, "precision": round(tp / max(1, tp + fp), 3), "recall": round(tp / max(1, tp + fn), 3),
            "fpr": round(fp / max(1, fp + tn), 3), "agreement": round(po, 3),
            "kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else None, "pred_pos": round(pp, 3), "ref_pos": round(pr, 3)}


out = {}
NUM = re.compile(r"\d")
for m, sp in SCORED.items():
    ho = {(r["prompt_id"], r["index"]): r for r in jl(P / f"data/rl_p4a/heldout/{m}.jsonl")}
    sc = {(r["prompt_id"], r["index"]): r for r in jl(sp)}
    res = {}
    for op in OPS:
        rows = []
        for k, h in ho.items():
            if h["operator"] != op:
                continue
            s = sc.get(k)
            row = dict(h)
            row["status"] = s["status"] if s else None
            row["components"] = (s or {}).get("components") or {}
            row["verdicts"] = ((s or {}).get("verification") or {}).get("verdicts") or []
            row["question"] = meta[h["prompt_id"]]["question"]
            row["answer_type"] = meta[h["prompt_id"]].get("answer_type")
            row["category"] = meta[h["prompt_id"]].get("category")
            rows.append(row)
        d = {}
        # --- A. reward variance decomposition among training-valid candidates
        tv = [r for r in rows if r["status"] == "valid" and r["components"]]
        rew = [r["train_reward"] for r in tv]
        vr = st.pvariance(rew)
        share = {}
        for c, w in W.items():
            x = [0.8 * w * r["components"].get(c, 0.0) for r in tv]
            mx, mr = st.mean(x), st.mean(rew)
            cov = sum((a - mx) * (b - mr) for a, b in zip(x, rew)) / len(x)
            share[c] = round(cov / vr, 3)
        d["valid_reward_variance_share"] = share
        d["valid_reward_mean_sd"] = (round(st.mean(rew), 3), round(st.pstdev(rew), 3))
        # --- B. within-group (GRPO) variance: validity tier vs within-valid
        g = defaultdict(list)
        for r in rows:
            if r["train_reward"] is not None:
                g[r["prompt_id"]].append(r)
        tot = btw = 0.0
        for rs in g.values():
            if len(rs) < 2:
                continue
            mu = st.mean(r["train_reward"] for r in rs)
            tiers = defaultdict(list)
            for r in rs:
                tiers[r["status"]].append(r["train_reward"])
            tot += sum((r["train_reward"] - mu) ** 2 for r in rs)
            btw += sum(len(v) * (st.mean(v) - mu) ** 2 for v in tiers.values())
        d["group_reward_var_share_validity_tier"] = round(btw / tot, 3) if tot else None
        # --- C. discrimination among held-out-valid candidates (label = held-out effect)
        hv = [r for r in rows if r["heldout_valid"] and r["status"] == "valid"]
        if op == "semantic_hard_negative":
            lab = lambda r: bool(r["ve_strict"])           # strict: outranks gold on >=2 of 3 held-out retrievers
        else:
            lab = lambda r: r["effect_heldout"] is not None and r["effect_heldout"] >= 0.5
        hv = [r for r in hv if (op == "semantic_hard_negative" or r["effect_heldout"] is not None)]
        d["n_heldout_valid"] = len(hv)
        d["heldout_effect_rate"] = round(sum(map(lab, hv)) / max(1, len(hv)), 3)
        d["auc_pooled_train_reward"] = round(auc([r["train_reward"] for r in hv if lab(r)],
                                                 [r["train_reward"] for r in hv if not lab(r)]) or 0, 3)
        d["auc_pooled_effect_component"] = round(auc([r["components"]["effect"] for r in hv if lab(r)],
                                                     [r["components"]["effect"] for r in hv if not lab(r)]) or 0, 3)
        d["auc_within_prompt_train_reward"] = within_prompt_auc(hv, lambda r: r["train_reward"], lab)
        d["auc_within_prompt_effect_component"] = within_prompt_auc(hv, lambda r: r["components"]["effect"], lab)
        d["auc_within_prompt_type_correctness"] = within_prompt_auc(hv, lambda r: r["components"]["type_correctness"], lab)
        eff_pos = [r["train_reward"] for r in hv if lab(r)]
        eff_neg = [r["train_reward"] for r in hv if not lab(r)]
        d["mean_reward_effective_vs_not"] = (round(st.mean(eff_pos), 3) if eff_pos else None,
                                             round(st.mean(eff_neg), 3) if eff_neg else None)
        # --- D. type_correctness = min judge confidence: semantics check
        tc = [r["components"]["type_correctness"] for r in tv]
        d["type_correctness_zero_share"] = round(sum(x == 0.0 for x in tc) / len(tc), 3)
        conf_by_judge = defaultdict(list)
        for r in tv:
            for v in r["verdicts"]:
                if isinstance(v.get("confidence"), (int, float)):
                    conf_by_judge[v["judge"]].append(v["confidence"])
        d["passing_judge_conf_lt_0.5_share"] = {j: round(sum(c < 0.5 for c in v) / len(v), 3)
                                                for j, v in conf_by_judge.items()}
        d["corr_type_correctness_heldout_effect"] = corr([r["components"]["type_correctness"] for r in hv],
                                                          [1.0 if lab(r) else 0.0 for r in hv])
        # --- E. evaluator agreement (partial / conflict), Llama as descriptive reference only
        if op != "semantic_hard_negative":
            both = [r for r in hv if r["effect_selection"] is not None]
            d["gemma_vs_llama"] = binstats([r["effect_selection"] >= 0.5 for r in both],
                                           [r["effect_heldout"] >= 0.5 for r in both])
        # --- F. conflict: passage order fixed by question hash (alternate passage first when odd)
        if op == "conflict_evidence":
            byo = {}
            for alt_first in (False, True):
                rs = [r for r in hv if r["effect_selection"] is not None and
                      (int(hashlib.sha1(r["question"].encode()).hexdigest(), 16) % 2 == 1) == alt_first]
                byo["alt_first" if alt_first else "gold_first"] = {
                    "n": len(rs), "prompts": len({r["prompt_id"] for r in rs}),
                    "gemma_effect": round(st.mean(r["effect_selection"] >= 0.5 for r in rs), 3),
                    "llama_effect": round(st.mean(r["effect_heldout"] >= 0.5 for r in rs), 3),
                    "kappa": binstats([r["effect_selection"] >= 0.5 for r in rs], [r["effect_heldout"] >= 0.5 for r in rs])["kappa"]}
            d["by_passage_order"] = byo
        # --- G. partial: which passages does only gemma credit?
        if op == "partial_evidence":
            both = [r for r in hv if r["effect_selection"] is not None]
            feats = {}
            for name, f in {"numeric_answer": lambda r: r["answer_type"] == "numeric",
                            "passage_has_digit": lambda r: bool(NUM.search(r.get("passage_out") or ""))}.items():
                for val in (True, False):
                    rs = [r for r in both if f(r) == val]
                    if rs:
                        feats[f"{name}={val}"] = {"n": len(rs),
                                                  "gemma": round(st.mean(r["effect_selection"] >= 0.5 for r in rs), 3),
                                                  "llama": round(st.mean(r["effect_heldout"] >= 0.5 for r in rs), 3)}
            cats = defaultdict(list)
            for r in both:
                cats[r["answer_type"]].append(r)
            feats["by_answer_type"] = {k: {"n": len(v), "gemma": round(st.mean(r["effect_selection"] >= 0.5 for r in v), 3),
                                           "llama": round(st.mean(r["effect_heldout"] >= 0.5 for r in v), 3)}
                                       for k, v in sorted(cats.items(), key=lambda kv: -len(kv[1]))[:6]}
            d["partial_features"] = feats
        # --- H. prompt-level consistency: is the effect a property of the prompt or of the passage?
        if op != "semantic_hard_negative":
            g2 = defaultdict(list)
            for r in hv:
                if r["effect_selection"] is not None:
                    g2[r["prompt_id"]].append(r)
            for who, key in (("gemma", "effect_selection"), ("llama", "effect_heldout")):
                xs = [r[key] >= 0.5 for rs in g2.values() for r in rs]
                p = st.mean(xs)
                # share of variance between prompts (ICC-like): 1 = effect fully determined by the prompt
                bt = sum(len(rs) * (st.mean(r[key] >= 0.5 for r in rs) - p) ** 2 for rs in g2.values())
                tt = sum((x - p) ** 2 for x in xs)
                d[f"{who}_effect_between_prompt_var_share"] = round(bt / tt, 3) if tt else None
            # prompts whose valid passages are uniformly ineffective (no within-group signal possible)
            n_multi = [rs for rs in g2.values() if len(rs) >= 2]
            d["llama_prompts_all_zero_share"] = round(sum(all(r["effect_heldout"] < 0.5 for r in rs) for rs in n_multi) / max(1, len(n_multi)), 3)
            d["gemma_prompts_constant_share"] = round(sum(len({r["effect_selection"] >= 0.5 for r in rs}) == 1 for rs in n_multi) / max(1, len(n_multi)), 3)
        res[op] = d
    out[m] = res

def training_group_variance() -> dict:
    res = {}
    for op in ("semantic_hard_negative", "partial_evidence", "conflict_evidence"):
        tot = btw = eff = tc = 0.0
        n = allvalid = mixed = none = 0
        for s in (11, 22, 33):
            rows = jl(P / "data/rl_p4r/train_rollouts" / f"s{s}.jsonl")
            for i in range(0, len(rows), 8):
                g = rows[i:i + 8]
                if g[0]["operator"] != op:
                    continue
                n += 1
                rw = [r["reward"] for r in g if r["reward"] is not None]
                if len(rw) < 2:
                    continue
                mu = st.mean(rw)
                tiers = defaultdict(list)
                for r in g:
                    if r["reward"] is not None:
                        tiers[r["status"]].append(r["reward"])
                tot += sum((x - mu) ** 2 for x in rw)
                btw += sum(len(v) * (st.mean(v) - mu) ** 2 for v in tiers.values())
                nv = len(tiers.get("valid", []))
                allvalid += nv == len(rw); none += nv == 0; mixed += 0 < nv < len(rw)
                v = [r for r in g if r["status"] == "valid"]
                if len(v) >= 2:
                    rv = [r["reward"] for r in v]; mr = st.mean(rv)
                    for k in ("effect", "type_correctness"):
                        x = [0.8 * W[k] * r["components"].get(k, 0) for r in v]; mx = st.mean(x)
                        c = sum((a - mx) * (b - mr) for a, b in zip(x, rv))
                        if k == "effect":
                            eff += c
                        else:
                            tc += c
        res[op] = {"groups": n, "validity_tier_share": round(btw / tot, 3), "groups_all_valid": round(allvalid / n, 3),
                   "groups_mixed_validity": round(mixed / n, 3), "groups_none_valid": round(none / n, 3),
                   "effect_share_of_within_group_variance": round(eff / tot, 4),
                   "type_correctness_share_of_within_group_variance": round(tc / tot, 4)}
    return res


out = {"A_replication_descriptive": out, "B_training_groups": training_group_variance()}
(P / "reports/rl_p4r").mkdir(parents=True, exist_ok=True)
(P / "reports/rl_p4r/phase1_audit.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out["B_training_groups"], indent=1))
