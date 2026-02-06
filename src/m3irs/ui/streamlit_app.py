from __future__ import annotations

from pathlib import Path
import tempfile
import os

import streamlit as st

from m3irs.orchestrator.pipeline import Pipeline, PipelineInputs


def _save_upload(upload) -> Path:
    suffix = Path(upload.name).suffix
    fd, path = tempfile.mkstemp(prefix="m3irs_", suffix=suffix)
    with os.fdopen(fd, "wb") as f:
        f.write(upload.getbuffer())
    return Path(path)


def main() -> None:
    st.set_page_config(page_title="M3IRS (MediSynthetica)", layout="wide")
    st.title("M3IRS — Multi-Modal Medical Insight & Reporting System (Draft)")

    col1, col2, col3 = st.columns(3)
    with col1:
        imaging = st.file_uploader("Imaging (DICOM/JPG/PNG)", type=None)
    with col2:
        ecg = st.file_uploader("ECG (CSV)", type=["csv"])
    with col3:
        emr = st.file_uploader("EMR (JSON)", type=["json"])

    run = st.button("Generate Report")
    if not run:
        st.stop()

    inputs = PipelineInputs()
    if imaging:
        inputs = PipelineInputs(imaging_path=_save_upload(imaging), ecg_path=inputs.ecg_path, emr_path=inputs.emr_path)
    if ecg:
        inputs = PipelineInputs(imaging_path=inputs.imaging_path, ecg_path=_save_upload(ecg), emr_path=inputs.emr_path)
    if emr:
        inputs = PipelineInputs(imaging_path=inputs.imaging_path, ecg_path=inputs.ecg_path, emr_path=_save_upload(emr))

    pipeline = Pipeline(parallel=True)
    report = pipeline.run(inputs)

    st.subheader("Report")
    st.markdown(report.to_markdown())
