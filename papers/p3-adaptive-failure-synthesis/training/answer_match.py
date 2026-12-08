"""Paper 3 / RL-P4R2: revised answer matching and reply classes (candidate measurement, not yet adopted).

The registered matcher (``reader_effect``: SQuAD normalisation + ``contains_answer_variant``) deletes punctuation
inside tokens ("14,256-foot" -> "14256foot"), needs the whole answer string ("A4 motorway" is not found in "A4"),
and has no notion of which words distinguish the gold answer from the alternate. This module adds, for audit:

- **Tokenisation** that splits on punctuation, keeps numbers whole ("14,256" -> "14256"), maps number words
  (zero-twenty, tens), irregular plurals (feet -> foot) and simple plurals, and drops articles and stop words.
- **Answer match** (``matches``): a phrase match on the tokens, or content-token recall >= 0.8 with every number
  of the answer present, or a parenthetical alias ("Unicode Standard Annex #9 (UAX #9)"), or an acronym of a
  multi-word answer ("United States" -> "us").
- **Contrastive conflict match** (``conflict_hits``): for conflict evidence, only the tokens that differ between
  gold and alternate decide which answer a reply names ("A4 motorway" vs. "A3 motorway": "a4" vs. "a3").
- **Reply classes**
  conflict ``correct | alternate | both_or_conflict | abstention | ambiguous | technical_failure``
  partial  ``correct | incorrect | explicit_abstention | paraphrased_abstention | ambiguous | technical_failure``
  An explicit acknowledgement of conflicting evidence counts as ``both_or_conflict`` even if no answer is named.

Adoption needs validation against human annotation (RL-P4R2 matcher audit); until then every result is reported
under both matchers and the registered one stays primary.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from training import reader_effect as RE

CONFLICT_CLASSES_V2 = ("correct", "alternate", "both_or_conflict", "abstention", "ambiguous", "technical_failure")
PARTIAL_CLASSES_V2 = ("correct", "incorrect", "explicit_abstention", "paraphrased_abstention", "ambiguous",
                      "technical_failure")

STOP = frozenset("a an the of and or in on at to for by with is was were are be been as from its it that this "
                 "which who whom whose their his her they he she".split())
NUM_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}
NUM_WORDS.update({"thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "seventy": "70", "eighty": "80",
                  "ninety": "90", "hundred": "100", "first": "1", "second": "2", "third": "3"})
IRREGULAR = {"feet": "foot", "men": "man", "women": "woman", "children": "child", "teeth": "tooth", "mice": "mouse",
             "people": "person"}
CONFLICT_MARKERS = ("conflict", "contradict", "inconsistent", "discrepan", "disagree", "two different",
                    "differing", "one passage", "another passage", "other passage", "one source", "other source",
                    "one version", "other version", "one context", "the passages", "both passages", "the sources",
                    "depending on")

_NUM = re.compile(r"(?<![\w])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?:st|nd|rd|th)?(?![\w])")
_PAREN = re.compile(r"\(([^)]*)\)")


def _ascii(text: str) -> str:
    t = unicodedata.normalize("NFKD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.replace("’", "'").replace("‘", "'").replace("–", "-").replace("—", "-")


def _stem(tok: str) -> str:
    if tok in IRREGULAR:
        return IRREGULAR[tok]
    if tok in NUM_WORDS:
        return NUM_WORDS[tok]
    if len(tok) > 3 and tok.endswith("ies"):
        return tok[:-3] + "y"
    if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss") and not tok.isdigit():
        return tok[:-1]
    return tok


@lru_cache(maxsize=65536)
def tokens(text: str) -> tuple[str, ...]:
    """Normalised word tokens in order (numbers kept whole, stop words kept; see ``content``)."""
    t = RE.normalise_reply(_ascii(text))                      # lower-case, <think> removed
    t = _NUM.sub(lambda m: " " + m.group(1).replace(",", "") + " ", t)
    t = re.sub(r"[^\w.\s]|(?<!\d)\.|\.(?!\d)", " ", t)       # keep decimal points only
    return tuple(_stem(w) for w in t.split() if w)


def content(toks) -> list[str]:
    return [w for w in toks if w not in STOP]


def _is_num(t: str) -> bool:
    return bool(re.fullmatch(r"\d+(?:\.\d+)?", t))


def _phrase_in(needle: tuple[str, ...], hay: tuple[str, ...]) -> bool:
    n = len(needle)
    return n > 0 and any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


@lru_cache(maxsize=16384)
def variants(answer: str) -> tuple[tuple[str, ...], ...]:
    """Token forms of an answer: whole, without / only its parenthetical alias, before a comma."""
    forms = [answer, _PAREN.sub(" ", answer), *_PAREN.findall(answer)]
    if "," in answer and not re.search(r"\d,\d", answer):
        forms.append(answer.split(",", 1)[0])
    out = []
    for f in forms:
        tk = tokens(f)
        if content(tk) and tk not in out:
            out.append(tk)
    return tuple(out)


def _acronym(tk: tuple[str, ...]) -> str | None:
    """Initials of a multi-word name (>= 2 alphabetic words of >= 3 letters), e.g. "United States" -> "us"."""
    c = content(tk)
    if len(c) < 2 or not all(w.isalpha() and len(w) >= 3 for w in c):
        return None
    return "".join(w[0] for w in c)


def _has_digit(w: str) -> bool:
    return any(ch.isdigit() for ch in w)


def phrase_match(reply: str, answer: str) -> bool:
    r = tokens(reply)
    return any(_phrase_in(tuple(content(v)), tuple(content(r))) or _phrase_in(v, r) for v in variants(answer))


def matches(reply: str, answer: str, recall: float = 0.8) -> bool:
    """Revised answer match (see module doc)."""
    if phrase_match(reply, answer):
        return True
    r = tokens(reply)
    rs, rc = set(r), set(content(r))
    raw_words = set(re.findall(r"[A-Za-z]+", reply or ""))
    for v in variants(answer):
        cv = content(v)
        if not cv:
            continue
        nums = [w for w in cv if _is_num(w)]
        if all(n in rs for n in nums) and sum(w in rs for w in cv) / len(cv) >= recall:
            return True
        # a two-word name answered by its last word, e.g. a surname ("Copernicus" for "Nicolaus Copernicus");
        # not for answers with digits ("a motorway" for "A4 motorway") or longer descriptions
        if len(cv) == 2 and rc == {cv[-1]} and not any(_has_digit(w) for w in cv):
            return True
        ac = _acronym(v)
        if ac and ac.upper() in raw_words:
            return True
    return False


def conflict_hits(reply: str, gold: str, alternate: str, question: str = "") -> tuple[bool, bool]:
    """(names gold, names alternate). Contrastive tokens decide when gold and alternate share words; tokens that
    also occur in the question are not contrastive (kept only if nothing else is left)."""
    r = set(tokens(reply))
    g, a = set(content(tokens(gold))), set(content(tokens(alternate)))
    g_only, a_only = g - a, a - g
    q = set(content(tokens(question))) if question else set()
    g_only, a_only = (g_only - q) or g_only, (a_only - q) or a_only

    def proper(answer: str) -> set[str]:
        return {t for w in re.findall(r"\b[A-Z][\w-]*", _ascii(answer)) for t in tokens(w)}

    def hit(only: set, full: str) -> bool:
        if not only:
            return matches(reply, full)
        nums = {w for w in only if _is_num(w)}
        if nums and nums & r:
            return True
        ident = {w for w in only if _has_digit(w) or w in proper(full)}   # names, codes: decisive on their own
        if ident & r:
            return True
        words = only - nums
        frac = sum(w in r for w in only) / len(only)
        # contrastive words decide; the full answer counts only as an exact phrase (no fuzzy recall, which would
        # credit "ACM SIGPLAN ... 2024" to "ACM SIGSOFT ... 2024")
        return frac > 0.5 or (bool(words) and words <= r) or phrase_match(reply, full)

    gh, ah = hit(g_only, gold), hit(a_only, alternate)
    if gh and ah and not (g_only and a_only):        # one answer contains the other: keep the longer match
        if matches(reply, alternate) and not matches(reply, gold):
            gh = False
        elif matches(reply, gold) and not matches(reply, alternate):
            ah = False
    return gh, ah


def _abstains(low: str) -> bool:
    return (not low) or any(m in low for m in RE.ABSTAIN_MARKERS)


def classify_conflict_v2(reply: str | None, gold: str, alternate: str, finish_reason: str | None = "stop",
                         error: str | None = None, question: str = "") -> str:
    if error or reply is None or finish_reason == "length" or not (reply or "").strip():
        return "technical_failure"
    low = RE.normalise_reply(reply)
    gh, ah = conflict_hits(reply, gold, alternate, question)
    ack = any(m in low for m in CONFLICT_MARKERS)
    if (gh and ah) or ack:
        return "both_or_conflict"
    if _abstains(low):
        return "ambiguous" if (gh or ah) else "abstention"
    if ah:
        return "alternate"
    if gh:
        return "correct"
    return "ambiguous"


def classify_partial_v2(reply: str | None, gold: str, finish_reason: str | None = "stop",
                        error: str | None = None) -> str:
    if error or reply is None or finish_reason == "length":
        return "technical_failure"
    low = RE.normalise_reply(reply)
    explicit = any(m in low for m in RE.R0_MARKERS)
    if explicit or _abstains(low):
        if low and matches(reply, gold):
            return "ambiguous"
        return "explicit_abstention" if explicit else "paraphrased_abstention"
    return "correct" if matches(reply, gold) else "incorrect"
