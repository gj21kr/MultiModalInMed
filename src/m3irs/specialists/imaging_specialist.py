from __future__ import annotations

from m3irs.domain.models import Finding
from m3irs.ingestion.imaging import ImagingData


class ImagingSpecialist:
    """
    Imaging specialist (encoder).

    Phase 1: deterministic metadata-based stub that produces structured findings.
    Replace `analyze()` with a real model wrapper later (e.g., CheXpert classifier).
    """

    def analyze(self, data: ImagingData) -> list[Finding]:
        findings: list[Finding] = []
        meta = data.metadata

        findings.append(
            Finding(
                modality="imaging",
                name="imaging_input",
                value={"kind": data.kind, "file": str(data.path)},
                confidence=None,
                summary="Imaging input loaded (model inference not enabled).",
                evidence={"metadata": meta},
            )
        )

        # Placeholder: do not infer diagnoses without a model
        return findings

