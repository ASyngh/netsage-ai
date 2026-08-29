from app.models.schemas import Diagnosis, EvidenceItem


def test_ai_schema():
    result = Diagnosis(case_id="CASE-001", root_cause="Test cause", confidence=.6, confidence_label="Medium", osi_layer="Layer 3", concept="Routing", severity="High", evidence=[EvidenceItem(source="show ip route", reference="route", reason="present")], next_command="show ip route", fix_steps=["Review"], verification_steps=["Ping"])
    assert result.human_review_required is True and result.review_status == "PENDING"
