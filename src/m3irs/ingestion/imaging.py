from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional
from functools import lru_cache

from m3irs.utils.cache import FileFingerprint, fingerprint


@dataclass(frozen=True)
class ImagingData:
    path: Path
    kind: str  # "dicom" | "image" | "unknown"
    metadata: dict[str, Any]
    pixels: Optional[Any] = None  # kept opaque to avoid hard deps


def load_imaging(path: Path) -> ImagingData:
    """
    Load imaging input.

    - If `pydicom` is installed and file looks like DICOM, returns metadata + pixel_array.
    - Otherwise, attempts to load common image formats via Pillow (if installed).
    - Falls back to metadata-only if dependencies are missing.
    """
    p = Path(path).resolve()
    if not p.exists():
        raise FileNotFoundError(str(p))

    fp = fingerprint(p)
    kind, metadata, pixels = _load_imaging_cached(fp)
    return ImagingData(path=p, kind=kind, metadata=metadata, pixels=pixels)


@lru_cache(maxsize=64)
def _load_imaging_cached(fp: FileFingerprint) -> tuple[str, dict[str, Any], Optional[Any]]:
    p = Path(fp.path)
    metadata: dict[str, Any] = {"filename": p.name, "suffix": p.suffix.lower()}

    # Try PGM (ASCII P2) with no external deps
    if p.suffix.lower() == ".pgm":
        try:
            pixels, w, h, maxval = _load_pgm_ascii_p2(p)
            metadata.update({"format": "pgm_p2", "width": w, "height": h, "maxval": maxval})
            return "image", metadata, pixels
        except Exception:
            pass

    # Try DICOM
    try:
        import pydicom  # type: ignore

        ds = pydicom.dcmread(str(p), stop_before_pixels=False, force=True)
        metadata.update(
            {
                "patient_id": getattr(ds, "PatientID", None),
                "study_date": getattr(ds, "StudyDate", None),
                "modality": getattr(ds, "Modality", None),
                "rows": getattr(ds, "Rows", None),
                "cols": getattr(ds, "Columns", None),
            }
        )
        pixels = getattr(ds, "pixel_array", None)
        return "dicom", metadata, pixels
    except Exception:
        pass

    # Try standard image
    try:
        from PIL import Image  # type: ignore

        img = Image.open(p)
        metadata.update({"mode": img.mode, "size": img.size})
        return "image", metadata, img
    except Exception:
        return "unknown", metadata, None


def _load_pgm_ascii_p2(path: Path) -> tuple[list[list[int]], int, int, int]:
    """
    Minimal ASCII PGM (P2) reader.

    Returns pixels as a nested Python list to avoid numpy dependency.
    """
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    # Remove comments and split into tokens
    tokens: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            continue
        if "#" in line:
            line = line.split("#", 1)[0].strip()
        if line:
            tokens.extend(line.split())

    if not tokens or tokens[0] != "P2":
        raise ValueError("Not an ASCII PGM (P2) file.")

    if len(tokens) < 4:
        raise ValueError("Invalid PGM header.")

    w = int(tokens[1])
    h = int(tokens[2])
    maxval = int(tokens[3])
    data = [int(x) for x in tokens[4:]]
    if len(data) < w * h:
        raise ValueError("PGM pixel data is incomplete.")

    pixels: list[list[int]] = []
    idx = 0
    for _ in range(h):
        row = data[idx : idx + w]
        pixels.append(row)
        idx += w
    return pixels, w, h, maxval
