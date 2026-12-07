"""Checkpoint discovery and S3 synchronisation for resumable training.

A checkpoint directory ``checkpoint-<step>`` counts as complete only if it holds
``trainer_state.json`` and an adapter (``adapter_model.safetensors`` or ``.bin``). A checkpoint
interrupted while being written is therefore never resumed from. S3 transfers go through
``aws s3 sync`` (the instance role provides credentials); the runner is injectable for tests.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Callable, Sequence

Runner = Callable[[Sequence[str]], int]
_CKPT = re.compile(r"^checkpoint-(\d+)$")
ADAPTER_FILES = ("adapter_model.safetensors", "adapter_model.bin")


def is_complete(ckpt: Path) -> bool:
    if not (ckpt / "trainer_state.json").is_file():
        return False
    try:
        json.loads((ckpt / "trainer_state.json").read_text())
    except (json.JSONDecodeError, OSError):
        return False
    return any((ckpt / f).is_file() for f in ADAPTER_FILES)


def latest_complete_checkpoint(output_dir: str | Path) -> Path | None:
    d = Path(output_dir)
    if not d.is_dir():
        return None
    found = []
    for p in d.iterdir():
        m = _CKPT.match(p.name)
        if m and p.is_dir() and is_complete(p):
            found.append((int(m.group(1)), p))
    return max(found)[1] if found else None


def _run(cmd: Sequence[str]) -> int:
    return subprocess.run(list(cmd), check=False).returncode


def s3_sync(src: str, dst: str, *, runner: Runner = _run, dry_run: bool = False) -> list[str]:
    cmd = ["aws", "s3", "sync", src, dst, "--only-show-errors"]
    if not dry_run:
        rc = runner(cmd)
        if rc != 0:
            raise RuntimeError(f"s3 sync failed ({rc}): {' '.join(cmd)}")
    return cmd


def resume_point(output_dir: str | Path, s3_uri: str | None, *, runner: Runner = _run,
                 dry_run: bool = False) -> Path | None:
    """Pull checkpoints from S3 (if configured), then return the newest complete one (or None)."""
    if s3_uri:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        s3_sync(s3_uri.rstrip("/") + "/", str(output_dir), runner=runner, dry_run=dry_run)
    return latest_complete_checkpoint(output_dir)
