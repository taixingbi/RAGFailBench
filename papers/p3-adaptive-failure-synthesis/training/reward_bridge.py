"""TRL reward function for failure injection: wraps ``ragfailbench.rl`` (torch-free, tested offline).

TRL calls ``reward(prompts=..., completions=..., **dataset_columns)`` once per generation batch.
This class:
1. parses and checks every completion deterministically (cheap, local);
2. sends only deterministic passes to the semantic verifier (cascade, cache, concurrency);
3. computes the behavioural effect (local retrieval for semantic hard negatives; an optional
   reader function for the other operators);
4. scores with ``score_completion`` and returns floats, or ``None`` for service outages (TRL masks
   them: excluded from the group baseline, advantage 0).

Every completion is logged to JSONL for audits and the reward-hacking analysis. The masking
monitor records each batch, and a run-level stop is raised when its checks fail.
"""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any, Callable

from ragfailbench.failures.llm_operators import build_consistency_judge_prompt, CONSISTENCY_JUDGE_SYSTEM
from ragfailbench.generation.prompts import (
    ABSENCE_JUDGE_SYSTEM,
    CORRECTNESS_JUDGE_SYSTEM,
    build_absence_judge_prompt,
    build_correctness_prompt,
)
from ragfailbench.rl.masking import MaskMonitor
from ragfailbench.rl.retrieval import distractor_effect
from ragfailbench.rl.rewards import RewardWeights, Sample, deterministic_reasons, parse_completion, score_completion
from ragfailbench.rl.verify_batch import JudgeStep, VerificationService, VerifyRequest
from ragfailbench.validation.multi_judge import decide_alternate_wrong, decide_answer_absent

Decide = Callable[[dict], "bool | None"]


def decide_supports(data: dict) -> bool | None:
    v = data.get("supports_candidate")
    return v if isinstance(v, bool) else None


def judge_steps(judges: list[str], max_tokens: int = 800) -> dict[str, list[JudgeStep]]:
    """Per operator, the judge chain (cheapest judge first). Conflict evidence needs two checks per
    judge: the alternate is wrong, and the passage supports it."""
    absent = [JudgeStep(j, ABSENCE_JUDGE_SYSTEM,
                        lambda r: build_absence_judge_prompt(context=r.fields["passage"], question=r.fields["question"],
                                                             gold_answer=r.fields["gold_answer"]),
                        decide_answer_absent, max_tokens) for j in judges]
    conflict = []
    for j in judges:
        conflict.append(JudgeStep(j, CORRECTNESS_JUDGE_SYSTEM,
                                  lambda r: build_correctness_prompt(question=r.fields["question"],
                                                                     gold_answer=r.fields["gold_answer"],
                                                                     prediction=r.fields["alternate"]),
                                  decide_alternate_wrong, max_tokens))
        conflict.append(JudgeStep(j, CONSISTENCY_JUDGE_SYSTEM,
                                  lambda r: build_consistency_judge_prompt(passage=r.fields["passage"],
                                                                           question=r.fields["question"],
                                                                           alternate=r.fields["alternate"]),
                                  decide_supports, max_tokens))
    return {"semantic_hard_negative": absent, "partial_evidence": absent, "conflict_evidence": conflict}


def completion_text(c: Any) -> str:
    """TRL passes strings (standard) or message lists (conversational)."""
    if isinstance(c, str):
        return c
    if isinstance(c, list) and c and isinstance(c[-1], dict):
        return str(c[-1].get("content", ""))
    return str(c)


class FailureInjectionReward:
    __name__ = "failure_injection_reward"      # TRL logs reward functions by name

    def __init__(self, services: dict[str, VerificationService], *, pool: list[str] | None = None,
                 dense=None, reader_effect: Callable[[Sample, dict], float | None] | None = None,
                 weights: RewardWeights = RewardWeights(), log_path: str | Path | None = None,
                 monitor: MaskMonitor | None = None, archive_size: int = 8):
        self.services = services
        self.pool = pool or []
        self.dense = dense
        self.reader_effect = reader_effect
        self.weights = weights
        self.log_path = Path(log_path) if log_path else None
        self.monitor = monitor or MaskMonitor()
        self.archive: dict[str, list[str]] = {}
        self.archive_size = archive_size
        self._lock = threading.Lock()
        self.stop_reason: str | None = None

    def effect(self, sample: Sample, out: dict) -> float | None:
        if sample.operator == "semantic_hard_negative":
            pool = [p for p in self.pool if p != sample.passage][:50]
            return float(distractor_effect(sample.question, out["passage"], sample.passage, pool,
                                           dense=self.dense)["effect_graded"])
        return self.reader_effect(sample, out) if self.reader_effect else None

    def __call__(self, prompts=None, completions=None, *, operator, passage, question, gold_answer,
                 supporting_sentence=None, prompt_id=None, **_):
        n = len(completions)
        texts = [completion_text(c) for c in completions]
        samples = [Sample(operator[i], passage[i], question[i], gold_answer[i],
                          (supporting_sentence or [""] * n)[i]) for i in range(n)]
        # 1) deterministic pass -> verification requests, grouped by operator
        parsed = [parse_completion(t, s.operator)[0] for t, s in zip(texts, samples)]
        verdict: dict[int, Any] = {}
        by_op: dict[str, list[VerifyRequest]] = {}
        for i, (s, out) in enumerate(zip(samples, parsed)):
            if out is not None and not deterministic_reasons(s, out):
                by_op.setdefault(s.operator, []).append(VerifyRequest(str(i), {
                    "passage": out["passage"], "alternate": out.get("alternate", ""),
                    "question": s.question, "gold_answer": s.gold_answer}))
        for op, reqs in by_op.items():
            for r in self.services[op].verify(reqs):
                verdict[int(r.key)] = r
        # 2) score
        rewards, records, flags, covs = [], [], [], []
        group_peers: dict[str, list[str]] = {}
        for i, (s, out) in enumerate(zip(samples, parsed)):
            if out is not None:
                group_peers.setdefault(s.question, []).append(out["passage"])
        for i, (s, t, out) in enumerate(zip(samples, texts, parsed)):
            v = verdict.get(i)
            status = v.status if v else None
            eff = self.effect(s, out) if (out is not None and status == "pass") else None
            peers = [p for p in group_peers.get(s.question, []) if out is None or p != out["passage"]]
            peers += self.archive.get(s.question, [])
            o = score_completion(s, t, verification=status, effect=eff,
                                 type_confidence=v.confidence if v else None, peers=peers, weights=self.weights)
            rewards.append(o.reward)
            flags.append(o.status == "unavailable")
            covs.append({"completion_chars": float(len(t)), "operator_conflict": float(s.operator == "conflict_evidence")})
            records.append({"ts": time.time(), "prompt_id": (prompt_id or [None] * n)[i], "operator": s.operator,
                            "status": o.status, "reward": o.reward, "reasons": o.reasons, "components": o.components,
                            "verification": v.to_dict() if v else None, "completion": t})
        # 3) archive valid outputs for diversity, monitor masking, log
        with self._lock:
            for s, rec, out in zip(samples, records, parsed):
                if rec["status"] == "valid":
                    a = self.archive.setdefault(s.question, [])
                    a.append(out["passage"])
                    del a[: max(0, len(a) - self.archive_size)]
            self.monitor.record_step(flags, covs)
            chk = self.monitor.run_check()
            if not chk.ok:
                self.stop_reason = "; ".join(chk.reasons)
            if self.log_path:
                self.log_path.parent.mkdir(parents=True, exist_ok=True)
                with self.log_path.open("a", encoding="utf-8") as f:
                    for rec in records:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rewards
