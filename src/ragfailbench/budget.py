"""Hard application-level budget guard and cost ledger for paid model calls.

Before each call the guard reserves the call's worst-case cost (estimated input tokens, the
full ``max_tokens`` output, all at the model's price). It refuses the call (``BudgetExceeded``)
if spent + reserved-in-flight + this reservation would pass any cap, so a run stops *before*
exceeding its limit. After the call it commits the actual cost from the reported token usage
(or the worst case if usage is missing) and appends a line to a JSONL ledger. The ledger is
read at start-up, so caps are cumulative across runs and processes that share it.

Unknown models and missing prices fail closed: no price, no call.
"""

from __future__ import annotations

import json
import math
import re
import threading
import time
import uuid
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any


# Failed attempts that may still have been billed (the request reached the model).
POSSIBLY_BILLED_ERRORS = frozenset({"ReadTimeoutError", "ReadTimeout", "TimeoutException",
                                    "ModelTimeoutException"})


class BudgetExceeded(RuntimeError):
    """The next call could push spend past an approved cap; nothing was sent."""


class StopConditionTriggered(RuntimeError):
    """A run-health stop condition (e.g. error rate) fired; nothing was sent."""


class PriceTable:
    """USD per 1M input / output tokens, keyed by Bedrock model ID."""

    def __init__(self, prices: dict[str, dict[str, float]], source: str = ""):
        self.prices = prices
        self.source = source

    @classmethod
    def from_json(cls, path: str | Path) -> PriceTable:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(data["models"], source=f"{Path(path).name} ({data.get('retrieved', '?')})")

    def lookup(self, model_id: str) -> dict[str, float]:
        # Cross-region profiles (us.*) are priced as the base model and vice versa.
        base = model_id[3:] if model_id.startswith("us.") else model_id
        for key in (model_id, base, "us." + base):
            if key in self.prices:
                p = self.prices[key]
                return {"input": float(p["input"]), "output": float(p["output"])}
        raise KeyError(f"no price for model {model_id!r} in {self.source or 'price table'}")

    def cost(self, model_id: str, input_tokens: float, output_tokens: float) -> float:
        p = self.lookup(model_id)
        return (input_tokens * p["input"] + output_tokens * p["output"]) / 1e6


def estimate_input_tokens(messages: list[dict[str, Any]], chars_per_token: float = 2.5) -> int:
    """Deliberately high estimate (English averages ~4 chars/token) plus per-message overhead."""
    chars = 0
    for m in messages:
        c = m.get("content", "")
        chars += len(c) if isinstance(c, str) else sum(len(str(p)) for p in c)
    return math.ceil(chars / chars_per_token) + 20 * len(messages) + 50


@dataclass
class Reservation:
    id: str
    model_id: str
    worst_usd: float
    est_input_tokens: int
    max_output_tokens: int



# ---------------------------------------------------------------------- ledger files
def unique_ledger_paths(paths: "list[str | Path]") -> list[Path]:
    """Existing ledger files, each counted once even if reached through a symlink or listed twice."""
    seen: set[Path] = set()
    out: list[Path] = []
    for p in paths:
        p = Path(p)
        if not p.exists():
            continue
        r = p.resolve()
        if r in seen:
            continue
        seen.add(r)
        out.append(p)
    return out


