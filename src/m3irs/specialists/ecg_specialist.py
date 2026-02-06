from __future__ import annotations

import math

from m3irs.domain.models import Finding
from m3irs.ingestion.signals import ECGData


class ECGSpecialist:
    """
    ECG specialist (encoder).

    Phase 1: light-weight signal heuristics for demo purposes.
    Produces conservative findings and avoids diagnosis claims.
    """

    def analyze(self, data: ECGData) -> list[Finding]:
        findings: list[Finding] = []

        sr = data.sampling_rate_hz
        findings.append(
            Finding(
                modality="signals",
                name="ecg_input",
                value={"file": str(data.path), "leads": data.leads, "sampling_rate_hz": sr},
                summary="ECG input loaded.",
                evidence={"metadata": data.metadata},
            )
        )

        if sr is None or not data.leads:
            findings.append(
                Finding(
                    modality="signals",
                    name="ecg_sampling_rate_missing",
                    value=None,
                    confidence=None,
                    summary="Sampling rate could not be inferred. Provide explicit sampling rate for analysis.",
                )
            )
            return findings

        # Simple heuristic: estimate signal energy per lead (not clinical).
        try:
            import numpy as np  # type: ignore

            x = np.asarray(data.samples, dtype=float)
            rms = np.sqrt(np.mean(np.square(x), axis=0))
            lead_rms = {lead: float(rms[i]) for i, lead in enumerate(data.leads)}
            findings.append(
                Finding(
                    modality="signals",
                    name="ecg_signal_rms",
                    value=lead_rms,
                    summary="Per-lead RMS amplitude (non-diagnostic quality proxy).",
                    confidence=None,
                )
            )
        except Exception:
            findings.append(
                Finding(
                    modality="signals",
                    name="ecg_analysis_unavailable",
                    value=None,
                    summary="ECG numeric analysis unavailable (numpy missing or invalid input).",
                )
            )

        # Always keep language conservative.
        findings.append(
            Finding(
                modality="signals",
                name="ecg_interpretation_note",
                value=None,
                summary=(
                    "No rhythm/ischemia classification performed in this phase. "
                    "Integrate a validated ECG model for arrhythmia detection."
                ),
            )
        )
        return findings

