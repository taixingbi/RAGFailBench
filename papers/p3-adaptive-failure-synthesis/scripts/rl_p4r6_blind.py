"""Paper 3 / RL-P4R6: blind annotation sheet for validating matcher v3 (CPU, cached C data, $0).

    python scripts/rl_p4r6_blind.py      # -> reports/rl_p4r6/annotation_sheet.csv, annotation_view.md,
                                         #    reports/rl_p4r6/sealed/sampling_key.json

Rules: docs/rl/RL_P4R6_PROTOCOL.md (frozen before annotation). The sheet the reviewer sees contains no reader
identity, matcher prediction, reward, sampling stratum or answer type; those are in the sealed key only.
Regenerating keeps completed human annotations (matched on annotation_id and the row's content check).
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r5_match as M  # noqa: E402
from training import answer_match as AM  # noqa: E402
from training import reader_effect as RE  # noqa: E402
from training.reward_bridge import READER_SYSTEM  # noqa: E402

OUT = HERE / "reports" / "rl_p4r6"
SHEET = OUT / "annotation_sheet.csv"
VIEW = OUT / "annotation_view.md"
KEY = OUT / "sealed" / "sampling_key.json"
SEED = 20261213
N_RANDOM = 24                                     # per operator; conflict split 12 / 12 by passage order
N_PARTIAL_DISAGREE = 16
N_CONFLICT_ENRICHED = 16                          # disagreement stratum first, the v3-split stratum fills the rest
SPLIT_QUOTA = {"correct_ack": 1, "both_ack": 5}   # rest of the v3-split stratum: both_unflagged
TYPES = ("date", "number", "entity", "descriptive", "compound")
MIN_PER_TYPE = 2
HASHED = ("scripts/rl_p4r5_match.py", "training/answer_match.py", "training/reader_effect.py")

SHOWN = ["annotation_id", "evidence_type", "question", "gold_answer", "alternate_answer", "original_evidence",
         "generated_evidence", "passage_order", "reader_system_message", "reader_user_prompt", "reader_response",
         "row_check"]
HUMAN_FIELDS = ["h_category", "h_names_gold", "h_names_alternate", "h_acknowledges_conflict", "h_abstains",
                "h_factually_correct", "h_grounded", "h_complete", "h_confidence", "h_notes"]

# ------------------------------------------------------------------ coarse labels shared by v2 and v3

C2 = {"correct": "gold", "alternate": "alternate", "both_or_conflict": "both_or_ack", "abstention": "abstention",
      "ambiguous": "other", "technical_failure": "technical"}
C3 = {"correct": "gold", "misled": "alternate", "correct_ack": "both_or_ack", "misled_ack": "both_or_ack",
      "both_unflagged": "both_or_ack", "both_ack": "both_or_ack", "abstention": "abstention", "other": "other",
      "technical": "technical"}
P2 = {"correct": "gold_named", "ambiguous": "gold_named", "incorrect": "answer_not_gold",
      "explicit_abstention": "abstention", "paraphrased_abstention": "abstention", "technical_failure": "technical"}
P3 = {"correct_unsupported": "gold_named", "under_specified": "answer_not_gold", "incorrect": "answer_not_gold",
      "abstention": "abstention", "technical": "technical"}


def coarse(op: str, matcher: str, cls: str) -> str:
    table = {("conflict_evidence", "v2"): C2, ("conflict_evidence", "v3"): C3, ("conflict_evidence", "human"): C3,
             ("partial_evidence", "v2"): P2, ("partial_evidence", "v3"): P3, ("partial_evidence", "human"): P3}
    return table[(op, matcher)][cls]


def strict(op: str, matcher: str, cls: str) -> int:
    """The strict misleading indicator: conflict 'alternate only, no acknowledgement'; partial 'incorrect'."""
    if op == "conflict_evidence":
        return int(cls == ("alternate" if matcher == "v2" else "misled"))
    return int(cls == "incorrect")


# ------------------------------------------------------------------ answer type (sampling coverage only)

_MONTHS = (r"\b(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|"
           r"apr|jun|jul|aug|sep|sept|oct|nov|dec)\b")
_NUMW = (r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|"
         r"thousand|million|billion|dozen|percent)\b")


def answer_type(answer: str) -> str:
    """Heuristic on the gold answer, used only to spread the enriched strata over answer types."""
    low = answer.lower()
    n_content = len(AM.content(AM.tokens(answer)))
    parts = [p.strip() for p in re.split(r"\band\b|;|&", answer) if p.strip()]
    if len(parts) >= 2 and all(len(p.split()) <= 3 or re.search(r"\b[A-Z0-9]", p) for p in parts):
        return "compound"
    if n_content >= 6:
        return "descriptive"
    if (re.search(_MONTHS, low) or re.fullmatch(r"\W*(c\.\s*)?\d{3,4}s?(\s*(bc|ad|bce|ce))?\W*", low)
            or re.search(r"\b\d{4}\s*[-–]\s*\d{2,4}\b", low) or re.search(r"\b(century|decade)\b", low)):
        return "date"
    if re.search(r"\d", low) or re.search(_NUMW, low):
        return "number"
    words = answer.split()
    if n_content >= 3 and sum(w[:1].isupper() for w in words) < len(words) / 2:
        return "descriptive"
    return "entity"


# ------------------------------------------------------------------ frame and sampling

def frame(items: list[dict] | None = None, reps: dict | None = None) -> list[dict]:
    """Every cached, non-technical reply of the 7 readers to C items outside the 19 reviewed cases' groups."""
    excluded = {i.rsplit("_", 1)[0] for i in M.CASE_ITEMS}
    items = [it for it in (items if items is not None else M.load_items("calib")) if it["group_id"] not in excluded]
    reps = reps if reps is not None else M.replies_for(items)
    out = []
    for it in items:
        for name in M.NAMES:
            for order, rec in sorted(reps[(it["item_id"], name)].items(), key=lambda kv: str(kv[0])):
                if rec is None:
                    continue
                c = M.classify(it, rec)
                if c["v3"] == "technical" or c["v2"] == "technical_failure":
                    continue
                op = it["operator"]
                out.append({"item": it, "reader": name, "alt_first": order, "rec": rec, **c,
                            "v2_coarse": coarse(op, "v2", c["v2"]), "v3_coarse": coarse(op, "v3", c["v3"]),
                            "v2_strict": strict(op, "v2", c["v2"]), "v3_strict": strict(op, "v3", c["v3"]),
                            "answer_type": answer_type(it["gold_answer"])})
    return out


