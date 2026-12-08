"""Application-level spending limit for GPU time, combined with Bedrock spend in one phase cap.

The GPU instance's cost accrues continuously. ``GpuHoursGuard.tick()`` charges the elapsed time
since the last tick (hourly price / 3600 per second) to the same JSONL ledger the Bedrock
``BudgetGuard`` uses, and reports whether the phase cap minus a safety margin is reached:
    spent_phase (GPU + Bedrock) + projected cost until the next check  >=  cap - margin
The job wrapper then checkpoints and shuts down. AWS Budgets alerts are a second, independent
layer; the boot-time ``shutdown -h +MAX`` timer is the third.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class TickResult:
    stop: bool
    phase_spent_usd: float
    gpu_spent_usd: float
    reason: str = ""


class GpuHoursGuard:
    def __init__(self, *, ledger_path: str | Path, phase: str, run_id: str, price_per_hour: float,
                 phase_cap_usd: float, margin_usd: float = 1.0, check_interval_s: float = 300.0,
                 clock: Callable[[], float] = time.time, instance_type: str = "",
                 history_paths: "list[str | Path] | None" = None):
        if price_per_hour <= 0 or phase_cap_usd <= 0:
            raise ValueError("price and cap must be positive")
        self.ledger_path = Path(ledger_path)
        self.history_paths = [Path(h) for h in (history_paths or [])]   # read-only, each file counted once
        self.phase, self.run_id = phase, run_id
        self.price = price_per_hour
        self.cap, self.margin = phase_cap_usd, margin_usd
        self.interval = check_interval_s
        self.clock = clock
        self.instance_type = instance_type
        self.last = clock()
        self.gpu_spent = 0.0

    def _phase_spent(self) -> float:
        from ragfailbench.budget import iter_ledger_entries

        return sum(float(e.get("usd", 0.0)) for e in iter_ledger_entries([self.ledger_path, *self.history_paths])
                   if e.get("phase") == self.phase)

    def tick(self) -> TickResult:
        now = self.clock()
        usd = max(0.0, now - self.last) / 3600.0 * self.price
        self.last = now
        self.gpu_spent += usd
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now, "run_id": self.run_id, "phase": self.phase, "kind": "gpu_time",
                                "instance_type": self.instance_type, "usd": round(usd, 6),
                                "price_per_hour": self.price}) + "\n")
        spent = self._phase_spent()
        projected = spent + self.interval / 3600.0 * self.price
        if projected >= self.cap - self.margin:
            return TickResult(True, spent, self.gpu_spent,
                              f"phase {self.phase}: spent ${spent:.2f}, next interval would reach "
                              f"${projected:.2f} >= cap ${self.cap:.2f} - margin ${self.margin:.2f}")
        return TickResult(False, spent, self.gpu_spent)
