"""Print deterministic checks for the primary demo case."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.case_service import get_case
from app.services.rule_checker import run_rule_checker

if __name__ == "__main__":
    case = get_case("CASE-001")
    print(case["title"])
    findings = run_rule_checker(case["show_outputs"])
    print(findings or "No deterministic finding; further evidence is required.")
