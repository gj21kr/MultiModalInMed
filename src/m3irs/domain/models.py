from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


Modality = Literal["imaging", "signals", "emr"]


class Finding(BaseModel):
    modality: Modality
    name: str
    value: Any = None
    unit: Optional[str] = None
    confidence: Optional[float] = None
    summary: str = ""
    evidence: dict[str, Any] = Field(default_factory=dict)


class PatientContext(BaseModel):
    patient_id: str = "unknown"
    age_years: Optional[int] = None
    sex: Optional[Literal["M", "F", "Other", "Unknown"]] = "Unknown"
    chief_complaint: Optional[str] = None
    notes: Optional[str] = None


class SafetyNote(BaseModel):
    message: str
    severity: Literal["info", "warning"] = "info"


class MedicalReport(BaseModel):
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    patient: PatientContext = Field(default_factory=PatientContext)
    findings: list[Finding] = Field(default_factory=list)
    synthesis: str = ""
    recommendations: list[str] = Field(default_factory=list)
    safety_notes: list[SafetyNote] = Field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")

    def to_markdown(self) -> str:
        lines: list[str] = []
        lines.append("# Multi-Modal Medical Report (Draft)")
        lines.append("")
        lines.append(f"- Generated at (UTC): {self.generated_at.isoformat()}Z")
        lines.append(f"- Patient ID: {self.patient.patient_id}")
        if self.patient.age_years is not None:
            lines.append(f"- Age: {self.patient.age_years}")
        if self.patient.sex:
            lines.append(f"- Sex: {self.patient.sex}")
        if self.patient.chief_complaint:
            lines.append(f"- Chief complaint: {self.patient.chief_complaint}")
        lines.append("")

        lines.append("## Findings (Structured)")
        for f in self.findings:
            conf = f" (conf={f.confidence:.2f})" if f.confidence is not None else ""
            unit = f" {f.unit}" if f.unit else ""
            value = "" if f.value is None else f": {f.value}{unit}"
            summary = f" — {f.summary}" if f.summary else ""
            lines.append(f"- [{f.modality}] {f.name}{value}{conf}{summary}")
        lines.append("")

        lines.append("## Synthesis")
        lines.append(self.synthesis.strip() or "_No synthesis generated._")
        lines.append("")

        lines.append("## Recommendations")
        if self.recommendations:
            for r in self.recommendations:
                lines.append(f"- {r}")
        else:
            lines.append("- _No recommendations._")
        lines.append("")

        lines.append("## Safety Notes")
        if self.safety_notes:
            for n in self.safety_notes:
                lines.append(f"- ({n.severity}) {n.message}")
        else:
            lines.append("- _None._")
        return "\n".join(lines) + "\n"

