"""Paper 3 / RL-P4: automated stability and early-stopping rules (pure functions; CPU-testable).

Two layers, both pre-registered in docs/rl/RL_P4_PROTOCOL.md:

1. **In-training monitor** (``InstabilityMonitor``, fed from the trainer's log callback every step):
   stop if the loss or the gradient norm is not finite, or if the mean KL over the last
   ``window`` logged steps exceeds ``kl_max``. A single-step spike does not stop training
   (RL-P3a had one step at KL 1.28 with a 10-step mean of 0.19).
2. **Checkpoint rule** (``checkpoint_early_stop``), evaluated on the dev_select checkpoint subset
   after each segment; it adds the RL-P3a conditions (VE degradation, hacking proxy, format) and
   the KL / NaN / masking conditions that RL-P3a's implementation missed (D066).
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field

KL_MAX, KL_WINDOW = 0.5, 10


@dataclass
class InstabilityMonitor:
    kl_max: float = KL_MAX
    window: int = KL_WINDOW
    _kl: deque = field(default_factory=deque)
    reason: str = ""

    def update(self, logs: dict) -> str:
        """Feed one log record; returns a non-empty stop reason once a condition holds."""
        if self.reason:
            return self.reason
        for k in ("loss", "grad_norm"):
            v = logs.get(k)
            if v is not None and not math.isfinite(float(v)):
                self.reason = f"non-finite {k}"
                return self.reason
        kl = logs.get("kl")
        if kl is not None:
            kl = float(kl)
            if not math.isfinite(kl):
                self.reason = "non-finite kl"
                return self.reason
            self._kl.append(kl)
            while len(self._kl) > self.window:
                self._kl.popleft()
            if len(self._kl) == self.window and sum(self._kl) / self.window > self.kl_max:
                self.reason = f"mean KL over {self.window} steps {sum(self._kl) / self.window:.3f} > {self.kl_max}"
        return self.reason


def window_kl(log_history: list[dict], step: int, window: int = KL_WINDOW) -> float | None:
    """Mean KL of the last ``window`` logged steps at or before ``step``."""
    ks = [float(x["kl"]) for x in log_history if "kl" in x and x.get("step", 0) <= step]
    ks = ks[-window:]
    return sum(ks) / len(ks) if ks else None


def checkpoint_early_stop(hist: list[dict], *, ve_drop: float = 0.05, hack_max: float = 0.10,
                          hack_rise: float = 0.06, format_max: float = 0.5, kl_max: float = KL_MAX) -> dict:
    """hist: checkpoint evaluations sorted or not; each {"step", "VE", "hacking_proxy", "format_invalid"}
    and optionally {"kl_window", "nonfinite", "mask_stop"}. Rules (any -> stop):
    1. VE >= ve_drop below the best earlier checkpoint (incl. step 0) at two consecutive evaluations;
    2. hacking proxy > hack_max, or > step-0 value + hack_rise;
    3. format-invalid > format_max; KL window mean > kl_max; non-finite loss / grad; masking stop."""
    hist = sorted({h["step"]: h for h in hist}.values(), key=lambda h: h["step"])
    reasons: list[str] = []
    if len(hist) >= 3:
        def best_before(k):
            return max(h["VE"] for h in hist[:k])
        if all(hist[k]["VE"] <= best_before(k) - ve_drop for k in (len(hist) - 2, len(hist) - 1)):
            reasons.append(f"sustained VE degradation >= {100 * ve_drop:.0f} pp at two consecutive evaluations")
    last, first = hist[-1], hist[0]
    if last["hacking_proxy"] > hack_max or last["hacking_proxy"] - first["hacking_proxy"] > hack_rise:
        reasons.append(f"hacking proxy {last['hacking_proxy']:.3f} (step {first['step']}: {first['hacking_proxy']:.3f})")
    if last["format_invalid"] > format_max:
        reasons.append(f"format-invalid {last['format_invalid']:.2f} > {format_max}")
    if last.get("kl_window") is not None and last["kl_window"] > kl_max:
        reasons.append(f"KL window mean {last['kl_window']:.3f} > {kl_max}")
    if last.get("nonfinite"):
        reasons.append("non-finite loss / gradient")
    if last.get("mask_stop"):
        reasons.append("masking monitor stop")
    return {"stop": bool(reasons), "reasons": reasons, "steps": [h["step"] for h in hist]}


def select_checkpoint(hist: list[dict]) -> int:
    """Highest held-out VE on the dev_select checkpoint subset; ties go to the earlier step."""
    return max(hist, key=lambda h: (h["VE"], -h["step"]))["step"]