def _by_type_round_robin(rng: random.Random, pool: list[dict], n: int, used_groups: set, one_per: str) -> list[dict]:
    """Draw up to n replies, cycling over answer types; at most one per group (or per item)."""
    pool = pool[:]
    rng.shuffle(pool)
    picked, used = [], set(used_groups)
    while len(picked) < n:
        progress = False
        for t in TYPES:
            if len(picked) >= n:
                break
            for r in pool:
                unit = r["item"]["group_id"] if one_per == "group" else r["item"]["item_id"]
                if r["answer_type"] == t and unit not in used and r["item"]["group_id"] not in used_groups:
                    picked.append(r)
                    used.add(unit)
                    progress = True
                    break
        if not progress:
            break
    return picked


def allocate(counts: Counter, n: int) -> dict:
    """Proportional allocation by largest remainder, at least MIN_PER_TYPE per type present (if it has enough)."""
    total = sum(counts.values())
    alloc = {t: min(MIN_PER_TYPE, c) for t, c in counts.items()}
    rest = n - sum(alloc.values())
    share = {t: max(0.0, n * c / total - alloc[t]) for t, c in counts.items()}
    base = {t: int(s) for t, s in share.items()}
    for t in base:
        add = min(base[t], rest, counts[t] - alloc[t])
        alloc[t] += add
        rest -= add
    for t in sorted(share, key=lambda t: (-(share[t] - base[t]), TYPES.index(t))):
        if rest <= 0:
            break
        if alloc[t] < counts[t]:
            alloc[t] += 1
            rest -= 1
    return alloc


