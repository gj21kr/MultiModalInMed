from __future__ import annotations

from typing import Any, Optional

from m3irs.domain.models import Finding, PatientContext
from m3irs.ingestion.emr import EMRData


class EMRSpecialist:
    """
    EMR specialist (structured parser).

    Expects a simple JSON payload:
    {
      "patient": {"patient_id": "...", "age_years": 65, "sex": "M"},
      "labs": [{"name": "WBC", "value": 13.2, "unit": "10^3/uL", "ref_low": 4.0, "ref_high": 11.0}],
      "notes": "free text ..."
    }
    """

    def extract_patient(self, data: EMRData) -> PatientContext:
        patient = data.payload.get("patient") or {}
        return PatientContext(
            patient_id=str(patient.get("patient_id") or patient.get("id") or "unknown"),
            age_years=_to_int_or_none(patient.get("age_years")),
            sex=patient.get("sex") or "Unknown",
            chief_complaint=data.payload.get("chief_complaint"),
            notes=data.payload.get("notes"),
        )

    def analyze(self, data: EMRData) -> list[Finding]:
        findings: list[Finding] = []

        labs = data.payload.get("labs") or []
        if not isinstance(labs, list):
            labs = []

        abnormal: list[dict[str, Any]] = []
        for item in labs:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or item.get("test") or "unknown")
            value = item.get("value")
            unit = item.get("unit")
            low = item.get("ref_low")
            high = item.get("ref_high")
            flag = _flag_abnormal(value, low, high)
            abnormal_entry = {"name": name, "value": value, "unit": unit, "flag": flag, "ref_low": low, "ref_high": high}
            if flag in ("low", "high"):
                abnormal.append(abnormal_entry)

        findings.append(
            Finding(
                modality="emr",
                name="emr_labs_abnormal",
                value=abnormal,
                summary="Abnormal labs flagged using provided reference ranges.",
            )
        )

        if data.payload.get("notes"):
            findings.append(
                Finding(
                    modality="emr",
                    name="emr_notes_present",
                    value=True,
                    summary="Clinical notes present (NLP/NER not implemented in this phase).",
                )
            )
        return findings


def _to_int_or_none(v: Any) -> Optional[int]:
    try:
        if v is None:
            return None
        return int(v)
    except Exception:
        return None


def _flag_abnormal(value: Any, ref_low: Any, ref_high: Any) -> str:
    try:
        if value is None or ref_low is None or ref_high is None:
            return "unknown"
        v = float(value)
        low = float(ref_low)
        high = float(ref_high)
        if v < low:
            return "low"
        if v > high:
            return "high"
        return "normal"
    except Exception:
        return "unknown"

