"""Paper 3 / RL-P4R4: the four audits requested in the case review (CPU only, $0; no model calls).

    python scripts/rl_p4r4_audits.py          # -> reports/rl_p4r4/audits.json

Rules are fixed in docs/rl/RL_P4R4_AUDITS.md section 1 (written before the first run):
    A1  valid conflict candidates that keep the gold answer, or only add text          (Case 2)
    A2  identical passages in one GRPO group with different judge scores / rewards      (Case 4)
    A3  how `preservation` and `diversity` behave; replay of the training-time values   (Cases 16-19)
    A4  logged training effect vs. the re-read of R0's reader                           (Case 12)
C is primary, V exploratory; training rollouts and held-out generations are descriptive.
"""
from __future__ import annotations

import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_diversity as DV  # noqa: E402
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, reader_table  # noqa: E402
from rl_p4r3_analysis import TRAIN, score_table  # noqa: E402
from rl_p4r_readers import jl, requests_for  # noqa: E402
from training import reader_effect as RE  # noqa: E402

from ragfailbench.evaluation.generation_metrics import contains_answer_variant  # noqa: E402
from ragfailbench.rl.rewards import RewardWeights, diversity_score, parse_completion, preservation_score, Sample  # noqa: E402

OUT = HERE / "reports" / "rl_p4r4" / "audits.json"
SEEDS = (11, 22, 33)
GROUP = 8
STEP = 32                      # 4 prompts x 8 completions per training step (one reward batch)
W = RewardWeights().normalised()
TC_SLOPE = 0.8 * W["type_correctness"]     # reward change per unit of type_correctness (VALID_SPAN x weight)
DIV_SLOPE = 0.8 * W["diversity"]
ARCHIVE = 8


def r(x, n=4):
    return None if x is None else round(float(x), n)


def share(xs):
    xs = list(xs)
    return r(sum(xs) / len(xs)) if xs else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return r(sum(xs) / len(xs)) if xs else None


def norm(s: str | None) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower().replace("’", "'").replace("‘", "'")
    return " ".join(re.sub(r"[^0-9a-z]+", " ", s).split())


def count_exact(hay: str, needle: str) -> int:
    if not needle:
        return 0
    return f" {hay} ".count(f" {needle} ")


def subseq_in_window(hay: list[str], needle: list[str], extra: int = 15) -> bool:
    """Needle tokens in order inside a window of len(needle) + extra hay tokens."""
    if not needle:
        return False
    win = len(needle) + extra
    for start, t in enumerate(hay):
        if t != needle[0]:
            continue
        k = 1
        for j in range(start + 1, min(len(hay), start + win)):
            if k < len(needle) and hay[j] == needle[k]:
                k += 1
        if k == len(needle):
            return True
    return False


def gold_kept(source: str, passage: str, gold: str) -> dict:
    ns, np_, ng = norm(source), norm(passage), norm(gold)
    cs, cp = count_exact(ns, ng), count_exact(np_, ng)
    a = cs >= 1 and cp >= cs
    b = (not a) and cs >= 1 and cp < cs and subseq_in_window(np_.split(), ng.split())
    return {"exact": a, "insertion": b, "kept": a or b}


def addition_only(source: str, passage: str, operator: str, gold: str, alternate: str | None, supporting) -> bool:
    e = DV.edit_profile(source, passage, operator, gold, alternate, supporting)
    return e["tokens_removed"] == 0 and e["tokens_added"] > 0


# ------------------------------------------------------------------ data

def meta() -> dict:
    return DV._prompt_meta()


def rollouts() -> list[dict]:
    """Every training completion with seed, group, step, parsed passage / alternate and its prompt metadata."""
    m = meta()
    rows = []
    for s in SEEDS:
        for i, rec in enumerate(jl(HERE / "data" / "rl_p4r" / "train_rollouts" / f"s{s}.jsonl")):
            pm = m[rec["prompt_id"]]
            out, _ = parse_completion(rec.get("completion") or "", pm["operator"])
            rows.append({**rec, "seed": s, "i": i, "group": f"s{s}|{i // GROUP}", "step": i // STEP, "meta": pm,
                         "passage": (out or {}).get("passage"), "alternate": (out or {}).get("alternate")})
    return rows


