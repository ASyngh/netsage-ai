"""Validation schemas for API, diagnosis, and review records."""
from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator


class EvidenceItem(BaseModel):
    source: str
    reference: str
    reason: str


class Diagnosis(BaseModel):
    case_id: str
    root_cause: str = Field(min_length=3)
    confidence: float = Field(ge=0, le=1)
    confidence_label: Literal["Low", "Medium", "High"]
    osi_layer: str
    concept: str
    severity: Literal["Low", "Medium", "High", "Critical"]
    evidence: list[EvidenceItem] = Field(min_length=1)
    next_command: str
    fix_steps: list[str] = Field(min_length=1)
    verification_steps: list[str] = Field(min_length=1)
    rule_checker_findings: list[str] = Field(default_factory=list)
    evidence_supported: bool = False
    human_review_required: bool = True
    review_status: Literal["PENDING", "ACCEPTED", "EDITED", "REJECTED"] = "PENDING"

    @field_validator("case_id")
    @classmethod
    def case_id_format(cls, value: str) -> str:
        if not value.startswith("CASE-"):
            raise ValueError("case_id must start with CASE-")
        return value


class DiagnoseRequest(BaseModel):
    case_id: str
    symptom: str | None = None
    topology_note: str | None = None
    show_outputs: str | None = None


class ReviewRequest(BaseModel):
    case_id: str
    reviewer_name: str = Field(min_length=1)
    review_status: Literal["ACCEPTED", "EDITED", "REJECTED"]
    original_ai_diagnosis: Diagnosis
    edited_diagnosis: Diagnosis | None = None
    review_comment: str = ""
    verification_result: str = "Pending verification"

    @model_validator(mode="after")
    def validate_decision(self) -> "ReviewRequest":
        if self.review_status == "EDITED" and self.edited_diagnosis is None:
            raise ValueError("An edited diagnosis is required for EDITED reviews")
        if self.review_status == "REJECTED" and not self.review_comment.strip():
            raise ValueError("A review comment is required for REJECTED reviews")
        return self


class ReviewRecord(ReviewRequest):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
