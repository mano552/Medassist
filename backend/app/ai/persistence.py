from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, Optional

import joblib


def _ts() -> str:
    return datetime.utcnow().strftime("%Y%m%d_%H%M%S")


def save_versioned(bundle: Any, models_dir: str, name: str, metadata: Optional[Dict] = None) -> str:
    """
    Save a model bundle with a timestamped filename and update a pointer file:
      <name>_latest.json -> {"path": "...", "saved_at": "...", "metadata": {...}}
    """
    os.makedirs(models_dir, exist_ok=True)
    version = _ts()
    path = os.path.join(models_dir, f"{name}_{version}.joblib")
    joblib.dump({"bundle": bundle, "metadata": metadata or {}, "saved_at": datetime.utcnow().isoformat()}, path)

    latest_ptr = os.path.join(models_dir, f"{name}_latest.json")
    with open(latest_ptr, "w", encoding="utf-8") as f:
        json.dump({"path": path, "saved_at": datetime.utcnow().isoformat(), "metadata": metadata or {}}, f, indent=2)
    return path


def load_latest(models_dir: str, name: str) -> Any:
    latest_ptr = os.path.join(models_dir, f"{name}_latest.json")
    if not os.path.exists(latest_ptr):
        raise FileNotFoundError(latest_ptr)
    with open(latest_ptr, "r", encoding="utf-8") as f:
        info = json.load(f)
    data = joblib.load(info["path"])
    return data["bundle"]

