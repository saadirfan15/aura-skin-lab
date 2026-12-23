"""Saves the user's data in a local JSON file so it survives page refreshes."""

import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "aura_data.json"

DEFAULTS = {
    "profile": None,
    "scans": [],            # newest first
    "routine": None,
    "checks": {},           # {"2026-12-21": {"am": [0, 1], "pm": []}}
    "chat": [],             # [{"role": ..., "content": ..., "thumb": ...}]
    "ingredient_report": None,
    "language": "English",
}


def load() -> dict:
    data = dict(DEFAULTS)
    if DATA_FILE.exists():
        try:
            data.update(json.loads(DATA_FILE.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            pass  # a broken file just means we start fresh
    return data


def save(data: dict) -> None:
    DATA_FILE.parent.mkdir(exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DATA_FILE)


def reset() -> dict:
    if DATA_FILE.exists():
        DATA_FILE.unlink()
    return dict(DEFAULTS)
