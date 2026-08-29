"""Evaluate all cases and persist transparent project metrics."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.case_service import load_cases
from app.services.evaluation_service import evaluate_cases
from app.utils.storage import save_json

if __name__ == "__main__":
    result = evaluate_cases(load_cases())
    target = Path(__file__).resolve().parents[1] / "data" / "evaluation_results.json"
    save_json(target, result)
    print(result["summary"])
