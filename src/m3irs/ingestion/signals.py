from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional
from functools import lru_cache

from m3irs.utils.cache import FileFingerprint, fingerprint


@dataclass(frozen=True)
class ECGData:
    path: Path
    sampling_rate_hz: Optional[float]
    leads: list[str]
    samples: Any  # typically numpy.ndarray, kept opaque for optional deps
    metadata: dict[str, Any]


def load_ecg(path: Path) -> ECGData:
    """
    Load ECG signals from CSV (simple).

    Expected CSV shape:
    - columns: time (optional), lead1, lead2, ...
    - sampling rate: inferred if time column exists; otherwise must be provided via metadata later.
    """
    p = Path(path).resolve()
    if not p.exists():
        raise FileNotFoundError(str(p))

    fp = fingerprint(p)
    sampling_rate, leads, samples, metadata = _load_ecg_cached(fp)
    return ECGData(path=p, sampling_rate_hz=sampling_rate, leads=leads, samples=samples, metadata=metadata)


@lru_cache(maxsize=32)
def _load_ecg_cached(fp: FileFingerprint) -> tuple[Optional[float], list[str], Any, dict[str, Any]]:
    p = Path(fp.path)
    try:
        import pandas as pd  # type: ignore

        df = pd.read_csv(p)
    except ImportError as exc:
        raise RuntimeError("ECG CSV loading requires pandas. Install extra: m3irs[signals].") from exc

    cols = [c for c in df.columns]
    sampling_rate = None
    if "time" in cols or "t" in cols:
        tcol = "time" if "time" in cols else "t"
        t = df[tcol].to_numpy()
        if len(t) >= 2:
            dt = float(t[1] - t[0])
            if dt > 0:
                sampling_rate = 1.0 / dt
        lead_cols = [c for c in cols if c != tcol]
    else:
        lead_cols = cols

    samples = df[lead_cols].to_numpy()
    metadata = {"filename": p.name, "columns": cols}
    return sampling_rate, lead_cols, samples, metadata
