from __future__ import annotations

import argparse
import json
from pathlib import Path

from m3irs.orchestrator.pipeline import Pipeline, PipelineInputs


def _cmd_demo(_: argparse.Namespace) -> int:
    base = Path(__file__).resolve().parents[3]  # repo root (…/Code/MultiModalInMed)
    demo_emr = base / "examples" / "demo_emr.json"
    demo_ecg = base / "examples" / "demo_ecg.csv"
    demo_img = base / "examples" / "demo_cxr.pgm"
    inputs = PipelineInputs(
        emr_path=demo_emr if demo_emr.exists() else None,
        ecg_path=demo_ecg if demo_ecg.exists() else None,
        imaging_path=demo_img if demo_img.exists() else None,
    )
    pipeline = Pipeline()
    report = pipeline.run(inputs)
    print(report.to_markdown())
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    inputs = PipelineInputs(
        imaging_path=Path(args.imaging) if args.imaging else None,
        ecg_path=Path(args.ecg) if args.ecg else None,
        emr_path=Path(args.emr) if args.emr else None,
    )

    pipeline = Pipeline(parallel=not args.no_parallel)
    report = pipeline.run(inputs)

    if args.format == "md":
        print(report.to_markdown())
    elif args.format == "json":
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        raise ValueError(f"Unsupported format: {args.format}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="m3irs", description="M3IRS (MediSynthetica) CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="Run a synthetic demo (no external data required).")
    p_demo.set_defaults(func=_cmd_demo)

    p_run = sub.add_parser("run", help="Run pipeline on provided inputs.")
    p_run.add_argument("--imaging", type=str, default="", help="Path to imaging file (DICOM or image).")
    p_run.add_argument("--ecg", type=str, default="", help="Path to ECG CSV/JSON.")
    p_run.add_argument("--emr", type=str, default="", help="Path to EMR JSON (simple or FHIR-like).")
    p_run.add_argument("--format", choices=["md", "json"], default="md", help="Output format.")
    p_run.add_argument("--no-parallel", action="store_true", help="Disable parallel specialist execution.")
    p_run.set_defaults(func=_cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
