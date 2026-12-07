"""Batched, cached, cascaded semantic verification for reward computation.

- **Cascade with short-circuit:** judges run in a fixed order (cheapest first). Acceptance
  requires *every* judge to pass, so the first explicit rejection decides and later judges are
  skipped. The decision is the same as running all judges; only cost changes.
- **Optional cheap pre-judge** (``prelim``): if set, its rejection is final when
  ``prelim_reject_final``. Saves cost but adds the pre-judge's false rejections (measure first).
- **Cache:** identical requests (judge model, system, prompt, max_tokens) are answered from a
  cache, which is persistable as JSONL.
- **Concurrency:** requests run in a thread pool; ``LLMClient`` is thread-safe for the Bedrock
  backend.
- **Outage vs. rejection:** an exception from the client (service / network failure after
  retries) makes the request ``unavailable``. A reply that is unparseable or lacks fields is a
  **rejection** (``judge_unparseable``), because a policy can influence a judge's output but
  not its availability.
"""

from __future__ import annotations

import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

from ragfailbench.generation.llm_client import extract_json

Decide = Callable[[dict[str, Any]], "bool | None"]


@dataclass(frozen=True)
class JudgeStep:
    model: str
    system: str
    build_prompt: Callable[["VerifyRequest"], str]
    decide: Decide
    max_tokens: int = 800


@dataclass
class VerifyRequest:
    key: str                      # caller's id (e.g. completion index)
    fields: dict[str, Any]        # whatever the prompt builders need


@dataclass
class VerifyResult:
    key: str
    status: str                   # pass | reject | unavailable
    calls: int = 0                # judge calls actually made (cache hits excluded)
    cache_hits: int = 0
    decided_by: str | None = None
    verdicts: list[dict[str, Any]] = field(default_factory=list)
    confidence: float | None = None   # min confidence over passing judges

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class VerdictCache:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self._d: dict[str, str] = {}
        self._lock = threading.Lock()
        if self.path and self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    self._d[r["k"]] = r["text"]

    @staticmethod
    def key(model: str, system: str, prompt: str, max_tokens: int) -> str:
        return hashlib.sha256(json.dumps([model, system, prompt, max_tokens]).encode()).hexdigest()

    def get(self, k: str) -> str | None:
        with self._lock:
            return self._d.get(k)

    def put(self, k: str, text: str) -> None:
        with self._lock:
            if k in self._d:
                return
            self._d[k] = text
            if self.path:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                with self.path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"k": k, "text": text}) + "\n")

    def __len__(self) -> int:
        return len(self._d)


class VerificationService:
    def __init__(self, client_factory: Callable[[], Any], steps: list[JudgeStep], *,
                 prelim: JudgeStep | None = None, prelim_reject_final: bool = False,
                 cache: VerdictCache | None = None, max_workers: int = 16):
        if not steps:
            raise ValueError("at least one judge step is required")
        self.client_factory = client_factory
        self.steps = steps
        self.prelim = prelim
        self.prelim_reject_final = prelim_reject_final
        self.cache = cache if cache is not None else VerdictCache()   # an empty cache is falsy
        self.max_workers = max_workers
        self._tls = threading.local()

    def _client(self):
        c = getattr(self._tls, "client", None)
        if c is None:
            c = self._tls.client = self.client_factory()
        return c

    def _ask(self, step: JudgeStep, req: VerifyRequest, res: VerifyResult) -> tuple[str, dict]:
        """Returns (verdict, record): verdict in pass | reject | unavailable."""
        prompt = step.build_prompt(req)
        k = VerdictCache.key(step.model, step.system, prompt, step.max_tokens)
        text = self.cache.get(k)
        if text is not None:
            res.cache_hits += 1
        else:
            try:
                text = self._client().complete(prompt, system_content=step.system, max_tokens=step.max_tokens,
                                               temperature=0.0, model=step.model)
            except Exception as exc:  # noqa: BLE001 - service failure, not the sample's fault
                return "unavailable", {"judge": step.model, "error": type(exc).__name__}
            res.calls += 1
            self.cache.put(k, text)
        data = extract_json(text)
        decision = None
        if data is not None:
            try:
                decision = step.decide(data)
            except (TypeError, ValueError):
                decision = None
        if decision is None:
            return "reject", {"judge": step.model, "error": "judge_unparseable"}
        conf = data.get("confidence")
        return ("pass" if decision else "reject"), {"judge": step.model, "pass": bool(decision),
                                                     "confidence": conf}

    def verify_one(self, req: VerifyRequest) -> VerifyResult:
        res = VerifyResult(key=req.key, status="pass")
        confs = []
        if self.prelim is not None:
            v, rec = self._ask(self.prelim, req, res)
            res.verdicts.append({**rec, "prelim": True})
            if v == "reject" and self.prelim_reject_final:
                res.status, res.decided_by = "reject", self.prelim.model
                return res
        for step in self.steps:
            v, rec = self._ask(step, req, res)
            res.verdicts.append(rec)
            if v == "reject":
                res.status, res.decided_by = "reject", step.model
                return res
            if v == "unavailable":
                res.status, res.decided_by = "unavailable", step.model
                return res
            if isinstance(rec.get("confidence"), (int, float)):
                confs.append(float(rec["confidence"]))
        res.confidence = min(confs) if confs else None
        return res

    def verify(self, requests: list[VerifyRequest], *, retry_unavailable: bool = True) -> list[VerifyResult]:
        """Verify concurrently. Unavailable requests get one second pass, so short outages do not
        turn into masked samples (and a selection bias)."""
        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            results = list(ex.map(self.verify_one, requests))
        if retry_unavailable:
            todo = [i for i, r in enumerate(results) if r.status == "unavailable"]
            if todo:
                with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
                    again = list(ex.map(self.verify_one, [requests[i] for i in todo]))
                for i, r in zip(todo, again):
                    r.calls += results[i].calls
                    results[i] = r
        return results
