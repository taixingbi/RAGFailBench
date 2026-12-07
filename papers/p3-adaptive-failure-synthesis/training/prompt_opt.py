"""Prompt optimisation baseline (B01): reflective, Pareto-based prompt evolution (GEPA-style).

This is a compact re-implementation of the GEPA loop (Agrawal et al., ICLR 2026): propose prompt
edits by reflecting on scored rollouts; keep a Pareto front of candidates over training
instances; select parents from the front. The language-model calls are injected, so the loop is
tested offline:

- ``policy(messages) -> str``: the base policy (Qwen2.5-7B on vLLM in RL-P3);
- ``reflect(text) -> str``: a reflection LM (a Bedrock model from a non-Qwen family) that returns
  an improved template;
- ``score(operator, row, completion) -> float``: the **training** reward (no held-out evaluator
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


def optimise(operator: str, task: str, seed_template: str, system: str, train: list[dict], dev: list[dict], *,
             policy: Callable[[list[dict]], str], reflect: Callable[[str], str],
             score: Callable[[str, dict, str], tuple[float, list[str]]],
             max_rollouts: int = 600, minibatch: int = 8, rng_seed: int = 2026) -> OptResult:
    rng = random.Random(rng_seed)
    rollouts = 0
    ps = {operator: {"system": system, "template": seed_template}}

    def run(template: str, rows: list[dict]) -> tuple[dict[str, float], list[str]]:
        nonlocal rollouts
        ps[operator]["template"] = template
        out, notes = {}, []
        for r in rows:
            msgs = build_messages(operator, passage=r["passage"], question=r["question"],
                                  gold_answer=r["gold_answer"], supporting_sentence=r.get("supporting_sentence", ""),
                                  prompt_set=ps)
            completion = policy(msgs)
            rollouts += 1
            s, reasons = score(operator, r, completion)
            out[r["input_id"]] = s
            notes.append(f"- reward {s:+.2f}; reasons: {', '.join(reasons) or 'none'}; output: {completion[:300]!r}")
        return out, notes

    train_ids = [r["input_id"] for r in train]
    seed_scores, _ = run(seed_template, train)
    cands = [Candidate(seed_template, seed_scores)]
    while rollouts + minibatch * 2 <= max_rollouts:
        parent_idx = rng.choice(pareto_front(cands, train_ids))
        parent = cands[parent_idx]
        batch = rng.sample(train, min(minibatch, len(train)))
        _, notes = run(parent.template, batch)
        proposal = reflect(REFLECT_TEMPLATE.format(task=task, template=parent.template, examples="\n".join(notes),
                                                   placeholders=", ".join(PLACEHOLDERS)))
        if not all(p in proposal for p in PLACEHOLDERS):
            continue                                            # invalid proposal: rejected, rollouts still counted
        new_scores, _ = run(proposal, batch)
        if sum(new_scores.values()) > sum(parent.scores.get(i, float("-inf")) for i in new_scores):
            full, _ = run(proposal, [r for r in train if r["input_id"] not in new_scores])
            cands.append(Candidate(proposal, {**new_scores, **full}, parent_idx))
    dev_scores = []
    for c in cands:
        s, _ = run(c.template, dev)
        dev_scores.append(sum(s.values()) / max(1, len(s)))
    best = max(range(len(cands)), key=lambda k: dev_scores[k])
    return OptResult(cands[best].template, dev_scores[best], rollouts, cands)
