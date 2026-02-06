from __future__ import annotations

import json
from pathlib import Path

from m3irs.ingestion.emr import load_emr
from m3irs.specialists.emr_specialist import EMRSpecialist


def test_emr_flags_abnormal(tmp_path: Path) -> None:
    payload = {
        "patient": {"patient_id": "p1", "age_years": 50, "sex": "F"},
        "labs": [
            {"name": "WBC", "value": 13.0, "unit": "10^3/uL", "ref_low": 4.0, "ref_high": 11.0},
            {"name": "Na", "value": 140, "unit": "mmol/L", "ref_low": 135, "ref_high": 145},
        ],
    }
    p = tmp_path / "emr.json"
    p.write_text(json.dumps(payload), encoding="utf-8")

    emr = load_emr(p)
    sp = EMRSpecialist()
    findings = sp.analyze(emr)
    abnormal = [f for f in findings if f.name == "emr_labs_abnormal"][0].value
    assert isinstance(abnormal, list)
    assert any(x.get("name") == "WBC" and x.get("flag") == "high" for x in abnormal)

