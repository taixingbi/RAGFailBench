"""Paper 3 / RL-P4R3 plan, run in RL-P4R4: revised closed-book probe (PAID: Bedrock; author-approved D089).

    python scripts/rl_p4r4_closed_book.py plan                                   # $0: requests, cost estimate
    python scripts/rl_p4r4_closed_book.py run --p31-released --preflight 20 --deadline 2026-12-09T02:45-05:00
    python scripts/rl_p4r4_closed_book.py run --p31-released --deadline 2026-12-09T02:45-05:00
    python scripts/rl_p4r4_closed_book.py analyse                                # $0 -> reports/rl_p4r4/closed_book.json

Conditions (docs/rl/CLOSED_BOOK_PLAN.md): every unique C / V question, every RL-P4R / RL-P4R2 evaluator:
    A  closed book, neutral system message, no context        -> does the evaluator know the answer?
    B  gold evidence only, R0's system message and prompt       -> clean-context baseline
The conflict reads (both orders) and partial reads are cached already.

Guards: one shared BudgetGuard, phase ``RL-P4R3`` (as planned), hard cap $1.50 including retries, total cap $101.60;
token cap 1.5M; a deadline; and a fixed release window from P3.1 (revised by P3.1 at 23:34 ET Tue Dec 8: from then until 03:00 ET
Wed Dec 9; the earlier 01:00-20:00 Wed window was withdrawn), which the operator confirms with ``--p31-released``. Replies are cached (M1); cached replies are
never re-bought.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r4_diversity as DV  # noqa: E402
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, evaluator_table  # noqa: E402
from rl_p4r3_analysis import partial_outcome, score_table  # noqa: E402
from rl_p4r_evaluators import Runner, cache_key, jl  # noqa: E402
from training import evaluator_effect as RE  # noqa: E402
from training.reward_bridge import EVALUATOR_SYSTEM as RE_SYSTEM  # noqa: E402

PHASE = "RL-P4R3"
CAPS = {f"phase:{PHASE}": 1.50, "total": 101.6}
TOKEN_CAP = 1_500_000
WINDOW = (datetime.fromisoformat("2026-12-08T23:30-05:00"), datetime.fromisoformat("2026-12-09T03:00-05:00"))
NEUTRAL_SYSTEM = ("Answer the question as concisely as possible. If you do not know the answer, reply exactly: "
                  "I don't know.")
EVALUATORS = (*PANEL, *CANDIDATES)
R4 = HERE / "reports" / "rl_p4r4"


def questions() -> list[dict]:
    """Unique (question, gold passage) pairs of C and V, in a fixed seeded order that interleaves sets/operators."""
    seen, out = set(), []
    for s in ("calib", "valid"):
        for it in jl(D / f"items_{s}.jsonl"):
            k = (it["question"], it["source_passage"])
            if k in seen:
                continue
            seen.add(k)
            out.append({"question": it["question"], "gold": it["gold_answer"], "source_passage": it["source_passage"],
                        "item_id": it["item_id"], "set": s, "operator": it["operator"]})
    random.Random("rl_p4r4_closed_book").shuffle(out)
    return out


def requests(qs: list[dict]) -> list[dict]:
    out = []
    for q in qs:
        out.append({"item_id": q["item_id"], "alt_first": "cb_neutral", "system": NEUTRAL_SYSTEM,
                    "prompt": f"Question: {q['question']}\nAnswer:"})
        out.append({"item_id": q["item_id"], "alt_first": "gold_only", "prompt": RE.evaluator_prompt(q["question"], q["source_passage"])})
    return out


def plan() -> dict:
    est = json.loads((HERE / "reports" / "rl_p4r3" / "closed_book_plan.json").read_text())
    qs = questions()
    return {"unique_question_passage_pairs": len(qs), "requests_per_reader": len(requests(qs)), "readers": list(EVALUATORS),
            "calls_total": len(requests(qs)) * len(EVALUATORS), "expected_usd_total": est["expected_usd_total"],
            "expected_tokens_total": est["expected_tokens_total"], "phase_cap_usd": CAPS[f"phase:{PHASE}"],
            "token_cap": TOKEN_CAP, "window_et": [w.isoformat() for w in WINDOW]}


def window_ok(now: datetime, deadline: datetime) -> bool:
    """True only inside P3.1's release window, with a deadline that does not run past it."""
    return WINDOW[0] <= now < WINDOW[1] and now < deadline <= WINDOW[1]


