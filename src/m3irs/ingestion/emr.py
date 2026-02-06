from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from functools import lru_cache

from m3irs.utils.cache import FileFingerprint, fingerprint


@dataclass(frozen=True)
class EMRData:
    path: Path
    payload: dict[str, Any]


def load_emr(path: Path) -> EMRData:
    p = Path(path).resolve()
    if not p.exists():
        raise FileNotFoundError(str(p))
    fp = fingerprint(p)
    payload = _load_emr_cached(fp)
    if not isinstance(payload, dict):
        raise ValueError("EMR JSON must be an object at the top level.")
    return EMRData(path=p, payload=payload)


@lru_cache(maxsize=128)
def _load_emr_cached(fp: FileFingerprint) -> dict[str, Any]:
    payload = json.loads(Path(fp.path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("EMR JSON must be an object at the top level.")
    return payload
