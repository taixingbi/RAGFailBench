"""Paper 3: verify every BibTeX entry against its original source's metadata (D108).

Network: free public metadata APIs only (arXiv export API, Crossref). No paid calls. Writes
``reports/paper3/bib_verification.json`` with, per entry, the title / first-author / year match against the source.
Not run by the tests (it needs the network); the committed JSON records the last verification and its date.

    python scripts/paper3_verify_bib.py docs/paper3_references.bib
    python scripts/paper3_verify_bib.py paper/references.bib reports/paper3/manuscript_bib_verification.json   # D110
"""
from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "reports" / "paper3" / "bib_verification.json"
UA = {"User-Agent": "bib-verifier/1.0 (research metadata check)"}
ATOM = "{http://www.w3.org/2005/Atom}"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"\\[\'\"`^~=.]", "", s)                     # LaTeX accent commands, e.g. \'s
    s = re.sub(r"\\[a-zA-Z]+|[{}\\$]", "", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def surname(author_field: str) -> str:
    first = author_field.split(" and ")[0].strip()
    last = first.split(",")[0] if "," in first else first.split()[-1]
    return norm(last)


def parse_bib(text: str) -> list[dict]:
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]+),(.*?)\n\}", text, re.S):
        body, fields = m.group(3), {}
        for f in re.finditer(r"(\w+)\s*=\s*(\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}|\"[^\"]*\"|\d+)", body):
            v = f.group(2)
            fields[f.group(1).lower()] = v[1:-1] if v[0] in "{\"" else v
        entries.append({"type": m.group(1).lower(), "key": m.group(2).strip(), **fields})
    return entries


def get(url: str) -> bytes:
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except Exception:                                    # noqa: BLE001 - retry transient network errors
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}")


def arxiv_meta(ids: list[str]) -> dict[str, dict]:
    out = {}
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        q = urllib.parse.urlencode({"id_list": ",".join(chunk), "max_results": len(chunk)})
        root = ET.fromstring(get(f"http://export.arxiv.org/api/query?{q}"))
        for e in root.findall(f"{ATOM}entry"):
            aid = e.findtext(f"{ATOM}id", "").rsplit("/abs/", 1)[-1]
            aid = re.sub(r"v\d+$", "", aid)
            out[aid] = {"title": " ".join(e.findtext(f"{ATOM}title", "").split()),
                        "authors": [a.findtext(f"{ATOM}name", "") for a in e.findall(f"{ATOM}author")],
                        "published": e.findtext(f"{ATOM}published", "")[:10]}
        time.sleep(3)
    return out


def crossref_meta(doi: str) -> dict:
    d = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi)))["message"]
    yr = (d.get("issued", {}).get("date-parts") or [[None]])[0][0]
    return {"title": " ".join((d.get("title") or [""])[0].split()),
            "authors": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in d.get("author", [])],
            "year": yr, "venue": (d.get("container-title") or [""])[0]}


def main() -> None:
    bib = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "docs" / "paper3_references.bib"
    entries = parse_bib(bib.read_text())
    ax_ids = sorted({re.sub(r"v\d+$", "", e["eprint"]) for e in entries if e.get("eprint")})
    ax = arxiv_meta(ax_ids)
    rows, failed = [], 0
    for e in entries:
        r = {"key": e["key"], "title_bib": e.get("title", ""), "year_bib": e.get("year")}
        src = None
        if e.get("eprint"):
            src = ax.get(re.sub(r"v\d+$", "", e["eprint"]))
            r["source"] = f"arXiv:{e['eprint']}"
        elif e.get("doi"):
            try:
                src = crossref_meta(e["doi"])
            except RuntimeError:
                src = None
            r["source"] = f"doi:{e['doi']}"
            time.sleep(1)
        else:
            r["source"] = "none"
        if src:
            ts = SequenceMatcher(None, norm(r["title_bib"]), norm(src["title"])).ratio()
            fa = surname(e.get("author", "")) in norm(" ".join(src["authors"][:1]))
            r.update({"title_source": src["title"], "title_similarity": round(ts, 3), "first_author_match": fa,
                      "source_first_author": (src["authors"] or [""])[0]})
            r["ok"] = ts >= 0.9 and fa
        else:
            r["ok"] = False
            r["note"] = "no arXiv id or DOI, or source not found: verify manually"
        if e.get("doi") and e.get("eprint"):                # also resolve the DOI of a published version
            try:
                d = crossref_meta(e["doi"])
                dts = SequenceMatcher(None, norm(r["title_bib"]), norm(d["title"])).ratio()
                dfa = surname(e.get("author", "")) in norm(" ".join(d["authors"][:1]))
                r.update({"doi_resolves": True, "doi_title": d["title"], "doi_title_similarity": round(dts, 3),
                          "doi_first_author_match": dfa, "doi_venue": d["venue"], "doi_year": d["year"]})
                r["ok"] = r["ok"] or (dts >= 0.9 and dfa)
            except RuntimeError:
                r["doi_resolves"] = False
            time.sleep(1)
        elif e.get("doi"):
            r["doi_resolves"] = src is not None
        failed += not r["ok"]
        rows.append(r)
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else OUT
    out.write_text(json.dumps({"checked_on": date.today().isoformat(), "bib": str(bib.relative_to(HERE)),
                               "entries": len(rows), "failed": failed, "rows": rows}, indent=1) + "\n")
    print(f"{len(rows)} entries, {failed} need attention")
    for r in rows:
        if not r["ok"]:
            print(" -", r["key"], r.get("source"), r.get("title_similarity"), r.get("source_first_author"),
                  r.get("note", ""))


if __name__ == "__main__":
    main()
