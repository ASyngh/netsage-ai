from app.models.schemas import Diagnosis, EvidenceItem
from app.services.evidence_validator import validate_evidence


def test_evidence_validator():
    diagnosis = Diagnosis(case_id="CASE-001", root_cause="Interface down", confidence=.9, confidence_label="High", osi_layer="Layer 1", concept="Interface Status", severity="High", evidence=[EvidenceItem(source="show ip interface brief", reference="administratively down", reason="direct state")], next_command="show interfaces", fix_steps=["Review"], verification_steps=["show interfaces"])
    assert validate_evidence(diagnosis, "Gi0/1 administratively down down")[0]
