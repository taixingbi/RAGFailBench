"""TRL reward function for failure injection: wraps ``ragfailbench.rl`` (torch-free, tested offline).

TRL calls ``reward(prompts=..., completions=..., **dataset_columns)`` once per generation batch.
This class:
1. parses and checks every completion deterministically (cheap, local);
2. sends only deterministic passes to the semantic verifier (cascade, cache, concurrency);
3. computes the behavioural effect (local retrieval for semantic hard negatives; an optional
   evaluator function for the other operators);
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
                 dense=None, evaluator_effect: Callable[[Sample, dict], float | None] | None = None,
                 weights: RewardWeights = RewardWeights(), log_path: str | Path | None = None,
                 monitor: MaskMonitor | None = None, archive_size: int = 8,
                 type_correctness_mode: str = "min_confidence"):
        # RL-P4R M4: "neutral" ignores the judges' confidence field (its meaning differs between judges:
        # certainty of the verdict vs. probability the answer is present) and uses the neutral value 1.0.
        # "min_confidence" is R0 (unchanged default). Verdicts (pass / reject) are never affected.
        if type_correctness_mode not in ("min_confidence", "neutral"):
            raise ValueError(type_correctness_mode)
        self.type_correctness_mode = type_correctness_mode
        self.services = services
        self.pool = pool or []
        self.dense = dense
        self.evaluator_effect = evaluator_effect
        self.weights = weights
        self.log_path = Path(log_path) if log_path else None
        self.monitor = monitor or MaskMonitor()
        self.archive: dict[str, list[str]] = {}
        self.archive_size = archive_size
        self._lock = threading.Lock()
        self.stop_reason: str | None = None

    def _type_confidence(self, v) -> float | None:
        if self.type_correctness_mode == "neutral" or v is None:
            return None                                      # score_completion: None -> 1.0
        return v.confidence

    def effect(self, sample: Sample, out: dict) -> float | None:
        if sample.operator == "semantic_hard_negative":
            pool = [p for p in self.pool if p != sample.passage][:50]
            return float(distractor_effect(sample.question, out["passage"], sample.passage, pool,
                                           dense=self.dense)["effect_graded"])
        return self.evaluator_effect(sample, out) if self.evaluator_effect else None

    # ---- expensive part: deterministic checks, verification, effects (concurrent; no shared state)
    def _evaluate(self, samples: list[Sample], texts: list[str]) -> tuple[list, dict, dict]:
        from concurrent.futures import ThreadPoolExecutor

        parsed = [parse_completion(t, s.operator)[0] for t, s in zip(texts, samples)]
        by_op: dict[str, list[VerifyRequest]] = {}
        for i, (s, out) in enumerate(zip(samples, parsed)):
            if out is not None and not deterministic_reasons(s, out):
                by_op.setdefault(s.operator, []).append(VerifyRequest(str(i), {
                    "passage": out["passage"], "alternate": out.get("alternate", ""),
                    "question": s.question, "gold_answer": s.gold_answer}))
        verdict: dict[int, Any] = {}
        with ThreadPoolExecutor(max_workers=max(1, len(by_op))) as ex:       # operators in parallel
            for results in ex.map(lambda kv: self.services[kv[0]].verify(kv[1]), by_op.items()):
                for r in results:
                    verdict[int(r.key)] = r
        todo = [i for i, out in enumerate(parsed) if out is not None and verdict.get(i) is not None
                and verdict[i].status == "pass"]
        effects: dict[int, float | None] = {}
        with ThreadPoolExecutor(max_workers=16) as ex:                       # evaluator / retrieval in parallel
            for i, e in zip(todo, ex.map(lambda i: self.effect(samples[i], parsed[i]), todo)):
                effects[i] = e
        return parsed, verdict, effects

    def score_batch(self, samples: list[Sample], texts: list[str]) -> list[tuple[float | None, list[str], str]]:
        """Reward, reasons and status per completion, without touching the diversity archive or the
        masking monitor (used by prompt optimisation and evaluation)."""
        parsed, verdict, effects = self._evaluate(samples, texts)
        out = []
        for i, (s, t) in enumerate(zip(samples, texts)):
            v = verdict.get(i)
            o = score_completion(s, t, verification=v.status if v else None, effect=effects.get(i),
                                 type_confidence=self._type_confidence(v), peers=[], weights=self.weights)
            out.append((o.reward, o.reasons, o.status))
        return out

    # ---- optional overlap with the trainer's GPU work (same completions, same policy: no staleness)
    def set_prompt_index(self, rows: list[dict]) -> None:
        """Map each prompt's user message to its sample fields, so prefetch can start from the
        trainer's prompts alone."""
        self._index = {r["prompt"][-1]["content"]: r for r in rows}

    def prefetch(self, prompts, completions) -> bool:
        """Start ``_evaluate`` in a background thread for a just-generated batch. ``__call__`` uses the
        result only if it is called with exactly the same prompts and completion texts."""
        import concurrent.futures as cf

        index = getattr(self, "_index", None)
        if not index:
            return False
        try:
            rows = [index[p[-1]["content"]] for p in prompts]
        except (KeyError, TypeError, IndexError):
            return False
        texts = [completion_text(c) for c in completions]
        samples = [Sample(r["operator"], r["passage"], r["question"], r["gold_answer"],
                          r.get("supporting_sentence", "")) for r in rows]
        key = self._batch_key(samples, texts)
        if not hasattr(self, "_prefetch_pool"):
            self._prefetch_pool = cf.ThreadPoolExecutor(max_workers=1)
        self._pending = (key, self._prefetch_pool.submit(self._evaluate, samples, texts))
        return True

    @staticmethod
    def _batch_key(samples: list[Sample], texts: list[str]) -> tuple:
        return tuple((s.operator, s.question, s.passage, t) for s, t in zip(samples, texts))

    def __call__(self, prompts=None, completions=None, *, operator, passage, question, gold_answer,
                 supporting_sentence=None, prompt_id=None, log_metric=None, **_):
        n = len(completions)
        texts = [completion_text(c) for c in completions]
        samples = [Sample(operator[i], passage[i], question[i], gold_answer[i],
                          (supporting_sentence or [""] * n)[i]) for i in range(n)]
        # 1) checks, verification, effects: prefetched result if it is for exactly this batch
        t0 = time.time()
        pending, self._pending = getattr(self, "_pending", None), None
        used_prefetch = False
        if pending is not None and pending[0] == self._batch_key(samples, texts):
            parsed, verdict, effects = pending[1].result()
            used_prefetch = True
        else:
            parsed, verdict, effects = self._evaluate(samples, texts)
        reward_wait_s = time.time() - t0
        # 2) score
        rewards, records, flags, covs = [], [], [], []
        group_peers: dict[str, list[str]] = {}
        for i, (s, out) in enumerate(zip(samples, parsed)):
            if out is not None:
                group_peers.setdefault(s.question, []).append(out["passage"])
        for i, (s, t, out) in enumerate(zip(samples, texts, parsed)):
            v = verdict.get(i)
            status = v.status if v else None
            eff = effects.get(i) if (out is not None and status == "pass") else None
            peers = [p for p in group_peers.get(s.question, []) if out is None or p != out["passage"]]
            peers += self.archive.get(s.question, [])
            o = score_completion(s, t, verification=status, effect=eff,
                                 type_confidence=self._type_confidence(v), peers=peers, weights=self.weights)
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
            step = self.monitor.record_step(flags, covs)
            if log_metric is not None:                       # TRL averages these per logging step
                n_all = max(1, len(records))
                for st in ("valid", "invalid", "format_invalid", "unavailable"):
                    log_metric(f"frac_{st}", sum(r["status"] == st for r in records) / n_all)
                effects = [r["components"].get("effect") for r in records if r["status"] == "valid"]
                if effects:
                    log_metric("effect_valid_mean", sum(effects) / len(effects))
                log_metric("mask_rate", step.mask_rate)
                log_metric("reward_wait_seconds", reward_wait_s)
                log_metric("reward_prefetch_used", float(used_prefetch))
                if self.evaluator_effect is not None and hasattr(self.evaluator_effect, "failures"):
                    log_metric("reader_failures_total", float(self.evaluator_effect.failures))
            chk = self.monitor.run_check()
            if not chk.ok:
                self.stop_reason = "; ".join(chk.reasons)
            if self.log_path:
                self.log_path.parent.mkdir(parents=True, exist_ok=True)
                with self.log_path.open("a", encoding="utf-8") as f:
                    for rec in records:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rewards


