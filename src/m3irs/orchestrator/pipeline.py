from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor

from m3irs.domain.models import MedicalReport
from m3irs.domain.models import Finding
from m3irs.ingestion import load_ecg, load_emr, load_imaging
from m3irs.safety.guardrails import DEFAULT_DISCLAIMERS, apply_guardrails
from m3irs.specialists import ECGSpecialist, EMRSpecialist, ImagingSpecialist
from m3irs.utils.timing import timed


@dataclass(frozen=True)
class PipelineInputs:
    imaging_path: Optional[Path] = None
    ecg_path: Optional[Path] = None
    emr_path: Optional[Path] = None

    @classmethod
    def synthetic_demo(cls) -> "PipelineInputs":
        return cls(imaging_path=None, ecg_path=None, emr_path=None)


class Pipeline:
    """
    Orchestrates specialist encoders and produces a report.

    Phase 2 target:
    - Specialists produce structured findings (JSON-friendly).
    - Synthesis is deterministic by default (LLM hook point).
    - Parallel execution is supported for throughput and UI responsiveness.
    """

    def __init__(self, parallel: bool = True, max_workers: int = 3):
        self._parallel = parallel
        self._max_workers = max_workers
        self._imaging = ImagingSpecialist()
        self._ecg = ECGSpecialist()
        self._emr = EMRSpecialist()

    def run(self, inputs: PipelineInputs) -> MedicalReport:
        report = MedicalReport()
        report.safety_notes.extend(DEFAULT_DISCLAIMERS)

        # Load + analyze EMR first (patient context, labs)
        if inputs.emr_path:
            with timed("emr_total") as elapsed:
                emr_data = load_emr(inputs.emr_path)
                report.patient = self._emr.extract_patient(emr_data)
                report.findings.extend(self._emr.analyze(emr_data))
            report.findings.append(
                Finding(
                    modality="emr",
                    name="timing_emr_ms",
                    value=round(elapsed(), 3),
                    unit="ms",
                    summary="Timing (ingestion + analysis).",
                )
            )
        else:
            report.findings.append(
                Finding(
                    modality="emr",
                    name="emr_missing",
                    value=None,
                    summary="No EMR input provided.",
                )
            )

        # Prepare specialist tasks
        tasks = []
        if inputs.imaging_path:
            tasks.append(("imaging", inputs.imaging_path))
        if inputs.ecg_path:
            tasks.append(("ecg", inputs.ecg_path))

        if self._parallel and len(tasks) > 1:
            with ThreadPoolExecutor(max_workers=min(self._max_workers, len(tasks))) as pool:
                futures = [pool.submit(self._run_specialist, kind, path) for kind, path in tasks]
                for fut in futures:
                    report.findings.extend(fut.result())
        else:
            for kind, path in tasks:
                report.findings.extend(self._run_specialist(kind, path))

        with timed("synthesis_total") as elapsed:
            report.synthesis, report.recommendations = self._synthesize(report)
        report.findings.append(
            Finding(
                modality="emr",
                name="timing_synthesis_ms",
                value=round(elapsed(), 3),
                unit="ms",
                summary="Timing (synthesis step).",
            )
        )
        report.synthesis = apply_guardrails(report.synthesis)
        return report

    def _run_specialist(self, kind: str, path: Path):
        if kind == "imaging":
            with timed("imaging_total") as elapsed:
                data = load_imaging(path)
                out = self._imaging.analyze(data)
            out.append(
                Finding(
                    modality="imaging",
                    name="timing_imaging_ms",
                    value=round(elapsed(), 3),
                    unit="ms",
                    summary="Timing (ingestion + analysis).",
                )
            )
            return out
        if kind == "ecg":
            with timed("ecg_total") as elapsed:
                data = load_ecg(path)
                out = self._ecg.analyze(data)
            out.append(
                Finding(
                    modality="signals",
                    name="timing_ecg_ms",
                    value=round(elapsed(), 3),
                    unit="ms",
                    summary="Timing (ingestion + analysis).",
                )
            )
            return out
        raise ValueError(f"Unknown specialist kind: {kind}")

    def _synthesize(self, report: MedicalReport) -> tuple[str, list[str]]:
        """
        Deterministic synthesis (LLM-ready interface).

        Guardrail: only restate information present in `report.findings`.
        """
        lines: list[str] = []
        lines.append("This is a draft multi-modal summary based on the provided inputs.")

        has_imaging = any(f.modality == "imaging" for f in report.findings)
        has_signals = any(f.modality == "signals" for f in report.findings)
        has_emr = any(f.modality == "emr" for f in report.findings)

        lines.append("")
        lines.append("Modalities received:")
        lines.append(f"- Imaging: {'yes' if has_imaging else 'no'}")
        lines.append(f"- Biosignals (ECG): {'yes' if has_signals else 'no'}")
        lines.append(f"- EMR: {'yes' if has_emr else 'no'}")

        # Summarize abnormal labs if present
        abnormal_items: list[dict] = []
        for f in report.findings:
            if f.modality == "emr" and f.name == "emr_labs_abnormal" and isinstance(f.value, list):
                abnormal_items = [x for x in f.value if isinstance(x, dict)]
                break

        if abnormal_items:
            lines.append("")
            lines.append("EMR highlights:")
            for x in abnormal_items[:5]:
                name = x.get("name", "lab")
                value = x.get("value", "")
                unit = x.get("unit", "")
                flag = x.get("flag", "unknown")
                lines.append(f"- {name}: {value} {unit} ({flag})")

        # Imaging metadata summary (non-diagnostic)
        for f in report.findings:
            if f.modality == "imaging" and f.name == "imaging_input" and isinstance(f.evidence, dict):
                meta = f.evidence.get("metadata") or {}
                if isinstance(meta, dict):
                    kind = meta.get("suffix") or meta.get("modality") or "unknown"
                    lines.append("")
                    lines.append("Imaging note:")
                    lines.append(f"- Input loaded (non-diagnostic). File type/modality: {kind}")
                break

        # ECG note
        if has_signals:
            lines.append("")
            lines.append("ECG note:")
            lines.append("- No diagnostic rhythm classification is produced in this phase.")

        recs: list[str] = []
        if not (has_imaging and has_signals and has_emr):
            recs.append("Provide all three modalities (imaging + ECG + EMR) for a more complete synthesis.")
        recs.append("Use clinical correlation; this output is not diagnostic.")
        recs.append("If any measurement is missing/uncertain, the system should state uncertainty rather than infer.")
        return "\n".join(lines), recs
