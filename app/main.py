"""FastAPI service for NetSage AI."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from app.models.schemas import DiagnoseRequest, ReviewRequest
from app.services.ai_diagnosis import diagnose_case
from app.services.case_service import get_case, load_cases
from app.services.groq_client import GroqServiceError
from app.services.review_service import save_review
from app.utils.storage import append_json_record
from pathlib import Path

app = FastAPI(title="NetSage AI", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "service": "NetSage AI"}


@app.get("/cases")
def cases() -> list[dict[str, str]]:
    return load_cases()


@app.get("/cases/{case_id}")
def case(case_id: str) -> dict[str, str]:
    try:
        return get_case(case_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@app.post("/diagnose")
def diagnose(request: DiagnoseRequest) -> dict:
    try:
        selected = get_case(request.case_id)
        for key in ("symptom", "topology_note", "show_outputs"):
            value = getattr(request, key)
            if value:
                selected[key] = value
        if not selected["symptom"].strip() or not selected["show_outputs"].strip():
            raise HTTPException(422, "Symptom and show-command output are required")
        diagnosis = diagnose_case(selected)
        append_json_record(Path(__file__).resolve().parents[1] / "data" / "diagnoses.json",
                           diagnosis.model_dump(mode="json"))
        return diagnosis.model_dump()
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except GroqServiceError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/reviews")
def review(request: ReviewRequest) -> dict:
    return save_review(request).model_dump(mode="json")
