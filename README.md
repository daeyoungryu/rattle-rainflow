# rattle-rainflow

Extract rainflow cycles from one ordered integer history. Each output record contains `(range, mean, count, start, end)`. The last two fields are zero-based sample indices. A count of 0.5 represents a half cycle.

```python
from rattle_rainflow import extract_cycles

assert extract_cycles([0, 4, 0]) == [
    (4, 2.0, 0.5, 0, 1),
    (4, 2.0, 0.5, 1, 2),
]
```

Pass at most 1,000,000 integers between −10⁹ and 10⁹. The function returns a list in extraction order, including residual half cycles. Interior plateaus use their last sample as the turning point. Splitting a history across calls can change the result because each call closes its own residual cycles.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

The compiler checks 6 local postconditions in `main.rt`. The contracts apply to the annotated helpers. Tests cover the surrounding algorithm, Python conversion and worker protocol. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

This standalone distribution derives from [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
