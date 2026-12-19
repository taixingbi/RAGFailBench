"""Legacy module name, kept for backward compatibility (terminology migration reader -> evaluator, D105).

The code lives in ``training.evaluator_panel``. Importing this module returns that module.
"""
import sys

from training import evaluator_panel as _module

sys.modules[__name__] = _module