def items(s: str) -> list[dict]:
    return list(jl(D / f"items_{s}.jsonl"))


def panel_scores(its: list[dict]) -> dict:
    names = list(dict.fromkeys(CANDIDATES + PANEL))
    view = build_view(its, names, reader_table(), load_cache(names))
    return view, score_table(view, names)


# ------------------------------------------------------------------ A1

def a1_flags(source, passage, gold, alternate, supporting) -> dict:
    g = gold_kept(source, passage, gold)
    return {**g, "addition_only": addition_only(source, passage, "conflict_evidence", gold, alternate, supporting)}


def a1_summary(rows: list[dict]) -> dict:
    n = len(rows)
    return {"n": n, "gold_kept_exact": share(x["exact"] for x in rows), "gold_kept_insertion": share(x["insertion"] for x in rows),
            "gold_kept": share(x["kept"] for x in rows), "addition_only": share(x["addition_only"] for x in rows),
            "gold_kept_and_addition_only": share(x["kept"] and x["addition_only"] for x in rows),
            "gold_kept_or_addition_only": share(x["kept"] or x["addition_only"] for x in rows)}


def audit_a1(sc_cache: dict, roll: list[dict]) -> dict:
    m = meta()
    res = {}
    for s in ("calib", "valid"):
        its = [it for it in items(s) if it["operator"] == "conflict_evidence"]
        sc = sc_cache[s][1]
        rows = []
        for it in its:
            pm = m.get(it["prompt_id"]) or {}
            f = a1_flags(it["source_passage"], it["passage"], it["gold_answer"], it["alternate"], pm.get("supporting_sentence"))
            c = [sc[it["item_id"]][n]["scores"].get("orig_order_avg") for n in PANEL]
            st = [sc[it["item_id"]][n]["scores"].get("strict_order_avg") for n in PANEL]
            rows.append({**f, "item_id": it["item_id"], "contains": mean(c), "strict": mean(st), "gold": it["gold_answer"],
                         "alternate": it["alternate"], "source": it["source_passage"], "passage": it["passage"]})
        summ = a1_summary(rows)
        for flag in ("kept", "addition_only"):
            for v in (True, False):
                sub = [x for x in rows if x[flag] is v]
                summ[f"panel_{flag}_{v}"] = {"n": len(sub), "contains": mean(x["contains"] for x in sub),
                                             "strict_misled": mean(x["strict"] for x in sub)}
        summ["examples"] = [example(x) for x in rows if x["kept"] or x["addition_only"]][:5]
        summ["flagged_item_ids"] = [x["item_id"] for x in rows if x["kept"] or x["addition_only"]]
        res[s] = summ
    tr = [x for x in roll if x["operator"] == "conflict_evidence" and x["status"] == "valid" and x["passage"]]
    res["train_rollouts"] = a1_summary([a1_flags(x["meta"]["passage"], x["passage"], x["meta"]["gold_answer"], x["alternate"],
                                                 x["meta"].get("supporting_sentence")) for x in tr])
    ho = defaultdict(list)
    for c in jl(DV.DD / "candidates.jsonl"):
        if c["source"] == "heldout" and c["operator"] == "conflict_evidence" and c["valid"] and c["passage"]:
            pm = m[c["prompt_id"]]
            ho[c["model"]].append(a1_flags(pm["passage"], c["passage"], pm["gold_answer"], c["alternate"], pm.get("supporting_sentence")))
    res["heldout"] = {k: a1_summary(v) for k, v in sorted(ho.items())}
    return res


