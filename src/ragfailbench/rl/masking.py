"""Masking monitor: samples whose verification service failed are excluded from the GRPO loss.

Excluding them is safe only if outages are rare and unrelated to the samples. This monitor
tracks the mask rate and compares masked vs. kept samples on observable covariates (completion
length, operator, prompt length) with standardised mean differences. A run stops, or a step is
skipped, when the checks fail.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field


@dataclass
class MaskCheck:
    ok: bool
    mask_rate: float
    reasons: list[str] = field(default_factory=list)
    smd: dict[str, float] = field(default_factory=dict)


def standardized_mean_difference(a: list[float], b: list[float]) -> float:
    if len(a) < 2 or len(b) < 2:
        return 0.0
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    sd = math.sqrt((va + vb) / 2)
    return 0.0 if sd == 0 else (ma - mb) / sd


class MaskMonitor:
    def __init__(self, *, step_skip_rate: float = 0.05, stop_rate: float = 0.20, window: int = 50,
                 smd_threshold: float = 0.25, min_masked_for_bias: int = 20):
        self.step_skip_rate = step_skip_rate
        self.stop_rate = stop_rate
        self.smd_threshold = smd_threshold
        self.min_masked = min_masked_for_bias
        self.steps: deque[tuple[int, int]] = deque(maxlen=window)
        self.masked: dict[str, list[float]] = {}
        self.kept: dict[str, list[float]] = {}

    def record_step(self, masked_flags: list[bool], covariates: list[dict[str, float]]) -> MaskCheck:
        """Record one step; returns whether the step may be used (mask rate below the skip rate)."""
        n, m = len(masked_flags), sum(masked_flags)
        self.steps.append((m, n))
        for flag, cov in zip(masked_flags, covariates):
            target = self.masked if flag else self.kept
            for k, v in cov.items():
                target.setdefault(k, []).append(float(v))
        rate = m / n if n else 0.0
        reasons = [f"step_mask_rate {rate:.0%} > {self.step_skip_rate:.0%}"] if rate > self.step_skip_rate else []
        return MaskCheck(ok=not reasons, mask_rate=rate, reasons=reasons)

    def run_check(self) -> MaskCheck:
        """Rolling checks across the window: overall mask rate and covariate balance."""
        m = sum(x for x, _ in self.steps)
        n = sum(y for _, y in self.steps)
        rate = m / n if n else 0.0
        reasons, smd = [], {}
        if rate > self.stop_rate:
            reasons.append(f"rolling_mask_rate {rate:.0%} > {self.stop_rate:.0%}")
        n_masked = len(next(iter(self.masked.values()), []))
        if n_masked >= self.min_masked:
            for k in self.masked:
                smd[k] = round(standardized_mean_difference(self.masked[k], self.kept.get(k, [])), 3)
                if abs(smd[k]) > self.smd_threshold:
                    reasons.append(f"masked samples differ in {k} (SMD {smd[k]:+.2f})")
        return MaskCheck(ok=not reasons, mask_rate=rate, reasons=reasons, smd=smd)
