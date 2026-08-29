"""CSV-backed troubleshooting case access."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES_FILE = ROOT / "data" / "cases.csv"


def load_cases() -> list[dict[str, str]]:
    if not CASES_FILE.exists():
        raise FileNotFoundError("Troubleshooting dataset is missing. Run scripts/seed_cases.py.")
    with CASES_FILE.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError("Troubleshooting dataset is empty or malformed.")
    return rows


def get_case(case_id: str) -> dict[str, str]:
    for case in load_cases():
        if case["case_id"] == case_id:
            return case
    raise KeyError(f"Case {case_id} was not found")
