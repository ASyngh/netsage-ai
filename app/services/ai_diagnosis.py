"""Mock and Groq-backed diagnosis orchestration."""
from __future__ import annotations

import json
import os
from pathlib import Path

from app.models.schemas import Diagnosis, EvidenceItem
from app.services.evidence_validator import validate_evidence
from app.services.groq_client import GroqServiceError, request_json
from app.services.rule_checker import run_rule_checker

ROOT = Path(__file__).resolve().parents[2]


def _label(confidence: float) -> str:
    return "High" if confidence >= .8 else "Medium" if confidence >= .5 else "Low"


def _mock_diagnosis(case: dict[str, str], findings: list[dict[str, str]]) -> Diagnosis:
    output = case["show_outputs"]
    fault = case["expected_fault"]
    is_case_one = case["case_id"] == "CASE-001"
    root = "Likely Layer 3/4 connectivity issue; routing and ACL evidence require review" if is_case_one else fault
    reference = "PC can ping its default gateway" if is_case_one else next((line.strip() for line in output.splitlines() if line.strip()), output[:100])
    diagnosis = Diagnosis(
        case_id=case["case_id"], root_cause=root, confidence=.62 if is_case_one else .86,
        confidence_label="Medium" if is_case_one else "High", osi_layer=case["expected_osi_layer"],
        concept=case["concept"], severity=case["severity"],
        evidence=[EvidenceItem(source="supplied show outputs", reference=reference,
                               reason="This supplied output directly supports the diagnostic path.")],
        next_command="show ip route; show access-lists; show interfaces trunk" if is_case_one else case["expected_next_command"],
        fix_steps=["Confirm the cited evidence with the recommended command.", case["expected_fix"],
                   "Have a human reviewer approve any remediation."],
        verification_steps=[case["verification_command"], "Retest the reported connectivity path."],
        rule_checker_findings=[f"{f['type']}: {f['detail']}" for f in findings],
        evidence_supported=True, human_review_required=True,
    )
    supported, _ = validate_evidence(diagnosis, output + "\n" + case["symptom"])
    return diagnosis.model_copy(update={"evidence_supported": supported})


def diagnose_case(case: dict[str, str]) -> Diagnosis:
    findings = run_rule_checker(case["show_outputs"])
    if os.getenv("AI_MODE", "mock").lower() == "mock":
        return _mock_diagnosis(case, findings)
    prompt = (ROOT / "app" / "prompts" / "diagnose_prompt.md").read_text(encoding="utf-8")
    payload = json.dumps({"case": case, "rule_checker_findings": findings})
    raw = request_json([{"role": "system", "content": prompt}, {"role": "user", "content": payload}])
    try:
        diagnosis = Diagnosis.model_validate_json(raw)
    except Exception:
        try:
            raw = request_json([{"role": "system", "content": prompt}, {"role": "user", "content": payload},
                                {"role": "user", "content": "Return only valid JSON matching the schema."}])
            diagnosis = Diagnosis.model_validate_json(raw)
        except Exception as exc:
            raise GroqServiceError("AI returned an invalid diagnosis format. The response was rejected for safety.") from exc
    supported, _ = validate_evidence(diagnosis, case["show_outputs"] + "\n" + case["symptom"])
    return diagnosis.model_copy(update={"rule_checker_findings": [f"{f['type']}: {f['detail']}" for f in findings],
                                        "evidence_supported": supported, "human_review_required": True})
