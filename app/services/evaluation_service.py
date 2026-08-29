"""Simple transparent project evaluation metrics."""
from __future__ import annotations

import re
from app.services.ai_diagnosis import diagnose_case
from app.services.evidence_validator import validate_evidence
from app.services.rule_checker import run_rule_checker


def _tokens(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if len(word) > 2}


def evaluate_cases(cases: list[dict[str, str]]) -> dict:
    results = []
    for case in cases:
        diagnosis = diagnose_case(case)
        expected, actual = _tokens(case["expected_fault"]), _tokens(diagnosis.root_cause)
        match = bool(expected & actual) and len(expected & actual) / max(1, len(expected)) >= .35
        supported, _ = validate_evidence(diagnosis, case["show_outputs"] + "\n" + case["symptom"])
        results.append({"case_id": case["case_id"], "expected_fault": case["expected_fault"],
                        "ai_root_cause": diagnosis.root_cause, "match": match,
                        "comparison_method": "normalized keyword overlap", "osi_match": diagnosis.osi_layer == case["expected_osi_layer"],
                        "evidence_supported": supported, "rule_findings": len(run_rule_checker(case["show_outputs"]))})
    count = len(results) or 1
    return {"summary": {"approximate_root_cause_agreement": round(100 * sum(x["match"] for x in results) / count, 1),
                         "osi_agreement": round(100 * sum(x["osi_match"] for x in results) / count, 1),
                         "evidence_supported_rate": round(100 * sum(x["evidence_supported"] for x in results) / count, 1),
                         "rule_checker_detection_rate": round(100 * sum(x["rule_findings"] > 0 for x in results) / count, 1)},
            "results": results}
