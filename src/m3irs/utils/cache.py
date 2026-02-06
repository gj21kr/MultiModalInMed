from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileFingerprint:
    path: str
    mtime_ns: int
    size: int


def fingerprint(path: Path) -> FileFingerprint:
    p = Path(path).resolve()
    st = p.stat()
    return FileFingerprint(path=str(p), mtime_ns=int(st.st_mtime_ns), size=int(st.st_size))

