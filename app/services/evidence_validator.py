"""Ensure an AI diagnosis points back to supplied text evidence."""
from __future__ import annotations

from app.models.schemas import Diagnosis


def validate_evidence(diagnosis: Diagnosis, show_outputs: str) -> tuple[bool, list[str]]:
    source = show_outputs.lower()
    missing = []
    for item in diagnosis.evidence:
        reference = item.reference.lower().strip()
        tokens = [token for token in reference.replace("/", " ").split() if len(token) > 3]
        if reference not in source and not any(token in source for token in tokens):
            missing.append(f"Evidence reference not found: {item.reference}")
    return not missing, missing
