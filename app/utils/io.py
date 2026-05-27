"""I/O helpers for raw, staging and processed datasets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def ensure_parent_dir(path: Path) -> None:
    """Create the parent directory for a path if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)


def save_json(payload: Any, path: Path) -> Path:
    """Persist a payload as pretty-printed JSON."""
    ensure_parent_dir(path)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return path


def load_json(path: Path) -> Any:
    """Load a JSON document from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_csv(frame: pd.DataFrame, path: Path) -> Path:
    """Persist a dataframe as CSV."""
    ensure_parent_dir(path)
    frame.to_csv(path, index=False)
    return path
