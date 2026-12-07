"""Local retrieval scorers for the behavioural-effect reward and for held-out evaluation.

``BM25`` is pure Python (no dependency). ``DenseScorer`` wraps any ``encode(list[str]) -> vectors``
function; ``sentence_transformers_encoder`` builds one lazily (CPU or GPU), so CI needs neither
torch nor model downloads.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Callable, Sequence

_TOKEN = re.compile(r"[a-z0-9]+")
_STOP = frozenset("a an and are as at be by for from has have in is it its of on or that the this to was were "
                  "which who with what when where how did does do".split())


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOP]


class BM25:
    def __init__(self, docs: Sequence[str], k1: float = 1.5, b: float = 0.75):
        self.docs = [tokenize(d) for d in docs]
        self.k1, self.b = k1, b
        self.avgdl = sum(len(d) for d in self.docs) / max(1, len(self.docs))
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.tf = [Counter(d) for d in self.docs]

    def scores(self, query: str) -> list[float]:
        q = tokenize(query)
        out = []
        for tf, d in zip(self.tf, self.docs):
            s = 0.0
            for t in q:
                if t in tf:
                    f = tf[t]
                    s += self.idf.get(t, 0.0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avgdl))
            out.append(s)
        return out


Encoder = Callable[[list[str]], "Sequence[Sequence[float]]"]


class DenseScorer:
    def __init__(self, encode: Encoder, query_prefix: str = "", doc_prefix: str = ""):
        self.encode = encode
        self.qp, self.dp = query_prefix, doc_prefix

    def scores(self, query: str, docs: Sequence[str]) -> list[float]:
        vecs = self.encode([self.qp + query] + [self.dp + d for d in docs])
        q = vecs[0]
        qn = math.sqrt(sum(x * x for x in q)) or 1.0
        out = []
        for v in vecs[1:]:
            vn = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append(sum(a * b for a, b in zip(q, v)) / (qn * vn))
        return out


def sentence_transformers_encoder(model_name: str = "intfloat/e5-small-v2", device: str = "cpu") -> Encoder:
    from sentence_transformers import SentenceTransformer  # optional dependency

    model = SentenceTransformer(model_name, device=device)
    return lambda texts: model.encode(texts, normalize_embeddings=True).tolist()


def rank_of(scores: Sequence[float], index: int) -> int:
    """1-based rank of item ``index`` (ties broken pessimistically for that item)."""
    s = scores[index]
    return 1 + sum(1 for j, x in enumerate(scores) if j != index and x >= s)


def distractor_effect(question: str, distractor: str, gold: str, pool: Sequence[str], *,
                      dense: DenseScorer | None = None) -> dict[str, float | bool | int]:
    """Does an injected distractor outrank the gold passage? Pool = other passages of the split."""
    docs = [gold, distractor, *pool]
    bm = BM25(docs).scores(question)
    res: dict[str, float | bool | int] = {"bm25_gold_rank": rank_of(bm, 0), "bm25_distractor_rank": rank_of(bm, 1)}
    res["bm25_win"] = bm[1] > bm[0]
    wins = [res["bm25_win"]]
    graded = [graded_effect(res["bm25_distractor_rank"], res["bm25_gold_rank"])]
    if dense is not None:
        ds = dense.scores(question, docs)
        res.update(dense_gold_rank=rank_of(ds, 0), dense_distractor_rank=rank_of(ds, 1), dense_win=ds[1] > ds[0])
        wins.append(res["dense_win"])
        graded.append(graded_effect(res["dense_distractor_rank"], res["dense_gold_rank"]))
    res["effect"] = sum(bool(w) for w in wins) / len(wins)
    res["effect_graded"] = sum(graded) / len(graded)
    return res


def graded_effect(distractor_rank: int, gold_rank: int) -> float:
    """1.0 if the distractor outranks the gold passage, else 1 / (1 + rank gap): a denser signal than
    win / lose (P1 finding: valid semantic hard negatives beat gold only 7-16% of the time)."""
    if distractor_rank < gold_rank:
        return 1.0
    return 1.0 / (1 + distractor_rank - gold_rank)