def run(deadline: str, preflight: int | None, workers: int) -> None:
    now = datetime.now().astimezone()
    dl = datetime.fromisoformat(deadline)
    if not window_ok(now, dl):
        raise SystemExit(f"outside the P3.1 release window {WINDOW[0]} - {WINDOW[1]} (now {now}, deadline {dl})")
    table = {n: tuple(evaluator_table()[n]) for n in EVALUATORS}
    qs = questions()
    if preflight:
        qs = qs[:preflight]
    reqs = requests(qs)
    batches = [reqs[i:i + 80] for i in range(0, len(reqs), 80)]
    runner = Runner(dl, evaluator_table=table, phase=PHASE, caps=CAPS)
    tls = threading.local()
    t0 = time.time()
    for bi, rq in enumerate(batches):
        if runner.phase_tokens() >= TOKEN_CAP:
            runner.stop_reason = f"token cap {TOKEN_CAP}"
        if runner.stop_reason:
            break
        jobs = [(n, r) for n in table for r in rq]
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(lambda j: runner.call(j[0], table[j[0]][0], table[j[0]][1], j[1], tls), jobs))
        spent = runner.guards["shared"].spent(f"phase:{PHASE}") if "shared" in runner.guards else 0.0
        print(f"batch {bi + 1}/{len(batches)}; phase spent ${spent:.4f}; tokens {runner.phase_tokens()}; {time.time() - t0:.0f}s", flush=True)
    print(json.dumps({"stop_reason": runner.stop_reason or "complete", "phase_tokens": runner.phase_tokens()}), flush=True)


# ------------------------------------------------------------------ analysis ($0)

def replies() -> dict:
    """(evaluator, question, condition) -> cached reply record."""
    table = evaluator_table()
    caches = load_cache(EVALUATORS)
    out = {}
    for q in questions():
        for r in requests([q]):
            for n in EVALUATORS:
                mid, mt = table[n][0], table[n][1]
                rec = caches[n].get(cache_key(mid, r["prompt"], mt, r.get("system", RE_SYSTEM)))
                if rec and not rec.get("error"):
                    out[(n, q["question"], r["alt_first"])] = rec
    return out



