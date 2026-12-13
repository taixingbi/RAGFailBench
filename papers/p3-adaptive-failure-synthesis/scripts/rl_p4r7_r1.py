"""Paper 3 / RL-P4R7: reference implementation of the candidate R1 reward (specification only; not adopted).

Specification: docs/rl/R1_CANDIDATE_SPEC.md. R1 changes only the valid-candidate reward. Invalid and format-invalid
candidates keep R0's rewards, and the hard validity gate is R0's. Compared with R0:

- ``type_correctness`` is neutralised to 1.0 (judge confidence is kept for diagnostics only);
- ``preservation`` is target-aware (P_ta, RL-P4R5);
- ``diversity`` is intra-group (D, RL-P4R5); historical novelty is a diagnostic, not a reward term;
- ``quality``, the weights and the form ``0.2 + 0.8 x weighted score - penalty`` are R0's;
- ``effect`` is **provisional**: ``E0`` keeps R0's logged training-reader effect; ``E4`` uses matcher v4 on the
  training reader's replies (conflict: mean of the strict indicator over both passage orders; partial: the strict
  indicator). E4 may be used only for an operator on which matcher v4 passes the pre-registered validation
  (RL_P4R7_VALIDATION_PROTOCOL.md).

Nothing here is wired into training.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
for p in (HERE.parent.parent / "src", HERE, HERE / "scripts"):
    sys.path.insert(0, str(p))

import rl_p4r5_ablation as AB  # noqa: E402
import rl_p4r7_match as V4  # noqa: E402

from ragfailbench.rl.rewards import RewardWeights, final_reward  # noqa: E402

W = RewardWeights()
EFFECT_MODES = ("E0", "E4")


def effect_v4(item: dict, replies: dict) -> float | None:
    """Provisional E4: the training reader's replies ({order: record}) classified with matcher v4."""
    op = item["operator"]
    vals = [V4.strict(op, V4.classify(item, rec)["v4"]) for rec in replies.values() if rec is not None]
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


def r1_components(item: dict, logged: dict, peers: list[str], supporting: str | None = None,
                  effect_mode: str = "E0", train_replies: dict | None = None) -> dict:
    """R1 components of one valid candidate. ``logged`` holds R0's logged components; ``peers`` are the passages of
    the other valid candidates of the same group (identical texts included)."""
    if effect_mode not in EFFECT_MODES:
        raise ValueError(effect_mode)
    c = dict(logged)
    c["type_correctness"] = 1.0
    c["preservation"] = AB.pres_target_aware(item["source_passage"], item["passage"], item["gold_answer"],
                                             supporting)[0]
    c["diversity"] = AB.intra_diversity(item["passage"], peers)
    if effect_mode == "E4":
        e = effect_v4(item, train_replies or {})
        c["effect"] = e if e is not None else 0.0              # like R0: no effect -> 0
    return c


def r1_reward(item: dict, logged: dict, penalty: float, peers: list[str], supporting: str | None = None,
              effect_mode: str = "E0", train_replies: dict | None = None) -> float:
    return final_reward(r1_components(item, logged, peers, supporting, effect_mode, train_replies), penalty, W)
