"""Evaluator-effect classification: the evaluator-named entry point (terminology migration reader -> evaluator, D105).

The implementation stays in ``training/reader_effect.py``. That file is hash-frozen by RL-P4R6's sealed sampling key and
RL-P4R7's ``freeze.json`` (matcher v2 / v3 / v4 and R1 dependencies), so its bytes, and therefore its identifiers,
cannot change. This module re-exports it unchanged and adds evaluator-named aliases for every legacy ``reader`` name.
The aliases are the frozen module's own objects, so behaviour is identical.
"""
from training import reader_effect as _frozen

globals().update({k: v for k, v in vars(_frozen).items() if not k.startswith("__")})
for _k in list(vars(_frozen)):
    if "reader" in _k.lower() and not _k.startswith("__"):
        _new = _k.replace("READER", "EVALUATOR").replace("Reader", "Evaluator").replace("reader", "evaluator")
        globals()[_new] = getattr(_frozen, _k)
del _k
