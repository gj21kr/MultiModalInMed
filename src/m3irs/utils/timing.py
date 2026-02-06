from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator


@dataclass(frozen=True)
class Timing:
    name: str
    elapsed_ms: float


@contextmanager
def timed(name: str) -> Iterator[callable[[], float]]:
    start = time.perf_counter()

    def _elapsed_ms() -> float:
        return (time.perf_counter() - start) * 1000.0

    try:
        yield _elapsed_ms
    finally:
        pass