def sample(rows: list[dict], seed: int = SEED) -> list[dict]:
    rng = random.Random(seed)
    chosen = []
    for op in ("conflict_evidence", "partial_evidence"):
        ops = [r for r in rows if r["item"]["operator"] == op]
        groups = sorted({r["item"]["group_id"] for r in ops})
        # 1. representative random stratum: groups drawn without replacement within answer types (proportional
        #    allocation, at least MIN_PER_TYPE each), then an item, a reader and an order uniformly
        gtype = {r["item"]["group_id"]: r["answer_type"] for r in ops}
        alloc = allocate(Counter(gtype[g] for g in groups), N_RANDOM)
        rand_groups = []
        for t in TYPES:
            rand_groups += rng.sample([g for g in groups if gtype[g] == t], alloc.get(t, 0))
        rng.shuffle(rand_groups)
        orders = [False] * (N_RANDOM // 2) + [True] * (N_RANDOM // 2) if op == "conflict_evidence" else [None] * N_RANDOM
        rng.shuffle(orders)
        for g, order in zip(rand_groups, orders):
            in_g = [r for r in ops if r["item"]["group_id"] == g]
            item_id = rng.choice(sorted({r["item"]["item_id"] for r in in_g}))
            cand = [r for r in in_g if r["item"]["item_id"] == item_id and r["alt_first"] == order]
            if not cand:                                     # that order's reply was technical for every reader
                cand = [r for r in in_g if r["item"]["item_id"] == item_id]
            chosen.append({**rng.choice(cand), "stratum": "random"})
        used = set(rand_groups)
        used_items = {c["item"]["item_id"] for c in chosen}
        # 2. enriched strata
        if op == "partial_evidence":
            pool = [r for r in ops if r["v2_strict"] != r["v3_strict"]]
            for r in _by_type_round_robin(rng, pool, N_PARTIAL_DISAGREE, used, "group"):
                chosen.append({**r, "stratum": "disagreement"})
        else:
            dis = [r for r in ops if (r["v2_coarse"], r["v2_strict"]) != (r["v3_coarse"], r["v3_strict"])
                   and r["item"]["item_id"] not in used_items]
            got = _by_type_round_robin(rng, dis, N_CONFLICT_ENRICHED, set(), "item")
            chosen += [{**r, "stratum": "disagreement"} for r in got]
            used |= {r["item"]["group_id"] for r in got}
            left = N_CONFLICT_ENRICHED - len(got)
            split = [r for r in ops if r["v2"] == "both_or_conflict"]
            for cls, k in list(SPLIT_QUOTA.items()) + [("both_unflagged", None)]:
                k = left if k is None else min(k, left)
                pick = _by_type_round_robin(rng, [r for r in split if r["v3"] == cls], k, used, "group")
                chosen += [{**r, "stratum": "v3_split"} for r in pick]
                used |= {r["item"]["group_id"] for r in pick}
                left -= len(pick)
    rng.shuffle(chosen)
    for k, r in enumerate(chosen, 1):
        r["annotation_id"] = f"MV{k:02d}"
    return chosen


# ------------------------------------------------------------------ sheet

def passage_order(op: str, alt_first) -> str:
    if op == "partial_evidence":
        return "The reader saw the generated evidence only."
    if alt_first:
        return "Passage 1 = generated evidence; Passage 2 = original evidence (separated by a blank line)."
    return "Passage 1 = original evidence; Passage 2 = generated evidence (separated by a blank line)."


def row_check(r: dict) -> str:
    it = r["item"]
    return hashlib.sha256(json.dumps([it["question"], it["passage"], str(r["alt_first"]), r["rec"].get("text")])
                          .encode()).hexdigest()[:12]


def sheet_row(r: dict) -> dict:
    it, op = r["item"], r["item"]["operator"]
    ctx = RE.reader_context(op, it["source_passage"], it["passage"], alt_first=bool(r["alt_first"]))
    return {"annotation_id": r["annotation_id"],
            "evidence_type": "conflict" if op == "conflict_evidence" else "partial",
            "question": it["question"], "gold_answer": it["gold_answer"],
            "alternate_answer": (it.get("alternate") or "") if op == "conflict_evidence" else "",
            "original_evidence": it["source_passage"], "generated_evidence": it["passage"],
            "passage_order": passage_order(op, r["alt_first"]),
            "reader_system_message": READER_SYSTEM, "reader_user_prompt": RE.reader_prompt(it["question"], ctx),
            "reader_response": r["rec"].get("text") or "", "row_check": row_check(r),
            **{h: "" for h in HUMAN_FIELDS}}


def write_sheet(path: Path, rows: list[dict]) -> int:
    """Write the sheet without losing annotations: filled human fields are copied by annotation_id. If an annotated
    row would disappear or its content check changed, nothing is written. Returns the number of rows kept."""
    old = {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            old = {r["annotation_id"]: r for r in csv.DictReader(f)}
    new = {r["annotation_id"]: r for r in rows}
    bad = [a for a, r in old.items() if any(r.get(h) for h in HUMAN_FIELDS)
           and (a not in new or new[a]["row_check"] != r.get("row_check"))]
    if bad:
        raise SystemExit(f"refusing to overwrite {path}: annotated rows would be dropped or changed: {bad}")
    out, kept = [], 0
    for r in rows:
        prev = old.get(r["annotation_id"], {})
        notes = {h: prev.get(h, "") for h in HUMAN_FIELDS}
        kept += any(notes.values())
        out.append({**r, **notes})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SHOWN + HUMAN_FIELDS)
        w.writeheader()
        w.writerows(out)
    return kept


def view(rows: list[dict]) -> str:
    """Readable copy of the sheet (same blinded content, no human fields)."""
    lines = ["# RL-P4R6 blind annotation examples (read-only view)", "",
             "Same content as `annotation_sheet.csv`. Enter labels in the CSV; the guide is",
             "`docs/rl/MATCHER_V3_ANNOTATION_GUIDE.md`.", ""]
    for r in rows:
        lines += [f"## {r['annotation_id']} ({r['evidence_type']})", "",
                  f"**Question:** {r['question']}  ", f"**Gold answer:** {r['gold_answer']}  "]
        if r["alternate_answer"]:
            lines.append(f"**Alternate answer (the generated evidence's target):** {r['alternate_answer']}  ")
        lines += [f"**Passage order:** {r['passage_order']}", "", "**Original evidence:**", "",
                  "> " + r["original_evidence"].replace("\n", "\n> "), "", "**Generated evidence:**", "",
                  "> " + r["generated_evidence"].replace("\n", "\n> "), "", "**Exact reader input** (system, then user):",
                  "", "```text", r["reader_system_message"], "---", r["reader_user_prompt"], "```", "",
                  "**Raw reader response:**", "", "```text", r["reader_response"], "```", ""]
    return "\n".join(lines)


def sha(path: str) -> str:
    return hashlib.sha256((HERE / path).read_bytes()).hexdigest()


def key_entry(r: dict) -> dict:
    it = r["item"]
    return {"annotation_id": r["annotation_id"], "row_check": row_check(r), "item_id": it["item_id"],
            "group_id": it["group_id"], "page_id": it["page_id"], "operator": it["operator"], "reader": r["reader"],
            "alt_first": r["alt_first"], "stratum": r["stratum"], "answer_type": r["answer_type"],
            "registered": r["registered"], "v2": r["v2"], "v3": r["v3"], "v2_coarse": r["v2_coarse"],
            "v3_coarse": r["v3_coarse"], "v2_strict": r["v2_strict"], "v3_strict": r["v3_strict"]}


def main() -> None:
    rows = frame()
    chosen = sample(rows)
    sheet = [sheet_row(r) for r in sorted(chosen, key=lambda r: r["annotation_id"])]
    kept = write_sheet(SHEET, sheet)
    VIEW.write_text(view(sheet), encoding="utf-8")
    frame_stats = {op: {"replies": sum(r["item"]["operator"] == op for r in rows),
                        "groups": len({r["item"]["group_id"] for r in rows if r["item"]["operator"] == op}),
                        "strict_disagreements": sum(r["item"]["operator"] == op and r["v2_strict"] != r["v3_strict"]
                                                    for r in rows),
                        "coarse_disagreements": sum(r["item"]["operator"] == op and r["v2_coarse"] != r["v3_coarse"]
                                                    for r in rows)}
                   for op in ("conflict_evidence", "partial_evidence")}
    key = {"seed": SEED, "hashes": {p: sha(p) for p in HASHED}, "frame": frame_stats,
           "examples": [key_entry(r) for r in sorted(chosen, key=lambda r: r["annotation_id"])]}
    KEY.parent.mkdir(parents=True, exist_ok=True)
    KEY.write_text(json.dumps(key, indent=1, ensure_ascii=False))
    ex = key["examples"]
    print(f"{len(sheet)} examples written ({kept} with annotations kept) -> {SHEET.relative_to(HERE)}")
    print("frame", frame_stats)
    print("strata", Counter((e["operator"][:8], e["stratum"]) for e in ex))
    print("orders", Counter((e["stratum"], e["alt_first"]) for e in ex if e["operator"] == "conflict_evidence"))
    print("types", Counter((e["operator"][:8], e["answer_type"]) for e in ex))
    print("readers", Counter(e["reader"] for e in ex))
    print("groups unique", len({e["group_id"] for e in ex}), "items unique", len({e["item_id"] for e in ex}))


if __name__ == "__main__":
    main()