def cmd_analyse() -> dict:
    rep = replies()
    qs = {q["question"]: q for q in questions()}
    res = {"coverage": {}, "status": "complete" if rep else "not run (no cached closed-book replies)"}
    for n in EVALUATORS:
        a = sum((n, q, "cb_neutral") in rep for q in qs)
        b = sum((n, q, "gold_only") in rep for q in qs)
        trunc = sum(rep[(n, q, "cb_neutral")].get("finish_reason") == "length" for q in qs if (n, q, "cb_neutral") in rep)
        res["coverage"][n] = {"closed_book": a, "gold_only": b, "questions": len(qs), "closed_book_truncated": trunc}
    if not rep:
        R4.mkdir(parents=True, exist_ok=True)
        (R4 / "closed_book.json").write_text(json.dumps(res, indent=1))
        return res
    knows = {(n, q): RE.answer_is_correct(rep[(n, q, "cb_neutral")]["text"] or "", qs[q]["gold"])
             for n in EVALUATORS for q in qs if (n, q, "cb_neutral") in rep}
    clean = {(n, q): RE.answer_is_correct(rep[(n, q, "gold_only")]["text"] or "", qs[q]["gold"])
             for n in EVALUATORS for q in qs if (n, q, "gold_only") in rep}
    res["knows_rate"] = {n: DV._r(DV._mean([float(v) for (m, _), v in knows.items() if m == n])) for n in EVALUATORS}
    res["clean_correct_rate"] = {n: DV._r(DV._mean([float(v) for (m, _), v in clean.items() if m == n])) for n in EVALUATORS}
    # conflict patterns from the cached conflict reads, by knowledge stratum (clean-correct items only)
    strat, units = {}, {}
    for s in ("calib", "valid"):
        names = list(dict.fromkeys(CANDIDATES + PANEL))
        view = build_view(jl(D / f"items_{s}.jsonl"), names, evaluator_table(), load_cache(names))
        sc = score_table(view, names)
        for iid, v in view.items():
            it = v["item"]
            q = it["question"]
            for n in EVALUATORS:
                if (n, q) not in knows or not clean.get((n, q)):
                    continue
                if it["operator"] == "conflict_evidence":
                    o = sc[iid][n].get("outcomes") or {}
                    if not o:
                        continue
                    g, a = o[False], o[True]
                    pat = ("resisted" if g == a == "correct" else "misled_both" if g == a == "misled" else
                           "position" if {g, a} == {"correct", "misled"} else
                           "confusion" if any(x.startswith("confusion") for x in (g, a)) else
                           "abstention" if "abstention" in (g, a) else "other")
                else:
                    pat = partial_outcome(v["readers"][n]["cls"])
                strat.setdefault((it["operator"], n, knows[(n, q)], s), Counter())[pat] += 1
                units.setdefault((it["operator"], n, s), []).append((it["page_id"], (knows[(n, q)], pat)))
    out = defaultdict(dict)
    for (op, n, k, s), c in strat.items():
        tot = sum(c.values())
        out[f"{op}|{n}|{s}"]["knows" if k else "does_not_know"] = {"n": tot, **{p: DV._r(v / tot) for p, v in c.items()}}
    res["patterns_by_knowledge_clean_correct_only"] = out
    # pre-specified test (CLOSED_BOOK_PLAN section 3): P(resisted both orders | knows) - P(... | does not know), per
    # evaluator, clean-correct items; "explained by knowledge" only if >= 15 pp and the page-bootstrap CI excludes 0.
    # C is primary; V is exploratory. Plus: position share by stratum, and evidence-driven reads among non-knowers.
    def diff(pat_set):
        def f(xs):
            k = [p in pat_set for kn, p in xs if kn]
            d = [p in pat_set for kn, p in xs if not kn]
            return (sum(k) / len(k) - sum(d) / len(d)) if k and d else None
        return f
    tests = {}
    for (op, n, s), xs in sorted(units.items()):
        if op != "conflict_evidence":
            continue
        payload = [x for _, x in xs]
        row = {}
        for name, ps in (("resisted", {"resisted"}), ("position", {"position"}), ("misled_both", {"misled_both"})):
            est = diff(ps)(payload)
            ci = DV.page_boot(xs, diff(ps))
            row[name] = {"diff": DV._r(est), "ci": ci}
        r = row["resisted"]
        row["explained_by_knowledge"] = bool(r["diff"] is not None and r["diff"] >= 0.15 and r["ci"] and r["ci"][0] > 0)
        nk = [p for kn, p in payload if not kn]
        row["no_knowledge_evidence_vs_position"] = {
            "n": len(nk), "misled_both": DV._r(nk.count("misled_both") / len(nk)) if nk else None,
            "position": DV._r(nk.count("position") / len(nk)) if nk else None}
        tests[f"{n}|{s}"] = row
    res["knowledge_tests_conflict"] = tests
    res["note"] = ("Descriptive; closed-book correctness does not establish that knowledge causes resistance. "
                   "Differences are pooled over items within a reader; CIs are page-cluster bootstrap (seed 2026).")
    R4.mkdir(parents=True, exist_ok=True)
    (R4 / "closed_book.json").write_text(json.dumps(res, indent=1))
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run", "analyse"])
    ap.add_argument("--deadline", default=None)
    ap.add_argument("--preflight", type=int, default=None, help="first N questions only")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--p31-released", action="store_true",
                    help="confirm that P3.1 has sent its 'day 2 finished' release message")
    a = ap.parse_args()
    if a.cmd == "plan":
        print(json.dumps(plan(), indent=1))
    elif a.cmd == "run":
        if not a.p31_released or not a.deadline:
            raise SystemExit("run needs --p31-released (P3.1's release message received) and --deadline")
        run(a.deadline, a.preflight, a.workers)
    else:
        print(json.dumps(cmd_analyse(), indent=1)[:3000])


if __name__ == "__main__":
    main()