def iter_ledger_entries(paths: "list[str | Path]"):
    """Yield ledger entries from JSONL files (``.jsonl`` or gzip-compressed ``.jsonl.gz``), each file once."""
    import gzip

    for p in unique_ledger_paths(paths):
        opener = gzip.open if p.suffix == ".gz" else open
        with opener(p, "rt", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


def ledger_dir_paths(ledger_dir: str | Path) -> list[Path]:
    """Phase ledgers in a directory (``<phase>.jsonl`` and closed ``<phase>.jsonl.gz``), sorted."""
    d = Path(ledger_dir)
    if not d.is_dir():
        return []
    return sorted([*d.glob("*.jsonl"), *d.glob("*.jsonl.gz")])


class PhaseLedgers:
    """Ledger layout with one file per phase, so no single file grows without bound.

    - ``<data_dir>/cost_ledger.jsonl``: the original shared ledger, frozen (read only);
    - ``<data_dir>/ledger/<phase>.jsonl``: the open ledger a phase appends to;
    - ``<data_dir>/ledger/<phase>.jsonl.gz``: a closed phase (compressed, read only).
    Budget guards write to ``write_path(phase)`` and read ``read_paths()``.
    """

    def __init__(self, data_dir: str | Path, *, frozen: str = "cost_ledger.jsonl", subdir: str = "ledger"):
        self.data_dir = Path(data_dir)
        self.frozen = self.data_dir / frozen
        self.dir = self.data_dir / subdir

    def write_path(self, phase: str) -> Path:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", phase):
            raise ValueError(f"invalid phase name for a ledger file: {phase!r}")
        return self.dir / f"{phase}.jsonl"

    def read_paths(self) -> list[Path]:
        return unique_ledger_paths([self.frozen, *ledger_dir_paths(self.dir)])

    def entries(self):
        return iter_ledger_entries(self.read_paths())


class BudgetGuard:
    """Thread-safe guard over one or more caps, backed by an append-only JSONL ledger.

    ``caps`` maps a scope to USD: ``"total"`` counts every ledger entry; ``"phase:<name>"``
    counts entries of that phase; ``"run:<id>"`` entries of that run. The guard's own entries
    carry ``phase`` and ``run_id``.

    ``history_paths`` (optional) are further ledgers that are read at start-up but never written,
    e.g. a frozen ledger plus closed per-phase ledgers (``.jsonl.gz`` allowed). Every file is
    counted once, also when ``ledger_path`` is among them or reached through a symlink.
    """

    def __init__(
        self,
        *,
        ledger_path: str | Path,
        prices: PriceTable,
        caps: dict[str, float],
        phase: str,
        run_id: str,
        max_error_rate: float = 0.2,
        error_window: int = 50,
        min_calls_for_error_rate: int = 10,
        history_paths: "list[str | Path] | None" = None,
    ):
        if not caps:
            raise ValueError("at least one cap is required")
        self.ledger_path = Path(ledger_path)
        self.history_paths = [Path(h) for h in (history_paths or [])]
        self.prices = prices
        self.caps = dict(caps)
        self.phase = phase
        self.run_id = run_id
        self.max_error_rate = max_error_rate
        self.min_calls_for_error_rate = min_calls_for_error_rate
        self._outcomes: deque[bool] = deque(maxlen=error_window)
        self._lock = threading.Lock()
        self._inflight: dict[str, Reservation] = {}
        self._spent = {scope: 0.0 for scope in self.caps}
        self.calls = 0
        self._load()

    # ------------------------------------------------------------------ ledger
    def _scopes_of(self, entry: dict[str, Any]) -> list[str]:
        out = []
        for scope in self.caps:
            if scope == "total":
                out.append(scope)
            elif scope.startswith("phase:") and entry.get("phase") == scope[6:]:
                out.append(scope)
            elif scope.startswith("run:") and entry.get("run_id") == scope[4:]:
                out.append(scope)
        return out

    def _load(self) -> None:
        for entry in iter_ledger_entries([self.ledger_path, *self.history_paths]):
            for scope in self._scopes_of(entry):
                self._spent[scope] += float(entry.get("usd", 0.0))

    def _append(self, entry: dict[str, Any]) -> None:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # ------------------------------------------------------------------ guard
    def spent(self, scope: str = "total") -> float:
        with self._lock:
            return self._spent[scope]

    def remaining(self, scope: str = "total") -> float:
        with self._lock:
            inflight = sum(r.worst_usd for r in self._inflight.values())
            return self.caps[scope] - self._spent[scope] - inflight

    def reserve(self, model_id: str, messages: list[dict[str, Any]], max_tokens: int) -> Reservation:
        est_in = estimate_input_tokens(messages)
        worst = self.prices.cost(model_id, est_in, max_tokens)  # KeyError if unpriced: fail closed
        with self._lock:
            n = len(self._outcomes)
            if n >= self.min_calls_for_error_rate:
                rate = 1 - sum(self._outcomes) / n
                if rate > self.max_error_rate:
                    raise StopConditionTriggered(
                        f"error rate {rate:.0%} over the last {n} calls exceeds {self.max_error_rate:.0%}")
            inflight = sum(r.worst_usd for r in self._inflight.values())
            for scope, cap in self.caps.items():
                if self._spent[scope] + inflight + worst > cap + 1e-12:
                    raise BudgetExceeded(
                        f"{scope}: spent ${self._spent[scope]:.4f} + in flight ${inflight:.4f} + "
                        f"next call up to ${worst:.4f} would exceed the cap ${cap:.2f}")
            res = Reservation(uuid.uuid4().hex[:12], model_id, worst, est_in, max_tokens)
            self._inflight[res.id] = res
            return res

    def commit(self, res: Reservation, usage: dict[str, Any] | None, *, ok: bool = True,
               possibly_billed_failed_attempts: int = 0, meta: dict[str, Any] | None = None) -> float:
        """Record a completed call. Earlier attempts that timed out (and may have been billed)
        are added at worst-case cost each."""
        tin = (usage or {}).get("prompt_tokens")
        tout = (usage or {}).get("completion_tokens")
        if tin is None or tout is None:
            usd, basis = res.worst_usd, "worst_case_no_usage"
        else:
            usd, basis = self.prices.cost(res.model_id, tin, tout), "reported_usage"
        if possibly_billed_failed_attempts:
            usd += possibly_billed_failed_attempts * res.worst_usd
            basis += f"+{possibly_billed_failed_attempts}_timeout_attempts_worst_case"
        entry = {
            "ts": time.time(), "run_id": self.run_id, "phase": self.phase, "model_id": res.model_id,
            "input_tokens": tin, "output_tokens": tout, "usd": round(usd, 8), "basis": basis,
            "reserved_usd": round(res.worst_usd, 8), "ok": ok, "price_source": self.prices.source,
            **(meta or {}),
        }
        with self._lock:
            self._inflight.pop(res.id, None)
            for scope in self._scopes_of(entry):
                self._spent[scope] += usd
            self._outcomes.append(ok)
            self.calls += 1
            self._append(entry)
        return usd

    def release(self, res: Reservation, *, error: str = "", possibly_billed_attempts: int = 0) -> float:
        """A call that failed. Throttling / validation errors are not billed ($0); attempts that
        timed out may have been, and are charged at worst-case cost each."""
        usd = possibly_billed_attempts * res.worst_usd
        entry = {"ts": time.time(), "run_id": self.run_id, "phase": self.phase,
                 "model_id": res.model_id, "usd": round(usd, 8),
                 "basis": f"failed_{possibly_billed_attempts}_timeout_attempts_worst_case"
                 if possibly_billed_attempts else "failed_not_billed",
                 "reserved_usd": round(res.worst_usd, 8), "ok": False,
                 "error": re.sub(r"https?://\S+", "<url>", error)[:200],   # no endpoints in the ledger
                 "price_source": self.prices.source}
        with self._lock:
            self._inflight.pop(res.id, None)
            for scope in self._scopes_of(entry):
                self._spent[scope] += usd
            self._outcomes.append(False)
            self.calls += 1
            self._append(entry)
        return usd
