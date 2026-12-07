"""Check that LoRA weights were actually updated: lora_B matrices start at zero in PEFT, so
non-zero norms prove updates. Also compares two adapters (e.g. step 15 vs. resumed step 30)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def adapter_norms(path: str | Path) -> dict:
    from safetensors.numpy import load_file

    f = Path(path)
    f = f / "adapter_model.safetensors" if f.is_dir() else f
    t = load_file(str(f))
    b = {k: float((v.astype("float64") ** 2).sum() ** 0.5) for k, v in t.items() if "lora_B" in k}
    a = {k: float((v.astype("float64") ** 2).sum() ** 0.5) for k, v in t.items() if "lora_A" in k}
    return {"tensors": len(t), "lora_B_count": len(b), "lora_B_nonzero": sum(x > 0 for x in b.values()),
            "lora_B_norm_mean": sum(b.values()) / max(1, len(b)), "lora_A_norm_mean": sum(a.values()) / max(1, len(a))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("adapters", nargs="+")
    a = ap.parse_args(argv)
    out = {p: adapter_norms(p) for p in a.adapters}
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