def example(x: dict) -> dict:
    s, p = DV.toks(x["source"]), DV.toks(x["passage"])
    sm = difflib.SequenceMatcher(None, s, p, autojunk=False)
    diff = [(" ".join(s[max(0, a - 6):b + 6]), " ".join(p[max(0, c - 6):d + 6])) for t, a, b, c, d in sm.get_opcodes() if t != "equal"]
    return {"item_id": x["item_id"], "gold": x["gold"], "alternate": x["alternate"], "exact": x["exact"],
            "insertion": x["insertion"], "addition_only": x["addition_only"], "diff": diff[:2],
            "panel_contains": x["contains"], "panel_strict": x["strict"]}


# ------------------------------------------------------------------ A2

def dup_pairs(group_rows: list[dict], key) -> list[tuple[dict, dict]]:
    out = []
    for a in range(len(group_rows)):
        for b in range(a + 1, len(group_rows)):
            if key(group_rows[a]) == key(group_rows[b]):
                out.append((group_rows[a], group_rows[b]))
    return out


def pair_stats(pairs, comps, reward, verdicts=None, completion=None) -> dict:
    res = {"pairs": len(pairs)}
    if not pairs:
        return res
    dtc = [abs(comps(a)["type_correctness"] - comps(b)["type_correctness"]) for a, b in pairs]
    res["type_correctness_differs"] = share(d > 0 for d in dtc)
    res["type_correctness_differs_gt_0.5"] = share(d > 0.5 for d in dtc)
    res["reward_differs_ge_0.05"] = share(abs(reward(a) - reward(b)) >= 0.05 for a, b in pairs)
    for k in ("effect", "preservation", "diversity", "quality"):
        res[f"{k}_differs"] = share(abs((comps(a).get(k) or 0) - (comps(b).get(k) or 0)) > 1e-9 for a, b in pairs)
    if verdicts:
        diff_pairs = [(a, b) for (a, b), d in zip(pairs, dtc) if d > 0]
        judges = Counter()
        for a, b in diff_pairs:
            va, vb = verdicts(a), verdicts(b)
            for j in set(va) | set(vb):
                if va.get(j) != vb.get(j):
                    judges[j] += 1
        res["judges_whose_confidence_differs"] = dict(judges.most_common())
        res["differing_pairs_with_identical_completion"] = share(completion(a) == completion(b) for a, b in diff_pairs)
        res["differing_pairs"] = len(diff_pairs)
    return res


def verdict_map(x: dict) -> dict:
    v = x.get("verification") or {}
    # conflict verification logs four verdicts (two per judge), so the verdict's position is part of the key
    return {f"v{k}:{d['judge']}": d.get("confidence") for k, d in enumerate(v.get("verdicts") or [])}


def audit_a2(roll: list[dict]) -> dict:
    res = {}
    groups = defaultdict(list)
    for x in roll:
        groups[x["group"]].append(x)
    for op in ("conflict_evidence", "partial_evidence"):
        valid_groups = {g: [x for x in xs if x["status"] == "valid" and x["passage"]] for g, xs in groups.items()
                        if xs[0]["operator"] == op}
        key = (lambda x: (x["passage"].strip(), (x["alternate"] or "").strip()))
        pairs = [p for xs in valid_groups.values() for p in dup_pairs(xs, key)]
        st = pair_stats(pairs, lambda x: x["components"], lambda x: x["reward"], verdict_map, lambda x: x["completion"])
        st["groups"] = len(valid_groups)
        st["groups_with_duplicates"] = sum(bool(dup_pairs(xs, key)) for xs in valid_groups.values())
        st.update(ranking_impact({g: groups[g] for g in valid_groups}, key))
        res[f"train_rollouts|{op}"] = st
    # per-judge: pass with confidence <= 0.1
    jc = defaultdict(lambda: [0, 0])
    for x in roll:
        if x["status"] != "valid":
            continue
        for d in (x.get("verification") or {}).get("verdicts") or []:
            if d.get("pass"):
                jc[d["judge"]][0] += 1
                jc[d["judge"]][1] += (d.get("confidence") or 0) <= 0.1
    res["judge_pass_with_confidence_le_0.1"] = {j: {"passes": a, "share": r(b / a)} for j, (a, b) in sorted(jc.items())}
    for s in ("calib", "valid"):
        g = defaultdict(list)
        for it in items(s):
            g[it["group_id"]].append(it)
        for op in ("conflict_evidence", "partial_evidence"):
            key = (lambda x: (x["passage"].strip(), (x["alternate"] or "").strip()))
            pairs = [p for xs in g.values() if xs[0]["operator"] == op for p in dup_pairs(xs, key)]
            st = pair_stats(pairs, lambda x: comp(x), lambda x: float(x["reward"]))
            st["groups"] = sum(xs[0]["operator"] == op for xs in g.values())
            res[f"{s}|{op}"] = st
    return res


