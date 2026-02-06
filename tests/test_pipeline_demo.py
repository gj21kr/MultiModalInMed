from __future__ import annotations

from pathlib import Path

from m3irs.orchestrator.pipeline import Pipeline, PipelineInputs


def test_pipeline_runs_with_missing_inputs() -> None:
    pipeline = Pipeline(parallel=True)
    report = pipeline.run(PipelineInputs())
    assert report.synthesis
    assert any(f.name == "emr_missing" for f in report.findings)


def test_pipeline_runs_with_three_modalities() -> None:
    root = Path(__file__).resolve().parents[1]
    inputs = PipelineInputs(
        imaging_path=root / "examples" / "demo_cxr.pgm",
        ecg_path=root / "examples" / "demo_ecg.csv",
        emr_path=root / "examples" / "demo_emr.json",
    )
    pipeline = Pipeline(parallel=True)
    report = pipeline.run(inputs)
    assert any(f.modality == "imaging" and f.name == "imaging_input" for f in report.findings)
    assert any(f.modality == "signals" and f.name == "ecg_input" for f in report.findings)
    assert any(f.modality == "emr" and f.name == "emr_labs_abnormal" for f in report.findings)
    assert "Modalities received" in report.synthesis
