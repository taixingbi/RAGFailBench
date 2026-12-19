"""Paper 3 manuscript audit (D110). CPU only, offline, $0.

Checks the LaTeX manuscript in ``paper/`` against its sources:

1. every number written through a claim macro (``\\cl``, ``\\clp``, ``\\clci``, ``\\clpci``) agrees, at the displayed
   precision, with the value read from the committed artifact through the claim registry
   (``scripts/paper3_claims.py``);
2. every design constant (``\\dc``) agrees with its configuration file, code constant or protocol document;
3. every number reported from a cited work (``\\lit``) appears in the verified full-text notes;
4. digits outside these macros are listed, so that untagged quantitative statements can be reviewed;
5. every citation key exists in ``paper/references.bib`` and every entry there passed metadata verification;
6. wording rules: no priority or "reward hacking" language, "Evaluator" not "Reader";
7. every figure and table the manuscript includes is a generated artifact that exists.

    python scripts/paper3_manuscript_audit.py --write-bib   # (re)build paper/references.bib from the cited keys
    python scripts/paper3_manuscript_audit.py               # audit; writes reports/paper3/manuscript_audit.json
                                                            # and docs/PAPER3_MANUSCRIPT_CLAIM_AUDIT.md
Exit status 1 if any check fails.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
PAPER = HERE / "paper"
OUT = HERE / "reports" / "paper3" / "manuscript_audit.json"
DOC = HERE / "docs" / "PAPER3_MANUSCRIPT_CLAIM_AUDIT.md"
sys.path.insert(0, str(HERE / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import paper3_claims as reg  # noqa: E402

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
DEC = "reports/paper3/decomposition.json"
VE = "validity_effectiveness/rl_p4a"
OPS = "../../src/ragfailbench/failures/llm_operators.py"
CFG = "configs/rl/rl_p4a_7b.yaml"


# ------------------------------------------------------------------ design constants and literature numbers

def _yaml(path: str, key: str):
    import yaml
    v = yaml.safe_load((HERE / path).read_text())
    for k in key.split("/"):
        v = v[k]
    return v


def _rewards():
    from ragfailbench.rl import rewards
    return rewards


def _text(path: str, needle: str, value):
    """``value`` is accepted if ``needle`` occurs literally in the file."""
    def f():
        if needle not in (HERE / path).read_text():
            raise KeyError(f"{needle!r} not found in {path}")
        return value
    return f


DESIGN = {
    "seeds": (lambda: reg.get(DEC, f"{VE}/grpo4_vs_base8/hierarchical/seeds"), DEC),
    "n-prompts": (lambda: reg.get(DEC, f"{VE}/grpo4_vs_base8/hierarchical/prompts"), DEC),
    "n-pages": (lambda: reg.get(DEC, f"{VE}/grpo4_vs_base8/hierarchical/clusters"), DEC),
    "n-per-op": (lambda: reg.get(DEC, f"{VE}/grpo1_vs_base1/per_operator/conflict_evidence/prompts"), DEC),
    "B": (lambda: reg.get(DEC, "provenance/bootstrap_resamples"), DEC),
    "conf-edit": (_text(OPS, "max_edit_ratio: float = 0.35", 0.35), OPS),
    "conf-len-lo": (_text(OPS, "if ratio < 0.7 or ratio > 1.3", 0.7), OPS),
    "conf-len-hi": (_text(OPS, "if ratio < 0.7 or ratio > 1.3", 1.3), OPS),
    "part-len-lo": (_text(OPS, "if ratio < 0.5 or ratio > 1.2", 0.5), OPS),
    "part-len-hi": (_text(OPS, "if ratio < 0.5 or ratio > 1.2", 1.2), OPS),
    "part-kept": (_text(OPS, "char_ngrams(source_passage)) < 0.4", 0.4), OPS),
    "topic": (_text(OPS, "topical_overlap(passage, question) < 0.3", 0.3), OPS),
    "shn-len-lo": (_text(OPS, "if words < 40 or words > 220", 40), OPS),
    "shn-len-hi": (_text(OPS, "if words < 40 or words > 220", 220), OPS),
    "shn-copy": (_text(OPS, "char_ngrams(source_passage)) > 0.6", 0.6), OPS),
    "shn-pool": (_text("docs/rl/RL_P3B_PROTOCOL.md", "same pool (50 other evaluation passages)", 50),
                 "docs/rl/RL_P3B_PROTOCOL.md"),
    "shn-thr": (_text("docs/rl/RL_P3B_PROTOCOL.md", "held-out valid **and** held-out effect ≥ 0.5", 0.5),
                "docs/rl/RL_P3B_PROTOCOL.md"),
    "shn-strict": (_text("docs/rl/RL_P4A_REPORT.md", "outrank gold for ≥ 2 of 3 held-out retrievers", 2),
                   "docs/rl/RL_P4A_REPORT.md"),
    "shn-ret": (_text("docs/rl/RL_P4A_REPORT.md", "outrank gold for ≥ 2 of 3 held-out retrievers", 3),
                "docs/rl/RL_P4A_REPORT.md"),
    "lora-r": (lambda: _yaml(CFG, "lora/r"), CFG),
    "lora-alpha": (lambda: _yaml(CFG, "lora/alpha"), CFG),
    "G": (lambda: _yaml(CFG, "grpo/num_generations"), CFG),
    "temp": (lambda: _yaml(CFG, "grpo/temperature"), CFG),
    "beta": (lambda: _yaml(CFG, "grpo/beta"), CFG),
    "prompts-per-step": (lambda: _yaml(CFG, "grpo/per_device_train_batch_size")
                         * _yaml(CFG, "grpo/gradient_accumulation_steps") / _yaml(CFG, "grpo/num_generations"), CFG),
    "completions-per-step": (lambda: _yaml(CFG, "grpo/per_device_train_batch_size")
                             * _yaml(CFG, "grpo/gradient_accumulation_steps"), CFG),
    "steps": (lambda: _yaml(CFG, "grpo/max_steps"), CFG),
    "lr": (lambda: float(_yaml(CFG, "grpo/learning_rate")), CFG),
    "warmup": (lambda: _yaml(CFG, "grpo/warmup_steps"), CFG),
    "maxlen": (lambda: _yaml(CFG, "grpo/max_completion_length"), CFG),
    "r-fi": (lambda: _rewards().FORMAT_INVALID_REWARD, "ragfailbench.rl.rewards"),
    "r-inv": (lambda: _rewards().INVALID_REWARD, "ragfailbench.rl.rewards"),
    "r-floor": (lambda: _rewards().VALID_FLOOR, "ragfailbench.rl.rewards"),
    "r-span": (lambda: _rewards().VALID_SPAN, "ragfailbench.rl.rewards"),
    "pen-max": (lambda: _rewards().MAX_PENALTY, "ragfailbench.rl.rewards"),
    "w-effect": (lambda: _rewards().RewardWeights().effect, "ragfailbench.rl.rewards"),
    "w-type": (lambda: _rewards().RewardWeights().type_correctness, "ragfailbench.rl.rewards"),
    "w-pres": (lambda: _rewards().RewardWeights().preservation, "ragfailbench.rl.rewards"),
    "w-div": (lambda: _rewards().RewardWeights().diversity, "ragfailbench.rl.rewards"),
    "w-qual": (lambda: _rewards().RewardWeights().quality, "ragfailbench.rl.rewards"),
    "ckpt-s11": (_text("docs/rl/RL_P4A_REPORT.md", "| Seed 11 (step 150)", 150), "docs/rl/RL_P4A_REPORT.md"),
    "ckpt-s22": (_text("docs/rl/RL_P4A_REPORT.md", "| Seed 22 (step 200)", 200), "docs/rl/RL_P4A_REPORT.md"),
    "ckpt-s33": (_text("docs/rl/RL_P4A_REPORT.md", "| Seed 33 (step 100)", 100), "docs/rl/RL_P4A_REPORT.md"),
    "kl-stop": (_text("docs/rl/RL_P4A_REPORT.md", "| 10-step mean KL in training | 0.5 |", 0.5),
                "docs/rl/RL_P4A_REPORT.md"),
    "leak-thr": (_text("docs/rl/RL_P4A_REPORT.md", "s33's leakage (+4.6 vs. +5 pp)", 5), "docs/rl/RL_P4A_REPORT.md"),
    "gpu-h": (_text("docs/rl/RL_P4A_REPORT.md", "6.02 GPU-hours", 6.02), "docs/rl/RL_P4A_REPORT.md"),
    "p3a-rel": (_text("docs/rl/RL_P3A_REPORT.md", "2. VE(G) vs best-of-8 B03: ≥ +10% relative and CI > 0", 10),
                "docs/rl/RL_P3A_REPORT.md"),
    "d073-keys": (_text("docs/DECISION_LOG.md", "so 32 reader-cache keys hold conflicting answers", 32),
                  "docs/DECISION_LOG.md"),
    "d073-share": (_text("docs/DECISION_LOG.md", "moves ~0.9% of candidates' VE", 0.9), "docs/DECISION_LOG.md"),
    "kappa-bar": (_text("reports/paper3/tables/T5_evaluator_agreement.md", "kappa >= 0.40 (G-P4R-1, failed)", 0.40),
                  "reports/paper3/tables/T5_evaluator_agreement.md"),
    "chance": (_text("reports/paper3/tables/T5_evaluator_agreement.md", "(chance 0.5)", 0.5),
               "reports/paper3/tables/T5_evaluator_agreement.md"),
    "p4r7-conf": (_text("reports/paper3/tables/T6_repair_tests.md", "106 conflict groups, 44 partial groups", 106),
                  "reports/paper3/tables/T6_repair_tests.md"),
    "p4r7-part": (_text("reports/paper3/tables/T6_repair_tests.md", "106 conflict groups, 44 partial groups", 44),
                  "reports/paper3/tables/T6_repair_tests.md"),
    "p4r9-q": (_text("reports/paper3/tables/T6_repair_tests.md", "160 development questions", 160),
               "reports/paper3/tables/T6_repair_tests.md"),
    "p4r9-g1": (_text("docs/rl/RL_P4R9_PROTOCOL.md", "distractor-retained is ≥ 6", 6), "docs/rl/RL_P4R9_PROTOCOL.md"),
    "p2-gain": (_text("docs/P2_REPORT.md", "cross-fitted static-routing gain of ≥ +10% valid samples per $", 10),
                "docs/P2_REPORT.md"),
    "d0-kappa": (_text("docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md", "| D0 reliability | κ ≥ 0.60 (or AC1 ≥ 0.70", 0.60),
                 "docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md"),
    "d0-ac1": (_text("docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md", "| D0 reliability | κ ≥ 0.60 (or AC1 ≥ 0.70", 0.70),
               "docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md"),
    "d2-bound": (_text("docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md", "CI upper bound < 5.25 pp", 5.25),
                 "docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md"),
    "rel-thr": (_text("docs/rl/RL_P4A_REPORT.md", "| A2 | Seed-mean relative ≥ 10% and", 10),
                "docs/rl/RL_P4A_REPORT.md"),
    "deff": (_text("docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md", "Power for Option 2 (deff 1.25):", 1.25),
             "docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md"),
    "cost": (_text("docs/PAPER3_RESEARCH_STATUS.md", "**Paper 3 spending ≈ $51.5:**", 51.5),
             "docs/PAPER3_RESEARCH_STATUS.md"),
}

FT = "docs/PAPER3_LITERATURE_FULLTEXT_D109.md"
LIT = {
    "riprag-asr": (FT, "0.72 / 0.82 / 0.78 for full RIPRAG", 0.72),
    "riprag-asr-wo": (FT, "0.17 / 0.61 / 0.14 \"w.o. BRPO\"", 0.17),
    "thorne-valid-sft": (FT, "Table 2: valid share SFT 0.49", 0.49),
    "thorne-valid-ppo": (FT, "valid share SFT 0.49 → PPO-input 0.54", 0.54),
    "thorne-ans-sft": (FT, "format-passing samples, SFT 0.64 → PPO-input 0.62", 0.64),
    "thorne-ans-ppo": (FT, "format-passing samples, SFT 0.64 → PPO-input 0.62", 0.62),
    "rainbow-transfer": (FT, "the ASR when transferring prompts is 50% of the ASR", 50),
}

# Wording rules (D109 novelty assessment section 5); allowed contexts are listed per pattern.
FORBIDDEN = [
    (r"\bfirst\b", ["first four", "gold first", "first-author", "properties first", "First, the", "validity-first"]),
    (r"\bnovel\b", []),
    (r"reward hacking", []),
    (r"for the first time", []),
    (r"\bwe discover", []),
    (r"\bReaders?\b", []),
    (r"\bequivalent\b", []),
    (r"\bstate-of-the-art\b", []),
]

# Digits outside the macros that are labels, not quantities.
ALLOWED = [r"RL-P\d[a-zA-Z0-9]*(?:--R\d+)?", r"RL-P4R\d*", r"G-P4a", r"G-P4R-1", r"G[1-4](?:--G4)?", r"\bP\d\b",
           r"best-of-\d", r"best-of-\$N\$", r"@\d", r"Qwen2\.5-7B-Instruct", r"Qwen2\.5-7B", r"Qwen2\.5",
           r"Llama~3\.3~70B", r"gemma-3-4b", r"GLM-4\.7", r"V3\.2", r"gpt-oss-120b", r"e5-small-v2",
           r"bge-base-en-v1\.5", r"K2\.5", r"M2\.5", r"Large~3", r"BM25", r"SPLADE\+\+", r"\bA[0-4]\b", r"\bD[0-4]\b",
           r"\bR[01]\b", r"\bv[2-4]\b", r"\bRQ[1-5]\b", r"\bC[1-5]\b", r"\bH[1-4]\b", r"Python 3\.1[12]",
           r"95\\%", r"seeds? \(?11, 22,? (?:and )?33\)?", r"steps 30, 50, 100, 150 and 200", r"seed (?:11|22|33)",
           r"\(?(?:19|20)\d\d\)?", r"\$N=4\$", r"\$n\$-gram", r"chance level", r"\[h\]|\[t\]", r"Eq\.~", r"XR2",
           r"\\eta\^2", r"\\textsuperscript", r"\bF1\b", r"Decomposition~?\s?[12]", r"\\tfrac\{\d\}\{\d\}",
           r"\\graphicspath\{.*\}", r"criterion 2", r"stage [12]", r"10-step", r"\[0,1\]", r"and 3\.12", r"\bAC1\b", r"Decomposition 1 and 2", r"and 2 \(Figures", r"p\{0\.\d+\\linewidth\}",
           r"starts at 96\\%"]


# ------------------------------------------------------------------ parsing

def strip_comments(t: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", t)


def tex_files() -> list[Path]:
    return [PAPER / "main.tex", PAPER / "macros.tex"] + sorted((PAPER / "sections").glob("*.tex"))


def macro_calls(text: str, name: str, nargs: int):
    """Yield (start, end, args) for \\name{..}{..} with balanced braces."""
    for m in re.finditer(r"\\" + name + r"(?![a-zA-Z])", text):
        i, args = m.end(), []
        for _ in range(nargs):
            if i >= len(text) or text[i] != "{":
                break
            depth, j = 0, i
            while j < len(text):
                depth += {"{": 1, "}": -1}.get(text[j], 0)
                if depth == 0:
                    break
                j += 1
            args.append(text[i + 1:j])
            i = j + 1
        if len(args) == nargs:
            yield m.start(), i, args


def parse_num(s: str):
    t = s.replace("$", "").replace("\\,", "").replace("{,}", "").replace("\\textminus", "-").replace("−", "-")
    t = t.replace("{", "").replace("}", "").strip()
    if t.lower() in WORDS:
        return float(WORDS[t.lower()]), 0
    m = re.fullmatch(r"([+-]?)(\d+(?:\.\d+)?)(?:e([+-]?\d+))?", t)
    if not m:
        return None, None
    dec = len(m.group(2).split(".")[1]) if "." in m.group(2) else 0
    val = float(m.group(1) + m.group(2) + (("e" + m.group(3)) if m.group(3) else ""))
    if m.group(3):
        dec = max(0, dec - int(m.group(3)))
    return val, dec


def agrees(text: str, value, scale: float = 1.0):
    if isinstance(value, (bool, str)):
        return str(value).lower() == text.strip().lower(), None
    shown, dec = parse_num(text)
    if shown is None:
        return False, "unparseable"
    tol = 0.5 * 10 ** (-dec) + 1e-9
    return abs(shown - scale * float(value)) <= tol, shown


def registry_values() -> dict:
    vals = {}
    for c in reg.REGISTRY:
        r = reg.check(c)
        vals[c["id"]] = {"value": r.get("value"), "registry_ok": r["ok"], "artifact": c["artifact"],
                         "key": c["key"] or "(derived)", "status": c["status"], "text": c["text"]}
    return vals


def location(path: Path, text: str, pos: int) -> str:
    return f"{path.relative_to(HERE)}:{text.count(chr(10), 0, pos) + 1}"


# ------------------------------------------------------------------ checks

def audit() -> dict:
    vals = registry_values()
    rows, problems, untagged, wording = [], [], [], []
    for f in tex_files():
        if f.name == "macros.tex":
            continue
        raw = f.read_text()
        text = strip_comments(raw)
        spans = []
        for name, n in (("clci", 3), ("clpci", 3), ("clp", 2), ("cl", 2), ("dc", 2), ("lit", 2)):
            for s, e, args in macro_calls(text, name, n):
                if any(a <= s < b for a, b in spans):
                    continue
                spans.append((s, e))
                loc = location(f, text, s)
                cid = args[0]
                if name in ("cl", "clp", "clci", "clpci"):
                    scale = 100.0 if name in ("clp", "clpci") else 1.0
                    parts = [(cid, args[1])] if n == 2 else [(cid + "/lo", args[1]), (cid + "/hi", args[2])]
                    for pid, shown in parts:
                        v = vals.get(pid)
                        if v is None:
                            problems.append(f"{loc}: unknown claim id {pid}")
                            continue
                        ok, parsed = agrees(shown, v["value"], scale)
                        rows.append({"kind": "claim", "id": pid, "shown": shown, "value": v["value"], "scale": scale,
                                     "ok": ok and v["registry_ok"], "where": loc, "artifact": v["artifact"],
                                     "key": v["key"], "status": v["status"]})
                        if not ok:
                            problems.append(f"{loc}: {pid} shows {shown!r}, artifact value {v['value']} (x{scale:g})")
                elif name == "dc":
                    if cid not in DESIGN:
                        problems.append(f"{loc}: unknown design constant {cid}")
                        continue
                    fn, src = DESIGN[cid]
                    try:
                        v = fn()
                    except (KeyError, FileNotFoundError) as e:
                        problems.append(f"{loc}: design constant {cid}: {e}")
                        continue
                    ok, _ = agrees(args[1], v)
                    rows.append({"kind": "design", "id": cid, "shown": args[1], "value": v, "ok": ok, "where": loc,
                                 "artifact": src, "key": "", "status": "design"})
                    if not ok:
                        problems.append(f"{loc}: design constant {cid} shows {args[1]!r}, source value {v}")
                else:
                    if cid not in LIT:
                        problems.append(f"{loc}: unknown literature number {cid}")
                        continue
                    path, needle, v = LIT[cid]
                    found = needle in (HERE / path).read_text()
                    ok = found and agrees(args[1], v)[0]
                    rows.append({"kind": "literature", "id": cid, "shown": args[1], "value": v, "ok": ok, "where": loc,
                                 "artifact": path, "key": needle, "status": "cited work"})
                    if not ok:
                        problems.append(f"{loc}: literature number {cid} not supported by {path}")
        # untagged digits
        masked = list(text)
        for s, e in spans:
            masked[s:e] = " " * (e - s)
        masked = "".join(masked)
        masked = re.sub(r"\\(?:eqref|ref|label|cite[pt]?|input|includegraphics|resizebox|begin|end|graphicspath|"
                        r"bibliography|bibliographystyle|documentclass|usepackage|setlist|newcommand|"
                        r"input)(?:\[[^\]]*\])?(?:\{[^{}]*\})+", " ", masked)
        masked = re.sub(r"\\(?:sub)*section\*?\{[^{}]*\}|\\paragraph\{[^{}]*\}|\\appendix|\\texttt\{[^{}]*\}|\\path\{[^{}]*\}", " ", masked)
        for pat in ALLOWED:
            masked = re.sub(pat, " ", masked)
        for m in re.finditer(r"\d", masked):
            line_start = masked.rfind("\n", 0, m.start()) + 1
            line_end = masked.find("\n", m.start())
            ctx = masked[line_start:line_end].strip()
            loc = location(f, text, m.start())
            if not untagged or untagged[-1]["where"] != loc:
                untagged.append({"where": loc, "context": re.sub(r"\s+", " ", ctx)[:140]})
        # wording
        plain = re.sub(r"\\cite[pt]?\{[^}]*\}", " ", text)
        for pat, allow in FORBIDDEN:
            for m in re.finditer(pat, plain, flags=re.I if pat != r"\bReaders?\b" else 0):
                ctx = plain[max(0, m.start() - 30):m.end() + 30]
                if any(a in ctx for a in allow):
                    continue
                wording.append({"where": location(f, text, m.start()), "match": m.group(0),
                                "context": re.sub(r"\s+", " ", ctx)})
    # citations
    alltext = "".join(strip_comments(f.read_text()) for f in tex_files())
    cited = sorted({k.strip() for m in re.finditer(r"\\cite[pt]?\{([^}]*)\}", alltext) for k in m.group(1).split(",")})
    bibkeys = set(re.findall(r"@\w+\{([^,]+),", (PAPER / "references.bib").read_text())) \
        if (PAPER / "references.bib").exists() else set()
    missing = [k for k in cited if k not in bibkeys]
    for k in missing:
        problems.append(f"citation {k} missing from paper/references.bib")
    ver = HERE / "reports" / "paper3" / "manuscript_bib_verification.json"
    bib_rows = json.loads(ver.read_text())["rows"] if ver.exists() else []
    unverified = sorted(r["key"] for r in bib_rows if not r["ok"])
    unverified += sorted(k for k in bibkeys if k not in {r["key"] for r in bib_rows})   # never checked
    manual = {"bi2026ragfailbench": "Paper 1 (accepted, no DOI yet); matches papers/bigdata2026-ragfailbench/README.md"}
    for k in unverified:
        if k not in manual:
            problems.append(f"bibliography entry {k} failed metadata verification")
    if not ver.exists():
        problems.append("reports/paper3/manuscript_bib_verification.json missing: run paper3_verify_bib.py")
    if wording:
        problems += [f"{w['where']}: wording rule: {w['match']!r} in '{w['context']}'" for w in wording]
    # figures and tables
    assets = []
    for f in tex_files():
        t = strip_comments(f.read_text())
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", t):
            p = HERE / "reports" / "paper3" / "figures" / m.group(1)
            assets.append(p)
        for m in re.finditer(r"\\input\{(\.\./reports/[^}]*)\}", t):
            assets.append((PAPER / m.group(1)).resolve())
    asset_rows = []
    for p in assets:
        ok = p.exists()
        asset_rows.append({"file": str(p.relative_to(HERE)), "exists": ok,
                           "sha256": hashlib.sha256(p.read_bytes()).hexdigest() if ok else None})
        if not ok:
            problems.append(f"missing figure or table {p}")
    return {"claims_and_constants": rows, "untagged_digits": untagged, "wording_flags": wording,
            "citations": {"cited": len(cited), "missing": missing, "unverified": unverified,
                          "manual_verification": {k: v for k, v in manual.items() if k in cited}},
            "assets": asset_rows, "problems": problems,
            "summary": {"claim_values": sum(r["kind"] == "claim" for r in rows),
                        "distinct_claim_ids": len({r["id"].split("/")[0] for r in rows if r["kind"] == "claim"}),
                        "design_constants": sum(r["kind"] == "design" for r in rows),
                        "literature_numbers": sum(r["kind"] == "literature" for r in rows),
                        "failed": sum(not r["ok"] for r in rows), "untagged_digit_lines": len(untagged),
                        "citations": len(cited), "figures_tables": len(asset_rows), "problems": len(problems)}}


def _drop_notes(entry: str) -> str:
    """Remove ``note`` fields: in the source bib they hold verification remarks, not citation text."""
    m = re.search(r"\n\s*note\s*=\s*\{", entry)
    if not m:
        return entry
    depth, j = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(entry[j], 0)
        j += 1
    j += 1 if j < len(entry) and entry[j] == "," else 0
    return _drop_notes(entry[:m.start()] + entry[j:])


def write_bib() -> None:
    alltext = "".join(strip_comments(f.read_text()) for f in tex_files())
    cited = sorted({k.strip() for m in re.finditer(r"\\cite[pt]?\{([^}]*)\}", alltext) for k in m.group(1).split(",")})
    src = (HERE / "docs" / "paper3_references.bib").read_text() + "\n" + (PAPER / "bib_additions.bib").read_text()
    entries = {m.group(2): m.group(0) for m in re.finditer(r"@(\w+)\{([^,]+),.*?\n\}", src, re.S)}
    missing = [k for k in cited if k not in entries]
    if missing:
        raise SystemExit(f"cited but not in any source bib: {missing}")
    out = ("% Generated by scripts/paper3_manuscript_audit.py --write-bib from docs/paper3_references.bib and\n"
           "% paper/bib_additions.bib: only the entries the manuscript cites. Do not edit by hand.\n\n")
    out += "\n\n".join(_drop_notes(entries[k]) for k in cited) + "\n"
    (PAPER / "references.bib").write_text(out)
    print(f"wrote paper/references.bib: {len(cited)} entries")


def write_doc(res: dict) -> None:
    s = res["summary"]
    lines = ["# Paper 3 — Manuscript claim-to-evidence audit (D110)", "",
             "Generated by `scripts/paper3_manuscript_audit.py`; do not edit by hand. Every number in the manuscript",
             "is written through a macro that names its source. The audit reads each source and checks the displayed",
             "value at the displayed precision.", "",
             "| Item | Count |", "|---|---|",
             f"| Claim values checked (registry → committed artifact) | {s['claim_values']} "
             f"({s['distinct_claim_ids']} claim IDs) |",
             f"| Design constants checked (config, code, protocol) | {s['design_constants']} |",
             f"| Numbers from cited works checked (full-text notes) | {s['literature_numbers']} |",
             f"| Failed | {s['failed']} |",
             f"| Lines with digits outside the macros (listed below for review) | {s['untagged_digit_lines']} |",
             f"| Citations (all in `paper/references.bib`) | {s['citations']} |",
             f"| Figures and tables included | {s['figures_tables']} |",
             f"| Problems | {s['problems']} |", ""]
    if res["problems"]:
        lines += ["## Problems", ""] + [f"- {p}" for p in res["problems"]] + [""]
    lines += ["## Claims and constants", "", "| Where | ID | Shown | Source value | Source | Status | OK |",
              "|---|---|---|---|---|---|---|"]
    for r in res["claims_and_constants"]:
        val = r["value"] if not isinstance(r["value"], float) else f"{r['value']:.6g}"
        sc = " (×100)" if r.get("scale") == 100.0 else ""
        lines.append(f"| {r['where']} | {r['id']} | {r['shown'].replace('|', '/')} | {val}{sc} | `{r['artifact']}` | "
                     f"{r['status']} | {'yes' if r['ok'] else '**no**'} |")
    lines += ["", "## Digits outside the macros", "",
              "Labels and identifiers (phase names, model names, seeds, section and figure numbers, years) are removed",
              "before this scan. What remains is listed so that a reviewer can confirm it is not an untagged result.", "",
              "| Where | Context |", "|---|---|"]
    lines += [f"| {u['where']} | {u['context'].replace('|', '/')} |" for u in res["untagged_digits"]]
    lines += ["", "## Figures and tables", "", "| File | SHA-256 |", "|---|---|"]
    lines += [f"| `{a['file']}` | `{(a['sha256'] or 'MISSING')[:16]}…` |" for a in res["assets"]]
    lines.append("")
    DOC.write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-bib", action="store_true")
    a = ap.parse_args()
    if a.write_bib:
        write_bib()
        return
    res = audit()
    OUT.write_text(json.dumps(res, indent=1, default=str) + "\n")
    write_doc(res)
    print(json.dumps(res["summary"]))
    for p in res["problems"]:
        print("  PROBLEM", p)
    if res["problems"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
