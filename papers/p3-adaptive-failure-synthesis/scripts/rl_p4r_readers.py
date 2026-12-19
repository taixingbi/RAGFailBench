"""Legacy script name, kept for backward compatibility (terminology migration reader -> evaluator, D105).

The code lives in ``scripts/rl_p4r_evaluators.py``. Run as a script, this file runs that one with the same arguments
(registered protocols name ``python scripts/rl_p4r_readers.py ...``; the old flag ``--readers`` is still accepted).
Imported, it returns that module.
"""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("rl_p4r_evaluators.py")), run_name="__main__")
else:
    sys.path.insert(0, str(Path(__file__).parent))
    import rl_p4r_evaluators as _module  # noqa: E402

    sys.modules[__name__] = _module
