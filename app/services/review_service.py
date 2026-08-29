"""Persistence for mandatory human decisions."""
from __future__ import annotations

from pathlib import Path
from app.models.schemas import ReviewRecord, ReviewRequest
from app.utils.storage import append_json_record

ROOT = Path(__file__).resolve().parents[2]


def save_review(review: ReviewRequest) -> ReviewRecord:
    record = ReviewRecord(**review.model_dump())
    append_json_record(ROOT / "data" / "reviews.json", record.model_dump(mode="json"))
    return record
