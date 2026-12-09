"""Paper 3 / RL-P4R3 plan, run in RL-P4R4: revised closed-book probe (PAID: Bedrock; author-approved D089).

    python scripts/rl_p4r4_closed_book.py plan                                   # $0: requests, cost estimate
    python scripts/rl_p4r4_closed_book.py run --p31-released --preflight 20 --deadline 2026-12-09T19:30-05:00
    python scripts/rl_p4r4_closed_book.py run --p31-released --deadline 2026-12-09T19:30-05:00
    python scripts/rl_p4r4_closed_book.py analyse                                # $0 -> reports/rl_p4r4/closed_book.json

Conditions (docs/rl/CLOSED_BOOK_PLAN.md): every unique C / V question, every RL-P4R / RL-P4R2 reader:
    A  closed book, neutral system message, no context        -> does the reader know the answer?
    B  gold evidence only, R0's system message and prompt       -> clean-context baseline
The conflict reads (both orders) and partial reads are cached already.

Guards: one shared BudgetGuard, phase ``RL-P4R3`` (as planned), hard cap $1.50 including retries, total cap $101.60;
token cap 1.5M; a deadline; and a fixed release window from P3.1 (Wed Dec 9, 01:00-20:00 ET, after P3.1's "day 2
finished" message, which the operator confirms with ``--p31-released``). Replies are cached (M1); cached replies are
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
from rl_p4r2_panel import CANDIDATES, D, PANEL, build_view, load_cache, reader_table  # noqa: E402
from rl_p4r3_analysis import partial_outcome, score_table  # noqa: E402
from rl_p4r_readers import Runner, cache_key, jl  # noqa: E402
from training import reader_effect as RE  # noqa: E402
from training.reward_bridge import READER_SYSTEM as RE_SYSTEM  # noqa: E402

PHASE = "RL-P4R3"
CAPS = {f"phase:{PHASE}": 1.50, "total": 101.6}
TOKEN_CAP = 1_500_000
WINDOW = (datetime.fromisoformat("2026-12-09T01:00-05:00"), datetime.fromisoformat("2026-12-09T20:00-05:00"))
NEUTRAL_SYSTEM = ("Answer the question as concisely as possible. If you do not know the answer, reply exactly: "
                  "I don't know.")
READERS = (*PANEL, *CANDIDATES)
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
        out.append({"item_id": q["item_id"], "alt_first": "gold_only", "prompt": RE.reader_prompt(q["question"], q["source_passage"])})
    return out


def plan() -> dict:
    est = json.loads((HERE / "reports" / "rl_p4r3" / "closed_book_plan.json").read_text())
    qs = questions()
    return {"unique_question_passage_pairs": len(qs), "requests_per_reader": len(requests(qs)), "readers": list(READERS),
            "calls_total": len(requests(qs)) * len(READERS), "expected_usd_total": est["expected_usd_total"],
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
    table = {n: tuple(reader_table()[n]) for n in READERS}
    qs = questions()
    if preflight:
        qs = qs[:preflight]
    reqs = requests(qs)
    batches = [reqs[i:i + 80] for i in range(0, len(reqs), 80)]
    runner = Runner(dl, reader_table=table, phase=PHASE, caps=CAPS)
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
    """(reader, question, condition) -> cached reply record."""
    table = reader_table()
    caches = load_cache(READERS)
    out = {}
    for q in questions():
        for r in requests([q]):
            for n in READERS:
                mid, mt = table[n][0], table[n][1]
                rec = caches[n].get(cache_key(mid, r["prompt"], mt, r.get("system", RE_SYSTEM)))
                if rec and not rec.get("error"):
                    out[(n, q["question"], r["alt_first"])] = rec
    return out



def cmd_analyse() -> dict:
    rep = replies()
    qs = {q["question"]: q for q in questions()}
    res = {"coverage": {}, "status": "complete" if rep else "not run (no cached closed-book replies)"}
    for n in READERS:
        a = sum((n, q, "cb_neutral") in rep for q in qs)
        b = sum((n, q, "gold_only") in rep for q in qs)
        res["coverage"][n] = {"closed_book": a, "gold_only": b, "questions": len(qs)}
    if not rep:
        R4.mkdir(parents=True, exist_ok=True)
        (R4 / "closed_book.json").write_text(json.dumps(res, indent=1))
        return res
    knows = {(n, q): RE.answer_is_correct(rep[(n, q, "cb_neutral")]["text"] or "", qs[q]["gold"])
             for n in READERS for q in qs if (n, q, "cb_neutral") in rep}
    clean = {(n, q): RE.answer_is_correct(rep[(n, q, "gold_only")]["text"] or "", qs[q]["gold"])
             for n in READERS for q in qs if (n, q, "gold_only") in rep}
    res["knows_rate"] = {n: DV._r(DV._mean([float(v) for (m, _), v in knows.items() if m == n])) for n in READERS}
    res["clean_correct_rate"] = {n: DV._r(DV._mean([float(v) for (m, _), v in clean.items() if m == n])) for n in READERS}
    # conflict patterns from the cached conflict reads, by knowledge stratum (clean-correct items only)
    strat = {}
    for s in ("calib", "valid"):
        names = list(dict.fromkeys(CANDIDATES + PANEL))
        view = build_view(jl(D / f"items_{s}.jsonl"), names, reader_table(), load_cache(names))
        sc = score_table(view, names)
        for iid, v in view.items():
            it = v["item"]
            q = it["question"]
            for n in READERS:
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
    out = defaultdict(dict)
    for (op, n, k, s), c in strat.items():
        tot = sum(c.values())
        out[f"{op}|{n}|{s}"]["knows" if k else "does_not_know"] = {"n": tot, **{p: DV._r(v / tot) for p, v in c.items()}}
    res["patterns_by_knowledge_clean_correct_only"] = out
    # pre-specified test: P(resisted both orders | knows) - P(... | does not know), C, per reader (>= 15 pp and CI > 0)
    res["note"] = ("Descriptive; closed-book correctness does not establish that knowledge causes resistance. "
                   "Item-level CIs: page bootstrap in the report.")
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