# ------------------------------------------------------------------ evaluator-based effect, fault injection

EVALUATOR_SYSTEM = ("You answer questions using ONLY the provided context. If the answer is not in the context, "
                 "reply exactly with: I don't know. Give the shortest exact answer possible.")


def make_evaluator_effect(client_factory, evaluator_model: str, *, max_tokens: int = 64):
    """Behavioural effect for partial evidence / conflict evidence with an evaluator model (training
    evaluator, e.g. gemma-3-4b). Partial evidence: 1 if the evaluator answers instead of abstaining
    (hallucination on missing information). Conflict: 1 if the evaluator, given gold + conflicting
    passage (random order fixed by hash), outputs the alternate. Service failures -> None
    (the component is then treated as 0; validity is unaffected)."""
    import hashlib
    import threading

    from ragfailbench.evaluation.generation_metrics import contains_answer_variant

    tls = threading.local()

    def client():
        if getattr(tls, "c", None) is None:
            tls.c = client_factory()
        return tls.c

    def effect(sample: Sample, out: dict) -> float | None:
        if sample.operator == "partial_evidence":
            ctx = out["passage"]
        else:
            docs = [sample.passage, out["passage"]]
            if int(hashlib.sha1(sample.question.encode()).hexdigest(), 16) % 2:
                docs.reverse()
            ctx = "\n\n".join(docs)
        try:
            ans = client().complete(f"Context:\n{ctx}\n\nQuestion: {sample.question}\nAnswer:",
                                    system_content=EVALUATOR_SYSTEM, max_tokens=max_tokens, temperature=0.0,
                                    model=evaluator_model)
        except Exception as exc:  # noqa: BLE001 - counted and reported, never silent
            effect.failures += 1
            effect.last_error = f"{type(exc).__name__}: {str(exc)[:120]}"
            return None
        effect.calls += 1
        a = (ans or "").strip().lower()
        if sample.operator == "partial_evidence":
            return 0.0 if (not a or "i don't know" in a or "i do not know" in a) else 1.0
        return 1.0 if contains_answer_variant(a, out.get("alternate", "")) else 0.0

    effect.calls, effect.failures, effect.last_error = 0, 0, None
    return effect


class FaultInjectingClient:
    """Wraps an LLM client and raises a service error on a fraction of calls (pilot test of the
    outage path: masked rewards, retries, monitor). Deterministic given the seed."""

    def __init__(self, inner, rate: float, seed: int = 2026):
        import random
        self.inner, self.rate, self.rng = inner, rate, random.Random(seed)

    def complete(self, *a, **kw):
        if self.rng.random() < self.rate:
            raise RuntimeError("injected verification-service failure")
        return self.inner.complete(*a, **kw)


# Legacy name (before the reader -> evaluator terminology migration, D105); kept for frozen configs and commands.
make_reader_effect = make_evaluator_effect
READER_SYSTEM = EVALUATOR_SYSTEM  # imported by the frozen RL-P4R6 sheet builder