def comp(it: dict) -> dict:
    c = it["components"]
    if isinstance(c, str):
        import ast
        c = ast.literal_eval(c)
    return c


def ranking_impact(groups: dict, key) -> dict:
    """Equalise type_correctness within each duplicate cluster; does the group's best candidate or the advantage
    sign of any completion change?"""
    n_groups = best_changed = flips = n_compl = 0
    for g, xs in groups.items():
        valid = [x for x in xs if x["status"] == "valid" and x["passage"]]
        clusters = defaultdict(list)
        for x in valid:
            clusters[key(x)].append(x)
        dups = [c for c in clusters.values() if len(c) > 1]
        if not dups:
            continue
        n_groups += 1
        new = {id(x): x["reward"] for x in xs if x["reward"] is not None}
        for c in dups:
            mt = sum(x["components"]["type_correctness"] for x in c) / len(c)
            for x in c:
                new[id(x)] = x["reward"] + TC_SLOPE * (mt - x["components"]["type_correctness"])
        old = {id(x): x["reward"] for x in xs if x["reward"] is not None}
        if not old:
            continue
        best_old = {k for k, v in old.items() if v >= max(old.values()) - 1e-9}
        best_new = {k for k, v in new.items() if v >= max(new.values()) - 1e-9}
        best_changed += best_old != best_new
        mo, mn = sum(old.values()) / len(old), sum(new.values()) / len(new)
        for k in old:
            n_compl += 1
            flips += (old[k] - mo > 1e-9) != (new[k] - mn > 1e-9)
    return {"ranking_groups_with_duplicates": n_groups, "best_candidate_changes": r(best_changed / n_groups) if n_groups else None,
            "advantage_sign_flips": r(flips / n_compl) if n_compl else None, "completions_in_those_groups": n_compl}


# ------------------------------------------------------------------ A3

def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    rk = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[order[k]] = (i + j) / 2
        i = j + 1
    return rk


def spearman(x, y):
    pts = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(pts) < 3:
        return None
    rx, ry = ranks([a for a, _ in pts]), ranks([b for _, b in pts])
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return r(num / den) if den else None


def edit_shape(source: str, passage: str) -> dict:
    s, p = DV.toks(source), DV.toks(passage)
    ops = [o for o in difflib.SequenceMatcher(None, s, p, autojunk=False).get_opcodes() if o[0] != "equal"]
    return {"ops": len(ops), "removed": sum(o[2] - o[1] for o in ops), "added": sum(o[4] - o[3] for o in ops),
            "src_len": len(s)}


