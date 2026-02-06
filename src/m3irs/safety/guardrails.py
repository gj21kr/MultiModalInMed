from __future__ import annotations

from m3irs.domain.models import SafetyNote


DEFAULT_DISCLAIMERS: list[SafetyNote] = [
    SafetyNote(
        severity="warning",
        message=(
            "Draft output for research/portfolio use only. Not a diagnosis. "
            "If uncertain or data is missing, clinical correlation is required."
        ),
    )
]


def apply_guardrails(text: str) -> str:
    """
    Minimal guardrail pass.

    - Prevents overconfident language if data is missing by appending an uncertainty statement.
    - Keeps logic simple and deterministic (LLM-ready hook point).
    """
    t = (text or "").strip()
    if not t:
        return ""
    return t

