"""Prompt optimisation baseline (B01): reflective, Pareto-based prompt evolution (GEPA-style).

This is a compact re-implementation of the GEPA loop (Agrawal et al., ICLR 2026): propose prompt
edits by reflecting on scored rollouts; keep a Pareto front of candidates over training
instances; select parents from the front. The language-model calls are injected, so the loop is
tested offline:

- ``policy(messages) -> str``: the base policy (Qwen2.5-7B on vLLM in RL-P3);
- ``reflect(text) -> str``: a reflection LM (a Bedrock model from a non-Qwen family) that returns
  an improved template;
- ``score(operator, row, completion) -> float``: the **training** reward (no held-out evaluation model
  ever enters the optimiser).

Budget: a fixed number of rollouts (``max_rollouts``) is counted and reported, so B01 can be
compared with GRPO at matched rollouts (as in the GEPA paper). The official ``gepa`` package can
replace this loop in RL-P3 if its version is pinned; results from both are reported if so.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable

from training.policy_prompts import PLACEHOLDERS, build_messages

REFLECT_TEMPLATE = """\
You improve an instruction prompt for a data-generation task: {task}.

Current prompt template (placeholders in braces must be kept exactly):
<<<
{template}
>>>

Scored examples (reward from -1 = format error, -0.5 = invalid, up to 1 = valid and effective),
with the verifier's reasons for low scores:
{examples}

Write an improved prompt template that fixes the observed failure reasons while keeping the task
unchanged and keeping the placeholders {placeholders}. Return only the new template.
"""


@dataclass
class Candidate:
    template: str
    scores: dict[str, float] = field(default_factory=dict)    # row id -> reward
    parent: int | None = None

    def mean(self, ids: list[str]) -> float:
        xs = [self.scores[i] for i in ids if i in self.scores]
        return sum(xs) / len(xs) if xs else float("-inf")


@dataclass
class OptResult:
    best_template: str
    best_dev_score: float
    rollouts: int
    candidates: list[Candidate]


def pareto_front(cands: list[Candidate], ids: list[str]) -> list[int]:
    """Indices of candidates that are best on at least one instance (GEPA's instance-wise front)."""
    front = set()
    for i in ids:
        scored = [(c.scores.get(i, float("-inf")), k) for k, c in enumerate(cands)]
        best = max(s for s, _ in scored)
        front.update(k for s, k in scored if s == best)
    return sorted(front)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("-inf")


def optimise(operator: str, task: str, seed_template: str, system: str, train: list[dict], dev: list[dict], *,
             policy: Callable[[list[list[dict]]], list[str]], reflect: Callable[[str], str],
             score: Callable[[str, list[dict], list[str]], list[tuple[float | None, list[str]]]],
             max_rollouts: int = 600, minibatch: int = 8, rng_seed: int = 2026,
             log: Callable[[dict], None] | None = None) -> OptResult:
    """Batched: ``policy`` maps a list of message lists to completions; ``score`` maps
    (operator, rows, completions) to [(reward or None if masked, reasons)]. Masked scores are
    excluded from means. ``max_rollouts`` bounds the optimisation rollouts; the final selection
    on ``dev`` is reported separately (``OptResult.rollouts`` includes it)."""
    rng = random.Random(rng_seed)
    rollouts = 0
    ps = {operator: {"system": system, "template": seed_template}}

    def run(template: str, rows: list[dict]) -> tuple[dict[str, float | None], list[str]]:
        nonlocal rollouts
        ps[operator]["template"] = template
        msgs = [build_messages(operator, passage=r["passage"], question=r["question"], gold_answer=r["gold_answer"],
                               supporting_sentence=r.get("supporting_sentence", ""), prompt_set=ps) for r in rows]
        completions = policy(msgs)
        rollouts += len(rows)
        scored = score(operator, rows, completions)
        out, notes = {}, []
        for r, c, (s, reasons) in zip(rows, completions, scored):
            out[r["input_id"]] = s
            notes.append(f"- reward {'masked' if s is None else f'{s:+.2f}'}; reasons: "
                         f"{', '.join(reasons) or 'none'}; output: {c[:300]!r}")
        return out, notes

    train_ids = [r["input_id"] for r in train]
    seed_batch = rng.sample(train, min(len(train), max(minibatch * 3, 1)))
    seed_scores, _ = run(seed_template, seed_batch)
    cands = [Candidate(seed_template, {k: v for k, v in seed_scores.items() if v is not None})]
    proposals = accepted = 0
    while rollouts + minibatch * 2 <= max_rollouts:
        parent_idx = rng.choice(pareto_front(cands, train_ids))
        parent = cands[parent_idx]
        batch = rng.sample(train, min(minibatch, len(train)))
        parent_scores, notes = run(parent.template, batch)
        proposal = reflect(REFLECT_TEMPLATE.format(task=task, template=parent.template, examples="\n".join(notes),
                                                   placeholders=", ".join(PLACEHOLDERS)))
        proposals += 1
        if not proposal or not all(p in proposal for p in PLACEHOLDERS):
            continue                                            # invalid proposal: rejected, rollouts still counted
        try:
            proposal.format(passage="", question="", gold_answer="", supporting_sentence="")
        except (KeyError, IndexError, ValueError):
            continue                                            # stray braces would break formatting
        new_scores, _ = run(proposal, batch)
        if _mean(new_scores.values()) > _mean(parent_scores.values()):
            accepted += 1
            cands.append(Candidate(proposal, {k: v for k, v in new_scores.items() if v is not None}, parent_idx))
        if log:
            log({"rollouts": rollouts, "candidates": len(cands), "proposals": proposals, "accepted": accepted})
    opt_rollouts = rollouts
    dev_scores = []
    for c in cands:
        s, _ = run(c.template, dev)
        dev_scores.append(_mean(s.values()))
    best = max(range(len(cands)), key=lambda k: dev_scores[k])
    res = OptResult(cands[best].template, dev_scores[best], rollouts, cands)
    res.optimisation_rollouts, res.dev_selection_rollouts = opt_rollouts, rollouts - opt_rollouts
    res.dev_scores = dev_scores
    return res