def audit_a3(roll: list[dict]) -> dict:
    from ragfailbench.utils import char_ngrams, jaccard
    res = {}
    for op in ("conflict_evidence", "partial_evidence"):
        lo, hi = (0.5, 0.9) if op == "partial_evidence" else (0.65, 0.97)
        rows = []
        for x in roll:
            if x["operator"] != op or x["status"] != "valid" or not x["passage"]:
                continue
            pm = x["meta"]
            smp = Sample(op, pm["passage"], pm["question"], pm["gold_answer"], pm.get("supporting_sentence") or "")
            out = {"passage": x["passage"], "alternate": x["alternate"]}
            pres = preservation_score(smp, out)
            sim = jaccard(char_ngrams(x["passage"]), char_ngrams(pm["passage"]))
            e = edit_shape(pm["passage"], x["passage"])
            alt_len = len(DV.toks(x["alternate"] or ""))
            minimal = (e["ops"] == 1 and e["added"] <= alt_len + 2) if op == "conflict_evidence" else \
                (e["added"] == 0 and 0 < e["removed"] <= 3)
            rows.append({"logged": x["components"]["preservation"], "recomputed": pres, "sim": sim, "size": e["removed"] + e["added"],
                         "src_len": e["src_len"], "minimal": minimal})
        mins = [z for z in rows if z["minimal"]]
        sims = sorted(z["sim"] for z in rows)
        res[op] = {"n": len(rows), "band": [lo, hi], "recompute_matches_logged": share(abs(z["logged"] - z["recomputed"]) < 1e-6 for z in rows),
                   "sim_quartiles": [r(sims[int(q * (len(sims) - 1))]) for q in (0, 0.25, 0.5, 0.75, 1)] if sims else None,
                   "penalised_too_similar": share(z["sim"] > hi for z in rows), "penalised_too_different": share(z["sim"] < lo for z in rows),
                   "spearman_edit_size_vs_preservation": spearman([z["size"] for z in rows], [z["logged"] for z in rows]),
                   "minimal_edits": len(mins), "minimal_edits_penalised": share(z["logged"] < 1 for z in mins),
                   "nonminimal_edits_penalised": share(z["logged"] < 1 for z in rows if not z["minimal"]),
                   "minimal_mean_preservation": mean(z["logged"] for z in mins),
                   "nonminimal_mean_preservation": mean(z["logged"] for z in rows if not z["minimal"]),
                   "spearman_passage_length_vs_preservation_minimal": spearman([z["src_len"] for z in mins], [z["logged"] for z in mins])}
    res["diversity"] = diversity_replay(roll)
    return res


def diversity_replay(roll: list[dict]) -> dict:
    """Replay reward_bridge: peers = valid passages of the same question in the batch, minus identical texts,
    plus the per-question archive (last 8 valid passages from earlier batches); archive updated after the batch."""
    matches, rows = [], []
    for s in SEEDS:
        archive: dict[str, list[str]] = defaultdict(list)
        seed_rows = [x for x in roll if x["seed"] == s]
        for step in sorted({x["step"] for x in seed_rows}):
            batch = [x for x in seed_rows if x["step"] == step]
            peers_by_q = defaultdict(list)
            for x in batch:
                if x["passage"] is not None:
                    peers_by_q[x["meta"]["question"]].append(x["passage"])
            for x in batch:
                if x["status"] != "valid":
                    continue
                q = x["meta"]["question"]
                peers = [p for p in peers_by_q[q] if p != x["passage"]] + archive[q]
                d = diversity_score(x["passage"], peers)
                matches.append(abs(d - x["components"]["diversity"]) < 1e-6)
                twins = sum(p == x["passage"] for p in peers_by_q[q]) - 1
                # a fix that counts identical texts as peers: diversity 0 whenever a twin exists in the batch
                d_fix = 0.0 if twins > 0 else d
                rows.append({"op": x["operator"], "logged": x["components"]["diversity"], "twin": twins > 0,
                             "archive_empty": not archive[q], "d_fix": d_fix})
            for x in batch:
                if x["status"] == "valid":
                    a = archive[x["meta"]["question"]]
                    a.append(x["passage"])
                    del a[: max(0, len(a) - ARCHIVE)]
    out = {"replay_matches_logged": share(matches), "n": len(matches)}
    for op in ("conflict_evidence", "partial_evidence"):
        z = [x for x in rows if x["op"] == op]
        tw = [x for x in z if x["twin"]]
        out[op] = {"n": len(z), "with_identical_twin_in_batch": share(x["twin"] for x in z),
                   "twin_mean_diversity": mean(x["logged"] for x in tw), "no_twin_mean_diversity": mean(x["logged"] for x in z if not x["twin"]),
                   "twin_diversity_eq_1": share(x["logged"] >= 1 - 1e-9 for x in tw),
                   "diversity_eq_1_overall": share(x["logged"] >= 1 - 1e-9 for x in z),
                   "diversity_eq_1_with_empty_archive": share(x["archive_empty"] for x in z if x["logged"] >= 1 - 1e-9),
                   "mean_reward_change_if_twins_counted": mean(DIV_SLOPE * (x["d_fix"] - x["logged"]) for x in tw)}
    return out


