"""Rainflow cycle counting for integer time series."""

from __future__ import annotations

import os
import struct
import subprocess
from collections.abc import Iterable
from itertools import islice
from pathlib import Path

_MAX_BYTES = 16 * 1024 * 1024


class InvalidInput(RuntimeError):
    """An input record failed validation in the worker."""


def _engine() -> Path:
    path = os.getenv("RATTLE_RAINFLOW_BIN")

    if path:
        return Path(path).resolve()
    name = "_rattle_rainflow_data"
    binary = Path(__file__).with_name(name) / "worker"
    if not binary.is_file():
        from importlib.metadata import distribution

        binary = Path(distribution("rattle-rainflow").locate_file(name)) / "worker"
    return binary


def _send(request: bytearray) -> bytes:
    if not request:
        return b""
    binary = _engine()
    if not binary.is_file():
        raise FileNotFoundError("Install the wheel or set RATTLE_RAINFLOW_BIN")
    run = subprocess.run(
        [str(binary)], check=False, input=request, capture_output=True, timeout=120
    )
    if run.returncode == 2:
        raise InvalidInput("Rattle worker failed with exit code 2")
    if run.returncode:
        raise RuntimeError(f"Rattle worker failed with exit code {run.returncode}")
    return run.stdout


_SHIFT = 1_000_000_000

_MAX_SAMPLES = 1_000_000

_CYCLE = struct.Struct("<III")


def extract_cycles(
    samples: Iterable[int],
) -> list[tuple[int, float, float, int, int]]:
    """Return (range, mean, count, start, end) in rainflow extraction order.

    Accept at most one million Python integers between -10**9 and 10**9.
    The result is materialized, including any residual half cycles.
    """
    values = list(islice(samples, _MAX_SAMPLES + 1))
    n = len(values)
    if n > _MAX_SAMPLES:
        raise ValueError("At most 1000000 samples")
    shifted = []
    for v in values:
        if type(v) is not int or not -_SHIFT <= v <= _SHIFT:
            raise ValueError("Samples must be integers in [-1000000000, 1000000000]")
        shifted.append(v + _SHIFT)
    if n < 2:
        return []
    request = bytearray(struct.pack("<III", 4, n, 0))
    request.extend(struct.pack(f"<{n}I", *shifted))
    del shifted
    data = _send(request)
    if not data or len(data) % _CYCLE.size or len(data) > (n - 1) * _CYCLE.size:
        raise RuntimeError("Invalid cycle data size")
    cycles = []
    for i, j, halves in _CYCLE.iter_unpack(data):
        if not i < j < n or halves not in (1, 2):
            raise RuntimeError("Invalid cycle indices or count")
        x, y = values[i], values[j]
        cycles.append((abs(x - y), (x + y) * 0.5, halves * 0.5, i, j))
    return cycles


__all__ = ["extract_cycles"]
