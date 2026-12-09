"""Paper 3 / RL-P4R4: CPU sentence embeddings for the diversity analysis ($0, local, no API, no GPU).

Run with a Python that has ``sentence-transformers`` (not a project dependency), e.g. a scratch venv:

    HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES= <venv>/bin/python scripts/rl_p4r4_embed.py

Input: data/rl_p4r4/embed_groups.jsonl (from ``rl_p4r4_diversity.py extract``). Output: data/rl_p4r4/semantic.jsonl,
one row per group with the cosine matrices of the candidates' passages, edit windows and alternates, and each
alternate's cosine to the gold answer. The model is pinned (BAAI/bge-small-en-v1.5, 512-token window, normalised
embeddings) and forced onto the CPU.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent.parent
DD = HERE / "data" / "rl_p4r4"
MODEL = "BAAI/bge-small-en-v1.5"


def main() -> None:
    groups = [json.loads(x) for x in (DD / "embed_groups.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    texts = {}
    for g in groups:
        for f in ("passage", "edit", "alternate"):
            for t in g[f]:
                texts.setdefault(hashlib.sha1(t.encode()).hexdigest(), t)
        texts.setdefault(hashlib.sha1(g["gold"].encode()).hexdigest(), g["gold"])
    keys = sorted(texts)
    model = SentenceTransformer(MODEL, device="cpu")
    model.max_seq_length = 512
    print(f"{len(keys)} unique texts; device {model.device}", flush=True)
    emb = model.encode([texts[k] for k in keys], batch_size=64, normalize_embeddings=True, show_progress_bar=True,
                       convert_to_numpy=True)
    pos = {k: i for i, k in enumerate(keys)}

    def vec(t):
        return emb[pos[hashlib.sha1(t.encode()).hexdigest()]]
    with (DD / "semantic.jsonl").open("w", encoding="utf-8") as out:
        for g in groups:
            row = {"group": g["group"], "index": g["index"], "model": MODEL}
            for f in ("passage", "edit", "alternate"):
                m = np.stack([vec(t) for t in g[f]]) if g[f] else np.zeros((0, 1))
                row[f] = np.round(m @ m.T, 4).tolist() if len(g[f]) else []
            gv = vec(g["gold"])
            row["gold_alt_cos"] = [round(float(vec(a) @ gv), 4) for a in g["alternate"]]
            out.write(json.dumps(row) + "\n")
    print(DD / "semantic.jsonl", file=sys.stderr)


if __name__ == "__main__":
    main()
