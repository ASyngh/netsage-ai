"""Small, safe JSON persistence helpers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: str | Path, default: Any = None) -> Any:
    target = Path(path)
    if not target.exists():
        return [] if default is None else default
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return [] if default is None else default


def save_json(path: str | Path, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, default=str), encoding="utf-8")
    temporary.replace(target)


def append_json_record(path: str | Path, record: dict[str, Any]) -> None:
    records = load_json(path, [])
    if not isinstance(records, list):
        records = []
    records.append(record)
    save_json(path, records)
