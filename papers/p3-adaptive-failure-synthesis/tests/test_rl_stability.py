"""Paper 3 / RL-P4: automated early-stopping rules, including the KL check RL-P3a missed (D066)."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from training.stability import InstabilityMonitor, checkpoint_early_stop, select_checkpoint, window_kl  # noqa: E402


def test_single_kl_spike_does_not_stop():
    m = InstabilityMonitor()
    for k in [0.02] * 9 + [1.28]:                     # RL-P3a step 147: 10-step mean 0.15
        assert m.update({"kl": k, "loss": 0.1, "grad_norm": 0.2}) == ""


def test_sustained_kl_stops():
    m = InstabilityMonitor()
    reasons = [m.update({"kl": 0.6}) for _ in range(10)]
    assert reasons[-1].startswith("mean KL") and all(r == "" for r in reasons[:-1])
    assert m.update({"kl": 0.0}) == reasons[-1]       # sticky


def test_nonfinite_loss_or_grad_stops():
    assert InstabilityMonitor().update({"loss": math.nan}) == "non-finite loss"
    assert InstabilityMonitor().update({"grad_norm": math.inf}) == "non-finite grad_norm"
    assert InstabilityMonitor().update({"kl": math.nan}) == "non-finite kl"


def test_window_kl():
    lh = [{"step": s, "kl": 0.1 * (s >= 5)} for s in range(1, 21)]
    assert abs(window_kl(lh, 10) - 0.06) < 1e-9          # steps 1-10: six of ten at 0.1
    assert window_kl([], 10) is None


def h(step, ve, hack=0.02, fmt=0.1, **kw):
    return {"step": step, "VE": ve, "hacking_proxy": hack, "format_invalid": fmt, **kw}


def test_checkpoint_rules_rl_p3a_history_does_not_stop():
    hist = [h(0, .2, .059, .19), h(30, .217, .029), h(50, .244, .013), h(100, .294, .023), h(150, .317, .032),
            h(200, .294, .043, kl_window=0.018)]
    assert checkpoint_early_stop(hist)["stop"] is False
    assert select_checkpoint(hist) == 150


def test_checkpoint_rules_trigger():
    assert checkpoint_early_stop([h(0, .3), h(30, .24), h(50, .24)])["stop"]                  # degradation x2
    assert not checkpoint_early_stop([h(0, .3), h(30, .24), h(50, .30)])["stop"]
    assert checkpoint_early_stop([h(0, .2, .02), h(30, .2, .09)])["stop"]                    # hacking rise
    assert checkpoint_early_stop([h(0, .2), h(30, .2, kl_window=0.7)])["reasons"][0].startswith("KL")
    assert checkpoint_early_stop([h(0, .2), h(30, .2, nonfinite=True)])["stop"]
    assert checkpoint_early_stop([h(0, .2), h(30, .2, fmt=.6)])["stop"]


def test_select_ties_to_earlier():
    assert select_checkpoint([h(100, .3), h(50, .3), h(150, .29)]) == 50


def test_stage_driver_uploads_final_marks_after_last_sync():
    """RL-P4a bug: P4A_DONE was marked after the last sync, so the watcher never saw it (idle alarm ended the run).
    The final phases.log upload must come after the P4A_DONE mark."""
    src = (Path(__file__).resolve().parent.parent / "scripts" / "rl_p4a_stage.sh").read_text()
    done = src.index("mark P4A_DONE")
    assert "aws s3 cp /opt/rfb/phases.log $DST/phases.log" in src[done:]
