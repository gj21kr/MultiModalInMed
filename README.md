# M3IRS (MediSynthetica) — Multi-Modal Medical Insight & Reporting System

This repository is a modular implementation of the project plan in `Project_Plan.md`:

- **Ingestion layer**: Imaging / Biosignals / EMR inputs
- **Specialist layer**: Modality-specific encoders that turn raw data into structured findings
- **Synthesis layer**: A guardrailed report generator (LLM-ready interface; offline deterministic fallback)
- **UI**: Optional Streamlit prototype (later phase)

## Quick Start (CLI)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run with synthetic example inputs
m3irs demo
```

## Package Layout

- `src/m3irs/ingestion/` — file loaders and normalization
- `src/m3irs/specialists/` — imaging/ecg/emr specialists (encoders)
- `src/m3irs/orchestrator/` — runs specialists (optionally in parallel) and produces a report
- `src/m3irs/reporting/` — report schema + renderer
- `src/m3irs/safety/` — guardrails and disclaimers

## Notes

- This code is **not** a medical device and is for R&D/portfolio use.
- “Measured vs Target vs Example” guidance is in `docs/OPTIMIZATION_STRATEGY.md`.

