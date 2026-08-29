import os
os.environ["AI_MODE"] = "mock"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_api_health():
    assert client.get("/health").json()["status"] == "healthy"


def test_api_diagnose_mock():
    response = client.post("/diagnose", json={"case_id": "CASE-001"})
    assert response.status_code == 200
    assert response.json()["human_review_required"] is True