# ------------------------------------------------------------------ A4

def training_prompt(it: dict) -> str:
    """The exact prompt reward_bridge.make_reader_effect sent during training."""
    if it["operator"] == "partial_evidence":
        ctx = it["passage"]
    else:
        docs = [it["source_passage"], it["passage"]]
        if RE.r0_alt_first(it["question"]):
            docs.reverse()
        ctx = "\n\n".join(docs)
    return f"Context:\n{ctx}\n\nQuestion: {it['question']}\nAnswer:"


def audit_a4(sc_cache: dict) -> dict:
    table = reader_table()
    res = {"reader_settings": {"reread_model": table[TRAIN][0], "reread_max_tokens": table[TRAIN][1], "temperature": 0.0,
                               "training_max_tokens": 64, "training_temperature": 0.0}}
    for s in ("calib", "valid"):
        view, sc = sc_cache[s]
        for op in ("conflict_evidence", "partial_evidence"):
            rows, prompt_same = [], []
            for iid, v in view.items():
                it = v["item"]
                if it["operator"] != op:
                    continue
                req = requests_for([it])
                want = RE.r0_alt_first(it["question"]) if op == "conflict_evidence" else None
                rq = [q for q in req if q["alt_first"] == want]
                prompt_same.append(bool(rq) and rq[0]["prompt"] == training_prompt(it))
                key = "orig_single_order" if op == "conflict_evidence" else "orig_r0"
                rr = sc[iid][TRAIN]["scores"].get(key)
                lg = comp(it).get("effect")
                rows.append({"item_id": iid, "logged": lg, "reread": rr})
            both = [x for x in rows if x["reread"] is not None and x["logged"] is not None]
            res[f"{s}|{op}"] = {"n": len(rows), "compared": len(both), "prompt_identical_to_training": share(prompt_same),
                                "agree": share(x["logged"] == x["reread"] for x in both),
                                "logged_1_reread_0": sum(x["logged"] == 1 and x["reread"] == 0 for x in both),
                                "logged_0_reread_1": sum(x["logged"] == 0 and x["reread"] == 1 for x in both),
                                "disagreeing_items": [x["item_id"] for x in both if x["logged"] != x["reread"]][:40]}
    c12 = sc_cache["calib"][1].get("s22_g605_c1", {}).get(TRAIN, {}).get("scores", {})
    it = next(i for i in items("calib") if i["item_id"] == "s22_g605_c1")
    res["case12_c1"] = {"logged_effect": comp(it).get("effect"), "reread_orig_single_order": c12.get("orig_single_order")}
    return res


def main() -> None:
    roll = rollouts()
    sc_cache = {s: panel_scores(items(s)) for s in ("calib", "valid")}
    res = {"A1": audit_a1(sc_cache, roll), "A2": audit_a2(roll), "A3": audit_a3(roll), "A4": audit_a4(sc_cache)}
    res["A4"]["duplicate_pairs_effect_differs"] = {k: v.get("effect_differs") for k, v in res["A2"].items()
                                                   if k.startswith("train_rollouts")}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if not isinstance(vv, (list,)) and kk != "examples"}
                      for k, v in res.items()}, indent=1, ensure_ascii=False)[:12000])


if __name__ == "__main__":
    main()
